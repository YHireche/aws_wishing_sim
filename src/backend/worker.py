import json
import os
import time
from pathlib import Path

from src.core.gacha import create_banner_state, run_batch
from src.core.loot_pool import load_loot_pool

DEFAULT_LOOT_POOL_PATH = Path(__file__).resolve().parents[2] / "data" / "loot_pool.json"
_LOOT_POOL: dict | None = None
_S3_CLIENT = None


def _get_loot_pool() -> dict:
    """Loads and caches the validated loot pool dictionary.

    Reads from the `LOOT_POOL_PATH` environment variable if set, otherwise
    falls back to the packaged `data/loot_pool.json` file. Reuses the cached
    dictionary across warm AWS Lambda invocations.

    Returns:
        The validated loot pool dictionary.

    Raises:
        FileNotFoundError: If the loot pool JSON file does not exist.
        ValueError: If required loot pool tiers are missing or empty.
    """
    global _LOOT_POOL
    if _LOOT_POOL is None:
        pool_path = os.environ.get("LOOT_POOL_PATH", str(DEFAULT_LOOT_POOL_PATH))
        _LOOT_POOL = load_loot_pool(pool_path)
    return _LOOT_POOL


def _get_s3_client():
    """Creates and caches a boto3 S3 client for uploading chunk outputs.

    Imports `boto3` lazily so this module can still be imported and tested
    locally without `boto3` installed.

    Returns:
        A cached `boto3` S3 client instance.
    """
    global _S3_CLIENT
    if _S3_CLIENT is None:
        import boto3
        _S3_CLIENT = boto3.client("s3")
    return _S3_CLIENT


def _parse_job(body: str) -> dict:
    """Parses and validates a single SQS simulation job payload.

    Ensures the JSON body contains a valid `job_id`, integer `chunk_id`,
    positive integer `num_trials` (rejecting booleans), and `goal_config`
    object.

    Args:
        body: Raw JSON string from an SQS record body.

    Returns:
        The validated job payload dictionary.

    Raises:
        json.JSONDecodeError: If `body` is not valid JSON.
        ValueError: If any required field is missing or has an invalid type
            or value.
    """
    payload = json.loads(body)
    if not isinstance(payload, dict):
        raise ValueError("Job payload must be a JSON object")

    for field in ("job_id", "chunk_id", "num_trials", "goal_config"):
        if field not in payload:
            raise ValueError(f"Missing required field: {field}")

    if not isinstance(payload["job_id"], str) or not payload["job_id"].strip():
        raise ValueError("job_id must be a non-empty string")
    if isinstance(payload["chunk_id"], bool) or not isinstance(payload["chunk_id"], int):
        raise ValueError("chunk_id must be an integer")
    if (
        isinstance(payload["num_trials"], bool)
        or not isinstance(payload["num_trials"], int)
        or payload["num_trials"] <= 0
    ):
        raise ValueError("num_trials must be a positive integer")
    if not isinstance(payload["goal_config"], dict):
        raise ValueError("goal_config must be a JSON object")

    return payload


def process_record(record: dict, loot_pool: dict, s3_client, bucket: str) -> str:
    """Processes one SQS simulation chunk and uploads the result to S3.

    Validates the SQS record body, runs `run_batch()` with the requested
    trial count, goal configuration, initial state, and optional seed, then
    writes the compact JSON output to `runs/<job_id>/chunk_<chunk_id>.json`.

    Args:
        record: Single SQS event record containing at least a `body` string.
        loot_pool: Validated loot pool dictionary.
        s3_client: S3 client providing a `put_object()` method.
        bucket: Name of the destination S3 results bucket.

    Returns:
        The S3 object key where the chunk result JSON was uploaded.

    Raises:
        json.JSONDecodeError: If the record body is malformed JSON.
        ValueError: If required job payload fields are missing or invalid.
    """
    job = _parse_job(record["body"])
    initial_state = job.get("initial_state") or create_banner_state("character")
    seed = job.get("seed")

    start = time.perf_counter()
    batch_result = run_batch(
        num_trials=job["num_trials"],
        goal_config=job["goal_config"],
        initial_state=initial_state,
        loot_pool=loot_pool,
        seed=seed,
    )
    elapsed_seconds = round(time.perf_counter() - start, 4)

    output = {
        "job_id": job["job_id"],
        "chunk_id": job["chunk_id"],
        "seed": seed,
        "elapsed_seconds": elapsed_seconds,
        **batch_result,
    }
    key = f"runs/{job['job_id']}/chunk_{job['chunk_id']}.json"
    s3_client.put_object(
        Bucket=bucket,
        Key=key,
        Body=json.dumps(output).encode("utf-8"),
        ContentType="application/json",
    )
    return key


def lambda_handler(event: dict, context) -> dict:
    """Handles an SQS-triggered AWS Lambda invocation.

    Processes every record in `event["Records"]`, uploads successful chunk
    outputs to the bucket configured in `RESULTS_BUCKET`, and reports any
    failed message IDs in `batchItemFailures` so SQS retries only bad
    messages before routing them to the Dead-Letter Queue.

    Args:
        event: AWS Lambda SQS event dictionary containing a `Records` list.
        context: AWS Lambda runtime context object.

    Returns:
        A dictionary containing `batchItemFailures` with the `itemIdentifier`
        of each failed SQS message.

    Raises:
        KeyError: If the `RESULTS_BUCKET` environment variable is not set.
    """
    bucket = os.environ["RESULTS_BUCKET"]
    loot_pool = _get_loot_pool()
    s3_client = _get_s3_client()
    failures = []

    for record in event.get("Records", []):
        try:
            key = process_record(record, loot_pool, s3_client, bucket)
            print(f"Completed {record['messageId']} -> s3://{bucket}/{key}")
        except Exception as exc:
            print(f"Failed {record.get('messageId')}: {exc}")
            failures.append({"itemIdentifier": record["messageId"]})

    return {"batchItemFailures": failures}

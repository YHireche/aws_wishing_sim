import json


def load_loot_pool(filepath: str) -> dict:
    """ Loads and validates a loot pool from a JSON file.

    Makes sure required tiers exist (like limited 5-star/4-star, standard 5-star, and 3-star filler pool)

    Args:
        filepath: Path to the JSON file defining the banner loot pool.

    Returns:
        A validated dictionary mapping pool tier keys to the lists of item definitions.

    Raises:
        FileNotFoundError: If the specified JSON file does not exist.
        ValueError: If the loot pool keys are missing/empty.

    """
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    if "character_banner" not in data:
        raise ValueError("Missing required banner: character_banner")

    required_keys = [
        "featured_5star",
        "standard_5star",
        "featured_4star",
        "standard_4star_characters",
        "standard_4star_weapons"
    ]
    char_banner = data["character_banner"]
    for key in required_keys:
        if key not in char_banner or not char_banner[key]:
            raise ValueError(f"Missing or empty pool tier in character_banner: {key}")

    if "3star_stuff" not in data or not data["3star_stuff"].get("filler_3star"):
        raise ValueError("Missing or empty pool tier in 3star_stuff: filler_3star")

    if "weapon_banner" in data:
        weap_banner = data["weapon_banner"]
        for key in ("featured_5star", "standard_5star", "featured_4star"):
            if key not in weap_banner or not weap_banner[key]:
                raise ValueError(f"Missing or empty pool tier in weapon_banner: {key}")
        has_split = (
            bool(char_banner.get("standard_4star_characters"))
            and bool(char_banner.get("standard_4star_weapons"))
        )
        has_combined = bool(weap_banner.get("standard_4star"))
        if not (has_split or has_combined):
            raise ValueError("Missing or empty standard 4-star pool in weapon_banner")

    return data


def pick_random_item(pool_list: list, rng) -> dict | str:
    """ Selects a single item at random from a loot tier.

    Args:
        pool_list: Non-empty list of items belonging to a single rarity tier.
        rng: A local 'random.Random' instance used for selection.

    Returns:
        The randomly selected item (metadata dict or item name string).

    """
    if not pool_list:
        raise ValueError("Pool list cannot be empty")
    return rng.choice(pool_list)
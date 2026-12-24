import random

from .loot_pool import pick_random_item
from .probabilities import (
    capturing_radiance_rate,
    get_char_4star_rate,
    get_char_5star_rate,
    get_weapon_4star_rate,
    get_weapon_5star_rate,
)


def create_banner_state(
        banner_type: str,
        starting_pity_5: int = 0,
        starting_pity_4: int = 0,
        guaranteed_5: bool = False,
        guaranteed_4: bool = False,
        fate_points: int = 0,
        radiance_losses: int = 0
) -> dict:
    """ Creates a template for a single banner simulation.

    Args:
        banner_type: Banner identifier (character or weapon)
        starting_pity_5: Initial 5-star pity before the first pull.
        starting_pity_4: Initial 4-star pity before the first pull.
        guaranteed_5: Whether the next 5-star is guaranteed to be featured.
        guaranteed_4: Whether the next 4-star is guaranteed to be featured.
        fate_points: Current epitomized path fate points (weapon banner stuff)
        radiance_losses: Consecutive 50/50 losses for Capturing Radiance.

    Returns:
        A dictionary tracking all pity and guarantee counters.

    """
    return {
        "banner_type": banner_type,
        "pity_5": starting_pity_5,
        "pity_4": starting_pity_4,
        "guaranteed_5": guaranteed_5,
        "guaranteed_4": guaranteed_4,
        "fate_points": fate_points,
        "radiance_losses": radiance_losses,
        "last_radiance": False,
    }


def resolve_5_star_character(
    state: dict,
    loot_pool: dict,
    rng,
    target_character: str | None = None,
) -> tuple[str, bool]:
    """ Resolves a 5-star drop on the character event banner.

    Checks 'guaranteed_5'. If its not guaranteed, does a 50/50 roll. On a loss,
    it will check 'get_capturing_radiance_rate()'. Will update 'guaranteed_5',
    'radiance_losses', and resets 'pity_5' to 0.

    Args:
        state: Mutable banner state dictionary.
        loot_pool: Validated loot pool dictionary.
        rng: Local 'random.Random' instance.
        target_character: Optional featured 5-star character name for the active banner.

    Returns:
        A tuple of '(item, is_featured)' where 'item' is the pulled character and 'is_featured' is a bool.

    """
    pool = loot_pool["character_banner"]
    state["pity_5"] = 0
    state["last_radiance"] = False

    def pick_featured():
        if target_character is not None:
            for candidate in pool["featured_5star"]:
                name = candidate["name"] if isinstance(candidate, dict) else candidate
                if name == target_character:
                    return candidate
        return pick_random_item(pool["featured_5star"], rng)

    if state["guaranteed_5"]:
        state["guaranteed_5"] = False
        return pick_featured(), True

    if rng.random() < 0.5:
        state["guaranteed_5"] = False
        state["radiance_losses"] = 0
        return pick_featured(), True

    if rng.random() < capturing_radiance_rate(state["radiance_losses"]):
        state["guaranteed_5"] = False
        state["radiance_losses"] = 0
        state["last_radiance"] = True
        return pick_featured(), True

    state["guaranteed_5"] = True
    state["radiance_losses"] += 1
    return pick_random_item(pool["standard_5star"], rng), False


def resolve_5_star_weapon(state: dict, loot_pool: dict, target_weapon: str, rng) -> tuple[str, bool]:
    """ Resolves a 5-star drop on the weapon event banner.

    Checks Epitomized Path ('fate_points == 1'), then 'guaranteed_5', then the 75/25
    featured vs standard split and 50/50 split between the two featured weapons. Updates 'fate_points', 'guaranteed_5',
    and resets 'pity_5' to 0.

    Args:
        state: Mutable banner state dictionary.
        loot_pool: Validated loot pool dictionary.
        target_weapon: Name or ID of chosen epitomized path weapon.
        rng: Local 'random.Random' instance.

    Returns:
        A tuple of '(item, is_target)' where 'item' is the pulled weapon name and 'is_target' is a bool
        indicating if it matches 'target_weapon'.

    """
    pool = loot_pool["weapon_banner"]
    state["pity_5"] = 0

    if state["fate_points"] >= 1:
        state["fate_points"] = 0
        state["guaranteed_5"] = False
        for candidate in pool["featured_5star"]:
            name = candidate["name"] if isinstance(candidate, dict) else candidate
            if name == target_weapon:
                return candidate, True
        return target_weapon, True

    if state["guaranteed_5"]:
        state["guaranteed_5"] = False
        item = pick_random_item(pool["featured_5star"], rng)
    elif rng.random() < 0.75:
        state["guaranteed_5"] = False
        item = pick_random_item(pool["featured_5star"], rng)
    else:
        state["guaranteed_5"] = True
        item = pick_random_item(pool["standard_5star"], rng)

    item_name = item["name"] if isinstance(item, dict) else item
    is_target = item_name == target_weapon
    state["fate_points"] = 0 if is_target else 1
    return item, is_target


def resolve_4star(state: dict, loot_pool: dict, rng) -> tuple:
    """Resolves a 4-star drop on the current banner.

    Checks `guaranteed_4`; if not guaranteed, flips the 50/50 (or 75/25 on
    the Weapon Banner) between featured and standard 4-star pools. Updates
    `guaranteed_4` and resets `pity_4` to 0.

    Args:
        state: Mutable banner state dictionary.
        loot_pool: Validated loot pool dictionary.
        rng: Local `random.Random` instance.

    Returns:
        A tuple of `(item, is_featured)` where `item` is the pulled 4-star
        item and `is_featured` is a bool.
    """
    is_weapon = state["banner_type"] == "weapon"
    pool = loot_pool["weapon_banner" if is_weapon else "character_banner"]
    standard_pool = loot_pool["character_banner"]
    state["pity_4"] = 0

    featured_chance = 0.75 if is_weapon else 0.5
    if state["guaranteed_4"] or rng.random() < featured_chance:
        state["guaranteed_4"] = False
        return pick_random_item(pool["featured_4star"], rng), True

    state["guaranteed_4"] = True
    if "standard_4star_characters" in standard_pool and "standard_4star_weapons" in standard_pool:
        char_chance = 0.925 if is_weapon else 0.15
        std_pool = standard_pool["standard_4star_characters"] if rng.random() < char_chance else standard_pool["standard_4star_weapons"]
    else:
        std_pool = pool["standard_4star"]
    return pick_random_item(std_pool, rng), False


def wish(
    state: dict,
    loot_pool: dict,
    rng,
    target_weapon: str | None = None,
    target_character: str | None = None,
) -> dict:
    """Executes a single pull and updates the banner state.

    Increments `pity_5` and `pity_4`, fetches current probabilities from
    `probabilities.py`, rolls a uniform float in [0.0, 1.0), and applies
    5-star priority over 4-star (5-star drops do not wipe 4-star pity).

    Args:
        state: Mutable banner state dictionary.
        loot_pool: Validated loot pool dictionary.
        rng: Local `random.Random` instance.
        target_weapon: Optional Epitomized Path target weapon name or ID.
        target_character: Optional featured 5-star character name or ID.

    Returns:
        A dictionary describing the pull result (rarity, item,
        `is_featured`, and pull count info).
    """
    is_weapon = state["banner_type"] == "weapon"
    pool = loot_pool["weapon_banner" if is_weapon else "character_banner"]
    three_pool = loot_pool["3star_stuff"]

    state["pity_5"] += 1
    state["pity_4"] += 1
    pity_5 = state["pity_5"]
    pity_4 = state["pity_4"]

    if is_weapon:
        rate_5 = get_weapon_5star_rate(pity_5)
        rate_4 = get_weapon_4star_rate(pity_4)
    else:
        rate_5 = get_char_5star_rate(pity_5)
        rate_4 = get_char_4star_rate(pity_4)

    roll = rng.random()
    if roll < rate_5:
        if is_weapon:
            if target_weapon is None:
                first = pool["featured_5star"][0]
                target_weapon = first["name"] if isinstance(first, dict) else first
            item, is_featured = resolve_5_star_weapon(state, loot_pool, target_weapon, rng)
        else:
            item, is_featured = resolve_5_star_character(
                state,
                loot_pool,
                rng,
                target_character=target_character,
            )
        return {
            "rarity": 5,
            "item": item,
            "is_featured": is_featured,
            "pity_5": pity_5,
            "pity_4": pity_4,
        }

    if roll < rate_5 + rate_4:
        item, is_featured = resolve_4star(state, loot_pool, rng)
        return {
            "rarity": 4,
            "item": item,
            "is_featured": is_featured,
            "pity_5": pity_5,
            "pity_4": pity_4,
        }


    return {
        "rarity": 3,
        "item": pick_random_item(three_pool["filler_3star"], rng),
        "is_featured": False,
        "pity_5": pity_5,
        "pity_4": pity_4,
    }


def wish_ten(state: dict, loot_pool: dict, rng) -> list[dict]:
    """Executes ten consecutive pulls on the current banner.

    to mimic general Gacha pulling mechanics.

    Args:
        state: Mutable banner state dictionary.
        loot_pool: Validated loot pool dictionary.
        rng: Local `random.Random` instance.

    Returns:
        A list of 10 pull result dictionaries returned by `wish()`.
    """
    return [wish(state, loot_pool, rng) for _ in range(10)]


def simulate_until_goal(
    goal_config: dict,
    initial_state: dict,
    loot_pool: dict,
    rng,
) -> dict:
    """Simulates pulls until a target constellation/refinement goal is met.

    Loops `wish()` from a fresh copy of `initial_state` until the target
    is achieved (e.g., C2 featured character, or C0R1 by switching from
    Character Banner to Weapon Banner once the character drops).

    Args:
        goal_config: Target criteria such as desired featured character
            copies and/or weapon copies.
        initial_state: Starting pity/guarantee configuration copied per trial.
        loot_pool: Validated loot pool dictionary.
        rng: Local `random.Random` instance.

    Returns:
        Summary dictionary for the trial (e.g., total pulls spent, 50/50s
        won/lost, and Capturing Radiance triggers).
    """
    state = dict(initial_state)
    target_chars = goal_config.get("target_chars", 1)
    target_weapons = goal_config.get("target_weapons", 0)
    target_weapon = goal_config.get("target_weapon")
    max_pulls = goal_config.get("max_pulls")

    total_pulls = 0
    chars_obtained = 0
    weapons_obtained = 0
    fifty_fifty_won = 0
    fifty_fifty_lost = 0
    radiance_triggers = 0

    while chars_obtained < target_chars or weapons_obtained < target_weapons:
        if max_pulls is not None and total_pulls >= max_pulls:
            break

        if chars_obtained < target_chars:
            state["banner_type"] = "character"
            was_guaranteed = state["guaranteed_5"]
            result = wish(state, loot_pool, rng)
            total_pulls += 1

            if result["rarity"] == 5:
                if not was_guaranteed:
                    if result["is_featured"]:
                        if state.get("last_radiance", False):
                            radiance_triggers += 1
                        else:
                            fifty_fifty_won += 1
                    else:
                        fifty_fifty_lost += 1
                if result["is_featured"]:
                    chars_obtained += 1
        else:
            if state["banner_type"] != "weapon":
                state = create_banner_state("weapon")
            result = wish(state, loot_pool, rng, target_weapon=target_weapon)
            total_pulls += 1
            if result["rarity"] == 5 and result["is_featured"]:
                weapons_obtained += 1

    return {
        "total_pulls": total_pulls,
        "chars_obtained": chars_obtained,
        "weapons_obtained": weapons_obtained,
        "fifty_fifty_won": fifty_fifty_won,
        "fifty_fifty_lost": fifty_fifty_lost,
        "radiance_triggers": radiance_triggers,
        "goal_reached": chars_obtained >= target_chars and weapons_obtained >= target_weapons,
    }


def run_batch(
    num_trials: int,
    goal_config: dict,
    initial_state: dict,
    loot_pool: dict,
    seed: int | None = None,
) -> dict:
    """Runs a batch of Monte Carlo wish simulations for a single worker.

    Designed as the primary entry point invoked by AWS Lambda workers.
    Creates a seeded `random.Random` instance, executes `num_trials` runs
    of `simulate_until_goal()`, and aggregates pull counts into a compact
    frequency histogram to minimize S3/JSON payload size.

    Args:
        num_trials: Number of full goal simulations to execute in this chunk.
        goal_config: Target criteria passed to `simulate_until_goal()`.
        initial_state: Starting pity/guarantee configuration for each trial.
        loot_pool: Validated loot pool dictionary.
        seed: Optional integer seed for deterministic, reproducible batches.

    Returns:
        A dictionary containing the pull-count frequency histogram and
        summary statistics for this batch.
    """
    rng = random.Random(seed)
    histogram: dict[int, int] = {}
    total_pulls = 0
    min_pulls = None
    max_pulls = 0
    goals_reached = 0
    fifty_fifty_won = 0
    fifty_fifty_lost = 0
    radiance_triggers = 0

    for _ in range(num_trials):
        result = simulate_until_goal(goal_config, initial_state, loot_pool, rng)
        pulls = result["total_pulls"]
        histogram[pulls] = histogram.get(pulls, 0) + 1
        total_pulls += pulls
        if min_pulls is None or pulls < min_pulls:
            min_pulls = pulls
        if pulls > max_pulls:
            max_pulls = pulls
        if result["goal_reached"]:
            goals_reached += 1
        fifty_fifty_won += result["fifty_fifty_won"]
        fifty_fifty_lost += result["fifty_fifty_lost"]
        radiance_triggers += result["radiance_triggers"]

    return {
        "num_trials": num_trials,
        "histogram": histogram,
        "mean_pulls": total_pulls / num_trials if num_trials else 0.0,
        "min_pulls": min_pulls if min_pulls is not None else 0,
        "max_pulls": max_pulls,
        "goals_reached": goals_reached,
        "fifty_fifty_won": fifty_fifty_won,
        "fifty_fifty_lost": fifty_fifty_lost,
        "radiance_triggers": radiance_triggers,
    }


def main() -> None:
    print("Initialized")


if __name__ == "__main__":
    main()
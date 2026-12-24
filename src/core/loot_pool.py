

def load_loot_pool(filepath: str) -> dict:
    """ Loads and validates a loot pool from a JSON file.

    Makes sure required tiers exist (like limited 5-star/4-star, standard 5-star, and 3-star filler pool)

    Args:
        filepath: Path to the JSON file defining the banner loot pool.

    Returns:
        A validated dictionary mapping pool tier keys to the lists of item definitions.

    Raises:
        FIleNotFoundError: If the specified JSON file does not exist.
        ValueError: If the loot pool keys are missing/empty.

    """


def pick_random_item(pool_list: list, rng) -> dict | str:
    """ Selects a single item at random from a loot tier.

    Args:
        pool_list: Non-empty list of items belonging to a single rarity tier.
        rng: A local 'random.Random' instance used for selection.

    Returns:
        The randomly selected item (metadata dict or item name string).

    """
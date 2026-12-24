# All the luck stuff


def get_char_5star_rate(pity_5: int) -> float:
    """ Calculates the 5-star drop rate on the character event banner.
    Will be a flat rate from pulls 1-73, but starting from pulls 74-89
    there will be a linear soft_pity addition to the chances, all the way
    to 1.0 at 90 (i.e. guaranteed five star)

    Args:
        pity_5: 1-index pull count since the last 5-star drop.

    Returns:
        Probability of pulling a 5-star item as a float between 0.0 and 1.0.
    """

    pass

def get_char_4star_rate(pity_4: int) -> float:
    """ Calculates the 4-star drop rate on the character event banner.
    Will be a flat rate from pulls 1-8, increased chances at 9, and guaranteed at
    pull 10.

    Args:
        pity_4: 1-index pull count since the last 4-star drop.

    Returns:
        Probability of pulling a 4-star item as a float between 0.0 and 1.0.
    """

    pass


# Weapons

def get_weapon_5star_rate(pity_4: int) -> float:
    """ Calculates the 5-star drop rate on the weapon event banner.
    Will be a flat rate from pulls 1-62, but starting from pulls 63-79
    there will be a linear soft_pity addition to the chances, all the way
    to 1.0 at 80 (i.e. guaranteed five star)

    Args:
        pity_5: 1-index pull count since the last 5-star drop.

    Returns:
        Probability of pulling a 5-star item as a float between 0.0 and 1.0.
    """

    pass


def get_weapon_4star_rate(pity_4: int) -> float:
    """ Calculates the 4-star drop rate on the weapon event banner.
    Will be a flat rate from pulls 1-8, increased chances at 9, and guaranteed at
    pull 10.

    Args:
        pity_4: 1-index pull count since the last 4-star drop.

    Returns:
        Probability of pulling a 4-star item as a float between 0.0 and 1.0.
    """

    pass

def capturing_radiance_rate(consec_fifty_losses: int) -> float:
    """ Calculates the capturing radiance rate on a lost 50/50
    Scales the probability of converting a lost 50/50 into the 5-star
    unit on a banner based on the player's consecutive 50/50 loss counter.

    Args:
        consec_fifty_losses: Number of consecutive 50/50 losses

    Returns:
        Probability that capturing rttadiance triggers as a float between
        0.0 and 1.0.

    """

    pass
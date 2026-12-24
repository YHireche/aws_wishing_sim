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
    if pity_5 <= 73:
        return 0.006
    if pity_5 >= 90:
        return 1.0
    return min(1.0, 0.006 + 0.06 * (pity_5 - 73))


def get_char_4star_rate(pity_4: int) -> float:
    """ Calculates the 4-star drop rate on the character event banner.
    Will be a flat rate from pulls 1-8, increased chances at 9, and guaranteed at
    pull 10.

    Args:
        pity_4: 1-index pull count since the last 4-star drop.

    Returns:
        Probability of pulling a 4-star item as a float between 0.0 and 1.0.
    """
    if pity_4 <= 8:
        return 0.051
    if pity_4 == 9:
        return 0.561
    return 1.0


def get_weapon_5star_rate(pity_5: int) -> float:
    """ Calculates the 5-star drop rate on the weapon event banner.
    Will be a flat rate from pulls 1-62, but starting from pulls 63-79
    there will be a linear soft_pity addition to the chances, all the way
    to 1.0 at 80 (i.e. guaranteed five star)

    Args:
        pity_5: 1-index pull count since the last 5-star drop.

    Returns:
        Probability of pulling a 5-star item as a float between 0.0 and 1.0.
    """
    if pity_5 <= 62:
        return 0.007
    if pity_5 <= 73:
        return min(1.0, 0.007 + 0.07 * (pity_5 - 62))
    if pity_5 < 80:
        return min(1.0, 0.777 + 0.035 * (pity_5 - 73))
    return 1.0


def get_weapon_4star_rate(pity_4: int) -> float:
    """ Calculates the 4-star drop rate on the weapon event banner.
    Will be a flat rate from pulls 1-7, increased chances at 8 and 9, and
    guaranteed at pull 10.

    Args:
        pity_4: 1-index pull count since the last 4-star drop.

    Returns:
        Probability of pulling a 4-star item as a float between 0.0 and 1.0.
    """
    if pity_4 <= 7:
        return 0.06
    if pity_4 == 8:
        return 0.66
    if pity_4 == 9:
        return 0.96
    return 1.0


def capturing_radiance_rate(consec_fifty_losses: int) -> float:
    """ Calculates the capturing radiance rate on a lost 50/50
    Scales the probability of converting a lost 50/50 into the 5-star
    unit on a banner based on the player's consecutive 50/50 loss counter.

    Args:
        consec_fifty_losses: Number of consecutive 50/50 losses

    Returns:
        Probability that capturing radiance triggers as a float between
        0.0 and 1.0.

    """
    if consec_fifty_losses >= 3:
        return 1.0
    if consec_fifty_losses == 2:
        return 0.45
    return 0.00036
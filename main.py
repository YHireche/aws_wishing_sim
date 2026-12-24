import random

from src.core.gacha import create_banner_state, wish
from src.core.loot_pool import load_loot_pool


def format_counts(counts: dict[str, int]) -> str:
    if not counts:
        return "None"
    return ", ".join(f"{name} ({count})" for name, count in counts.items())


def choose_banner(prompt: str, allow_stop: bool = False) -> str:
    valid = {"character", "weapon"}
    if allow_stop:
        valid.add("stop")
    while True:
        choice = input(prompt).strip().lower()
        if choice in valid:
            return choice
        options = "character, weapon, or stop" if allow_stop else "character or weapon"
        print(f"Please enter {options}.")


def choose_target(banner_pool: dict, banner_type: str) -> str:
    options = [
        item["name"] if isinstance(item, dict) else item
        for item in banner_pool["featured_5star"]
    ]
    lookup = {name.lower(): name for name in options}
    label = "character" if banner_type == "character" else "weapon"
    print(f"Available featured {label}s: {', '.join(options)}")
    while True:
        choice = input(f"Which {label} do you want to pull for? ").strip().lower()
        if choice in lookup:
            return lookup[choice]
        print(f"Please choose one of: {', '.join(options)}")


def choose_num_pulls() -> int:
    while True:
        raw = input("How many pulls do you want to use? ").strip()
        if raw.isdigit() and int(raw) > 0:
            return int(raw)
        print("Please enter a positive whole number.")


def main() -> None:
    loot_pool = load_loot_pool("data/loot_pool.json")
    rng = random.Random()
    char_state = create_banner_state("character")
    weapon_state = create_banner_state("weapon")

    five_star_chars: dict[str, int] = {}
    four_star_chars: dict[str, int] = {}
    five_star_weapons: dict[str, int] = {}
    four_star_weapons: dict[str, int] = {}

    banner = choose_banner("Which banner do you want to pull on (character/weapon)? ")

    while banner != "stop":
        banner_key = "weapon_banner" if banner == "weapon" else "character_banner"
        if banner_key not in loot_pool:
            print(f"{banner_key} is not configured in data/loot_pool.json yet.")
            banner = choose_banner(
                "Keep pulling on which banner (character/weapon), or stop? ",
                allow_stop=True,
            )
            continue

        target = choose_target(loot_pool[banner_key], banner)
        num_pulls = choose_num_pulls()

        if banner == "character":
            state = char_state
        else:
            state = weapon_state

        for _ in range(num_pulls):
            if banner == "character":
                result = wish(state, loot_pool, rng, target_character=target)
            else:
                result = wish(state, loot_pool, rng, target_weapon=target)

            rarity = result["rarity"]
            if rarity < 4:
                continue

            item = result["item"]
            name = item["name"] if isinstance(item, dict) else item
            item_type = item.get("type", "weapon") if isinstance(item, dict) else (
                "weapon" if banner == "weapon" else "character"
            )

            if rarity == 5 and item_type == "character":
                five_star_chars[name] = five_star_chars.get(name, 0) + 1
            elif rarity == 4 and item_type == "character":
                four_star_chars[name] = four_star_chars.get(name, 0) + 1
            elif rarity == 5:
                five_star_weapons[name] = five_star_weapons.get(name, 0) + 1
            else:
                four_star_weapons[name] = four_star_weapons.get(name, 0) + 1

        banner = choose_banner(
            "Keep pulling on which banner (character/weapon), or stop? ",
            allow_stop=True,
        )

    print(f"Five star characters obtained: {format_counts(five_star_chars)}")
    print(f"Four star characters obtained: {format_counts(four_star_chars)}")
    print("-" * 70)
    print(f"Five star weapons obtained: {format_counts(five_star_weapons)}")
    print(f"Four star weapons obtained: {format_counts(four_star_weapons)}")


if __name__ == "__main__":
    main()
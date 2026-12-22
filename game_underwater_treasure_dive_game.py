"""Underwater Treasure Dive Game.

Manage oxygen and depth: deeper wrecks hold richer treasure but cost
more air, currents push you off course, and sharks guard the best loot.
"""
import random
from dataclasses import dataclass, field

SITES = [
    ("Sunken Galleon", 18, 400, 0.15),
    ("Coral Cave", 25, 650, 0.25),
    ("Pirate Vault", 35, 1100, 0.4),
    ("Ancient Temple", 45, 1800, 0.55),
    ("Abyssal Wreck", 60, 3000, 0.7),
    ("Shallow Reef", 10, 180, 0.05),
]
TREASURES = ["gold coins", "pearl necklace", "ruby", "ancient idol",
             "silver chalice", "emerald", "treasure map", "diamond"]


@dataclass
class Diver:
    name: str = "Shabd"
    oxygen: float = 100.0
    depth: int = 0
    gold: int = 0
    collected: list = field(default_factory=list)
    dives: int = 0
    close_calls: int = 0


def oxygen_cost(depth, minutes):
    """Air use rises with depth (pressure) roughly linearly."""
    return minutes * (1 + depth / 20)


def dive_to_site(diver, site, rng, minutes=6):
    name, depth, value, danger = site
    diver.dives += 1
    descent = oxygen_cost(depth, depth / 10)
    bottom = oxygen_cost(depth, minutes)
    ascent = oxygen_cost(depth / 2, depth / 10)
    total = descent + bottom + ascent
    log = [f"Diving to {name} ({depth}m), estimated air cost {total:.0f}"]
    if total > diver.oxygen:
        log.append("  Not enough oxygen - dive aborted for safety.")
        return log
    diver.oxygen -= total
    diver.depth = depth
    current = rng.random()
    if current < 0.2:
        extra = rng.randint(3, 8)
        diver.oxygen -= extra
        log.append(f"  Strong current! Extra {extra} oxygen burned.")
    if rng.random() < danger:
        if rng.random() < 0.6:
            log.append("  Shark encounter - escaped, dropped some loot!")
            value = int(value * 0.5)
        else:
            diver.close_calls += 1
            diver.oxygen -= 10
            log.append("  Shark attack! Emergency ascent, -10 oxygen.")
            diver.depth = 0
            return log
    found = rng.sample(TREASURES, k=rng.randint(1, 3))
    loot = int(value * rng.uniform(0.7, 1.3))
    diver.gold += loot
    diver.collected.extend(found)
    diver.depth = 0
    log.append(f"  Found {', '.join(found)} worth {loot} gold. "
               f"Oxygen left {diver.oxygen:.0f}")
    return log


def refill(diver, cost=50):
    if diver.gold < cost:
        return "Cannot afford an oxygen refill!"
    diver.gold -= cost
    diver.oxygen = 100.0
    return f"Oxygen refilled for {cost} gold."


def expected_value(site):
    """Risk-adjusted value per oxygen unit, for planning dives."""
    name, depth, value, danger = site
    air = oxygen_cost(depth, depth / 10) + oxygen_cost(depth, 6) + oxygen_cost(depth / 2, depth / 10)
    return round(value * (1 - danger * 0.5) / air, 1)


def plan_day(diver, seed=42):
    rng = random.Random(seed)
    ranked = sorted(SITES, key=expected_value, reverse=True)
    print("Site ranking by risk-adjusted gold per oxygen:")
    for site in ranked:
        print(f"  {site[0]} ({site[1]}m): {expected_value(site)} gold/air")
    print()
    for site in ranked:
        for line in dive_to_site(diver, site, rng):
            print(line)
        if diver.oxygen < 35:
            print(refill(diver))
    return diver


if __name__ == "__main__":
    diver = Diver()
    plan_day(diver, seed=17)
    print(f"\nDives: {diver.dives} | Gold: {diver.gold} | "
          f"Close calls: {diver.close_calls} | Oxygen: {diver.oxygen:.0f}")
    print("Collection:", ", ".join(sorted(set(diver.collected))))

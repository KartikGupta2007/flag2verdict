"""How large a gain can 12 held-out deals detect? Simulated, with assumed rates and assumed variation between deals.

The test in the proposal: on net use (material use minus over-warning), the ledger must beat each of three other
conditions with a paired 95 percent t interval over deals above zero, and its average material use may not be more
than 5 points below any of them. Results are pooled over four models.
"""
import random

DEALS, MODELS, MATERIAL, SMALL, OTHERS = 12, 4, 16, 24, 3
USE, WARN, MARGIN = 0.70, 0.40, 0.05  # assumed starting rates until the midpoint
T_CRIT = 2.201  # two-sided 95 percent t value, 11 degrees of freedom


def share(p, n, rng):
    p = min(max(p, 0.0), 1.0)
    return sum(rng.random() < p for _ in range(n)) / n


def passes(gain, spread, from_use, rng):
    """One simulated study. `from_use` is the part of the gain that comes from more material use."""
    use_gap, net_gap = [[] for _ in range(OTHERS)], [[] for _ in range(OTHERS)]
    for _ in range(DEALS):
        g = rng.gauss(gain, spread)  # the true gain varies between deals
        use = share(USE + g * from_use, MODELS * MATERIAL, rng)
        warn = share(WARN - g * (1 - from_use), MODELS * SMALL, rng)
        for k in range(OTHERS):
            u, w = share(USE, MODELS * MATERIAL, rng), share(WARN, MODELS * SMALL, rng)
            use_gap[k].append(use - u)
            net_gap[k].append((use - warn) - (u - w))
    for u, d in zip(use_gap, net_gap):
        mean = sum(d) / DEALS
        sd = (sum((x - mean) ** 2 for x in d) / (DEALS - 1)) ** 0.5
        if mean - T_CRIT * sd / DEALS ** 0.5 <= 0 or sum(u) / DEALS < -MARGIN:
            return False
    return True


if __name__ == "__main__":
    rng, runs = random.Random(7), 1500
    print("share of simulated studies that pass the full test")
    for from_use in (0.5, 0.0):
        for spread in (0.10, 0.15, 0.20):
            print(f"part of gain from material use {from_use:.0%}, spread {spread:.2f}: " + "  ".join(
                f"gain {g:.0%}: {sum(passes(g, spread, from_use, rng) for _ in range(runs)) / runs:.0%}"
                for g in (0, .10, .15, .20, .25)))

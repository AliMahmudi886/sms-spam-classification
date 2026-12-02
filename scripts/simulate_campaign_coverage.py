"""Measure coverage of the campaign pilot's interval on synthetic paired outcomes."""

import numpy as np

from scripts.audit_campaign_pilot import campaign_half_width, has_campaign_support


REPLICATES = 20_000
SEED = 42017


def simulate(rng, sizes, discordance, effect, dependence):
    """Use shared campaign shocks with opposite signs in the two bands."""
    campaigns = len(sizes)
    repeats = np.count_nonzero(sizes > 1)
    if not has_campaign_support(campaigns, repeats):
        return 0, 0, float("nan")

    shock = rng.choice([-dependence, dependence], size=(REPLICATES, campaigns))
    totals = []
    independent_variance = np.zeros(REPLICATES)
    n = sizes.sum()
    for mean in (effect / 2 + shock, -effect / 2 - shock):
        discordant = rng.binomial(sizes, discordance, size=shock.shape)
        plus = rng.binomial(discordant, (1 + mean / discordance) / 2)
        paired_sum = 2 * plus - discordant
        average = paired_sum.sum(axis=1) / n
        totals.append((average, (paired_sum - average[:, None] * sizes) / n))
        independent_variance += (discordant.sum(axis=1) - n * average**2) / ((n - 1) * n)

    (short, short_scores), (medium, medium_scores) = totals
    half_width, variance = campaign_half_width(short_scores - medium_scores)
    issued = (variance > 0) & (independent_variance > 0)
    covered = issued & (np.abs(short - medium - effect) <= half_width)
    return issued.sum(), covered.sum(), np.median(half_width[issued]) * 100


def main():
    rng = np.random.default_rng(SEED)
    print(f"Seed={SEED}, replicates per scenario={REPLICATES}")
    print("| Campaigns | Sizes per band | Outcome setting | Issued | Coverage given issued | Covered / all | Median half-width (pp) |")
    print("|---:|---|---|---:|---:|---:|---:|")
    layouts = [
        ("5 each", np.full(10, 5)),
        ("1 each", np.ones(20, dtype=int)),
        *((f"{m} each", np.full(k, m)) for k in (20, 40, 80) for m in (2, 10)),
        *((f"{5 * (k - 1)} + {k - 1} × 5", np.array([5 * (k - 1)] + [5] * (k - 1)))
          for k in (20, 40, 80)),
    ]
    settings = [
        ("Independent", 0.30, 0.10, 0.0),
        ("Clustered", 0.30, 0.10, 0.20),
        ("Rare clustered", 0.02, 0.02, 0.01),
    ]
    for label, sizes in layouts:
        for setting, discordance, effect, dependence in settings:
            issued, covered, half_width = simulate(rng, sizes, discordance, effect, dependence)
            conditional = f"{covered / issued:.2%}" if issued else "—"
            width = f"{half_width:.2f}" if issued else "—"
            print(f"| {len(sizes)} | {label} | {setting} | {issued:,} | {conditional} | "
                  f"{covered / REPLICATES:.2%} | {width} |")


if __name__ == "__main__":
    main()

"""Summarize paired flags and campaign dependence on an approved positive-only pilot."""

import argparse
import hashlib
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t

from scripts.audit_external_sms import UCI_REVIEW_THRESHOLDS, template_key
from scripts.audit_length_errors import BANDS
from src.pipeline import load_messages, make_models


MIN_CAMPAIGNS = 20
MIN_REPEAT_CAMPAIGNS = 10
TARGET_HALF_WIDTH = 0.10
PRIMARY_POSITIVE_FLOOR = 200


def has_campaign_support(campaigns, repeated_campaigns):
    return campaigns >= MIN_CAMPAIGNS and repeated_campaigns >= MIN_REPEAT_CAMPAIGNS


def campaign_half_width(contributions):
    """Return the nominal 95% half-width, with campaigns on the last axis."""
    k = contributions.shape[-1]
    variance = k / (k - 1) * np.square(contributions).sum(axis=-1)
    return t.ppf(0.975, df=k - 1) * np.sqrt(variance), variance


def load_pilot(path):
    """Read the minimal, redacted schema and reject ambiguous input."""
    data = pd.read_csv(path, dtype="string", keep_default_na=False)
    if set(data.columns) != {"text", "campaign_id", "original_length"}:
        raise ValueError("Expected exactly text, campaign_id, and original_length columns.")
    if data.empty or data.text.str.strip().eq("").any() or data.campaign_id.str.strip().eq("").any():
        raise ValueError("The pilot must contain nonblank text and campaign IDs.")
    if not data.original_length.str.fullmatch(r"[1-9][0-9]*").all():
        raise ValueError("original_length must contain positive integer Unicode lengths.")
    data["original_length"] = data.original_length.astype(int)
    data["campaign_id"] = data.campaign_id.str.strip()
    return data


def band_summary(group, band):
    """Return campaign totals and a descriptive unequal-size one-way ICC."""
    stats = group.groupby("campaign_id").difference.agg(["sum", "size", "mean"])
    n = len(group)
    k = len(stats)
    repeats = int(stats["size"].gt(1).sum())
    mean = group.difference.mean()
    print(f"{band}: n={n}, campaigns={k}, repeated campaigns={repeats}")
    print(f"  NB only={int(group.difference.eq(1).sum())}, "
          f"LR only={int(group.difference.eq(-1).sum())}, "
          f"discordance={group.difference.ne(0).mean():.2%}, NB minus LR={100 * mean:.2f} pp")
    if not has_campaign_support(k, repeats):
        print("  Descriptive campaign ICC unavailable: insufficient campaign support.")
        return stats, mean, repeats
    if n > k:
        between = (stats["size"] * (stats["mean"] - mean) ** 2).sum() / (k - 1)
        fitted = group.campaign_id.map(stats["mean"])
        within = ((group.difference - fitted) ** 2).sum() / (n - k)
        effective_size = (n - (stats["size"] ** 2).sum() / n) / (k - 1)
        denominator = between + (effective_size - 1) * within
        if denominator > 0:
            print(f"  Descriptive campaign ICC={(between - within) / denominator:.4f}")
            return stats, mean, repeats
    print("  Descriptive campaign ICC unavailable")
    return stats, mean, repeats


def report_contrast(short, medium):
    cohorts = (short, medium)
    summaries = [band_summary(group, band) for group, band in zip(cohorts, ("Short", "Medium"))]
    means = [summary[1] for summary in summaries]
    print(f"Short-minus-medium paired contrast: {100 * (means[0] - means[1]):.2f} pp")
    if any(not has_campaign_support(len(stats), repeats)
           for stats, _, repeats in summaries):
        print("Cluster interval and sample update unavailable: insufficient campaign support.")
        return

    # Align contributions by campaign before subtraction to retain cross-band covariance.
    contributions = [(stats["sum"] - stats["size"] * mean) / len(group)
                     for group, (stats, mean, _) in zip(cohorts, summaries)]
    joint = pd.concat(contributions, axis=1).fillna(0)
    k = len(joint)
    half_width, cluster_variance = campaign_half_width((joint.iloc[:, 0] - joint.iloc[:, 1]).to_numpy())
    independent_variance = sum(group.difference.var(ddof=1) / len(group) for group in cohorts)
    print("Campaigns shared by both bands:", len(contributions[0].index.intersection(contributions[1].index)))
    if cluster_variance <= 0 or independent_variance <= 0:
        print("Cluster interval and sample update unavailable: degenerate variance.")
        return
    contrast = means[0] - means[1]
    print(f"Approximate campaign-cluster 95% interval: "
          f"[{100 * (contrast - half_width):.2f}, {100 * (contrast + half_width):.2f}] pp")
    design_effect = cluster_variance / independent_variance
    print(f"Contrast variance ratio (clustered / independent): {design_effect:.3f}")
    # Plan balanced bands using observed discordance with conservative zero mean differences.
    discordance = sum(group.difference.ne(0).mean() for group in cohorts)
    target = math.ceil(t.ppf(0.975, df=k - 1) ** 2 * discordance
                       * max(1.0, design_effect) / TARGET_HALF_WIDTH ** 2)
    print(f"Pilot-based planning target per band: {max(PRIMARY_POSITIVE_FLOOR, target)} positives "
          f"(paired precision calculation before primary floor: {target})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    data = load_pilot(args.csv)
    print("Pilot SHA-256:", hashlib.sha256(args.csv.read_bytes()).hexdigest())
    train, _ = load_messages()
    overlap = data.text.map(template_key).isin(set(train.text.map(template_key)))
    print("UCI template matches excluded:", int(overlap.sum()))
    data = data.loc[~overlap].copy()
    data = data.loc[data.original_length.le(BANDS[1][2])].copy()
    short = data.original_length.le(BANDS[0][2])
    if not short.any() or short.all():
        print("Paired contrast unavailable: at least one primary band is empty.")
        return
    flags = {}
    models = make_models()
    for name, threshold in UCI_REVIEW_THRESHOLDS.items():
        model = models[name].fit(train.text, train.label)
        spam_column = list(model.classes_).index("spam")
        flags[name] = (model.predict_proba(data.text)[:, spam_column] >= threshold).astype(int)
    data["difference"] = flags["Multinomial Naive Bayes"] - flags["Logistic Regression"]
    report_contrast(data.loc[short], data.loc[~short])


if __name__ == "__main__":
    main()

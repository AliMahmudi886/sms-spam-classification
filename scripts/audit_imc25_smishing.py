"""Measure positive-class transfer on the pinned IMC 2025 English subset."""

import hashlib
import sys
from pathlib import Path

import pandas as pd

from scripts.audit_external_sms import normalize
from scripts.audit_length_errors import BANDS
from src.pipeline import load_messages, make_models


def main(path):
    checksum = "1bbd1e9e82c3ea023112207b80da268a5c4a07d2353c2b0898360ab037fa9a64"
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError("Unexpected IMC 2025 CSV checksum")
    data = pd.read_csv(path, usecols=["text", "language", "scam_type"])
    english = data.loc[data.language.eq("English"), "text"]
    text = english.dropna()
    text = text[text.str.strip().ne("")].drop_duplicates()
    train, _ = load_messages()
    exact = text.isin(set(train.text))
    overlap = text.map(normalize).isin(set(train.text.map(normalize)))
    print("English, distinct nonblank, exact overlap, normalized overlap:",
          len(english), len(text), int(exact.sum()), int(overlap.sum()))
    text = text[~overlap]
    model = make_models()["Logistic Regression"].fit(train.text, train.label)
    features = model.named_steps["tfidf"].transform(text)
    prediction = pd.Series(model.named_steps["classifier"].predict(features), index=text.index)
    has_features = pd.Series(features.getnnz(axis=1) > 0, index=text.index)
    lengths = text.str.len()
    first_normalized = ~text.map(normalize).duplicated()
    for label, included in (
        ("Exact deduplication", text.notna()),
        ("Normalized deduplication (first released row)", first_normalized),
    ):
        print(label)
        for band, lower, upper in BANDS:
            mask = included & lengths.ge(lower)
            if upper is not None:
                mask &= lengths.le(upper)
            print(band, int(prediction[mask].eq("spam").sum()), int(mask.sum()))
            if label == "Exact deduplication":
                covered = mask & has_features
                empty = mask & ~has_features
                print("  With features (flagged, total):",
                      int(prediction[covered].eq("spam").sum()), int(covered.sum()))
                print("  Without features (flagged, total):",
                      int(prediction[empty].eq("spam").sum()), int(empty.sum()))

    # Compare length bands after giving both bands the same category mix.
    groups = pd.DataFrame({
        "category": data.loc[text.index, "scam_type"],
        "short": lengths.le(BANDS[0][2]),
        "flagged": prediction.eq("spam"),
    })
    groups = groups[lengths.le(BANDS[1][2])]
    table = groups.groupby(["category", "short"]).flagged.agg(["sum", "size"]).unstack(fill_value=0)
    eligible = table[(table["size"][True] >= 100) & (table["size"][False] >= 100)]
    print("Categories with at least 100 reports in each band:", len(eligible))
    if not eligible.empty:
        sizes = eligible["size"]
        rates = eligible["sum"] / sizes
        weights = sizes.sum(axis=1)
        print("Eligible support (short, medium):", int(sizes[True].sum()), int(sizes[False].sum()))
        print("Categories with lower short flagged share:", int((rates[True] < rates[False]).sum()))
        print("Category-standardized flagged shares (short, medium):",
              f"{(rates[True] * weights).sum() / weights.sum():.4%}",
              f"{(rates[False] * weights).sum() / weights.sum():.4%}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

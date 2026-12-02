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
    data = pd.read_csv(path, usecols=["text", "language"])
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
    prediction = pd.Series(model.predict(text), index=text.index)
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


if __name__ == "__main__":
    main(Path(sys.argv[1]))

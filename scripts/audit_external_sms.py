"""Audit overlap and evaluate frozen UCI Logistic Regression on Mendeley V1."""

import argparse
import hashlib
import re
import unicodedata
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

from scripts.audit_length_errors import BANDS, counts
from src.pipeline import load_messages, make_models


SHA256 = "9bbf3188fdad81495d8e82825648b9b63b53fc86841a3d26c02629990b233cc3"
UCI_REVIEW_THRESHOLDS = {
    "Multinomial Naive Bayes": 0.15705442923367041,
    "Logistic Regression": 0.44011606117389751,
}


def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def template_key(text):
    return re.sub(r"\d+", "<number>", normalize(text))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SHA256:
        parser.error("Archive checksum differs from the Mendeley V1 record.")
    with ZipFile(args.archive) as archive, archive.open("Dataset_5971.csv") as csv:
        data = pd.read_csv(csv, usecols=["TEXT", "LABEL"], encoding="cp1252")
    data = data.rename(columns={"TEXT": "text", "LABEL": "label"})
    data["label"] = data.label.str.strip().str.casefold()
    print("Source labels:", data.label.value_counts(dropna=False).to_dict())
    data = data[data.label.isin(["ham", "spam"]) & data.text.notna()].copy()
    conflicts = data.groupby("text").label.transform("nunique").gt(1)
    print("Exact label-conflict rows:", int(conflicts.sum()))
    data = data[~conflicts].drop_duplicates("text").copy()
    train, _ = load_messages()
    exact = data.text.isin(set(train.text))
    normalized = data.text.map(normalize).isin(set(train.text.map(normalize)))
    for name, mask in (("Exact", exact), ("Normalized including exact", normalized)):
        print(name, data.loc[mask, "label"].value_counts().to_dict())
    data = data[~normalized].copy()
    model = make_models()["Logistic Regression"].fit(train.text, train.label)
    data["prediction"] = model.predict(data.text)
    length = data.text.str.len()
    for label, lower, upper in BANDS:
        subset = data[length.ge(lower) & (length.le(upper) if upper is not None else True)]
        print(label, "(TN, FP, FN, TP):", counts(subset))


if __name__ == "__main__":
    main()

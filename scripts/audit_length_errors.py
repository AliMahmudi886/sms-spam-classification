"""Report classification errors by natural SMS text length."""

import argparse

from sklearn.base import clone
from sklearn.model_selection import StratifiedKFold

from src.pipeline import load_messages, make_models, rule_baseline_predict
from src.train import N_SPLITS, RANDOM_STATE


BANDS = (("Short (0–80)", 0, 80), ("Medium (81–160)", 81, 160), ("Long (161+)", 161, None))


def counts(rows):
    return tuple(
        int(((rows.label == actual) & (rows.prediction == predicted)).sum())
        for actual, predicted in (("ham", "ham"), ("ham", "spam"), ("spam", "ham"), ("spam", "spam"))
    )


def predict_by_fold(data, method):
    model_name = "Multinomial Naive Bayes" if method == "naive-bayes" else "Logistic Regression"
    model = None if method == "rules" else make_models()[model_name]
    splitter = StratifiedKFold(n_splits=N_SPLITS, shuffle=True, random_state=RANDOM_STATE)
    for fold, (train_idx, valid_idx) in enumerate(splitter.split(data.text, data.label), 1):
        train, valid = data.iloc[train_idx], data.iloc[valid_idx]
        if model is None:
            predictions = rule_baseline_predict(valid.text)
        else:
            fitted = clone(model).fit(train.text, train.label)
            predictions = fitted.predict(valid.text)
        data.loc[valid.index, "prediction"] = predictions
        data.loc[valid.index, "fold"] = fold


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    methods = ("logistic", "naive-bayes", "rules")
    parser.add_argument("--model", choices=methods, default="logistic")
    parser.add_argument("--overlap", action="store_true", help="report joint detections on short spam")
    args = parser.parse_args()
    data, _ = load_messages()
    data["length"] = data.text.str.len()
    data["prediction"] = ""
    data["fold"] = 0
    if args.overlap:
        short_messages = data.loc[data.length.le(BANDS[0][2]), ["label"]].copy()
        for method in methods:
            predict_by_fold(data, method)
            short_messages[method] = data.loc[short_messages.index, "prediction"].eq("spam")
        short_spam = short_messages[short_messages.label.eq("spam")]
        print(short_spam.groupby(list(methods)).size().rename("messages").to_string())
        for name, detected in (
            ("Logistic Regression", short_messages["logistic"]),
            ("Any of the three methods", short_messages[list(methods)].any(axis=1)),
        ):
            print(f"{name}: TP={sum(detected & short_messages.label.eq('spam'))}, "
                  f"FP={sum(detected & short_messages.label.eq('ham'))}")
        return

    predict_by_fold(data, args.model)
    print("Overall (TN, FP, FN, TP):", counts(data))
    print("| Length | Ham | Spam | FP | FN | Spam recall | Recall range across folds |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for label, lower, upper in BANDS:
        subset = data[data.length.ge(lower)]
        if upper is not None:
            subset = subset[subset.length.le(upper)]
        tn, fp, fn, tp = counts(subset)
        fold_recall = []
        for _, rows in subset.groupby("fold"):
            _, _, fold_fn, fold_tp = counts(rows)
            if fold_fn + fold_tp:
                fold_recall.append(fold_tp / (fold_fn + fold_tp))
        spread = f"{min(fold_recall):.1%}–{max(fold_recall):.1%}" if fold_recall else "N/A"
        recall = f"{tp / (tp + fn):.1%}" if tp + fn else "N/A"
        print(f"| {label} | {tn + fp} | {tp + fn} | {fp} | {fn} | {recall} | {spread} |")


if __name__ == "__main__":
    main()

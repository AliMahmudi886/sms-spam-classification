# IMC 2025 English smishing transfer check

The [pinned author release](https://github.com/reportsmishing/Smishing-Dataset-IMC25/tree/a6175560b57387199871e51fbef6bc523d2516b4) declares CC BY 4.0. Agarwal et al. compiled the collection from public smishing reports. [Original paper](https://doi.org/10.1145/3730567.3764431)

The evaluation used original text from rows labeled English. Of 22,078 English rows, 15,969 distinct nonblank texts remained. There were zero exact matches to the UCI training data and zero matches after NFKC normalization, case folding, and whitespace collapse. This check can miss related templates. The UCI Logistic Regression pipeline was trained on UCI only and used its default prediction rule.

| Released text length (Unicode code points) | Reported smishing messages | Predicted spam | Flagged share |
|---|---:|---:|---:|
| Up to 80 | 1,792 | 57 | 3.2% |
| 81–160 | 9,821 | 566 | 5.8% |
| 161+ | 4,356 | 545 | 12.5% |

This positive-class transfer check measures how often a spam classifier flags reported smishing. It lacks legitimate controls, so false-alarm rates, precision, and binary F1 are unavailable. Length describes the released text, which may differ from the original message because of extraction or pseudonymization. The estimates are descriptive and may reflect reporting bias or related campaigns.

Download the [pinned CSV](https://raw.githubusercontent.com/reportsmishing/Smishing-Dataset-IMC25/a6175560b57387199871e51fbef6bc523d2516b4/dataset/final_dataset_output.csv) to the ignored raw-data directory. Run `python -m scripts.audit_imc25_smishing data/raw/imc25.csv` with the usual UCI setup. The script verifies the CSV hash and prints aggregate counts.

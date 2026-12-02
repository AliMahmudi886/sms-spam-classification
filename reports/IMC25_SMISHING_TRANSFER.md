# IMC 2025 English smishing transfer check

The [pinned author release](https://github.com/reportsmishing/Smishing-Dataset-IMC25/tree/a6175560b57387199871e51fbef6bc523d2516b4) declares CC BY 4.0. Agarwal et al. compiled the collection from public smishing reports. [Original paper](https://doi.org/10.1145/3730567.3764431)

The evaluation used original text from rows labeled English. Of 22,078 English rows, 15,969 distinct nonblank texts remained. There were zero exact matches to the UCI training data and zero matches after NFKC normalization, case folding, and whitespace collapse. This check can miss related templates. The UCI Logistic Regression pipeline was trained on UCI only and used its default prediction rule.

| Released text length (Unicode code points) | Reported smishing messages | Predicted spam | Flagged share |
|---|---:|---:|---:|
| Up to 80 | 1,792 | 57 | 3.2% |
| 81–160 | 9,821 | 566 | 5.8% |
| 161+ | 4,356 | 545 | 12.5% |

This positive-class transfer check measures how often a spam classifier flags reported smishing. It lacks legitimate controls, so false-alarm rates, precision, and binary F1 are unavailable. Length describes the released text, which may differ from the original message because of extraction or pseudonymization. The estimates are descriptive and may reflect reporting bias or related campaigns.

## Sensitivity to internal deduplication

We repeated the analysis after grouping texts by NFKC normalization, case folding, and collapsed whitespace. We retained the first row in release order for each group and used that row's original text and length. This removed 439 additional rows and left 15,530 texts.

| Released text length | Predicted spam / retained | Flagged share |
|---|---:|---:|
| Up to 80 | 56 / 1,772 | 3.2% |
| 81–160 | 557 / 9,511 | 5.9% |
| 161+ | 537 / 4,247 | 12.6% |

The short-band flagged share remained below the medium-band share. The gap was 2.6 percentage points with exact deduplication and 2.7 points with normalized deduplication, calculated before rounding. Related campaign templates may survive both procedures.

Download the [pinned CSV](https://raw.githubusercontent.com/reportsmishing/Smishing-Dataset-IMC25/a6175560b57387199871e51fbef6bc523d2516b4/dataset/final_dataset_output.csv) to the ignored raw-data directory. Run `python -m scripts.audit_imc25_smishing data/raw/imc25.csv` with the usual UCI setup. The script verifies the CSV hash and prints aggregate counts for both deduplication rules.

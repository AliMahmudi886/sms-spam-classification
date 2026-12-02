# IMC 2025 English smishing transfer check

The [pinned author release](https://github.com/reportsmishing/Smishing-Dataset-IMC25/tree/a6175560b57387199871e51fbef6bc523d2516b4) declares CC BY 4.0. Agarwal et al. compiled the collection from public smishing reports. [Original paper](https://doi.org/10.1145/3730567.3764431)

The evaluation used original text from rows labeled English. Of 22,078 English rows, 15,969 distinct nonblank texts remained. There were zero exact matches to the UCI training data and zero matches after NFKC normalization, case folding, and whitespace collapse. This check can miss related templates. The UCI Logistic Regression pipeline was trained on UCI only and used its default prediction rule.

| Released text length (Unicode code points) | Reported smishing messages | Predicted spam | Flagged share |
|---|---:|---:|---:|
| Up to 80 | 1,792 | 57 | 3.2% |
| 81–160 | 9,821 | 566 | 5.8% |
| 161+ | 4,356 | 545 | 12.5% |

This positive-class transfer check measures how often a spam classifier flags reported smishing. It lacks legitimate controls, so false-alarm rates, precision, and binary F1 are unavailable. Length describes the released text, which may differ from the original message because of extraction or pseudonymization. The estimates are descriptive and may reflect reporting bias or related campaigns.

## Comparison with Multinomial Naive Bayes

We fit the repository's existing Multinomial Naive Bayes pipeline on deduplicated UCI and used its default prediction rule on the same IMC cohort.

| Released text length | Logistic Regression flagged | Naive Bayes flagged |
|---|---:|---:|
| Up to 80 | 57/1,792 (3.18%) | 15/1,792 (0.84%) |
| 81–160 | 566/9,821 (5.76%) | 32/9,821 (0.33%) |
| 161+ | 545/4,356 (12.51%) | 9/4,356 (0.21%) |

Naive Bayes flagged fewer reports in every band than Logistic Regression. Its short-band share exceeded its medium-band share, reversing the ordering observed for Logistic Regression. This shows that the direction of the IMC length pattern depends on the fitted classifier and its default decision rule. The baseline flagged only 56 reports in total. The positive-only cohort leaves false-alarm rates unavailable for both models.

### Comparison at matched flag budgets

We ranked the same 15,969 reports by each fitted model's spam score and compared the top 56 and top 1,168 reports. These exploratory budgets are the counts flagged by Naive Bayes and Logistic Regression at their defaults on this cohort. No score ties crossed either cutoff for either model.

| Budget | Model | Short flagged (of 1,792) | Medium flagged (of 9,821) | Long flagged (of 4,356) |
|---:|---|---:|---:|---:|
| 56 | Logistic Regression | 4 | 24 | 28 |
| 56 | Naive Bayes | 15 | 32 | 9 |
| 1,168 | Logistic Regression | 57 | 566 | 545 |
| 1,168 | Naive Bayes | 255 | 666 | 247 |

At both matched budgets, the short-band flagged share was below the medium-band share for Logistic Regression and above it for Naive Bayes. The difference in ordering therefore persists at the two common budgets studied. Budgets were chosen using this cohort's predictions. The positive-only cohort cannot establish performance at an equal false-alarm rate or support a deployment threshold.

## Sensitivity to internal deduplication

### Length cutoff sensitivity

Using the exactly deduplicated cohort and fixed model predictions, we varied the short cutoff and defined the adjacent medium band as cutoff + 1 through 160 Unicode code points.

| Short cutoff | Short flagged | Medium flagged | Gap (percentage points) |
|---|---:|---:|---:|
| 60 | 24/945 (2.54%) | 599/10668 (5.61%) | 3.08 |
| 80 | 57/1792 (3.18%) | 566/9821 (5.76%) | 2.58 |
| 100 | 99/3303 (3.00%) | 524/8310 (6.31%) | 3.31 |

The short group had a lower flagged share at all three cutoffs. This is a descriptive sensitivity check on the same reports. The groups change with the cutoff.

### Coverage of the fitted TF-IDF vocabulary

On the exactly deduplicated cohort, we counted nonzero TF-IDF features using the vectorizer fitted on UCI. All 50 zero-feature texts received the ham label.

| Released text length | Zero-feature texts | Flagged among texts with features |
|---|---:|---:|
| Up to 80 | 40 / 1,792 (2.23%) | 57 / 1,752 (3.25%) |
| 81–160 | 7 / 9,821 (0.07%) | 566 / 9,814 (5.77%) |
| 161+ | 3 / 4,356 (0.07%) | 545 / 4,353 (12.52%) |

With zero-feature texts excluded, the short-to-medium gap was 2.51 percentage points, compared with 2.58 points in the full cohort. The gap therefore persists among messages with at least one recognized feature. This check measures feature presence only. It leaves open how feature identity, model weights, or campaign composition affect the predictions.

### Normalized text matches

We repeated the analysis after grouping texts by NFKC normalization, case folding, and collapsed whitespace. We retained the first row in release order for each group and used that row's original text and length. This removed 439 additional rows and left 15,530 texts.

| Released text length | Predicted spam / retained | Flagged share |
|---|---:|---:|
| Up to 80 | 56 / 1,772 | 3.2% |
| 81–160 | 557 / 9,511 | 5.9% |
| 161+ | 537 / 4,247 | 12.6% |

The short-band flagged share remained below the medium-band share. The gap was 2.6 percentage points with exact deduplication and 2.7 points with normalized deduplication, calculated before rounding. Related campaign templates may survive both procedures.

## Sensitivity to scam category mix

On the exactly deduplicated cohort, we grouped short and medium reports by the released `scam_type` value. We kept four groups with at least 100 reports in each band, covering 1,511 short and 8,287 medium reports. Each group had a lower flagged share in the short band. To compare the bands at the same category mix, we weighted each group's band-specific rates by that group's combined short and medium support. The resulting flagged shares were **2.42% for short** and **5.42% for medium**, a gap of 3.01 percentage points before rounding the rates.

This exploratory comparison applies to the four eligible group values. It addresses differences in the mix of those values. Campaign composition and other within-group differences remain possible explanations.

## Sensitivity to released sender categories

The temporal coverage audit found valid ISO calendar date prefixes in 15 of 1,792 short reports, 63 of 9,821 medium reports, and 26 of 4,356 long reports. The released time field also contains clock times and relative expressions. This audit used a strict prefix rule and may miss dates in other formats. The 78 dated short and medium reports under that rule are insufficient for a representative monthly comparison. Such a comparison would require a reliable calendar date field with broader coverage and a documented meaning, such as report date or receipt date.

The released `sender_id` column has three distinct nonmissing values, including email and alphanumeric. We treated these as category values. Individual sender and campaign identifiers were unavailable for this comparison. All three category values occurred in both the short and medium bands, covering 967 short and 4,968 medium reports after exact text deduplication. We excluded missing or blank values. The flagged share was lower for short reports in each category. Weighting each category equally gave flagged shares of 2.50% for short and 7.39% for medium reports. This descriptive comparison covers records with a category in both bands and leaves within-category dependence unresolved.

Download the [pinned CSV](https://raw.githubusercontent.com/reportsmishing/Smishing-Dataset-IMC25/a6175560b57387199871e51fbef6bc523d2516b4/dataset/final_dataset_output.csv) to the ignored raw-data directory. Run `python -m scripts.audit_imc25_smishing data/raw/imc25.csv` with the usual UCI setup. The script verifies the CSV hash and prints aggregate counts for both deduplication rules.

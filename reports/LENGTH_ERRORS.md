# Supplementary error analysis by message length

## Comparison across methods

All methods used the same validation messages and length bands. Naive Bayes was refit in each training fold. The fixed rules were applied directly to each validation fold.

| Method | Short spam recall | Medium spam recall | Long spam recall | False positives (short / medium / long) |
|---|---:|---:|---:|---:|
| Fixed rules | 9/47 (19.1%) | 345/553 (62.4%) | 32/53 (60.4%) | 53 / 44 / 12 |
| Multinomial Naive Bayes | 7/47 (14.9%) | 295/553 (53.3%) | 36/53 (67.9%) | 0 / 0 / 0 |
| Logistic Regression | 14/47 (29.8%) | 389/553 (70.3%) | 39/53 (73.6%) | 1 / 0 / 0 |

All three methods had their lowest pooled spam recall in the short band. Across folds, short-message spam recall ranged from 11.1% to 25.0% for fixed rules and 8.3% to 22.2% for Naive Bayes. The short band contains 47 spam messages.

Reproduce the baseline rows with `python -m scripts.audit_length_errors --model rules` and `python -m scripts.audit_length_errors --model naive-bayes`.

## Shared errors on short spam

Of the 47 short spam messages, all three methods missed 26 (55.3%). At least one method detected 21, and all three detected 3. Logistic Regression alone detected 8, fixed rules alone detected 4, and Naive Bayes alone detected 3. The remaining 3 were detected by exactly two methods.

Among the 33 short spam messages missed by Logistic Regression, 7 were detected by one of the two baselines. An exploratory rule that flagged a short message when any of the three methods flagged it raised recall from 29.8% (14/47) to 44.7% (21/47). False positives increased from 1 to 54 among 3,143 ham messages, and precision fell from 93.3% (14/15) to 28.0% (21/75). This comparison reuses the same validation folds after the overlap analysis and needs independent validation before any deployment decision.

Run `python -m scripts.audit_length_errors --overlap` to reproduce the joint counts. The command prints only aggregate results.

## Logistic Regression detail

The Logistic Regression pipeline was refit within each of the original five stratified folds (seed 42). Predictions were pooled for messages held out from their respective training folds. Length is measured on the original message text in Unicode code points, including spaces and punctuation. The descriptive bands were fixed before inspecting subgroup predictions. Reproduce this analysis from the repository root with `python -m scripts.audit_length_errors` after setting up the documented environment and dataset.

| Length in code points | Ham | Spam | False positives | False negatives | Spam recall | Recall range across folds |
|---|---:|---:|---:|---:|---:|---:|
| Short (0–80) | 3,143 | 47 | 1 | 33 | 29.8% | 20.0%–41.7% |
| Medium (81–160) | 1,183 | 553 | 0 | 164 | 70.3% | 69.4%–72.2% |
| Long (161+) | 192 | 53 | 0 | 14 | 73.6% | 37.5%–92.9% |

Short messages had the lowest recall. Medium messages accounted for the most missed spam (164 of 211) because they contained 553 of the 653 spam examples. The long band contained 53 spam examples and its recall varied substantially across folds. The ranges describe observed fold variation. Confidence intervals and causal effects of length are outside the scope of this analysis. Differences may also reflect vocabulary and message source. The pooled confusion counts (4,517 true negatives, 1 false positive, 211 false negatives, 442 true positives) match the main evaluation.

# Working Manuscript Draft

> **Status:** Academic-style draft based on the experiment already run in this repository. It is not a journal submission and does not claim a novel algorithm or general fraud-detection capability. The literature review and target venue have not been finalized.

## A Reproducible Baseline Comparison for English SMS Spam Classification on the UCI SMS Spam Collection

### Abstract

Short message service (SMS) spam classification is a useful text-classification task, but results on a single historical corpus should not be interpreted as evidence of current scam-detection performance. This study records a reproducible comparison of a predeclared URL/keyword rule baseline, Multinomial Naive Bayes, and Logistic Regression on the UCI SMS Spam Collection. After removing 403 exact duplicate rows, the evaluation contained 5,171 unique English messages (4,518 ham and 653 spam). Each method was assessed with stratified five-fold cross-validation (`shuffle=True`, `random_state=42`); learned TF-IDF pipelines were fit separately within each training fold. Pooled out-of-fold precision, recall, F1, accuracy, and confusion matrices were reported for the spam class. Logistic Regression obtained the highest pooled spam F1 in this experiment (0.807; precision 0.998, recall 0.677), while missing 211 of 653 spam messages. All three methods had their lowest spam recall on messages of up to 80 Unicode code points. Logistic Regression detected 14 of 47 short spam messages (29.8%). A separate Mendeley release retained 961 messages after overlap filtering. The UCI-trained model detected 1 of 7 short spam messages and 102 of 202 medium-length spam messages in that subset. On the positive-only IMC 2025 release, the same pipeline flagged 57 of 1,792 short smishing reports (3.2%) and 566 of 9,821 medium reports (5.8%). The Mendeley short band had only seven positive examples and potentially shared provenance with UCI. IMC lacked legitimate controls. The contribution is a transparent, reproducible baseline report; further data and evaluation work is needed before a journal-level novelty claim can be made.

**Keywords:** SMS spam; text classification; TF-IDF; Logistic Regression; Multinomial Naive Bayes; cross-validation; reproducibility

## 1. Introduction

SMS remains a channel for both legitimate communication and unsolicited messages. A classifier trained to recognize a dataset's `spam` label does not, by itself, identify fraud or malicious intent. This distinction matters because the UCI SMS Spam Collection provides `spam` and `ham` labels, not a separately verified scam label. The corpus is also historical and combines messages from several sources; its composition does not establish how a classifier would perform on current campaigns or another population [1, 2].

The purpose of this study is deliberately limited: it documents a reproducible baseline comparison on the UCI SMS Spam Collection using a transparent rule, Multinomial Naive Bayes, and Logistic Regression. The research question is:

> Across stratified five-fold cross-validation on the deduplicated UCI SMS Spam Collection, how do a fixed URL/keyword rule, Multinomial Naive Bayes, and Logistic Regression compare on precision, recall, and F1 for the `spam` class?

The work is intended as a baseline study and educational research artifact. It does not propose a new classifier, claim external validity, or infer scam-detection capability.

## 2. Related work and positioning

Almeida and Hidalgo introduced the SMS Spam Collection as a public corpus for SMS spam research; their related study describes the dataset and filtering task [1, 2]. Many later experiments reuse this corpus, so reporting another within-corpus model comparison requires care when making novelty claims.

Recent work has addressed problems beyond a basic within-corpus comparison. Salman, Ikram, and Kaafar released a larger English SMS collection and evaluated model performance against evasive message transformations and changes over time [3]. Anidjar et al. studied data extension for SMS spam using an out-of-distribution approach [4]. Ali et al. introduce MOZ-Smishing, a crowdsourced Portuguese corpus focused on mobile-money smishing, and evaluate large language models with in-context examples [5]. Agarwal et al. analyze messages collected from public user reports and release an artifact for measurement of smishing campaigns and infrastructure [6]. A 2026 IEEE conference paper reports comparing classical models across UCI and modern smishing datasets [7], directly overlapping with a generic cross-dataset extension. A 2026 IEEE Access review reports a broad review and dataset audit of English and non-English SMS corpora, including duplicate-aware split results and a UCI source-overlap audit [8]. Şenol et al. (2026) report a broader UCI-only pipeline spanning eight classifiers, three representations, feature selection, scaling, and class-imbalance strategies [9]. The author-shared pre-proof states that vectorizers were fit on training data, uses a stratified 70/30 split and five-fold CV, and tunes models with GridSearchCV. Its counts differ by one to five records between the abstract and methods tables; its final version should be checked before relying on exact figures. A 2026 *Procedia Computer Science* paper also reports a BERT–character-CNN model and Logistic Regression baseline on the 5,574-message SMS Spam Collection [10]. Its publisher abstract reports 92.8% F1 alongside 0.973 precision and 0.973 recall; these values are inconsistent if they refer to the same positive-class binary averaging, and the full text/protocol was not available to resolve the discrepancy. This abstract is not sufficient for a metric-level comparison. These works show that dataset age, distribution shift, evasion, domain-specific smishing, broad UCI model comparison, and dataset provenance are established research concerns. The present draft therefore positions its findings as a reproducible baseline reference, not as a new solution to those challenges. These studies do not validate the model here or establish its generalization. A generic “new SMS dataset,” “cross-dataset smishing classifier,” or “basic duplicate/provenance audit” framing would need a more specific gap and a separate review of source rights and privacy. The full text of [9] was inspected in an author-shared pre-proof; the full texts of [7], [8], and [10] were not appraised in this pass.

The literature review remains preliminary. In particular, [9] was inspected through an author-shared journal pre-proof because the publisher page was inaccessible during this review; its internal sample-count discrepancies require checking against the final version. For [10], only the publisher abstract was accessible, and the reported summary metrics require clarification from the full paper before they can be interpreted. A journal submission would require a broader, systematic search and a more precise comparison with prior evaluation protocols before asserting any research gap.

A 2026 study now evaluates large language models for English and Korean SMS spam classification, including prompt variants, temporal distribution shift, and adversarial text changes [11]. Its English experiments include the UCI corpus and a newer aggregated SMS dataset. This makes a generic LLM, drift, or adversarial-robustness extension especially difficult to present as a distinct contribution. The article is evidence about prior work, not evidence that its datasets are independently licensed for reuse; this project has not used those data.

Filali et al. (2026) report a broad comparison of classical and neural models, text representations, and GAN/SMOTE/ADASYN augmentation on monolingual and multilingual SMS data [12]. Their work further weakens the case for a generic imbalance-augmentation or cross-lingual extension. It does not validate the present study's UCI-only estimates, and the reported scores are not directly comparable under different data and protocols.

Shahbazov (2026) introduces a three-class Azerbaijani SMS collection and reports a broad classical/deep-learning benchmark [13]. The paper describes translated UCI items, messages collected from Azerbaijani users, and generated instances. This is relevant evidence that multilingual and multi-class SMS benchmarks are expanding; it is not an independent evaluation of the English UCI results presented here. The AZ-SC release was not used in this study.

## 3. Data and methods

### 3.1 Dataset and preparation

The dataset was obtained from the UCI Machine Learning Repository. UCI lists 5,574 labeled messages and identifies the dataset license as CC BY 4.0. The repository's [dataset record](../DATASET.md) documents source provenance, attribution, retrieval, and the verified SHA-256 checksum [1].

Inspection found 5,574 rows and 403 additional rows containing repeated exact message text, with no conflicting labels for identical texts. We kept the first occurrence of each exact message text, leaving 5,171 unique messages: 4,518 ham and 653 spam. No text normalization or approximate duplicate grouping was used for deduplication. The raw corpus is not committed to the repository.

### 3.2 Compared methods

The rule baseline predicts spam when a message contains an `http://`, `https://`, or `www.` URL, or at least one predeclared whole-word trigger: `cash`, `claim`, `congratulations`, `credit`, `free`, `guaranteed`, `loan`, `offer`, `prize`, `reward`, `selected`, `urgent`, `winner`, or `won`. Otherwise, it predicts ham.

The two learned models use word-level TF-IDF unigrams and bigrams, lowercase conversion, and Unicode accent stripping. Multinomial Naive Bayes uses `alpha=1.0`. Logistic Regression uses `C=1.0`, the `lbfgs` solver, `max_iter=1000`, and `random_state=42`. No hyperparameter search was conducted. The Logistic Regression model was selected for the local demonstration before evaluation; it was not selected by tuning on these results.

### 3.3 Evaluation protocol

We used stratified five-fold cross-validation with shuffling and `random_state=42`. Each unique message received one out-of-fold prediction. Each learned model was implemented as a pipeline so that the TF-IDF vocabulary and weights were fit only on the four training folds for each iteration. After evaluation, Logistic Regression was refit on all unique messages for the local application. This final fit is not an independent test.

The primary metrics are spam-class precision, recall, and F1. Accuracy is reported as a secondary summary. Confusion matrices use true labels as rows and predicted labels as columns, ordered ham then spam. We report pooled out-of-fold metrics and fold-level F1 mean and sample standard deviation. The fold standard deviation is descriptive and is not a confidence interval.

## 4. Results

Table 1 summarizes the pooled out-of-fold results recorded by the experiment.

| Method | Precision (spam) | Recall (spam) | F1 (spam) | Fold F1 mean ± sample SD | Accuracy |
|---|---:|---:|---:|---:|---:|
| Rule baseline | 0.780 | 0.591 | 0.672 | 0.673 ± 0.027 | 0.927 |
| Multinomial Naive Bayes | 1.000 | 0.518 | 0.682 | 0.682 ± 0.015 | 0.939 |
| Logistic Regression | 0.998 | 0.677 | 0.807 | 0.806 ± 0.020 | 0.959 |

Logistic Regression had the highest pooled out-of-fold spam F1 among these three predeclared methods. Its pooled confusion matrix was 4,517 ham correctly predicted as ham, 1 ham predicted as spam, 211 spam predicted as ham, and 442 spam correctly predicted as spam. Thus, the high precision in this evaluation coexisted with 211 missed spam messages.

The complete fold metrics and confusion matrices are available in [RESULTS.md](../reports/RESULTS.md) and can be regenerated using [REPRODUCIBILITY.md](REPRODUCIBILITY.md).

### 4.1 Error analysis by message length

Using the same five held-out folds, we grouped Logistic Regression predictions by the original text length in Unicode code points. Spam recall was 29.8% (14/47) for messages up to 80 code points, 70.3% (389/553) for messages with 81–160, and 73.6% (39/53) for messages with 161 or more. The middle band accounted for 164 of the 211 missed spam messages. Recall in the long band ranged from 37.5% to 92.9% across folds, indicating substantial variation in this sample. These descriptive comparisons may reflect differences in message vocabulary and source. [Supplementary results and reproduction command](../reports/LENGTH_ERRORS.md)

The two baseline methods also had their lowest spam recall on short messages. The fixed rules detected 9 of 47 short spam messages (19.1%) and Multinomial Naive Bayes detected 7 (14.9%). The fixed rules produced 53 false positives in the short band, compared with zero for Naive Bayes and one for Logistic Regression. All methods used the same validation messages. [Full comparison by length](../reports/LENGTH_ERRORS.md)

The three methods jointly missed 26 of the 47 short spam messages (55.3%). Either baseline detected 7 of the 33 short spam messages missed by Logistic Regression. This shows that some errors were shared and others differed across methods. [Overlap counts and reproduction command](../reports/LENGTH_ERRORS.md#shared-errors-on-short-spam)

### 4.2 Transfer check on a separate release

We evaluated the UCI-trained Logistic Regression pipeline on the ham and spam classes of Mishra and Soni's Mendeley V1 release. We excluded smishing, removed exact internal duplicates, and excluded 4,362 messages that matched UCI after Unicode, case, and whitespace normalization. This included 4,243 exact matches. Of the 961 retained messages, the model detected 1 of 7 short spam messages (14.3%), 102 of 202 medium-length spam messages (50.5%), and 2 of 16 long spam messages (12.5%). It flagged none of the 736 retained ham messages. The short-message result is based on seven positive examples, and shared source and campaign provenance remain unresolved. [Data record, confusion counts, and reproduction command](../reports/EXTERNAL_LENGTH_ERRORS.md)

### 4.3 Transfer to reported smishing

We applied the UCI-trained Logistic Regression pipeline to the English original-text subset of the IMC 2025 release of public smishing reports. After removing blank texts and exact internal duplicates, 15,969 texts remained. None matched UCI exactly or after Unicode NFKC normalization, case folding, and whitespace collapse. The classifier flagged 57 of 1,792 short reports (3.2%), 566 of 9,821 medium reports (5.8%), and 545 of 4,356 long reports (12.5%). These lengths are measured on the released text, which may differ from the original message. [Source, exclusions, and reproduction command](../reports/IMC25_SMISHING_TRANSFER.md)

### 4.4 Summary across evaluation settings

| Evaluation setting | Positive label | Short (up to 80) | Medium (81–160) | Long (161+) | False positives among ham |
|---|---|---:|---:|---:|---:|
| UCI, pooled held-out folds | Spam | 14/47 (29.8%) | 389/553 (70.3%) | 39/53 (73.6%) | 1/4,518 |
| Mendeley V1, after UCI overlap filtering | Spam | 1/7 (14.3%) | 102/202 (50.5%) | 2/16 (12.5%) | 0/736 |
| IMC 2025, English reports | Reported smishing | 57/1,792 (3.2%) | 566/9,821 (5.8%) | 545/4,356 (12.5%) | Unavailable |

Cells show the number flagged by Logistic Regression divided by the number of positive examples in each band. UCI uses predictions from models fit inside each training fold. Both transfer checks use a model fit on the full deduplicated UCI training corpus. Using the unrounded counts, the short-band rate was lower than the medium-band rate by 40.6 percentage points on UCI, 36.2 on Mendeley, and 2.6 on IMC. These are descriptive within-setting differences. Differences between releases can also reflect label definitions, collection methods, and campaign composition. The ordering between medium and long reverses in Mendeley, where the long band has only 16 positive examples.

In a sensitivity analysis on IMC, internal deduplication by normalized text removed 439 additional rows. The flagged share remained lower for short than medium reports (56/1,772 versus 557/9,511). [Deduplication procedure and results](../reports/IMC25_SMISHING_TRANSFER.md#sensitivity-to-internal-deduplication)

On the exactly deduplicated IMC cohort, 40 short and 7 medium reports had no nonzero TF-IDF features under the UCI vocabulary. After excluding such reports, the flagged shares were 3.25% and 5.77%, respectively. The short-to-medium gap persisted among reports with at least one recognized feature. [Feature coverage by length](../reports/IMC25_SMISHING_TRANSFER.md#coverage-of-the-fitted-tf-idf-vocabulary)

On IMC, all four released scam-category groups with at least 100 reports in each primary length band had lower flagged shares for short reports. Standardizing both bands to the same category weights yielded 2.42% for short reports and 5.42% for medium reports. This descriptive comparison leaves campaign-level variation unresolved. [Category analysis](../reports/IMC25_SMISHING_TRANSFER.md#sensitivity-to-scam-category-mix)

## 5. Discussion

The opposite short-versus-medium ordering for Logistic Regression and Naive Bayes persisted when each model flagged the same number of IMC reports, at budgets of 56 and 1,168. This exploratory comparison controls total flags within the positive-only cohort. A comparison at matched false-alarm rates would require legitimate messages. [Matched budgets](../reports/IMC25_SMISHING_TRANSFER.md#comparison-at-matched-flag-budgets)

An additional IMC comparison with the UCI-trained Multinomial Naive Bayes baseline found flagged shares of 0.84% for short and 0.33% for medium reports. This reverses Logistic Regression's ordering at the default decision rules. The lower short-band share on IMC should therefore be stated for Logistic Regression specifically. [Model comparison](../reports/IMC25_SMISHING_TRANSFER.md#comparison-with-multinomial-naive-bayes)

The IMC release provides many short and medium reported smishing examples. The classifier flagged fewer than 6% in each of those length bands, indicating limited transfer from UCI spam labels to this reporting population. Comparison with Mendeley is descriptive because the releases use different labels and selection procedures. The IMC release contains no legitimate control group, so it leaves false-alarm rates, precision, and binary F1 unanswered. Shared templates or campaigns can also affect the apparent support in individual bands.

For short messages, flagging a message when any of the three methods predicted spam increased recall from 29.8% (14/47) to 44.7% (21/47). False positives increased from 1 to 54 among 3,143 ham messages, and precision fell from 93.3% to 28.0%. The seven additional detections came with 53 additional false alarms. This exploratory comparison was prompted by the observed overlap and reused the same validation predictions, so its estimates apply to this corpus and require independent validation. [Supplementary results](../reports/LENGTH_ERRORS.md#shared-errors-on-short-spam)

Within this corpus and fixed protocol, Logistic Regression produced a higher pooled spam F1 and recall than the rule baseline and Multinomial Naive Bayes. Naive Bayes produced no false positives in the pooled folds but had lower spam recall. These are differences among the three methods in this experiment; they do not establish that one method is generally superior.

The pooled results and fold variation answer the stated within-corpus question. They do not show performance on a separate population, a later time period, another language, or verified fraud. All messages contributed to one validation fold, and the final application model was then fit on the complete deduplicated corpus. The separate-release transfer check removed matching texts. Independence at the source or campaign level remains unverified.

### Campaign pilot verification

We verified the planned campaign-aware analysis in five synthetic tests. The analysis pairs the two models' binary flags on each positive message and compares the paired recall difference between the short and medium bands. Campaign contributions from both bands are combined before estimating the variance, so a campaign represented in both bands contributes to their covariance.

In a fixture with 20 campaigns shared across the two bands, the short-minus-medium contrast of the paired differences was +75 percentage points, and the within-band intraclass correlation of paired outcomes was 1 in both bands. The campaign-cluster variance was 3.226 times the individual-message variance. For a target half-width of 10 percentage points, this fixture produced a planning estimate of 1,060 positive messages per band. The tests also verified that sparse campaign support suppressed the ICC, interval, and sample update, and that zero estimated variance suppressed the interval and sample update.

The fixtures verify the calculations and schema checks under constructed conditions. They do not measure real campaign dependence or validate interval coverage. The nominal interval uses a t critical value and assumes independent campaigns. The sample estimate depends on comparable campaign structure and discordance in the future cohort. The campaign-identified dataset has yet to be evaluated, and a positive-only pilot would leave false-alert rates unmeasured. [Synthetic checks and reproduction procedure](EXTERNAL_VALIDATION_PLAN.md#synthetic-verification)

We assessed interval coverage across 33 synthetic scenarios with 20,000 replicates each. With equal-sized campaigns and 30% discordance, the nominal 95% interval covered the true contrast in 94.67%–95.25% of replicates for 20–80 campaigns. When one campaign supplied half the messages per band, coverage under the clustered setting fell to 57.07%–67.41% despite meeting the campaign-count rule. With rare discordance, 20 campaigns, and two messages per band per campaign, coverage was 99.30% among issued intervals, but only 79.33% of all replicates returned an interval covering the true contrast. These simulations use fixed campaign sizes and full overlap between bands. The findings support treating the real pilot interval and its variance-based planning estimate as exploratory when campaign sizes are highly concentrated. [Simulation design, full results, and reproduction command](EXTERNAL_VALIDATION_PLAN.md#monte-carlo-coverage-of-the-nominal-95-interval)

Using the same draws, we compared the t interval with a two-sided Hoeffding interval for the expected message-weighted contrast conditional on campaign sizes. Under the clustered setting with one campaign contributing half the messages per band, simulated coverage increased from 57.07%–67.41% to 100%. The median Hoeffding interval spanned the entire feasible contrast range (−200 to +200 percentage points), leaving the direction and magnitude unresolved. The bound assumes independent campaigns conditional on their sizes and permits arbitrary dependence within each campaign. We use it as a sensitivity benchmark and retain the current exploratory pilot interval. [Derivation, coverage and interval widths](EXTERNAL_VALIDATION_PLAN.md#hoeffding-sensitivity-interval-under-campaign-imbalance)

We verified the pilot's covariance and campaign-deletion diagnostics with synthetic paired outcomes. Two fixtures with 20 shared campaigns and equal marginal variances yielded cross-band covariances of +65.7895 and −65.7895 squared percentage points, reducing and increasing contrast variance by 57.14%, respectively. Assigning disjoint campaign IDs produced zero estimated covariance and zero variance change in the decomposition. A separate fixture verified that deletion contrasts are omitted when removing a campaign empties either band. These checks establish arithmetic behavior on constructed inputs. Real campaign dependence remains unmeasured. [Synthetic diagnostic fixtures and reproduction command](EXTERNAL_VALIDATION_PLAN.md#synthetic-verification-of-campaign-diagnostics)

## 6. Limitations

This study has several limitations. First, the corpus is historical and source-specific, and its labels do not distinguish unwanted advertising from verified phishing or fraud. Second, exact duplicate removal does not remove near-duplicate templates or account for source-level grouping. Third, the UCI evaluation uses one five-fold split configuration. The separate release supplies a limited transfer check after text overlap filtering, with only seven short spam examples and potential shared sources. Fourth, the rule baseline is intentionally simple and the learned models use fixed settings without hyperparameter tuning. Fifth, fold-level standard deviation is not a confidence interval, and no statistical significance claim is made. Finally, no conclusion can be drawn about contemporary SMS traffic, scam detection, deployment, or languages other than English.

## 7. Conclusion

This reproducible comparison documents how a fixed rule baseline, Multinomial Naive Bayes, and Logistic Regression performed on the deduplicated UCI SMS Spam Collection under stratified five-fold cross-validation. Logistic Regression obtained a pooled out-of-fold spam F1 of 0.807 in this experiment, while missing 211 spam messages. Short messages had the lowest spam recall across all three methods. In an exploratory comparison restricted to short messages, flagging the union of the three predictions yielded seven additional spam detections and 53 additional false alarms relative to Logistic Regression. The transfer checks showed lower short-band than medium-band flagging in each release. The sparse Mendeley short band and the absence of legitimate controls in IMC limit the external evidence for the spam-versus-ham task. A journal-level extension would need a distinct and well-supported research question, a broader review of prior work, and a legally usable evaluation design that adds evidence beyond a new comparison on the same benchmark.

## Data and code availability

The project code, evaluation protocol, dataset provenance record, and retrieval script are public in this repository. The raw UCI corpus is not redistributed here; it can be obtained from the [official UCI page](https://archive.ics.uci.edu/dataset/228/sms%2Bspam%2Bcollection) under the terms stated by UCI. Commands for recreating the experiment are in [REPRODUCIBILITY.md](REPRODUCIBILITY.md).

## Declarations to complete before any submission

- Author names, affiliations, and corresponding author: to be supplied by the author.
- Funding: not recorded in the project materials.
- Conflicts of interest: not recorded in the project materials.
- Author contributions: to be completed by the actual contributors.
- Target journal and formatting requirements: not selected.

## References

1. Almeida, T. & Hidalgo, J. (2011). [SMS Spam Collection](https://doi.org/10.24432/C5CC84) [Dataset]. UCI Machine Learning Repository.
2. Almeida, T. A., Gómez Hidalgo, J. M., & Yamakami, A. (2011). [Contributions to the Study of SMS Spam Filtering: New Collection and Results](https://doi.org/10.1145/2034691.2034742). Proceedings of the 2011 ACM Symposium on Document Engineering.
3. Salman, M., Ikram, M., & Kaafar, M. A. (2024). [Investigating Evasive Techniques in SMS Spam Filtering: A Comparative Analysis of Machine Learning Models](https://doi.org/10.1109/ACCESS.2024.3364671). *IEEE Access, 12*, 24306–24324.
4. Anidjar, O. H., Marbel, R., Dubin, R., Dvir, A., & Hajaj, C. (2024). [Extending limited datasets with GAN-like self-supervision for SMS spam detection](https://doi.org/10.1016/j.cose.2024.103998). *Computers & Security, 145*, 103998.
5. Ali, F. D. M. A., Saide, S. M., Sousa-Silva, R., & Lopes Cardoso, H. (2025). [MOZ-Smishing: A Benchmark Dataset for Detecting Mobile Money Frauds](https://doi.org/10.18653/v1/2025.africanlp-1.23). In *Proceedings of the Sixth Workshop on African Natural Language Processing*, 158–166. Association for Computational Linguistics.
6. Agarwal, S., Papasavva, A., Suarez-Tangil, G., & Vasek, M. (2025). [Fishing for Smishing: Understanding SMS Phishing Infrastructure and Strategies by Mining Public User Reports](https://doi.org/10.1145/3730567.3764431). In *Proceedings of the 2025 ACM Internet Measurement Conference*.
7. Keshavamurthy, T. G., Viswanatha, V., Patel, D. M., Bharathi, J., Birajdar, S. S., & Bharath, B. (2026). [A Multi-Dataset Evaluation of Classical ML for SMS Spam Detection: Balancing Accuracy, Efficiency, and Generalizability](https://doi.org/10.1109/ICSCSA69367.2026.11708017). In *2026 6th International Conference on Soft Computing for Security Applications*.
8. Babu, B. P., Yenduri, G., Sidhardh, S., Kamath, A., Bert, J. G., & Amarsainadh, T. (2026). [Smishing Detection Beyond English Benchmarks: A Critical Review of Code-Mixed Indic Text and On-Device Language Models](https://doi.org/10.1109/ACCESS.2026.3748986). *IEEE Access* (Early Access).
9. Şenol, T., Takcı, H., & Şeker, A. (2026). [SMS spam detection via a systematic machine learning pipeline: Feature engineering, hyperparameter optimizing, scaling, and ensemble learning](https://doi.org/10.1016/j.jer.2026.05.020). *Journal of Engineering Research, 14*(3), 2941–2952.
10. Mishra, V., & Joshi, D. (2026). [Noise-robust SMS spam classification using a hybrid BERT and character-level CNN architecture](https://doi.org/10.1016/j.procs.2026.06.064). *Procedia Computer Science, 282*, 2970–2977.
11. Hur, M., Seo, S., Hwang, J., et al. (2026). [Are large language models effective for detecting spam messages?](https://doi.org/10.1007/s10207-026-01283-5). *International Journal of Information Security, 25*, Article 127.
12. Filali, A., Shorfuzzaman, M., Abdellaoui Alaoui, E. A., Merras, M., Es-Sabry, M., Berrajaa, A., Alroobaea, R., & Yousef, A. (2026). [Cross-lingual SMS spam detection using GAN-based augmentation for imbalanced datasets](https://doi.org/10.1038/s41598-026-37769-4). *Scientific Reports, 16*, Article 7128.
13. Shahbazov, V. (2026). [SMS dataset for multi-class classification of ham, spam, and smishing in Azerbaijani language](https://doi.org/10.25045/jpit.v17.i1.04). *Problems of Information Technology, 17*(1), 32–39.

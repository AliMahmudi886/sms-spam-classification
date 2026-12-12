# External validation plan for short SMS spam

The UCI analysis found lower spam recall on short messages for all three methods. This proposed measurement asks whether that pattern persists on an independently sourced English SMS corpus. The unit is a message and the primary comparison is short versus medium spam recall for the existing Logistic Regression pipeline. Long-message results and the two existing baselines are secondary.

## Dataset eligibility

- Record the official source, release identifier, access date, original data terms, and SHA-256 before evaluation.
- Require English SMS text, documented label definitions, both positive and legitimate messages, and sufficient provenance to evaluate independence from UCI. Report label mapping explicitly. A corpus with phishing labels can support a separate transfer analysis only, with its own denominators and interpretation.
- Review privacy and permitted handling before accessing message content. Keep raw text and per-message predictions out of the public repository.
- Remove exact within-corpus duplicates. Check overlap with training data using exact text and a separate comparison normalized by Unicode NFKC, case folding, and collapsed whitespace. Exclude normalized matches in the primary analysis and report excluded counts by class. Treat unresolved template or source overlap as a limitation.

### Offline metadata preflight

Before inspecting any messages or scores, run `python -m scripts.preflight_external_dataset path/to/manifest.json`. Use the [fictional manifest](external_dataset_manifest.synthetic.json) as the field guide. Record the source, release, artifact identifier, and declared SHA-256. Document the terms for the proposed use and enter `cleared` for the use and privacy reviews only after completing them. Record label definitions, the basis for independence from training, the campaign identifier field and how groups are assigned, and provider-reported post-cleaning class counts for the existing short and medium bands. Mark unresolved declarations as `unknown`.

- `blocked` identifies unresolved core metadata, permission or privacy review, or malformed fields.
- `insufficient_evidence` identifies a candidate with core metadata present but missing class support or campaign information. A positive-only extract may remain a lead for a separate positive-only analysis.
- `eligible_for_initial_review` indicates that the metadata can proceed to source verification.

The command reads only the local manifest and prints a status and aggregate reasons. It does not verify the declared hash, permissions, source independence, or counts. Before analysis, verify the release and actual hash, audit overlap and label definitions, and assess cohort support and clustering. Manifest counts alone cannot substantiate error rates or campaign generalization.

#### Preflight results for previously reviewed candidates

We ran the same preflight evaluator on [metadata transcribed from the existing project reviews](external_dataset_candidates.json). Missing declarations were left unset. A Git commit identifies a release snapshot but does not supply an archive SHA-256. No corpora were downloaded, opened, or rescored for this pass. All nine candidates returned `blocked` for the proposed independent validation. The reasons below distinguish missing records from known study-design limitations.

| Candidate | Preflight status and decision |
|---|---|
| SmishX | **Blocked.** The full release includes UCI-derived material. An independently attributable artifact, its SHA-256, cleared upstream use and privacy reviews, and post-cleaning band counts are missing. |
| Mishra–Soni V1 | **Blocked.** The prior audit recorded an official matching SHA-256 and retained 7 short and 202 medium spam messages after normalized overlap exclusion. Removing matching texts did not establish source independence, and seven short positives provide limited support. The existing separate-release results remain descriptive. [Audit](../reports/EXTERNAL_LENGTH_ERRORS.md) |
| IMC 2025 | **Blocked.** No archive SHA-256 or completed privacy review for the proposed use is recorded in this preflight. The prior transfer analysis has 1,792 short and 9,821 medium positive reports, zero legitimate controls, and no released per-message campaign key. It remains a positive-only transfer analysis. [Transfer report](../reports/IMC25_SMISHING_TRANSFER.md) |
| Nahapetyan et al. | **Blocked.** The proposed recipient-redacted export lacks an artifact hash, cleared terms/privacy, a documented independence basis, and band counts. The existing campaign table does not establish a per-message campaign join. |
| Super SMS | **Blocked.** Dataset-specific terms, privacy clearance, label-definition evidence, a separately attributable independent cohort, its hash, and band counts are unresolved. |
| SpamHunter | **Blocked.** Dataset terms, privacy review, independence, artifact hash, and eligible post-cleaning counts are unresolved. The release centers on reported positives. |
| ChatGPT-Extended SMS | **Blocked.** The release includes the UCI training corpus and generated records. The independent-cohort provenance requirement is unmet; the manifest also lacks a verified label definition for such a cohort, a checksum, privacy clearance, and band counts. |
| Roman Urdu | **Blocked.** A code-mixed release with template IDs does not establish an independent English campaign cohort. The qualifying label definition, checksum, privacy clearance, and post-cleaning band counts are unresolved. |
| MOZ-Smishing | **Blocked.** The Portuguese mobile-money corpus is outside the English scope. A pinned qualifying artifact, hash, cleared terms/privacy, independent English provenance, and eligible band counts are unresolved. |

Reproduce the statuses and exact evaluator reasons from the repository root with `python -c "import json; from pathlib import Path; from scripts.preflight_external_dataset import assess; print(json.dumps({name: assess(item) for name, item in json.loads(Path('docs/external_dataset_candidates.json').read_text(encoding='utf-8')).items()}, indent=2))"`.

## Evaluation

The [IMC 2025 transfer check](../reports/IMC25_SMISHING_TRANSFER.md) measures the share of reported English smishing messages flagged by the UCI classifier. The primary spam-versus-ham validation still requires a suitable legitimate cohort.

### SpamHunter eligibility follow-up

The [SpamHunter paper](https://arxiv.org/abs/2204.01233) documents collecting spam reports from Twitter and extracting text from screenshots. The authors report 9,149 English spam messages. That is a corpus-level count. Eligible English support in the released files, lengths after cleanup, and overlap with UCI remain unmeasured. The [pinned dataset repository](https://github.com/opmusic/SpamHunter_dataset/tree/ee548cc9bb16629c764acc9d42d0f06d1cd51ae8) has no license file in its tree, and the repository API returned no license metadata. The documented release centers on reported spam and does not establish a matched legitimate control cohort. The collection is therefore an unresolved positive-class lead. Explicit data terms and an appropriate legitimate cohort would be needed for the planned two-class evaluation.

### Independent dataset screen (2026-12-02)

The target remains approximately 100 eligible spam messages in each of the two primary length bands after UCI overlap filtering, with legitimate messages for measuring false alarms.

| Candidate | Eligibility decision |
|---|---|
| [Super SMS author repository](https://github.com/smspamresearch/spstudy) | Priority candidate for a provenance check. Its [paper](https://researchers.mq.edu.au/files/363874625/362875269.pdf) describes volunteer and other sources. Data-specific reuse terms and a separately attributable evaluation subset could not be verified from the inspected release materials. Post-filter support is unknown. |
| [IMC 2025 Smishing release](https://github.com/reportsmishing/Smishing-Dataset-IMC25) | The release states CC BY 4.0, but its phishing-positive sample lacks legitimate controls. It cannot supply the planned spam-versus-ham evaluation or its false-alarm estimates. |
| [ChatGPT-Extended SMS Spam Collection](https://data.mendeley.com/datasets/kr43v7kdmm/1) | The record lists CC BY 4.0 and explicitly combines UCI with generated messages. This release cannot establish independent real-world validation. |
| [Mishra–Soni V1](https://data.mendeley.com/datasets/f45bkkt8pr/1) | The completed overlap audit left 7 short and 202 medium spam messages. It falls well below the short-band target and source-level independence remains unverified. [Measured audit](../reports/EXTERNAL_LENGTH_ERRORS.md) |

This focused screen did not identify a qualifying release. No new corpus was downloaded or scored. The strongest follow-up lead is a separately attributable Super SMS subset with verifiable data terms and sufficient support after deduplication and overlap filtering.

### Super SMS release follow-up

The [pinned repository snapshot](https://github.com/smspamresearch/spstudy/tree/a0889f36fb59e23a7f853a6932485d93d18b8afc) contains one consolidated corpus. Its [data README](https://github.com/smspamresearch/spstudy/blob/a0889f36fb59e23a7f853a6932485d93d18b8afc/Data/README.md) describes the coverage as 2012–2024. The CSV header contains only `SMSes` and `Labels`. The repository tree contains no separate volunteer release or row-to-source mapping and no license file was found. The repository API also returned no license metadata.

The public snapshot therefore leaves both reuse permission and identification of volunteer rows unresolved. A versioned volunteer-only release or a row-to-source mapping, together with explicit dataset reuse terms, would allow a new eligibility check. This follow-up inspected repository metadata, documentation and the CSV header. Post-filter class support and UCI overlap were not measured.

### Precision target for a new independent corpus

Screen for approximately 100 eligible spam messages in each primary band (up to 80 and 81–160 code points) after overlap filtering. With 100 independent observations, a two-sided 95% Wilson interval at 50% recall has a half-width of about 9.6 percentage points. This target concerns the precision of each recall estimate. A formal comparison between bands, or evaluation with campaign clusters, requires its own sample-size calculation. Count eligible support before scoring. The Mendeley subset has 7 short and 202 medium spam messages, so it falls short of the short-band target.

### Evaluation procedure

The [Mendeley V1 evaluation report](../reports/EXTERNAL_LENGTH_ERRORS.md) records official archive access, measured UCI overlap and the short-message results on the remaining subset.

- Fit the existing learned pipelines on deduplicated UCI data using their checked-in settings and prediction defaults. Run the fixed rules as a reference. Freeze the code revision and label mapping before evaluation. Use the external corpus only for evaluation.
- Reuse the original length bands on the unmodified evaluation text, measured in Unicode code points (up to 80, 81–160, and 161 or more).
- Report class support, TP, FP, TN, FN, recall, precision and F1 by band. Show undefined ratios as unavailable and present raw denominators. Report sampling uncertainty with a documented method that respects campaign or source clusters if available. Flag sparse bands and distinguish descriptive results from conclusions about transfer.
- Keep the exploratory combined rule separate from the primary comparison. If evaluated, report changes in detected spam and false alarms against Logistic Regression using the same short messages.

The prior source review leaves no selected external corpus. Mendeley access and independence remain unresolved in that review, and the other candidates have documented rights, privacy, or class-coverage limitations. This plan records the measurement design before external results exist. [Prior dataset review](JOURNAL_READINESS.md)

## Candidate review on 2026-12-01

### SmishX upstream data decision

Section 4.1 identifies the sources below. GitHub's contents API lists `data/dataset.csv` in the authors' release. This review used paper, license, and repository metadata.

| Source cited by SmishX | Data terms and provenance assessment |
|---|---|
| [4] [Almeida et al., SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) | UCI lists CC BY 4.0. This is the project's training corpus and a documented upstream source of the SmishX malicious subset. The number of reused rows is unknown. |
| [37] [Kaggle SMS-Data](https://www.kaggle.com/datasets/dshah1612/sms-data) | The publisher metadata returned by the Kaggle API lists CC0. Its description concerns riders' SMS and financial activity. The metadata leaves consent, de-identification, and upstream rights unresolved. |
| [54] [Mishra and Soni](https://data.mendeley.com/datasets/f45bkkt8pr/1) | The original record lists CC BY 4.0. SmishX cites it for both subsets. The original source description leaves possible UCI overlap and row provenance unresolved. |
| [56] [Nahapetyan et al.](https://github.com/wspr-ncsu/sms-phishing) | The upstream repository posts an MIT license. Its release documentation describes third-party gateway messages with destination numbers. The repository license alone leaves rights and privacy handling of that content unresolved. |
| [81] [Timko and Rahman](https://arxiv.org/abs/2309.07447) | The author preprint identifies the cited study. A dataset-specific reuse grant covering the sampled messages was not verified. |
| Researchers' personal archives | Section 4.1 reports 22 additional legitimate messages. This review found no separate terms or permission documentation for these messages. |

**Decision.** The full release does not meet the eligibility criteria for this project. The [SmishX MIT license](https://github.com/yizhu-joy/SmishX/blob/main/LICENSE) leaves unresolved upstream message rights and privacy questions, and the [paper](https://www.usenix.org/system/files/soups2025-wang.pdf#page=6) explicitly cites UCI as an input source. An attributable subset with documented reuse terms and acceptable privacy handling would allow further review. No message rows were downloaded or matched. Exact and normalized overlap counts are therefore unavailable.

The SmishX authors publish a manually relabeled collection of 1,200 messages. Section 4.1 reports 622 legitimate messages, 319 spam messages, and 259 phishing messages. The spam and legitimate labels make this a plausible candidate for the primary comparison. Keep phishing separate for any transfer analysis. The source mix includes existing corpora and 22 messages from researchers' personal archives. Selection of messages with links was restricted to active URLs, which may affect the observed length distribution. [Paper](https://www.usenix.org/system/files/soups2025-wang.pdf#page=6)

The authors' public repository lists an MIT license and a data directory. This review confirmed those repository facts. The reuse terms of the component datasets and independence from UCI still need verification. Before selecting SmishX, trace the upstream sources cited in Section 4.1, verify the applicable data terms, and audit overlap and class support by length under the eligibility criteria above. [Author repository](https://github.com/yizhu-joy/SmishX)

The official Mendeley landing page still describes 5,971 messages with legitimate, spam, and smishing labels. This follow-up verified the landing page only. Official archive access and row-level independence remain unresolved. [Mendeley record](https://data.mendeley.com/datasets/f45bkkt8pr/1)

### Running the campaign pilot after data approval

Use the approved, recipient-redacted English positive-only extract. Confirm written analysis and aggregate publication terms, the documented per-message campaign assignment, and the extract version before scoring. The input is a UTF-8 CSV with exactly three columns: `text`, `campaign_id`, and `original_length`. Each row represents one source-verified distinct message instance. Use a pseudonymous campaign key and a positive integer Unicode code-point length measured before redaction. Resolve duplicate delivery records before export. Preserve repeated text when it represents distinct messages. Keep the CSV outside Git or under the ignored `data/raw/` directory.

Run `python -m scripts.audit_campaign_pilot data/raw/campaign-pilot.csv` using the documented UCI environment. The script prints the input checksum, excludes exact matches under the existing normalized digit-masked UCI key, and evaluates the fixed UCI thresholds on redacted text. Length bands use the supplied original lengths. A redacted-text match check cannot establish zero overlap before redaction, and redaction may affect model scores. Output contains aggregate statistics only.

Within each positive band, the script reports paired discordance, mean flag difference and a descriptive unequal-size one-way ICC for the paired outcome. It also reports the short-minus-medium contrast of the paired differences. The cluster variance sums centered contributions by campaign and combines contributions from both bands before squaring, preserving cross-band covariance. The nominal 95% interval assumes independent campaigns and sufficient campaign diversity. The script requires at least 20 campaigns and 10 with repeated messages per band for the ICC, interval and sample update, and withholds the interval and sample update if estimated variance is degenerate. These are exploratory coverage checks rather than validated guarantees.

The reported sample target uses the observed per-band discordance with conservative zero mean differences, a 10 percentage point half-width, the pilot contrast variance inflation with a floor of one, and a planning floor of 200 positive messages per primary band. The estimate assumes comparable cluster structure and is conditional on the pilot. Review campaign size balance, overlap coverage, plausible dependence and transportability before adopting it. A positive-only extract leaves the separate legitimate-message sample target and false-alert evaluation open.

#### Synthetic verification

All five checks passed with `python -m unittest discover -s tests -p test_campaign_pilot.py -v`. In the fixture with 20 campaigns shared across bands, the short-minus-medium contrast in paired recall differences was 75 percentage points. The within-band ICC was 1 in both bands, as expected from identical paired outcomes within each campaign. The joint cluster variance was 3.226 times the individual-message variance, giving a planning target of 1,060 positive messages per band for the fixture. The test also checks the nominal interval, which is an unbounded approximation using a t critical value.

Fixtures with too few campaigns or inadequate within-campaign replication retained descriptive paired counts and point estimates while withholding the ICC, cluster interval and updated target. A fixture with universal model agreement withheld the interval and sample target because the pilot variance was zero. Input checks verified rejection of a recipient column and invalid length, and preservation of string campaign IDs. These checks cover the calculations and input validation with synthetic data. They provide no empirical evidence about the models, the campaign dataset, or interval coverage on future samples.

#### Monte Carlo coverage of the nominal 95% interval

Run `python -m scripts.simulate_campaign_coverage`. We simulated 20,000 independent replicates per scenario with seed 42017 and used the same campaign support rule and interval calculation as the pilot. Layouts fix the message count per campaign in each band and share every campaign across the two bands. For a paired outcome D in {-1, 0, +1}, the probability of discordance is q. Conditional on discordance, the probability of +1 is (1 + mu/q)/2, where mu is the conditional mean of D. The short and medium means are delta/2 + S and -delta/2 - S. Each independent campaign draws S with equal probability from {-a, +a}; messages are independent conditional on S. The true contrast is delta. The independent, clustered, and rare clustered settings use (q, delta, a) = (0.30, 0.10, 0), (0.30, 0.10, 0.20), and (0.02, 0.02, 0.01), respectively.

| Campaigns | Sizes per band | Outcome setting | Issued | Coverage given issued | Covered / all | Median half-width (pp) |
|---:|---|---|---:|---:|---:|---:|
| 10 | 5 each | Independent | 0 | — | 0.00% | — |
| 10 | 5 each | Clustered | 0 | — | 0.00% | — |
| 10 | 5 each | Rare clustered | 0 | — | 0.00% | — |
| 20 | 1 each | Independent | 0 | — | 0.00% | — |
| 20 | 1 each | Clustered | 0 | — | 0.00% | — |
| 20 | 1 each | Rare clustered | 0 | — | 0.00% | — |
| 20 | 2 each | Independent | 20,000 | 95.22% | 95.22% | 25.07 |
| 20 | 2 each | Clustered | 20,000 | 94.97% | 94.97% | 29.79 |
| 20 | 2 each | Rare clustered | 15,979 | 99.30% | 79.33% | 7.20 |
| 20 | 10 each | Independent | 20,000 | 94.73% | 94.73% | 11.25 |
| 20 | 10 each | Clustered | 20,000 | 94.67% | 94.67% | 21.37 |
| 20 | 10 each | Rare clustered | 19,987 | 94.69% | 94.63% | 2.99 |
| 40 | 2 each | Independent | 20,000 | 95.16% | 95.16% | 17.29 |
| 40 | 2 each | Clustered | 20,000 | 95.25% | 95.25% | 20.55 |
| 40 | 2 each | Rare clustered | 19,206 | 94.28% | 90.54% | 4.42 |
| 40 | 10 each | Independent | 20,000 | 95.02% | 95.02% | 7.73 |
| 40 | 10 each | Clustered | 20,000 | 94.80% | 94.80% | 14.66 |
| 40 | 10 each | Rare clustered | 20,000 | 94.85% | 94.85% | 2.07 |
| 80 | 2 each | Independent | 20,000 | 94.93% | 94.93% | 12.10 |
| 80 | 2 each | Clustered | 20,000 | 94.94% | 94.94% | 14.33 |
| 80 | 2 each | Rare clustered | 19,965 | 93.12% | 92.95% | 3.05 |
| 80 | 10 each | Independent | 20,000 | 94.80% | 94.80% | 5.40 |
| 80 | 10 each | Clustered | 20,000 | 95.04% | 95.04% | 10.22 |
| 80 | 10 each | Rare clustered | 20,000 | 95.06% | 95.06% | 1.45 |
| 20 | 95 + 19 × 5 | Independent | 20,000 | 90.42% | 90.42% | 9.56 |
| 20 | 95 + 19 × 5 | Clustered | 20,000 | 67.41% | 67.41% | 25.19 |
| 20 | 95 + 19 × 5 | Rare clustered | 19,948 | 84.93% | 84.71% | 2.63 |
| 40 | 195 + 39 × 5 | Independent | 20,000 | 89.27% | 89.27% | 6.37 |
| 40 | 195 + 39 × 5 | Clustered | 20,000 | 61.12% | 61.12% | 22.30 |
| 40 | 195 + 39 × 5 | Rare clustered | 19,998 | 79.94% | 79.93% | 1.88 |
| 80 | 395 + 79 × 5 | Independent | 20,000 | 88.88% | 88.88% | 4.35 |
| 80 | 395 + 79 × 5 | Clustered | 20,000 | 57.07% | 57.07% | 20.96 |
| 80 | 395 + 79 × 5 | Rare clustered | 20,000 | 72.69% | 72.69% | 1.43 |

Coverage given issuance counts intervals that contain the true contrast among the replicates that returned an interval. Covered / all uses all 20,000 replicates as its denominator and therefore incorporates the chance of returning no interval. Median half-width is conditional on issuance. The maximum binomial Monte Carlo standard error for rates over all replicates is 0.36 percentage points. For conditional coverage estimates with at least 15,979 issued intervals, it is at most 0.40 points.

For balanced sizes and 30% discordance, coverage was 94.67%–95.25%. In the rare clustered setting with 20 campaigns and two messages per band per campaign, 20.11% of replicates returned no interval. Conditional coverage was 99.30%, while only 79.33% of all replicates returned an interval containing the truth. When one campaign contributed half the messages in each band, coverage in the clustered setting was 67.41%, 61.12%, and 57.07% for 20, 40, and 80 campaigns. This is consistent with the broader concern about uneven cluster sizes in [MacKinnon and Webb (2017)](https://doi.org/10.1002/jae.2508).

These fixed-layout scenarios do not estimate the campaign distribution of any dataset. They exclude partial campaign overlap and other forms of cross-band dependence. The count rule screens out sparse designs but is insufficient for nominal coverage under severe imbalance. For the real pilot, inspect the largest campaign share in each band and sensitivity to omitting large campaigns before interpreting the interval or using its variance to plan recruitment. The simulation does not establish a universal cutoff for imbalance or validate the sample-size procedure.

#### Hoeffding sensitivity interval under campaign imbalance

We compared the campaign-cluster t interval with a two-sided Hoeffding interval using the same paired draws, layouts, support rule, seed, and 20,000 replicates per scenario. The comparison targets the same message-weighted contrast. For campaign c, let w_s,c and w_m,c be its shares of all messages in the short and medium bands. Its uncentered contribution to the contrast lies in [-(w_s,c + w_m,c), +(w_s,c + w_m,c)] because each paired outcome is in [-1, 1]. Applying [Hoeffding (1963), Theorem 2](https://doi.org/10.1080/01621459.1963.10500830) to the sum of independent campaign contributions gives a 95% half-width of sqrt(2 log(40) × sum_c (w_s,c + w_m,c)^2). We intersect the interval with the feasible contrast range [-2, 2]. The guarantee concerns the expected contrast conditional on the size layout and independence across campaigns conditional on that layout. It allows arbitrary dependence within each campaign and does not address uncertainty from recruitment, overlap filtering, or model fitting.

| Campaigns | t coverage with dominant campaign | Hoeffding coverage | t median half-width (pp) | Hoeffding median half-span after clipping (pp) |
|---:|---:|---:|---:|---:|
| 20 | 67.41% | 100.00% | 25.19 | 200.00 |
| 40 | 61.12% | 100.00% | 22.30 | 200.00 |
| 80 | 57.07% | 100.00% | 20.96 | 200.00 |

The table shows the clustered setting with 30% discordance and one campaign supplying 50% of each band. Both methods returned intervals for all replicates in these three rows. Across all 27 layouts and outcome settings that met the support rule, the Hoeffding interval covered every simulated contrast, including rare-discordance runs with zero estimated variance where the t interval was withheld. Both methods were withheld in the six scenarios below the support rule. Under balanced sizes the Hoeffding median half-span ranged from 60.74 to 121.47 percentage points. The dominant-campaign median interval spanned the entire feasible range, from -200 to +200 percentage points. Observed 100% coverage in these simulations comes with a substantial loss of precision.

Run `python -m scripts.simulate_campaign_coverage` for the complete side-by-side results. The Hoeffding interval is a conservative sensitivity benchmark for the assumed fixed layout. Its width under severe concentration leaves direction and magnitude unresolved, so we retain the existing pilot implementation and do not use the sensitivity interval to update the sample target.

#### Campaign diagnostics for the approved pilot

The pilot script reports the largest campaign's message share in each band and the number of shared campaigns out of all unique campaigns in the two bands. For each distinct campaign, the script removes its messages from both bands where present and recomputes the message-weighted contrast on the remaining cohort. It reports the range of these contrasts and the largest absolute movement from the full-cohort estimate. A deletion that empties either band is excluded from the range and reflected in the number of available contrasts. Output contains no campaign identifiers.

These are descriptive sensitivity checks and remain available when campaign support is too low for the interval. Each deletion changes the message weights and may change the represented population. The deletion range is not a confidence interval. Review it alongside support, concentration and the full-cohort estimate before interpreting the interval or using the pilot variance in recruitment planning. No numerical threshold for declaring a campaign dominant was set from the simulations.

When both bands meet the campaign support rule, the script also reports the signed cross-band covariance in squared percentage points and its contribution to contrast variance. With centered campaign contributions aligned by campaign ID, it decomposes the joint variance as the sum of the two marginal variances minus twice their covariance. All terms use the same finite-campaign correction. The relative change uses the sum of the marginal variances as its denominator and is withheld when that sum is zero. This decomposition describes the pilot's variance calculation for its observed layout. A positive covariance lowers variance for the contrast, a negative covariance raises it, and zero can arise when no campaigns are shared. Treat the decomposition as descriptive, particularly with limited overlap.

##### Synthetic verification of campaign diagnostics

All eight campaign-pilot tests passed with `python -m unittest discover -s tests -p test_campaign_pilot.py -v`. The two shared-campaign fixtures used 20 equally sized campaigns and two observations per campaign in each band. Reversing the sign of the five nonzero medium-band campaign means reversed the covariance while preserving both marginal variances. With equal sizes, the expected covariance of the two band means is the sample covariance of the campaign means divided by 20. The disjoint fixture retained the positive fixture's marginal outcomes but assigned different campaign IDs to the two bands.

| Synthetic fixture | Estimated covariance (pp squared) | Change in contrast variance |
|---|---:|---:|
| 20 shared, positive covariance | +65.7895 | −57.14% |
| 20 shared, negative covariance | −65.7895 | +57.14% |
| Zero shared, 40 unique campaigns | 0.0000 | 0.00% |

With disjoint campaigns, the leave-one-campaign-out contrasts ranged from 22.37 to 28.95 points, with a largest movement of 3.95 points. In a separate sparse fixture, the largest campaign shares were 100% and 50%, and deleting the only short-band campaign left that contrast undefined. The one available deletion moved the contrast from 150 to 100 points. No campaign identifiers were printed, and covariance was withheld for insufficient support. A zero-marginal-variance fixture also verified that the relative variance change is withheld when undefined. These checks verify the calculations and output rules on constructed outcomes. They do not measure real campaign covariance or interval coverage.

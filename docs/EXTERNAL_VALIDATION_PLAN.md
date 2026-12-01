# External validation plan for short SMS spam

The UCI analysis found lower spam recall on short messages for all three methods. This proposed measurement asks whether that pattern persists on an independently sourced English SMS corpus. The unit is a message and the primary comparison is short versus medium spam recall for the existing Logistic Regression pipeline. Long-message results and the two existing baselines are secondary.

## Dataset eligibility

- Record the official source, release identifier, access date, original data terms, and SHA-256 before evaluation.
- Require English SMS text, documented label definitions, both positive and legitimate messages, and sufficient provenance to evaluate independence from UCI. Report label mapping explicitly. A corpus with phishing labels can support a separate transfer analysis only, with its own denominators and interpretation.
- Review privacy and permitted handling before accessing message content. Keep raw text and per-message predictions out of the public repository.
- Remove exact within-corpus duplicates. Check overlap with training data using exact text and a separate comparison normalized by Unicode NFKC, case folding, and collapsed whitespace. Exclude normalized matches in the primary analysis and report excluded counts by class. Treat unresolved template or source overlap as a limitation.

## Evaluation

- Fit the existing learned pipelines on deduplicated UCI data using their checked-in settings and prediction defaults. Run the fixed rules as a reference. Freeze the code revision and label mapping before evaluation. Use the external corpus only for evaluation.
- Reuse the original length bands on the unmodified evaluation text, measured in Unicode code points (up to 80, 81–160, and 161 or more).
- Report class support, TP, FP, TN, FN, recall, precision and F1 by band. Show undefined ratios as unavailable and present raw denominators. Report sampling uncertainty with a documented method that respects campaign or source clusters if available. Flag sparse bands and distinguish descriptive results from conclusions about transfer.
- Keep the exploratory combined rule separate from the primary comparison. If evaluated, report changes in detected spam and false alarms against Logistic Regression using the same short messages.

The prior source review leaves no selected external corpus. Mendeley access and independence remain unresolved in that review, and the other candidates have documented rights, privacy, or class-coverage limitations. This plan records the measurement design before external results exist. [Prior dataset review](JOURNAL_READINESS.md)

## Candidate review on 2026-12-01

The SmishX authors publish a manually relabeled collection of 1,200 messages. Section 4.1 reports 622 legitimate messages, 319 spam messages, and 259 phishing messages. The spam and legitimate labels make this a plausible candidate for the primary comparison. Keep phishing separate for any transfer analysis. The source mix includes existing corpora and 22 messages from researchers' personal archives. Selection of messages with links was restricted to active URLs, which may affect the observed length distribution. [Paper](https://www.usenix.org/system/files/soups2025-wang.pdf#page=6)

The authors' public repository lists an MIT license and a data directory. This review confirmed those repository facts. The reuse terms of the component datasets and independence from UCI still need verification. Before selecting SmishX, trace the upstream sources cited in Section 4.1, verify the applicable data terms, and audit overlap and class support by length under the eligibility criteria above. [Author repository](https://github.com/yizhu-joy/SmishX)

The official Mendeley landing page still describes 5,971 messages with legitimate, spam, and smishing labels. This follow-up verified the landing page only. Official archive access and row-level independence remain unresolved. [Mendeley record](https://data.mendeley.com/datasets/f45bkkt8pr/1)

# Short SMS validation on a separate release

Mishra and Soni's [Mendeley V1 release](https://data.mendeley.com/datasets/f45bkkt8pr/1) lists CC BY 4.0. The official archive was accessible via the versioned file listing, and its SHA-256 matched the publisher metadata. The source documents extraction from online images and possible UCI reuse. This evaluation uses the nonmatching subset of a separate release. Source and campaign independence remain unverified. Only text and labels were read for local analysis. The source includes separate URL, email, and phone fields, which were excluded. The public outputs contain aggregate counts.

The archive contained 4,844 ham, 489 spam and 638 smishing records after case folding and trimming labels. Smishing was excluded from the spam-versus-ham task. After exact deduplication (10 rows removed, zero exact label conflicts), 4,243 messages matched UCI exactly (4,004 ham and 239 spam). Normalization with NFKC, case folding and whitespace collapse raised this to 4,362 (4,098 ham and 264 spam), including the exact matches. Excluding these left 961 messages. Near-duplicate templates and shared sources may remain.

Logistic Regression used the existing pipeline and prediction defaults. It was fit on UCI only. The table uses the original message lengths in Unicode code points.

| Length | TN | FP | FN | TP | Spam recall | Precision | F1 | Recall interval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Up to 80 | 466 | 0 | 6 | 1 | 14.3% | 100% | 25.0% | 2.6–51.3% |
| 81–160 | 231 | 0 | 100 | 102 | 50.5% | 100% | 67.1% | 43.7–57.3% |
| 161+ | 39 | 0 | 14 | 2 | 12.5% | 100% | 22.2% | 3.5–36.0% |

Intervals are illustrative 95% Wilson intervals treating messages as independent. Campaign identifiers were unavailable to this evaluation, so clustering could widen uncertainty. Short recall was lower than medium recall in this sample, in the same direction as UCI. Only seven short spam examples remained, and the short-band precision rests on one positive prediction. These results provide a limited transfer check.

Download the [official V1 archive](https://data.mendeley.com/public-files/datasets/f45bkkt8pr/files/edb361de-918d-469f-9106-e84823830665/file_downloaded) into the ignored raw-data directory. Run `python -m scripts.audit_external_sms data/raw/mendeley-5971.zip` from the repository root with the usual UCI setup. The script verifies the archive hash and prints overlap and confusion counts.

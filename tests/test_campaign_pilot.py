"""Synthetic checks of the positive-only campaign pilot calculations."""

import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from scripts.audit_campaign_pilot import load_pilot, report_contrast


def cohort(values, prefix="synthetic"):
    return pd.DataFrame(
        [(f"{prefix}-{i}", outcome) for i, outcomes in enumerate(values) for outcome in outcomes],
        columns=["campaign_id", "difference"],
    )


def summarize(short, medium, *, shared=True):
    output = StringIO()
    with redirect_stdout(output):
        medium_prefix = "synthetic" if shared else "medium"
        report_contrast(cohort(short), cohort(medium, medium_prefix))
    return output.getvalue()


class CampaignPilotTest(unittest.TestCase):
    def test_paired_contrast_and_shared_campaign_covariance(self):
        # Campaign-level contrasts are 2 (five), 1 (five), and 0 (ten).
        # Their mean is .75 and sample variance is .6875 * 20 / 19.
        result = summarize([[1, 1]] * 10 + [[0, 0]] * 10,
                           [[-1, -1]] * 5 + [[0, 0]] * 15)
        self.assertIn("NB only=20, LR only=0, discordance=50.00%", result)
        self.assertIn("NB only=0, LR only=10, discordance=25.00%", result)
        self.assertEqual(result.count("ICC=1.0000"), 2)
        self.assertIn("Short-minus-medium paired contrast: 75.00 pp", result)
        self.assertIn("Campaigns shared by both bands: 20", result)
        self.assertIn("Cross-band campaign covariance: -65.7895 pp squared", result)
        self.assertIn("Change in contrast variance from retaining covariance: +57.14%", result)
        self.assertIn("[35.19, 114.81] pp", result)
        self.assertIn("clustered / independent): 3.226", result)
        self.assertIn("1060 positives", result)

    def test_positive_covariance_reduces_contrast_variance(self):
        # Equal sizes reduce the covariance estimate to the campaign sample
        # covariance divided by 20, or (0.25 - 0.50 * 0.25) / 19.
        result = summarize([[1, 1]] * 10 + [[0, 0]] * 10,
                           [[1, 1]] * 5 + [[0, 0]] * 15)
        self.assertIn("Cross-band campaign covariance: +65.7895 pp squared", result)
        self.assertIn("Change in contrast variance from retaining covariance: -57.14%", result)

    def test_disjoint_campaigns_have_zero_cross_band_covariance(self):
        result = summarize([[1, 1]] * 10 + [[0, 0]] * 10,
                           [[1, 1]] * 5 + [[0, 0]] * 15, shared=False)
        self.assertIn("Campaigns shared by both bands: 0 of 40 unique", result)
        self.assertIn("Cross-band campaign covariance: +0.0000 pp squared", result)
        self.assertIn("Change in contrast variance from retaining covariance: +0.00%", result)
        self.assertIn("Contrast range: [22.37, 28.95] pp", result)
        self.assertIn("Largest absolute change from full contrast: 3.95 pp", result)

    def test_campaign_removal_that_empties_a_band_is_not_reported(self):
        result = summarize([[1, 1, 1]], [[0], [-1]])
        self.assertIn("Largest campaign share: 100.00%", result)
        self.assertIn("Largest campaign share: 50.00%", result)
        self.assertIn("Campaigns shared by both bands: 1 of 2 unique", result)
        self.assertIn("Leave-one-campaign-out contrasts available: 1 of 2", result)
        self.assertIn("Contrast range: [100.00, 100.00] pp", result)
        self.assertIn("Largest absolute change from full contrast: 50.00 pp", result)
        self.assertNotIn("Cross-band campaign covariance:", result)
        self.assertNotIn("synthetic-", result)

    def test_too_few_campaigns(self):
        result = summarize([[1, 1], [0, 0]], [[0, 0], [-1, -1]])
        self.assertNotIn("ICC=", result)
        self.assertNotIn("95% interval:", result)
        self.assertNotIn("planning target per band:", result)
        self.assertIn("insufficient campaign support", result)

    def test_many_singletons_but_insufficient_replication(self):
        result = summarize([[1]] * 10 + [[0]] * 10, [[0]] * 20)
        self.assertIn("campaigns=20, repeated campaigns=0", result)
        self.assertNotIn("ICC=", result)
        self.assertNotIn("planning target per band:", result)

    def test_agreement_everywhere_does_not_imply_precise_zero(self):
        result = summarize([[0, 0]] * 20, [[0, 0]] * 20)
        self.assertIn("Short-minus-medium paired contrast: 0.00 pp", result)
        self.assertIn("degenerate variance", result)
        self.assertIn("Relative variance change unavailable: zero marginal campaign variance.", result)
        self.assertNotIn("ICC=", result)
        self.assertNotIn("95% interval:", result)
        self.assertNotIn("planning target per band:", result)

    def test_input_rejects_recipient_column_and_invalid_length(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "pilot.csv"
            path.write_text("text,campaign_id,original_length,recipient\nexample,A,7,extra\n")
            with self.assertRaisesRegex(ValueError, "Expected exactly"):
                load_pilot(path)
            path.write_text("text,campaign_id,original_length\nexample,A,0\n")
            with self.assertRaisesRegex(ValueError, "positive integer"):
                load_pilot(path)
            path.write_text("text,campaign_id,original_length\nexample,001,7\n")
            self.assertEqual(load_pilot(path).campaign_id.tolist(), ["001"])


if __name__ == "__main__":
    unittest.main()

"""Synthetic checks of the positive-only campaign pilot calculations."""

import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from scripts.audit_campaign_pilot import load_pilot, report_contrast


def cohort(values):
    return pd.DataFrame(
        [(f"synthetic-{i}", outcome) for i, outcomes in enumerate(values) for outcome in outcomes],
        columns=["campaign_id", "difference"],
    )


def summarize(short, medium):
    output = StringIO()
    with redirect_stdout(output):
        report_contrast(cohort(short), cohort(medium))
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
        self.assertIn("[35.19, 114.81] pp", result)
        self.assertIn("clustered / independent): 3.226", result)
        self.assertIn("1060 positives", result)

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

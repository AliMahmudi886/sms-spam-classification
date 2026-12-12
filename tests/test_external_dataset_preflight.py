"""Exercise preflight decisions with fictional metadata only."""

import json
import unittest
from pathlib import Path

from scripts.preflight_external_dataset import assess


class ExternalDatasetPreflightTest(unittest.TestCase):
    def setUp(self):
        example = Path(__file__).resolve().parents[1] / "docs/external_dataset_manifest.synthetic.json"
        self.manifest = json.loads(example.read_text(encoding="utf-8"))

    def test_complete_metadata_is_eligible_for_initial_review_only(self):
        status, reasons = assess(self.manifest)
        self.assertEqual(status, "eligible_for_initial_review")
        self.assertIn("authorize no performance or generalization claims", reasons[0])

    def test_positive_only_metadata_with_unknown_campaigns_limits_claims(self):
        for band in self.manifest["post_cleaning_counts"].values():
            band["legitimate"] = 0
        self.manifest["campaign_assignment_basis"] = "unknown"
        status, reasons = assess(self.manifest)
        self.assertEqual(status, "insufficient_evidence")
        self.assertTrue(any("error-rate claims" in reason for reason in reasons))
        self.assertTrue(any("campaign generalization" in reason for reason in reasons))

    def test_unknown_provenance_blocks_review(self):
        self.manifest["training_independence_basis"] = "unknown"
        self.manifest["campaign_id_field"] = "unknown"
        status, reasons = assess(self.manifest)
        self.assertEqual(status, "blocked")
        self.assertTrue(any("provenance basis" in reason for reason in reasons))

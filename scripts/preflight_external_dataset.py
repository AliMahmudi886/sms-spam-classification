"""Screen a local JSON manifest before inspecting external SMS records."""

import argparse
import json
import re
from pathlib import Path


def assess(manifest):
    if not isinstance(manifest, dict):
        return "blocked", ["Manifest must be a JSON object."]

    def declared(key):
        value = manifest.get(key)
        return isinstance(value, str) and value.strip().casefold() not in {
            "", "unknown", "pending", "none", "n/a",
        }

    blockers = [
        f"Missing or unresolved declaration: {key}."
        for key in ("source", "release", "artifact_id", "use_terms", "spam_definition")
        if not declared(key)
    ]
    sha256 = manifest.get("sha256")
    if not isinstance(sha256, str) or not re.fullmatch(r"[a-fA-F0-9]{64}", sha256):
        blockers.append("A declared SHA-256 with 64 hexadecimal digits is required.")
    for key in ("use_review", "privacy_review"):
        if manifest.get(key) != "cleared":
            blockers.append(f"{key} must be declared cleared for the proposed review.")
    if not declared("training_independence_basis"):
        blockers.append("Independence from training has no declared provenance basis.")

    counts = manifest.get("post_cleaning_counts")
    if not isinstance(counts, dict) or any(
        not isinstance(counts.get(band), dict)
        or any(type(counts[band].get(label)) is not int or counts[band][label] < 0
               for label in ("spam", "legitimate"))
        for band in ("short", "medium")
    ):
        blockers.append("Short and medium counts require nonnegative integers for both labels.")
    if blockers:
        return "blocked", blockers

    limitations = []
    if not declared("legitimate_definition") or any(
        counts[band]["legitimate"] == 0 for band in ("short", "medium")
    ):
        limitations.append("Insufficient evidence for error-rate claims: legitimate class support or definition is missing.")
    if any(counts[band]["spam"] == 0 for band in ("short", "medium")):
        limitations.append("Insufficient evidence for a short-versus-medium recall comparison.")
    if not declared("campaign_id_field") or not declared("campaign_assignment_basis"):
        limitations.append("Insufficient evidence for campaign generalization: group identifiers or assignment provenance are unresolved.")
    status = "insufficient_evidence" if limitations else "eligible_for_initial_review"
    return status, limitations + [
        "Declarations and counts are unverified and authorize no performance or generalization claims."
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        report = {"status": "blocked", "reasons": ["Manifest is unreadable or invalid JSON."]}
    else:
        status, reasons = assess(manifest)
        report = {"status": status, "reasons": reasons}
    print(json.dumps(report, indent=2))
    return int(report["status"] == "blocked")


if __name__ == "__main__":
    raise SystemExit(main())

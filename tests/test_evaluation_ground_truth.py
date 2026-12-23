import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TRANSCRIPT_DIR = ROOT / "datasets" / "sample_transcripts"
GROUND_TRUTH_DIR = ROOT / "datasets" / "evaluation" / "ground_truth"

CANONICAL_TYPES = {
    "project_objective",
    "requirement",
    "commitment",
    "deadline",
    "deadline_revision",
    "budget_information",
    "potential_contradiction",
    "pending_action",
    "planned_action",
    "unresolved_question",
    "proposal",
    "feature_proposal",
    "technology_proposal",
    "design_proposal",
}

CANONICAL_STATUSES = {
    "accepted",
    "active",
    "proposed",
    "pending",
    "planned",
    "revised",
    "contested",
    "unresolved",
}


def transcript_segments(path):
    segments = []
    segment_number = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        segment_number += 1
        if ": " in line:
            speaker, text = line.split(": ", 1)
        else:
            speaker, text = "Unknown", line
        segments.append({"id": f"S{segment_number}", "speaker": speaker, "text": text})
    return segments


class EvaluationGroundTruthTests(unittest.TestCase):
    def test_exactly_six_valid_ground_truth_files(self):
        files = sorted(GROUND_TRUTH_DIR.glob("*.json"))
        self.assertEqual(len(files), 6)
        for path in files:
            with path.open("r", encoding="utf-8") as handle:
                json.load(handle)

    def test_segments_match_original_transcripts(self):
        for transcript in sorted(TRANSCRIPT_DIR.glob("*.txt")):
            ground_truth = GROUND_TRUTH_DIR / f"{transcript.stem}.json"
            self.assertTrue(ground_truth.exists(), ground_truth)
            with ground_truth.open("r", encoding="utf-8") as handle:
                data = json.load(handle)

            expected = transcript_segments(transcript)
            self.assertEqual(data["conversation_id"], transcript.stem)
            self.assertEqual(data["segments"], expected)

    def test_finding_ids_are_unique_and_taxonomy_is_canonical(self):
        for path in sorted(GROUND_TRUTH_DIR.glob("*.json")):
            with path.open("r", encoding="utf-8") as handle:
                data = json.load(handle)

            finding_ids = [finding["id"] for finding in data["findings"]]
            self.assertEqual(len(finding_ids), len(set(finding_ids)), path)
            for finding in data["findings"]:
                self.assertIn(finding["type"], CANONICAL_TYPES, path)
                self.assertIn(finding["status"], CANONICAL_STATUSES, path)

    def test_evidence_references_are_valid_segments(self):
        for path in sorted(GROUND_TRUTH_DIR.glob("*.json")):
            with path.open("r", encoding="utf-8") as handle:
                data = json.load(handle)

            segment_ids = {segment["id"] for segment in data["segments"]}
            for finding in data["findings"]:
                evidence_ids = finding["evidence_segment_ids"]
                self.assertTrue(evidence_ids, finding["id"])
                self.assertTrue(set(evidence_ids).issubset(segment_ids), (path, finding["id"]))


if __name__ == "__main__":
    unittest.main()

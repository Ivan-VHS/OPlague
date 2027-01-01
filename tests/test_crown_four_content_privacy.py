import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "config/policies/crown-four-content-privacy.v1.json"


class CrownFourContentPrivacyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policy = json.loads(POLICY.read_text(encoding="utf-8"))

    def test_policy_is_for_kairo_and_crown_four(self):
        self.assertEqual(self.policy["game_id"], "crown-four")
        self.assertEqual(self.policy["identity"]["player_character_id"], "kairo")
        self.assertTrue(self.policy["identity"]["synthetic_character_required"])

    def test_personal_sources_are_disabled(self):
        self.assertTrue(all(value is False for value in self.policy["source_data"].values()))
        self.assertFalse(self.policy["identity"]["derivation_from_identifiable_person"])
        self.assertFalse(self.policy["identity"]["personal_likeness_targeted"])

    def test_private_metadata_is_removed(self):
        metadata = self.policy["asset_metadata"]
        self.assertEqual(metadata["exif_policy"], "strip")
        self.assertEqual(metadata["xmp_policy"], "strip")
        self.assertTrue(all(value is False for key, value in metadata.items() if key.endswith("_allowed")))

    def test_runtime_is_offline_and_fail_closed(self):
        self.assertTrue(all(value is False for value in self.policy["runtime"].values()))
        self.assertTrue(self.policy["enforcement"]["fail_closed"])
        self.assertTrue(self.policy["enforcement"]["verify_asset_hashes"])
        self.assertFalse(self.policy["enforcement"]["audit_log_contains_personal_data"])

    def test_asset_allowlist_is_minimal(self):
        self.assertEqual(
            set(self.policy["allowed_asset_types"]),
            {"image/png", "audio/wav", "application/json", "text/plain"}
        )


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import hashlib
import unittest
from datetime import datetime

from tools.dry_run import build_dry_run_plan, check_plan_freshness


class PlanExpiryTests(unittest.TestCase):
    def _plan(self, created_at: str | None = None) -> dict:
        package_digest = hashlib.sha256(b"package").hexdigest()
        inf_digest = hashlib.sha256(b"inf").hexdigest()
        return build_dry_run_plan(
            device={
                "instance_id": r"PCI\\VEN_1234&DEV_5678",
                "hardware_ids": [r"PCI\\VEN_1234&DEV_5678"],
            },
            package={
                "package_id": "test.driver",
                "sha256": package_digest,
                "device_ids": [r"PCI\\VEN_1234&DEV_5678"],
            },
            match={
                "matched": True,
                "match_type": "hardware-id",
                "matched_device_id": r"PCI\\VEN_1234&DEV_5678",
                "matched_inf_id": r"PCI\\VEN_1234&DEV_5678",
            },
            audit_status="passed",
            signature_status="trusted",
            inf_sha256=inf_digest,
            created_at=created_at,
        )

    def test_plan_has_fifteen_minute_expiry(self) -> None:
        plan = self._plan("2026-12-28T10:00:00Z")
        created = datetime.fromisoformat(plan["created_at"].replace("Z", "+00:00"))
        expires = datetime.fromisoformat(plan["expires_at"].replace("Z", "+00:00"))
        self.assertEqual((expires - created).total_seconds(), 900.0)

    def test_expired_plan_fails_freshness_check(self) -> None:
        plan = self._plan("2024-01-01T00:00:00Z")
        result = check_plan_freshness(
            plan,
            current_package_sha256=hashlib.sha256(b"package").hexdigest(),
            current_device_instance_id=r"PCI\\VEN_1234&DEV_5678",
        )
        self.assertFalse(result["fresh"])
        self.assertTrue(any("expired" in reason for reason in result["reasons"]))

    def test_timezone_less_created_at_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "timezone"):
            self._plan("2026-12-28T10:00:00")


if __name__ == "__main__":
    unittest.main()

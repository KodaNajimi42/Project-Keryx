import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from keryx_gate import GateStore, add_calendar_months, evaluate_gate


class GateEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 2, 12, tzinfo=timezone.utc)

    def test_member_meeting_all_requirements_is_eligible(self):
        evaluation = evaluate_gate(
            account_created_at=datetime(2026, 10, 2, 12, tzinfo=timezone.utc),
            joined_at=datetime(2026, 11, 30, 12, tzinfo=timezone.utc),
            message_count=20,
            rules_pending=False,
            restricted=False,
            account_age_months=2,
            member_age_days=2,
            message_requirement=20,
            now=self.now,
        )
        self.assertTrue(evaluation.eligible)
        self.assertEqual(evaluation.blockers, ())

    def test_calendar_month_requirement_handles_shorter_months(self):
        created_at = datetime(2026, 8, 31, 12, tzinfo=timezone.utc)
        self.assertEqual(
            add_calendar_months(created_at, 2),
            datetime(2026, 10, 31, 12, tzinfo=timezone.utc),
        )

    def test_reports_all_unmet_requirements(self):
        evaluation = evaluate_gate(
            account_created_at=datetime(2026, 11, 30, 12, tzinfo=timezone.utc),
            joined_at=datetime(2026, 12, 1, 12, tzinfo=timezone.utc),
            message_count=17,
            rules_pending=True,
            restricted=True,
            account_age_months=2,
            member_age_days=2,
            message_requirement=20,
            now=self.now,
        )
        self.assertFalse(evaluation.eligible)
        self.assertEqual(len(evaluation.blockers), 5)
        self.assertTrue(
            any("Send 3 more messages" in blocker for blocker in evaluation.blockers)
        )


class GateStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.database = Path(self.temp_directory.name) / "gate.db"
        self.store = GateStore(str(self.database), pending_retention_days=30)

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_message_count_does_not_overwrite_staff_denial(self):
        self.store.set_status(42, "denied", "Staff review required")
        record = self.store.increment_message(42)
        self.assertEqual(record.message_count, 1)
        self.assertEqual(record.status, "denied")
        self.assertEqual(record.reason, "Staff review required")

    def test_expired_pending_records_are_deleted_but_denials_are_preserved(self):
        old = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.store.set_status(1, "pending", now=old)
        self.store.set_status(2, "denied", "Denied", now=old)

        self.store.delete_expired_pending_records(
            now=datetime(2026, 3, 1, tzinfo=timezone.utc)
        )

        self.assertEqual(self.store.get_record(1).status, "unverified")
        self.assertEqual(self.store.get_record(2).status, "denied")


if __name__ == "__main__":
    unittest.main()

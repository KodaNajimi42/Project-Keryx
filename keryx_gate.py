"""Persistent, privacy-conscious eligibility checks for Keryx Gate."""

import calendar
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path


@dataclass(frozen=True)
class GateRecord:
    user_id: int
    message_count: int
    status: str
    reason: str
    updated_at: str


@dataclass(frozen=True)
class GateEvaluation:
    eligible: bool
    blockers: tuple[str, ...]


def add_calendar_months(when: datetime, months: int) -> datetime:
    """Return a timezone-aware timestamp moved forward by whole calendar months."""
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)

    month_index = when.month - 1 + months
    year = when.year + month_index // 12
    month = month_index % 12 + 1
    day = min(when.day, calendar.monthrange(year, month)[1])
    return when.replace(year=year, month=month, day=day)


def evaluate_gate(
    *,
    account_created_at: datetime | None,
    joined_at: datetime | None,
    message_count: int,
    rules_pending: bool,
    restricted: bool,
    account_age_months: int,
    member_age_days: int,
    message_requirement: int,
    now: datetime | None = None,
) -> GateEvaluation:
    """Evaluate transparent, Discord-native gate requirements for one member."""
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)

    blockers: list[str] = []

    if rules_pending:
        blockers.append("Finish Discord's Rules Screening before verifying.")

    if account_created_at is None:
        blockers.append("Keryx could not read this account's creation date.")
    else:
        account_eligible_at = add_calendar_months(account_created_at, account_age_months)
        if now < account_eligible_at:
            blockers.append(
                "Account must be at least "
                f"{account_age_months} months old (eligible {account_eligible_at.date().isoformat()})."
            )

    if joined_at is None:
        blockers.append("Keryx could not read when you joined this server.")
    else:
        member_eligible_at = joined_at + timedelta(days=member_age_days)
        if now < member_eligible_at:
            blockers.append(
                "Be in this server for at least "
                f"{member_age_days} days (eligible {member_eligible_at.date().isoformat()})."
            )

    remaining_messages = max(0, message_requirement - message_count)
    if remaining_messages:
        blockers.append(
            f"Send {remaining_messages} more message"
            f"{'s' if remaining_messages != 1 else ''} in this server."
        )

    if restricted:
        blockers.append("You currently have a Keryx restriction. Please contact staff.")

    return GateEvaluation(eligible=not blockers, blockers=tuple(blockers))


class GateStore:
    """Stores gate counts and staff decisions without retaining message contents."""

    def __init__(self, database_path: str, pending_retention_days: int = 365):
        self.database_path = Path(database_path)
        self.pending_retention_days = pending_retention_days
        self._initialize_database()
        self.delete_expired_pending_records()

    def _connect(self):
        return sqlite3.connect(self.database_path)

    def _initialize_database(self):
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS gate_members (
                    user_id INTEGER PRIMARY KEY,
                    message_count INTEGER NOT NULL DEFAULT 0,
                    status TEXT NOT NULL DEFAULT 'unverified',
                    reason TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL
                )
                """
            )

    def get_record(self, user_id: int) -> GateRecord:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT user_id, message_count, status, reason, updated_at
                FROM gate_members WHERE user_id = ?
                """,
                (user_id,),
            ).fetchone()

        if row:
            return GateRecord(*row)

        return GateRecord(user_id, 0, "unverified", "", "")

    def increment_message(self, user_id: int, *, now: datetime | None = None) -> GateRecord:
        timestamp = (now or datetime.now(timezone.utc)).isoformat()
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO gate_members (user_id, message_count, status, reason, updated_at)
                VALUES (?, 1, 'unverified', '', ?)
                ON CONFLICT (user_id) DO UPDATE SET
                    message_count = message_count + 1,
                    updated_at = excluded.updated_at
                """,
                (user_id, timestamp),
            )
        return self.get_record(user_id)

    def set_status(
        self,
        user_id: int,
        status: str,
        reason: str = "",
        *,
        now: datetime | None = None,
    ) -> GateRecord:
        timestamp = (now or datetime.now(timezone.utc)).isoformat()
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO gate_members (user_id, message_count, status, reason, updated_at)
                VALUES (?, 0, ?, ?, ?)
                ON CONFLICT (user_id) DO UPDATE SET
                    status = excluded.status,
                    reason = excluded.reason,
                    updated_at = excluded.updated_at
                """,
                (user_id, status, reason, timestamp),
            )
        return self.get_record(user_id)

    def delete_expired_pending_records(self, *, now: datetime | None = None):
        """Remove inactive unverified/pending count records after the retention period."""
        now = now or datetime.now(timezone.utc)
        cutoff = (now - timedelta(days=self.pending_retention_days)).isoformat()
        with self._connect() as connection:
            connection.execute(
                """
                DELETE FROM gate_members
                WHERE status IN ('unverified', 'pending') AND updated_at < ?
                """,
                (cutoff,),
            )

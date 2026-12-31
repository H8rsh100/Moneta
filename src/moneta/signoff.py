"""IO sign-off records for a suggested allocation.

SOP paragraph 11, Process 2(e) provides that investigating officers holding
competing claims "would be expected to agree or disagree with the conclusions
so offered with due justifications", and that all efforts should be made to
reach consensus about the share of each victim.

This module records those decisions. It enforces the SOP's "due
justifications" requirement — a decision cannot be recorded without one —
and timestamps every entry so that time-to-consensus can be measured against
the manual baseline. Moneta records the decision; it never makes it.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal

Decision = Literal["agree", "disagree"]

_MIN_JUSTIFICATION_CHARS = 15


@dataclass(frozen=True)
class SignOff:
    """One IO's recorded decision on a suggested allocation."""

    io_id: str
    state: str
    decision: Decision
    justification: str
    recorded_at: datetime


@dataclass
class SignOffLog:
    """Append-only log of sign-offs for one allocation round."""

    entries: list[SignOff] = field(default_factory=list)

    def record(
        self,
        io_id: str,
        state: str,
        decision: Decision,
        justification: str,
        recorded_at: datetime | None = None,
    ) -> SignOff:
        """Record a decision, rejecting empty or token justifications."""
        if decision not in ("agree", "disagree"):
            raise ValueError("decision must be 'agree' or 'disagree'")
        text = justification.strip()
        if len(text) < _MIN_JUSTIFICATION_CHARS:
            raise ValueError(
                "the SOP requires due justifications: record a justification "
                f"of at least {_MIN_JUSTIFICATION_CHARS} characters"
            )
        entry = SignOff(
            io_id=io_id.strip(),
            state=state.strip(),
            decision=decision,
            justification=text,
            recorded_at=recorded_at or datetime.now(timezone.utc),
        )
        if not entry.io_id or not entry.state:
            raise ValueError("io_id and state are required")
        self.entries.append(entry)
        return entry

    def latest_by_io(self) -> dict[str, SignOff]:
        """The most recent decision per IO (later entries supersede)."""
        return {e.io_id: e for e in self.entries}

    def status(self) -> dict[str, Decision]:
        return {io: e.decision for io, e in self.latest_by_io().items()}

    def consensus_reached(self, expected_ios: set[str]) -> bool:
        """True when every expected IO has recorded a latest decision of
        'agree'. A single 'agree' or an absent IO means no consensus."""
        latest = self.latest_by_io()
        if not expected_ios or not expected_ios <= set(latest):
            return False
        return all(latest[io].decision == "agree" for io in expected_ios)

    def time_to_consensus(self, expected_ios: set[str]) -> float | None:
        """Seconds from the first recorded entry to consensus, or ``None``
        if consensus has not been reached. This is the metric that will be
        compared against the manual baseline."""
        if not self.entries or not self.consensus_reached(expected_ios):
            return None
        first = min(e.recorded_at for e in self.entries)
        # Consensus completes when the last required agreement lands, taking
        # superseding entries into account via latest_by_io.
        latest = self.latest_by_io()
        completion = max(latest[io].recorded_at for io in expected_ios)
        return (completion - first).total_seconds()

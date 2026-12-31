"""Tests for IO sign-off records."""

from datetime import datetime, timedelta, timezone

import pytest

from moneta.signoff import SignOffLog

T0 = datetime(2026, 1, 20, 10, 0, tzinfo=timezone.utc)
IOS = {"IO-MH", "IO-DL"}


def test_records_a_justified_decision():
    log = SignOffLog()
    entry = log.record(
        "IO-MH", "Maharashtra", "agree", "Shares match the money trail.",
        recorded_at=T0,
    )
    assert entry.decision == "agree"
    assert entry.recorded_at == T0
    assert len(log.entries) == 1


def test_rejects_missing_justification():
    """The SOP requires 'due justifications' — an empty box must fail."""
    log = SignOffLog()
    with pytest.raises(ValueError, match="justification"):
        log.record("IO-MH", "Maharashtra", "agree", "   ", recorded_at=T0)


def test_rejects_token_justification():
    log = SignOffLog()
    with pytest.raises(ValueError, match="justification"):
        log.record("IO-MH", "Maharashtra", "disagree", "ok", recorded_at=T0)


def test_rejects_unknown_decision():
    log = SignOffLog()
    with pytest.raises(ValueError, match="agree"):
        log.record("IO-MH", "Maharashtra", "abstain", "A real justification here.",
                   recorded_at=T0)


def test_rejects_missing_identity():
    log = SignOffLog()
    with pytest.raises(ValueError, match="required"):
        log.record("", "Maharashtra", "agree", "A real justification here.",
                   recorded_at=T0)


def test_consensus_requires_all_expected_ios():
    log = SignOffLog()
    log.record("IO-MH", "Maharashtra", "agree", "Verified against the trail.",
               recorded_at=T0)
    assert not log.consensus_reached(IOS)  # IO-DL has not responded
    log.record("IO-DL", "Delhi", "agree", "Verified against the trail.",
               recorded_at=T0 + timedelta(minutes=5))
    assert log.consensus_reached(IOS)


def test_single_disagreement_blocks_consensus():
    log = SignOffLog()
    log.record("IO-MH", "Maharashtra", "agree", "Verified against the trail.",
               recorded_at=T0)
    log.record("IO-DL", "Delhi", "disagree", "Hold amount appears incorrect.",
               recorded_at=T0 + timedelta(minutes=5))
    assert not log.consensus_reached(IOS)
    assert log.time_to_consensus(IOS) is None


def test_later_entry_supersedes():
    log = SignOffLog()
    log.record("IO-DL", "Delhi", "disagree", "Hold amount appears incorrect.",
               recorded_at=T0)
    assert log.status()["IO-DL"] == "disagree"
    log.record("IO-DL", "Delhi", "agree", "Re-checked; hold confirmed correct.",
               recorded_at=T0 + timedelta(minutes=10))
    assert log.status()["IO-DL"] == "agree"
    assert log.consensus_reached({"IO-DL"})


def test_time_to_consensus_measured_in_seconds():
    log = SignOffLog()
    log.record("IO-MH", "Maharashtra", "agree", "Verified against the trail.",
               recorded_at=T0)
    log.record("IO-DL", "Delhi", "agree", "Verified against the trail.",
               recorded_at=T0 + timedelta(minutes=12))
    elapsed = log.time_to_consensus(IOS)
    assert elapsed == 12 * 60


def test_time_to_consensus_none_before_completion():
    log = SignOffLog()
    log.record("IO-MH", "Maharashtra", "agree", "Verified against the trail.",
               recorded_at=T0)
    assert log.time_to_consensus(IOS) is None

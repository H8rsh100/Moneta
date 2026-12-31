"""Tests for late-complaint recomputation and its change narrative."""

from moneta.attribution import Assumption, ClaimInput, attribute
from moneta.illustration2 import AVAILABLE_BALANCE, CLAIMS, PUBLISHED_SHARES_PAISE
from moneta.recompute import recompute

BALANCE_PAISE = AVAILABLE_BALANCE * 100


def _initial() -> list[ClaimInput]:
    """First four claims of Illustration 2 (W's complaint is late)."""
    return [
        ClaimInput(c.complainant, c.disputed_amount * 100) for c in CLAIMS[:4]
    ]


def _updated() -> list[ClaimInput]:
    return [ClaimInput(c.complainant, c.disputed_amount * 100) for c in CLAIMS]


def test_late_claim_changes_every_share():
    result = recompute(_initial(), _updated(), BALANCE_PAISE, Assumption.FIFO)
    assert result.has_changes
    assert {c.claimant for c in result.changes} == {"X", "V", "Y", "Z", "W"}
    late = next(c for c in result.changes if c.claimant == "W")
    assert late.before_paise == 0
    assert late.after_paise > 0


def test_recomputed_allocation_matches_published_figures():
    """After the late complaint lands, the allocation must equal the SOP's
    published figures exactly."""
    result = recompute(_initial(), _updated(), BALANCE_PAISE, Assumption.FIFO)
    actual = {a.claimant: a.share_paise for a in result.after.attributions}
    assert actual == PUBLISHED_SHARES_PAISE


def test_no_money_created_or_lost():
    """Deltas must net to zero: a late complaint only moves money between
    claims, it never changes the total allocated."""
    result = recompute(_initial(), _updated(), BALANCE_PAISE, Assumption.FIFO)
    assert result.before.total_share_paise == BALANCE_PAISE
    assert result.after.total_share_paise == BALANCE_PAISE
    assert sum(c.delta_paise for c in result.changes) == 0


def test_every_change_carries_a_reason():
    result = recompute(_initial(), _updated(), BALANCE_PAISE, Assumption.FIFO)
    for change in result.changes:
        assert len(change.reason) > 40
    late_reason = next(c for c in result.changes if c.claimant == "W").reason
    assert "New claim" in late_reason
    assert "W" in late_reason


def test_summary_reports_the_movement():
    result = recompute(_initial(), _updated(), BALANCE_PAISE, Assumption.FIFO)
    assert "shares changed" in result.summary
    assert "W" in result.summary
    assert "unchanged" in result.summary


def test_identical_claims_yield_no_changes():
    result = recompute(_initial(), _initial(), BALANCE_PAISE, Assumption.FIFO)
    assert not result.has_changes
    assert result.changes == ()
    assert "No share changed" in result.summary


def test_after_report_still_carries_label_and_footer():
    result = recompute(_initial(), _updated(), BALANCE_PAISE, Assumption.FIFO)
    for a in result.after.attributions:
        assert a.label
        assert a.reason
    assert "Mixing assumption" in result.after.assumption_footer


def test_removed_claim_is_redistributed():
    """A withdrawn claim must free its share for the remaining claims."""
    result = recompute(_updated(), _initial(), BALANCE_PAISE, Assumption.FIFO)
    withdrawn = next(c for c in result.changes if c.claimant == "W")
    assert withdrawn.after_paise == 0
    assert "withdrawn" in withdrawn.reason.lower()
    assert result.after.total_share_paise == BALANCE_PAISE

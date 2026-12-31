"""Validation against SOP Annexure V, Illustration 2.

These tests reproduce the exact figures published by the Ministry of Home
Affairs for a commingled, multi-victim pool. They are the project's
credibility anchor: if they pass, the engine computes shares exactly as the
SOP's own worked example does.
"""

from moneta.attribution import (
    Assumption,
    ClaimInput,
    attribute,
    compute_holds,
)
from moneta.illustration2 import (
    AVAILABLE_BALANCE,
    CLAIMS,
    LEDGER,
    PUBLISHED_SHARES_PAISE,
    TOTAL_DISPUTED,
)
from moneta.money import format_inr

BALANCE_PAISE = AVAILABLE_BALANCE * 100


def _claims() -> list[ClaimInput]:
    return [ClaimInput(c.complainant, c.disputed_amount * 100) for c in CLAIMS]


def test_reproduces_published_shares_exactly():
    """The engine must match all five paisa-precision published figures."""
    report = attribute(_claims(), BALANCE_PAISE, Assumption.FIFO)
    actual = {a.claimant: a.share_paise for a in report.attributions}
    assert actual == PUBLISHED_SHARES_PAISE


def test_shares_sum_to_available_balance():
    report = attribute(_claims(), BALANCE_PAISE, Assumption.FIFO)
    assert report.total_share_paise == BALANCE_PAISE
    assert report.unallocated_paise == 0


def test_reproduces_published_hold_column():
    """Holds must follow the SOP's complaint-order (FIFO) consumption.

    Published hold column: X 50,000; V 85,326; Y 50,000; Z 21,217; W 0.
    """
    holds = compute_holds(_claims(), BALANCE_PAISE, Assumption.FIFO)
    expected = [c.hold * 100 for c in CLAIMS]
    assert holds == expected


def test_every_result_carries_label_and_reason():
    """Guardrail: no bare numbers; every share has a label and a reason."""
    report = attribute(_claims(), BALANCE_PAISE, Assumption.FIFO)
    for a in report.attributions:
        assert a.label in ("reasonably attributed", "commingled - pro-rata")
        assert a.reason.strip()
        assert len(a.reason) > 40  # a real sentence, not a placeholder


def test_report_carries_assumption_footer():
    report = attribute(_claims(), BALANCE_PAISE, Assumption.FIFO)
    assert "Mixing assumption" in report.assumption_footer
    assert "investigating officer decides" in report.assumption_footer


def test_z_share_exceeds_hold_is_flagged_as_note():
    """The published example pays Z more than Z's hold; it must be surfaced."""
    report = attribute(_claims(), BALANCE_PAISE, Assumption.FIFO)
    z = report.by_claimant("Z")
    assert z.share_paise > z.hold_paise
    assert any("exceeds the amount held" in n for n in z.notes)


def test_w_share_with_zero_hold_is_paid():
    """The published example pays W despite a zero hold; it must be reproduced."""
    report = attribute(_claims(), BALANCE_PAISE, Assumption.FIFO)
    w = report.by_claimant("W")
    assert w.hold_paise == 0
    assert w.share_paise == PUBLISHED_SHARES_PAISE["W"]


def test_cap_at_hold_flag_caps_and_reports_residual():
    """Optional cap setting (pending mentor clarification) must not silently
    redistribute: any residual is reported as unallocated."""
    report = attribute(_claims(), BALANCE_PAISE, Assumption.FIFO, cap_at_hold=True)
    for a in report.attributions:
        assert a.share_paise <= a.hold_paise
    assert report.unallocated_paise > 0
    assert report.total_share_paise + report.unallocated_paise == BALANCE_PAISE
    assert any("unallocated" in n for n in report.notes)


def test_single_claim_is_reasonably_attributed():
    report = attribute([ClaimInput("V", 85_326 * 100)], BALANCE_PAISE)
    (a,) = report.attributions
    assert a.label == "reasonably attributed"
    assert a.share_paise == 85_326 * 100


def test_ledger_balance_chain_is_consistent():
    """The published statement must chain: each row's balance follows the
    previous one, ending at the post-seizure balance used for allocation."""
    previous = 0
    for row in LEDGER:
        expected = previous + row.credit - row.debit
        assert row.balance == expected
        previous = row.balance
    assert LEDGER[-1].balance == AVAILABLE_BALANCE
    assert sum(c.hold for c in CLAIMS) == AVAILABLE_BALANCE
    assert TOTAL_DISPUTED == 253_769


def test_formatting_uses_indian_grouping():
    assert format_inr(4_069_508) == "Rs 40,695.08"
    assert format_inr(BALANCE_PAISE) == "Rs 2,06,543.00"

"""Tests for the recompute comparison chart."""

from delta_chart import build_share_comparison
from moneta.attribution import ClaimInput
from moneta.illustration2 import AVAILABLE_BALANCE, CLAIMS
from moneta.recompute import recompute

BALANCE_PAISE = AVAILABLE_BALANCE * 100


def _result():
    def claims(rows):
        return [ClaimInput(c.complainant, c.disputed_amount * 100) for c in rows]

    return recompute(claims(CLAIMS[:4]), claims(CLAIMS), BALANCE_PAISE)


def test_chart_has_before_and_after_series():
    fig = build_share_comparison(_result())
    assert [t.name for t in fig.data] == ["Before", "After"]


def test_after_bars_match_recomputed_shares():
    fig = build_share_comparison(_result())
    after = fig.data[1]
    assert list(after.x) == ["X", "V", "Y", "Z", "W"]
    assert list(after.y) == [
        40_695.08,
        69_446.97,
        40_695.08,
        24_417.05,
        31_288.82,
    ]


def test_hover_carries_indian_grouped_rupee_figures():
    fig = build_share_comparison(_result())
    for trace in fig.data:
        assert all(str(value).startswith("₹") for value in trace.customdata)
        assert "%{customdata}" in trace.hovertemplate


def test_delta_annotations_show_movement_direction():
    from components import inr

    result = _result()
    fig = build_share_comparison(result)
    texts = " ".join(a["text"] for a in fig.layout.annotations)
    for change in result.changes:
        assert change.delta_paise != 0
        arrow = "▲" if change.delta_paise > 0 else "▼"
        expected = f"{arrow} {inr(abs(change.delta_paise))}"
        assert expected in texts, change.claimant
    # The late claimant W gains from zero; every earlier claimant gives up.
    w = next(c for c in result.changes if c.claimant == "W")
    assert w.delta_paise > 0
    assert any(c.delta_paise < 0 for c in result.changes)


def test_axis_carries_no_bare_tick_numbers():
    """Exact figures live in hover and annotations only; the axis is
    unlabelled so no western-grouped number can be mistaken for output."""
    fig = build_share_comparison(_result())
    assert fig.layout.yaxis.showticklabels is False

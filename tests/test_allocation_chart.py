"""Tests for the allocation composition chart."""

from allocation_chart import build_allocation_chart
from moneta.attribution import Assumption, attribute
from moneta.illustration2 import AVAILABLE_BALANCE, CLAIMS
from moneta.attribution import ClaimInput

BALANCE_PAISE = AVAILABLE_BALANCE * 100


def _report():
    claims = [ClaimInput(c.complainant, c.disputed_amount * 100) for c in CLAIMS]
    return attribute(claims, BALANCE_PAISE, Assumption.FIFO)


def test_one_bar_per_claimant_ordered_by_state_then_share():
    fig = build_allocation_chart(_report())
    assert len(fig.data) == 1
    # All Illustration 2 claims are commingled, so order is by share.
    assert list(fig.data[0].y) == ["V", "X", "Y", "W", "Z"]


def test_bars_carry_exact_rupee_amounts_in_hover():
    fig = build_allocation_chart(_report())
    hover = fig.data[0].customdata
    assert any("₹40,695.08" in h for h in hover)
    assert fig.data[0].hovertemplate == "%{customdata}<extra></extra>"


def test_axis_carries_no_bare_tick_numbers():
    fig = build_allocation_chart(_report())
    assert fig.layout.xaxis.showticklabels is False


def test_bar_colours_come_from_state_tokens():
    from theme import state_for_label

    fig = build_allocation_chart(_report())
    expected = {
        state_for_label(a.label).accent
        for a in _report().attributions
    }
    assert set(fig.data[0].marker.color) == expected


def test_annotation_lists_the_states_shown():
    fig = build_allocation_chart(_report())
    note = fig.layout.annotations[0]["text"]
    assert "Bar colour" in note
    assert "Commingled - pro-rata" in note


def test_left_margin_fits_the_claimant_labels():
    """The y axis carries claimant names; a tight margin clips them."""
    fig = build_allocation_chart(_report())
    assert fig.layout.margin.l >= 90

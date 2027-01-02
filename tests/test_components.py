"""Tests for shared rendering components."""

import dataclasses
import re

import pytest

from components import (
    assumption_footer,
    change_card,
    claimant_card,
    consensus_status,
    decision_pill,
    delta_pill,
    headline_metrics,
    masthead,
    copy_button,
    section_index,
    section_marker,
    state_chip,
)
from moneta.attribution import Attribution
from moneta.recompute import ShareChange
from theme import (
    ACCENT,
    DELTA_DOWN,
    DELTA_FLAT,
    DELTA_UP,
    STATE_ATTRIBUTED,
    STATE_DISPUTED,
    STATE_PRO_RATA,
    SURFACE,
)


def test_chip_renders_known_label_with_state_colours():
    html = state_chip("reasonably attributed")
    assert STATE_ATTRIBUTED.fg in html
    assert STATE_ATTRIBUTED.bg in html
    assert STATE_ATTRIBUTED.label in html
    assert "moneta-chip" in html


def test_chip_renders_pro_rata_label():
    html = state_chip("commingled - pro-rata")
    assert STATE_PRO_RATA.fg in html
    assert STATE_PRO_RATA.bg in html


def test_chip_accepts_typographic_dash_variant():
    html = state_chip("Commingled \u2014 Pro-Rata")
    assert STATE_PRO_RATA.bg in html
    assert STATE_PRO_RATA.label in html


def test_unknown_label_keeps_its_text_with_disputed_treatment():
    """A future engine label must render visibly, not bare."""
    html = state_chip("some future label")
    assert "some future label" in html
    assert STATE_DISPUTED.bg in html
    assert STATE_DISPUTED.fg in html


def test_chip_escapes_html_in_labels():
    html = state_chip("<script>alert('x')</script>")
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_figure_strip_sets_a_six_unit_grid():
    """Counts and money share one strip; money takes the wider cells."""
    html = headline_metrics(
        (
            ("Victims", "7", 2),
            ("Pool balance", "₹3,76,014.79", 3),
        )
    )
    assert 'class="moneta-figures"' in html
    assert html.count('class="moneta-figure"') == 2
    assert "grid-column:span 2" in html
    assert "grid-column:span 3" in html
    assert "₹3,76,014.79" in html  # the figure prints in full
    assert "Pool balance" in html


def test_figure_size_shrinks_as_the_figure_grows():
    """A count is display scale; a rupee amount never overflows its cell."""
    counts = headline_metrics((("Victims", "17", 2),))
    money = headline_metrics((("Pool balance", "₹3,76,014.79", 3),))
    assert 'font-size:40px' in counts
    assert 'font-size:28px' in money
    assert "font-size:40px" not in money


def test_figure_strip_escapes_labels_and_values():
    html = headline_metrics((("<script>", "<img onerror=1>", 2),))
    assert "<script>" not in html
    assert "<img" not in html
    assert "&lt;script&gt;" in html


def test_figure_strip_rejects_an_empty_strip_and_a_bad_span():
    with pytest.raises(ValueError):
        headline_metrics(())
    with pytest.raises(ValueError):
        headline_metrics((("Victims", "7", 0),))
    with pytest.raises(ValueError):
        headline_metrics((("Victims", "7", 7),))


def test_section_marker_names_the_panel_without_rendering():
    """The stylesheet reads this marker to set the page's ghost numeral."""
    html = section_marker("03")
    assert 'data-section="03"' in html
    assert "hidden" in html
    assert "moneta-section" in html
    with pytest.raises(ValueError):
        section_marker("3")
    with pytest.raises(ValueError):
        section_marker("abc")


def test_section_index_is_a_contents_block():
    html = section_index(
        (
            ("01", "Scenario overview", "₹3,76,014.79 pool"),
            ("02", "Transaction trail", "34 transactions"),
        )
    )
    assert 'class="moneta-index"' in html
    assert 'aria-label="Contents"' in html
    assert html.count("moneta-index-item") == 2
    assert "moneta-index-leader" in html  # the rule from section to figure
    assert "₹3,76,014.79 pool" in html
    assert ">01<" in html and ">02<" in html


def test_section_index_escapes_its_entries():
    html = section_index((("01", "<script>alert('x')</script>", "x"),))
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_section_index_rejects_bad_entries():
    with pytest.raises(ValueError):
        section_index(())
    with pytest.raises(ValueError):
        section_index((("1", "Title", "figure"),))


def test_copy_button_carries_its_citation_for_the_controller():
    """The controller reads the data attribute; newlines must survive
    sanitisation as character references."""
    html = copy_button("MONETA CITATION\nClaimant: VICTIM-01")
    assert 'class="moneta-copy"' in html
    assert 'type="button"' in html
    assert "data-moneta-citation=" in html
    assert "&#10;" in html
    assert "\n" not in html.split("data-moneta-citation=")[1].split(">")[0]


def test_copy_button_escapes_markup_in_the_citation():
    html = copy_button('Reason: "x" & <y>')
    payload = html.split('data-moneta-citation="')[1].split('"')[0]
    assert "&quot;" in payload
    assert "&amp;" in payload
    assert "&lt;y&gt;" in payload


def test_claimant_card_closes_with_a_copy_button_only_when_cited():
    share = _sample_share()
    assert "moneta-copy" not in claimant_card(share)
    assert "moneta-copy" in claimant_card(share, citation="MONETA CITATION")
    assert claimant_card(share).endswith("</div>")


def _sample_share() -> Attribution:
    return Attribution(
        claimant="VICTIM-01",
        disputed_paise=5_000_000,
        hold_paise=5_000_000,
        share_paise=4_069_508,
        label="commingled - pro-rata",
        reason="Funds from different victims are commingled, so the balance "
               "is distributed pro rata across verified claims.",
        notes=("Pro-rata share exceeds the amount held against this "
               "complaint.",),
    )


def test_card_shares_never_appear_bare():
    """The share must sit beside its label, reason and claim figures."""
    html = claimant_card(_sample_share())
    assert "₹40,695.08" in html
    assert STATE_PRO_RATA.label in html  # chip carries the SOP label
    assert "Claimed ₹50,000.00" in html
    assert "commingled" in html.lower() or "pro rata" in html.lower()
    assert "VICTIM-01" in html


def test_card_renders_reason_and_notes():
    html = claimant_card(_sample_share())
    assert "distributed pro rata" in html
    assert "exceeds the amount held" in html
    assert STATE_DISPUTED.bg in html  # notes use the caveat treatment


def test_card_escapes_content():
    share = dataclasses.replace(
        _sample_share(), claimant="<img onerror=alert(1)>"
    )
    html = claimant_card(share)
    assert "<img" not in html
    assert "&lt;img" in html


def test_delta_pill_encodes_direction_with_glyph_and_colour():
    up = delta_pill(3_128_882)
    assert "▲" in up and "₹31,288.82" in up
    assert DELTA_UP.fg in up and DELTA_UP.bg in up

    down = delta_pill(-435_900)
    assert "▼" in down and "₹4,359.00" in down
    assert DELTA_DOWN.fg in down and DELTA_DOWN.bg in down

    flat = delta_pill(0)
    assert "no change" in flat
    assert DELTA_FLAT.fg in flat


def test_change_card_carries_full_narrative():
    change = ShareChange(
        claimant="W",
        before_paise=0,
        after_paise=3_128_882,
        reason="New claim: W filed Rs 38,443.00 after the initial "
               "allocation, so this claim receives a pro-rata share.",
    )
    html = change_card(change)
    assert "W" in html
    assert "▲" in html
    assert "₹0.00 → ₹31,288.82" in html
    assert "receives a pro-rata share" in html


def test_change_card_escapes_reason():
    change = ShareChange(
        claimant="X",
        before_paise=100,
        after_paise=200,
        reason="<script>alert('x')</script>",
    )
    html = change_card(change)
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_decision_pill_encodes_agreement():
    agree = decision_pill("agree")
    assert "✓ agree" in agree
    assert STATE_ATTRIBUTED.bg in agree

    disagree = decision_pill("disagree")
    assert "✗ disagree" in disagree
    assert STATE_DISPUTED.bg in disagree


def test_consensus_reached_card_shows_time():
    html = consensus_status(True, 720.0, (), ())
    assert "Consensus reached" in html
    assert "12.0 minutes" in html
    assert STATE_ATTRIBUTED.accent in html


def test_consensus_pending_card_lists_outstanding_ios():
    html = consensus_status(
        False, None, ("IO-Delhi",), ("IO-Bihar",)
    )
    assert "Consensus pending" in html
    assert "Awaiting: IO-Delhi" in html
    assert "Disagreeing: IO-Bihar" in html
    assert STATE_PRO_RATA.accent in html


def test_consensus_status_escapes_io_names():
    html = consensus_status(
        False, None, ("<img src=x>",), ()
    )
    assert "<img" not in html
    assert "&lt;img" in html


def test_assumption_footer_is_a_named_surface():
    """Every result must carry the assumption + scope note; the footer is
    a component so no view can render a figure without it by accident."""
    text = "Mixing assumption: FIFO balance consumption."
    html = assumption_footer(text)
    assert "moneta-footer" in html
    assert text in html
    assert SURFACE in html
    assert ACCENT in html


def test_assumption_footer_escapes_text():
    html = assumption_footer("<script>alert('x')</script>")
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_masthead_states_authority_and_title():
    """Every screen opens with the SOP reference and document title."""
    html = masthead(
        title="Fund attribution for Process 2 analysis",
        subtitle="Direct attribution where reasonably possible.",
        reference="NCRP-CFCFRMS SOP, 2 January 2026",
    )
    assert "moneta-masthead" in html
    assert "NCRP-CFCFRMS SOP, 2 January 2026" in html
    assert "Fund attribution for Process 2 analysis" in html
    assert "Direct attribution where reasonably possible." in html


def test_masthead_escapes_content():
    html = masthead(
        title="<img onerror=alert(1)>",
        subtitle="x",
        reference="x",
    )
    assert "<img" not in html
    assert "&lt;img" in html


def test_masthead_sets_grid_mark_and_serial():
    """Every screen opens with the grid mark and traces to its seed."""
    html = masthead(
        title="T", subtitle="S", reference="R", seed=42
    )
    assert "<svg" in html  # modular grid mark
    assert "<rect" in html
    assert "MONETA/P2/00042" in html  # serial traces the screenshot
    assert "moneta-meta" in html  # tracked caption line


def test_masthead_without_seed_omits_serial():
    html = masthead(title="T", subtitle="S", reference="R")
    assert "File No." not in html


def test_masthead_inline_styles_never_embed_double_quotes():
    """A double quote inside style="..." would terminate the attribute
    and strip the whole declaration (the font stacks contain quotes)."""
    html = masthead(title="T", subtitle="S", reference="R", seed=42)
    for attribute in re.findall(r'style="([^"]*)"', html):
        assert '"' not in attribute
    # The wordmark must survive as a real element with its family set.
    assert re.search(
        r'<span style="[^"]*font-family[^"]*">Moneta</span>', html
    ), html[:400]

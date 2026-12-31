"""Design-token validation.

The interface claims formal, government-facing accessibility standards;
these tests hold the palette to them rather than leaving contrast to taste.
"""

import theme
from theme import (
    STATE_ATTRIBUTED,
    STATE_DISPUTED,
    STATE_PRO_RATA,
    contrast_ratio,
)

AA_TEXT = 4.5  # WCAG AA for normal text
AA_LARGE = 3.0  # WCAG AA for large text / UI components


def test_primary_text_meets_wcag_aa_on_paper():
    assert contrast_ratio(theme.INK, theme.PAPER) >= AA_TEXT
    assert contrast_ratio(theme.INK_MUTED, theme.PAPER) >= AA_TEXT
    assert contrast_ratio(theme.ACCENT, theme.PAPER) >= AA_TEXT


def test_every_state_pair_meets_wcag_aa():
    for state in (STATE_ATTRIBUTED, STATE_PRO_RATA, STATE_DISPUTED):
        assert contrast_ratio(state.fg, state.bg) >= AA_TEXT, state.key
        assert contrast_ratio(state.accent, state.bg) >= AA_LARGE, state.key


def test_delta_pairs_meet_wcag_aa():
    for state in (theme.DELTA_UP, theme.DELTA_DOWN, theme.DELTA_FLAT):
        assert contrast_ratio(state.fg, state.bg) >= AA_TEXT, state.key


def test_engine_labels_map_to_states():
    assert theme.state_for_label("reasonably attributed") is STATE_ATTRIBUTED
    assert theme.state_for_label("commingled - pro-rata") is STATE_PRO_RATA
    assert theme.state_for_label("commingled \u2014 pro-rata") is STATE_PRO_RATA


def test_unknown_label_falls_back_to_disputed():
    """A label the palette does not know must never render bare."""
    assert theme.state_for_label("some future label") is STATE_DISPUTED
    assert theme.state_for_label("") is STATE_DISPUTED


def test_contrast_ratio_extremes():
    assert contrast_ratio("#000000", "#FFFFFF") == 21.0
    assert contrast_ratio("#FFFFFF", "#FFFFFF") == 1.0

"""Shared rendering helpers for the application views."""

from html import escape

from moneta.attribution import Attribution
from moneta.money import format_inr
from moneta.recompute import ShareChange
from theme import (
    BORDER,
    DELTA_DOWN,
    DELTA_FLAT,
    DELTA_UP,
    FONT_SIZE_BASE,
    FONT_SIZE_SMALL,
    INK,
    INK_MUTED,
    LINE_HEIGHT,
    PAPER,
    RADIUS,
    RADIUS_PILL,
    SPACING,
    STATE_DISPUTED,
    WEIGHT_BOLD,
    WEIGHT_MEDIUM,
    is_known_label,
    state_for_label,
)


def inr(paise: int) -> str:
    """Display formatting: engine output uses 'Rs'; the UI renders the
    rupee glyph."""
    return format_inr(paise).replace("Rs ", "₹", 1)


def state_chip(label: str) -> str:
    """Render an engine label as a coloured state chip.

    Known labels use their palette wording; unknown labels keep their own
    text but take the disputed treatment, so a future label is always
    visible and never bare. Text is HTML-escaped.
    """
    tokens = state_for_label(label)
    display = tokens.label if is_known_label(label) else label
    return (
        '<span class="moneta-chip" style="'
        "display:inline-block;"
        f"padding:2px 10px;"
        f"border-radius:{RADIUS_PILL};"
        f"background:{tokens.bg};"
        f"color:{tokens.fg};"
        f"border:1px solid {tokens.accent};"
        f"font-size:{FONT_SIZE_SMALL};"
        f"font-weight:{WEIGHT_MEDIUM};"
        'white-space:nowrap;">'
        f"{escape(display)}"
        "</span>"
    )


def claimant_card(share: Attribution) -> str:
    """Render one claimant's full result as a card.

    The share never appears bare: it sits beside its SOP label chip, above
    the reason string, with any caveats as visible notes.
    """
    tokens = state_for_label(share.label)
    note_html = "".join(
        '<div style="'
        f"background:{STATE_DISPUTED.bg};color:{STATE_DISPUTED.fg};"
        f"border:1px solid {STATE_DISPUTED.accent};"
        f"border-radius:{RADIUS};padding:{SPACING['sm']} {SPACING['md']};"
        f"font-size:{FONT_SIZE_SMALL};margin-top:{SPACING['sm']};"
        f'">{escape(note)}</div>'
        for note in share.notes
    )
    return (
        '<div class="moneta-card" style="'
        f"background:{PAPER};border:1px solid {BORDER};"
        f"border-left:4px solid {tokens.accent};"
        f"border-radius:{RADIUS};padding:{SPACING['lg']};"
        f'">'
        '<div style="'
        "display:flex;justify-content:space-between;"
        f"align-items:center;gap:{SPACING['sm']};margin-bottom:{SPACING['sm']};"
        f'">'
        f'<strong style="color:{INK};font-size:{FONT_SIZE_BASE};">'
        f"{escape(share.claimant)}</strong>"
        f"{state_chip(share.label)}"
        "</div>"
        f'<div style="color:{INK};font-size:26px;font-weight:{WEIGHT_BOLD};'
        f'line-height:1.2;">{inr(share.share_paise)}</div>'
        '<div style="'
        f"color:{INK_MUTED};font-size:{FONT_SIZE_SMALL};"
        f"margin-top:{SPACING['xs']};margin-bottom:{SPACING['sm']};"
        f'">'
        f"Claimed {inr(share.disputed_paise)} · "
        f"Held on complaint {inr(share.hold_paise)}"
        "</div>"
        '<div style="'
        f"color:{INK_MUTED};font-size:{FONT_SIZE_SMALL};"
        f"line-height:{LINE_HEIGHT};"
        f'">'
        f"{escape(share.reason)}"
        "</div>"
        f"{note_html}"
        "</div>"
    )


def delta_pill(delta_paise: int) -> str:
    """A coloured pill showing how one share moved.

    Direction colours come from the delta tokens; the figure is always
    signed by an arrow glyph so direction never depends on colour alone.
    """
    if delta_paise > 0:
        tokens, arrow = DELTA_UP, "▲"
        text = f"{arrow} {inr(delta_paise)}"
    elif delta_paise < 0:
        tokens, arrow = DELTA_DOWN, "▼"
        text = f"{arrow} {inr(abs(delta_paise))}"
    else:
        tokens = DELTA_FLAT
        text = "= no change"
    return (
        '<span class="moneta-delta" style="'
        "display:inline-block;"
        f"padding:2px 10px;"
        f"border-radius:{RADIUS_PILL};"
        f"background:{tokens.bg};"
        f"color:{tokens.fg};"
        f"border:1px solid {tokens.accent};"
        f"font-size:{FONT_SIZE_SMALL};"
        f"font-weight:{WEIGHT_MEDIUM};"
        'white-space:nowrap;">'
        f"{escape(text)}"
        "</span>"
    )


def change_card(change: ShareChange) -> str:
    """Render one recomputed share as a before/after card with its reason.

    The movement never appears bare: direction glyph, signed amount, both
    endpoints, and the written reason for the change.
    """
    tokens = DELTA_UP if change.delta_paise > 0 else (
        DELTA_DOWN if change.delta_paise < 0 else DELTA_FLAT
    )
    return (
        '<div class="moneta-card" style="'
        f"background:{PAPER};border:1px solid {BORDER};"
        f"border-left:4px solid {tokens.accent};"
        f"border-radius:{RADIUS};padding:{SPACING['lg']};"
        f'margin-bottom:{SPACING["sm"]};">'
        '<div style="'
        "display:flex;justify-content:space-between;"
        f"align-items:center;gap:{SPACING['sm']};margin-bottom:{SPACING['sm']};"
        f'">'
        f'<strong style="color:{INK};">{escape(change.claimant)}</strong>'
        f"{delta_pill(change.delta_paise)}"
        "</div>"
        '<div style="'
        f"color:{INK_MUTED};font-size:{FONT_SIZE_SMALL};"
        f"margin-bottom:{SPACING['sm']};"
        f'">'
        f"{inr(change.before_paise)} → {inr(change.after_paise)}"
        "</div>"
        '<div style="'
        f"color:{INK_MUTED};font-size:{FONT_SIZE_SMALL};"
        f"line-height:{LINE_HEIGHT};"
        f'">'
        f"{escape(change.reason)}"
        "</div>"
        "</div>"
    )

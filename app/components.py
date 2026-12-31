"""Shared rendering helpers for the application views."""

from html import escape

from moneta.attribution import Attribution
from moneta.money import format_inr
from moneta.recompute import ShareChange
from security_print import guilloche_rosette, microtext, serial_number
from theme import (
    ACCENT,
    BORDER,
    DELTA_DOWN,
    DELTA_FLAT,
    DELTA_UP,
    FONT_HEADINGS_INLINE,
    FONT_MONO_INLINE,
    FONT_SIZE_BASE,
    FONT_SIZE_SMALL,
    INK,
    INK_MUTED,
    LINE_HEIGHT,
    RADIUS,
    RADIUS_PILL,
    SPACING,
    STAMP,
    STATE_ATTRIBUTED,
    STATE_DISPUTED,
    STATE_PRO_RATA,
    SURFACE,
    WEIGHT_BOLD,
    WEIGHT_MEDIUM,
    is_known_label,
    state_for_label,
)


def inr(paise: int) -> str:
    """Display formatting: engine output uses 'Rs'; the UI renders the
    rupee glyph."""
    return format_inr(paise).replace("Rs ", "₹", 1)


def stamp(text: str) -> str:
    """A crimson rubber stamp for standing notices.

    Rotated, monospaced and uppercase: the visual language of an
    official file, used only for disclaimers that must not be missed.
    Text is HTML-escaped.
    """
    return f'<span class="moneta-stamp">{escape(text)}</span>'


def masthead(title: str, subtitle: str, reference: str,
             seed: int | None = None) -> str:
    """The document masthead: wordmark, title, SOP reference, serial.

    Styled as the head of an engraved certificate: a guilloche rosette
    at the right, the SOP reference as a small-caps dateline, a
    scenario serial so any screenshot traces back to its seed, and a
    microprinting rule closing the block.
    """
    serial = ""
    if seed is not None:
        serial = (
            f'<div style="'
            f"font-family:{FONT_MONO_INLINE};font-size:{FONT_SIZE_SMALL};"
            f"letter-spacing:0.1em;color:{INK_MUTED};"
            f"margin-top:{SPACING['xs']};"
            f'text-align:right;">'
            f"{escape(serial_number(seed))}"
            "</div>"
        )
    dateline = (
        '<div style="text-align:right;">'
        '<span style="'
        f"font-size:{FONT_SIZE_SMALL};letter-spacing:0.08em;"
        f"text-transform:uppercase;color:{INK_MUTED};"
        f"white-space:nowrap;"
        f'">'
        f"{escape(reference)}"
        "</span>"
        + serial
        + "</div>"
    )
    rosette = (
        '<div aria-hidden="true" style="'
        f"flex:0 0 auto;line-height:0;"
        f"padding-left:{SPACING['lg']};"
        f'">'
        + guilloche_rosette(size=116, rings=7, colour=ACCENT,
                            core=True)
        + "</div>"
    )
    parts = [
        '<header class="moneta-masthead" style="'
        f"border-bottom:2px solid {ACCENT};"
        f"padding-bottom:{SPACING['md']};"
        f"margin-bottom:{SPACING['lg']};"
        f'">',
        # Rule one: wordmark left, SOP dateline right.
        '<div style="'
        f"display:flex;align-items:baseline;flex-wrap:wrap;"
        f"justify-content:space-between;"
        f"gap:{SPACING['sm']} {SPACING['lg']};"
        f"padding-bottom:{SPACING['sm']};"
        f"border-bottom:1px solid {BORDER};"
        f'">',
        '<span style="'
        f"font-family:{FONT_HEADINGS_INLINE};font-weight:{WEIGHT_BOLD};"
        f"font-size:17px;letter-spacing:0.2em;text-transform:uppercase;"
        f"color:{ACCENT};"
        f'">Moneta</span>',
        dateline,
        "</div>",
        # Rule two: title and rosette side by side.
        '<div style="'
        f"display:flex;align-items:flex-start;"
        f"justify-content:space-between;gap:{SPACING['lg']};"
        f'margin-top:{SPACING["md"]};'
        f'">',
        '<div style="flex:1;min-width:0;">',
        '<h1 style="'
        f"font-family:{FONT_HEADINGS_INLINE};font-weight:{WEIGHT_BOLD};"
        f"font-size:32px;line-height:1.15;letter-spacing:-0.015em;"
        f"color:{INK};margin:0 0 {SPACING['sm']};"
        f'">',
        escape(title),
        "</h1>",
        '<p style="'
        f"color:{INK_MUTED};font-size:{FONT_SIZE_BASE};"
        f"line-height:{LINE_HEIGHT};margin:0;"
        f'max-width:62ch;"'
        f'">',
        escape(subtitle),
        "</p>",
        "</div>",
        rosette,
        "</div>",
        microtext(),
        "</header>",
    ]
    return "".join(parts)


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
        f"background:{SURFACE};border:1px solid {BORDER};"
        f"border-left:4px solid {tokens.accent};"
        f"border-radius:{RADIUS};padding:{SPACING['lg']};"
        f'">'
        '<div style="'
        "display:flex;justify-content:space-between;"
        "flex-wrap:wrap;align-items:center;"
        f"gap:{SPACING['sm']};margin-bottom:{SPACING['sm']};"
        f'">'
        f'<strong style="color:{INK};font-size:{FONT_SIZE_BASE};'
        f'overflow-wrap:anywhere;">'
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
        f"background:{SURFACE};border:1px solid {BORDER};"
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


def decision_pill(decision: str) -> str:
    """One IO's decision as a glyph-and-colour pill.

    Agreement takes the attributed-green treatment, disagreement the
    disputed-red; the glyph carries the meaning if colour is unavailable.
    """
    agreed = decision == "agree"
    tokens = STATE_ATTRIBUTED if agreed else STATE_DISPUTED
    glyph = "✓" if agreed else "✗"
    return (
        '<span class="moneta-decision" style="'
        "display:inline-block;"
        f"padding:2px 10px;"
        f"border-radius:{RADIUS_PILL};"
        f"background:{tokens.bg};"
        f"color:{tokens.fg};"
        f"border:1px solid {tokens.accent};"
        f"font-size:{FONT_SIZE_SMALL};"
        f"font-weight:{WEIGHT_MEDIUM};"
        'white-space:nowrap;">'
        f"{glyph} {escape(decision)}"
        "</span>"
    )


def consensus_status(
    reached: bool,
    elapsed_seconds: float | None,
    pending: tuple[str, ...],
    disagreeing: tuple[str, ...],
) -> str:
    """Consensus state as a single card: reached (with time to consensus)
    or pending (with who is outstanding)."""
    if reached:
        header_bg, header_fg, header_accent = (
            STATE_ATTRIBUTED.bg,
            STATE_ATTRIBUTED.fg,
            STATE_ATTRIBUTED.accent,
        )
        title = "✓ Consensus reached"
        body = "All expected IOs have agreed with due justifications."
        if elapsed_seconds is not None:
            minutes = f"{elapsed_seconds / 60:,.1f}"
            body += (
                '<div style="'
                f"color:{header_fg};font-size:26px;"
                f"font-weight:{WEIGHT_BOLD};margin-top:{SPACING['sm']};"
                f'">{minutes} minutes</div>'
                '<div style="'
                f"color:{INK_MUTED};font-size:{FONT_SIZE_SMALL};"
                f'">Time from first recorded decision to consensus</div>'
            )
    else:
        header_bg, header_fg, header_accent = (
            STATE_PRO_RATA.bg,
            STATE_PRO_RATA.fg,
            STATE_PRO_RATA.accent,
        )
        title = "◷ Consensus pending"
        lines = []
        if pending:
            lines.append(f"Awaiting: {escape(', '.join(pending))}.")
        if disagreeing:
            lines.append(f"Disagreeing: {escape(', '.join(disagreeing))}.")
        body = '<br>'.join(lines) or "No decisions recorded yet."

    return (
        '<div class="moneta-status" style="'
        f"background:{SURFACE};border:1px solid {BORDER};"
        f"border-left:4px solid {header_accent};"
        f"border-radius:{RADIUS};padding:{SPACING['lg']};"
        f'margin-bottom:{SPACING["md"]};">'
        '<div style="'
        f"background:{header_bg};color:{header_fg};"
        f"border-radius:{RADIUS};padding:{SPACING['sm']} {SPACING['md']};"
        f"font-weight:{WEIGHT_MEDIUM};margin-bottom:{SPACING['sm']};"
        f'">'
        f"{title}"
        "</div>"
        '<div style="'
        f"color:{INK};font-size:{FONT_SIZE_BASE};line-height:{LINE_HEIGHT};"
        f'">'
        f"{body}"
        "</div>"
        "</div>"
    )


def assumption_footer(text: str) -> str:
    """The assumption-and-scope footer, identical on every result surface.

    Any figure rendered without this footer would break the project's
    guardrail, so the footer is a named component rather than ad-hoc
    caption text in each view.
    """
    return (
        '<div class="moneta-footer" style="'
        f"background:{SURFACE};border:1px solid {BORDER};"
        f"border-left:4px solid {ACCENT};"
        f"border-radius:{RADIUS};padding:{SPACING['md']} {SPACING['lg']};"
        f"color:{INK_MUTED};font-size:{FONT_SIZE_SMALL};"
        f"line-height:{LINE_HEIGHT};margin-top:{SPACING['sm']};"
        f'margin-bottom:{SPACING["md"]};">'
        f"{escape(text)}"
        "</div>"
    )

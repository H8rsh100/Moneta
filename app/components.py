"""Shared rendering helpers for the application views."""

from html import escape

from moneta.attribution import Attribution
from moneta.money import format_inr
from moneta.recompute import ShareChange
from marks import mark_for_seed, meta_rule, serial_number
from theme import (
    ACCENT,
    BORDER,
    DELTA_DOWN,
    DELTA_FLAT,
    DELTA_UP,
    FIGURE_GRID_UNITS,
    FONT_HEADINGS_INLINE,
    FONT_SIZE_BASE,
    FONT_SIZE_SMALL,
    INK,
    INK_MUTED,
    LINE_HEIGHT,
    RADIUS,
    RADIUS_PILL,
    SPACING,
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
    """A signal-red block for standing notices.

    Solid red field, white tracked capitals, square corners: the visual
    language of a printed Swiss poster, used only for disclaimers that
    must not be missed. Text is HTML-escaped.
    """
    return f'<span class="moneta-stamp">{escape(text)}</span>'


def masthead(title: str, subtitle: str, reference: str,
             seed: int | None = None) -> str:
    """The masthead: identity bar, heavy rule, title, grid mark, meta.

    Swiss Report treatment. The wordmark and SOP reference share one
    tracked line; a heavy black rule closes it; the title hangs flush
    left beneath with a modular grid mark at the right, whose red cell is
    chosen by the scenario seed; a tracked meta line carries the file
    serial so any screenshot traces back to the scenario that made it.
    """
    mark = (
        '<div aria-hidden="true" style="'
        f"flex:0 0 auto;line-height:0;padding-left:{SPACING['lg']};"
        f'">'
        + mark_for_seed(seed, size=96)
        + "</div>"
    )
    meta_items = ["Process 2", "Synthetic data only"]
    if seed is not None:
        meta_items.insert(0, serial_number(seed))
    parts = [
        '<header class="moneta-masthead" style="'
        f"margin-bottom:{SPACING['lg']};"
        f'">',
        # Identity bar: wordmark left, SOP reference right.
        '<div style="'
        f"display:flex;align-items:baseline;flex-wrap:wrap;"
        f"justify-content:space-between;"
        f"gap:{SPACING['sm']} {SPACING['lg']};"
        f'">',
        '<span style="'
        f"font-family:{FONT_HEADINGS_INLINE};font-weight:{WEIGHT_BOLD};"
        f"font-size:15px;letter-spacing:0.2em;text-transform:uppercase;"
        f"color:{ACCENT};"
        f'">Moneta</span>',
        '<span style="'
        f"font-size:{FONT_SIZE_SMALL};letter-spacing:0.1em;"
        f"text-transform:uppercase;color:{INK_MUTED};white-space:nowrap;"
        f'">',
        escape(reference),
        "</span>",
        "</div>",
        # Heavy rule: the spine every page hangs from.
        '<div style="'
        f"border-top:3px solid {INK};margin-top:{SPACING['sm']};"
        f'"></div>',
        # Title block, flush left, with the grid mark at the right.
        '<div style="'
        f"display:flex;align-items:flex-start;"
        f"justify-content:space-between;gap:{SPACING['lg']};"
        f"padding-top:{SPACING['lg']};"
        f'">',
        '<div style="flex:1;min-width:0;">',
        '<h1 style="'
        f"font-family:{FONT_HEADINGS_INLINE};font-weight:{WEIGHT_BOLD};"
        f"font-size:36px;line-height:1.08;letter-spacing:-0.025em;"
        f"color:{INK};margin:0 0 {SPACING['sm']};"
        f'">',
        escape(title),
        "</h1>",
        '<p style="'
        f"color:{INK_MUTED};font-size:{FONT_SIZE_BASE};"
        f"line-height:{LINE_HEIGHT};margin:0;max-width:58ch;"
        f'">',
        escape(subtitle),
        "</p>",
        "</div>",
        mark,
        "</div>",
        meta_rule(tuple(meta_items)),
        "</header>",
    ]
    return "".join(parts)


def section_marker(number: str) -> str:
    """An invisible marker naming the section a view belongs to.

    The stylesheet reads it through ``:has()`` to set the ghost numeral
    behind the page to the section the reader is actually in. The marker
    itself never renders.
    """
    if len(number) != 2 or not number.isdigit():
        raise ValueError("section number must be two digits, e.g. '03'")
    return (
        f'<span class="moneta-section" data-section="{number}" hidden>'
        "</span>"
    )


def section_index(items: tuple[tuple[str, str, str], ...]) -> str:
    """The contents block: section number, title, leader dots, headline.

    Set as a report's opening index rather than a dashboard's nav: the
    leader rule carries the eye from the section to the figure it owns.
    Numbers are two digits, titles and headlines are HTML-escaped.
    """
    if not items:
        raise ValueError("a contents block needs at least one entry")
    rows = []
    for number, title, headline in items:
        if len(number) != 2 or not number.isdigit():
            raise ValueError("section number must be two digits")
        rows.append(
            '<li class="moneta-index-item">'
            f'<span class="moneta-index-num">{escape(number)}</span>'
            f'<span class="moneta-index-label">{escape(title)}</span>'
            '<span class="moneta-index-leader" aria-hidden="true"></span>'
            f'<span class="moneta-index-figure">{escape(headline)}</span>'
            "</li>"
        )
    return (
        '<nav class="moneta-index" aria-label="Contents">'
        '<div class="moneta-index-title">Contents</div>'
        '<ol class="moneta-index-list">'
        + "".join(rows)
        + "</ol></nav>"
    )


def headline_metrics(items: tuple[tuple[str, str, int], ...]) -> str:
    """A strip of headline figures, each hanging from its own heavy rule.

    Counts and money share one row but not one scale: a two-digit count
    is set large, a twelve-character rupee figure is set smaller, so a
    figure is never truncated. ``span`` divides a six-unit grid, so three
    counts take two units each and two money figures take three each.
    Labels and values are HTML-escaped.
    """
    if not items:
        raise ValueError("a figure strip needs at least one figure")
    cells = []
    for label, value, span in items:
        if not 1 <= span <= FIGURE_GRID_UNITS:
            raise ValueError(f"span must be within the "
                             f"{FIGURE_GRID_UNITS}-unit grid")
        cells.append(
            '<div class="moneta-figure" style="'
            f"grid-column:span {span};"
            '">'
            f'<div class="moneta-figure-label">{escape(label)}</div>'
            f'<div class="moneta-figure-value" '
            f'style="font-size:{_figure_size(value)}px;">'
            f"{escape(value)}</div>"
            "</div>"
        )
    return '<div class="moneta-figures">' + "".join(cells) + "</div>"


def _figure_size(value: str) -> int:
    """Point size for a figure, chosen by its length.

    Set so the longest amount the engine can print fits the cell it is
    given: a count is display scale, a rupee amount is headline scale.
    """
    length = len(value)
    if length <= 3:
        return 40
    if length <= 8:
        return 32
    return 28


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


def copy_button(citation: str) -> str:
    """A button that carries its citation to the clipboard.

    The citation travels in a ``data-`` attribute; the page controller
    (one same-origin frame) reads it on click and performs the write,
    because Streamlit strips inline handlers from rendered HTML. Newlines
    become character references so the attribute survives sanitisation
    intact. Text is HTML-escaped.
    """
    payload = escape(citation, quote=True).replace("\n", "&#10;")
    return (
        '<button type="button" class="moneta-copy" '
        f'data-moneta-citation="{payload}">Copy citation</button>'
    )


def claimant_card(share: Attribution, citation: str | None = None) -> str:
    """Render one claimant's full result as a card.

    The share never appears bare: it sits beside its SOP label chip, above
    the reason string, with any caveats as visible notes. When a citation
    is given, the card closes with the button that copies it into the MRM.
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
        + (copy_button(citation) if citation else "")
        + "</div>"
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
        f"border:1px solid {header_accent};"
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

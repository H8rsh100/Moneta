"""Token-driven stylesheet for the Moneta interface.

Swiss Report treatment: paper white stock, near-black ink, one signal
red, a strict grid of hairline rules and square corners throughout.
Navigation is tracked capitals on a black rule rather than chrome, tables
carry a solid black header band, and figures are set in the same
grotesque with tabular numerals. Built entirely from :mod:`theme` tokens
so the palette has exactly one source of truth. Inject once at
application start with :func:`inject`.
"""

import streamlit as st

from theme import (
    ACCENT,
    ACCENT_SOFT,
    BORDER,
    BORDER_WIDTH,
    FIGURE_GRID_UNITS,
    FONT_FEATURES,
    FONT_HEADINGS,
    FONT_IMPORT_URL,
    FONT_MONO,
    FONT_STACK,
    FONT_SIZE_BASE,
    FONT_SIZE_SMALL,
    INK,
    INK_MUTED,
    LINE_HEIGHT,
    PAPER,
    RADIUS,
    RADIUS_PILL,
    SIDEBAR,
    SPACING,
    STATE_ATTRIBUTED,
    STATE_DISPUTED,
    STATE_PRO_RATA,
    SURFACE,
    WEIGHT_BOLD,
    WEIGHT_MEDIUM,
)


def css() -> str:
    """The full stylesheet as a <style> element."""
    return f"""
<style>
/* Web fonts: @import must precede every real rule. */
@import url("{FONT_IMPORT_URL}");

:root {{
    --ink: {INK};
    --ink-muted: {INK_MUTED};
    --paper: {PAPER};
    --surface: {SURFACE};
    --border: {BORDER};
    --accent: {ACCENT};
    --accent-soft: {ACCENT_SOFT};
    --radius: {RADIUS};
    --space-sm: {SPACING["sm"]};
    --space-md: {SPACING["md"]};
    --space-lg: {SPACING["lg"]};
    --state-attributed-bg: {STATE_ATTRIBUTED.bg};
    --state-attributed-fg: {STATE_ATTRIBUTED.fg};
    --state-pro-rata-bg: {STATE_PRO_RATA.bg};
    --state-pro-rata-fg: {STATE_PRO_RATA.fg};
    --state-disputed-bg: {STATE_DISPUTED.bg};
    --state-disputed-fg: {STATE_DISPUTED.fg};
}}

/* Page: paper white, one grotesque, tight display setting.
   Side margins are pulled in from the framework default so the report
   body keeps its measure on a small laptop; the grid is the point.
   No background is set on the block container: the ghost numeral is a
   negative-z pseudo-element of stMain, and any in-flow background
   painted over it would hide the numeral completely. */
@media (min-width: 901px) {{
    [data-testid="stMainBlockContainer"] {{
        padding-left: {SPACING["3xl"]};
        padding-right: {SPACING["3xl"]};
    }}
}}
.stApp {{
    font-family: {FONT_STACK};
    font-size: {FONT_SIZE_BASE};
    line-height: {LINE_HEIGHT};
    color: {INK};
    font-feature-settings: {FONT_FEATURES};
    background: {PAPER};
}}
[data-testid="stHeader"], [data-testid="stToolbar"] {{
    background: {PAPER};
}}
.stApp h1, .stApp h2, .stApp h3 {{
    color: {INK};
    font-family: {FONT_HEADINGS};
    font-weight: {WEIGHT_BOLD};
    letter-spacing: -0.02em;
    line-height: 1.15;
}}
.stApp p, .stApp li {{
    color: {INK};
}}
.stApp [data-testid="stCaption"] {{
    color: {INK_MUTED};
    font-size: {FONT_SIZE_SMALL};
}}

/* stMain forms the stacking context the ghost numeral paints in. The
   app shell is a positioned, opaque layer: without this it paints after
   a negative-z child of the root context and erases the numeral, while
   lifting the numeral above the content would put it on top of the text
   it is meant to sit behind. */
[data-testid="stMain"] {{
    position: relative;
    z-index: 0;
}}

/* Section numeral: an oversized ghost figure at the right edge, the
   International Style's habit of letting a number carry the page. Each
   view marks its own panel, and :has() reads that marker through the
   panel's hidden state, so the numeral always names the section the
   reader is actually in. */
[data-testid="stMain"]::before {{
    content: "01";
    position: fixed;
    top: 44%;
    right: 20px;
    font-family: {FONT_HEADINGS};
    font-size: 190px;
    font-weight: {WEIGHT_BOLD};
    line-height: 0.78;
    letter-spacing: -0.06em;
    color: #F6F6F6;
    pointer-events: none;
    z-index: -1;
}}
[data-testid="stMain"]:has(
    [role="tabpanel"]:not([hidden]) .moneta-section[data-section="02"]
)::before {{ content: "02"; }}
[data-testid="stMain"]:has(
    [role="tabpanel"]:not([hidden]) .moneta-section[data-section="03"]
)::before {{ content: "03"; }}
[data-testid="stMain"]:has(
    [role="tabpanel"]:not([hidden]) .moneta-section[data-section="04"]
)::before {{ content: "04"; }}
[data-testid="stMain"]:has(
    [role="tabpanel"]:not([hidden]) .moneta-section[data-section="05"]
)::before {{ content: "05"; }}

/* Navigation: tracked capitals hanging from a black rule, the active
   tab struck in signal red where it meets the rule. The strip wraps
   rather than scrolling, so every section stays visible at once. */
[role="tablist"] {{
    border-bottom: 1px solid {INK};
    gap: {SPACING["xl"]};
    padding-left: 0;
    flex-wrap: wrap;
    row-gap: {SPACING["sm"]};
    height: auto;
    overflow: visible;
}}
[role="tab"] {{
    position: relative;
    z-index: 1;
    margin-bottom: -1px;
    background: transparent;
    border: none;
    border-bottom: 3px solid transparent;
    border-radius: {RADIUS};
    color: {INK_MUTED};
    font-weight: {WEIGHT_MEDIUM};
    font-size: {FONT_SIZE_SMALL};
    text-transform: uppercase;
    letter-spacing: 0.08em;
    padding: {SPACING["sm"]} 0;
    transition: color 120ms ease, border-color 120ms ease;
}}
[role="tab"]:hover {{
    color: {INK};
    border-bottom-color: {BORDER};
}}
[role="tab"][aria-selected="true"] {{
    color: {INK};
    font-weight: {WEIGHT_BOLD};
    border-bottom-color: {ACCENT};
}}
[data-testid="stTabContent"], [role="tabpanel"] {{
    background: transparent;
    border: none;
    border-radius: {RADIUS};
    padding: {SPACING["xl"]} 0 0;
}}

/* Tables: solid black header band with a signal-red rule beneath it,
   hairline rows, faint zebra for wide rows. */
[data-testid="stDataFrame"], [data-testid="stTable"] {{
    border: {BORDER_WIDTH} solid {BORDER};
    border-radius: {RADIUS};
    background: {SURFACE};
}}
[data-testid="stDataFrame"] table,
[data-testid="stTable"] table {{
    font-family: {FONT_STACK};
    font-size: 12.5px;
    font-feature-settings: {FONT_FEATURES};
}}
[data-testid="stDataFrame"] thead tr th,
[data-testid="stTable"] thead tr th {{
    background: {INK};
    color: {SURFACE};
    font-family: {FONT_STACK};
    font-size: {FONT_SIZE_SMALL};
    font-weight: {WEIGHT_BOLD};
    text-transform: uppercase;
    letter-spacing: 0.06em;
    border-bottom: 2px solid {ACCENT};
    /* Headers wrap rather than forcing the table to scroll sideways. */
    white-space: normal;
    vertical-align: bottom;
}}
[data-testid="stDataFrame"] tbody tr:nth-child(even),
[data-testid="stTable"] tbody tr:nth-child(even) {{
    background: #FAFAFA;
}}
[data-testid="stDataFrame"] tbody tr td,
[data-testid="stTable"] tbody tr td {{
    border-bottom: 1px solid {BORDER};
    color: {INK};
    white-space: normal;
}}
[data-testid="stDataFrame"] tbody tr:hover,
[data-testid="stTable"] tbody tr:hover {{
    background: {ACCENT_SOFT};
}}

/* Standing notice: a solid signal-red block, white tracked capitals */
.moneta-stamp {{
    display: inline-block;
    font-family: {FONT_STACK};
    font-weight: {WEIGHT_BOLD};
    font-size: 11px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: {SURFACE};
    background: {ACCENT};
    border-radius: {RADIUS};
    padding: 5px 10px;
}}

/* Meta rule: the tracked caption line closing the masthead */
.moneta-meta {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: {SPACING["sm"]};
    font-family: {FONT_MONO};
    font-size: 10.5px;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: {INK_MUTED};
    border-top: 1px solid {BORDER};
    margin-top: {SPACING["lg"]};
    padding-top: {SPACING["sm"]};
}}
.moneta-meta-sep {{
    color: {ACCENT};
}}

/* Headline figures: each cell hangs from its own heavy rule on a
   six-unit grid, so a count can be set at display scale while a rupee
   amount keeps the room it needs to print in full. */
.moneta-figures {{
    display: grid;
    grid-template-columns: repeat({FIGURE_GRID_UNITS}, minmax(0, 1fr));
    gap: {SPACING["xl"]} {SPACING["lg"]};
    margin: 0 0 {SPACING["xl"]};
}}
.moneta-figure {{
    border-top: 2px solid {INK};
    border-radius: {RADIUS};
    padding-top: {SPACING["sm"]};
    min-width: 0;
}}
.moneta-figure-label {{
    color: {INK_MUTED};
    font-size: {FONT_SIZE_SMALL};
    font-weight: {WEIGHT_MEDIUM};
    letter-spacing: 0.08em;
    text-transform: uppercase;
}}
.moneta-figure-value {{
    color: {INK};
    font-family: {FONT_HEADINGS};
    font-feature-settings: {FONT_FEATURES};
    font-weight: {WEIGHT_BOLD};
    letter-spacing: -0.02em;
    line-height: 1.1;
    margin-top: {SPACING["xs"]};
}}
/* Narrow viewports: two columns of full-width cells, one unit each. */
@media (max-width: 900px) {{
    .moneta-figures {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
    .moneta-figure {{
        grid-column: span 1 !important;
    }}
    .moneta-figure-value {{
        font-size: 26px !important;
    }}
}}

/* Contents block: the report's opening index, with a leader rule from
   each section to the figure it owns. */
.moneta-index {{
    border-top: 2px solid {INK};
    border-radius: {RADIUS};
    margin: 0 0 {SPACING["xl"]};
    padding-top: {SPACING["sm"]};
}}
.moneta-index-title {{
    color: {INK_MUTED};
    font-size: 11px;
    font-weight: {WEIGHT_BOLD};
    letter-spacing: 0.16em;
    text-transform: uppercase;
    margin-bottom: {SPACING["xs"]};
}}
.moneta-index-list {{
    list-style: none;
    margin: 0;
    padding: 0;
}}
.moneta-index-item {{
    display: flex;
    align-items: baseline;
    gap: {SPACING["sm"]};
    padding: {SPACING["xs"]} 0;
    font-size: {FONT_SIZE_SMALL};
}}
.moneta-index-num {{
    flex: 0 0 auto;
    width: 26px;
    font-family: {FONT_MONO};
    font-feature-settings: {FONT_FEATURES};
    color: {ACCENT};
}}
.moneta-index-label {{
    flex: 0 0 auto;
    color: {INK};
    font-weight: {WEIGHT_MEDIUM};
    white-space: nowrap;
}}
.moneta-index-leader {{
    flex: 1 1 auto;
    min-width: 24px;
    border-bottom: 1px dotted {BORDER};
    transform: translateY(-4px);
}}
.moneta-index-figure {{
    flex: 0 0 auto;
    color: {INK_MUTED};
    font-family: {FONT_MONO};
    font-feature-settings: {FONT_FEATURES};
    white-space: nowrap;
}}

/* Result cards: hairline separation, flat, a faint field on hover */
.moneta-card {{
    transition: background 140ms ease;
}}
.moneta-card:hover {{
    background: #FAFAFA !important;
}}

/* Expanders */
[data-testid="stExpander"] {{
    border: {BORDER_WIDTH} solid {BORDER};
    border-radius: {RADIUS};
    background: {SURFACE};
}}

/* Buttons: tracked capitals, square, signal red for the primary */
.stButton > button, .stFormSubmitButton > button {{
    font-family: {FONT_STACK};
    font-size: {FONT_SIZE_SMALL};
    font-weight: {WEIGHT_MEDIUM};
    text-transform: uppercase;
    letter-spacing: 0.08em;
    border-radius: {RADIUS};
    border: {BORDER_WIDTH} solid {INK};
    transition: background 120ms ease, color 120ms ease;
}}
.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {{
    background: {ACCENT};
    border: {ACCENT};
    color: {SURFACE};
    font-weight: {WEIGHT_BOLD};
}}
.stButton > button[kind="secondary"],
.stFormSubmitButton > button[kind="secondary"] {{
    background: {SURFACE};
    border: {BORDER_WIDTH} solid {INK};
    color: {INK};
}}
.stButton > button[kind="secondary"]:hover,
.stFormSubmitButton > button[kind="secondary"]:hover {{
    background: {INK};
    color: {SURFACE};
}}

/* Inputs: written on paper, square, ruled in ink */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea {{
    background: {SURFACE};
    border: {BORDER_WIDTH} solid {INK};
    border-radius: {RADIUS};
    color: {INK};
}}
[data-testid="stSidebar"] label {{
    font-weight: {WEIGHT_MEDIUM};
    color: {INK};
}}

/* Refuse rounded corners on the controls Streamlit rounds by default */
[data-testid="stSelectbox"] [role="combobox"],
[data-testid="stBaseButton"],
[data-testid="stPopover"] button,
[data-testid="stCheckbox"] input,
[data-testid="stRadio"] input {{
    border-radius: {RADIUS};
}}

/* Sidebar: light grey field closed by a hairline of ink */
[data-testid="stSidebar"] {{
    background: {SIDEBAR};
    border-right: 1px solid {INK};
}}
[data-testid="stSidebar"] h1 {{
    font-family: {FONT_HEADINGS};
    font-size: 20px;
    font-weight: {WEIGHT_BOLD};
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: {ACCENT};
}}
[data-testid="stSidebar"] [data-testid="stCaption"] {{
    color: {INK_MUTED};
}}

/* Dividers */
[data-testid="stDivider"] hr {{
    border-color: {BORDER};
}}

/* Accessibility: a visible focus ring on every interactive element,
   so keyboard navigation never relies on the browser default that
   component chrome can erase. */
.stApp :focus-visible {{
    outline: 3px solid {ACCENT};
    outline-offset: 2px;
}}

/* Copy citation: a hairline button in tracked capitals; the page
   controller performs the write and swaps the label to Copied in signal
   red while the gesture is fresh. */
.moneta-copy {{
    background: transparent;
    border: 1px solid {INK};
    border-radius: {RADIUS};
    color: {INK};
    cursor: pointer;
    font-family: {FONT_HEADINGS};
    font-size: 11px;
    font-weight: {WEIGHT_BOLD};
    letter-spacing: 0.14em;
    text-transform: uppercase;
    padding: 6px 12px;
    margin-top: {SPACING["sm"]};
}}
.moneta-copy:hover {{
    border-color: {ACCENT};
    color: {ACCENT};
}}
.moneta-copy:focus-visible {{
    outline: 3px solid {ACCENT};
    outline-offset: 2px;
}}
.moneta-copy[data-state="copied"] {{
    background: {ACCENT};
    border-color: {ACCENT};
    color: #FFFFFF;
}}

/* The controller frame is a listener, not content: never visible, but
   kept in the DOM so its script runs. */
iframe[title="st.iframe"] {{
    display: none;
}}

/* Accessibility: honour reduced-motion preferences: no transitions
   for users who have asked the OS for them. */
@media (prefers-reduced-motion: reduce) {{
    .stApp *, .stApp *::before, .stApp *::after {{
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
    }}
}}

/* Accessibility: high-contrast forced-colours mode: restore the
   borders that component backgrounds would otherwise hide. */
@media (forced-colors: active) {{
    .moneta-card, .moneta-status, .moneta-footer, .moneta-banner,
    .moneta-stamp {{
        border: 1px solid CanvasText;
    }}
}}
</style>
"""


def inject() -> None:
    """Inject the stylesheet into the current page."""
    st.markdown(css(), unsafe_allow_html=True)

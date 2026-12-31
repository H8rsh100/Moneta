"""Token-driven stylesheet for the Moneta interface.

Dossier treatment: manila page stock, folder tabs for navigation, a
crimson stamp for standing notices, monospaced ledger figures, and a
perforated sidebar edge. Built entirely from :mod:`theme` tokens so the
palette has exactly one source of truth. Inject once at application
start with :func:`inject`.
"""

import streamlit as st

from theme import (
    ACCENT,
    ACCENT_SOFT,
    BORDER,
    BORDER_WIDTH,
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
    STAMP,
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
    --stamp: {STAMP};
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

/* Page stock */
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
    letter-spacing: -0.01em;
}}
.stApp p, .stApp li {{
    color: {INK};
}}
.stApp [data-testid="stCaption"] {{
    color: {INK_MUTED};
    font-size: {FONT_SIZE_SMALL};
}}

/* Watermark: a faint vertical file stamp on the page stock */
[data-testid="stMain"]::before {{
    content: "PROCESS 2";
    position: fixed;
    top: 140px;
    right: 18px;
    writing-mode: vertical-rl;
    font-family: {FONT_MONO};
    font-size: 88px;
    font-weight: 600;
    letter-spacing: 0.28em;
    color: rgba(28, 25, 23, 0.045);
    pointer-events: none;
    z-index: -1;
}}

/* Folder tabs: navigation as manila file tabs on a shelf rule */
[role="tablist"] {{
    border-bottom: 2px solid {BORDER};
    gap: {SPACING["xs"]};
    padding-left: {SPACING["sm"]};
}}
[role="tab"] {{
    position: relative;
    z-index: 1;
    margin-bottom: -3px;
    background: #E7DCC8;
    border: 1px solid {BORDER};
    border-bottom: none;
    border-radius: 6px 6px 0 0;
    color: {INK_MUTED};
    font-weight: {WEIGHT_MEDIUM};
    font-size: {FONT_SIZE_BASE};
    padding: {SPACING["sm"]} {SPACING["lg"]};
    transition: color 120ms ease, background 120ms ease;
}}
[role="tab"]:hover {{
    color: {INK};
    background: #EFE6D6;
}}
[role="tab"][aria-selected="true"] {{
    background: {PAPER};
    color: {ACCENT};
    font-weight: {WEIGHT_BOLD};
    box-shadow: inset 0 3px 0 {ACCENT};
}}
[data-testid="stTabContent"], [role="tabpanel"] {{
    background: {PAPER};
    border: 1px solid {BORDER};
    border-top: none;
    border-radius: 0 0 {RADIUS} {RADIUS};
    padding: {SPACING["lg"]};
}}

/* Ledger tables: ruled rows on fresh sheet, mono tabular figures */
[data-testid="stDataFrame"], [data-testid="stTable"] {{
    border: {BORDER_WIDTH} solid {BORDER};
    border-radius: {RADIUS};
    background: {SURFACE};
}}
[data-testid="stDataFrame"] table,
[data-testid="stTable"] table {{
    font-family: {FONT_STACK};
    font-feature-settings: {FONT_FEATURES};
}}
[data-testid="stDataFrame"] thead tr th,
[data-testid="stTable"] thead tr th {{
    background: {ACCENT_SOFT};
    color: {ACCENT};
    font-family: {FONT_MONO};
    font-size: {FONT_SIZE_SMALL};
    font-weight: {WEIGHT_BOLD};
    text-transform: uppercase;
    letter-spacing: 0.05em;
    border-bottom: 2px solid {ACCENT};
}}
[data-testid="stDataFrame"] tbody tr:nth-child(even),
[data-testid="stTable"] tbody tr:nth-child(even) {{
    background: rgba(124, 45, 18, 0.035);
}}
[data-testid="stDataFrame"] tbody tr td,
[data-testid="stTable"] tbody tr td {{
    border-bottom: 1px solid {BORDER};
    color: {INK};
}}
[data-testid="stDataFrame"] tbody tr:hover,
[data-testid="stTable"] tbody tr:hover {{
    background: {ACCENT_SOFT};
}}

/* Standing notice: crimson rubber stamp */
.moneta-stamp {{
    display: inline-block;
    font-family: {FONT_MONO};
    font-weight: 600;
    font-size: 12px;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: {STAMP};
    border: 2px solid {STAMP};
    border-radius: 4px;
    padding: 4px 12px;
    transform: rotate(-4deg);
    opacity: 0.92;
}}

/* Microprinting rule: banknote texture under the masthead */
.moneta-microtext {{
    font-family: {FONT_MONO};
    font-size: 5.5px;
    line-height: 1;
    letter-spacing: 0.42em;
    text-transform: uppercase;
    color: {INK_MUTED};
    opacity: 0.55;
    white-space: nowrap;
    overflow: hidden;
    user-select: none;
    margin-top: {SPACING["md"]};
    padding-top: {SPACING["xs"]};
    border-top: 1px solid {BORDER};
}}

/* Headline metric cards: ledger plates */
[data-testid="stMetric"] {{
    background: {SURFACE};
    border: {BORDER_WIDTH} solid {BORDER};
    border-radius: {RADIUS};
    padding: {SPACING["md"]} {SPACING["lg"]};
}}
[data-testid="stMetricValue"] {{
    color: {INK};
    font-family: {FONT_MONO};
    font-feature-settings: {FONT_FEATURES};
    font-weight: {WEIGHT_BOLD};
}}
[data-testid="stMetricLabel"] {{
    color: {INK_MUTED};
    text-transform: uppercase;
    letter-spacing: 0.06em;
    font-size: {FONT_SIZE_SMALL};
}}

/* Result cards: lift on hover to signal they are readable units. */
.moneta-card {{
    transition: box-shadow 140ms ease, transform 140ms ease;
}}
.moneta-card:hover {{
    box-shadow: 0 4px 14px rgba(28, 25, 19, 0.12);
    transform: translateY(-1px);
}}

/* Expanders */
[data-testid="stExpander"] {{
    border: {BORDER_WIDTH} solid {BORDER};
    border-radius: {RADIUS};
    background: {SURFACE};
}}

/* Buttons: stamped labels */
.stButton > button, .stFormSubmitButton > button {{
    font-family: {FONT_MONO};
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    border-radius: {RADIUS};
}}
.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {{
    background: {ACCENT};
    border: {ACCENT};
    color: {SURFACE};
    font-weight: {WEIGHT_MEDIUM};
}}
.stButton > button[kind="secondary"],
.stFormSubmitButton > button[kind="secondary"] {{
    background: {SURFACE};
    border: {BORDER_WIDTH} solid {BORDER};
    color: {INK};
}}

/* Inputs: written on fresh sheets */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea {{
    background: {SURFACE};
    border: {BORDER_WIDTH} solid {BORDER};
    border-radius: {RADIUS};
    color: {INK};
}}
[data-testid="stSidebar"] label {{
    font-weight: {WEIGHT_MEDIUM};
    color: {INK};
}}

/* Sidebar: folder stock with a perforated tear edge */
[data-testid="stSidebar"] {{
    background: {SIDEBAR};
    border-right: 2px dashed {BORDER};
}}
[data-testid="stSidebar"] h1 {{
    font-family: {FONT_HEADINGS};
    font-size: 22px;
    letter-spacing: 0.12em;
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

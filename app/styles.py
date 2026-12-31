"""Token-driven stylesheet for the Moneta interface.

CSS is built from :mod:`theme` tokens so the palette has exactly one source
of truth. Inject once at application start with :func:`inject`.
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
    FONT_STACK,
    FONT_SIZE_BASE,
    FONT_SIZE_SMALL,
    INK,
    INK_MUTED,
    LINE_HEIGHT,
    PAPER,
    RADIUS,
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
/* Web fonts: @import must precede every other rule. */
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

/* Typography */
.stApp {{
    font-family: {FONT_STACK};
    font-size: {FONT_SIZE_BASE};
    line-height: {LINE_HEIGHT};
    color: {INK};
    font-feature-settings: {FONT_FEATURES};
}}
.stApp h1, .stApp h2, .stApp h3 {{
    color: {INK};
    font-family: {FONT_HEADINGS};
    font-weight: {WEIGHT_BOLD};
    letter-spacing: -0.01em;
}}
/* The page title reads as a document heading, not a dashboard label. */
.stApp h1 {{
    font-size: 2.1rem;
    line-height: 1.2;
    letter-spacing: -0.015em;
}}
.stApp p, .stApp li {{
    color: {INK};
}}
.stApp [data-testid="stCaption"] {{
    color: {INK_MUTED};
    font-size: {FONT_SIZE_SMALL};
}}

/* Headline metric cards */
[data-testid="stMetric"] {{
    background: {SURFACE};
    border: {BORDER_WIDTH} solid {BORDER};
    border-radius: {RADIUS};
    padding: {SPACING["md"]} {SPACING["lg"]};
}}
[data-testid="stMetricValue"] {{
    color: {INK};
    font-weight: {WEIGHT_BOLD};
}}
[data-testid="stMetricLabel"] {{
    color: {INK_MUTED};
    text-transform: uppercase;
    letter-spacing: 0.04em;
    font-size: {FONT_SIZE_SMALL};
}}

/* Tabs: a ruled navigation bar, not default Streamlit chrome. */
[role="tablist"] {{
    border-bottom: {BORDER_WIDTH} solid {BORDER};
    gap: {SPACING["xs"]};
}}
[role="tab"] {{
    color: {INK_MUTED};
    font-weight: {WEIGHT_MEDIUM};
    font-size: {FONT_SIZE_BASE};
    padding: {SPACING["sm"]} {SPACING["lg"]};
    border-bottom: 2px solid transparent;
    margin-bottom: -1px;
    transition: color 120ms ease, border-color 120ms ease;
}}
[role="tab"]:hover {{
    color: {INK};
}}
[role="tab"][aria-selected="true"] {{
    color: {ACCENT};
    border-bottom-color: {ACCENT};
    font-weight: {WEIGHT_BOLD};
}}

/* Result cards: lift on hover to signal they are readable units. */
.moneta-card {{
    transition: box-shadow 140ms ease, transform 140ms ease;
}}
.moneta-card:hover {{
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.10);
    transform: translateY(-1px);
}}

/* Expanders */
[data-testid="stExpander"] {{
    border: {BORDER_WIDTH} solid {BORDER};
    border-radius: {RADIUS};
    background: {PAPER};
}}

/* Primary actions */
.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {{
    background: {ACCENT};
    border: {ACCENT};
    color: {PAPER};
    border-radius: {RADIUS};
    font-weight: {WEIGHT_MEDIUM};
}}

/* Sidebar: brand wordmark and quiet controls. */
[data-testid="stSidebar"] {{
    background: {SURFACE};
    border-right: {BORDER_WIDTH} solid {BORDER};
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
[data-testid="stSidebar"] label {{
    font-weight: {WEIGHT_MEDIUM};
    color: {INK};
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
    .moneta-card, .moneta-status, .moneta-footer, .moneta-banner {{
        border: 1px solid CanvasText;
    }}
}}
</style>
"""


def inject() -> None:
    """Inject the stylesheet into the current page."""
    st.markdown(css(), unsafe_allow_html=True)

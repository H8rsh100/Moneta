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
}}
.stApp h1, .stApp h2, .stApp h3 {{
    color: {INK};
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

/* Tabs */
[role="tab"] {{
    color: {INK_MUTED};
    font-weight: {WEIGHT_MEDIUM};
}}
[role="tab"][aria-selected="true"] {{
    color: {ACCENT};
    border-bottom-color: {ACCENT};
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

/* Sidebar */
[data-testid="stSidebar"] {{
    background: {SURFACE};
    border-right: {BORDER_WIDTH} solid {BORDER};
}}

/* Dividers */
[data-testid="stDivider"] hr {{
    border-color: {BORDER};
}}
</style>
"""


def inject() -> None:
    """Inject the stylesheet into the current page."""
    st.markdown(css(), unsafe_allow_html=True)

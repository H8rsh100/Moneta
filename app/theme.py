"""Design tokens for the Moneta interface.

A single source of truth for colour, typography, spacing and radius. Views
and components must reference these tokens rather than literal values, so
the palette can be re-tuned in one place.

Palette intent: formal and government-facing. Deep navy for authority,
slate for text, and three semantic state colours that map to the SOP's own
vocabulary (reasonably attributed, commingled → pro-rata, disputed).
Every foreground/background pair is validated for WCAG AA contrast by
``tests/test_theme.py``.
"""

from dataclasses import dataclass

# --------------------------------------------------------------------------
# Colour: neutrals
# --------------------------------------------------------------------------
INK = "#0F172A"  # primary text
INK_MUTED = "#475569"  # secondary text
PAPER = "#FFFFFF"  # page surface
SURFACE = "#F8FAFC"  # raised surface / table header
BORDER = "#E2E8F0"  # hairlines

# --------------------------------------------------------------------------
# Colour: brand
# --------------------------------------------------------------------------
ACCENT = "#1E3A8A"  # deep navy: links, focus, primary actions
ACCENT_SOFT = "#E0E7FF"  # accent wash for selected states

# --------------------------------------------------------------------------
# Colour: semantic states (SOP vocabulary)
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class StateTokens:
    """Colour pair for one attribution state, plus its display label."""

    key: str
    label: str
    fg: str  # text colour, validated against `bg`
    bg: str  # chip / banner background
    accent: str  # rule, icon or bar colour


STATE_ATTRIBUTED = StateTokens(
    key="attributed",
    label="Reasonably attributed",
    fg="#14532D",
    bg="#DCFCE7",
    accent="#15803D",
)

STATE_PRO_RATA = StateTokens(
    key="pro-rata",
    label="Commingled - pro-rata",
    fg="#78350F",
    bg="#FEF3C7",
    accent="#B45309",
)

STATE_DISPUTED = StateTokens(
    key="disputed",
    label="Disputed",
    fg="#7F1D1D",
    bg="#FEE2E2",
    accent="#B91C1C",
)

# Engine labels (moneta.attribution) → state tokens. Unknown labels fall
# back to the disputed treatment so a new label can never render bare.
STATE_BY_ENGINE_LABEL: dict[str, StateTokens] = {
    "reasonably attributed": STATE_ATTRIBUTED,
    "commingled - pro-rata": STATE_PRO_RATA,
}

# Delta direction tokens for recomputed shares.
DELTA_UP = StateTokens(key="delta-up", label="Increase", fg="#14532D", bg="#DCFCE7", accent="#15803D")
DELTA_DOWN = StateTokens(key="delta-down", label="Decrease", fg="#7F1D1D", bg="#FEE2E2", accent="#B91C1C")
DELTA_FLAT = StateTokens(key="delta-flat", label="Unchanged", fg="#334155", bg="#F1F5F9", accent="#64748B")

# Categorical palette for victim money routes in the trail graph. Each
# colour is dark enough (>= 3:1 against paper) to read as a line, and the
# sequence is distinguishable under the common colour-vision deficiencies
# by alternating hue and lightness.
ROUTE_PALETTE: tuple[str, ...] = (
    "#1E3A8A",  # navy
    "#B45309",  # amber
    "#0F766E",  # teal
    "#BE123C",  # rose
    "#0369A1",  # sky
    "#4D7C0F",  # olive
    "#7C3AED",  # violet
    "#9F1239",  # crimson
)

# Node colours by account kind, for the trail graph.
NODE_COLOURS: dict[str, str] = {
    "victim": "#1E3A8A",
    "mule": "#B45309",
    "pool": "#B91C1C",
    "cashout": "#64748B",
}


def _normalise(label: str) -> str:
    """Lowercase and normalise typographic dashes for label lookup."""
    return label.strip().lower().replace("\u2014", "-").replace("\u2013", "-")


def is_known_label(label: str) -> bool:
    """Whether the palette has explicit tokens for this engine label."""
    return _normalise(label) in STATE_BY_ENGINE_LABEL


def state_for_label(label: str) -> StateTokens:
    """Map an engine attribution label to its state tokens.

    Unknown labels render with the disputed treatment: a label we do not
    recognise must never appear unstyled. Typographic dashes are normalised
    so any typographic dash variant of the label matches alike.
    """
    return STATE_BY_ENGINE_LABEL.get(_normalise(label), STATE_DISPUTED)


# --------------------------------------------------------------------------
# Typography
#
# Two web fonts, loaded by ``styles.font_imports``:
#   - Source Serif 4 for headings: the authority of a printed government
#     order; a serif signals "document", not "dashboard".
#   - Source Sans 3 for everything else: a humanist sans designed for
#     interfaces and dense tables, with true tabular figures for money.
# Fallbacks are real installed faces, not bare "sans-serif".
# --------------------------------------------------------------------------
FONT_STACK = '"Source Sans 3", "Segoe UI", system-ui, sans-serif'
FONT_HEADINGS = '"Source Serif 4", "Georgia", "Times New Roman", serif'
FONT_MONO = '"Cascadia Mono", "Consolas", "SF Mono", monospace'
FONT_SIZE_BASE = "16px"
FONT_SIZE_SMALL = "13.5px"
LINE_HEIGHT = "1.6"
WEIGHT_REGULAR = "400"
WEIGHT_MEDIUM = "500"
WEIGHT_BOLD = "650"
# Money and other figures: lining tabular numerals so columns align.
FONT_FEATURES = '"tnum" 1, "lnum" 1'

# Web-font stylesheet (Google Fonts, display=swap so text never hides).
FONT_IMPORT_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Source+Sans+3:ital,wght@0,400;0,500;0,600;0,700;1,400"
    "&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700"
    "&display=swap"
)

# --------------------------------------------------------------------------
# Spacing & shape
# --------------------------------------------------------------------------
SPACING = {
    "xs": "4px",
    "sm": "8px",
    "md": "12px",
    "lg": "16px",
    "xl": "24px",
    "2xl": "32px",
}
RADIUS = "8px"
RADIUS_PILL = "999px"
BORDER_WIDTH = "1px"

# --------------------------------------------------------------------------
# WCAG contrast helpers (used by the token test)
# --------------------------------------------------------------------------
def _srgb_to_linear(channel: int) -> float:
    c = channel / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(hex_colour: str) -> float:
    """WCAG relative luminance of an #RRGGBB colour."""
    value = hex_colour.lstrip("#")
    if len(value) != 6:
        raise ValueError(f"expected #RRGGBB, got {hex_colour!r}")
    r, g, b = (int(value[i : i + 2], 16) for i in (0, 2, 4))
    return (
        0.2126 * _srgb_to_linear(r)
        + 0.7152 * _srgb_to_linear(g)
        + 0.0722 * _srgb_to_linear(b)
    )


def contrast_ratio(foreground: str, background: str) -> float:
    """WCAG contrast ratio between two colours (1.0 to 21.0)."""
    l1 = relative_luminance(foreground)
    l2 = relative_luminance(background)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)

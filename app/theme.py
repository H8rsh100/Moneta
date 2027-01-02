"""Design tokens for the Moneta interface.

Palette concept: Swiss Report, after the International Typographic Style.
Paper white stock, near-black ink, and exactly one signal red, arranged
on a strict grid with hairline rules and square corners. The three
semantic state colours map to the SOP's own vocabulary (reasonably
attributed / commingled -> pro-rata / disputed) and are separated by
visual mass rather than a rainbow: grey fill, red-tinted outline, solid
black. Every foreground/background pair is validated for WCAG AA contrast
by ``tests/test_theme.py``.
"""

from dataclasses import dataclass

# Colour: neutrals
INK = "#111111"  # primary text: near-black
INK_MUTED = "#5F5F5F"  # secondary text: mid grey
PAPER = "#FFFFFF"  # page stock: paper white
SURFACE = "#FFFFFF"  # panel: white, separated by hairlines
SIDEBAR = "#F2F2F2"  # controls: light grey field
BORDER = "#D9D9D9"  # hairline rule

# Colour: brand
ACCENT = "#E30613"  # signal red: the single accent
ACCENT_SOFT = "#FDEDED"  # signal red wash, for hover only

# Colour: semantic states (SOP vocabulary). Mass, not hue: a grey fill
# reads as settled, a red-bordered outline as shared, a solid black fill
# as contested.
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
    fg="#111111",
    bg="#EFEFEF",
    accent="#111111",
)

STATE_PRO_RATA = StateTokens(
    key="pro-rata",
    label="Commingled - pro-rata",
    fg="#111111",
    bg="#FFFFFF",
    accent="#E30613",
)

STATE_DISPUTED = StateTokens(
    key="disputed",
    label="Disputed",
    fg="#FFFFFF",
    bg="#111111",
    accent="#E30613",
)

# Engine labels (moneta.attribution) -> state tokens. Unknown labels fall
# back to the disputed treatment so a new label can never render bare.
STATE_BY_ENGINE_LABEL: dict[str, StateTokens] = {
    "reasonably attributed": STATE_ATTRIBUTED,
    "commingled - pro-rata": STATE_PRO_RATA,
}

# Delta direction tokens for recomputed shares. An increase settles into
# grey, a decrease takes the signal red, no change stays unfilled.
DELTA_UP = StateTokens(key="delta-up", label="Increase", fg="#111111", bg="#EFEFEF", accent="#111111")
DELTA_DOWN = StateTokens(key="delta-down", label="Decrease", fg="#FFFFFF", bg="#E30613", accent="#111111")
DELTA_FLAT = StateTokens(key="delta-flat", label="Unchanged", fg="#5F5F5F", bg="#FFFFFF", accent="#8A8A8A")


def _normalise(label: str) -> str:
    """Lowercase and normalise typographic dashes for label lookup."""
    return label.strip().lower().replace("\u2014", "-").replace("\u2013", "-")


def is_known_label(label: str) -> bool:
    """Whether the palette has explicit tokens for this engine label."""
    return _normalise(label) in STATE_BY_ENGINE_LABEL


def state_for_label(label: str) -> StateTokens:
    """Map an engine attribution label to its state tokens.

    Unknown labels render with the disputed treatment: a label we do not
    recognise must never appear unstyled. Any typographic dash variant
    of the label matches alike.
    """
    return STATE_BY_ENGINE_LABEL.get(_normalise(label), STATE_DISPUTED)


# Categorical palette for victim money routes in the trail graph. This is
# the one place a wider palette is justified: eight money routes must be
# told apart at a glance, and the sequence alternates hue and lightness
# so it survives the common colour-vision deficiencies.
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

# Node colours by account kind, for the trail graph. Kept to the report
# palette: ink for victims, ochre for mules, signal red for the pool,
# grey for cash-out.
NODE_COLOURS: dict[str, str] = {
    "victim": "#111111",
    "mule": "#8A6D1F",
    "pool": "#E30613",
    "cashout": "#7A7A7A",
}

# Typography: Archivo, a grotesque cut for headlines, carries the whole
# interface as one family at different weights, as the International
# Style intends. IBM Plex Mono is reserved for the file serial, where a
# machine-set code should look machine-set. Fallbacks are real installed
# faces.
FONT_STACK = '"Archivo", "Helvetica Neue", Helvetica, Arial, sans-serif'
FONT_HEADINGS = '"Archivo", "Helvetica Neue", Helvetica, Arial, sans-serif'
FONT_MONO = '"IBM Plex Mono", "Cascadia Mono", "Consolas", monospace'
# Single-quoted variant for inline style="..." attributes, where a
# double quote inside the value would terminate the attribute early.
FONT_HEADINGS_INLINE = FONT_HEADINGS.replace('"', "'")
FONT_SIZE_BASE = "16px"
FONT_SIZE_SMALL = "13.5px"
LINE_HEIGHT = "1.6"
WEIGHT_REGULAR = "400"
WEIGHT_MEDIUM = "500"
WEIGHT_BOLD = "700"
# Money and other figures: lining tabular numerals so columns align.
FONT_FEATURES = '"tnum" 1, "lnum" 1'

# Web-font stylesheet (Google Fonts, display=swap so text never hides).
FONT_IMPORT_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Archivo:wght@400;500;600;700"
    "&family=IBM+Plex+Mono:wght@500;600"
    "&display=swap"
)

# Spacing & shape. The International Style sets its grid in generous
# units and refuses rounded corners, so both radii are zero.
SPACING = {
    "xs": "4px",
    "sm": "8px",
    "md": "12px",
    "lg": "16px",
    "xl": "24px",
    "2xl": "32px",
    "3xl": "48px",
}
RADIUS = "0px"
RADIUS_PILL = "0px"
BORDER_WIDTH = "1px"

# Layout: the headline figure strip is set on a six-unit grid, so counts
# can take two units each and money figures three. Money therefore always
# has the room it needs to print in full.
FIGURE_GRID_UNITS = 6


# WCAG contrast helpers (used by the token test)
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

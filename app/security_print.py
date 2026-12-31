"""Security-print ornament: guilloche rosette, microtext rule, serial.

The visual language of banknotes and share certificates: fine-line
lathe-work engraving that is difficult to forge. Every mark is
generated from parametric equations, so output is deterministic for
given parameters and tests can assert exact structure.

All marks are decorative (aria-hidden at the call site): they carry no
information and never replace a label, reason or figure.
"""

import math
from html import escape as _escape

DEFAULT_COLOUR = "#7C2D12"  # oxblood ink


def _hypotrochoid(cx: float, cy: float, radius: int, petals: int,
                  d_ratio: float, samples: int, phase: float) -> str:
    """One closed hypotrochoid ring as SVG polyline points.

    ``(radius - r) / r`` equals ``petals`` exactly (r = radius /
    (petals + 1)), so the curve closes after one turn: the defining
    property of lathe-work guilloche.
    """
    r = radius / (petals + 1)
    d = r * d_ratio
    inner = radius - r
    points = []
    for i in range(samples + 1):
        t = 2 * math.pi * i / samples + phase
        x = cx + inner * math.cos(t) + d * math.cos(inner / r * t)
        y = cy + inner * math.sin(t) - d * math.sin(inner / r * t)
        points.append(f"{x:.1f},{y:.1f}")
    return " ".join(points)


def guilloche_rosette(size: int = 132, rings: int = 4,
                      colour: str = DEFAULT_COLOUR,
                      core: bool = False) -> str:
    """A concentric guilloche rosette as a self-contained SVG.

    Rings alternate petal counts (6, 8, 10, ...) and opacity so the
    interference pattern reads as engraved lathe work rather than
    concentric circles. With ``core=True`` a small milled medallion
    closes the centre, as on a share certificate seal.
    """
    if size < 32:
        raise ValueError("rosette must be at least 32px")
    if rings < 1:
        raise ValueError("at least one ring is required")
    cx = cy = size / 2
    margin = 4
    body = []
    for index in range(rings):
        fraction = 1 - index / (rings + 1)
        radius = int((size / 2 - margin) * fraction) or 1
        petals = 6 + 2 * index
        opacity = 0.85 if index % 2 == 0 else 0.5
        points = _hypotrochoid(
            cx, cy, radius, petals,
            d_ratio=1.15, samples=480,
            phase=index * 0.13,
        )
        body.append(
            f'<polyline points="{points}" fill="none" stroke="{colour}" '
            f'stroke-width="0.6" opacity="{opacity}"/>'
        )
    if core:
        for radius, stroke in ((size * 0.085, 1.1), (size * 0.055, 0.6)):
            body.append(
                f'<circle cx="{cx}" cy="{cy}" r="{radius:.1f}" '
                f'fill="none" stroke="{colour}" '
                f'stroke-width="{stroke}" opacity="0.8"/>'
            )
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}" '
        f'aria-hidden="true" focusable="false">'
        + "".join(body)
        + "</svg>"
    )


MICROTEXT_DEFAULT = (
    "MONETA · SUUM CUIQUE · TO EACH WHAT IS THEIRS · "
    "NCRP-CFCFRMS PROCESS 2 · SYNTHETIC DATA · "
)


def microtext(text: str = MICROTEXT_DEFAULT, repeat: int = 8) -> str:
    """A microprinting rule: unreadably small repeated text.

    The security-print device that gives a page its banknote texture.
    Decorative only; rendered at 5.5px and user-select disabled.
    """
    if repeat < 1:
        raise ValueError("repeat must be at least 1")
    body = _escape(text * repeat)
    return f'<div class="moneta-microtext" aria-hidden="true">{body}</div>'


def serial_number(seed: int) -> str:
    """Deterministic file serial for a scenario seed.

    Printed in the masthead so every screenshot of the app is traceable
    to the scenario that produced it.
    """
    if seed < 0:
        raise ValueError("seed must be non-negative")
    return f"File No. MONETA/P2/{seed:05d}"

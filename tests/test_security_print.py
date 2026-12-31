"""Tests for the security-print ornament module."""

import re

import pytest

from security_print import (
    MICROTEXT_DEFAULT,
    guilloche_rosette,
    microtext,
    serial_number,
)

POINT = re.compile(r"(-?\d+\.\d),(-?\d+\.\d)")


def test_rosette_is_self_contained_svg():
    svg = guilloche_rosette(size=132, rings=4)
    assert svg.startswith("<svg")
    assert svg.endswith("</svg>")
    assert svg.count("<polyline") == 4
    assert 'aria-hidden="true"' in svg


def test_rosette_is_deterministic():
    """Same parameters must engrave the same mark (screenshot stable)."""
    assert guilloche_rosette(size=96, rings=3) == guilloche_rosette(
        size=96, rings=3
    )


def test_every_ring_stays_inside_the_viewbox():
    svg = guilloche_rosette(size=132, rings=5)
    for x_text, y_text in POINT.findall(svg):
        x, y = float(x_text), float(y_text)
        assert -1.0 <= x <= 133.0, x
        assert -1.0 <= y <= 133.0, y


def test_rings_alternate_petals_and_opacity():
    svg = guilloche_rosette(rings=4)
    opacities = re.findall(r'opacity="([\d.]+)"', svg)
    assert opacities == ["0.85", "0.5", "0.85", "0.5"]


def test_rosette_core_adds_medallion_circles():
    plain = guilloche_rosette(size=96, rings=3)
    sealed = guilloche_rosette(size=96, rings=3, core=True)
    assert plain.count("<circle") == 0
    assert sealed.count("<circle") == 2
    assert sealed.startswith("<svg")


def test_rosette_rejects_absurd_dimensions():
    with pytest.raises(ValueError):
        guilloche_rosette(size=8)
    with pytest.raises(ValueError):
        guilloche_rosette(rings=0)


def test_microtext_repeats_and_is_decorative():
    html = microtext("ABCD", repeat=6)
    assert "moneta-microtext" in html
    assert "ABCD" * 6 in html
    assert 'aria-hidden="true"' in html


def test_microtext_escapes_content():
    html = microtext("<script>alert('x')</script>")
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_microtext_default_carries_project_identity():
    html = microtext()
    assert "MONETA" in html
    assert "SYNTHETIC DATA" in html
    assert MICROTEXT_DEFAULT in html


def test_serial_is_deterministic_and_padded():
    assert serial_number(42) == "File No. MONETA/P2/00042"
    assert serial_number(42) == serial_number(42)
    assert serial_number(12345) == "File No. MONETA/P2/12345"


def test_serial_rejects_negative_seed():
    with pytest.raises(ValueError):
        serial_number(-1)

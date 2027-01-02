"""Citation text: what the IO pastes into the MRM with reasons."""

from moneta.attribution import (
    Assumption,
    Attribution,
    attribute,
    ClaimInput,
)

from citation import ASSUMPTION_NAMES, attribution_citation


def _attribution() -> Attribution:
    report = attribute(
        [
            ClaimInput("VICTIM-01", 550_000),
            ClaimInput("VICTIM-02", 450_000),
        ],
        1_000_000,
    )
    return report.attributions[0]


def test_citation_carries_the_figure_label_and_reason():
    """The pasted record is self-contained: no bare number, no context
    lost between the app and the MRM."""
    text = attribution_citation(
        _attribution(), seed=42,
        assumption=Assumption.FIFO, cap_at_hold=False,
    )
    assert text.startswith("MONETA CITATION\nFile No. MONETA/P2/00042")
    assert "Scenario seed: 42" in text
    assert "Claimant: VICTIM-01" in text
    assert "Suggested share: ₹" in text
    assert "SOP label: commingled - pro-rata" in text
    assert "Reason: " in text
    assert "Suggestion only: the investigating officer decides." in text
    assert "Synthetic data only." in text


def test_citation_records_the_run_that_produced_it():
    """Seed, mixing assumption and cap setting travel with the figure,
    so the record reproduces the exact run."""
    text = attribution_citation(
        _attribution(), seed=7,
        assumption=Assumption.LIFO, cap_at_hold=True,
    )
    assert "Scenario seed: 7" in text
    assert "Mixing assumption: LIFO (reverse complaint order)" in text
    assert "Cap at per-complaint hold: yes" in text


def test_cap_setting_reads_no_by_default():
    text = attribution_citation(
        _attribution(), seed=42,
        assumption=Assumption.FIFO, cap_at_hold=False,
    )
    assert "Cap at per-complaint hold: no" in text


def test_every_assumption_has_a_readable_name():
    assert set(ASSUMPTION_NAMES) == set(Assumption)
    for name in ASSUMPTION_NAMES.values():
        assert "(" in name  # human wording, not the enum value


def test_citation_carries_any_notes_verbatim():
    share = Attribution(
        claimant="VICTIM-09",
        disputed_paise=100,
        hold_paise=0,
        share_paise=50,
        label="commingled - pro-rata",
        reason="Because the SOP says so.",
        notes=("No share: no balance remained in the pool.",),
    )
    text = attribution_citation(
        share, seed=1,
        assumption=Assumption.FIFO, cap_at_hold=False,
    )
    assert "Note: No share: no balance remained in the pool." in text


def test_citation_has_no_em_or_en_dash():
    """The repository-wide dash ban applies to generated text too."""
    text = attribution_citation(
        _attribution(), seed=42,
        assumption=Assumption.FIFO, cap_at_hold=False,
    )
    assert "—" not in text
    assert "–" not in text

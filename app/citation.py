"""Plain-text citation for pasting into the MRM with reasons.

The SOP requires the investigating officer to record the conclusion in
the MRM with reasons. This module turns one suggested share into the
text that gets pasted there: figure, SOP label, reason, and the run
that produced it, so the record carries its own provenance.

Pure text, no HTML: a test can assert the exact string, and the same
build feeds every copy button in the interface.
"""

from moneta.attribution import Attribution, Assumption
from moneta.money import format_inr

from marks import serial_number

ASSUMPTION_NAMES = {
    Assumption.FIFO: "FIFO (complaint order)",
    Assumption.LIFO: "LIFO (reverse complaint order)",
    Assumption.PROPORTIONAL: "proportional (by claim share)",
}


def _rupees(paise: int) -> str:
    return format_inr(paise).replace("Rs ", "₹", 1)


def attribution_citation(
    share: Attribution,
    *,
    seed: int,
    assumption: Assumption,
    cap_at_hold: bool,
) -> str:
    """Citation text for one suggested share, ready to paste into the MRM.

    Carries the figure, its SOP label, the reason string, and the full
    run configuration (seed, mixing assumption, cap setting) so the
    pasted record reproduces the exact run that produced it.
    """
    lines = [
        "MONETA CITATION",
        serial_number(seed),
        f"Scenario seed: {seed}",
        f"Mixing assumption: {ASSUMPTION_NAMES[assumption]}",
        "Cap at per-complaint hold: " + ("yes" if cap_at_hold else "no"),
        "",
        f"Claimant: {share.claimant}",
        f"Claimed: {_rupees(share.disputed_paise)}",
        f"Held on complaint: {_rupees(share.hold_paise)}",
        f"Suggested share: {_rupees(share.share_paise)}",
        f"SOP label: {share.label}",
        f"Reason: {share.reason}",
    ]
    lines.extend(f"Note: {note}" for note in share.notes)
    lines += [
        "",
        "Suggestion only: the investigating officer decides.",
        "Synthetic data only.",
    ]
    return "\n".join(lines)

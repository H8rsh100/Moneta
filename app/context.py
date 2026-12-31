"""Application context passed from the shell to every view."""

from dataclasses import dataclass

from moneta.attribution import Assumption


@dataclass(frozen=True)
class AppContext:
    """Immutable controls for one application run."""

    seed: int
    assumption: Assumption
    cap_at_hold: bool

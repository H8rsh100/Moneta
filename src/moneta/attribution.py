"""Attribution engine for NCRP-CFCFRMS Process 2 analysis.

Implements the allocation described in the MHA SOP of 2 January 2026:

* a single verified claim on a pool is *reasonably attributed* to that victim
  (SOP paragraph 5(xiii));
* where several victims' funds are commingled, the available balance is
  distributed *pro rata* across the verified claims (SOP paragraph 5(xiii),
  Annexure V, Illustration 2).

Guardrails, enforced by construction:

* Every share is returned inside an ``Attribution`` record that carries its
  SOP label and a reason string — the engine cannot emit a bare number.
* The mixing assumption used is recorded on the report and rendered as a
  footer on every result.
* The engine suggests; the investigating officer decides. Nothing here is a
  legal determination.

All values are integer paise.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Sequence

from .money import format_inr


class Assumption(str, Enum):
    """Configurable mixing assumption used when assigning per-complaint holds.

    The assumption affects only how the available balance is consumed when
    recording holds against individual complaints; the pro-rata distribution
    of the pool across claims is fixed by the SOP.
    """

    FIFO = "fifo"
    """Balance is consumed in complaint order. Default; matches the hold
    column published in SOP Annexure V, Illustration 2."""

    LIFO = "lifo"
    """Balance is consumed in reverse complaint order."""

    PROPORTIONAL = "proportional"
    """Balance is consumed in proportion to each claim's disputed amount."""


@dataclass(frozen=True)
class ClaimInput:
    """A verified claim against a held pool, in complaint order."""

    claimant: str
    disputed_paise: int


@dataclass(frozen=True)
class Attribution:
    """One claimant's result: share, SOP label, reason and any caveats."""

    claimant: str
    disputed_paise: int
    hold_paise: int
    share_paise: int
    label: str
    reason: str
    notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class AttributionReport:
    """Complete result for one pool, ready to render with its footer."""

    assumption: Assumption
    balance_paise: int
    total_disputed_paise: int
    attributions: tuple[Attribution, ...]
    assumption_footer: str
    unallocated_paise: int = 0
    notes: tuple[str, ...] = field(default_factory=tuple)

    @property
    def total_share_paise(self) -> int:
        return sum(a.share_paise for a in self.attributions)

    def by_claimant(self, claimant: str) -> Attribution:
        for a in self.attributions:
            if a.claimant == claimant:
                return a
        raise KeyError(claimant)


_LABEL_SINGLE = "reasonably attributed"
_LABEL_COMMINGLED = "commingled - pro-rata"


def _footer(assumption: Assumption, cap_at_hold: bool) -> str:
    base = {
        Assumption.FIFO: (
            "Mixing assumption: FIFO balance consumption - the available "
            "balance is consumed in complaint order when assigning holds "
            "(default; matches the hold column published in SOP Annexure V, "
            "Illustration 2)."
        ),
        Assumption.LIFO: (
            "Mixing assumption: LIFO balance consumption - the available "
            "balance is consumed in reverse complaint order when assigning "
            "holds."
        ),
        Assumption.PROPORTIONAL: (
            "Mixing assumption: proportional balance consumption - the "
            "available balance is consumed in proportion to each claim's "
            "disputed amount when assigning holds."
        ),
    }[assumption]
    cap = (
        " Shares are capped at the amount held against each complaint."
        if cap_at_hold
        else " Shares are not capped at the per-complaint hold."
    )
    return (
        base
        + cap
        + " Attribution of the pool itself follows SOP paragraph 5(xiii): "
        "direct attribution where reasonably possible, pro-rata distribution "
        "where commingled. Suggested shares only - the investigating officer "
        "decides."
    )


def compute_holds(
    claims: Sequence[ClaimInput],
    balance_paise: int,
    assumption: Assumption = Assumption.FIFO,
) -> list[int]:
    """Assign a hold to each complaint by consuming the balance.

    Holds sum to at most ``balance_paise`` regardless of assumption.
    """
    if balance_paise <= 0 or not claims:
        return [0] * len(claims)

    if assumption is Assumption.PROPORTIONAL:
        total = sum(c.disputed_paise for c in claims)
        if total <= 0:
            return [0] * len(claims)
        raw = [
            min((c.disputed_paise * balance_paise) // total, c.disputed_paise)
            for c in claims
        ]
        # Hand rounding remainders to the claims with the largest fractional
        # part, largest first, and only while headroom remains.
        shortfall = balance_paise - sum(raw)
        if shortfall > 0:
            headroom = [
                i for i in range(len(claims)) if raw[i] < claims[i].disputed_paise
            ]
            ranking = sorted(
                headroom,
                key=lambda i: (claims[i].disputed_paise * balance_paise) % total,
                reverse=True,
            )
            for i in ranking:
                if shortfall == 0:
                    break
                raw[i] += 1
                shortfall -= 1
        return raw

    indices = list(range(len(claims)))
    if assumption is Assumption.LIFO:
        indices.reverse()

    holds = [0] * len(claims)
    remaining = balance_paise
    for i in indices:
        take = min(claims[i].disputed_paise, remaining)
        holds[i] = take
        remaining -= take
    return holds


def compute_shares(claims: Sequence[ClaimInput], balance_paise: int) -> list[int]:
    """Distribute ``balance_paise`` pro rata across disputed amounts.

    Uses exact integer arithmetic with the largest-remainder method, so shares
    always sum to the balance and reproduce the paisa-precision figures
    published in SOP Annexure V, Illustration 2.
    """
    total = sum(c.disputed_paise for c in claims)
    if total <= 0 or balance_paise <= 0:
        return [0] * len(claims)

    target_total = balance_paise  # already in paise
    floors: list[int] = []
    remainders: list[int] = []
    for c in claims:
        numerator = c.disputed_paise * target_total
        q, r = divmod(numerator, total)
        floors.append(q)
        remainders.append(r)

    leftover = target_total - sum(floors)
    ranking = sorted(range(len(claims)), key=lambda i: remainders[i], reverse=True)
    for i in ranking[:leftover]:
        floors[i] += 1
    return floors


def attribute(
    claims: Sequence[ClaimInput],
    balance_paise: int,
    assumption: Assumption = Assumption.FIFO,
    cap_at_hold: bool = False,
) -> AttributionReport:
    """Attribute a held pool across verified claims.

    Parameters
    ----------
    claims:
        Verified claims in complaint order.
    balance_paise:
        Balance available in the suspect account at the time of assessment.
    assumption:
        Mixing assumption used to assign per-complaint holds (see
        :class:`Assumption`). Displayed in the report footer.
    cap_at_hold:
        When true, each share is capped at the amount held against that
        complaint. The SOP's published Illustration 2 does *not* cap (Z
        receives more than Z's hold; W receives a share with a zero hold), so
        the default is false. Any amount left unallocated by capping is
        reported separately rather than redistributed.
    """
    if not claims:
        raise ValueError("at least one claim is required")
    if balance_paise < 0:
        raise ValueError("balance cannot be negative")

    holds = compute_holds(claims, balance_paise, assumption)
    notes: list[str] = []

    if len(claims) == 1:
        claim = claims[0]
        share = min(claim.disputed_paise, balance_paise)
        if claim.disputed_paise > balance_paise:
            reason = (
                f"Single verified claim of {format_inr(claim.disputed_paise)} "
                f"against an available balance of "
                f"{format_inr(balance_paise)}: the amount can reasonably be "
                "attributed to this victim under SOP paragraph 5(xiii), "
                "restorable to the extent of the balance available."
            )
            notes.append(
                "Claim exceeds the available balance; only the balance "
                "available can be restored."
            )
        else:
            reason = (
                f"Single verified claim of {format_inr(claim.disputed_paise)} "
                f"against an available balance of "
                f"{format_inr(balance_paise)}: the amount can reasonably be "
                "attributed to this victim under SOP paragraph 5(xiii)."
            )
        attribution = Attribution(
            claimant=claim.claimant,
            disputed_paise=claim.disputed_paise,
            hold_paise=holds[0],
            share_paise=share,
            label=_LABEL_SINGLE,
            reason=reason,
            notes=tuple(notes),
        )
        return AttributionReport(
            assumption=assumption,
            balance_paise=balance_paise,
            total_disputed_paise=claim.disputed_paise,
            attributions=(attribution,),
            assumption_footer=_footer(assumption, cap_at_hold),
        )

    uncapped_shares = compute_shares(claims, balance_paise)
    shares = list(uncapped_shares)
    unallocated = 0
    if cap_at_hold:
        shares = [min(s, h) for s, h in zip(shares, holds)]
        unallocated = balance_paise - sum(shares)

    total_disputed = sum(c.disputed_paise for c in claims)
    attributions: list[Attribution] = []
    for claim, hold, share, uncapped in zip(claims, holds, shares, uncapped_shares):
        claim_notes: list[str] = []
        if share == 0:
            claim_notes.append(
                "No share: no balance remained in the pool when this claim "
                "was assessed."
            )
        if cap_at_hold and share < uncapped:
            claim_notes.append(
                "Share capped at the amount held against this complaint "
                "under the selected cap setting."
            )
        elif share > hold:
            claim_notes.append(
                f"Pro-rata share ({format_inr(share)}) exceeds the amount "
                f"held against this complaint ({format_inr(hold)}). The SOP's "
                "published Illustration 2 behaves the same way; shares are "
                "not capped by default."
            )
        reason = (
            f"{len(claims)} verified claims totalling "
            f"{format_inr(total_disputed)} compete for an available balance "
            f"of {format_inr(balance_paise)}; funds from different victims "
            "are commingled, so the balance is distributed pro rata across "
            "verified claims under SOP paragraph 5(xiii)."
        )
        attributions.append(
            Attribution(
                claimant=claim.claimant,
                disputed_paise=claim.disputed_paise,
                hold_paise=hold,
                share_paise=share,
                label=_LABEL_COMMINGLED,
                reason=reason,
                notes=tuple(claim_notes),
            )
        )

    if unallocated > 0:
        notes.append(
            f"Capping at per-complaint holds leaves "
            f"{format_inr(unallocated)} unallocated; not redistributed - "
            "allocation of any residual is an IO decision."
        )

    return AttributionReport(
        assumption=assumption,
        balance_paise=balance_paise,
        total_disputed_paise=total_disputed,
        attributions=tuple(attributions),
        assumption_footer=_footer(assumption, cap_at_hold),
        unallocated_paise=unallocated,
        notes=tuple(notes),
    )

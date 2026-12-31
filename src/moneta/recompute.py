"""Recomputation of shares when a late complaint lands.

The SOP's Process 2 contemplates complaints arriving against a pool that is
already under assessment ("amounts held after later complaints can go to the
appropriate victim"). This module re-runs attribution over an updated claim
set and reports, claimant by claimant, exactly which shares changed, by how
much, and why — so the investigating officer sees the effect of a late
complaint rather than a silently revised table.

All values are integer paise. As with attribution, every change carries a
reason; the module never emits bare numbers.
"""

from dataclasses import dataclass
from typing import Sequence

from .attribution import (
    Assumption,
    AttributionReport,
    ClaimInput,
    attribute,
)
from .money import format_inr


@dataclass(frozen=True)
class ShareChange:
    """One claimant's movement between two allocation runs."""

    claimant: str
    before_paise: int
    after_paise: int
    reason: str

    @property
    def delta_paise(self) -> int:
        return self.after_paise - self.before_paise


@dataclass(frozen=True)
class RecomputeResult:
    """Full diff between the initial allocation and the recomputed one."""

    before: AttributionReport
    after: AttributionReport
    changes: tuple[ShareChange, ...]
    summary: str

    @property
    def has_changes(self) -> bool:
        return any(c.delta_paise != 0 for c in self.changes)


def recompute(
    initial_claims: Sequence[ClaimInput],
    updated_claims: Sequence[ClaimInput],
    balance_paise: int,
    assumption: Assumption = Assumption.FIFO,
    cap_at_hold: bool = False,
) -> RecomputeResult:
    """Re-attribute a pool after the claim set changes.

    Parameters
    ----------
    initial_claims:
        Claims as they stood for the first allocation, in complaint order.
    updated_claims:
        Claims after the late complaint (or any other change) has arrived,
        in complaint order.
    balance_paise:
        Available balance; unchanged by the arrival of a complaint.
    """
    if not updated_claims:
        raise ValueError("updated claim set cannot be empty")

    before = attribute(initial_claims, balance_paise, assumption, cap_at_hold)
    after = attribute(updated_claims, balance_paise, assumption, cap_at_hold)

    before_by_claimant = {a.claimant: a for a in before.attributions}
    after_by_claimant = {a.claimant: a for a in after.attributions}

    added = [
        c for c in updated_claims if c.claimant not in before_by_claimant
    ]
    removed = [
        c for c in initial_claims if c.claimant not in after_by_claimant
    ]

    changes: list[ShareChange] = []
    for claimant, new_attr in after_by_claimant.items():
        old_attr = before_by_claimant.get(claimant)
        old_share = old_attr.share_paise if old_attr else 0
        new_share = new_attr.share_paise
        if old_share == new_share:
            continue

        if claimant in {c.claimant for c in added}:
            reason = (
                f"New claim: {claimant} filed {format_inr(new_attr.disputed_paise)} "
                f"after the initial allocation. The available balance of "
                f"{format_inr(balance_paise)} is now shared across "
                f"{len(updated_claims)} verified claims instead of "
                f"{len(initial_claims)}, so this claim receives a pro-rata "
                f"share of {format_inr(new_share)} from a pool it previously "
                "had no part in."
            )
        else:
            direction = "rose" if len(updated_claims) > len(initial_claims) else "fell"
            reason = (
                f"Denominator changed: total verified claims {direction} from "
                f"{format_inr(before.total_disputed_paise)} to "
                f"{format_inr(after.total_disputed_paise)} "
                f"({len(initial_claims)} -> {len(updated_claims)} claims) "
                f"after the claim set changed, so this claim's "
                f"pro-rata share moved from {format_inr(old_share)} to "
                f"{format_inr(new_share)} "
                f"({format_inr(new_attr.disputed_paise)} / "
                f"{format_inr(after.total_disputed_paise)} of the balance)."
            )
        changes.append(
            ShareChange(
                claimant=claimant,
                before_paise=old_share,
                after_paise=new_share,
                reason=reason,
            )
        )

    for claimant in {c.claimant for c in removed}:
        old_attr = before_by_claimant[claimant]
        changes.append(
            ShareChange(
                claimant=claimant,
                before_paise=old_attr.share_paise,
                after_paise=0,
                reason=(
                    f"Claim withdrawn: {claimant}'s claim of "
                    f"{format_inr(old_attr.disputed_paise)} is no longer in "
                    "the updated claim set, so the share previously assigned "
                    "has been redistributed across the remaining claims."
                ),
            )
        )

    if not changes:
        summary = (
            f"No share changed: the recomputed allocation over "
            f"{len(updated_claims)} claims is identical to the initial "
            f"allocation."
        )
    else:
        moved = sum(1 for c in changes if c.delta_paise != 0)
        joined = ", ".join(sorted(c.claimant for c in added)) or "none"
        outcome = (
            f"{format_inr(after.unallocated_paise)} remains unallocated "
            "under the current cap setting"
            if after.unallocated_paise > 0
            else "every rupee moved between claims, none created or lost"
        )
        summary = (
            f"{moved} of {len(after.attributions)} shares changed. Late "
            f"claim(s) added: {joined}. The available balance of "
            f"{format_inr(balance_paise)} is unchanged: {outcome}."
        )

    return RecomputeResult(
        before=before, after=after, changes=tuple(changes), summary=summary
    )

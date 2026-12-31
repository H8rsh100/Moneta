"""Synthetic multi-layer, multi-state mule-network generator.

Produces reproducible, fully synthetic fraud scenarios for development and
demonstration. No real complaint, account, or victim data is used anywhere in
this module.

Scenario shape:

* ``n`` victims in different States/UTs each lose an amount to a layer-1
  mule account in their state;
* layer-1 mules transfer the proceeds (less a commission) into a single
  layer-2 pool account, possibly routed through an intermediate;
* the pool is partially siphoned to layer-3 accounts, then seized, leaving
  an available balance;
* each victim files a complaint with a receive timestamp — including at
  least one complaint that arrives after the others, which drives the
  recompute demo.

Ground truth records exactly how much of each victim's money reached the
pool, so attribution output can be scored against reality.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from random import Random

from networkx import DiGraph

from .attribution import ClaimInput

STATES: tuple[str, ...] = (
    "Maharashtra",
    "Delhi",
    "Karnataka",
    "Uttar Pradesh",
    "West Bengal",
    "Telangana",
    "Rajasthan",
    "Tamil Nadu",
    "Bihar",
    "Punjab",
)

BANKS: tuple[str, ...] = (
    "State Bank of India",
    "HDFC Bank",
    "ICICI Bank",
    "Punjab National Bank",
    "Axis Bank",
    "Bank of Baroda",
)

BASE_TIME = datetime(2026, 1, 15, 9, 0, 0)


@dataclass(frozen=True)
class Account:
    account_id: str
    layer: int
    state: str
    bank: str
    kind: str  # "victim" | "mule" | "pool" | "cashout"


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    occurred_at: datetime
    source: str
    destination: str
    amount_paise: int


@dataclass(frozen=True)
class Complaint:
    complaint_id: str
    victim_id: str
    state: str
    claimed_paise: int  # victim's total loss, as claimed
    received_at: datetime


@dataclass(frozen=True)
class GroundTruth:
    """How much of each victim's money actually reached the pool."""

    contributions_paise: dict[str, int]
    siphoned_paise: int
    pool_balance_paise: int


@dataclass(frozen=True)
class Scenario:
    seed: int
    accounts: tuple[Account, ...]
    transactions: tuple[Transaction, ...]
    complaints: tuple[Complaint, ...]
    pool_account_id: str
    pool_state: str
    ground_truth: GroundTruth

    @property
    def pool_balance_paise(self) -> int:
        return self.ground_truth.pool_balance_paise

    def claims_in_arrival_order(self) -> list[ClaimInput]:
        """Claims sorted by complaint arrival — the engine's input."""
        ordered = sorted(self.complaints, key=lambda c: c.received_at)
        return [
            ClaimInput(claimant=c.victim_id, disputed_paise=c.claimed_paise)
            for c in ordered
        ]

    def complaints_up_to(self, cutoff: datetime) -> tuple[Complaint, ...]:
        """Complaints received at or before ``cutoff`` — drives the
        late-complaint recompute demo."""
        return tuple(c for c in self.complaints if c.received_at <= cutoff)

    def graph(self) -> DiGraph:
        """Transaction trail as a directed graph for visualisation."""
        g = DiGraph(seed=self.seed)
        for account in self.accounts:
            g.add_node(
                account.account_id,
                layer=account.layer,
                state=account.state,
                bank=account.bank,
                kind=account.kind,
            )
        for tx in self.transactions:
            g.add_edge(
                tx.source,
                tx.destination,
                transaction_id=tx.transaction_id,
                amount_paise=tx.amount_paise,
                occurred_at=tx.occurred_at.isoformat(),
            )
        return g


def generate(
    seed: int = 42,
    *,
    min_victims: int = 3,
    max_victims: int = 7,
) -> Scenario:
    """Generate one deterministic synthetic scenario.

    The same seed always yields the same scenario, so tests, demos and
    screenshots stay stable across runs.
    """
    if not 3 <= min_victims <= max_victims:
        raise ValueError("require 3 <= min_victims <= max_victims")
    rng = Random(seed)
    victim_states = rng.sample(STATES, k=max_victims)
    n_victims = rng.randint(min_victims, max_victims)

    accounts: list[Account] = []
    transactions: list[Transaction] = []
    complaints: list[Complaint] = []
    tx_counter = 0

    def next_tx_id() -> str:
        nonlocal tx_counter
        tx_counter += 1
        return f"TX-{tx_counter:04d}"

    # Pool account: a layer-2 account in a state distinct from most victims.
    pool_state = rng.choice([s for s in STATES if s != victim_states[0]])
    pool = Account(
        account_id="POOL-01",
        layer=2,
        state=pool_state,
        bank=rng.choice(BANKS),
        kind="pool",
    )
    accounts.append(pool)

    clock = BASE_TIME
    contributions: dict[str, int] = {}
    victim_ids: list[str] = []

    for i in range(n_victims):
        state = victim_states[i]
        victim_id = f"VICTIM-{i + 1:02d}"
        victim_ids.append(victim_id)
        accounts.append(
            Account(
                account_id=victim_id,
                layer=0,
                state=state,
                bank=rng.choice(BANKS),
                kind="victim",
            )
        )

        # Layer-1 mule, one per victim, in the victim's own state.
        mule = Account(
            account_id=f"MULE-L1-{i + 1:02d}",
            layer=1,
            state=state,
            bank=rng.choice(BANKS),
            kind="mule",
        )
        accounts.append(mule)

        loss_paise = rng.randint(5_000, 200_000) * 100
        clock += timedelta(minutes=rng.randint(2, 45))
        transactions.append(
            Transaction(next_tx_id(), clock, victim_id, mule.account_id, loss_paise)
        )

        # The mule forwards the proceeds, less a commission of 0-8%.
        commission = (loss_paise * rng.randint(0, 8)) // 100
        forwarded = loss_paise - commission
        clock += timedelta(minutes=rng.randint(10, 180))
        transactions.append(
            Transaction(
                next_tx_id(), clock, mule.account_id, pool.account_id, forwarded
            )
        )
        contributions[victim_id] = forwarded

        # Complaint arrives between 1 and 48 hours after the transfer.
        received_at = clock + timedelta(hours=rng.randint(1, 48))
        complaints.append(
            Complaint(
                complaint_id=f"NCRP-{seed}-{i + 1:04d}",
                victim_id=victim_id,
                state=state,
                claimed_paise=loss_paise,
                received_at=received_at,
            )
        )

    # Late complaint: push one complaint well after the others so that the
    # recompute path has a natural cutoff.
    latest = max(range(len(complaints)), key=lambda i: complaints[i].received_at)
    late = complaints[latest]
    complaints[latest] = Complaint(
        complaint_id=late.complaint_id,
        victim_id=late.victim_id,
        state=late.state,
        claimed_paise=late.claimed_paise,
        received_at=max(c.received_at for c in complaints if c is not late)
        + timedelta(hours=72),
    )

    # Siphon: 20-40% of the pool's credits leave for layer-3 cash-out
    # accounts before the seizure is marked.
    total_credits = sum(contributions.values())
    siphon_paise = (total_credits * rng.randint(20, 40)) // 100

    cashouts: list[Account] = []
    split_count = rng.randint(1, 3)
    remaining = siphon_paise
    for j in range(split_count):
        cashout = Account(
            account_id=f"CASHOUT-L3-{j + 1:02d}",
            layer=3,
            state=rng.choice(STATES),
            bank=rng.choice(BANKS),
            kind="cashout",
        )
        accounts.append(cashout)
        cashouts.append(cashout)
        amount = remaining if j == split_count - 1 else siphon_paise // split_count
        remaining -= amount
        clock += timedelta(minutes=rng.randint(15, 240))
        transactions.append(
            Transaction(
                next_tx_id(), clock, pool.account_id, cashout.account_id, amount
            )
        )

    pool_balance = total_credits - siphon_paise
    if pool_balance <= 0:
        raise ValueError("generated pool has no balance; increase siphon range")

    ground_truth = GroundTruth(
        contributions_paise=contributions,
        siphoned_paise=siphon_paise,
        pool_balance_paise=pool_balance,
    )

    # Deterministic ordering for stable snapshots.
    scenario = Scenario(
        seed=seed,
        accounts=tuple(sorted(accounts, key=lambda a: (a.layer, a.account_id))),
        transactions=tuple(sorted(transactions, key=lambda t: t.occurred_at)),
        complaints=tuple(sorted(complaints, key=lambda c: c.received_at)),
        pool_account_id=pool.account_id,
        pool_state=pool_state,
        ground_truth=ground_truth,
    )
    return scenario

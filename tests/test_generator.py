"""Tests for the synthetic scenario generator."""

from datetime import timedelta

from moneta.generator import generate


def test_same_seed_yields_identical_scenario():
    a = generate(seed=42)
    b = generate(seed=42)
    assert a == b


def test_different_seeds_differ():
    a = generate(seed=1)
    b = generate(seed=2)
    assert a.transactions != b.transactions


def test_pool_ledger_consistency():
    """Credits into the pool minus the siphon must equal the pool balance,
    and ground-truth contributions must reconcile with the ledger."""
    s = generate(seed=7)
    credits = sum(s.ground_truth.contributions_paise.values())
    into_pool = sum(
        tx.amount_paise
        for tx in s.transactions
        if tx.destination == s.pool_account_id
    )
    out_of_pool = sum(
        tx.amount_paise for tx in s.transactions if tx.source == s.pool_account_id
    )
    assert into_pool == credits
    assert out_of_pool == s.ground_truth.siphoned_paise
    assert credits - out_of_pool == s.pool_balance_paise
    assert s.pool_balance_paise > 0
    assert s.ground_truth.siphoned_paise > 0


def test_claims_exceed_pool_balance():
    """Total claimed losses exceed what survived in the pool — the reason
    pro-rata allocation is needed at all."""
    s = generate(seed=7)
    total_claimed = sum(c.claimed_paise for c in s.complaints)
    assert total_claimed > s.pool_balance_paise


def test_multi_state_and_multi_layer():
    s = generate(seed=42)
    victim_states = {c.state for c in s.complaints}
    assert len(victim_states) >= 3  # genuinely cross-jurisdiction
    layers = {a.layer for a in s.accounts}
    assert {0, 1, 2, 3} <= layers
    assert any(a.kind == "pool" for a in s.accounts)
    assert any(a.kind == "cashout" for a in s.accounts)


def test_late_complaint_arrives_last():
    s = generate(seed=42)
    ordered = sorted(s.complaints, key=lambda c: c.received_at)
    gaps = [
        ordered[i + 1].received_at - ordered[i].received_at
        for i in range(len(ordered) - 1)
    ]
    assert max(gaps) >= timedelta(hours=48)  # a natural recompute cutoff exists


def test_complaints_up_to_slices_by_arrival():
    s = generate(seed=42)
    ordered = sorted(s.complaints, key=lambda c: c.received_at)
    cutoff = ordered[-2].received_at
    early = s.complaints_up_to(cutoff)
    assert len(early) == len(ordered) - 1
    assert all(c.received_at <= cutoff for c in early)


def test_graph_covers_all_accounts_and_transactions():
    s = generate(seed=42)
    g = s.graph()
    assert g.number_of_nodes() == len(s.accounts)
    assert g.number_of_edges() == len(s.transactions)
    pool_in = sum(1 for _, dst in g.in_edges(s.pool_account_id))
    assert pool_in >= 3  # several victims' money reaches one pool


def test_victim_loss_greater_than_forwarded_amount():
    """The layer-1 mule keeps a commission, so ground truth differs from the
    claimed loss — the gap between the SOP rule and reality."""
    s = generate(seed=7)
    for c in s.complaints:
        contributed = s.ground_truth.contributions_paise[c.victim_id]
        assert contributed <= c.claimed_paise
    assert any(
        s.ground_truth.contributions_paise[c.victim_id] < c.claimed_paise
        for c in s.complaints
    )

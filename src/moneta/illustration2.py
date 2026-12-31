"""Reference dataset: SOP Annexure V, Illustration 2.

Source: Ministry of Home Affairs, "Standard Operating Procedure (SOP) for
NCRP-CFCFRMS, Custody, Restoration of Money and Grievance Redressal",
2 January 2026, Annexure V, Illustration 2 — "Multiple Complaints reported
against a given mule account, where Attribution is not possible: Pro-rata
restoration". The illustration is also reproduced in the annexure to the
order of the Supreme Court dated 10 September 2026.

Scenario as published: an account receives five continuous credits
(V, W, X, Y, Z), followed by a partial debit of Rs 47,226 and multiple
complaints on NCRP. After the debit, a seizure is marked on the account and
no subsequent debits are observed. The balance available after seizure is
Rs 2,06,543. Complaints are received in the order X, V, Y, Z, W.

All monetary values are integer rupees, as published.
"""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class LedgerEntry:
    """One row of the published account statement."""

    seq: int
    time: str  # HH:MM, as published
    debit: int
    credit: int
    balance: int
    party: str  # complainant initials, or "Seizure"


@dataclass(frozen=True)
class Claim:
    """One row of the published Action Summary."""

    complainant: str
    complaint_date: date
    transaction_date: date
    disputed_amount: int  # victim's total loss claimed
    available_balance: int  # balance remaining when this claim was assessed
    hold: int  # amount put on hold against this complaint
    published_share_paise: int  # pro-rata share as published, exact to the paisa


# Balance available after the seizure that followed the partial debit.
AVAILABLE_BALANCE = 2_06_543

# Ledger rows as published (statement of the suspect account, 15.12.2024).
LEDGER: tuple[LedgerEntry, ...] = (
    LedgerEntry(seq=1, time="12:20", debit=0, credit=85_326, balance=85_326, party="V"),
    LedgerEntry(seq=2, time="12:51", debit=0, credit=38_443, balance=1_23_769, party="W"),
    LedgerEntry(seq=3, time="13:23", debit=0, credit=50_000, balance=1_73_769, party="X"),
    LedgerEntry(seq=4, time="13:55", debit=0, credit=50_000, balance=2_23_769, party="Y"),
    LedgerEntry(seq=5, time="14:30", debit=0, credit=30_000, balance=2_53_769, party="Z"),
    LedgerEntry(seq=6, time="15:06", debit=47_226, credit=0, balance=2_06_543, party="Seizure"),
)

# Action Summary as published. Note that `published_share` is the pro-rata
# share of the available balance across all five claims; for Z this exceeds
# the amount held against Z's complaint, and for W it is non-zero despite a
# zero hold. See docs/sop-notes.md for the open question this raises.
CLAIMS: tuple[Claim, ...] = (
    Claim(
        complainant="X",
        complaint_date=date(2024, 12, 16),
        transaction_date=date(2024, 12, 15),
        disputed_amount=50_000,
        available_balance=2_06_543,
        hold=50_000,
        published_share_paise=4_069_508,
    ),
    Claim(
        complainant="V",
        complaint_date=date(2024, 12, 16),
        transaction_date=date(2024, 12, 15),
        disputed_amount=85_326,
        available_balance=1_56_543,
        hold=85_326,
        published_share_paise=6_944_697,
    ),
    Claim(
        complainant="Y",
        complaint_date=date(2024, 12, 17),
        transaction_date=date(2024, 12, 15),
        disputed_amount=50_000,
        available_balance=71_217,
        hold=50_000,
        published_share_paise=4_069_508,
    ),
    Claim(
        complainant="Z",
        complaint_date=date(2024, 12, 17),
        transaction_date=date(2024, 12, 15),
        disputed_amount=30_000,
        available_balance=21_217,
        hold=21_217,
        published_share_paise=2_441_705,
    ),
    Claim(
        complainant="W",
        complaint_date=date(2024, 12, 17),
        transaction_date=date(2024, 12, 15),
        disputed_amount=38_443,
        available_balance=0,
        hold=0,
        published_share_paise=3_128_882,
    ),
)

# Published pro-rata shares in paise, exact to the paisa as printed in the
# SOP (Action Summary, Illustration 2).
PUBLISHED_SHARES_PAISE: dict[str, int] = {
    c.complainant: c.published_share_paise for c in CLAIMS
}

TOTAL_DISPUTED = sum(c.disputed_amount for c in CLAIMS)  # 2,53,769
TOTAL_PUBLISHED_SHARES_PAISE = sum(PUBLISHED_SHARES_PAISE.values())  # 2,06,54,300

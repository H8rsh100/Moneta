# SOP notes: verification record

Source document: Ministry of Home Affairs, *Standard Operating Procedure
(SOP) for NCRP-CFCFRMS, Custody, Restoration of Money and Grievance
Redressal*, approved 2 January 2026, 98 pages
(`cdnbbsr.s3waas.gov.in`, document `2026061955.pdf`; identical text appears
in court-issued copies, including the annexure to the Supreme Court order
of 10 September 2026).

All items below were verified against the primary document during
ideation. Verification status is marked for each.

## Verified facts

| # | Fact | Location | Status |
|---|------|----------|--------|
| 1 | CFCFRMS prevented ₹7,647 crore of the reported ₹52,969 crore from reaching cybercriminals, April 2021 to November 2025; only ₹167 crore, about **2.18%**, had been restored | Paragraph 2, page 9 | Verified |
| 2 | **Process 2** governs interim custody where there are multiple victims, including "multiple holds marked in the suspect bank account in multiple complaints by **LEAs of various States/UTs**" | Pages 45 to 49 | Verified |
| 3 | The IO analyses transactions, timestamps and the CFCFRMS money trail, ascribes the amount under paragraph 5(xiii), and records the conclusion **in MRM with reasons** | Process 2(d) | Verified |
| 4 | Competing IOs "would be expected to **agree or disagree** with the conclusions so offered **with due justifications**"; all efforts to be made to reach consensus on each victim's share | Process 2(e) | Verified |
| 5 | **No deadline applies to the consensus step.** The 7-calendar-day limit covers the notice to the account holder; the 15-calendar-day limit covers the bank's remittance. Consensus proceeds on "all efforts… to arrive at a consensus" | Process 2(a), (f) vs (e) | Verified |
| 6 | Attribution rule: direct attribution where reasonably possible; equitable/**pro-rata** distribution where commingled | Paragraph 5(xiii); Annexure V | Verified |
| 7 | **Annexure V, Illustration 2** published figures (pool ₹2,06,543; claims X ₹50,000, V ₹85,326, Y ₹50,000, Z ₹30,000, W ₹38,443): shares **₹40,695.08 / ₹69,446.97 / ₹40,695.08 / ₹24,417.05 / ₹31,288.82**, summing to ₹2,06,543.00 | Annexure V, pp. ~93 to 97 | Verified; reproduced exactly by `tests/test_illustration2.py` |
| 8 | The Illustration 2 hold column follows complaint-order (FIFO) consumption: X ₹50,000, V ₹85,326, Y ₹50,000, Z ₹21,217, W ₹0 | Annexure V | Verified; reproduced by the engine |
| 9 | Money Restoration Module and Grievance Redressal Module functional since April 2026 | Lok Sabha answers, 28 Jul 2026 & 28 Dec 2026 | Verified (secondary: Parliament answers) |

## Open question: per-complaint hold cap

Illustration 2's published shares **ignore the per-complaint hold amounts**:

| Complainant | Disputed | Held against complaint | Published share |
|---|---|---|---|
| Z | ₹30,000 | ₹21,217 | **₹24,417.05** (exceeds hold) |
| W | ₹38,443 | ₹0 | **₹31,288.82** (zero hold, yet paid) |

The entire available balance is pro-rated across *claims*, not capped at
*holds*. Is this intentional (pro-rata overrides holds) or is the example
imprecise?

**Status: unanswered, pending mentor/IO clarification.**
The engine ships both behaviours: `cap_at_hold=False` (default, matches the
published example) and `cap_at_hold=True` (caps each share at its hold and
reports any residual as unallocated rather than redistributing it).

## Mentor questions (issued, awaiting reply)

1. When one mule account has claims from victims in multiple states, how do
   IOs work out shares and reach consensus today? Does MRM calculate
   anything, and how long does it usually take?
2. In Annexure V, Illustration 2, Z receives ₹24,417.05 though only
   ₹21,217 was held on Z's complaint, and W receives ₹31,288.82 with
   nothing held. Is pro-rata across all claims correct, or should shares be
   capped at each complaint's hold?

Question 1 determines whether the sign-off module is a product or a
placeholder; question 2 determines the default of `cap_at_hold`. The
generator, engine and recompute modules are unaffected by either answer.

## Scope boundaries

- **In scope:** the analysis step of Process 2 only.
- **Out of scope:** Process 1 (single victim) and the court routes
  (Processes 3 to 5). Moneta supports the IO's analysis; it does not replace
  any legal decision.
- **Data:** synthetic only. No real complaint, account or victim data is
  used or accepted by this repository.

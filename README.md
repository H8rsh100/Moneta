# Moneta

> *Suum cuique* — to each what is theirs.

**Moneta** is an attribution and consensus analysis tool supporting the
restoration of defrauded funds to victims in multi-victim, multi-jurisdiction
cyber-fraud cases under the NCRP-CFCFRMS Standard Operating Procedure
(MHA, 2 January 2026), specifically the analysis step of **Process 2**
(interim custody where there are multiple victims).

## Problem

The SOP requires investigating officers (IOs) across States/UTs holding
competing claims on a single suspect account to agree on each victim's share
before any money can be released. The SOP sets time limits for the notice
(7 calendar days) and for the bank's remittance (15 calendar days), but the
consensus step itself carries no deadline — it proceeds on "all efforts … to
arrive at a consensus."

The scale of the gap is recorded in the SOP itself (paragraph 2): between
April 2021 and November 2025, CFCFRMS prevented ₹7,647 crore of the reported
₹52,969 crore from reaching cybercriminals, of which only ₹167 crore — about
2.18% — had been restored.

## What Moneta does

1. **Ingests a transaction trail** — a multi-layer, multi-state graph of
   credits, debits, holds and complaints.
2. **Attributes each held amount**, labelling it in the SOP's own vocabulary
   as *reasonably attributed* to a single victim or *commingled → pro-rata*,
   with an explicit reason string. The mixing assumption used is displayed on
   every result and is configurable.
3. **Suggests — the IO decides.** No output is presented as a bare number;
   every figure carries its label, reason and assumption footer.
4. **Records sign-off** — each IO agrees or disagrees with a written
   justification, mirroring SOP paragraph 11, Process 2(e).
5. **Recomputes on late complaints** — when a new complaint lands against an
   already-allocated pool, Moneta shows exactly which shares changed, by how
   much, and why.

## Scope and guardrails

- **Scope:** the analysis step of Process 2 only. Process 1 (single victim)
  and the court routes (Processes 3–5) are untouched. Moneta supports the
  IO's analysis; it does not replace the legal decision.
- **Data:** synthetic data only. No real complaint, account or victim data is
  used or accepted by this repository.
- **Validation:** the attribution engine is validated against the worked
  example published in the SOP's Annexure V (Illustration 2), reproducing its
  figures exactly.

## Repository layout

```
docs/            Project record: ideation log, SOP notes
src/moneta/      Core package — dataset, generator, attribution, recompute
app/             Streamlit application
  streamlit_app.py   Page shell: sidebar controls and view dispatch
  theme.py           Design tokens (colour, type, spacing) + WCAG helpers
  styles.py          Token-driven stylesheet, including accessibility rules
  components.py      Shared components: state chips, result cards, footers
  views/             One module per tab (overview, trail, attribution, …)
  graph_view.py      Layered money-trail graph
  allocation_chart.py / delta_chart.py   Result charts
tests/           Pytest suite, including the Annexure V reproduction test
```

## Interface

The interface is built for a formal, government-facing audience:

- **SOP vocabulary first.** The three attribution states — reasonably
  attributed, commingled → pro-rata, disputed — are defined in a legend on
  the overview and carried as colour-coded chips beside every figure.
- **No bare numbers.** Shares appear in result cards with their label,
  reason string and claim figures; chart axes carry no standalone amounts.
- **One palette, one stylesheet.** All colour, typography and spacing come
  from `app/theme.py`; `tests/test_theme.py` validates every foreground/
  background pair against WCAG AA contrast.
- **Accessibility.** Visible keyboard focus, reduced-motion support and
  forced-colours (high-contrast) borders are declared in `app/styles.py`
  and covered by `tests/test_styles.py`.

## Development

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
pytest
streamlit run app/streamlit_app.py
```

## Status

Phase 1 — core engine and validation suite: complete.
Phase 2 — interface pass (design tokens, state components, trail graph,
result charts, accessibility): in progress.

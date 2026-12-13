# Ghassan Malkawi | PV DecisionLab — research software companion

**Software companion for Exact Decision Certificates and Targeted Recovery for Photovoltaic Performance Review under Missing Data.** This is a code-only and synthetic-example distribution; not a journal publication or a release of the private manuscript or source-derived results. The contribution is collaborative; the folder name identifies the requested entry point, not sole authorship. The existing repository history and R75 application are preserved.

## Start here

[Download the standalone HTML application](index.html) (use GitHub’s raw/download control, then open the saved file). [Performance example](PV_Example.xlsx) · [Recovery example](PV_Recovery_Example.xlsx) · [One-bit example](PV_Query_Example.xlsx) · [Blank template](PV_Blank_Template.xlsx).

- Download `index.html` and open it directly in a modern browser. The English-only standalone interface contains three synthetic examples, blank and example CSV/Excel templates, all-system review, exact and bounded-error recovery planning for up to two evaluation totals (R85/R86), one-bit reference queries and one-sided bound previews (R100), cumulative-counter enclosure, evidence-record replay and report export. No remote scripts or libraries are required. All computation stays local. Do not treat a synthetic reading as observed evidence.
- Python 3.10+ (standard library): `python test_public.py`; `python test_scalar.py --out scalar_synthetic_qa.json`; `python check_math.py`; `python check_reciprocal.py`.
- `python budget_plan.py synthetic_batch.json 2` runs the exact-total planner. `python uncertain_plan.py synthetic_batch.json 1 2 > synthetic_plan.json` runs bounded-error planning at a hypothetical normalized radius of 1 kWh/kWp; `python verify_uncertain.py synthetic_plan.json` checks the returned record. The JSON verifier validates internal mathematical consistency, not source truth or authentication. For these archived engines both thresholds are fixed to 19/20. The scalar kernel handles a single unknown reference total and known evaluation yields; use `scalar_query.Model` and `choose` (see the synthetic test). The independent sign feasibility implementation is intended for small synthetic cases.

## Code and research mapping

| Files | Contribution |
|---|---|
| the existing R75 `dual.py` and `r66_sweep.py` | Existing exact two-period certificate and maximum-event sweep (R75 directory in this repository) |
| `counter_bounds.py` | Generic adapter of the conditional counter enclosure and interval intersection; requires separately supported input bounds |
| `verify_certificate.py`, `verify_batch.py`, `legacy_oracle.py`, `plan.py`, `verify_plan.py` | Exact certificate, batch and one-total verification/planning |
| `compare.py`, `test_replay.py`, `synthetic_after.json` | R83 exact before/after record replay and R84 independent plan verification (synthetic-only regression) |
| `budget_plan.py`, `budget.js`, `index.html`, `verify_budget.py` | R85 exact nonadaptive budget up to two evaluation totals; the HTML companion also integrates R86 and R100 |
| `uncertain_plan.py`, `verify_uncertain.py` | R86 bounded-reading-error arrangement; guaranteed/possible counts and identity sets |
| `sign_feasibility.py` | R89 independent strict/weak linear-feasibility oracle; private archived replay driver omitted |
| `scalar_query.py`, `test_scalar.py` | R100 scalar events, one-sided domains, maximin binary question and independent synthetic test; restricted empirical replay excluded |
| `check_math.py`, `check_reciprocal.py`, `test_public.py` | R106 exact rational synthetic regression and public-package integration checks |

All guarantees depend on the admitted Cartesian set containing the true nonnegative comparable yields. Thresholds are research settings, not equipment-fault definitions. Recovery counts are not field savings. A guaranteed count need not identify which review resolves. A guaranteed identity need not have the same direction for every possible response. Resource limits return HOLD rather than a partial optimum. No prospective field performance or meter calibration is established.

## Reuse and availability

Original code is distributed within the repository's existing MIT code licence (see repository root for the existing code license). The original code files were recovered from archived research implementations. `scalar_query.py` and `sign_feasibility.py` are code-only extractions with the private replay drivers omitted; `test_scalar.py` changes only the import target. `counter_bounds.py` and `test_public.py` are new packaging adapters/checks. `index.html` is an English-only synthetic-example adaptation of the R85 standalone file with exact rational JavaScript implementations of the R86 bounded-error planner and R100 scalar-query kernel, cumulative-counter enclosure, and in-app XLSX/CSV import and download. The original certificate schema identifiers are retained. Browser review remains limited to 2–14 systems and fixed 95% thresholds; resource caps may produce HOLD. No raw or derived third-party data, private test fixtures, manuscript PDFs, source-holder correspondence or access links to private archives are included. The source-access register in `release/r75-public-companion/SOURCE_ACCESS.md` remains in force. Full empirical replays and source-derived results require independently authorized local data and applicable permissions. No publication approval or wider data licence is implied.

## Browser QA

`BROWSER_QA.json` records the executed offline Chromium tests of the standalone document, workbook import and download, bounded-error planner parity, scalar-query parity, and mobile layout. The test environment blocked file:// navigation by administrator policy, so the document was injected directly into an offline browser page; local double-click launch was not independently exercised in that environment. No external requests or JavaScript errors occurred in the passing run. The synthetic Python regressions remain separate from scientific field validation.

Use `index.html` directly. Example workbooks contain synthetic teaching inputs, not source measurements.

## Additional reproducibility links

- [R75 exact event sweep and certificate code](../r75/) (general research implementation).
- [R76A PVGIS sensitivity research branch](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/tree/1882c53123bf345288b3b684c5bc731f527471b7/research/r76-pvgis) (previously released modeled study, not field observations).
- Run `python test_replay.py` to exercise the recovered R83 and R84 verifiers on synthetic examples. Verify a downloaded legacy comparison with `python compare.py comparison.json` and a downloaded one-total legacy plan with `python verify_plan.py plan.json`. These files are in this directory (not the legacy `source/` location).

The R108-EP1 editorial candidate remains private. Empirical replays, restricted source-derived results, author declarations and correspondence are not included.

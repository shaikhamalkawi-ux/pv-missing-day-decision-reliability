# Ghassan Malkawi | PV DecisionLab — research software companion

**Software companion for Exact Decision Certificates and Targeted Recovery for Photovoltaic Performance Review under Missing Data.** This is a code-only and synthetic-example distribution; not a journal publication or a release of the private manuscript or source-derived results. The contribution is collaborative; the folder name identifies the requested entry point, not sole authorship. The existing repository history and R75 application are preserved.

## Start here

- Download `index.html` and open it directly in a modern browser. The R85-derived interface contains only synthetic examples, blank/synthetic CSV and Excel templates, all-system review, exact one- and two-total planning, evidence-record replay and report export. It does not implement the bounded-error R86 planner in the browser. All computation stays local. Do not treat a synthetic reading as observed evidence.
- Python 3.10+ (standard library): `python test_public.py`; `python test_scalar.py --out scalar_synthetic_qa.json`; `python check_math.py`; `python check_reciprocal.py`.
- `python budget_plan.py synthetic_batch.json 2` runs the exact-total planner. `python uncertain_plan.py synthetic_batch.json 1 2 > synthetic_plan.json` runs bounded-error planning at a hypothetical normalized radius of 1 kWh/kWp; `python verify_uncertain.py synthetic_plan.json` checks the returned record. The JSON verifier validates internal mathematical consistency, not source truth or authentication. For these archived engines both thresholds are fixed to 19/20. The scalar kernel handles a single unknown reference total and known evaluation yields; use `scalar_query.Model` and `choose` (see the synthetic test). The independent sign feasibility implementation is intended for small synthetic cases.

## Code and research mapping

| Files | Contribution |
|---|---|
| `../r75/dual.py` and `../r75/r66_sweep.py` | Existing exact two-period certificate and maximum-event sweep (R75 directory in this repository) |
| `counter_bounds.py` | Generic adapter of the conditional counter enclosure and interval intersection; requires separately supported input bounds |
| `verify_certificate.py`, `verify_batch.py`, `legacy_oracle.py`, `plan.py` | Exact certificate, batch and one-total verification/planning |
| `budget_plan.py`, `budget.js`, `index.html`, `verify_budget.py` | R85 exact nonadaptive budget up to two evaluation totals |
| `uncertain_plan.py`, `verify_uncertain.py` | R86 bounded-reading-error arrangement; guaranteed/possible counts and identity sets |
| `sign_feasibility.py` | R89 independent strict/weak linear-feasibility oracle; private archived replay driver omitted |
| `scalar_query.py`, `test_scalar.py` | R100 scalar events, one-sided domains, maximin binary question and independent synthetic test; restricted empirical replay excluded |
| `check_math.py`, `check_reciprocal.py`, `test_public.py` | R106 exact rational synthetic regression and public-package integration checks |

All guarantees depend on the admitted Cartesian set containing the true nonnegative comparable yields. Thresholds are research settings, not equipment-fault definitions. Recovery counts are not field savings. A guaranteed count need not identify which review resolves. A guaranteed identity need not have the same direction for every possible response. Resource limits return HOLD rather than a partial optimum. No prospective field performance or meter calibration is established.

## Reuse and availability

Original code is distributed within the repository's existing MIT code licence (`../../LICENSE_CODE_MIT.txt`; see repository root). The original code files were recovered from archived research implementations. `scalar_query.py` and `sign_feasibility.py` are code-only extractions with the private replay drivers omitted; `test_scalar.py` changes only the import target. `counter_bounds.py` and `test_public.py` are new packaging adapters/checks. `index.html` is a synthetic-only adaptation of the R85 standalone file: the embedded recorded case and recorded-case downloads were removed, and the engine's schema identifiers retained. No raw or derived third-party data, private test fixtures, manuscript PDFs, source-holder correspondence or access links to private archives are included. The source-access register in `release/r75-public-companion/SOURCE_ACCESS.md` remains in force. Full empirical replays and source-derived results require independently authorized local data and applicable permissions. No publication approval or wider data licence is implied.

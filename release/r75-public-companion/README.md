# R75 public research companion

**Decision-Driven Photovoltaic Monitoring under Missing Data: Exact Performance-Review Certificates and Targeted Recovery**

Research companion for an author-review manuscript, not a journal publication or an accepted article. No DOI or publisher acceptance is asserted.

## Try the application (free, browser-based)

[Open PV DecisionLab](https://shaikhamalkawi-ux.github.io/pv-missing-day-decision-reliability/). The deployed, previously verified R66 interface supports daily CSV filling, a two-month example, decision reports, and an advanced precision calculator. It uses measured/estimated provenance. Click **Load two-month example**, then **Fill & analyze**. Read the exact decision certificate separately from the estimated shortlist. Select the Arabic interface if preferred. The built-in example is synthetic, and uses incomplete reference records and a complete evaluation month. It is not a real outage. The browser demonstration is not the entire R75 experimental pipeline; the exact Python engine below supports intervals in both periods. [Tested application source](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/tree/25f68972b265314803b0a8961734ba6a52821e75). [Repository](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability).

## Run exact certificates locally (Python 3)

From the repository root:

```sh
python code/r75/demo.py
python code/r75/dual.py --out synthetic_qa.json
```

No dependencies outside the Python standard library for these two commands. The example uses a synthetic interval CSV, with a blank upper endpoint meaning positive infinity. Exact rational comparisons avoid floating-point equality ambiguities. The reference threshold and evaluation threshold are both 19/20. The four-array example in the manuscript yields an exact index envelope for C of [80, 1600/17] percent, strictly below 95%, without estimating D's missing total. The D decision is HOLD because a feasible reference can be empty after excluding D. The engine returns UNRESOLVED for an ambiguous binary flag and HOLD for a possible invalid reference. Conditional invariance does not imply instrument calibration, fault diagnosis, or future predictive validity.

- [`dual.py`](../../code/r75/dual.py): exact two-period certificate, exhaustive independent subset/pivot solver and seeded rational verification.
- [`r66_sweep.py`](../../code/r75/r66_sweep.py): exact maximum-event sweep.
- [`synthetic_intervals.csv`](../../code/r75/synthetic_intervals.csv): generated example; no source monitoring records.
- [`synthetic_qa.json`](../../code/r75/synthetic_qa.json): actual 1,200-case verification output.
- [`atamos_replay_public.py`](../../code/r75/atamos_replay_public.py): original matched-budget arithmetic with portable source intake. This adapter is conditional on authorized local access to the exact source members; it does not redistribute observations.

## Conditional ATAMOS replay

Obtain the official ATAMOS archive directly from https://doi.org/10.5281/zenodo.18317131 under the source holder's applicable terms. Extract the archive preserving the original paths and bytes; the directory passed to `--inputs` must contain `ATAMOS/`. The original archive's previously checked publisher MD5 is `5043ebe8a042c847287656001344cb3c`; member SHA-256 locks are provided. The adapter accepts the original extracted members, not the private split archives. The previous private comparison against the locked P2 table is omitted from this public adapter; internal validation compared the four reproduced output tables byte-for-byte to the locked P3 outputs. Independent solver and admissible-point-agreement checks remain in the script.

```sh
python -m pip install -r code/r75/requirements-atamos.txt
python code/r75/atamos_replay_public.py --inputs /path/to/extracted-source --out atamos_output
```

Do not treat this recorded-power-index experiment as a physical energy validation: the source labels are five minutes apart, while electrical metadata declare 15 minutes. No physical timebase, complete natural-outage truth, or universal recovery advantage is established. Read [source access and reuse boundaries](SOURCE_ACCESS.md) before accessing or redistributing source data. No private row-level or derived result tables are included in this new release. Earlier public snapshots remain accessible for provenance; their results and their scope are distinct from R75. Full source-linked R75 evidence and author-review manuscript remain under controlled access pending permission and author approval. The supplement retains the detailed proofs and empirical evidence for review; this companion is not a substitute for them.

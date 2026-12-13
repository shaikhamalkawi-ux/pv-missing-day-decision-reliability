## Updated research software — Ghassan Malkawi

**[Ghassan_Malkawi: PV DecisionLab software companion](code/Ghassan_Malkawi/README.md)** — the current English-only standalone HTML and Python research companion aligned with the R108-EP1 mathematical model. Download [index.html](code/Ghassan_Malkawi/index.html) via GitHub's raw/download control, then open the file locally. [Excel example](code/Ghassan_Malkawi/PV_Example.xlsx) · [Recovery example](code/Ghassan_Malkawi/PV_Recovery_Example.xlsx) · [One-bit example](code/Ghassan_Malkawi/PV_Query_Example.xlsx) · [Blank template](code/Ghassan_Malkawi/PV_Blank_Template.xlsx).

The companion includes exact certificates, before/after replay, one- and two-total planning, bounded measurement-error planning, cumulative-counter enclosure, one-sided evidence and scalar maximin queries, independent verification and synthetic regressions. [R76A modeled sensitivity branch](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/tree/1882c53123bf345288b3b684c5bc731f527471b7/research/r76-pvgis) is retained separately. Code and synthetic examples only; the private manuscript, empirical data and source-access restrictions are unchanged.

# PV DecisionLab — decision-driven photovoltaic monitoring

## R75 interactive decision dashboard (historical interface, preserved)

**[Open PV DecisionLab dashboard](https://shaikhamalkawi-ux.github.io/pv-missing-day-decision-reliability/two-period.html)** — bilingual browser-only interval review, automatic synthetic example, exact decision-status summary, performance-index envelopes, review-threshold sensitivity, before/after evidence illustration, CSV import, JSON/CSV export, and printable PDF report. [Dashboard code, synthetic examples and verification](release/r75-dashboard/README.md). The original exact arithmetic engine is unchanged; Python remains the scientific reproduction implementation. The [daily CSV workspace](https://shaikhamalkawi-ux.github.io/pv-missing-day-decision-reliability/) remains available. The sample is synthetic, not a field trial.


**Historical R75 research companion (author review, not journal acceptance).**

Research title: *Decision-Driven Photovoltaic Monitoring under Missing Data: Exact Performance-Review Certificates and Targeted Recovery*.

- **[Open PV DecisionLab — free browser application](https://shaikhamalkawi-ux.github.io/pv-missing-day-decision-reliability/)**. Select **Load two-month example**, then **Fill & analyze**. The application has Arabic/English modes, synthetic CSV inputs and downloadable decision reports.
- **[R75 public research companion: code, quick start and data-access register](release/r75-public-companion/README.md)**. Exact two-period Python certificate, scalable event sweep, synthetic test CSV and ATAMOS portable replay code. The full private author-review data and evidence package is not mirrored.
- [Public application source at the verified deployment commit](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/tree/25f68972b265314803b0a8961734ba6a52821e75).
- [Data access and permissions](release/r75-public-companion/SOURCE_ACCESS.md). Raw third-party records remain with source holders.

The certificate establishes invariance only under the declared admissible completion model. The public browser demonstration is not the full R75 empirical pipeline, a validated fault detector, or a commercial deployment. The current manuscript remains under author review.

---

## New: both-period interval certificate in HTML

**[Open the R75 two-period example](https://shaikhamalkawi-ux.github.io/pv-missing-day-decision-reliability/two-period.html)** — browser-only exact certificate when both months are incomplete. [Code, synthetic example and local verification](release/r75-html-two-period/README.md). Python remains the scientific reproduction and test implementation. The existing daily CSV application is unchanged except for a navigation link.

## Historical releases (preserved for provenance)

The following historical repository notes describe R69R1, R67, R55 and R25, not the current R75 manuscript.


## PV DecisionLab — current research companion

**[R69R1 exact margin evidence — verified witness-level replay](release/r69r1-margin-evidence/README.md)**. The current manuscript is under author review; this release restores reproducibility of the existing MORE-EU membership result, without changing the application or the locked downstream results.

**[R67 research companion — code, derived results and verification](release/r67-research-companion/README.md)**. The manuscript remains under author review; the locked R66 scientific results are unchanged.

**[Open PV DecisionLab directly in your browser](https://shaikhamalkawi-ux.github.io/pv-missing-day-decision-reliability/)** — free, no login or installation. The validated R66 research companion includes CSV filling, measured/estimated provenance, exact two-period decision certificates, a retrieval-priority heuristic and a linked advanced precision calculator. The reference-selection protocol is conditional, not a fault diagnosis. The current manuscript is undergoing author review; no journal acceptance or archival DOI is asserted.

- [Immutable tested application source](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/tree/25f68972b265314803b0a8961734ba6a52821e75)
- [Source-pinned R66 comparison code](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/blob/515b86ab7ddbe14cb857b9ee5fda318fe13ea14d/experimental/r66_recovery_benchmark.py)
- [MORE-EU replay](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46182399393) · [NIST replay](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46182402981) · [EURAC replay](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46182724421)
- [Application arithmetic and provenance verification](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46182921487) · [Public deployment verification](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46183131840)

The manuscript PDF archived below is a **historical R55-EP2 author-review snapshot**, not the current R66/R67 decision-certificate paper. Earlier files remain unchanged for provenance. The revised manuscript and companion evidence are supplied to the authors for approval.


This is the public repository supporting the author-review manuscript **When Missing Monitoring Days Change Photovoltaic Screening Shortlists: A Four-Source Retrospective Audit** (22 November 2026). It studies whether a declared near-best-yield comparison shortlist changes when common consecutive days are removed from qualified complete monitoring months. The tested retrospective shortlist is **not** a fault detector, maintenance queue, operational alarm or guarantee about actual missing-data periods.

## Historical manuscript, figures and data-access guide

**[Historical author-review snapshot: R55-EP2](release/2026-11-22-r55-ep2/README_RELEASE.md)**

- [Main manuscript (PDF)](release/2026-11-22-r55-ep2/paper/main.pdf)
- [Supplementary Material (PDF)](release/2026-11-22-r55-ep2/paper/supplement.pdf)
- [Main followed by Supplementary Material (PDF)](release/2026-11-22-r55-ep2/paper/main_then_supplement.pdf)
- [LaTeX source and approved vector figures](release/2026-11-22-r55-ep2/paper/main.tex)
- [Published aggregate results only](release/2026-11-22-r55-ep2/data/locked_published_summary.csv)
- [Original-data access register](release/2026-11-22-r55-ep2/data/source_access_register.csv)
- [Runnable complete-month shortlist script and synthetic tests](release/2026-11-22-r55-ep2/code/)
- [Integrity verifier and manifest](release/2026-11-22-r55-ep2/verify_snapshot.py)

The archived R55-EP2 manuscript uses four non-pooled sources: PROPRE.MA, EURAC, MORE-EU and a retrospective HKUST Library subset. The separate conditional NREL PVDAQ test evaluates a frozen review cutoff on another site. The manuscript and its supplement explain the scope and limitations; source-specific records are not exchangeable.

## Scientific snapshots and historical branches

The older root `paper/`, `code/`, `results/` and `figures/` retain the **original three-source R25 public reproduction**, not the archived four-source R55-EP2 author-review paper. They remain in place for scientific provenance. Additional public source-pinned investigations were published on historical branches, including:

- [`r42-moreeu-candidate-count-rateonly-audit`](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/tree/r42-moreeu-candidate-count-rateonly-audit)
- [`r43-moreeu-retained-margin-timeholdout`](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/tree/r43-moreeu-retained-margin-timeholdout)
- [`r44-pvdaq2107-external-source-eligibility`](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/tree/r44-pvdaq2107-external-source-eligibility)

These source-specific branches are *not* identical to a single end-to-end raw-data replay of the archived four-source paper. The old R25 root workflow continues to reproduce its own locked results.

## Public reproduction and data restrictions

Run the limited standalone reader on already source-qualified, complete daily normalized-yield data:

```bash
python release/2026-11-22-r55-ep2/code/test_pv_shortlist_retrospective_audit.py
python release/2026-11-22-r55-ep2/verify_snapshot.py
```

The original raw source files are **not redistributed** in this repository: restricted PROPRE.MA donor records require authorization; the public source archives for EURAC, MORE-EU, HKUST and NREL PVDAQ must be obtained directly from their respective providers and used under the providers' terms. See [DATA_AVAILABILITY.md](DATA_AVAILABILITY.md) and Supplementary Section S7. Original derived summary counts are not probabilities of field outages.

## Publication and citation status

This is a reproducibility and author-review repository, not an accepted journal publication. Bibliographic author metadata, permissions, licences for any wider redistribution and DOI have not been finalized. See [citation guidance](CITATION_TEMPLATE.md) before citing. Code licences are project-specific, with existing original analysis code under MIT; third-party source data retain their original terms.

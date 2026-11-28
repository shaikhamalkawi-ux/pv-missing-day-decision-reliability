# PV DecisionLab — R67 research companion

The current manuscript is under author review. R67 is a presentation and verification closure of the locked R66 science, not a new experiment or journal publication. The author-review manuscript and any approved archival DOI are separate release gates.

**[Open the free application directly](https://shaikhamalkawi-ux.github.io/pv-missing-day-decision-reliability/)** (no login or installation). The deployed version was verified against the immutable source at commit `25f68972b265314803b0a8961734ba6a52821e75` using a real Chrome browser, including example download, provenance-preserving reimport, certificate, language/mobile UI and precision.

## Reproducible files

- [Exact maximum-event sweep and independent rational enumeration audit](code/r66_sweep.py) — Python standard library only. Run `python code/r66_sweep.py` from this directory. The 1,600 synthetic cases are software/math verification, not field observations.
- [Derived recovery status counts](results/recovery_status_summary.csv) — 272 rows, 17 source-specific experiments, two review thresholds and eight policy states (including no recovery). Each row reconciles BELOW + NOT BELOW + UNRESOLVED + HOLD with the opportunity denominator. Random closure rows are expectations, hence may be fractional. The hindsight best-closure row uses hidden values and is not executable prospectively. No original third-party records are redistributed.
- [Frozen matched-budget benchmark](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/blob/515b86ab7ddbe14cb857b9ee5fda318fe13ea14d/experimental/r66_recovery_benchmark.py)
- [Frozen exact reference enumeration](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/blob/ac3f3500479e23c7300f65828eabbc3db38770b5/experimental/r65_exact_reference_envelope.py)
- [Frozen underlying reference audit](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/blob/9c3927d69689ed5d1ca7b83d401f7c09daf44340/experimental/r64b_nonempty_reference_certificate.py)
- [Frozen application source](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/tree/25f68972b265314803b0a8961734ba6a52821e75)

## Source-locked workflow evidence

- [MORE-EU](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46182399393)
- [NIST](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46182402981)
- [EURAC](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46182724421)
- [NIST conditional rated-cap scenario](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46182965017)
- [Application exact arithmetic](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46182921487)
- [Fresh public browser verification](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46190261552)

Workflow definitions are source-pinned at [MORE-EU](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/blob/390ccacd73d11ec6733bc4a1fd3b5a14f760a364/.github/workflows/r66-moreeu-recovery-benchmark.yml), [NIST](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/blob/180d0f17ad971c623b142cd1042c483c5312d1b1/.github/workflows/r66-nist-recovery-benchmark.yml), and [EURAC](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/blob/4f271ae7906ef10afded9b0eef6ea594c39bfefe/.github/workflows/r66-eurac-transfer-gate.yml). Raw records are obtained from the source providers under their terms. Workflow artifacts may expire; the derived summary CSV is committed to this directory.

## Interpretation

Certificates are exact for the declared independent nonnegative interval model and qualified inputs. A possible empty or zero peer denominator is HOLD. The two-month comparisons are retrospective artificial-mask replays with overlapping observations, not independent fault events or actual outage recoveries. The acquisition heuristic targets total flag resolution, not necessarily BELOW-only coverage or minimum operational cost. No universal recovery optimum or field safety guarantee is asserted. R55-EP2 and earlier public snapshots are historical and preserved.

The original code and new derived aggregate CSV are supplied for research review within the existing repository; final manuscript/DOI/licensing and author approval are pending.

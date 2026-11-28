# R64 / R64B — Downstream engineering decision reliability
Research only; R63 manuscript and public application unchanged. 2026-11-28.

## Question and design
Select a near-best reference cohort from one complete or artificially masked month (95% of maximum normalized yield), then evaluate each array's relative yield in the next complete calendar month. Exclude the focus array from its own peer reference. Compare on identical next-month recorded values. Require a nonempty reference and a positive denominator. The relative review flags (<95% and <90% of peer mean) are illustrative, not fault labels or maintenance authorizations. The complete prior-month reference is a protocol comparator, not a physically optimal or healthy reference. Chronologically adjacent previously inspected test months only; do not pool sites. R64B is a refinement motivated by the R64 results, not an independent confirmatory trial.

## Original-source results
MORE-EU: 18 month pairs, 252 focus-month comparisons. Full prior-month near-best mean exceeds all-peer mean in 191, equals it in 60, is lower in 1 (mean relative reference ratio 258.2787074077225/252 = 1.0249155056). There are 197 prior and 195 subsequent near-best memberships, 180 in both. At 95% review threshold, 11/252 focus-month flags differ between the two reference protocols; 4/252 at 90%.

| MORE-EU prior-month mask | Masks | Changed lists | Both references available | Index changes >1 pp | Index changes >5 pp | Max absolute change (pp) | Flag95 changes | Flag90 changes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Common retained | 515 | 129 | 7210 | 85 | 52 | 10.28885452798653 | 2 | 0 |
| Single zero-fill | 7210 | 5632 | 100940 | 1007 | 0 | 2.3316564273167586 | 141 | 348 |
| Single mean-fill | 7210 | 1899 | 100917 | 3223 | 52 | 10.28885452798653 | 465 | 2 |
| Single peer-fill | 7210 | 280 | 100939 | 193 | 52 | 10.28885452798653 | 35 | 4 |

NIST recorded cumulative-meter pilot: four consecutive qualified test-month pairs; 9/12 focus-month comparisons have both references available, of which 5 higher, 3 lower, 1 equal. Common masks: 113 masks, 2 changed lists, 254/339 jointly available references, 4 changes >1 pp, none >5 pp, no changed flags. Single peer: 339 masks, 8 changed lists; 755/1017 jointly available focus comparisons, 7 lost and 2 gained reference opportunities relative to protocol, maximum 30.2541404739887 pp; one changed 95% flag and two changed 90% flags. No physical fault inference.

## Mathematical refinement
Let c=19/20; previous-month yield x_i belongs to [A_i,U_i], with U_i=+infinity for incompletely recovered nonnegative records and U_i=A_i for exact totals. S(x)={j:x_j>=c max_k x_k}. For a focus i, its leave-one-out reference can be empty iff S(x)={i}. This is feasible iff c U_i > max_{j!=i} A_j (with a finite feasible choice when U_i is infinite). Thus the reference is necessarily nonempty iff max_{j!=i} A_j >= c U_i. Proof: for a singleton, x_j<c x_i for all rivals. Conversely, set rivals to their lower endpoints and choose x_i high enough within its interval. Equality belongs to the inclusive shortlist. Necessarily IN and OUT members follow the R63 inequalities.

With next-month measured normalized yields y_j, take the mean of S(x) excluding i. When nonempty is guaranteed, min/max y_j among possible peers enclose its mean. If there are mandatory peers, include them and minimize/maximize the mean over optional subsets: for any fixed optional subset size its extreme is obtained by taking the smallest/largest optional values, so scan sorted prefixes. This relaxed bound is safe, not necessarily sharp for jointly feasible memberships. If its lower bound B_l is positive, the focus index lies in [100 y_i/B_u, 100 y_i/B_l]. A below-threshold flag is necessarily true if y_i<t B_l, necessarily false if y_i>=t B_u, otherwise unresolved. Hold possible-empty or nonpositive-lower-bound cases. Recorded replay uses inherited 1e-9 membership arithmetic tolerance; exact synthetic audit uses integer cross-products and includes equality cases.

## R64B matched-budget conditional review flags (95%)
| Site | Targets | Possible focus-mask comparisons | Initial resolved | Day-major 3 records | Low-retained-first 3 records | Wrong resolved |
|---|---:|---:|---:|---:|---:|---:|
| MORE-EU | 1 | 100940 | 75284 | NA | NA | 0 |
| MORE-EU | 2 | 656110 | 446566 | 446566 | 490406 | 0 |
| MORE-EU | 3 | 2624440 | 1620403 | 1620405 | 1792459 | 0 |
| NIST | 1 | 1017 | 346 | NA | NA | 0 |
| NIST | 2 | 1017 | 117 | 118 | 464 | 0 |

MORE-EU 3-target incremental 172054 versus initial; 172052 versus matched-budget day-major. All counts dependent retrospective comparisons, not independent faults or maintenance actions. NIST 762/1017 complete-reference opportunities; remaining opportunities held. At 90% threshold, MORE-EU 3-target resolution is 1948165 initially/day-major and 2178784 low-retained-first; NIST two-target resolution 91 initially,117 day-major,459 low-retained-first. No errors versus protocol reference. Low-retained order is a tested heuristic, not universally optimal.

## Independent exact algebra audit
Seed 64190403; 1205 synthetic cases (including hand-set equalities); enumerate all feasible nonempty shortlist subsets by an independently chosen maximizing candidate. Integer cross-products verify 3345 feasible subsets, 10808 membership checks, 5404 nonempty checks, 10534 reference enclosure checks, 20696 threshold checks (14193 certified comparisons). PASS. Not independent physical data. Run node experimental/r64b_exact_certificate_audit.js.

## Provenance
Original MORE-EU source blob 5611277efdd581bb839ec380239846a43ebe0ba7. NIST original archive checks and source qualification inherited from pinned R62 workflow; same six test months but only four adjacent pairs. 
| Run | ID | Artifact ID | SHA-256 |
|---|---|---|---|
| R64 MORE-EU | 46179504940 | 15276769133 | 015f4abbdf16f7671059184304a289310fdf724f61fa7d9becdbe7e41c33ecc0 |
| R64 NIST | 46179509060 | 15276774056 | db76f5407e5583812141218c5a0271b2dd6512be5abe5038dfe8b1e512a294f0 |
| R64B MORE-EU | 46179670036 | 15277210664 | 201c8b47728a15b78acd4dc4532e9a1cd9302c1ad93ec0a4eeffd76a953bfb69 |
| R64B NIST | 46179676079 | 15277111642 | edb018a1e65b9429de903087322629c6845d6273d03ff0a07c84adbb491cb3a6 |

Frozen evaluators: R64 25b65c07503fb9b2264c90e48cd4fb5c00a11dc1; R64B 9c3927d69689ed5d1ca7b83d401f7c09daf44340; independent audit 934e23aad8de945be4ba59961368e60c55ea74ca. Workflows are on this research branch.

## Decision and remaining gates
The downstream decision endpoint is more useful than complete-list equality alone. The full-reference comparator is not physical truth; a higher peer mean is not proof of better engineering practice. The next month must be complete and qualified. Source-specific, overlapping retrospective masks; no prospective fault/outage labels, no verified financial savings. Low-retained retrieval may fail to be optimal. R64B is exploratory and needs critical review before manuscript admission. Do not merge unreviewed scientific changes into public application or claim its current fill-data interface implements this extension. R63 remains the author-review manuscript until integration, reference review, full manuscript QA and implementation parity. 

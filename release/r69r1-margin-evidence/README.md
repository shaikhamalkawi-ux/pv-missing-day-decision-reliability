# Exact reference-membership margin evidence (R69R1)

This is a verification-only closure of the previously reported MORE-EU membership-sensitivity result in Appendix H. No manuscript, author approval, new study, field validation or DOI is asserted. The PV DecisionLab application is unchanged: https://shaikhamalkawi-ux.github.io/pv-missing-day-decision-reliability/.

The original public MORE-EU CSV was retrieved from its custodian, Git blob `5611277efdd581bb839ec380239846a43ebe0ba7`. The replay uses exact decimal-to-rational arithmetic and the original 79 qualified complete calendar months. It verifies 15,106 common gaps of lengths one through seven, 2,765 month-grid states, and 825 endpoint/midpoint checks of the union bands. It reproduces all previously reported principal counts: 275 bands, 175 grid-invisible bands, 63 months with invisible bands, 69 invisible widths at least 0.5 percentage points and 16 at least 1 point. Median invisible width 0.4085844091660963 pp. These are membership results, not downstream flag sensitivity, independent outage probabilities, or physical uncertainty guarantees.

- [All 275 derived witnesses and exact endpoints](MORE_EU_exact_margin_witnesses.csv)
- [All 2,765 grid states](MORE_EU_margin_grid_states.csv)
- [QA summary](MORE_EU_margin_QA.json)
- [Replay code](r69r1_exact_margin_witnesses.py), [workflow](r69r1-margin-witnesses.yml)
- [Original-source replay](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46201624532)
- [Verified artifact export](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability/actions/runs/46201779467)

Run the included standard-library Python script with the custodian CSV as `--source` and an output directory as `--out`. The script verifies source identity. The two CSVs contain only derived interval endpoints, dates, membership labels, and grid states, not original telemetry. Source data retain their provider's terms. Do not pool these masks or count them as independent outages. The EURAC, PROPRE.MA, and HKUST summaries remain historical; this replay does not recover their full witness tables.

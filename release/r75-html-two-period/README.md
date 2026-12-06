# PV DecisionLab — R75 HTML two-period extension

[Open the two-period HTML application](https://shaikhamalkawi-ux.github.io/pv-missing-day-decision-reliability/two-period.html). [Daily CSV application](https://shaikhamalkawi-ux.github.io/pv-missing-day-decision-reliability/).

Click Load example, then Restore synthetic C = 80. The exact status of C moves from UNRESOLVED to BELOW. The demonstration is synthetic; no field trial or prediction accuracy claim is made. It supports independent nonnegative monthly-total intervals in both periods, including infinite upper endpoints, for 2–14 arrays and up to six decimal places. It is independent of the daily-CSV imputation interface; estimates never enter automatically as evidence. It performs all computation in JavaScript locally, without a server. Exact cross-products determine decisions; rendered ratios are rounded for display. The browser uses subset enumeration, not the scalable Python sweep.

Python is used only for scientific reproduction and verification. The locked R75 scientific results and previous application algorithms are unchanged. Run from code/r75: `python test_two_period.py` with Node.js, Python, Playwright and Chromium installed. Tests generate temporary outputs locally. The two-period HTML source and the test script are in [code/r75](../../code/r75). The included QA report records local Chromium testing and independent rational solver parity, not a new live HTTP availability test.

No raw third-party data, private manuscript, or restricted results are included. The project is under author review; no journal acceptance or DOI is asserted. See the previous [R75 companion](../r75-public-companion/README.md) and [source-access guide](../r75-public-companion/SOURCE_ACCESS.md).

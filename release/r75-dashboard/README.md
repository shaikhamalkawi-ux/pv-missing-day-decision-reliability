# PV DecisionLab R75 — decision dashboard

Public, browser-only implementation of the existing two-period certificate. Research manuscript remains under author review; not journal acceptance or field validation. This release changes the presentation and reporting layer, not the scientific results or original exact subset-enumeration engine.

- [Open the decision dashboard](https://shaikhamalkawi-ux.github.io/pv-missing-day-decision-reliability/two-period.html)
- [Daily CSV workspace and original workflows](https://shaikhamalkawi-ux.github.io/pv-missing-day-decision-reliability/)
- [Research repository](https://github.com/shaikhamalkawi-ux/pv-missing-day-decision-reliability)

## Quick start

The dashboard automatically loads a labeled synthetic example of four arrays. Press **Restore synthetic C = 80** to supply a known example evaluation total; the fixed decisions change from 2/4 to 3/4. View the exact decision table, approximate interval chart, status composition, evidence endpoint counts, alternative review thresholds, and before/after comparison. These are synthetic results, not real recovered field records or measured savings. **Start with my data** clears the example. Import the five-column CSV template or type the bounds; a blank upper bound means infinity, not zero. Input changes clear qualification and the previous report. Do not mark a synthetic scenario as field data. To analyze user data, qualify comparable nonnegative interval endpoints and explicitly confirm the evidence. No user data are uploaded by the calculation. Reports export JSON and CSV, including exact numerator/denominator fields, and print/save PDF. Spreadsheet applications may round large integers; use JSON or text parsing for exact reproduction.

The browser accepts 2–14 candidates and six decimal places. Interval chart labels are approximate; the numerical decision compares exact rational endpoints. HOLD is not a numeric interval. Alternative review thresholds keep the reference family fixed; they are illustrative, not calibrated alarms. The guidance is not an optimized retrieval order, fault diagnosis or maintenance action. The exact certificate assumes independent admissible intervals containing the true comparable totals.

## Reproduction and verification

The original Python solver and sweep are preserved in `code/r75/dual.py` and `code/r75/r66_sweep.py`. The prior R75 public companion and tested HTML release are preserved at their immutable commits. New dashboard source: [`two-period.html`](../../code/r75/dashboard/two-period.html). Local tests used Python 3, Node.js and Chromium with Playwright; Python is not needed for the app. Install Playwright and a Chromium executable in the test environment. From the repository root:

```sh
python -m pip install playwright
python code/r75/dashboard/test_engine_parity.py
python code/r75/dashboard/test_dashboard.py
```

The inherited engine test uses `CHROMIUM_EXECUTABLE` (default `/usr/bin/chromium`); the dashboard test expects that executable. Test outputs contain only synthetic inputs. The exact engine matches the independent Python rational pivot and event-sweep implementations in 1,206 cases (6,018 statuses, 6,290 exact endpoints). Dashboard verification includes 13 browser checks and 3,684 additional exact threshold-status comparisons. Original daily/advanced browser checks: 9. No page errors or external HTTP requests during local calculations. The public deployment must be checked separately. Read the JSON verification records and synthetic exports in this release. Original third-party measurements, private evidence, and manuscript files are not newly published here.

# MotionPI Behavior Monitoring

Compliance and data-quality monitoring for **MotionPI** — an NIH-funded wearable health-sensing platform in which a BLE research wristband (PPG + 9-axis IMU) and an Android app collect free-living sensor data, GPS, and EMA surveys from study participants, streaming roughly **7.7 million records per day** to a MongoDB cloud backend ([Namjoo et al., EAI SmartSP 2025](https://arxiv.org/abs/2510.19938)).

This repository is the **operational monitoring layer** of that platform: a read-only reporting tool that study staff use to catch the silent failure modes of free-living deployments — wristbands left on chargers, dead batteries, disabled data collection, expired surveys — before they turn into weeks of lost data.

<p align="center">
  <img src="assets/demo.gif" alt="MotionPI report demo" width="100%" />
</p>

## What it does

One click produces a per-participant compliance report over any time window (presets from 24 hours to 365 days, or a custom range, timezone-aware):

| Metric | Definition | Where |
|---|---|---|
| **Active participants** | Distinct participant IDs with ≥1 record in any selected data source (union), with per-participant record counts shown for each source (locations, ENMO, surveys, logs, batteries) | `report_server.py` |
| **Non-wear episodes** | Runs of ≥60 observed per-minute mean-ENMO values below 0.01 g, tolerating up to 2 consecutive above-threshold minutes; minutes with no data continue a run rather than reset it. Per-minute means come from a MongoDB aggregation over stored ENMO samples | `report_server.py` |
| **Charging red flag** | Wristband battery below 20% sustained for ≥1 hour (records ≤25 min apart treated as contiguous) within 09:00–22:00 local time — a battery-level proxy for charging non-compliance | `report_server.py` |
| **Battery alerts** | Counts of wristband (<20%) and phone (<10%) low-battery records, per participant per wristband side, with associated MAC(s) listed | `report_server.py` |
| **EMA response rate** | Submitted surveys ÷ a trigger-log denominator (default: daily timed EMA triggers, falling back to PA/EMA notifications when none; two alternative denominator modes selectable), mean ± SD across participants with ≥1 trigger | `report_server.py` |
| **Log-event counts** | Wristband disconnects, data-collection-disabled events, expired activity surveys, denied PA surveys | `report_server.py` |

Results render as a per-participant table with drag-to-reorder columns and red/yellow row highlighting, a stacked-bar chart with toggleable series (Chart.js) or static matplotlib PNGs, and CSV/PNG export.

## Engineering notes

The interesting problems here are the unglamorous ones that make sensor-data tooling trustworthy:

- **Timestamp-unit normalization.** Collections store epochs in different units (seconds vs. milliseconds); window bounds are converted per collection (`COLLECTION_TIMESTAMP_UNITS` in `mongodb_query.py`) so cross-source comparisons align.
- **Timezone-correct windows.** All windows and the 09:00–22:00 red-flag gate are evaluated in the study's local timezone via `zoneinfo`; the Windows build bundles `tzdata` because Windows ships no IANA database.
- **Server-side aggregation where it counts.** Record counts and per-minute ENMO means are computed in MongoDB `$match`/`$group` pipelines; the run-length logic for non-wear and red-flag detection then pulls those per-minute means and low-battery timestamps into Python. Long-window reports stay tractable from a laptop over an SSH tunnel.
- **Three consumption modes, one codebase.** (1) Python CLI; (2) Flask API + single-page web UI; (3) a double-click desktop app (PyInstaller) for non-technical study coordinators — built for Apple Silicon, Intel Mac, and Windows, with the Windows binary produced by a GitHub Actions runner (`.github/workflows/build-windows.yml`).
- **Safe defaults.** Binds to `127.0.0.1` only; optional `REPORT_API_KEY` header auth and explicit `CORS_ORIGIN` for remote use; phone identifiers masked to their last 4 characters in reports; credentials only via untracked `.env`/`config.env`.

## Deliberately out of scope

Stated plainly, because scope honesty beats implication:

- **No machine learning.** Every metric is a transparent count, ratio, or threshold rule. For a compliance dashboard read by study staff, auditable rules were the right tool.
- **Not streaming.** Reports are on-demand batch aggregations, not a live feed.
- **ENMO is computed upstream.** The platform stores per-sample ENMO values; this tool aggregates and thresholds them — it does not process raw accelerometer axes.
- **Heuristics, not clinical algorithms.** The non-wear and red-flag rules are operational heuristics with hard-coded, documented constants — useful for triage, not validated actigraphy endpoints.

## Platform context and attribution

- The **wristband** is an extension of MotionSense HRV (PPG at 64 Hz, 9-axis IMU at 32 Hz) developed by Dr. Emre Ertin's lab at The Ohio State University. The **Android collection app** and platform backend are separate codebases; this repository only reads the resulting MongoDB collections.
- The study is led by PI Dr. Neng Wan (University of Utah), supported by the National Cancer Institute of the NIH.
- The platform's data-collection architecture is described in: F. Namjoo, N. Wan, D. Mallory, Y. Chang, N. Sugavanam, L. Y. Lee, N. Xiong, E. Ertin, J. M. Phillips. *Designing a Secure and Resilient Distributed Smartphone Participant Data Collection System.* EAI SmartSP 2025, Springer LNICST. [arXiv:2510.19938](https://arxiv.org/abs/2510.19938).

## Quickstart

```bash
git clone https://github.com/foadnamjoo/motionpi-behavior-monitoring.git
cd motionpi-behavior-monitoring
python3 -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                # set MONGODB_URI (never commit .env)
python report_server.py                             # then open http://127.0.0.1:5050/
```

CLI alternative: `python mongodb_query.py` runs the default last-7-days report from the terminal.

**Remote/standalone use:** open `report_app.html` anywhere, point it at a report server URL; set `CORS_ORIGIN` (and preferably `REPORT_API_KEY`) on the server. Note the web UI loads Chart.js/flatpickr from CDNs, so it needs internet access.

## Packaged desktop app

Build a double-click app so end users need no Python:

```bash
pip install -r requirements-build.txt
pyinstaller --clean MotionPI_Report.spec        # macOS (current arch)
./build_and_zip.sh                              # Apple Silicon zip
./build_intel.sh                                # Intel Mac zip (via Rosetta)
```

Windows builds run on a GitHub-hosted runner: **Actions → Build Windows app** → download `MotionPI_Report_Windows.zip` from the run's artifacts (or push a change touching the app files). Details for all platforms: [BUILD_OTHER_PLATFORMS.md](BUILD_OTHER_PLATFORMS.md).

Users unzip, set `MONGODB_URI` in `config.env` next to the app, and double-click. If MongoDB is reached through an SSH tunnel, the tunnel must be open while running reports.

## Security

- `.env` / `config.env` (real credentials) are gitignored; only placeholder templates are tracked.
- Server defaults: `debug=False`, localhost-only bind. Set `REPORT_API_KEY` and a specific `CORS_ORIGIN` before exposing beyond localhost.

## Project structure

| File | Purpose |
|---|---|
| `report_server.py` | Flask API: aggregation pipelines and derived metrics |
| `mongodb_query.py` | Query definitions, thresholds, time-window/unit handling, matplotlib chart rendering, CLI |
| `report_app.html` | Single-page report UI (table, charts, CSV/PNG export) |
| `help.html` | In-app help: term definitions, log-event glossary, query examples |
| `launch_report_app.py` | Desktop-app entry point: starts server, opens browser |
| `MotionPI_Report.spec` / `MotionPI_Report_win.spec` | PyInstaller specs (macOS / Windows) |
| `.github/workflows/build-windows.yml` | CI build of the Windows app |
| `build_and_zip.sh` / `build_intel.sh` | macOS build + packaging scripts |

## License

Use as needed for the MotionPI project.

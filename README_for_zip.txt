MotionPI Report — ready to run
-----------------------------
1. Double-click "MotionPI Report" (first time: right-click → Open if macOS blocks it;
   on Windows, if SmartScreen warns, click "More info" → "Run anyway").
2. Your browser will open. Choose time range and data sources, then click "Run report".

Before first run, open "config.env" and set:
MONGODB_URI=mongodb://admin:YOUR_MONGODB_PASSWORD@127.0.0.1:27017/?authSource=admin&directConnection=true

Keep "config.env" in this folder next to the app. If your setup uses an SSH tunnel, keep the tunnel terminal open while running reports.

Optional lines in "config.env":
- EXPECTED_IDS=study101-110,study120-122   the roster (study101-110 means study101 to study110). These participants
  are always listed; one with nothing from the selected data sources in the time range shows as a row of zeros
  and is named at the top of the results.
- EXCLUDE_IDS=study999                     test phones, left out of every table, chart and summary (in this app only).
"config.env" is read when the app starts. After changing it, quit the app (close its Terminal window; on Windows
end "MotionPI Report" in Task Manager) and start it again. Close any older copy of the app before starting a
new version: while an old copy is open, the browser keeps showing the old one. The top of the results shows how
many participants are expected and which test IDs are hidden.

Which zip to use:
- Intel Macs (e.g. 2019 MacBook Pro): use MotionPI_Report_Mac_Intel.zip.
- Apple Silicon (M1/M2/M3): use MotionPI_Report_Mac.zip.
- Windows: use MotionPI_Report_Windows.zip.

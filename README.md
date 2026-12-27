# GridSense · Planning tomorrow’s peak
**Yojak Choubisa | AI-assisted portfolio project** · Arizona Public Service (AZPS)

At 18:00 Mountain Standard Time, which hour tomorrow deserves extra staffing, and how large could the peak be? This historical study forecasts all 24 hourly averages and extracts the largest value and earliest matching hour. It does not provide live forecasts or prescribe dispatch.

**[Open the interactive dashboard](https://yojakdev.github.io/gridsense/)** · Explore all 365 replay days directly in your browser; no download required.

**Open index.html** locally in a browser after unzipping. No server or connection needed. Switch dates to inspect the hourly curves. For a short walkthrough see Interview.md, then Hinglish.md for implementation detail.

## Evidence
Fixed-model, rolling-input replay. Each cell below gives daily peak MAE in MW / absolute hour error averaged over days. Lower is better.

|Method|Jul–Dec 2024 (184/184)|Jan–Dec 2025 (365/365)|Test within ±1 h|Test misses ≥500 MW|
|---|---:|---:|---:|---:|
|Same weekday last week|576.16 / 2.01|495.13 / 2.56|248|134|
|Histogram gradient boosting|400.71 / 1.90|448.39 / 2.43|264|122|
|BA forecast published via EIA, later reference|129.49 / 1.21|275.16 / 1.92|256|43|

The model cut 2025 peak MAE by **9.44%** versus weekly persistence and missed the ±1 h window on 101 days. June and July improved substantially, but five months lost to persistence. The BA forecast won on MW. Different public access times preclude a fair operational contest. February 13’s unusual 10,529 MW remains included. Dropping that score alone yields 431.42 vs 479.49 MW for model vs weekly, without retraining or changing later lags. The archive cannot establish the cause of that jump.

## Reproduce
Use Python 3.12 in this directory, preferably in an isolated environment. The frozen extract is included.

    python -m pip install -r requirements.txt
    python run.py
    python -m unittest

Open GridSense.ipynb in a Python notebook environment with these dependencies for the same replay and diagnostics. Optional browser check uses playwright==1.62.0 and Chromium (python -m playwright install chromium followed by python check_ui.py). Optional source rebuild in a fresh copy uses python fetch.py with curl on PATH. It caches six files (~265 MB) locally. Revised downloads may differ. Narrative case notes and tests refer to this frozen snapshot. Recheck them after a refresh.

- azps.csv SHA256 fa9f48c85ac826b25b18c56ddf04792efc074a1f0f336ebd4d8bf9e6a1be485f
- coverage.csv marks complete valid days and lag availability. validation.csv and test.csv hold daily predictions and actuals. profiles.csv has 8,760 test hours. The suffix _he denotes hour ending.
- First fit uses 512 eligible days from Jan 1 2023 through Jun 29 2024. After validation the same configuration is refit on 696 eligible days through Dec 30 2024. Each fit omits the incomplete day before the first prediction. No random split, search or test-time refit. Earlier test observations become lags only after complete days have elapsed.
- Screen raw MW for missing, nonpositive or isolated interior spikes above 1.8 times the larger adjacent reading. This project heuristic flags seven 2023 days. Exclude flagged targets and dates relying on them at lags 2, 3 or 7, plus initial warmup. A label check governs scoring only. Multi-hour anomalies can survive. No weather, published forecasts or contemporaneous load enter training features.

## Source and reuse
Source: U.S. Energy Information Administration, Form EIA-930 Hourly Electric Grid Monitor, January 2023–December 2025, six semiannual [balance files](https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2025_Jul_Dec.csv). Exact URLs generated in fetch.py. The extract uses Demand (MW) and Demand Forecast (MW), with 26,304 hourly records. Data Date and Hour Number identify operating day and HE 1–24. Each local timestamp matched UTC minus seven hours, including leap day. HE 24 belongs to the ending operating day and marks midnight.

[EIA methodology](https://www.eia.gov/electricity/930-content/about.html) describes BA day-ahead forecasts, hourly demand reporting, next-morning resubmission and revisions. [Public availability](https://www.eia.gov/todayinenergy/detail.php?id=54899) is around 10 am Eastern on the target day for forecasts. The newest demand interval used ends 18 hours before decision time. These are plausible publication lags, **not verified original vintages**. EIA archive revisions may change both inputs and labels. Production needs timestamped snapshots and a missing-feed fallback.

[EIA reuse policy](https://www.eia.gov/about/copyrights_reuse.php) allows redistribution of government data with acknowledgment. No third-party graphics or endorsement implied. AI assisted with code, analysis, tests and documentation.

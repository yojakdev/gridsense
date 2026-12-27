# GridSense | Yojak Choubisa
### 30-second walkthrough
“GridSense is an AI-assisted study of tomorrow’s peak demand in Arizona Public Service territory. At 6 pm, it uses past demand and the calendar to estimate each of tomorrow’s 24 hours. In 2025, boosting lowered average peak error from 495 to 448 MW compared with repeating last week. It placed the peak within an hour on 264 of 365 days. The utility forecast was more accurate in MW, but its public release comes later.”

### Demo in a minute
1. Open index.html. Read the comparison table. Lower error means a closer estimate.
2. July 9 peaked at 8,429 MW at HE 18, the hour from 5 to 6 pm MST. Boosting got the hour right and underestimated by 836 MW.
3. Switch to February 13. The huge jump survived the simple quality filter. Keep it visible. Removing only its score lowers MAE to 431 MW.
4. Show June vs March. Demand history helped in June and struggled in March.

### Questions worth expecting
- **Why last week?** Same weekday and time often repeat usage patterns.
- **Why two days back?** Today is incomplete at 6 pm. Yesterday has closed.
- **Why 24 estimates?** The same curve answers how much and when. Peaks can still be smoothed away.
- **Why trust the test?** Dates move forward, settings stay fixed, no future readings enter features. Archive revisions still limit realism.
- **What next?** Collect archived weather forecasts with issue times and test a conservative upper estimate for costly underprediction.

Study aid. Explain the AI contribution and only claim work you personally reviewed or performed.

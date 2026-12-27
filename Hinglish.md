# GridSense | Technical viva in Hinglish

## 1. Problem ko timeline se samjho
Kal ke din ko D bolo. D−1 shaam 6 baje planning team ko do answers chahiye. Sabse heavy hour kaunsa hoga aur us hour ka average load kitna hoga? D agar 9 July 2025 hai toh decision 8 July ko hai. Latest full input 7 July ka hai, baaki 6 July aur 2 July. 8 July ka evening peak abhi unknown ho sakta hai. Isliye poora 8 July avoid kiya. 7 July HE24, 8 July 00:00 par close hua, decision se 18 ghante pehle.

## 2. Input se clean matrix
fetch.py ke nested loops 3 years × 2 half-year balance files lete hain. AZPS ek balancing authority hai, poore Arizona ka total nahi. Pehle saat columns read hote hain. Raw Demand (MW) target aur Demand Forecast (MW) comparison ke liye hai. Adjusted aur imputed columns use nahi hue. MW power hai. Ek ghante ka average 4,000 MW ho toh us interval ki energy 4,000 MWh hogi. Instantaneous maximum ka estimate is data se nahi milta.

Data Date + Hour Number se local end timestamp rebuild karke UTC ke saath 7-hour difference assert hota hai. HE1 midnight se 1 am, HE24 raat 11 se next midnight. Arizona series mein fixed offset verify hua. DST waale zone ke liye 23/25 hours ka logic alag banana padega.

run.prepare mein pivot rows ko days aur columns ko HE banata hai. 1,096 × 24 = 26,304 observations. Leap day included. Duplicate key par pivot error deta hai. Reindex se missing hour NaN banta hai, isliye shift(7) ka matlab exactly 7 calendar days rehta hai. Ek missing din se saare lags slide nahi karte.

Quality rule mein har reading positive honi chahiye. Interior reading agar dono neighbours ke maximum se 1.8 guna se zyada hai toh day flag hota hai. Example 2023-12-19 ko −21,897 MW. Ye threshold engineering heuristic hai, EIA rule nahi. First aur last hour par two-sided check possible nahi. Consecutive spikes bach sakte hain. coverage.csv mein False ka reason dekho. Target ka valid flag sirf training eligibility aur scoring ke liye hai. Future quality ko feature nahi bana sakte. Agar live lag missing hai toh alert aur separately tested fallback chahiye. Current pipeline offline hai.

## 3. Feature table X
Har row (D,h) ke liye 17 inputs bante hain.
- hour, weekday (Monday=0), weekend. Trees weekend split directly le sakte hain.
- sin aur cos of 2π × day-of-year / 365.25. December end aur January start close rehte hain. Dono components se annual phase distinguish hota hai.
- k in {2,3,7} ke liye same HE MW, full-day max, mean aur earliest max HE. Total 3 × 4 = 12. Lag 2 recent level, lag 3 persistence aur lag 7 weekday routine capture kar sakta hai.

a.shift(k) pehle hota hai, aggregation baad mein. repeat har daily scalar ko 24 hourly rows tak copy karta hai. ravel day-major order mein labels flatten karta hai. Warmup ke dummy zeros idxmax calculation ko safe rakhte hain, invalid rows fit se pehle remove hote hain. Published curve, real future weather aur D ka mean X mein nahi hain.

## 4. Model ka maths
Same-weekday baseline ŷ(D,h) = y(D−7,h). Boosting ka default squared-error loss hourly residual ko penalize karta hai. Starting constant training mean hai. Har round mein negative gradient squared loss ke liye residual y−F hota hai. Tree feature bins par useful splits seekhta hai. Update F_new = F_old + 0.06 × tree(X). Histogram binning candidate splits kam karti hai. Leaf adjustment regularized hai, approximately sum(residual)/(count+2) under unit Hessian.

150 rounds fixed, 15 leaves maximum per tree, learning rate 0.06 small steps ke liye, L2=2 tiny leaves ke extreme corrections ko shrink karta hai. Default min_samples_leaf=20 aur max_bins=255. Seed 42 repeatability ke liye. early_stopping=False se random internal validation avoid hua. Ye fixed starting choices hain, optimal hone ka claim nahi. Hourly loss aur daily peak objective alag hain. Conditional average curve sharp peak ko smooth kar sakti hai. Direct daily maximum regressor ek useful comparison hoga.

## 5. Chronology aur leakage
Validation fit 2023-01-01 se 2024-06-29 tak 512 clean days × 24. June 30 decision ke waqt incomplete tha. July–December 2024 validation ke 184 din par model 400.71 vs weekly 576.16 MW. Same settings ko 2024-12-30 tak refit kiya, 696 days × 24 = 16,704 training rows. 2025 ke 365 din ke liye weights freeze. January 3 ko January 1 actual lag ban sakta hai. Ye rolling-origin input update hai. January 1 se poore saal ka single forecast nahi hai.

EIA BA se day-ahead forecast collect karta hai lekin public release target morning around 10 ET hai. Isliye model ke saath information parity assume nahi karte. Historical archive revised ho sakta hai. test_asof mein future MW aur saara published column badalne se pehle ke X unchanged hain. Ye code leakage check hai, original publication vintage ka proof nahi.

## 6. Prediction se decision
reshape(-1,24) se daily curves wapas milti hain. P=max_h y_h, H=earliest argmax_h y_h. Predicted curve par wahi operations. Daily error |P−P̂|, MAE = sum(errors)/N. Pehle dono peaks independently nikaalo. Sirf actual peak hour par predicted MW compare karna different metric hai. Hour MAE = mean(|H−Ĥ|). Same-day staffing window ke liye HE1 aur HE24 ka distance 23 hai, circular 1 nahi. Near-ties mein small MW difference se hour flip ho sakta hai.

9 July ko actual 8,429 HE18, boosting 7,592.84 HE18, weekly 7,028 HE18. Absolute errors 836.16 aur 1,401 MW. Hour error zero ke bawajood capacity miss large hai. Test gain = 100 × (1−448.389846/495.128767) = 9.44%. 122 model days par absolute miss ≥500 MW, baseline 134. Threshold demo diagnostic hai, contractual safety limit nahi.

## 7. Tough follow-ups
**Published MAE better, phir project ki value?** Public user ko previous evening ek reproducible estimate milta hai. Utility ke internal inputs unknown hain. Better operational forecast ko replace karne ka evidence nahi hai.

**February 13 kyun rakha?** HE15 7,850 aur HE16 10,529 MW the. Ratio 1.34 hai, isolated spike rule trigger nahi hua. HE17 4,210 tha. Verification ke bina actual ko false declare karna risky hai. Sirf ek score remove karne ki sensitivity aur cleaned-history retraining alag experiments hain.

**MAE aur ±1 hour ranking kyun different?** Hit count threshold ke andar sabko equal treat karta hai. Bahut bade timing misses MAE ko strongly affect karte hain. Published 256 hits ke saath 1.92 h MAE, boosting 264 ke saath 2.43 h.

**Production aur confidence?** Weather forecast issue_time ≤ cutoff aur valid_time = target hour se join karo. Original feed snapshots store karo. Underforecast expensive ho toh quantile loss aur empirical coverage check karo. Consecutive days correlated hain, paired weekly block bootstrap se uncertainty estimate kar sakte ho. Current 9.44% descriptive hai, significance test nahi.

**Code demo?** python run.py se replay, python -m unittest se consistency tests. test.csv mein day search karo, profiles.csv mein 24 rows inspect karo, phir index.html mein same date select karo. Project AI-assisted hai. Interview mein apne review aur actual changes clearly batao.

# Shore cooling-energy model: fair-test report

**Target:** `chillers_kw` (kW)\
**Source data:** 15-minute cooling-loop measurements, hourly site
weather, and hourly filling production.

## 1. Objective

The purpose of this test is to assess whether the pilot model's reported
accuracy is representative of a model that could be used operationally.

The plant is expected to make predictions before the target period. A
valid operational test must therefore avoid using measurements that
become available only during or after the period being predicted.

The evaluation considers:

1.  the pilot's feature definitions as supplied; and
2.  features based on information available before the prediction
    period.

## 2. Data preparation

The cooling-loop file is the primary dataset because it contains the
target `chillers_kw` at 15-minute resolution. Hourly site-weather and
filling-production data are joined to it using the hour key.

The hourly inputs are joined with left joins so that cooling-loop target
observations are not discarded solely because an hourly input is
missing. The hourly join keys are checked as many-to-one to prevent row
multiplication.

The total production feature, `litres_packed`, is calculated by summing
filling columns ending in `_l`.

Duplicate-timestamp decisions and timestamp irregularities are
documented in `shore-data-log.md`. No missing sensor readings are
invented.

## 3. Pilot model and operational availability

The pilot uses these features:

  -------------------------------------------------------------------------------
  Feature                   Pilot construction            Availability concern
  ------------------------- ----------------------------- -----------------------
  `temp_sq`                 Current-hour outdoor          The measured
                            temperature squared           temperature for the
                                                          target hour may not be
                                                          known before that hour.

  `litres_packed`           Actual production volume for  Actual completed
                            the current hour              production volume for
                                                          the target hour is not
                                                          known at the start of
                                                          that hour.

  `glycol_return_aligned`   `glycol_return_c.shift(-1)`   This selects the next
                                                          row, i.e. the next
                                                          15-minute glycol
                                                          reading when the
                                                          sequence is regular. It
                                                          is future information
                                                          relative to the current
                                                          target timestamp.
  -------------------------------------------------------------------------------

The pilot's `shift(-1)` is not a one-hour lag. It is one row forward.
With 15-minute data, that is normally 15 minutes into the future.

## 4. Fair feature construction

The fair model uses prior observations:

-   outdoor temperature from the previous completed hour;
-   production volume from the previous completed hour; and
-   glycol return temperature from one hour earlier.

These are intended to represent values available before the prediction
hour. The actual plant prediction schedule should be confirmed: if the
prediction is issued at a different time, the lag should be adjusted to
match what is genuinely available then.

**Implementation caution:** The first fair-model script used `.shift(4)`
on the merged 15-minute table. This assumes exactly four consecutive
15-minute rows per hour. The inspection identified missing/irregular
timestamps, so row-based shifting can select a reading from the wrong
elapsed time around gaps or clock changes. The final implementation
should align prior readings by timestamp (for example, matching
timestamp `t` to the source timestamp `t - 1 hour`) rather than relying
solely on row position. Results below are the results produced by the
row-shift version and should be treated as preliminary until rerun with
timestamp-based alignment.

## 5. Results available from the current runs

### 5.1 Pilot reproduction

The user's latest pilot reproduction used the period 1 December 2025 to
30 April 2026 and the original random 80/20 split (`random_state=42`).

  Item                                      Result
  -------------------- ---------------------------
  Eligible period        1 Dec 2025 -- 30 Apr 2026
  Training rows                             17,642
  Test rows                                  4,411
  R²                                         0.934
  RMSE                                    12.50 kW
  CV(RMSE)                                   19.0%
  Signed bias                              +0.406%
  Glycol coefficient                       24.39

Bias is calculated as:

`100 × (mean(predicted kW) − mean(actual kW)) / mean(actual kW)`

Positive bias means average overprediction; negative bias means average
underprediction.

### 5.2 Fair chronological model

The latest fair-model result shared during development used
previous-hour features and a chronological split:

  Item                                      Result
  -------------------- ---------------------------
  Training period        1 Dec 2025 -- 30 Jun 2026
  Test period            1 Jul 2026 -- 19 Jul 2026
  Training rows                             20,321
  Test rows                                  1,824
  R²                                         0.500
  RMSE                                    37.34 kW
  Signed bias                               +5.19%
  Glycol coefficient                        4.1319

### 5.3 Side-by-side summary

  -----------------------------------------------------------------------
  Metric                     Pilot reproduction Fair model (chronological
                                 (random split)                    split)
  ------------------- ------------------------- -------------------------
  Training period     1 Dec 2025 -- 30 Apr 2026 1 Dec 2025 -- 30 Jun 2026

  Test period              Random sample across 1 Jul 2026 -- 19 Jul 2026
                                eligible period 

  R²                                      0.934                     0.500

  RMSE                                 12.50 kW                  37.34 kW

  Bias                                  +0.406%                    +5.19%

  Glycol coefficient                    24.39                    4.1319
  -----------------------------------------------------------------------

**These figures are not a controlled, same-period comparison.** The
pilot reproduction uses a random test sample from December--April,
whereas the fair result tests July and has a longer training period.
Therefore, the RMSE difference cannot be attributed solely to
future-information leakage.


## 6. Why the results may differ

Several factors can explain the lower R² and higher RMSE in the fair
chronological test:

1.  **Future information in the pilot features.** The pilot uses the
    next 15-minute glycol reading and actual current-hour weather and
    production. Those values may not be available when the prediction
    must be made.
2.  **Random versus chronological testing.** A random split mixes
    observations from different dates in training and testing. A
    chronological test evaluates later observations using a model
    trained only on earlier data, which better resembles deployment.
3.  **Different test periods.** The pilot reproduction tests
    observations drawn from December--April; the fair model tests July.
    Operating conditions and the distribution of weather, production,
    and chiller load may differ.
4.  **Different training periods and sample sizes.** The fair model is
    trained through June, while the latest pilot reproduction is trained
    only through April.
5.  **Lag alignment around missing timestamps.** The initial fair
    implementation uses `.shift(4)`. Since the time series contains
    irregularities and gaps, a row shift may not always represent
    exactly one elapsed hour. The fair result should be rerun using
    timestamp-based lag joins before it is treated as final.

The glycol coefficient also changes from 24.9433 in the pilot
reproduction to 4.1319 in the fair model. This indicates a different
fitted relationship when prior glycol readings replace the pilot's
forward-shifted glycol input. Coefficients should be interpreted in the
context of each model's feature definition and training sample; the
difference alone does not establish a causal effect.

## 7. Conclusion

The pilot-style random-split reproduction achieves R² = 0.944 and RMSE =
12.70 kW. The preliminary fair chronological model achieves R² = 0.500
and RMSE = 37.34 kW, with a positive average bias of 5.19%.

The results indicate that performance is materially weaker under the
current prior-information, chronological test design. 

## 8. Scope note on the savings calculation

The pilot script also reports an estimated saving of 30% for its
saving-check period (expected 105 MWh versus metered 73.3 MWh in the
run shared during development). This is a model-based comparison, not a
direct measurement of verified savings. It is separate from the
prediction-error test requested in this assignment and is not used as
evidence of forecasting accuracy.

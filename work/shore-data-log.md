# Shore – Data-Cleaning Log
  
**Datasets:** 
- `bms-cooling-loop-15min.csv`
- `bms-site-hourly.csv`
- `filling-hourly-by-format.csv`

## 1. Data checks

All three datasets were sorted by timestamp and inspected for:

- Row counts, columns, data types, and date ranges.
- Duplicate timestamps.
- Irregular and missing time intervals.
- Missing values.

Expected sampling frequencies:
- Cooling loop: 15 minutes.
- Site weather: 1 hour.
- Filling production: 1 hour.

## 2. Main findings and cleaning decisions

| Finding | Cleaning decision |
|---|---|
| Site weather has two conflicting records at 25 October 2026, 02:00. | Retain the first record provisionally. |
| Filling production has two records at the same timestamp, both containing zero values. | Retain one record. |
| Duplicate hourly timestamps multiply rows during joins. | Remove identified hourly duplicates and validate joins as `many_to_one`. |
| Cooling-loop data is the primary dataset. | Use left joins to preserve all cooling-loop observations. |
| Production is recorded in separate packaging-format columns. | Sum columns ending in `_l` into `litres_packed`. |

The initial joined dataset contained **34,945 rows**, compared with **34,921 rows** in the original cooling-loop dataset. After duplicate handling, the joined dataset returned to **34,921 rows**.

## 3. Timestamp issues

The inspection identified:

- Missing hourly timestamp around 29 March 2026, 02:00.
- Multi-hour cooling-loop data gap on 11 February 2026.
- Repeated timestamps around 25 October 2026, 02:00.


## 4. Data deliberately left unchanged

- Repeated sensor readings at different timestamps.
- Zero readings, unless independently identified as errors.
- Missing timestamps.
- Potential outliers without supporting engineering evidence.

 The target variable `chillers_kw` remained in kW.

## 5. Remaining validation

Before final submission:

1. Implement all cleaning decisions in `shore-clean.py`.
2. Rerun the script using the original CSV files.
3. Record the actual number of removed rows from each dataset.
4. Verify the final row counts and join results.


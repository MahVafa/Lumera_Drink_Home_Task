import json
import os
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

args = [a for a in sys.argv[1:] if not a.startswith("--")]

DATA = r"C:\Users\Mahyar\Desktop\Task_CoverTech\data"

loop = pd.read_csv(os.path.join(DATA, "bms-cooling-loop-15min.csv"), parse_dates=["timestamp"])

site = pd.read_csv(os.path.join(DATA, "bms-site-hourly.csv"), parse_dates=["timestamp"])
site = site.drop_duplicates(subset=["timestamp"], keep="first")

fill = pd.read_csv(os.path.join(DATA, "filling-hourly-by-format.csv"), parse_dates=["timestamp"])
fill = fill.drop_duplicates(subset=["timestamp"], keep="first")

# Put the hourly inputs on the 15-minute grid
fill["litres_packed"] = fill[[c for c in fill.columns if c.endswith("_l")]].sum(axis=1)
loop = loop.sort_values("timestamp").reset_index(drop=True)
loop["hour"] = loop["timestamp"].dt.floor("h")

df = loop.merge(
    site[["timestamp", "outdoor_temp_c"]].rename(columns={"timestamp": "hour"}),
    on="hour", how="left", validate="many_to_one"
)
df = df.merge(
    fill[["timestamp", "litres_packed"]].rename(columns={"timestamp": "hour"}),
    on="hour", how="left", validate="many_to_one"
)

# Features: pilot's original inputs
df["temp_sq"] = df["outdoor_temp_c"] ** 2
df["glycol_return_aligned"] = df["glycol_return_c"].shift(-1)

FEATURES = ["temp_sq", "litres_packed", "glycol_return_aligned"]
TARGET = "chillers_kw"

# Pilot reproduction: original random 80/20 split
pilot_df = df.dropna(subset=FEATURES + [TARGET]).copy()

pilot_train = pilot_df[
    (pilot_df["timestamp"] >= "2025-12-01") &
    (pilot_df["timestamp"] < "2026-05-20")
]

X_train, X_test, y_train, y_test = train_test_split(
    pilot_train[FEATURES], pilot_train[TARGET],
    test_size=0.2, random_state=42
)

model = LinearRegression()
model.fit(X_train, y_train)
pred = model.predict(X_test)

pilot_rmse = float(np.sqrt(mean_squared_error(y_test, pred)))
pilot_bias = 100 * (pred.mean() - y_test.mean()) / y_test.mean()
pilot_r2 = r2_score(y_test, pred)

print("Pilot model - original inputs and random split")
print(f"  Train rows: {len(X_train)}, Test rows: {len(X_test)}")
print(f"  R2: {pilot_r2:.3f}   RMSE: {pilot_rmse:.2f} kW   Bias: {pilot_bias:.2f} %")
print(f"  Test date range: {pilot_df.loc[X_test.index, 'timestamp'].min()} to "
      f"{pilot_df.loc[X_test.index, 'timestamp'].max()}")

for f, c in zip(FEATURES, model.coef_):
    print(f"  coefficient {f:24s} {c:9.4f}")

# Fair model: use only information available before the prediction hour
df["outdoor_temp_previous"] = df["outdoor_temp_c"].shift(4)
df["temp_sq_previous"] = df["outdoor_temp_previous"] ** 2
df["litres_packed_previous"] = df["litres_packed"].shift(4)
df["glycol_return_previous"] = df["glycol_return_c"].shift(4)

FAIR_FEATURES = [
    "temp_sq_previous",
    "litres_packed_previous",
    "glycol_return_previous"
]

fair_df = df.dropna(subset=FAIR_FEATURES + [TARGET]).copy()

# Chronological training and testing
fair_train = fair_df[
    (fair_df["timestamp"] >= "2025-12-01") &
    (fair_df["timestamp"] < "2026-07-01")
]

fair_test = fair_df[
    (fair_df["timestamp"] >= "2026-07-01") ##&
    #(fair_df["timestamp"] < "2026-11-30")
]

X_train_fair = fair_train[FAIR_FEATURES]
y_train_fair = fair_train[TARGET]
X_test_fair = fair_test[FAIR_FEATURES]
y_test_fair = fair_test[TARGET]

fair_model = LinearRegression()
fair_model.fit(X_train_fair, y_train_fair)
fair_pred = fair_model.predict(X_test_fair)
fair_r2 = r2_score(y_test_fair, fair_pred)

fair_rmse = float(np.sqrt(mean_squared_error(y_test_fair, fair_pred)))
fair_bias = 100 * (fair_pred.mean() - y_test_fair.mean()) / y_test_fair.mean()

print("\nFair model - previous-hour inputs and chronological split")
print(f"  Train dates: {fair_train['timestamp'].min()} to {fair_train['timestamp'].max()}")
print(f"  Test dates: {fair_test['timestamp'].min()} to {fair_test['timestamp'].max()}")
print(f"  Train rows: {len(X_train_fair)}, Test rows: {len(X_test_fair)}")
print(f"  R2: {fair_r2:.3f}   RMSE: {fair_rmse:.2f} kW   Bias: {fair_bias:.2f} %")

for f, c in zip(FAIR_FEATURES, fair_model.coef_):
    print(f"  coefficient {f:24s} {c:9.4f}")

if "--json" in sys.argv:
    print(json.dumps({
        "pilot_rmse": round(pilot_rmse, 2),
        "pilot_bias": round(pilot_bias, 2),
        "fair_rmse": round(fair_rmse, 2),
        "fair_bias": round(fair_bias, 2),
        "pilot_glycol_coefficient": round(float(model.coef_[2]), 4),
        "fair_glycol_coefficient": round(float(fair_model.coef_[2]), 4),
        "fair_train_start": str(fair_train["timestamp"].min()),
        "fair_train_end": str(fair_train["timestamp"].max()),
        "fair_test_start": str(fair_test["timestamp"].min()),
        "fair_test_end": str(fair_test["timestamp"].max())
    }))

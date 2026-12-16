import pandas as pd
import numpy as np
import statsmodels.api as sm
from scipy.stats import t

# 1. Load data
path = r"C:\Users\Mahyar\Desktop\Task_CoverTech\data"

cool = pd.read_csv(path + r"\bms-cooling-loop-15min.csv", parse_dates=["timestamp"])
weather = pd.read_csv(path + r"\bms-site-hourly.csv", parse_dates=["timestamp"])
fill = pd.read_csv(path + r"\filling-hourly-by-format.csv", parse_dates=["timestamp"])

# 2. Remove duplicate timestamps and exclude the incomplete DST day
for df in [cool, weather, fill]:
    df.drop_duplicates("timestamp", keep="first", inplace=True)
    df["date"] = df["timestamp"].dt.floor("D")
    df.drop(df[df["date"] == pd.Timestamp("2026-10-25")].index, inplace=True)

# 3. Daily cooling energy: require 96 quarter-hour readings
energy = cool.groupby("date").agg(
    energy=("chillers_kw", lambda x: x.sum() * 0.25),
    n=("chillers_kw", "count")
)
energy = energy[energy["n"] == 96][["energy"]]

# 4. Daily outdoor temperature: require 24 hourly readings
temp = weather.groupby("date").agg(
    temperature=("outdoor_temp_c", "mean"),
    n=("outdoor_temp_c", "count")
)
temp = temp[temp["n"] == 24][["temperature"]]

# 5. Daily production and product-mix cooling-load proxy
formats = {
    "glass_330ml_l": 2,
    "can_330ml_l": 2,
    "can_500ml_l": 2,
    "pet_1l_l": 18,
    "pet_1_5l_l": 18
}

production = fill.groupby("date").agg(
    {**{c: "sum" for c in formats}, "timestamp": "count"}
)

valid = fill.groupby("date")[list(formats)].count().eq(24).all(axis=1)
production = production[(production["timestamp"] == 24) & valid]
production = production.drop(columns="timestamp")

production["cooling_load"] = sum(
    production[c] * 4.18 * (35 - temp_out) / 3600
    for c, temp_out in formats.items()
)

# 6. Combine daily data
daily = energy.join(temp).join(production).dropna().sort_index()

# 7. Intervention: 20 July is included as a full intervention day
intervention = pd.Timestamp("2026-07-20")
daily["after"] = (daily.index >= intervention).astype(int)

# 8. Regression with HAC standard errors
X = sm.add_constant(
    daily[["after", "temperature", "cooling_load"]]
)

model = sm.OLS(daily["energy"], X).fit(
    cov_type="HAC",
    cov_kwds={"maxlags": 7},
    use_t=True
)

# 9. Estimated saving and 95% confidence interval
beta = model.params["after"]
se = model.bse["after"]
df = model.df_resid
critical = t.ppf(0.975, df)

saving = -beta
low = -(beta + critical * se)
high = -(beta - critical * se)

# Counterfactual baseline: post-period energy without intervention
post = daily["after"] == 1
X_cf = X.loc[post].copy()
X_cf["after"] = 0
baseline = model.predict(X_cf).mean()

saving_pct = 100 * saving / baseline
low_pct = 100 * low / baseline
high_pct = 100 * high / baseline

# 10. One-sided hypothesis test: H1 = energy decreased
t_stat = beta / se
p_value = t.cdf(t_stat, df)
mds = (t.ppf(0.95, df) + t.ppf(0.80, df)) * se
mds_pct = 100 * mds / baseline

reject = p_value < 0.05

# 11. Concise results
print(f"Days analysed: {len(daily)}")
print(f"Before / after: {(daily['after'] == 0).sum()} / {post.sum()}")
print()
print(f"Estimated saving: {saving:.1f} kWh/day ({saving_pct:.2f}%)")
print(f"95% CI: {low:.1f} to {high:.1f} kWh/day")
print(f"95% CI (%): {low_pct:.2f}% to {high_pct:.2f}%")
print(f"One-sided t-statistic: {t_stat:.3f}")
print(f"One-sided p-value: {p_value:.4f}")
print("Reject H0:", "YES" if reject else "NO")
print(f"Minimum detectable saving: {mds:.1f} kWh/day")



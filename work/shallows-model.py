import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.metrics import mean_squared_error, r2_score

# ============================================================
# 1. SETTINGS AND ASSUMPTIONS
# ============================================================

DATA = Path(r"C:\Users\Mahyar\Desktop\Task_CoverTech\data")
TRAIN_END = "2026-07-01"

FLOW = 105                  # Assumed glycol flow (m3/hour)
DENSITY = 1.03              # Glycol density (kg/L)
CP_GLYCOL = 3.6             # Glycol specific heat (kJ/kg/C)

COP_VALUES = [2.5, 2.0, 1.5, 1.0]
ELECTRICITY_PRICES = [0.20, 0.50]
SHIFT_VALUES = [0.20, 0.50, 1.00]

CP_PRODUCT = 4.18           # Assumed product specific heat (kJ/L/C)
INLET_TEMP = 35             # Assumed product inlet temperature (C)

# Assumed selling price and production cost per package (USD)
PRICE = {"glass_330": 0.85, "can_330": 0.65, "can_500": 0.80}
COST = {"glass_330": 0.55, "can_330": 0.42, "can_500": 0.55}

PET_1L_PRICE = 1.20
PET_1L_COST = 0.75
PET_15L_PRICE = 1.50
PET_15L_COST = 0.95

# Package volumes in litres
SIZE = {"glass_330": 0.33, "can_330": 0.33, "can_500": 0.50, "pet_1l": 1.0, "pet_1_5l": 1.5}

# Production columns in the filling dataset
COLUMNS = {
    "glass_330": "glass_330ml_l",
    "can_330": "can_330ml_l",
    "can_500": "can_500ml_l",
    "pet_1l": "pet_1l_l",
    "pet_1_5l": "pet_1_5l_l"
}

# Product outlet temperatures in C
OUTLET = {"glass_330": 2, "can_330": 2, "can_500": 2, "pet_1l": 18, "pet_1_5l": 18}

# ============================================================
# 2. LOAD AND PREPARE DATA
# ============================================================

loop = pd.read_csv(DATA / "bms-cooling-loop-15min.csv", parse_dates=["timestamp"])
site = pd.read_csv(DATA / "bms-site-hourly.csv", parse_dates=["timestamp"])
fill = pd.read_csv(DATA / "filling-hourly-by-format.csv", parse_dates=["timestamp"])

site = site.drop_duplicates("timestamp")
fill = fill.drop_duplicates("timestamp")

# Match 15-minute glycol readings with hourly weather and production data
for data in [loop, site, fill]:
    data["hour"] = data["timestamp"].dt.floor("h")

df = loop.merge(site[["hour", "outdoor_temp_c"]], on="hour", how="left")
df = df.merge(fill[["hour"] + list(COLUMNS.values())], on="hour", how="left")

# Total production volume across all formats (litres)
df["litres_packed"] = df[list(COLUMNS.values())].sum(axis=1, min_count=1)

df = df.dropna(subset=["chillers_kw", "glycol_supply_c", "glycol_return_c", "outdoor_temp_c"])

# ============================================================
# 3. PHYSICS-BASED CHILLER MODEL
# ============================================================

# Temperature difference between glycol return and supply
df["delta_T"] = df["glycol_return_c"] - df["glycol_supply_c"]

# Cooling duty: mass flow x specific heat x temperature difference
df["cooling_kw"] = FLOW * 1000 * DENSITY * CP_GLYCOL * df["delta_T"] / 3600

# Estimate chiller electrical power using assumed COP
# COP is 2.0 during hours >=35 C and 2.5 otherwise
df["COP"] = np.where(df["outdoor_temp_c"] >= 35, 2.0, 2.5)
df["physics_kw"] = df["cooling_kw"] / df["COP"]

# ============================================================
# 4. TEST THE PHYSICS MODEL
# ============================================================

# Use data before July 2026 as the historical reference period
train = df[df["timestamp"] < TRAIN_END]

# Evaluate the model on the later, unseen period
test = df[df["timestamp"] >= TRAIN_END].dropna(subset=["chillers_kw", "physics_kw"])

actual = test["chillers_kw"]
predicted = test["physics_kw"]

# Bias: average overestimation or underestimation as a percentage
bias = (predicted.mean() - actual.mean()) / actual.mean() * 100

# RMSE: typical magnitude of prediction error in kW
rmse = np.sqrt(mean_squared_error(actual, predicted))

# R2: how well the estimates explain variation in measured power
r2 = r2_score(actual, predicted)

print("\nPHYSICS MODEL TEST")
print("Reference observations:", len(train))
print("Test observations:", len(test))
print("Bias (%):", round(bias, 2))
print("RMSE (kW):", round(rmse, 2))
print("R2:", round(r2, 3))

# ============================================================
# 5. COOLING ENERGY DURING HOT WEATHER
# ============================================================

# Combine hourly weather and production data
hot = site[["hour", "outdoor_temp_c"]].merge(
    fill[["hour"] + list(COLUMNS.values())], on="hour", how="inner"
)

# Select hours with outdoor temperature of at least 35 C
hot = hot[hot["outdoor_temp_c"] >= 35].copy()

# Calculate thermal cooling demand for each product format
# Thermal energy = litres x specific heat x temperature reduction / 3600
for name, column in COLUMNS.items():
    hot[name + "_thermal_kwh"] = (
        hot[column] * CP_PRODUCT * (INLET_TEMP - OUTLET[name]) / 3600
    )

# Total thermal cooling demand in hot weather
thermal_total = hot[[name + "_thermal_kwh" for name in COLUMNS]].sum().sum()

# Calculate electrical energy under each COP assumption
print("\nHOT-WEATHER COOLING RESULTS")
print("Hot-weather hours:", len(hot))
print("Total thermal cooling demand (kWh):", round(thermal_total, 2))

for cop in COP_VALUES:
    electrical_kwh = thermal_total / cop
    print("COP:", cop, "| Electricity (kWh):", round(electrical_kwh, 2),
          "| Cost at $0.42/kWh:", round(electrical_kwh * 0.42, 2))

# Display cooling demand separately by product format
print("\nCOOLING DEMAND BY PRODUCT FORMAT")
for name in COLUMNS:
    print(name, ":", round(hot[name + "_thermal_kwh"].sum(), 2), "kWh thermal")

# ============================================================
# 6. PET SHIFT AND COMMERCIAL SENSITIVITY
# ============================================================

# Total hot-weather production volume by format
glass_l = hot["glass_330ml_l"].sum()
can330_l = hot["can_330ml_l"].sum()
can500_l = hot["can_500ml_l"].sum()
pet1_l = hot["pet_1l_l"].sum()
pet15_l = hot["pet_1_5l_l"].sum()

# Total glass and can volume that could potentially be shifted
old_l = glass_l + can330_l + can500_l

# Weighted contribution per litre for existing glass and can products
old_margin = (
    glass_l * (PRICE["glass_330"] - COST["glass_330"]) / SIZE["glass_330"]
    + can330_l * (PRICE["can_330"] - COST["can_330"]) / SIZE["can_330"]
    + can500_l * (PRICE["can_500"] - COST["can_500"]) / SIZE["can_500"]
) / max(old_l, 1)

# Contribution per litre for each PET bottle size
pet1_margin = (PET_1L_PRICE - PET_1L_COST) / SIZE["pet_1l"]
pet15_margin = (PET_15L_PRICE - PET_15L_COST) / SIZE["pet_1_5l"]

# Weight PET contribution using the existing PET production mix
pet_total = pet1_l + pet15_l
pet1_share = pet1_l / pet_total if pet_total > 0 else 1.0
pet15_share = pet15_l / pet_total if pet_total > 0 else 0.0
pet_margin = pet1_share * pet1_margin + pet15_share * pet15_margin

print("\nCOMMERCIAL ASSUMPTIONS")
print("Glass and can contribution ($/L):", round(old_margin, 3))
print("1 L PET contribution ($/L):", round(pet1_margin, 3))
print("1.5 L PET contribution ($/L):", round(pet15_margin, 3))
print("Weighted PET contribution ($/L):", round(pet_margin, 3))

# Generate 4 COP x 2 electricity prices x 3 shift percentages = 24 scenarios
results = []

for shift in SHIFT_VALUES:
    shift_l = old_l * shift  # Litres transferred from glass and cans to PET

    # Cooling energy saved because PET is cooled to 18 C instead of 2 C
    thermal_saving = shift_l * CP_PRODUCT * (18 - 2) / 3600

    # Change in product contribution due to the format shift
    contribution_change = shift_l * (pet_margin - old_margin)

    for cop in COP_VALUES:
        saved_kwh = thermal_saving / cop  # Electricity saved at the selected COP

        for price in ELECTRICITY_PRICES:
            saved_cost = saved_kwh * price  # Monetary value of electricity saved
            net_benefit = contribution_change + saved_cost  # Product contribution change plus energy saving

            results.append({
                "Shift (%)": shift * 100,
                "Shift volume (L)": shift_l,
                "COP": cop,
                "Electricity price ($/kWh)": price,
                "Electricity saved (kWh)": saved_kwh,
                "Electricity saving ($)": saved_cost,
                "Product contribution change ($)": contribution_change,
                "Net benefit ($)": net_benefit
            })

results_df = pd.DataFrame(results)

# ============================================================
# 7. DISPLAY AND EXPORT RESULTS
# ============================================================

print("\nALL 24 SENSITIVITY SCENARIOS")
print("Number of scenarios:", len(results_df))
print(results_df.round(2).to_string(index=False))

print("\nNET BENEFIT BY SHIFT PERCENTAGE")
print(results_df.groupby("Shift (%)")["Net benefit ($)"].agg(["min", "mean", "max"]).round(2))

print("\nNET BENEFIT BY COP")
print(results_df.groupby("COP")["Net benefit ($)"].agg(["min", "mean", "max"]).round(2))

print("\nNET BENEFIT BY ELECTRICITY PRICE")
print(results_df.groupby("Electricity price ($/kWh)")["Net benefit ($)"].agg(["min", "mean", "max"]).round(2))

print("\nProfitable scenarios:", (results_df["Net benefit ($)"] > 0).sum(), "out of", len(results_df))
print("Net benefit range ($):", round(results_df["Net benefit ($)"].min(), 2),
      "to", round(results_df["Net benefit ($)"].max(), 2))

# Save the main outputs for reporting
df.to_csv("depth2_physics_results.csv", index=False)
hot.to_csv("depth2_hot_weather_results.csv", index=False)
results_df.to_csv("depth2_commercial_sensitivity.csv", index=False)

print("\nAll results exported successfully.")


import pandas as pd
import pyomo.environ as pyo
from pathlib import Path

# ==================================================
# DEPTH 4: OPTIMIZE THE COOLING PLAN FOR 27 AUGUST 2026
# ==================================================

# 1. FILE PATHS: ALL INPUTS AND OUTPUTS ARE ON THE DESKTOP
DATA = Path(r"C:\Users\Mahyar\Desktop")
PLAN = DATA / "plan-2026-08-27.xlsx"
PRICES = DATA / "prices-by-hour.csv"
SITE = DATA / "bms-site-hourly.csv"
WEATHER = DATA / "weather-2026-08-27.csv"
OUTPUT = DATA / "open-sea-plan.csv"
UNSEEN_OUTPUT = DATA / "open-unseen-day.csv"

# 2. MODEL PARAMETERS
H = range(24)
B = range(4)
TANK_KWH_PER_C = 60000 * 1.03 * 3.6 / 3600
TANK_MIN = -6.0
TANK_MAX = -1.0
INITIAL_TANK_TEMP = -1.0
CHILLER_MAX = 680.0
CHILLER_MIN = 40.0
DERATING = 0.01
EER = 2.5
COIL_KW = 15.0
TANK_GAIN_COEF = 0.25
PRODUCT_CP = 4.0
PRODUCT_DELTA_T = 32 - 18
BATCH_KWH_PER_L = PRODUCT_CP * PRODUCT_DELTA_T / 3600
BATCH_READY = [6, 10, 14, 18]
BATCH_DEADLINE = [10, 14, 18, 22]
BATCH_SIZE = 10000
PLATE_LIMIT = 14000

# 3. LOAD THE FILLING PLAN
if not PLAN.exists(): raise FileNotFoundError(f"Missing input file: {PLAN}")
plan = pd.read_excel(PLAN, sheet_name="Filling by hour", header=2)
if not {"timestamp", "pet_1_5l_l"}.issubset(plan.columns): raise ValueError(f"Unexpected filling-plan columns: {list(plan.columns)}")
plan["timestamp"] = pd.to_datetime(plan["timestamp"])
plan["hour"] = plan["timestamp"].dt.hour
plan["pet_1_5l_l"] = pd.to_numeric(plan["pet_1_5l_l"], errors="coerce").fillna(0)
production = plan.groupby("hour")["pet_1_5l_l"].sum().reindex(H, fill_value=0).to_dict()
production_load = {h: production[h] * BATCH_KWH_PER_L for h in H}

# 4. LOAD HOURLY ELECTRICITY PRICES
if not PRICES.exists(): raise FileNotFoundError(f"Missing input file: {PRICES}")
prices = pd.read_csv(PRICES, parse_dates=["timestamp"])
prices = prices[prices["timestamp"].dt.date == pd.Timestamp("2026-08-27").date()].copy()
if prices.empty: raise ValueError("No electricity prices found for 27 August 2026.")
prices["hour"] = prices["timestamp"].dt.hour
price = prices.groupby("hour")["price_usd_per_kwh"].mean().reindex(H)
if price.isna().any(): raise ValueError("Electricity prices must cover all 24 hours.")
price = price.to_dict()

# 5. LOAD OUTDOOR TEMPERATURES
if WEATHER.exists(): weather = pd.read_csv(WEATHER, parse_dates=["timestamp"])
elif SITE.exists(): weather = pd.read_csv(SITE, parse_dates=["timestamp"])
else: raise FileNotFoundError("Neither weather-2026-08-27.csv nor bms-site-hourly.csv was found.")
weather = weather[weather["timestamp"].dt.date == pd.Timestamp("2026-08-27").date()].copy()
if "outdoor_temp_c" not in weather.columns: raise ValueError("Weather data must contain outdoor_temp_c.")
weather["hour"] = weather["timestamp"].dt.hour
outdoor = weather.groupby("hour")["outdoor_temp_c"].mean().reindex(H)
if outdoor.isna().any(): raise ValueError("Weather data must cover all 24 hours.")
outdoor = outdoor.to_dict()

# 6. DECISION VARIABLES
# T[h] = tank temperature at the end of hour h, in degrees C.
# Q[h] = chiller cooling energy supplied during hour h, in thermal kWh.
# x[b,h] = litres from batch b cooled during hour h.
# Chiller electricity consumption = Q[h] / EER, in electrical kWh.

m = pyo.ConcreteModel()
m.H = pyo.RangeSet(0, 23)
m.S = pyo.RangeSet(0, 24)
m.B = pyo.RangeSet(0, 3)
m.T = pyo.Var(m.S, bounds=(TANK_MIN, TANK_MAX))
m.Q = pyo.Var(m.H, domain=pyo.NonNegativeReals)
m.x = pyo.Var(m.B, m.H, domain=pyo.NonNegativeReals)
m.T[0].fix(INITIAL_TANK_TEMP)
#m.T[24].fix(INITIAL_TANK_TEMP)

# 7. CONSTRAINT 1: EACH BATCH MUST BE COMPLETELY COOLED
# Each 10,000-litre batch must be cooled within its allowed time window.
def batch_total_rule(m, b): return sum(m.x[b, h] for h in m.H if BATCH_READY[b] <= h < BATCH_DEADLINE[b]) == BATCH_SIZE
m.BatchTotal = pyo.Constraint(m.B, rule=batch_total_rule)

# 8. CONSTRAINT 2: NO BATCH COOLING BEFORE READINESS OR AFTER DEADLINE
def batch_window_rule(m, b, h): return pyo.Constraint.Skip if BATCH_READY[b] <= h < BATCH_DEADLINE[b] else m.x[b, h] == 0
m.BatchWindow = pyo.Constraint(m.B, m.H, rule=batch_window_rule)

# 9. CONSTRAINT 3: PLATE COOLER HOURLY CAPACITY
# Total LE-P10 cooling cannot exceed 14,000 litres in any hour.
def plate_limit_rule(m, h): return sum(m.x[b, h] for b in m.B) <= PLATE_LIMIT
m.PlateLimit = pyo.Constraint(m.H, rule=plate_limit_rule)

# 10. CONSTRAINT 4: MINIMUM CHILLER COOLING OUTPUT
# Chillers must remain on, with a combined minimum output of 40 kW.
def chiller_min_rule(m, h): return m.Q[h] >= CHILLER_MIN
m.ChillerMin = pyo.Constraint(m.H, rule=chiller_min_rule)

# 11. CONSTRAINT 5: MAXIMUM CHILLER CAPACITY
# Combined rated capacity is derated by 1% for each degree above 15 C.
def chiller_max_rule(m, h): return m.Q[h] <= CHILLER_MAX * max(0, 1 - DERATING * max(outdoor[h] - 15, 0))
m.ChillerMax = pyo.Constraint(m.H, rule=chiller_max_rule)

# 12. CONSTRAINT 6: HOURLY TANK ENERGY BALANCE
# Tank thermal capacity = 61.8 kWh per degree C.
# Heat gain = 0.25 * (outdoor temperature - average tank temperature).
# Production load = production litres * 4 * 14 / 3600.
# LE-P10 load = cooled litres * 4 * 14 / 3600.
# Total load also includes the assumed fixed 15 kWh coil load.
# Correct balance: tank cooling stored = chiller cooling - total thermal load.
def tank_balance_rule(m, h):
    tank_average = (m.T[h] + m.T[h + 1]) / 2
    heat_gain = TANK_GAIN_COEF * (outdoor[h] - tank_average)
    batch_load = BATCH_KWH_PER_L * sum(m.x[b, h] for b in m.B)
    total_load = production_load[h] + batch_load + COIL_KW + heat_gain
    stored_change = TANK_KWH_PER_C * (m.T[h] - m.T[h + 1])
    return stored_change == m.Q[h] - total_load
m.TankBalance = pyo.Constraint(m.H, rule=tank_balance_rule)

# 13. OBJECTIVE FUNCTION: MINIMIZE TOTAL DAILY CHILLER ELECTRICITY COST
# Hourly electricity cost = electricity price * chiller thermal output / EER.
# The objective minimizes the sum of hourly electricity costs in USD.
def objective_rule(m): return sum(price[h] * m.Q[h] / EER for h in m.H)
m.Obj = pyo.Objective(rule=objective_rule, sense=pyo.minimize)

# 14. SOLVE THE OPTIMIZATION MODEL
# SOLVER AND INFEASIBILITY DIAGNOSTICS
solver = pyo.SolverFactory("highs")
if not solver.available(exception_flag=False): raise RuntimeError("Install HiGHS using: python -m pip install highspy")
print("Checking model feasibility...")
result = solver.solve(m, tee=True, load_solutions=False)
print("Solver status:", result.solver.status)
print("Termination:", result.solver.termination_condition)
if result.solver.termination_condition != pyo.TerminationCondition.optimal: raise RuntimeError("Model is infeasible. Inspect the constraint conflicts before changing operating limits.")
m.solutions.load_from(result)

# 15. EXTRACT THE OPTIMAL HOURLY PLAN
# Output cooling_litres is the total LE-P10 volume cooled during each hour.
# Output chillers_kwh is electrical energy, not thermal cooling energy.
rows = []
for h in H:
    litres = sum(pyo.value(m.x[b, h]) for b in m.B)
    cooling = pyo.value(m.Q[h])
    electric = cooling / EER
    rows.append({"hour": h, "tank_end_c": pyo.value(m.T[h + 1]), "cooling_litres": litres, "chillers_kwh": electric, "cost_usd": electric * price[h]})
optimal = pd.DataFrame(rows)
optimal.to_csv(OUTPUT, index=False)

# 16. BASELINE: ORIGINAL PLANNED BATCH COOLING HOURS
# Baseline cools one complete 10,000-litre batch at each readiness hour.
# The baseline tank is assumed to remain at -1 C throughout the day.
# This baseline calculation assumes excess minimum chiller output can be rejected.
baseline_batch = {h: 0.0 for h in H}
for h in BATCH_READY: baseline_batch[h] = BATCH_SIZE
baseline_rows = []
for h in H:
    heat_gain = TANK_GAIN_COEF * (outdoor[h] - INITIAL_TANK_TEMP)
    batch_load = baseline_batch[h] * BATCH_KWH_PER_L
    load = production_load[h] + batch_load + COIL_KW + heat_gain
    cooling = max(CHILLER_MIN, load)
    capacity = CHILLER_MAX * max(0, 1 - DERATING * max(outdoor[h] - 15, 0))
    if cooling > capacity: raise RuntimeError(f"Baseline exceeds chiller capacity in hour {h}.")
    electric = cooling / EER
    baseline_rows.append({"hour": h, "cooling": cooling, "electric": electric, "cost": electric * price[h]})
baseline = pd.DataFrame(baseline_rows)

# 17. CALCULATE ENERGY AND COST SAVINGS
base_kwh = baseline["electric"].sum()
opt_kwh = optimal["chillers_kwh"].sum()
base_cost = baseline["cost"].sum()
opt_cost = optimal["cost_usd"].sum()
saving_kwh = base_kwh - opt_kwh
saving_cost = base_cost - opt_cost
saving_pct = 100 * saving_kwh / base_kwh if base_kwh else 0

# 18. DISPLAY RESULTS
print("\nOPTIMIZATION RESULTS")
print("--------------------")
print(f"Baseline electricity:   {base_kwh:.2f} kWh")
print(f"Optimized electricity:  {opt_kwh:.2f} kWh")
print(f"Electricity saving:     {saving_kwh:.2f} kWh")
print(f"Electricity saving (%): {saving_pct:.2f}%")
print(f"Baseline cost:          ${base_cost:.2f}")
print(f"Optimized cost:         ${opt_cost:.2f}")
print(f"Cost saving:            ${saving_cost:.2f}")
print("\nOPTIMAL HOURLY PLAN")
print("-------------------")
print(optimal.round(2).to_string(index=False))
print("\nOutput saved to:", OUTPUT)


# Unseen-day forecast output (populate with your forecast results)
unseen = pd.DataFrame([{"quantity": "chillers_kwh", "hour": h, "point": None, "low80": None, "high80": None, "note": "Forecast not available; requires a validated hourly prediction model."} for h in H])
unseen = pd.concat([unseen, pd.DataFrame([{"quantity": "chillers_kwh", "hour": "day", "point": None, "low80": None, "high80": None, "note": "Daily forecast not available; hourly predictions are required."}])], ignore_index=True)
unseen.to_csv(UNSEEN_OUTPUT, index=False)
print("Unseen-day output:", UNSEEN_OUTPUT)



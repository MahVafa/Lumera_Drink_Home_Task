# Depth 2 – Formulation of Cooling Plan Optimization

## 1. Objective Function

The objective is to minimize the total electricity cost of operating the chillers over 24 hours on 27 August 2026.

**Minimize:**

Z = Sum over all hours of (electricity price × chiller electricity consumption)

Z = Σ [p(h) × Q(h) / EER]

Where:

- Z = total daily electricity cost (USD).
- p(h) = electricity price during hour h (USD/kWh).
- Q(h) = cooling energy supplied by chillers during hour h (thermal kWh).
- EER = chiller efficiency (2.5 kWh cooling per kWh electricity).

## 2. Decision Variables

| Variable | Description | Unit |
|---|---|---|
| T(h) | Glycol tank temperature at the end of hour h | °C |
| Q(h) | Cooling energy supplied by chillers during hour h | Thermal kWh |
| x(b,h) | Litres from batch b cooled during hour h | L |

Indices:

- h = 0, 1, ..., 23 (24 hourly periods).
- b = 1, 2, 3, 4 (four LE-P10 batches).

## 3. Constraints

### 3.1. Initial tank temperature

The tank starts at -1°C.

T(0) = -1°C

### 3.2. Tank temperature limits

The glycol tank temperature must remain between -6°C and -1°C.

-6 ≤ T(h) ≤ -1, for h = 0, ..., 24.

### 3.3. Batch cooling requirements

Each batch contains 10,000 litres and must be completely cooled within its allowed time window.

Sum of x(b,h) over the allowed hours = 10,000 L, for every batch b.

| Batch | Ready time | Deadline |
|---|---|---|
| 1 | 06:00 | 10:00 |
| 2 | 10:00 | 14:00 |
| 3 | 14:00 | 18:00 |
| 4 | 18:00 | 22:00 |

### 3.4. Batch availability

Cooling is allowed only after a batch is ready and before its deadline.

x(b,h) = 0 outside the allowed cooling window.

x(b,h) ≥ 0 for all batches and hours.

### 3.5. Plate cooler capacity

The total volume cooled through the plate cooler cannot exceed 14,000 litres per hour.

Sum of x(b,h) over all batches ≤ 14,000 L, for every hour h.

### 3.6. Minimum chiller output

The combined chillers must supply at least 40 kWh of cooling energy during every hour.

Q(h) ≥ 40 kWh, for every hour h.

### 3.7. Maximum chiller capacity

The combined rated cooling capacity is 680 kW. Capacity decreases by 1% for each degree Celsius above 15°C outdoor temperature.

Maximum cooling capacity in hour h:

680 × [1 - 0.01 × max(outdoor temperature(h) - 15, 0)]

Therefore:

Q(h) ≤ Maximum cooling capacity(h).

### 3.8. Glycol tank energy balance

The change in stored thermal energy must equal the cooling supplied by the chillers minus the total thermal load.

Tank cooling stored during hour h:

61.8 × [T(h) - T(h+1)]

Therefore:

61.8 × [T(h) - T(h+1)] = Q(h) - Total thermal load(h).

The tank thermal capacity is calculated as:

Tank capacity = (60,000 × 1.03 × 3.6) / 3,600

Tank capacity = 61.8 kWh per °C.

**Total thermal load** consists of four components:

1. Production cooling load:

   Production load(h) = [Production volume(h) × 4 × 14] / 3,600

2. Batch cooling load:

   Batch load(h) = [4 × 14 × Sum of x(b,h) over all batches] / 3,600

3. Fixed coil load:

   Coil load = 15 kWh per hour.

4. Glycol tank heat gain:

   Heat gain(h) = 0.25 × [Outdoor temperature(h) - Average tank temperature(h)]

   Average tank temperature(h) = [T(h) + T(h+1)] / 2

Therefore:

Total thermal load(h) = Production load(h) + Batch load(h) + Coil load + Heat gain(h).

The product temperature difference is 14°C (32°C inlet temperature minus 18°C outlet temperature).

## 4. Non-negativity

- Chiller cooling energy must be non-negative: Q(h) ≥ 0.
- Batch cooling volume must be non-negative: x(b,h) ≥ 0.

## 5. Main Model Assumptions

- The glycol tank is well mixed.
- The tank heat gain is calculated using the average tank temperature during each hour.
- Chiller EER is assumed constant at 2.5.
- Outdoor temperature and electricity prices are known for all 24 hours.
- Production cooling demand follows the original filling plan.
- The four LE-P10 batches can shift their cooling hours within their allowed time windows.
- Chiller electricity consumption equals thermal cooling energy divided by EER.

## 6. Scope and Limitations

This formulation optimizes the timing of the four LE-P10 batch-cooling operations and chiller cooling supply while respecting tank temperature, chiller capacity, and plate cooler limits.

The final tank temperature is not fixed in the current Python model. Consequently, the optimizer may finish the day with a colder tank than it started with. This can make the estimated savings optimistic because the energy needed to restore the initial tank condition is not included.

Also, the 40 kW minimum chiller output and 680 kW maximum capacity are power limits, while Q(h) represents energy supplied during a one-hour period. Their numerical values are equivalent only because each planning interval is one hour.

# Shallows – Physics-Based Cooling Model and Results

## 1. Objective

The objective of this analysis is to build a simple physics-based model of the chiller electricity meter (M4), validate it against measured data, and compare its performance with the pilot model.

The analysis also estimates the cooling-energy requirements of different packaging formats during hot weather and evaluates the potential commercial impact of shifting production from glass and cans to PET bottles.

The model uses thermodynamics.


## 2. Data and inputs

Three datasets were used:

| Dataset | Main variables |
|---|---|
| Cooling loop (15-minute) | Chiller power, glycol supply temperature, glycol return temperature |
| Site (hourly) | Outdoor temperature, humidity, solar radiation, cold-store temperature, site electricity |
| Filling (hourly) | Production volume by packaging format |

The hourly site and filling data were aligned with the 15-minute cooling-loop observations using hourly timestamps.

Hourly production volumes were not summed after this merge because doing so would count each hourly value four times.

### Equipment specifications

| Parameter | Value |
|---|---:|
| Number of chillers | 2 |
| Cooling capacity per chiller | 340 kW |
| Combined nominal cooling capacity | 680 kW |
| Electrical rating per chiller | 135 kW |
| Design glycol flow rate | 105 m³/h |
| Glycol density | 1.03 kg/L |
| Glycol specific heat capacity | 3.6 kJ/(kg . °C) |
| Pump electrical power | 44 kW |
| EER/COP reference value | 2.5 |

M4 measures chiller electricity and excludes pump electricity.


## 3. Thermodynamic principles and equations

### 3.1. Glycol mass flow rate

The cooling loop transfers heat from the process to the glycol.

The mass flow rate is estimated from the design volumetric flow rate and glycol density:

**Mass flow rate:**

`m = (Flow . Density) / 3600`

Where:

- m = glycol mass flow rate (kg/s)
- Flow = glycol volumetric flow rate (L/h)
- Density = glycol density (kg/L)
- 3600 = seconds per hour

Using the equipment specifications:

`m = (105,000 . 1.03) / 3600`

`m = 30.04 kg/s`

This calculation assumes that the actual glycol flow rate equals the design flow rate.

### 3.2. Cooling duty transferred by glycol

The heat transferred by the glycol is calculated using the sensible heat equation:

**Cooling duty:**

`Q = m . Cp . Delta T`

Where:

- Q = cooling duty (kW)
- m = glycol mass flow rate (kg/s)
- Cp = glycol specific heat capacity (kJ/(kg . °C))
- Delta T = glycol return temperature minus glycol supply temperature (°C)

`Delta T = Return Temperature - Supply Temperature`

Using the equipment specifications:

`Q = 30.04 . 3.6 . Delta T`

`Q = 108.15 . Delta T kW`

A larger temperature difference between glycol return and supply indicates a greater amount of heat transferred to the glycol, assuming constant mass flow and specific heat capacity.

### 3.3. Chiller electricity and COP

The coefficient of performance (COP) or EER expresses the relationship between cooling output and electrical input:

**COP:**

`COP = Cooling Duty / Electrical Power`

Rearranging:

**Electrical power:**

`Electrical Power = Cooling Duty / COP`

The model uses the following simplified assumptions:

- Normal conditions: COP = 2.5
- Hot conditions (Outdoor Temperature >= 35°C): COP = 2.0 Or COP = 1.5 or COP = 1 (3 scenarios)

These values are modelling assumptions. They are not COP values measured directly from the dataset.

### 3.4. Product cooling requirements

Different packaging formats have different assumed product outlet temperatures.

The product cooling requirement is calculated as:

**Thermal cooling energy:**

`Q = (Volume . Cp . Delta T) / 3600`

Where:

- Q = thermal energy required (kWh)
- Volume = product volume (L)
- Cp = product specific heat capacity (kJ/(L . °C))
- Delta T = product inlet temperature minus product outlet temperature (°C)
- 3600 = seconds per hour

The product specific heat capacity is approximated using a water-like value:

`Cp = 4.18 kJ/(L . °C)`

The assumed product temperatures are:

| Packaging format | Inlet temperature | Outlet temperature |
|---|---:|---:|
| Glass 330 ml | 35°C | 2°C |
| Can 330 ml | 35°C | 2°C |
| Can 500 ml | 35°C | 2°C |
| PET 1 L | 35°C | 18°C |
| PET 1.5 L | 35°C | 18°C |

The electrical energy required is:

`Electricity = Thermal Cooling Energy / COP`

Electricity cost is calculated as:

`Electricity Cost = Electricity . Electricity Tariff`

---

## 4. Physics-based model and assumptions

The physics model estimates chiller electricity using the glycol temperature difference and the assumed COP.

Its main calculations are:

`Delta T = Glycol Return Temperature - Glycol Supply Temperature`

`Cooling Duty = Glycol Mass Flow . Glycol Cp . Delta T`

`Physics Model Power = Cooling Duty / COP`

The following assumptions are applied:

1. Glycol flow is constant at the design value of 105 m³/h.
2. Glycol density is constant at 1.03 kg/L.
3. Glycol specific heat capacity is constant at 3.6 kJ/(kg . °C).
4. COP is 2.5 under normal conditions and 2.0 when outdoor temperature is at least 35°C.
5. The model uses the measured glycol supply and return temperatures.
6. Pump electricity is excluded because M4 measures chiller electricity only.
7. Product cooling calculations assume a 35°C inlet temperature and the outlet temperatures specified above.

The model does not estimate or fit regression coefficients. Its parameters come from equipment specifications and explicitly stated assumptions.

---

## 5. Model validation and comparison

Three model results are compared:

1. Original pilot model using its original inputs and random train/test split.
2. Fair pilot model using previous-hour inputs and a chronological split.
3. Physics-based model using glycol heat-transfer calculations and a chronological test period.

### 5.1. Original pilot model

The original pilot model uses:

- Squared outdoor temperature.
- Packed production volume.
- Aligned glycol return temperature.

Its reported test results are:

| Metric | Result |
|---|---:|
| Training observations | 13,034 |
| Test observations | 3,259 |
| R² | 0.936 |
| RMSE | 12.46 kW |
| Bias | -0.33% |

The reported test period ranges from 1 December 2025 to 19 May 2026.

The original results are strong. However, the random split mixes observations from different dates. In addition, the aligned glycol return temperature may contain information that would not be available before the prediction hour.

Therefore, these results may overstate the model's real operational forecasting performance.

### 5.2. Fair pilot model

To make the pilot model more representative of operational forecasting, its inputs were shifted to previous-hour values.

The evaluation also uses a chronological split:

- Training period: 1 December 2025 to 30 June 2026.
- Test period: 1 July 2026 to 30 November 2026.

The results are:

| Metric | Result |
|---|---:|
| Training observations | 20,321 |
| Test observations | 14,596 |
| R² | 0.464 |
| RMSE | 38.03 kW |
| Bias | +17.96% |

The model performs substantially worse than the original pilot results.

The positive bias indicates that the model overestimates average chiller power.

The difference in performance is consistent with the effect of using a chronological test period and previous-hour information instead of a random split and potentially future-aligned inputs.

### 5.3. Physics-based model

The physics model was evaluated on the same chronological test period as the fair pilot model.

| Metric | Result |
|---|---:|
| Reference observations | 20,325 |
| Test observations | 14,596 |
| R² | 0.583 |
| RMSE | 33.54 kW |
| Bias | -12.17% |

The physics model achieves:

- An R² improvement of 0.119 compared with the fair pilot model.
- Approximately 11.8% lower RMSE.
- A negative bias of 12.17%, meaning it underestimates average measured chiller power.

The physics model therefore performs better on these reported accuracy metrics than the fair pilot model.

However, the comparison is not fully equivalent in information timing. The physics model uses glycol supply and return temperatures measured at the same timestamp, whereas the fair pilot model uses previous-hour inputs.

Consequently, the physics model should be interpreted as a physics-based estimate using contemporaneous measurements, not as a fully previous-hour operational forecast.

### 5.4. Model comparison summary

| Model | R² | RMSE (kW) | Bias |
|---|---:|---:|---:|
| Original pilot | 0.936 | 12.46 | -0.33% |
| Fair pilot | 0.464 | 38.03 | +17.96% |
| Physics-based | 0.583 | 33.54 | -12.17% |

The original pilot has the strongest reported metrics, but its evaluation setup is less representative of operational forecasting.

Under the more realistic chronological evaluation, the physics model performs better than the fair pilot model. Its remaining negative bias indicates that its assumptions, particularly the fixed design flow and simplified COP, do not fully capture actual chiller behaviour.

---

## 6. Hot-weather cooling demand

The hot-weather analysis selects hourly observations where:

`Outdoor Temperature >= 35°C`

There are 32 hourly observations meeting this condition.

These observations are not necessarily one continuous hot week.

The assumed product inlet temperature is 35°C. Glass and cans are cooled to 2°C, while PET products are cooled to 18°C.

### 6.1. Thermal cooling demand by format

| Packaging format | Thermal cooling demand |
|---|---:|
| Glass 330 ml | 0.00 kWh |
| Can 330 ml | 1,328.32 kWh |
| Can 500 ml | 536.43 kWh |
| PET 1 L | 378.32 kWh |
| PET 1.5 L | 1,973.89 kWh |
| **Total** | **4,216.96 kWh** |

These figures represent thermal cooling energy, not electricity consumption.

PET products require less cooling per litre because their assumed outlet temperature is higher. However, PET 1.5 L accounts for the largest total cooling demand because of its production volume.

### 6.2. Electricity demand under different COP assumptions

Electrical energy is calculated as:

`Electricity = Thermal Cooling Energy / COP`

Using the total thermal cooling demand of 4,216.96 kWh:

| COP | Electricity consumption | Cost at $0.42/kWh |
|---:|---:|---:|
| 2.5 | 1,686.78 kWh | $708.45 |
| 2.0 | 2,108.48 kWh | $885.56 |
| 1.5 | 2,811.31 kWh | $1,180.75 |
| 1.0 | 4,216.96 kWh | $1,771.12 |

The results demonstrate the sensitivity of electricity consumption and cost to chiller efficiency.

The 35°C threshold is an analytical selection threshold. It should not be interpreted as a measured temperature at which production losses begin.

---

## 7. PET versus glass/can production shift

This section evaluates the potential impact of shifting some glass and can production to PET formats.

The analysis considers the contribution margin of each format and the potential electricity cost savings from reduced cooling requirements.

### 7.1. Commercial assumptions

The following values are illustrative assumptions, not verified company prices or production costs.

| Packaging format | Selling price | Production cost | Package volume |
|---|---:|---:|---:|
| Glass 330 ml | $0.85 | $0.55 | 0.33 L |
| Can 330 ml | $0.65 | $0.42 | 0.33 L |
| Can 500 ml | $0.80 | $0.55 | 0.50 L |
| PET 1 L | $1.00 or $1.50 | $0.75 | 1.00 L |
| PET 1.5 L | $1.50 or $2.00 | $0.95 | 1.50 L |

The PET selling prices are tested independently. No price multiplier is applied between PET formats.

The contribution per litre is:

`Contribution per L = (Selling Price - Production Cost) / Package Volume`

The existing weighted contribution of glass and cans is estimated at:

`Glass/Can Contribution = $0.64 per L`

### 7.2. Existing production mix

During the selected hot-weather observations:

- Total glass and can production volume: 48,667 L.
- PET 1 L share of PET production: 16.1%.
- PET 1.5 L share of PET production: 83.9%.

The analysis assumes that any shifted production follows this existing PET mix.

### 7.3. Shift scenarios

Three production-shift scenarios are considered:

| Shift percentage | Volume shifted |
|---:|---:|
| 20% | 9,733.4 L |
| 50% | 24,333.5 L |
| 100% | 48,667.0 L |

The commercial analysis considers:

- Two PET 1 L selling prices: $1.00 and $1.50.
- Two PET 1.5 L selling prices: $1.50 and $2.00.
- Four COP values: 2.5, 2.0, 1.5 and 1.0.
- Two electricity tariffs: $0.20 and $0.50/kWh.
- Three production-shift percentages: 20%, 50% and 100%.

This produces:

`Total Scenarios = 2 . 2 . 4 . 2 . 3 = 96`

### 7.4. Net benefit calculation

The change in contribution is calculated as:

`Delta Contribution = Shifted Volume . (PET Contribution per L - Glass/Can Contribution per L)`

The thermal cooling energy saved by shifting production from glass/cans to PET is:

`Q Saved = (Shifted Volume . Product Cp . Delta T) / 3600`

Using the assumed outlet temperatures:

`Q Saved = (Shifted Volume . 4.18 . (18 - 2)) / 3600`

The corresponding electricity saving is:

`Electricity Saved = Q Saved / COP`

The electricity cost saving is:

`Electricity Cost Saved = Electricity Saved . Electricity Tariff`

Finally, the net commercial benefit is:

`Net Benefit = Delta Contribution + Electricity Cost Saved`

This calculation assumes that the shifted volume would otherwise have been produced using glass or cans and that the replacement PET volume follows the existing PET production mix.

### 7.5. Commercial scenario results

Across the 96 scenarios:

| Result | Value |
|---|---:|
| Total scenarios | 96 |
| Profitable scenarios | 24 |
| Minimum net benefit | -$14,158.14 |
| Maximum net benefit | +$3,748.48 |

Only scenarios with a PET 1.5 L selling price of $2.00 produce positive net benefits in the tested scenario set.

For the combination of:

- PET 1 L selling price: $1.50.
- PET 1.5 L selling price: $2.00.

The estimated net benefit ranges are:

| Production shift | Net benefit range |
|---:|---:|
| 20% | $673.75 to $749.70 |
| 50% | $1,684.37 to $1,874.24 |
| 100% | $3,368.75 to $3,748.48 |

The ranges reflect the different COP and electricity tariff assumptions.

The results indicate that a shift towards PET can reduce cooling costs, but the commercial outcome depends strongly on PET selling prices and production costs.

These estimates should be treated as scenario analysis rather than a confirmed business case until actual commercial values are validated.

---

## 8. Response to the engineer's question

The analysis estimates cooling-energy requirements under hot-weather conditions and evaluates the impact of different packaging formats.

It does not establish a reliable number of litres of production lost during a hot week or the exact temperature at which production losses begin.

The 32 observations above 35°C are not necessarily a continuous hot week, and cooling demand alone cannot establish production losses.

Therefore, production losses and the temperature at which they begin are outside the scope of the current analysis.

---

## 9. Limitations

The main limitations are:

1. **Fixed glycol flow:** The model assumes the design flow rate of 105 m³/h. Actual flow measurements were not available in the model inputs.
2. **Simplified COP:** COP is assumed to be 2.5 under normal conditions and 2.0 above or at 35°C. Actual COP may vary with operating conditions.
3. **Product temperatures:** The 35°C inlet temperature and format-specific outlet temperatures are assumptions, not direct measurements.
4. **Product properties:** A water-like specific heat capacity of 4.18 kJ/(L . °C) is used for all products.
5. **Commercial assumptions:** Selling prices and production costs are illustrative and require validation.
6. **Model comparison:** The physics model uses contemporaneous glycol measurements, while the fair pilot uses previous-hour inputs. Their information timing is therefore not identical.
7. **Production losses:** The analysis estimates cooling-energy demand, not actual lost production or the temperature at which losses begin.

---

## 10. Overall conclusion

The physics-based model provides a transparent estimate of chiller electricity using glycol heat-transfer calculations and simplified COP assumptions.

On the chronological test period, it achieves an R² of 0.583 and an RMSE of 33.54 kW, outperforming the fair pilot model on both metrics. However, its use of contemporaneous glycol measurements means that the comparison is not fully equivalent in information timing.

The hot-weather analysis estimates a total thermal cooling demand of 4,216.96 kWh across 32 observations with outdoor temperatures of at least 35°C.

The PET shift scenarios show that reduced cooling requirements can create electricity savings. However, the overall commercial benefit is highly dependent on selling prices and production costs, particularly the PET 1.5 L selling price.

The model is therefore useful as a simplified physics-based estimate and scenario-analysis tool, but actual flow, COP, product temperatures and commercial values should be validated before using the results for operational or investment decisions.

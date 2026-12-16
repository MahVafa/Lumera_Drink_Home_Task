# Lumera Drinks – Applied Scientist Take-Home

## Project overview

This repository contains the analysis and deliverables prepared for the CoverTech – Lumera Drinks Applied Scientist take-home assignment. The work focuses on cooling-energy analysis, production scenarios, intervention assessment, and the formulation of a cooling optimization problem.

## Repository structure

| Folder / File | Contents |
|---|---|
| `data/` | Original assignment datasets, equipment specifications, production records, BMS measurements, and unseen-day planning files. |
| `work/` | Python scripts, data preparation, exploratory analysis, forecasting, engineering calculations, statistical tests, and optimization formulation. |
| `hand-over/` | Handover documentation describing completed work, key findings, limitations, and recommended next steps. |
| `ai-record/` | Record of AI assistance used during the assignment. |
| `owner-note.md` | Short, non-technical summary of the main findings for the business owner. |
| `your-ideas.md` | Additional ideas and recommendations for improving production planning and cooling-energy management. |

## Before running the Python scripts

The scripts use local file paths. Before running them on another computer, update the main directory path in each script to match the location of the downloaded project.

For example, replace:

```python
BASE = r"C:\Users\Mahyar\Desktop\Task_CoverTech"
```

with the actual project directory on your computer.

Check the following paths in the relevant scripts:

| File / Folder | Purpose |
|---|---|
| `data/bms-cooling-loop-15min.csv` | 15-minute cooling-loop and chiller measurements. |
| `data/bms-site-hourly.csv` | Hourly site and outdoor-temperature measurements. |
| `data/filling-hourly-by-format.csv` | Hourly production volumes by packaging format. |
| `data/equipment-ratings.xlsx` | Cooling equipment ratings and technical specifications. |
| `data/unseen-day/` | Unseen-day production plan, weather, and electricity prices. |

Also check the output paths in each script to ensure that generated CSV and other result files are saved in the intended project folders.

**Important:** Keep the original folder structure intact, particularly the relationship between `work/` and `data/`, unless you also update the corresponding paths in the scripts.

## Work completed and stopping point

- **Depth 1 – Data and forecasting:** Data inspection, cleaning decisions, cooling-energy analysis, and a pilot forecasting model. Chronological testing revealed weaker predictive performance than the initial pilot results, so further model validation is needed.
- **Depth 2 – Cooling physics and scenarios:** Estimated product cooling loads and evaluated the effects of cooling efficiency, electricity prices, and production shifting.
- **Depth 3 – Intervention assessment:** Evaluated Imre's July intervention. The adjusted analysis estimated a statistically significant cooling-energy reduction of 134.7 kWh/day (7.20%), rather than the suggested 30%.
- **Depth 4 – Optimization:** Developed a mathematical formulation for one-day cooling and production scheduling, but the optimization model was not completed or validated.

**Stopping point:** Depths 1–3 were completed and documented. Depth 4 remained at the formulation stage. No validated optimized production schedule was produced.

## Important note

Forecasting performance requires further validation, Depth 2 results are scenario-based estimates, and Depth 3 provides an adjusted statistical estimate rather than definitive proof of causality. Depth 4 should not be used for operational decisions until its model is completed and validated.

## Suggested starting point

Read this README first, then review `hand-over/` for the detailed handover and `work/` for the scripts, calculations, and technical results.

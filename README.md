# Lumera Drinks – Applied Scientist Take-Home

## Project overview

This submission investigates the relationship between production, cooling demand, and energy consumption at Lumera Drinks. The work combines data cleaning, predictive modelling, engineering calculations, and statistical evaluation of an operational intervention.

The analysis covers **Depths 1–3** of the assignment. Depth 4 was intentionally left unfinished to prioritize a more careful investigation of the data, physical cooling requirements, and claimed energy savings.

## Folder and file structure

| Folder / file | Contents |
|---|---|
| `work/` | Python scripts, analysis outputs, and technical reports for Depths 1–3. |
| `hand-over/` | Technical handover material explaining the approach, assumptions, findings, and limitations for the next engineer. |
| `owner-note.md` | A short, non-technical summary for Dario, focusing on the business findings and their implications. |
| `ai-record/` | Record of AI assistance chats, along with how AI was used during the assignment. |
| `your-ideas.md` | Suggestions for further improvements in production planning, inventory optimization, cooling management, data collection, and energy monitoring. |
| `README.md` | This overview of the submission and its completion status. |

## Work completed

**Depth 1 – Shore: Data and pilot-model assessment**

- Inspected and cleaned the supplied datasets.
- Documented data-quality issues and cleaning decisions.
- Evaluated the pilot model using the supplied inputs.
- Conducted a fairer chronological test using information available before the prediction period.

**Depth 2 – Shallows: Physics-based cooling analysis**

- Developed a physics-based cooling-demand model based on production volumes, product temperatures, and equipment characteristics.
- Compared physical cooling estimates with the pilot model.
- Investigated cooling requirements under different operating conditions.
- Formulated a one-day cooling-planning problem, including decision variables, constraints, and an objective.

**Depth 3 – Deep Water: Intervention assessment**

- Evaluated Imre's July intervention using before-and-after operational data.
- Estimated the adjusted daily energy saving and its 95% confidence interval.
- Tested the statistical significance of the estimated reduction.
- Calculated the minimum detectable saving and assessed whether the evidence supports the claimed improvement.

## Where I stopped

The submission stops at **Depth 3**.

**Depth 4 – Open Sea** was not completed. This means the unseen-day hourly forecasting were not delivered while the numerical optimization of the cooling plan was delivered without validation of results. 

The results should therefore be interpreted as an investigation of data quality, cooling physics and constraints, and production volume constraint.

## Important limitations

- Equipment ratings and engineering assumptions are not substitutes for direct measurements.
- The supplied M4 meter covers the two chillers, not the complete cooling plant.
- Model performance and intervention estimates should be interpreted within the limits of the available data.
- Further validation and operational monitoring are recommended before using the findings for automated decisions.

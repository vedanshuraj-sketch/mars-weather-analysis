# Mars Weather Analysis

**Exploring atmospheric pressure and temperature at Gale Crater with NASA Curiosity rover (REMS) measurements**

![Mars Weather Explorer dashboard](results/dashboard/Screenshot%202026-12-31%20182021.png)

> [!WARNING]
> **Current results are preliminary.** The missing-value code `-999` is still present in the processed data and is being counted as a real measurement. This distorts several averages and charts. See [Known data issue](#known-data-issue) before quoting any number.

## Contents

- [Purpose](#purpose)
- [Dataset](#dataset)
- [How it works](#how-it-works)
- [Getting started](#getting-started)
- [Using the dashboard](#using-the-dashboard)
- [Figures](#figures)
- [What the data shows so far](#what-the-data-shows-so-far)
- [Known data issue](#known-data-issue)
- [Limitations](#limitations)
- [Future work](#future-work)

## Purpose

Mars has a thin, mostly carbon dioxide atmosphere whose pressure and temperature change through the day and across seasons. This project turns raw rover instrument files into a clean table, charts and an interactive dashboard, so that students and other readers can explore those changes without working with NASA's archive format.

It asks:

1. How do pressure and temperature differ between the observed Sols (Martian days)?
2. How do they change with the local time of day?
3. How are pressure, temperature, wind and humidity related?

## Dataset

| Item | Detail |
|---|---|
| Source | [NASA Planetary Data System, REMS MODRDR](https://pds.nasa.gov/ds-view/pds/viewDataset.jsp?dsid=MSL-M-REMS-5-MODRDR-V1.0) |
| Archive | [Calibrated data at NMSU](https://atmos.nmsu.edu/PDS/data/PDS4/msl_rems_bundle/data_calibrated/) |
| Files used | 16 Sol files (`.TAB`), 40 columns each |
| Sols covered | 1, 9–15 and 17–24 |
| Measurements | 230,120 |

Main variables:

| Column | Meaning | Unit |
|---|---|---|
| `LMST` | Local Mean Solar Time (includes the Sol number) | text |
| `PRESSURE` | Atmospheric pressure | Pa |
| `AMBIENT_TEMP` | Ambient air temperature | K |
| `HORIZONTAL_WIND_SPEED` | Horizontal wind speed | m/s |
| `VERTICAL_WIND_SPEED` | Vertical wind speed | m/s |
| `LOCAL_RELATIVE_HUMIDITY` | Relative humidity | % |

`AMBIENT_TEMP_C` is derived as `AMBIENT_TEMP - 273.15`.

## How it works

1. **Collect** the Sol files from the NASA archive.
2. **Combine** them into one table, recording the source file of each row.
3. **Assess** missing values, duplicates, data types and sensor confidence flags.
4. **Clean** the data and convert temperatures to Celsius.
5. **Analyse** distributions, Sol-by-Sol variation and correlations.
6. **Visualise** the results as PNG figures and a Streamlit dashboard.

## Getting started

**Requirements:** Python with the packages below.

```bash
pip install pandas numpy matplotlib seaborn scipy jupyter streamlit plotly
```

**Run the analysis:** start Jupyter and run the notebooks in number order.

```bash
jupyter notebook
```

**Run the dashboard** from the project root, then open <http://localhost:8501>.

```bash
streamlit run dashboard/app.py
```

**Project layout:**

```text
mars-weather-analysis/
├── README.md
├── requriements.txt
├── dashboard/
│   └── app.py
├── data/
│   ├── raw/            # sol_00001 ... sol_00024 folders and MODRDR6.txt
│   └── processed/      # mars_weather_combined.csv, mars_weather_cleaned.csv
├── notebooks/
│   ├── 01_data_collection.ipynb
│   ├── 02_understanding_columns.ipynb
│   ├── 03_combine_mars_data.ipynb
│   ├── 04_data_quality_assessment.ipynb
│   ├── 05_data_cleaning.ipynb
│   ├── 06_exploratory_data_analysis.ipynb
│   ├── 07_martian_seasonal_analysis.ipynb
│   ├── 08_advanced_statistical_analysis.ipynb
│   └── 09_scientific_visualizations.ipynb
├── results/            # PNG figures
│   └── dashboard/      # dashboard screenshots
├── src/
└── visualizations/
```

## Using the dashboard

1. Set the **Martian Sol range** in the sidebar.
2. Set the **local time of day** (hour 0–23).
3. Read the summary cards: measurement count, average pressure, average temperature and Sols with data.
4. Open a tab:

| Tab | What it is for |
|---|---|
| Trends by Sol | Mean, minimum and maximum for each Sol |
| Daily cycle | Mean pressure and temperature for each local hour |
| Pressure vs temperature | Relationship between the two |
| Data coverage | How much data is available |
| Records | The underlying measurements |

### Pressure by Sol

![Dashboard pressure by Sol](results/dashboard/Screenshot%202026-12-31%20182040.png)

The line is the mean for each Sol and the shading runs from minimum to maximum. Gaps are Sols without data. Points at -1000 Pa are the missing-value code, not real pressure.

### Temperature by Sol

![Dashboard temperature by Sol](results/dashboard/Screenshot%202026-12-31%20182054.png)

Points near -1272 °C are the same code (`-999 K` converted to Celsius).

### Daily cycle

![Dashboard daily cycle](results/dashboard/Screenshot%202026-12-31%20182114.png)

Each point is the mean of all selected readings in that local hour. The sharp dip at hour 14, and the lower value at hour 13, should not be read as weather: they are consistent with missing-value codes in those hours.

## Figures

### Pressure trend

![Mean pressure by Sol](results/pressure_trend.png)

Mean pressure per Sol. The very low value at Sol 1 and the dips at Sols 9, 11, 13 and 20 come from the missing-value code.

### Temperature trend

![Mean temperature by Sol](results/temperature_trend.png)

Mean ambient temperature per Sol, affected on the same Sols.

### Pressure distribution

![Pressure distribution](results/pressure_distribution.png)

Most readings lie roughly between 650 and 800 Pa. The small bar near -1000 is invalid data.

### Temperature distribution

![Temperature distribution](results/temperature_distribution.png)

Most readings lie roughly between -100 and 0 °C. The bar near -1272 °C is invalid data.

### Pressure and temperature

![Pressure against temperature](results/pressure_temperature_relationship.png)

**Do not use the fitted line.** It is pulled by the invalid points. The main cluster of real readings suggests that warmer readings tend to have *lower* pressure, the opposite of the line's direction.

### Correlation matrix

![Correlation matrix](results/weather_correlation_heatmap.png)

**Do not quote these values yet.** Invalid codes affect the correlations, including the 0.80 between pressure and temperature. The vertical wind speed row is blank because no correlation could be calculated for it.

## What the data shows so far

These are approximate readings from the charts, using only parts not visibly affected by the missing-value code.

- **Between Sols:** on Sols 10, 12, 14, 15, 17–19 and 21–24, mean pressure is about **720–765 Pa** and mean temperature about **-56 to -37 °C**.
- **Pressure through the day:** highest at about 07:00 (near 785 Pa) and lowest in the mid-afternoon (near 690 Pa).
- **Temperature through the day:** coldest around 05:00 (near -75 °C) and warmest around midday to mid-afternoon (near -20 °C).

The daily-cycle values pool all Sols, so treat them as indicative until the data is cleaned.

## Known data issue

`-999` marks missing values, but it is still treated as a number. Judging from the histograms, this is about 2,000 readings (around 1%), enough to distort means, minimums, fitted lines and correlations.

**Suggested fix**, in `notebooks/05_data_cleaning.ipynb`, before converting to Celsius:

```python
import numpy as np

cols = ["PRESSURE", "AMBIENT_TEMP"]
mars[cols] = mars[cols].replace(-999, np.nan)
mars["AMBIENT_TEMP_C"] = mars["AMBIENT_TEMP"] - 273.15
```

Check the MODRDR6 format description for the codes used in other columns, then re-run the notebooks, replace the figures and screenshots, and update this document.

## Limitations

- 16 Sols are too few to describe a Martian season or year.
- Observations are not continuous, and coverage differs between Sols.
- Sensor confidence flags and uncertainties have not been used to filter the results shown here.
- Measurements describe the rover's location in Gale Crater, not all of Mars.
- Correlation does not show cause.

## Future work

- Fix the missing-value handling and apply sensor-specific quality rules.
- Add many more Sols, with solar longitude (Ls) for seasonal analysis.
- Show uncertainty and data coverage alongside averages.

---

*Data: NASA/JPL-Caltech Curiosity REMS, via the NASA Planetary Data System.*

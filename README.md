# Drought Subsidence Thesis Repository

This repository contains the code and LaTeX source files used for the master thesis:

**Spatial Patterns of Drought-Related Subsidence Risk in Belgium**

Authors:
- Calvin-Xinyu Wang
- Yuting Zhu

Master of Actuarial and Financial Engineering  
KU Leuven

---

## 1. Project overview

This thesis investigates the spatial patterns of drought-related subsidence risk in Belgium. The empirical analysis combines climate data, ground-motion observations, soil susceptibility measures, and municipality-level property-market data.

The repository documents the workflow used to construct the datasets, descriptive statistics, figures, empirical results, and final thesis manuscript.

The analysis uses:

- ERA5-Land climate data;
- European Ground Motion Service ground-motion data;
- Eurostat GISCO LAU municipal boundaries;
- European Soil Data Centre clay-content data;
- Statbel real estate and building-stock data.

The workflow includes:

1. climate-data preparation and drought-indicator construction;
2. property-data preparation;
3. subsidence-data preparation;
4. soil-susceptibility processing;
5. Stage 1: drought indicators and observed subsidence risk;
6. Stage 2: observed subsidence risk and property prices;
7. Stage 3: predicted subsidence pressure and property prices;
8. LaTeX preparation of the final thesis manuscript.

---

## 2. Folder structure

```text
Repository root/
│
├── README.md
├── requirements.txt
│
├── 00_shape_files/
├── 01_climate_data/
├── 02_property_data/
├── 03_subsidence_data/
├── 04_soil_data/
├── 05_stage1_drought_subsidence/
├── 06_stage2_subsidence_prices/
├── 07_stage3_pressure_prices/
└── 08_MThesis_latex/
```

### `00_shape_files`

This folder contains the code for preparing the Belgian municipality boundary layer used as the common spatial reference throughout the analysis.

Important note:
- The original shapefile inputs require preliminary processing in QGIS before running the Python scripts. This includes checking the source layer, selecting the relevant Belgian LAU boundaries, verifying the coordinate reference system, and exporting a clean local shapefile or GeoPackage for use in the code.

Main tasks:
- load the QGIS-preprocessed Eurostat GISCO LAU boundary file;
- filter the LAU layer to Belgian municipalities, if not already filtered during preprocessing;
- standardise the coordinate reference system;
- export the prepared municipality layer for later spatial aggregation and mapping steps.


### `01_climate_data`

This folder contains the code for preparing the ERA5-Land climate data and constructing drought-related climate indicators.

Main tasks:
- aggregate ERA5-Land grid-level climate variables to Belgian municipalities;
- construct SPI-type, SPEI-type, SSWI-type, and SSTI-type indicators;
- construct dry, hot, and dry-hot event indicators;
- generate climate descriptive statistics and repeated hotspot maps.

Related thesis sections:
- Chapter 2.3 Climate data
- Chapter 4.2 Climate conditions and hotspot patterns
- Table 4
- Figures 3–6

### `02_property_data`

This folder contains the code for preparing and describing the municipal property-price panel.

Main tasks:
- load the cleaned municipal property panel;
- generate descriptive statistics for property-market variables;
- construct price-trend and abnormal-growth figures.

Related thesis sections:
- Chapter 2.2 Property data
- Chapter 4.1 Property data
- Table 3
- Figure 2

### `03_subsidence_data`

This folder contains the code for preparing and describing the EGMS ground-motion data.

Important note:
- The raw EGMS subsidence files require preliminary processing in QGIS before running the Python scripts. The scripts assume that the relevant ground-motion files have already been checked, spatially prepared, and exported into a local format suitable for Python-based processing.

Main tasks:
- load the QGIS-preprocessed European Ground Motion Service observations;
- aggregate point-level or raster-based ground-motion information to the municipality-year level;
- construct signed ground-motion and recoded subsidence-risk measures;
- generate subsidence descriptive statistics and maps.

Related thesis sections:
- Chapter 2.4 Subsidence data
- Chapter 4.3 Ground motion, hotspot patterns and subsidence risk
- Table 5
- Figures 7–10

### `04_soil_data`

This folder contains the code for preparing the municipality-level soil susceptibility measure.

Main tasks:
- process raster-based clay-content data;
- aggregate clay content to Belgian municipalities;
- construct municipality-level clay-content variables;
- generate soil susceptibility descriptive statistics and maps.

Related thesis sections:
- Chapter 2.5 Soil susceptibility measure
- Chapter 4.4 Soil susceptibility
- Table 6
- Figure 11

### `05_stage1_drought_subsidence`

This folder contains the code for the first empirical stage: the relationship between drought indicators and observed subsidence risk.

Main tasks:
- build the annual climate-subsidence-soil master panel;
- compare candidate drought indicators;
- construct expanded drought features across different accumulation windows;
- estimate fixed-effects drought-subsidence models;
- estimate the final SPI-6 and SPI-6 × clay specifications.

Related thesis sections:
- Chapter 5 Drought indicators and subsidence risk
- Tables 7–10
- Appendix Tables A1–A2

### `06_stage2_subsidence_prices`

This folder contains the code for the second empirical stage: the relationship between observed subsidence risk and residential house prices.

Main tasks:
- estimate full-sample benchmark subsidence-price regressions;
- estimate exposed-sample hotspot interaction models;
- test whether the subsidence-price relationship is stronger in predefined hotspot areas.

Related thesis sections:
- Chapter 6 Subsidence and property prices
- Table 11
- Appendix Table A3

### `07_stage3_pressure_prices`

This folder contains the code for the third empirical stage: climate-based subsidence pressure and property prices.

Main tasks:
- estimate direct climate-price regressions;
- construct a predicted subsidence pressure index from climate and soil variables;
- compare candidate pressure models;
- project predicted pressure to the long property-price panel;
- estimate pressure-price regressions with different timing specifications.

Related thesis sections:
- Chapter 7 Climate-based subsidence pressure and property prices
- Table 12
- Table 13
- Appendix Tables A4–A6

### `08_MThesis_latex`

This folder contains the LaTeX source files for the thesis manuscript.

Main files:

- `main.tex`: main LaTeX document;
- `refs.bib`: bibliography file;
- `charts/`: figures exported from the empirical analysis;
- KU Leuven logos and other manuscript-related image files.

The LaTeX folder is included to document the final writing and reporting stage of the thesis. The figures in this folder are mainly generated from the earlier analysis folders and inserted into the final manuscript.

## 3. Code format

The submitted code contains both Jupyter Notebook (`.ipynb`) files and Python script (`.py`) files.

In this submission package:

- `01_climate_data`, `02_property_data`, `05_stage1_drought_subsidence`, `06_stage2_subsidence_prices`, and `07_stage3_pressure_prices` mainly contain Jupyter notebooks. These files document the construction of climate indicators, descriptive statistics, regression tables, and model comparisons.
- `03_subsidence_data` and `04_soil_data` mainly contain Python scripts. These files document the spatial processing of EGMS ground-motion data and clay-content data.
- `08_MThesis_latex` contains the LaTeX source files used to prepare the thesis manuscript.

Both file types are part of the submitted code documentation. The difference in format reflects the workflow during the thesis project: notebooks were mainly used for analysis, tables and figures, while Python scripts were mainly used for spatial data processing and reusable pipeline steps.

---

## 4. Data policy

Raw data files are not included in this submission package because several source datasets are large external datasets. Some shapefile and subsidence inputs also require manual preprocessing in QGIS before they can be used by the Python scripts. These QGIS-preprocessed intermediate files are not included in the repository unless explicitly stated.

The raw and intermediate data folders used during the project are therefore not included. Users who want to execute the full workflow need to download the relevant source data and adjust the local file paths at the beginning of the notebooks or scripts.

The original analysis used the following external data sources:

- ERA5-Land climate data from the Copernicus Climate Change Service;
- European Ground Motion Service data from the Copernicus Land Monitoring Service;
- Eurostat GISCO Local Administrative Unit boundaries;
- European Soil Data Centre clay-content data;
- Statbel real estate and building-stock data.

---

## 5. Execution note

The code is provided to document the workflow used in the thesis. Because raw input files are not included and some source datasets are large, the code may not run immediately without local path adjustments and access to the original data.

The recommended workflow follows the folder numbering:

1. `00_shape_files`
2. `01_climate_data`
3. `02_property_data`
4. `03_subsidence_data`
5. `04_soil_data`
6. `05_stage1_drought_subsidence`
7. `06_stage2_subsidence_prices`
8. `07_stage3_pressure_prices`
9. `08_MThesis_latex`

Before running the numbered workflow, users should first prepare the required shapefile and subsidence inputs in QGIS. The Python scripts in `00_shape_files` and `03_subsidence_data` assume that the relevant spatial inputs have already been cleaned or exported into a usable local format.

Some intermediate files generated in earlier folders are used as inputs in later folders. The LaTeX manuscript folder uses figures and tables produced by the empirical workflow.

## 6. LaTeX compilation note

The thesis manuscript is located in:

```text
08_MThesis_latex/
```

The main file is:

```text
08_MThesis_latex/main.tex
```

To compile the thesis locally, open this folder in a LaTeX editor or use Visual Studio Code with a LaTeX extension. The manuscript relies on the local figure files stored in the same folder, especially the `charts/` subfolder.

Depending on the local LaTeX installation, multiple compilation runs may be required to update cross-references, bibliography entries, tables, and figures.

---

## 7. Software requirements

The analysis was conducted in Python. Main packages include:

- pandas
- numpy
- geopandas
- matplotlib
- xarray
- cfgrib
- eccodes
- netCDF4
- shapely
- rasterio
- rasterstats
- pyproj
- fiona
- scikit-learn
- statsmodels
- linearmodels
- scipy
- openpyxl
- pyarrow
- jupyter
- rasterstats

A separate `requirements.txt` file provides the main package list.

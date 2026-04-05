# Drought Subsidence Thesis

Master Thesis Repository — Spatial Analysis of Drought-Related Subsidence Risk in Belgium

---

## 1. Project Overview

This project investigates the spatial patterns of drought-related subsidence risk in Belgium using:

* Climate data (ERA5-Land)
* Ground motion data (EGMS)
* Soil characteristics
* Exposure proxies (housing data, building counts, etc.)
* Municipality-level panel data construction
* Econometric modeling

The objective is to construct a reproducible spatial-panel framework for drought-related insurance loss proxy modeling.

---

## 2. Project Structure

```
Drought_Subsidence_Thesis/
│
├── data_clean/            # Raw data (NOT tracked by Git)
├── data_raw/              # Raw data (NOT tracked by Git)
├── data_processed/        # Intermediate datasets (NOT tracked)
├── data_final/            # Final panel dataset (NOT tracked)
│
├── scripts/               # Reproducible data pipeline
│   ├── 01_prepare_shapefile.py
│   ├── 02_process_climate.py
│   ├── 03.1_pre_process_subsidence.py
│   ├── 03.2_combine_subsidence_lau_year.py
│   ├── 03.3_subsidence_descriptive_stats.py
│   ├── 03.4_plot_subsidence_maps.py
│   ├── 03.5_identify_subsidence_hotspots.py
│   ├── 04_process_soil.py
│   ├── 05_build_exposure.py
│   ├── 06_merge_panel.py
│   ├── 07_model.py
│
├── notebooks/             # Exploratory analysis only
├── outputs/               # Figures, regression tables
│
├── environment.yml        # Conda environment lock file
└── README.md
```

### Data Policy

The following directories are intentionally excluded from Git tracking:

* `data_raw/`
* `data_processed/`
* `data_final/`

Each collaborator maintains local copies of datasets.

---

## 3. Environment Setup

This project uses Conda.

### Create environment

```
conda env create -f environment.yml
conda activate thesis
```

### If environment.yml is missing

```
conda create -n thesis python=3.11
conda activate thesis
conda install -c conda-forge geopandas rasterio xarray netcdf4 pandas numpy statsmodels scikit-learn
```

---

## 4. Branching Strategy

We follow a structured Git workflow.

### Branch Types

* `main` — Stable production branch (never develop directly here)
* `dev` — Integration branch
* `feature/*` — Individual development branches

Examples:

* `feature/subsidence`
* `feature/climate`
* `feature/panel`
* `feature/model`

---

## 5. Collaboration Workflow

### Daily Start

```
git checkout dev
git pull
```

### Create Feature Branch

```
git checkout -b feature/your-module-name
```

### Develop and Push

```
git add .
git commit -m "Clear description of changes"
git push -u origin feature/your-module-name
```

### Merge Process

Development flow:

```
feature/* → dev → main
```

1. Open Pull Request: `feature/*` → `dev`
2. Review and merge into `dev`
3. After milestone stabilization:

   ```
   git checkout main
   git merge dev
   git push
   ```

---

## 6. Coding Principles

* Never edit directly on `main`
* Commit frequently
* Keep scripts modular
* Ensure reproducibility
* Do not modify raw data files
* Maintain consistent CRS handling (EPSG:3035 preferred)

---

## 7. Research Pipeline (Conceptual)

1. Standardize municipality shapefile (LAU boundaries, CRS alignment)
2. Process climate indicators (ERA5 → municipality-level drought indices)
3. Process subsidence data (EGMS)
   - Pre-processing and quality filtering
   - Spatial aggregation to municipality level
   - Descriptive statistics and visualization
   - Hotspot identification
4. Process soil susceptibility (clay content → municipality-level)
5. Construct exposure proxies (building stock × house prices)
6. Build spatial panel dataset (municipality × year, 2016–2023)
7. Run econometric / risk modeling

---

## 8. Reproducibility

This repository is designed to:

* Separate raw data from code
* Ensure reproducible processing steps
* Maintain clean version control
* Minimize merge conflicts

---

## 9. Authors

* Calvin-Xinyu Wang
* Yuting Zhu

Master of Actuarial and Financial Engineering
KU Leuven

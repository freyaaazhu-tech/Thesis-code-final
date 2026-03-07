# -*- coding: utf-8 -*-
"""
04_01_exposure_mapping.py

Goal:
1) Build modeling master panel (CSV): municipality-year panel + grouping (region/name)
2) Build QGIS-ready GeoPackage with one layer per year: year_2010, year_2011, ...

Inputs:
- LAU_BE_master.gpkg (layer: lau_be_master) with GISCO_ID like "BE_11001"
- master_panel.csv with columns: code, year, log_price, ... (municipality-year panel)
- grouping.xlsx with columns: refnis, localité, Region (municipality-level lookup)
"""

from pathlib import Path
import pandas as pd
import geopandas as gpd
import fiona


# =========================
# 0) Paths (EDIT THESE)
# =========================
GPKG_PATH = Path(r"C:\Users\11841\Desktop\Thesis\LAU_BE_master.gpkg")
GPKG_LAYER = "lau_be_master"

MASTER_PANEL_PATH = Path(r"C:\Users\11841\Desktop\Thesis\Realestate\master_panel.csv")
GROUPING_XLSX_PATH = Path(r"C:\Users\11841\Desktop\Thesis\Realestate\Grouping.xlsx")
GROUPING_SHEET = "Sheet2"

OUT_DIR = Path(r"C:\Users\11841\Desktop\Thesis\outputs")
OUT_DIR.mkdir(parents=True, exist_ok=True)

OUT_MASTER_PANEL = OUT_DIR / "master_panel_with_grouping.csv"
OUT_GEO_PKG = OUT_DIR / "municipality_geo_panel.gpkg"


# =========================
# 1) Load municipality geometry
# =========================
print("GPKG exists:", GPKG_PATH.exists(), "|", GPKG_PATH)
if not GPKG_PATH.exists():
    raise FileNotFoundError(f"GPKG not found: {GPKG_PATH}")

layers = fiona.listlayers(GPKG_PATH)
print("Layers in gpkg:", layers)
if GPKG_LAYER not in layers:
    raise ValueError(f"Layer '{GPKG_LAYER}' not found. Available: {layers}")

gdf_muni = gpd.read_file(GPKG_PATH, layer=GPKG_LAYER)

# ---- fix: avoid YEAR vs year conflict when writing GPKG ----
if "YEAR" in gdf_muni.columns:
    gdf_muni = gdf_muni.rename(columns={"YEAR": "geo_year"})

# Derive 5-digit municipality code from GISCO_ID like "BE_11001"
if "GISCO_ID" not in gdf_muni.columns:
    raise KeyError(f"'GISCO_ID' not found in gpkg columns: {list(gdf_muni.columns)}")

gdf_muni["code"] = (
    gdf_muni["GISCO_ID"].astype(str)
    .str.replace("BE_", "", regex=False)
    .str.zfill(5)
)

# Keep only needed columns for geo output (you can keep more if you want)
geo_keep_cols = ["code", "LAU_NAME", "AREA_KM2", "POP_2024", "POP_DENS_2", "YEAR", "geometry"]
geo_keep_cols = [c for c in geo_keep_cols if c in gdf_muni.columns] + ["code", "geometry"]
geo_keep_cols = list(dict.fromkeys(geo_keep_cols))  # unique preserve order
gdf_muni = gdf_muni[geo_keep_cols].copy()

print("Municipalities:", len(gdf_muni), "| unique codes:", gdf_muni["code"].nunique())
if not gdf_muni["code"].is_unique:
    dup = gdf_muni[gdf_muni["code"].duplicated(keep=False)].sort_values("code")
    raise ValueError(f"Duplicate municipality codes in geometry!\n{dup[['code','GISCO_ID']].head(20)}")

print("CRS:", gdf_muni.crs)


# =========================
# 2) Load master panel (municipality-year)
# =========================
print("\nMASTER_PANEL exists:", MASTER_PANEL_PATH.exists(), "|", MASTER_PANEL_PATH)
if not MASTER_PANEL_PATH.exists():
    raise FileNotFoundError(f"Master panel not found: {MASTER_PANEL_PATH}")

df_panel = pd.read_csv(MASTER_PANEL_PATH)

required_panel_cols = {"code", "year"}
missing_panel_cols = required_panel_cols - set(df_panel.columns)
if missing_panel_cols:
    raise KeyError(f"master_panel.csv missing required columns: {missing_panel_cols}. "
                   f"Found: {list(df_panel.columns)}")

df_panel["code"] = df_panel["code"].astype(str).str.zfill(5)
df_panel["year"] = pd.to_numeric(df_panel["year"], errors="coerce").astype("Int64")

# Check duplicates
dup_n = df_panel.duplicated(["code", "year"]).sum()
if dup_n > 0:
    dups = df_panel[df_panel.duplicated(["code", "year"], keep=False)].sort_values(["code", "year"])
    raise ValueError(f"Found duplicated (code,year) rows in master_panel: {dup_n}\n{dups.head(20)}")

print("Panel rows:", len(df_panel), "| unique codes:", df_panel["code"].nunique(), "| years:", df_panel["year"].nunique())


# =========================
# 3) Load grouping (refnis -> name/region)
# =========================
print("\nGROUPING exists:", GROUPING_XLSX_PATH.exists(), "|", GROUPING_XLSX_PATH)
if not GROUPING_XLSX_PATH.exists():
    raise FileNotFoundError(f"Grouping Excel not found: {GROUPING_XLSX_PATH}")

df_group = pd.read_excel(GROUPING_XLSX_PATH, sheet_name=GROUPING_SHEET)

required_group_cols = {"refnis", "localité", "Region"}
missing_group_cols = required_group_cols - set(df_group.columns)
if missing_group_cols:
    raise KeyError(f"Grouping sheet missing columns: {missing_group_cols}. Found: {list(df_group.columns)}")

df_group = df_group.rename(columns={"refnis": "code", "localité": "localite", "Region": "region"})
df_group["code"] = df_group["code"].astype(str).str.zfill(5)

# Important: your screenshot shows duplicates for the same code (11001 appears twice).
# We deduplicate safely.
df_group = (
    df_group[["code", "localite", "region"]]
    .dropna(subset=["code"])
    .drop_duplicates()
)

# If still duplicates by code (e.g., same code appears multiple times with same values), keep first.
if df_group["code"].duplicated().any():
    # Check how many unique (localite, region) per code
    tmp = df_group.groupby("code").agg(n=("code", "size"), n_localite=("localite", "nunique"), n_region=("region", "nunique"))
    problematic = tmp[(tmp["n_localite"] > 1) | (tmp["n_region"] > 1)]
    if len(problematic) > 0:
        print("\nWARNING: Some codes map to multiple names/regions. Please fix grouping Excel.")
        print(problematic.head(20))
    # In any case, enforce 1 row per code
    df_group = df_group.drop_duplicates(subset=["code"], keep="first")

print("Grouping rows:", len(df_group), "| unique codes:", df_group["code"].nunique())


# =========================
# 4) Build modeling master panel (panel + grouping)
# =========================
df_master = df_panel.merge(df_group, on="code", how="left", validate="m:1")

# Diagnostics: missing grouping info
miss_region = df_master["region"].isna().mean()
miss_name = df_master["localite"].isna().mean()
print("\nMissing grouping - region rate:", miss_region)
print("Missing grouping - localite rate:", miss_name)

# Optional: show a few unmatched codes
if miss_region > 0:
    unmatched_codes = df_master.loc[df_master["region"].isna(), "code"].drop_duplicates().head(20).tolist()
    print("Unmatched codes in grouping (sample):", unmatched_codes)

# Save master panel for modeling
df_master.to_csv(OUT_MASTER_PANEL, index=False)
print("\nSaved:", OUT_MASTER_PANEL)


# =========================
# 5) Build QGIS-ready GeoPackage (one layer per year)
# =========================
# Safety: remove old gpkg if exists (avoid appending stale layers)
if OUT_GEO_PKG.exists():
    OUT_GEO_PKG.unlink()

years = sorted(df_master["year"].dropna().unique().tolist())
print("\nExporting GeoPackage layers for years:", years)

# Choose a column to check match rate for mapping (prefer log_price if exists)
check_col = "log_price" if "log_price" in df_master.columns else None

for y in years:
    df_y = df_master[df_master["year"] == y].copy()

    # Merge geometry (1:1 for each municipality in that year)
    gdf_y = gdf_muni.merge(df_y, on="code", how="left", validate="1:1")

    if check_col:
        match_rate = gdf_y[check_col].notna().mean()
        print(f"Year {y}: match rate ({check_col}) = {match_rate:.3f}")

    # Write layer
    gdf_y.to_file(OUT_GEO_PKG, layer=f"year_{int(y)}", driver="GPKG")

print("\nSaved:", OUT_GEO_PKG)
print("Done.")
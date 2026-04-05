from __future__ import annotations

from pathlib import Path
import sys
import time

import geopandas as gpd
import pandas as pd
import rasterio
from rasterstats import zonal_stats


REPO_ROOT = Path(__file__).resolve().parents[1]
LAU_PATH = REPO_ROOT / "data_processed" / "municipality_3035.gpkg"
SOIL_DIR = REPO_ROOT / "data_raw" / "soil"
OUTPUT_DIR = REPO_ROOT / "data_processed" / "soil"

CLAY_RASTER = SOIL_DIR / "Clay.tif"
AWC_RASTER = SOIL_DIR / "AWC.tif"
OUTPUT_PATH = OUTPUT_DIR / "soil_lau.parquet"
CSV_OUTPUT_PATH = OUTPUT_DIR / "soil_lau.csv"

STUDY_COUNTRY_CODE = "BE"
COUNTRY_CODE_CANDIDATES = ["CNTR_CODE", "COUNTRY", "ISO2", "ISO_CODE"]

LAU_ID_CANDIDATES = ["LAU_ID", "LAU_ID_1", "GISCO_ID", "NISCODE", "INS"]


def find_lau_id_column(gdf: gpd.GeoDataFrame) -> str:
    """Return the first plausible municipality id column."""
    for col in LAU_ID_CANDIDATES:
        if col in gdf.columns:
            return col
    raise ValueError(
        "Could not find a municipality ID column. "
        f"Checked: {', '.join(LAU_ID_CANDIDATES)}"
    )


def find_country_column(gdf: gpd.GeoDataFrame) -> str | None:
    """Return the first plausible country code column, if available."""
    for col in COUNTRY_CODE_CANDIDATES:
        if col in gdf.columns:
            return col
    return None


def filter_to_study_country(lau: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Restrict LAU polygons to the study country to avoid processing all of Europe."""
    country_col = find_country_column(lau)
    if country_col is None:
        print(
            "[WARN] No country code column found in LAU shapefile. "
            "Proceeding without country filter."
        )
        return lau

    filtered = lau[lau[country_col].astype(str) == STUDY_COUNTRY_CODE].copy()
    if filtered.empty:
        raise ValueError(
            f"No LAU polygons found for STUDY_COUNTRY_CODE={STUDY_COUNTRY_CODE!r} "
            f"using column {country_col!r}."
        )

    print(
        f"Filtered LAU polygons to country {STUDY_COUNTRY_CODE} "
        f"using column {country_col}: {len(filtered):,} polygons retained."
    )
    return filtered


def validate_inputs() -> None:
    missing = [
        str(path)
        for path in [LAU_PATH, CLAY_RASTER, AWC_RASTER]
        if not path.exists()
    ]
    if missing:
        raise FileNotFoundError(
            "Missing required input files:\n- " + "\n- ".join(missing)
        )


def load_lau() -> tuple[gpd.GeoDataFrame, str]:
    """Load municipality polygons and keep only the required ID + geometry."""
    lau = gpd.read_file(LAU_PATH)
    lau = filter_to_study_country(lau)
    lau_id_col = find_lau_id_column(lau)

    lau = lau[[lau_id_col, "geometry"]].copy()
    lau = lau.rename(columns={lau_id_col: "LAU_ID"})
    lau["LAU_ID"] = lau["LAU_ID"].astype(str)

    if lau.crs is None:
        raise ValueError("LAU shapefile has no CRS defined.")

    lau = lau[~lau.geometry.is_empty & lau.geometry.notna()].copy()
    return lau, lau_id_col


def project_to_raster_crs(
    lau: gpd.GeoDataFrame,
    raster_path: Path,
) -> gpd.GeoDataFrame:
    """Reproject municipality polygons to the CRS of the raster."""
    with rasterio.open(raster_path) as src:
        raster_crs = src.crs
    if raster_crs is None:
        raise ValueError(f"Raster has no CRS: {raster_path}")
    return lau.to_crs(raster_crs)


def compute_stats_for_raster(
    lau_in_raster_crs: gpd.GeoDataFrame,
    raster_path: Path,
    value_name: str,
    stats_to_compute: list[str],
) -> pd.DataFrame:
    """Compute municipality-level zonal statistics from a raster."""
    stats = zonal_stats(
        vectors=lau_in_raster_crs.geometry,
        raster=str(raster_path),
        stats=stats_to_compute,
        nodata=None,
        geojson_out=False,
        all_touched=False,
    )

    out = pd.DataFrame(stats)
    rename_map: dict[str, str] = {}
    for stat_name in stats_to_compute:
        if stat_name == "count":
            rename_map[stat_name] = f"{value_name}_n_pixels"
        else:
            rename_map[stat_name] = f"{value_name}_{stat_name}"
    out = out.rename(columns=rename_map)
    return out


def main() -> None:
    validate_inputs()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading LAU polygons...")
    lau, original_id_col = load_lau()
    print(f"Detected municipality ID column: {original_id_col}")
    print(f"Loaded {len(lau):,} municipality polygons after filtering.")

    clay_start = time.time()
    print("Projecting LAU polygons to clay raster CRS and computing clay zonal stats...")
    lau_clay = project_to_raster_crs(lau, CLAY_RASTER)
    clay_df = compute_stats_for_raster(
        lau_clay,
        CLAY_RASTER,
        "clay",
        stats_to_compute=["mean", "max", "percentile_90", "count"],
    )
    print(f"Clay zonal stats finished in {time.time() - clay_start:.1f} seconds.")

    awc_start = time.time()
    print("Projecting LAU polygons to AWC raster CRS and computing AWC zonal stats...")
    lau_awc = project_to_raster_crs(lau, AWC_RASTER)
    awc_df = compute_stats_for_raster(
        lau_awc,
        AWC_RASTER,
        "awc",
        stats_to_compute=["mean", "count"],
    )
    print(f"AWC zonal stats finished in {time.time() - awc_start:.1f} seconds.")

    soil = pd.concat(
        [
            lau[["LAU_ID"]].reset_index(drop=True),
            clay_df.reset_index(drop=True),
            awc_df.reset_index(drop=True),
        ],
        axis=1,
    )

    soil["clay_missing"] = soil[["clay_mean", "clay_max", "clay_percentile_90"]].isna().all(axis=1)
    soil["awc_missing"] = soil["awc_mean"].isna()
    soil["soil_low_pixel_support"] = (
        (soil["clay_n_pixels"] < 10) | (soil["awc_n_pixels"] < 10)
    )

    print("Saving outputs...")
    soil.to_parquet(OUTPUT_PATH, index=False)
    soil.to_csv(CSV_OUTPUT_PATH, index=False)

    print("Done.")
    print(f"Saved parquet: {OUTPUT_PATH}")
    print(f"Saved csv: {CSV_OUTPUT_PATH}")
    print()
    print("Coverage summary:")
    print(f"  Clay non-missing municipalities: {(~soil['clay_missing']).sum():,} / {len(soil):,}")
    print(f"  AWC non-missing municipalities:  {(~soil['awc_missing']).sum():,} / {len(soil):,}")
    print(f"  Low pixel support municipalities: {soil['soil_low_pixel_support'].sum():,} / {len(soil):,}")
    print()
    print("Summary statistics:")
    print(
        soil[[
            "clay_mean",
            "clay_max",
            "clay_percentile_90",
            "awc_mean",
            "clay_n_pixels",
            "awc_n_pixels",
        ]].describe()
    )
    print()
    print("Low pixel support preview:")
    print(
        soil.loc[
            soil["soil_low_pixel_support"],
            [
                "LAU_ID",
                "clay_n_pixels",
                "awc_n_pixels",
                "clay_mean",
                "clay_percentile_90",
                "clay_max",
                "awc_mean",
            ],
        ].head(10)
    )
    print()
    print("Preview:")
    print(soil.head())


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        raise
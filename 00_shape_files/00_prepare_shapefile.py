"""00_prepare_shapefile.py

Purpose
- Standardize the Belgium municipality boundary layer used throughout the thesis pipeline.
- Enforce a consistent CRS (EPSG:3035) for all spatial joins / raster aggregations.
- Perform basic geometry cleaning (drop empty/invalid geometries; attempt to repair).
- Optionally filter to Belgium when the country code field is present.
- Save a clean, stable output dataset in `data_processed/`.

Expected local layout (recommended)
- data_raw/shapefiles/municipality.(shp|gpkg|geojson)

Outputs
- data_processed/municipality_3035.gpkg  (layer: municipalities)

Run
- From project root (recommended):
    python scripts/00_prepare_shapefile.py

- With explicit paths:
    python scripts/00_prepare_shapefile.py --input path/to/file.shp --output data_processed/municipality_3035.gpkg
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import geopandas as gpd


def _project_root() -> Path:
    """Return repository root assuming this script lives in <root>/scripts/."""
    return Path(__file__).resolve().parents[1]


def _default_input_candidates(root: Path) -> list[Path]:
    """Common filenames users might store for the municipality layer."""
    shp_dir = root / "data_raw" / "shapefiles"
    return [
        shp_dir / "LAU_RG_01M_2024_3035.shp",
        shp_dir / "municipality.shp",
        shp_dir / "municipality.gpkg",
        shp_dir / "municipality.geojson",
        shp_dir / "lau.shp",
        shp_dir / "lau.gpkg",
    ]


def _pick_existing_path(candidates: list[Path]) -> Path | None:
    for p in candidates:
        if p.exists():
            return p
    return None


def _try_filter_belgium(gdf: gpd.GeoDataFrame) -> tuple[gpd.GeoDataFrame, str | None]:
    """Filter to Belgium if a recognizable country code column exists.

    Returns the possibly filtered GeoDataFrame and the column used (or None).
    """
    # Common columns in GISCO/Eurostat products
    candidates = [
        "CNTR_CODE",
        "CNTR_ID",
        "CNTR",
        "country",
        "COUNTRY",
        "ISO2",
        "ISO",
    ]

    for col in candidates:
        if col in gdf.columns:
            # Prefer exact match 'BE' but also tolerate 'BEL' if present
            vals = gdf[col].astype(str).str.upper()
            if (vals == "BE").any():
                return gdf.loc[vals == "BE"].copy(), col
            if (vals == "BEL").any():
                return gdf.loc[vals == "BEL"].copy(), col

    return gdf, None


def _repair_geometries(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Attempt to repair invalid geometries.

    Strategy:
    1) If GeoSeries.make_valid exists (shapely>=2), use it.
    2) Else fall back to buffer(0), which fixes many self-intersections.
    """
    geom = gdf.geometry

    # Drop empty geometries first
    gdf = gdf.loc[~geom.is_empty & geom.notna()].copy()

    try:
        # shapely 2.x
        gdf["geometry"] = gdf.geometry.make_valid()
    except Exception:
        # fallback: classic trick
        try:
            gdf["geometry"] = gdf.geometry.buffer(0)
        except Exception as e:
            raise RuntimeError(f"Failed to repair geometries: {e}") from e

    # Drop anything that is still empty after repair
    gdf = gdf.loc[~gdf.geometry.is_empty & gdf.geometry.notna()].copy()

    return gdf


def prepare_municipality_layer(
    input_path: Path,
    output_path: Path,
    target_epsg: int = 3035,
    filter_belgium: bool = True,
) -> None:
    if not input_path.exists():
        raise FileNotFoundError(
            f"Input file not found: {input_path}\n"
            "Place your boundary file under data_raw/shapefiles/ or pass --input explicitly."
        )

    print(f"[01_prepare_shapefile] Reading: {input_path}")
    gdf = gpd.read_file(input_path)

    if gdf.empty:
        raise ValueError("Loaded GeoDataFrame is empty. Check input path / file integrity.")

    print(f"[01_prepare_shapefile] Rows (raw): {len(gdf):,}")
    print(f"[01_prepare_shapefile] CRS (raw): {gdf.crs}")

    if filter_belgium:
        gdf2, used_col = _try_filter_belgium(gdf)
        if used_col is not None and len(gdf2) != len(gdf):
            print(
                f"[01_prepare_shapefile] Filtered to Belgium using column '{used_col}'. "
                f"Rows: {len(gdf2):,}"
            )
        else:
            print("[01_prepare_shapefile] Belgium filter skipped (no country column or no BE/BEL found).")
        gdf = gdf2

    # Basic geometry cleaning/repair
    gdf = _repair_geometries(gdf)
    print(f"[01_prepare_shapefile] Rows after geometry cleaning: {len(gdf):,}")

    # Ensure CRS exists; many operations require it
    if gdf.crs is None:
        raise ValueError(
            "Input layer has no CRS defined. Define it before running, or export a file with CRS."
        )

    # Reproject
    gdf = gdf.to_crs(epsg=target_epsg)
    print(f"[01_prepare_shapefile] CRS (standardized): EPSG:{target_epsg}")

    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Save as GeoPackage (stable, single-file output)
    layer_name = "municipalities"
    print(f"[01_prepare_shapefile] Writing: {output_path} (layer='{layer_name}')")
    gdf.to_file(output_path, driver="GPKG", layer=layer_name)

    print("[01_prepare_shapefile] Done.")


def parse_args(argv: list[str]) -> argparse.Namespace:
    root = _project_root()

    default_in = _pick_existing_path(_default_input_candidates(root))
    default_out = root / "data_processed" / "municipality_3035.gpkg"

    p = argparse.ArgumentParser(description="Standardize Belgium municipality boundary layer.")
    p.add_argument(
        "--input",
        type=Path,
        default=default_in,
        help=(
            "Path to municipality boundary file (.shp/.gpkg/.geojson). "
            "If omitted, the script searches under data_raw/shapefiles/."
        ),
    )
    p.add_argument(
        "--output",
        type=Path,
        default=default_out,
        help="Output path for standardized GeoPackage (default: data_processed/municipality_3035.gpkg).",
    )
    p.add_argument(
        "--epsg",
        type=int,
        default=3035,
        help="Target EPSG code for reprojection (default: 3035).",
    )
    p.add_argument(
        "--no-filter-belgium",
        action="store_true",
        help="Do not attempt to filter to Belgium even if a country code column exists.",
    )

    args = p.parse_args(argv)

    if args.input is None:
        # No candidate file found
        cand_list = "\n".join(str(pth) for pth in _default_input_candidates(root))
        p.error(
            "No default input file found.\n"
            "Place a boundary file at one of these locations, or pass --input explicitly:\n"
            f"{cand_list}"
        )

    return args


def main(argv: list[str]) -> int:
    args = parse_args(argv)

    prepare_municipality_layer(
        input_path=args.input,
        output_path=args.output,
        target_epsg=args.epsg,
        filter_belgium=not args.no_filter_belgium,
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

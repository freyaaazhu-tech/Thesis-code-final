# scripts/build_subsidence_point_year.py

from __future__ import annotations

import re
from pathlib import Path
import pandas as pd
import numpy as np

# ---------- Config ----------
BASE_DIR = Path(__file__).resolve().parents[1]  # project root
INPUT_DIR = BASE_DIR / "data_raw" / "subsidence"
OUT_DIR = BASE_DIR / "data_clean" / "subsidence"
OUT_DIR.mkdir(parents=True, exist_ok=True)

RMSE_THRESHOLD = 3.0  # main sample; you can later run a sensitivity check with 4.0

# Column names in EGMS Ortho CSV (as you described)
COL_PID = "pid"
COL_E = "easting"
COL_N = "northing"
COL_RMSE = "rmse"

# time-series columns are YYYYMMDD
TS_COL_RE = re.compile(r"^\d{8}$")

# ---------- Helpers ----------
def list_csv_files(input_dir: Path) -> list[Path]:
    files = sorted(input_dir.glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"No .csv files found in {input_dir.resolve()}")
    return files


def identify_ts_columns(df_columns: list[str]) -> list[str]:
    ts_cols = [c for c in df_columns if TS_COL_RE.match(str(c))]
    if not ts_cols:
        raise ValueError("No time-series columns (YYYYMMDD) detected.")
    # sort chronologically by column name
    ts_cols.sort()
    return ts_cols


def ts_cols_by_year(ts_cols: list[str]) -> dict[int, list[str]]:
    by_year: dict[int, list[str]] = {}
    for c in ts_cols:
        y = int(c[:4])
        by_year.setdefault(y, []).append(c)
    return by_year


def compute_yearly_metrics_wide(df: pd.DataFrame, ts_cols: list[str]) -> pd.DataFrame:
    """
    Compute per-(pid, year) annual displacement and range from wide time-series columns.
    Assumes no NA in time-series (you confirmed).
    """
    by_year = ts_cols_by_year(ts_cols)

    base_cols = [COL_PID, COL_E, COL_N, COL_RMSE]
    missing = [c for c in base_cols if c not in df.columns]
    if missing:
        raise KeyError(f"Missing required columns: {missing}")

    out_frames = []
    for year, cols in by_year.items():
        # first and last observation in that year (columns are sorted by date)
        first_col = cols[0]
        last_col = cols[-1]

        first_vals = df[first_col].to_numpy(dtype=float)
        last_vals = df[last_col].to_numpy(dtype=float)

        # annual displacement: last - first
        annual_disp = last_vals - first_vals

        # annual range (robust QA): max - min within year
        # Use numpy on the slice for speed
        year_vals = df[cols].to_numpy(dtype=float)
        annual_range = year_vals.max(axis=1) - year_vals.min(axis=1)

        n_obs_year = len(cols)

        tmp = df[base_cols].copy()
        tmp["year"] = year
        tmp["annual_disp_mm"] = annual_disp
        tmp["annual_range_mm"] = annual_range
        tmp["n_obs_year"] = n_obs_year
        out_frames.append(tmp)

    return pd.concat(out_frames, ignore_index=True)


def process_one_csv(path: Path) -> pd.DataFrame:
    # Read as strings first for column detection; numeric conversion is handled later
    df = pd.read_csv(path)

    # rmse filter
    if COL_RMSE not in df.columns:
        raise KeyError(f"{path.name}: column '{COL_RMSE}' not found.")
    df = df[df[COL_RMSE] <= RMSE_THRESHOLD].copy()

    # identify time-series columns
    ts_cols = identify_ts_columns(list(df.columns))

    # compute yearly metrics
    out = compute_yearly_metrics_wide(df, ts_cols)

    # Keep track of source file for debugging (optional)
    out["source_file"] = path.name
    return out


def deduplicate_point_year(df_all: pd.DataFrame) -> pd.DataFrame:
    """
    If same (pid, year) appears multiple times (overlapping windows),
    keep the record with:
    1) largest n_obs_year
    2) smallest rmse
    """
    # sort so best record appears first
    df_sorted = df_all.sort_values(
        by=["pid", "year", "n_obs_year", COL_RMSE],
        ascending=[True, True, False, True],
        kind="mergesort",
    )
    dedup = df_sorted.drop_duplicates(subset=["pid", "year"], keep="first").copy()
    return dedup


# ---------- Main ----------
def main():
    csv_files = list_csv_files(INPUT_DIR)
    parts = []
    for p in csv_files:
        print(f"Processing: {p.name}")
        part = process_one_csv(p)
        parts.append(part)

    df_all = pd.concat(parts, ignore_index=True)

    # Deduplicate across overlapping windows
    df_final = deduplicate_point_year(df_all)

    # Optional: basic QA stats
    print("Rows (before dedup):", len(df_all))
    print("Rows (after dedup): ", len(df_final))
    print("Years covered:      ", sorted(df_final["year"].unique().tolist()))

    # Output for QGIS: CSV with XY coordinates
    out_csv = OUT_DIR / "subsidence_point_year.csv"
    df_final.to_csv(out_csv, index=False)
    print("Saved:", out_csv.resolve())


if __name__ == "__main__":
    main()
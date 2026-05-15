from __future__ import annotations

from pathlib import Path
import warnings

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from matplotlib import colors as mcolors


# =========================
# User-configurable paths
# =========================
PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "soil"

# Input files
LAU_GPKG = PROJECT_ROOT / "data_processed" / "municipality_3035.gpkg"
SOIL_CSV = PROJECT_ROOT / "data_processed" / "soil" / "soil_lau.csv"

# Column names
LAU_ID_COL = "GISCO_ID"
SOIL_ID_COL = "GISCO_ID"
OUTPUT_ID_COL = "GISCO_ID"
SOIL_COLUMNS = [
    "clay_mean",
    "clay_percentile_90",
    "soil_low_pixel_support",
]

# Plot settings
DPI = 450
FIGSIZE_MAP = (9.5, 11.2)
FIGSIZE_HIST = (15, 4.8)
FIGSIZE_SCATTER = (8.5, 7.0)
FIGSIZE_PANEL = (16.0, 14.0)
N_BINS = 30
FONT_FAMILY = "DejaVu Sans"
TITLE_SIZE = 18
LABEL_SIZE = 14
TICK_SIZE = 12
BORDER_COLOR = "none"
MISSING_COLOR = "#f2f2f2"
LOW_SUPPORT_COLOR = "#4d4d4d"
CLAY_CMAP = mcolors.LinearSegmentedColormap.from_list(
    "clay_blue_vivid",
    ["#e6f2ff", "#b8dcff", "#73b7f2", "#2f8fd6", "#085c9c"],
)
COLOR_LIMITS = {
    "clay_mean": (0.02, 0.98),
    "clay_percentile_90": (0.02, 0.98),
}

DISPLAY_LABELS = {
    "clay_mean": "Mean clay content (%)",
    "clay_percentile_90": "90th percentile clay content (%)",
}


# =========================
# Helpers

def _set_plot_style() -> None:
    plt.rcParams.update(
        {
            "font.family": FONT_FAMILY,
            "font.size": LABEL_SIZE,
            "axes.titlesize": TITLE_SIZE,
            "axes.labelsize": LABEL_SIZE,
            "xtick.labelsize": TICK_SIZE,
            "ytick.labelsize": TICK_SIZE,
            "legend.fontsize": TICK_SIZE,
            "figure.titlesize": TITLE_SIZE,
        }
    )

# =========================
def _ensure_output_dir() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _pick_boundary_file() -> Path:
    if LAU_GPKG.exists():
        return LAU_GPKG

    alt_path = PROJECT_ROOT / "data" / "data_processed" / "municipality_3035.gpkg"
    if alt_path.exists():
        return alt_path

    raise FileNotFoundError(
        "Could not find LAU boundary file. Tried:\n"
        f"- {LAU_GPKG}\n"
        f"- {alt_path}"
    )


def _load_lau() -> gpd.GeoDataFrame:
    boundary_path = _pick_boundary_file()
    gdf = gpd.read_file(boundary_path)

    if LAU_ID_COL not in gdf.columns:
        raise KeyError(
            f"Boundary file does not contain required key column '{LAU_ID_COL}'. "
            f"Available columns: {list(gdf.columns)}"
        )

    gdf = gdf[[LAU_ID_COL, "geometry"]].copy()
    gdf[LAU_ID_COL] = gdf[LAU_ID_COL].astype(str).str.strip()
    gdf = gdf.rename(columns={LAU_ID_COL: OUTPUT_ID_COL})
    return gdf


def _load_soil() -> pd.DataFrame:
    soil_path = SOIL_CSV
    if not soil_path.exists():
        alt_path = PROJECT_ROOT / "data" / "data_processed" / "soil" / "soil_lau.csv"
        if alt_path.exists():
            soil_path = alt_path
        else:
            raise FileNotFoundError(
                "Could not find soil CSV. Tried:\n"
                f"- {SOIL_CSV}\n"
                f"- {alt_path}"
            )

    df = pd.read_csv(soil_path)
    required = [SOIL_ID_COL, *SOIL_COLUMNS]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise KeyError(
            f"Soil CSV is missing required columns: {missing}. "
            f"Available columns: {list(df.columns)}"
        )

    df = df[required].copy()
    df[SOIL_ID_COL] = df[SOIL_ID_COL].astype(str).str.strip()
    return df


def _merge_data() -> gpd.GeoDataFrame:
    lau = _load_lau()
    soil = _load_soil()

    merged = lau.merge(soil, on=OUTPUT_ID_COL, how="left", validate="1:1")

    n_missing = merged[["clay_mean", "clay_percentile_90"]].isna().all(axis=1).sum()
    if n_missing > 0:
        warnings.warn(
            f"{n_missing} municipalities have no soil values after merge.",
            stacklevel=2,
        )

    return merged


def _robust_limits(series: pd.Series, lower: float, upper: float) -> tuple[float, float]:
    s = pd.to_numeric(series, errors="coerce").dropna()
    if s.empty:
        return 0.0, 1.0

    vmin = float(s.quantile(lower))
    vmax = float(s.quantile(upper))

    if np.isclose(vmin, vmax):
        vmin = float(s.min())
        vmax = float(s.max())

    if np.isclose(vmin, vmax):
        vmax = vmin + 1e-6

    return vmin, vmax


def _save_figure(fig: plt.Figure, filename_stem: str) -> None:
    png_path = OUTPUT_DIR / f"{filename_stem}.png"
    fig.savefig(png_path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)


def plot_soil_map(
    gdf: gpd.GeoDataFrame,
    column: str,
    title: str,
    cmap,
    filename_stem: str,
    legend_label: str,
) -> None:
    fig, ax = plt.subplots(figsize=FIGSIZE_MAP)
    draw_soil_map(
        gdf=gdf,
        column=column,
        title=title,
        cmap=cmap,
        ax=ax,
        legend=True,
        legend_label=legend_label,
    )
    _save_figure(fig, filename_stem)


def draw_soil_map(
    gdf: gpd.GeoDataFrame,
    column: str,
    title: str,
    cmap,
    ax: plt.Axes,
    legend: bool,
    legend_label: str,
) -> None:
    missing_mask = gdf[column].isna()
    low_support_mask = gdf["soil_low_pixel_support"].fillna(False).astype(bool)

    lower_q, upper_q = COLOR_LIMITS.get(column, (0.02, 0.98))
    vmin, vmax = _robust_limits(gdf[column], lower=lower_q, upper=upper_q)

    if missing_mask.any():
        gdf.loc[missing_mask].plot(
            ax=ax,
            color=MISSING_COLOR,
            edgecolor="none",
            linewidth=0,
        )

    plotted = gdf.loc[~missing_mask].plot(
        column=column,
        ax=ax,
        cmap=cmap,
        vmin=vmin,
        vmax=vmax,
        edgecolor="none",
        linewidth=0,
        legend=legend,
        legend_kwds={
            "shrink": 0.82,
            "label": legend_label,
            "orientation": "horizontal",
            "pad": 0.018,
            "fraction": 0.040,
        } if legend else None,
    )

    if low_support_mask.any():
        gdf.loc[low_support_mask].boundary.plot(
            ax=ax,
            color=LOW_SUPPORT_COLOR,
            linewidth=0.18,
            alpha=0.9,
        )

    # Title removed for thesis layout consistency
    # ax.set_title(title, fontsize=TITLE_SIZE, pad=8)
    ax.set_axis_off()

    if legend:
        # Make colorbar typography cleaner when present.
        if fig_axes := plotted.get_figure().axes:
            cbar_axes = [a for a in fig_axes if a is not ax]
            for cax in cbar_axes:
                cax.tick_params(labelsize=TICK_SIZE, length=2)
                cax.set_title("")


def plot_histograms(df: pd.DataFrame) -> None:
    hist_specs = [
        ("clay_mean", "soil_histogram_clay_mean"),
        ("clay_percentile_90", "soil_histogram_clay_percentile_90"),
    ]

    # Use a shared y-axis scale across histograms for comparability
    max_count = 0
    for col, _ in hist_specs:
        s_tmp = pd.to_numeric(df[col], errors="coerce").dropna()
        counts, _ = np.histogram(s_tmp, bins=N_BINS)
        max_count = max(max_count, counts.max())

    for col, filename_stem in hist_specs:
        fig, ax = plt.subplots(figsize=(7.2, 5.2))
        s = pd.to_numeric(df[col], errors="coerce").dropna()

        ax.hist(
            s,
            bins=N_BINS,
            color="#2f8fd6",
            edgecolor="#ffffff",
            linewidth=0.9,
            alpha=0.95,
        )

        mean_val = s.mean()
        median_val = s.median()

        ax.axvline(
            mean_val,
            color="#083b66",
            linestyle="--",
            linewidth=1.8,
            alpha=0.95,
            label="Mean",
        )

        ax.axvline(
            median_val,
            color="#5c1a1a",
            linestyle="-.",
            linewidth=1.6,
            alpha=0.95,
            label="Median",
        )

        ax.set_ylim(0, max_count * 1.08)
        ax.set_xlabel(DISPLAY_LABELS.get(col, col))
        ax.set_ylabel("Number of municipalities")
        ax.grid(alpha=0.22, linewidth=0.6, linestyle="--")
        ax.legend(frameon=False, loc="upper right")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        fig.tight_layout()
        _save_figure(fig, filename_stem)


def plot_soil_panel_1x3(gdf: gpd.GeoDataFrame) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(18.0, 6.0))
    ax1, ax2, ax3 = axes.flatten()

    draw_soil_map(
        gdf=gdf,
        column="clay_mean",
        title="Clay mean",
        cmap=CLAY_CMAP,
        ax=ax1,
        legend=False,
        legend_label="Mean clay content (%)",
    )
    draw_soil_map(
        gdf=gdf,
        column="clay_percentile_90",
        title="Clay 90th percentile",
        cmap=CLAY_CMAP,
        ax=ax2,
        legend=False,
        legend_label="90th percentile clay content (%)",
    )

    # Plot data quality: low pixel support (binary map)
    quality_col = "soil_low_pixel_support"
    quality = gdf[quality_col].fillna(False).astype(int)

    gdf_q = gdf.copy()
    gdf_q[quality_col] = quality

    gdf_q.plot(
        column=quality_col,
        ax=ax3,
        cmap=mcolors.ListedColormap(["#f2f2f2", "#4d4d4d"]),
        edgecolor="none",
        linewidth=0,
        legend=True,
        legend_kwds={
            "orientation": "horizontal",
            "pad": 0.02,
            "fraction": 0.045,
            "ticks": [0, 1],
        },
    )

    # Panel title removed
    # ax4.set_title("Low pixel support (data quality)", fontsize=TITLE_SIZE, pad=8)
    ax3.set_axis_off()

    # Clean legend labels if a standard axes legend exists.
    legend_obj = ax3.get_legend()
    if legend_obj is not None:
        for text, label in zip(legend_obj.get_texts(), ["No", "Yes"]):
            text.set_text(label)

    # GeoPandas may create the colorbar on a separate axes instead of an axes legend.
    # In that case, relabel the colorbar ticks directly.
    fig_axes = fig.axes
    cbar_axes = [a for a in fig_axes if a not in [ax1, ax2, ax3]]
    for cax in cbar_axes:
        cax.set_xticks([0, 1])
        cax.set_xticklabels(["No", "Yes"])
        cax.tick_params(labelsize=TICK_SIZE, length=2)

    # Figure title removed
    # fig.suptitle("Municipality-level soil susceptibility indicators", fontsize=TITLE_SIZE + 3, y=0.985)
    fig.tight_layout()
    _save_figure(fig, "soil_map_panel_1x3")


def export_summary_table(df: pd.DataFrame) -> None:
    summary = df[["clay_mean", "clay_percentile_90"]].describe().T
    summary["missing_n"] = df[["clay_mean", "clay_percentile_90"]].isna().sum().values
    summary.to_csv(OUTPUT_DIR / "soil_summary_stats.csv")


def main() -> None:
    _ensure_output_dir()
    _set_plot_style()
    gdf = _merge_data()

    plot_soil_map(
        gdf=gdf,
        column="clay_mean",
        title="Municipality-level clay mean",
        cmap=CLAY_CMAP,
        filename_stem="map_clay_mean",
        legend_label="Mean clay content (%)",
    )
    plot_soil_map(
        gdf=gdf,
        column="clay_percentile_90",
        title="Municipality-level clay 90th percentile",
        cmap=CLAY_CMAP,
        filename_stem="map_clay_percentile_90",
        legend_label="90th percentile clay content (%)",
    )
    plot_soil_panel_1x3(gdf)
    plot_histograms(gdf)
    export_summary_table(gdf)

    print(f"Saved soil figures and summary table to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
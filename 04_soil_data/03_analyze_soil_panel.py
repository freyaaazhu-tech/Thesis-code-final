

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, Normalize


pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)
pd.set_option("display.max_rows", 200)
pd.set_option("display.float_format", lambda x: f"{x:.6f}")


def main():
    project_root = Path(__file__).resolve().parents[1]

    input_csv = project_root / "data_processed" / "soil" / "soil_lau.csv"
    boundary_gpkg = project_root / "data_processed" / "municipality_3035.gpkg"
    output_dir = project_root / "outputs" / "soil_descriptives"
    output_dir.mkdir(parents=True, exist_ok=True)

    fig_dpi = 400

    df = pd.read_csv(input_csv)

    print("\n=== First 15 rows ===")
    print(df.head(15).to_string(index=False))

    # ==================================================
    # 1) Full-sample summary statistics for clay_mean
    # ==================================================
    clay_summary = df["clay_mean"].describe(percentiles=[0.10, 0.25, 0.50, 0.75, 0.90])
    clay_summary_df = clay_summary.rename_axis("statistic").reset_index(name="clay_mean")

    print("\n=== Full-sample summary of clay_mean ===")
    print(clay_summary.to_string())

    # ==================================================
    # 2) Pixel support summary for clay_n_pixels
    # ==================================================
    clay_pixels_summary = df["clay_n_pixels"].describe(percentiles=[0.10, 0.25, 0.50, 0.75, 0.90])
    clay_pixels_summary_df = clay_pixels_summary.rename_axis("statistic").reset_index(name="clay_n_pixels")

    print("\n=== Full-sample summary of clay_n_pixels ===")
    print(clay_pixels_summary.to_string())

    # ==================================================
    # 3) Quality flags summary
    # ==================================================
    quality_summary_df = pd.DataFrame(
        {
            "metric": [
                "n_municipalities",
                "clay_missing_true",
                "awc_missing_true",
                "soil_low_pixel_support_true",
            ],
            "value": [
                len(df),
                int(df["clay_missing"].sum()),
                int(df["awc_missing"].sum()),
                int(df["soil_low_pixel_support"].sum()),
            ],
        }
    )

    print("\n=== Quality flags summary ===")
    print(quality_summary_df.to_string(index=False))

    # ==================================================
    # 4) Top / bottom municipalities by clay_mean
    # ==================================================
    top20_clay = df.nlargest(20, "clay_mean")[["GISCO_ID", "clay_mean", "clay_n_pixels", "clay_percentile_90", "soil_low_pixel_support"]]
    bottom20_clay = df.nsmallest(20, "clay_mean")[["GISCO_ID", "clay_mean", "clay_n_pixels", "clay_percentile_90", "soil_low_pixel_support"]]

    print("\n=== Top 20 municipalities by clay_mean ===")
    print(top20_clay.to_string(index=False))

    print("\n=== Bottom 20 municipalities by clay_mean ===")
    print(bottom20_clay.to_string(index=False))

    # ==================================================
    # 5) Export CSV tables
    # ==================================================
    clay_summary_path = output_dir / "clay_mean_full_sample_summary.csv"
    clay_pixels_summary_path = output_dir / "clay_n_pixels_full_sample_summary.csv"
    quality_summary_path = output_dir / "clay_quality_flags_summary.csv"
    top20_path = output_dir / "clay_mean_top20_municipalities.csv"
    bottom20_path = output_dir / "clay_mean_bottom20_municipalities.csv"

    clay_summary_df.to_csv(clay_summary_path, index=False)
    clay_pixels_summary_df.to_csv(clay_pixels_summary_path, index=False)
    quality_summary_df.to_csv(quality_summary_path, index=False)
    top20_clay.to_csv(top20_path, index=False)
    bottom20_clay.to_csv(bottom20_path, index=False)

    print("\nSaved CSV files:")
    print(f"- {clay_summary_path}")
    print(f"- {clay_pixels_summary_path}")
    print(f"- {quality_summary_path}")
    print(f"- {top20_path}")
    print(f"- {bottom20_path}")

    # ==================================================
    # 6) Build municipality map for clay_mean
    # Theme strictly aligned with subsidence styling:
    # - same figure size logic
    # - same edgecolor / linewidth
    # - same title / colorbar placement style
    # - blue family palette with light-to-dark progression
    # ==================================================
    muni_gdf = gpd.read_file(boundary_gpkg)

    merge_cols = [
        "GISCO_ID",
        "clay_mean",
        "clay_n_pixels",
        "clay_percentile_90",
        "clay_missing",
        "soil_low_pixel_support",
    ]
    map_gdf = muni_gdf.merge(df[merge_cols], on="GISCO_ID", how="left")

    # Fixed color scale for comparability in thesis discussion
    vmin = float(map_gdf["clay_mean"].min())
    vmax = float(map_gdf["clay_mean"].max())

    custom_colors = [
        "#f7fbff",
        "#bdd7e7",
        "#6baed6",
        "#3182bd",
        "#08519c",
    ]
    cmap = LinearSegmentedColormap.from_list("white_to_blue", custom_colors, N=256)
    norm = Normalize(vmin=vmin, vmax=vmax)

    output_map = output_dir / "clay_mean_map_belgium.png"

    fig, ax = plt.subplots(figsize=(8, 10))
    map_gdf.plot(
        column="clay_mean",
        cmap=cmap,
        norm=norm,
        linewidth=0.05,
        edgecolor="lightgrey",
        ax=ax,
        missing_kwds={"color": "#f0f0f0"},
    )

    ax.set_title("Municipality-level Mean Clay Content in Belgium", fontsize=14)
    ax.axis("off")

    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])

    cbar = fig.colorbar(
        sm,
        ax=ax,
        orientation="horizontal",
        fraction=0.04,
        pad=0.03,
    )
    cbar.set_label("Mean clay content (%)", fontsize=11)

    plt.savefig(output_map, dpi=fig_dpi, bbox_inches="tight")
    plt.close()

    print("\nSaved figure files:")
    print(f"- {output_map}")


if __name__ == "__main__":
    main()
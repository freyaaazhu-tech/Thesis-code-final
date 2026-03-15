from pathlib import Path
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm


def main():
    project_root = Path(__file__).resolve().parents[1]

    input_gpkg = project_root / "data_clean" / "subsidence_panel_2016_2023.gpkg"
    output_dir = project_root / "outputs" / "subsidence_maps"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_panel = output_dir / "subsidence_maps_panel_2016_2023.png"
    output_mean = output_dir / "subsidence_map_mean_2016_2023.png"

    gdf = gpd.read_file(input_gpkg)
    years = sorted(gdf["YEAR"].unique())

    # 固定色标范围
    vmin = -5
    vmax = 3

    # 自定义双向色带：
    # negative -> blue
    # zero -> white
    # positive -> grey
    custom_colors = [
        "#08519c",
        "#3182bd",
        "#6baed6",
        "#bdd7e7",
        "#f7fbff",
        "#e5e5e5",
        "#bdbdbd",
        "#7f7f7f",
        "#252525"
    ]

    cmap = LinearSegmentedColormap.from_list(
        "blue_white_grey",
        custom_colors,
        N=256
    )

    norm = TwoSlopeNorm(vmin=vmin, vcenter=0, vmax=vmax)

    # =========================
    # 1. 2x4 年度 panel 图
    # =========================
    fig, axes = plt.subplots(2, 4, figsize=(20, 11))
    axes = axes.flatten()

    for i, year in enumerate(years):
        ax = axes[i]
        gdf_year = gdf[gdf["YEAR"] == year]

        gdf_year.plot(
            column="annual_disp_mm_mean",
            cmap=cmap,
            norm=norm,
            linewidth=0.05,
            edgecolor="lightgrey",
            ax=ax,
        )

        ax.set_title(str(year), fontsize=12)
        ax.axis("off")

    fig.subplots_adjust(
        left=0.03,
        right=0.97,
        top=0.90,
        bottom=0.14,
        wspace=0.08,
        hspace=0.12
    )

    cbar_ax = fig.add_axes([0.33, 0.08, 0.28, 0.02])
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])

    cbar = fig.colorbar(sm, cax=cbar_ax, orientation="horizontal")
    cbar.set_label("Ground displacement (mm/year)", fontsize=11)

    fig.suptitle(
        "Municipality-level Ground Subsidence in Belgium (2016–2023)",
        fontsize=16
    )

    plt.savefig(output_panel, dpi=300, bbox_inches="tight")
    plt.close()

    print("Saved panel figure:", output_panel)

    # =========================
    # 2. 平均地图
    # =========================
    mean_gdf = (
        gdf.groupby("GISCO_ID", as_index=False)
        .agg({
            "CNTR_CODE": "first",
            "LAU_NAME": "first",
            "AREA_KM2": "first",
            "annual_disp_mm_count": "mean",
            "annual_disp_mm_mean": "mean",
            "annual_disp_mm_median": "mean",
            "geometry": "first"
        })
    )

    mean_gdf = gpd.GeoDataFrame(mean_gdf, geometry="geometry", crs=gdf.crs)

    fig, ax = plt.subplots(figsize=(8, 10))

    mean_gdf.plot(
        column="annual_disp_mm_mean",
        cmap=cmap,
        norm=norm,
        linewidth=0.05,
        edgecolor="lightgrey",
        ax=ax,
    )

    ax.set_title(
        "Mean Municipality-level Ground Subsidence in Belgium (2016–2023)",
        fontsize=14
    )
    ax.axis("off")

    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])

    cbar = fig.colorbar(
        sm,
        ax=ax,
        orientation="horizontal",
        fraction=0.04,
        pad=0.03
    )
    cbar.set_label("Mean ground displacement (mm/year)", fontsize=11)

    plt.savefig(output_mean, dpi=300, bbox_inches="tight")
    plt.close()

    print("Saved mean map:", output_mean)


if __name__ == "__main__":
    main()
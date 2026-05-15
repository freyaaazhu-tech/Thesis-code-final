from pathlib import Path
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import matplotlib.patches as mpatches


def main():

    # =========================
    # 路径设置
    # =========================
    project_root = Path(__file__).resolve().parents[1]

    input_csv = project_root / "data_clean" / "subsidence_panel_2016_2023.csv"
    input_gpkg = project_root / "data_clean" / "subsidence_panel_2016_2023.gpkg"

    output_dir = project_root / "outputs" / "subsidence_hotspots"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_csv = project_root / "data_clean" / "subsidence_hotspots.csv"
    output_map_mean = output_dir / "hotspot_mean_gradient.png"
    output_map_persistent = output_dir / "hotspot_persistent_gradient.png"

    # Figure settings for thesis-ready side-by-side placement
    FIGSIZE = (6.0, 6.0)   # square frame for identical side-by-side thesis figures
    OUTPUT_DPI = 450       # ppi/dpi for exported PNG files
    LEGEND_FONTSIZE = 10
    LEGEND_TITLE_FONTSIZE = 11
    MAP_AX_POSITION = [0.02, 0.12, 0.96, 0.95]
    LEGEND_ANCHOR = (0.02, 0.02)

    # =========================
    # 读取数据
    # =========================
    df = pd.read_csv(input_csv)
    gdf = gpd.read_file(input_gpkg)

    # geometry 只保留一份
    lau_geom = gdf[["GISCO_ID", "geometry"]].drop_duplicates().copy()

    # =========================
    # 1. 平均沉降热点
    # =========================
    mean_df = (
        df.groupby(["GISCO_ID", "CNTR_CODE", "LAU_NAME"], as_index=False)
        .agg(mean_subs=("annual_disp_mm_mean", "mean"))
    )

    # 分级函数
    def classify_mean_hotspot(x):
        if x <= -2.0:
            return 3
        elif x <= -1.5:
            return 2
        elif x <= -1.0:
            return 1
        else:
            return 0

    mean_df["hotspot_mean_class"] = mean_df["mean_subs"].apply(classify_mean_hotspot)

    # =========================
    # 2. 持续沉降热点
    # =========================
    threshold = -1.5

    persistent_df = (
        df.assign(low_subs=lambda x: x["annual_disp_mm_mean"] <= threshold)
        .groupby("GISCO_ID", as_index=False)
        .agg(n_low_years=("low_subs", "sum"))
    )

    def classify_persistent_hotspot(x):
        if x >= 6:
            return 3
        elif x >= 4:
            return 2
        elif x >= 2:
            return 1
        else:
            return 0

    persistent_df["hotspot_persistent_class"] = persistent_df["n_low_years"].apply(
        classify_persistent_hotspot
    )

    # =========================
    # 合并 hotspot 数据
    # =========================
    hotspot_df = mean_df.merge(persistent_df, on="GISCO_ID", how="left")
    hotspot_df.to_csv(output_csv, index=False)

    print("Saved hotspot table:", output_csv)

    # =========================
    # 合并 geometry
    # =========================
    map_mean = lau_geom.merge(
        hotspot_df[["GISCO_ID", "mean_subs", "hotspot_mean_class"]],
        on="GISCO_ID",
        how="left"
    )

    map_persistent = lau_geom.merge(
        hotspot_df[["GISCO_ID", "n_low_years", "hotspot_persistent_class"]],
        on="GISCO_ID",
        how="left"
    )

    # =========================
    # 定义渐变色
    # =========================
    hotspot_colors = [
        "#f0f0f0",  # non-hotspot
        "#bdd7e7",  # weak
        "#6baed6",  # moderate
        "#08519c"   # strong
    ]

    cmap = ListedColormap(hotspot_colors)

    # =========================
    # Mean hotspot legend
    # =========================
    mean_legend = [
        mpatches.Patch(
            color=hotspot_colors[0],
            label="Non-hotspot (mean displacement > -1.0 mm/year)"
        ),
        mpatches.Patch(
            color=hotspot_colors[1],
            label="Weak hotspot (-1.5 to -1.0 mm/year)"
        ),
        mpatches.Patch(
            color=hotspot_colors[2],
            label="Moderate hotspot (-2.0 to -1.5 mm/year)"
        ),
        mpatches.Patch(
            color=hotspot_colors[3],
            label="Strong hotspot (≤ -2.0 mm/year)"
        ),
    ]

    # =========================
    # Persistent hotspot legend
    # =========================
    persistent_legend = [
        mpatches.Patch(
            color=hotspot_colors[0],
            label="0–1 years with displacement ≤ -1.5 mm/year"
        ),
        mpatches.Patch(
            color=hotspot_colors[1],
            label="2–3 years with displacement ≤ -1.5 mm/year"
        ),
        mpatches.Patch(
            color=hotspot_colors[2],
            label="4–5 years with displacement ≤ -1.5 mm/year"
        ),
        mpatches.Patch(
            color=hotspot_colors[3],
            label="6–8 years with displacement ≤ -1.5 mm/year"
        ),
    ]

    # =========================
    # 3. Mean hotspot map
    # =========================
    fig, ax = plt.subplots(figsize=FIGSIZE)
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    ax.set_position(MAP_AX_POSITION)
    ax.set_anchor("C")

    map_mean.plot(
        column="hotspot_mean_class",
        cmap=cmap,
        linewidth=0.05,
        edgecolor="lightgrey",
        ax=ax
    )

    xmin, ymin, xmax, ymax = map_mean.total_bounds
    xpad = (xmax - xmin) * 0.015
    ypad = (ymax - ymin) * 0.015
    ax.set_xlim(xmin - xpad, xmax + xpad)
    ax.set_ylim(ymin - ypad, ymax + ypad)
    ax.margins(0)
    ax.axis("off")

    legend = fig.legend(
        handles=mean_legend,
        loc="lower left",
        bbox_to_anchor=LEGEND_ANCHOR,
        frameon=False,
        title="Mean subsidence classification",
        fontsize=LEGEND_FONTSIZE,
        title_fontsize=LEGEND_TITLE_FONTSIZE,
        handlelength=1.6,
        handleheight=0.8,
        labelspacing=0.55,
        borderaxespad=0.0
    )
    legend._legend_box.align = "left"

    plt.savefig(
        output_map_mean,
        dpi=OUTPUT_DPI,
        bbox_inches=None,
        facecolor="white"
    )
    plt.close()

    print("Saved mean hotspot map:", output_map_mean)

    # =========================
    # 4. Persistent hotspot map
    # =========================
    fig, ax = plt.subplots(figsize=FIGSIZE)
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    ax.set_position(MAP_AX_POSITION)
    ax.set_anchor("C")

    map_persistent.plot(
        column="hotspot_persistent_class",
        cmap=cmap,
        linewidth=0.05,
        edgecolor="lightgrey",
        ax=ax
    )

    xmin, ymin, xmax, ymax = map_persistent.total_bounds
    xpad = (xmax - xmin) * 0.015
    ypad = (ymax - ymin) * 0.015
    ax.set_xlim(xmin - xpad, xmax + xpad)
    ax.set_ylim(ymin - ypad, ymax + ypad)
    ax.margins(0)
    ax.axis("off")

    legend = fig.legend(
        handles=persistent_legend,
        loc="lower left",
        bbox_to_anchor=LEGEND_ANCHOR,
        frameon=False,
        title="Persistence of subsidence",
        fontsize=LEGEND_FONTSIZE,
        title_fontsize=LEGEND_TITLE_FONTSIZE,
        handlelength=1.6,
        handleheight=0.8,
        labelspacing=0.55,
        borderaxespad=0.0
    )
    legend._legend_box.align = "left"

    plt.savefig(
        output_map_persistent,
        dpi=OUTPUT_DPI,
        bbox_inches=None,
        facecolor="white"
    )
    plt.close()

    print("Saved persistent hotspot map:", output_map_persistent)


if __name__ == "__main__":
    main()
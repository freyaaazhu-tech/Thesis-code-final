from pathlib import Path
import geopandas as gpd
import pandas as pd


def main():
    # 1. 定位项目根目录
    project_root = Path(__file__).resolve().parents[1]

    # 2. 输入/输出路径
    input_dir = project_root / "data_clean" / "subsidence"
    output_csv = project_root / "data_clean" / "subsidence_panel_2016_2023.csv"
    output_gpkg = project_root / "data_clean" / "subsidence_panel_2016_2023.gpkg"

    print("Current working directory:", Path.cwd())
    print("Project root:", project_root)
    print("Input directory:", input_dir)
    print("Input exists:", input_dir.exists())

    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory does not exist: {input_dir}")

    # 3. 匹配文件
    files = sorted(input_dir.glob("subsidence_lau_*_clean.gpkg"))
    print("Matched files:")
    for f in files:
        print(" -", f.name)

    if not files:
        raise FileNotFoundError(f"No matching .gpkg files found in {input_dir}")

    # 4. 逐个读取并合并
    dfs = []
    for f in files:
        gdf = gpd.read_file(f)

        # 基本字段检查
        required_cols = {
            "GISCO_ID",
            "CNTR_CODE",
            "LAU_NAME",
            "AREA_KM2",
            "YEAR",
            "annual_disp_mm_count",
            "annual_disp_mm_mean",
            "annual_disp_mm_median",
            "geometry",
        }
        missing = required_cols - set(gdf.columns)
        if missing:
            raise ValueError(f"{f.name} is missing columns: {missing}")

        dfs.append(gdf)

    df = pd.concat(dfs, ignore_index=True)

    print("\nCombined shape:", df.shape)
    print("Columns:", list(df.columns))

    # 5. 排序
    df = df.sort_values(["GISCO_ID", "YEAR"]).reset_index(drop=True)

    # 6. 检查是否有重复 municipality-year
    dup_mask = df.duplicated(subset=["GISCO_ID", "YEAR"], keep=False)
    n_dup = dup_mask.sum()
    if n_dup > 0:
        print(f"\nWarning: found {n_dup} duplicated GISCO_ID-YEAR rows.")
        print(df.loc[dup_mask, ["GISCO_ID", "YEAR"]].head(20))
        raise ValueError("Duplicate GISCO_ID-YEAR combinations detected. Please inspect the source files.")

    # 7. 保存 CSV（去掉 geometry）
    df_no_geom = df.drop(columns="geometry")
    df_no_geom.to_csv(output_csv, index=False)
    print("\nCSV saved to:", output_csv)

    # 8. 保存 GPKG（保留 geometry）
    gdf_out = gpd.GeoDataFrame(df, geometry="geometry", crs=dfs[0].crs)
    gdf_out.to_file(output_gpkg, driver="GPKG")
    print("GPKG saved to:", output_gpkg)

    # 9. 简单检查
    print("\nPreview of CSV-like data:")
    print(df_no_geom.head())

    print("\nNumber of unique municipalities:", df["GISCO_ID"].nunique())
    print("Years covered:", sorted(df["YEAR"].unique().tolist()))
    print("Total rows:", len(df))


if __name__ == "__main__":
    main()

import pandas as pd

df = pd.read_csv(
    "/Users/calvinxywang/PycharmProjects/Drought_Subsidence_Thesis/data_clean/subsidence_panel_2016_2023.csv"
)

# 检查 municipality 和年份数量
n_muni = df["GISCO_ID"].nunique()
years = sorted(df["YEAR"].unique())

print("Municipalities:", n_muni)
print("Years:", years)
print("Expected rows:", n_muni * len(years))
print("Actual rows:", len(df))

duplicates = df[df.duplicated(subset=["GISCO_ID", "YEAR"], keep=False)]

print("Duplicate rows:", len(duplicates))

print(df[[
    "annual_disp_mm_count",
    "annual_disp_mm_mean",
    "annual_disp_mm_median"
]].isna().sum())

print(df["annual_disp_mm_mean"].describe())

print(df["annual_disp_mm_count"].describe())

df.groupby("YEAR")["annual_disp_mm_count"].mean()
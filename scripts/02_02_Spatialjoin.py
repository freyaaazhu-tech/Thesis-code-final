import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

# =========================================================
# 1 file paths
# =========================================================

climate_file = r"C:\Users\11841\Desktop\Thesis\ERA5-Land monthly averaged data from 1950 to present Full Dataset\climate_grid_1970plus_clean.csv"

shapefile_path = r"C:\Users\11841\Desktop\Thesis\LAU_BE_master.gpkg"

output_grid_with_muni = r"C:\Users\11841\Desktop\Thesis\ERA5-Land monthly averaged data from 1950 to present Full Dataset\climate_grid_with_muni_1970plus.csv"

output_muni_month = r"C:\Users\11841\Desktop\Thesis\ERA5-Land monthly averaged data from 1950 to present Full Dataset\climate_muni_month_master_1970plus.csv"


# =========================================================
# 2 read climate grid data
# =========================================================

print("Reading climate grid data...")
climate_df = pd.read_csv(climate_file, low_memory=False)
climate_df["time"] = pd.to_datetime(climate_df["time"])

print("climate_df shape:", climate_df.shape)
print("climate_df columns:", climate_df.columns.tolist())


# =========================================================
# 3 build unique grid-point table
# =========================================================

# spatial join 只需要对 unique grid points 做一次，不要对 100 多万行直接 join
grid_points = climate_df[["latitude", "longitude"]].drop_duplicates().copy()

print("unique grid points:", len(grid_points))

grid_points["geometry"] = [
    Point(xy) for xy in zip(grid_points["longitude"], grid_points["latitude"])
]

grid_gdf = gpd.GeoDataFrame(grid_points, geometry="geometry", crs="EPSG:4326")


# =========================================================
# 4 read municipality shapefile
# =========================================================

print("Reading municipality shapefile...")
muni_gdf = gpd.read_file(shapefile_path)

print("muni_gdf shape:", muni_gdf.shape)
print("muni_gdf columns:", muni_gdf.columns.tolist())
print("muni CRS:", muni_gdf.crs)

# 如果 municipality shapefile 不是 WGS84，经纬度坐标，要先转
if muni_gdf.crs != "EPSG:4326":
    muni_gdf = muni_gdf.to_crs("EPSG:4326")
    print("Converted municipality CRS to EPSG:4326")


# =========================================================
# 5 choose columns to keep from municipality shapefile
# =========================================================

# 先保守做法：保留所有字段，后面你再挑需要的
# 如果你已经知道 municipality id/name 列名，也可以只保留那几列

# 例如如果你有这些列，可自行改成：
# keep_cols = ["REFNIS", "NAME", "PROVINCE", "REGION", "geometry"]
# muni_gdf = muni_gdf[keep_cols]

# 这里默认保留所有列
muni_keep = muni_gdf.copy()


# =========================================================
# 6 spatial join: grid point -> municipality
# =========================================================
# =========================================================
# 6 spatial join: grid point -> municipality
# =========================================================

print("Running spatial join...")

grid_with_muni = gpd.sjoin(
    grid_gdf,
    muni_keep,
    how="left",
    predicate="intersects"
)

print("grid_with_muni shape:", grid_with_muni.shape)
print("missing municipality share:")
print(grid_with_muni[["GISCO_ID", "LAU_NAME", "CNTR_CODE"]].isna().mean())

# 只保留成功匹配到 municipality 的 grid points
grid_with_muni = grid_with_muni[grid_with_muni["GISCO_ID"].notna()].copy()

print("After dropping unmatched grid points:", grid_with_muni.shape)


# =========================================================
# 7 merge municipality info back to full climate panel
# =========================================================

print("Merging municipality info back to climate panel...")

grid_with_muni_df = pd.DataFrame(grid_with_muni.drop(columns="geometry"))

# 这里必须用 inner，只保留 matched grid cells
climate_with_muni = climate_df.merge(
    grid_with_muni_df,
    on=["latitude", "longitude"],
    how="inner"
)

# 补 year 和 month
climate_with_muni["time"] = pd.to_datetime(climate_with_muni["time"])
climate_with_muni["year"] = climate_with_muni["time"].dt.year
climate_with_muni["month"] = climate_with_muni["time"].dt.month

print("climate_with_muni shape:", climate_with_muni.shape)
print("columns after merge:", climate_with_muni.columns.tolist())


# =========================================================
# 8 save grid-level climate with municipality
# =========================================================

climate_with_muni.to_csv(output_grid_with_muni, index=False)
print("Saved grid-level file with municipality info:")
print(output_grid_with_muni)


# =========================================================
# 9 aggregate to municipality × month panel
# =========================================================

municipality_id_col = "GISCO_ID"
municipality_name_col = "LAU_NAME"

group_cols = [municipality_id_col, municipality_name_col, "time", "year", "month"]

muni_month = (
    climate_with_muni
    .groupby(group_cols, dropna=False)
    .agg(
        tp_mm=("tp_mm", "mean"),
        e_mm=("e_mm", "mean"),
        pev_mm=("pev_mm", "mean"),
        t2m_c=("t2m_c", "mean"),
        swvl1=("swvl1", "mean"),
        stl1_c=("stl1_c", "mean"),
        n_grid_cells=("latitude", "count")
    )
    .reset_index()
)

print("muni_month shape:", muni_month.shape)
print(muni_month.head())

# =========================================================
# 10 aggregate to municipality × month panel
# =========================================================

# !!! not this tzo in the file
#muni_gdf columns: ['GISCO_ID', 'CNTR_CODE', 'LAU_NAME', 'POP_2024', 'POP_DENS_2', 'AREA_KM2', 'YEAR', 'geometry']
# municipality_id_col = "REFNIS"
# municipality_name_col = "NAME"

municipality_id_col = "GISCO_ID"
municipality_name_col = "LAU_NAME"

group_cols = [municipality_id_col, municipality_name_col, "time", "year", "month"]

muni_month = (
    climate_with_muni
    .groupby(group_cols, dropna=False)
    .agg(
        tp_mm=("tp_mm", "mean"),
        e_mm=("e_mm", "mean"),
        pev_mm=("pev_mm", "mean"),
        t2m_c=("t2m_c", "mean"),
        swvl1=("swvl1", "mean"),
        stl1_c=("stl1_c", "mean"),
        n_grid_cells=("latitude", "count")
    )
    .reset_index()
)

print("muni_month shape:", muni_month.shape)
print(muni_month.head())

# =========================================================
# 11 save municipality-month climate panel
# =========================================================

muni_month.to_csv(output_muni_month, index=False)

print("Saved municipality-month panel:")
print(output_muni_month)

print("Done.")
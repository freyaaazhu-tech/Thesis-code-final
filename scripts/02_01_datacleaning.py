'''Generate the grid file'''
#import xarray as xr

# import cfgrib
#
# file_path = r"C:\Users\11841\Desktop\Thesis\ERA5-Land monthly averaged data from 1950 to present Full Dataset\data.grib"
#
# datasets = cfgrib.open_datasets(file_path)
#
# print(f"number of datasets: {len(datasets)}")
# for i, ds in enumerate(datasets):
#     print(f"\n=== dataset {i} ===")
#     print(ds)
#     print("variables:", list(ds.data_vars))
#
# import warnings
# warnings.filterwarnings("ignore", category=FutureWarning)
#
# import cfgrib
# import xarray as xr
# import pandas as pd
#
#
# # 读取并自动拆分 GRIB
# datasets = cfgrib.open_datasets(file_path)
#
# # 你当前文件里需要的几个 dataset
# ds0 = datasets[0]   # swvl1, stl1
# ds4 = datasets[4]   # tp, e, pev, ...
# ds7 = datasets[7]   # t2m, d2m, ...
#
# # -------------------------
# # 1. 提取需要的变量
# # -------------------------
# soil_ds = ds0[["swvl1", "stl1"]].copy()
# water_ds = ds4[["tp", "e", "pev"]].copy()
# temp_ds = ds7[["t2m"]].copy()
#
# # -------------------------
# # 2. 单位转换
# # -------------------------
# # precipitation / evaporation: meters -> mm
# water_ds["tp_mm"] = water_ds["tp"] * 1000
# water_ds["e_mm"] = water_ds["e"] * 1000
# water_ds["pev_mm"] = water_ds["pev"] * 1000
#
# # temperature: Kelvin -> Celsius
# temp_ds["t2m_c"] = temp_ds["t2m"] - 273.15
# soil_ds["stl1_c"] = soil_ds["stl1"] - 273.15
#
# # 只保留转换后的变量
# soil_ds = soil_ds[["swvl1", "stl1_c"]]
# water_ds = water_ds[["tp_mm", "e_mm", "pev_mm"]]
# temp_ds = temp_ds[["t2m_c"]]
#
# # -------------------------
# # 3. 转成长表 dataframe
# # -------------------------
# soil_df = soil_ds.to_dataframe().reset_index()
# water_df = water_ds.to_dataframe().reset_index()
# temp_df = temp_ds.to_dataframe().reset_index()
#
# # -------------------------
# # 4. merge 成一个基础 climate table
# # -------------------------
# climate_df = (
#     soil_df
#     .merge(water_df, on=["time", "latitude", "longitude"], how="outer")
#     .merge(temp_df, on=["time", "latitude", "longitude"], how="outer")
# )
#
# # 排序
# climate_df = climate_df.sort_values(["time", "latitude", "longitude"]).reset_index(drop=True)
#
# print(climate_df.head())
# print(climate_df.columns.tolist())
# print(climate_df.shape)
#
# # -------------------------
# # 5. 保存
# # -------------------------
# out_csv = r"C:\Users\11841\Desktop\Thesis\ERA5-Land monthly averaged data from 1950 to present Full Dataset\climate_grid_monthly.csv"
# climate_df.to_csv(out_csv, index=False)
#
# # print(f"Saved to: {out_csv}")

'''Check the results'''
# import warnings
# warnings.filterwarnings("ignore", category=FutureWarning)
#
# import cfgrib
#
# file_path = r"C:\Users\11841\Desktop\Thesis\ERA5-Land monthly averaged data from 1950 to present Full Dataset\data.grib"
#
# # 1. 读取 GRIB
# datasets = cfgrib.open_datasets(file_path)
#
# print(f"Number of datasets: {len(datasets)}")
#
# # 2. 看每个 dataset 里有什么变量
# for i, ds in enumerate(datasets):
#     print(f"\n=== dataset {i} ===")
#     print(list(ds.data_vars))
#
# # 3. 选需要的 dataset
# ds0 = datasets[0]   # swvl1, stl1
# ds4 = datasets[4]   # tp, e, pev
# ds7 = datasets[7]   # t2m
#
# # 4. 转 dataframe
# soil_df = ds0[["swvl1", "stl1"]].to_dataframe().reset_index()
# water_df = ds4[["tp", "e", "pev"]].to_dataframe().reset_index()
# temp_df = ds7[["t2m"]].to_dataframe().reset_index()
#
# # 5. 时间范围检查
# print("\n=== TIME RANGE ===")
# print("soil :", soil_df["time"].min(), "->", soil_df["time"].max(), "| n =", soil_df["time"].nunique())
# print("water:", water_df["time"].min(), "->", water_df["time"].max(), "| n =", water_df["time"].nunique())
# print("temp :", temp_df["time"].min(), "->", temp_df["time"].max(), "| n =", temp_df["time"].nunique())
#
# # 6. 经纬度检查
# print("\n=== SPATIAL RANGE ===")
# print("soil lat:", soil_df["latitude"].min(), "->", soil_df["latitude"].max())
# print("soil lon:", soil_df["longitude"].min(), "->", soil_df["longitude"].max())
#
# # 7. 缺失检查
# print("\n=== MISSING ===")
# print("soil missing:\n", soil_df.isna().mean())
# print("water missing:\n", water_df.isna().mean())
# print("temp missing:\n", temp_df.isna().mean())
#
# # 8. 数值范围检查
# print("\n=== VALUE SUMMARY ===")
# print("soil:\n", soil_df[["swvl1", "stl1"]].describe())
# print("water:\n", water_df[["tp", "e", "pev"]].describe())
# print("temp:\n", temp_df[["t2m"]].describe())

'''
Number of datasets: 9

=== dataset 0 ===
['swvl1', 'stl1']

=== dataset 1 ===
['swvl2', 'stl2']

=== dataset 2 ===
['swvl3', 'stl3']

=== dataset 3 ===
['swvl4', 'stl4']

=== dataset 4 ===
['sro', 'ssro', 'es', 'smlt', 'sf', 'sshf', 'slhf', 'ssrd', 'strd', 'ssr', 'str', 'e', 'ro', 'tp', 'pev']

=== dataset 5 ===
['sro', 'ssro', 'es', 'smlt', 'sf', 'sshf', 'slhf', 'ssrd', 'strd', 'ssr', 'str', 'e', 'ro', 'tp', 'pev']

=== dataset 6 ===
['asn', 'rsn', 'sd', 'src', 'skt', 'tsn', 'lmlt', 'lmld', 'lblt', 'ltlt', 'lshf', 'lict', 'licd']

=== dataset 7 ===
['lai_lv', 'lai_hv', 'sp', 'u10', 'v10', 't2m', 'd2m', 'fal']

=== dataset 8 ===
['sde', 'evatc', 'evabs', 'evaow', 'evavt', 'snowc']

=== TIME RANGE ===
soil : 1950-01-01 00:00:00 -> 2026-01-01 00:00:00 | n = 913
water: 1950-01-01 00:00:00 -> 2026-01-01 00:00:00 | n = 647
temp : 1950-01-01 00:00:00 -> 2026-01-01 00:00:00 | n = 913

=== SPATIAL RANGE ===
soil lat: 49.0 -> 52.0
soil lon: 2.0 -> 7.0

=== MISSING ===
soil missing:
 time                   0.000000
latitude               0.000000
longitude              0.000000
swvl1                  0.101834
stl1                   0.101834
number                 0.000000
step                   0.000000
depthBelowLandLayer    0.000000
valid_time             0.000000
dtype: float64
water missing:
 time          0.000000
latitude      0.000000
longitude     0.000000
tp            0.101834
e             0.101834
pev           0.101834
number        0.000000
step          0.000000
surface       0.000000
valid_time    0.000000
dtype: float64
temp missing:
 time          0.000000
latitude      0.000000
longitude     0.000000
t2m           0.101834
number        0.000000
step          0.000000
surface       0.000000
valid_time    0.000000
dtype: float64

=== VALUE SUMMARY ===
soil:
               swvl1          stl1
count  1.296460e+06  1.296460e+06
mean   3.299948e-01  2.833643e+02
std    6.536141e-02  5.915332e+00
min    5.372620e-02  2.676511e+02
25%    2.877808e-01  2.781866e+02
50%    3.466949e-01  2.831667e+02
75%    3.793335e-01  2.887015e+02
max    7.211914e-01  2.983823e+02
water:
                   tp              e            pev
count  918740.000000  918740.000000  918740.000000
mean        0.002319      -0.001657      -0.003263
std         0.001115       0.001050       0.001919
min         0.000048      -0.004539      -0.015951
25%         0.001503      -0.002647      -0.004823
50%         0.002218      -0.001493      -0.003113
75%         0.003000      -0.000645      -0.001464
max         0.010193       0.000087       0.000055
temp:
                 t2m
count  1.296460e+06
mean   2.830194e+02
std    5.836051e+00
min    2.619302e+02
25%    2.782223e+02
50%    2.827936e+02
75%    2.882430e+02
max    2.974154e+02
'''

''''''
import pandas as pd

file_path = r"C:\Users\11841\Desktop\Thesis\ERA5-Land monthly averaged data from 1950 to present Full Dataset\climate_grid_monthly.csv"

climate_df = pd.read_csv(file_path)

print(climate_df.shape)
print(climate_df.columns)

climate_df["time"] = pd.to_datetime(climate_df["time"])


climate_1970 = climate_df[climate_df["time"] >= "1970-01-01"]
climate_1970 = climate_1970[
    [
        "time",
        "latitude",
        "longitude",
        "tp_mm",
        "e_mm",
        "pev_mm",
        "t2m_c",
        "swvl1",
        "stl1_c"
    ]
]
print(climate_1970.columns)
print(climate_1970["time"].min(), climate_1970["time"].max())
print(len(climate_1970))
climate_1970.to_parquet(
    r"C:\Users\11841\Desktop\Thesis\ERA5-Land monthly averaged data from 1950 to present Full Dataset\climate_grid_1970plus.parquet",
    index=False
)
climate_1970.to_csv(
    r"C:\Users\11841\Desktop\Thesis\ERA5-Land monthly averaged data from 1950 to present Full Dataset\climate_grid_1970plus_clean.csv",
    index=False
)

###In this step, data needed has been retrived and filtered 1970 and plus

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# 项目路径
project_root = Path(__file__).resolve().parents[1]
data_path = project_root / "data_clean" / "subsidence_panel_2016_2023.csv"

# 读取数据
df = pd.read_csv(data_path)

print("Rows:", len(df))
print("Municipalities:", df["GISCO_ID"].nunique())
print("Years:", sorted(df["YEAR"].unique()))

# ==============================
# 1. 总体描述统计
# ==============================

print("\nOverall statistics (mean velocity):")
print(df["annual_disp_mm_mean"].describe())

print("\nQuantiles:")
print(df["annual_disp_mm_mean"].quantile([0.01,0.05,0.1,0.25,0.5,0.75,0.9,0.95,0.99]))

# ==============================
# 2. 年度统计
# ==============================

year_stats = df.groupby("YEAR")["annual_disp_mm_mean"].agg(
    ["mean","median","std","min","max"]
)

print("\nYearly statistics:")
print(year_stats)

# 年度趋势图
plt.figure()
year_stats["mean"].plot(marker="o")
plt.xlabel("Year")
plt.ylabel("Mean subsidence (mm/year)")
plt.title("Average subsidence by year")
plt.grid(True)
plt.show()

# ==============================
# 3. municipality 层统计
# ==============================

muni_stats = df.groupby("GISCO_ID")["annual_disp_mm_mean"].agg(
    ["mean","std","min","max"]
)

print("\nMunicipality statistics:")
print(muni_stats.head())

# 找沉降最严重的 municipality
print("\nTop 10 subsiding municipalities:")
print(muni_stats.sort_values("mean").head(10))

# ==============================
# 4. 数据质量检查
# ==============================

print("\nPoint count statistics:")
print(df["annual_disp_mm_count"].describe())

year_count = df.groupby("YEAR")["annual_disp_mm_count"].mean()

print("\nAverage monitoring points per municipality:")
print(year_count)
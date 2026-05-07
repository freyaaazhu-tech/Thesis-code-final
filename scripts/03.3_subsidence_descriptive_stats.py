
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# ==============================
# Figure style settings
# ==============================
FIGSIZE = (6.2, 4.2)
DPI = 300
LINE_COLOR = "#2F80ED"
MEDIAN_COLOR = "#6BAA45"
GRID_COLOR = "#E6E6E6"

output_dir = Path(__file__).resolve().parents[1] / "outputs" / "subsidence_descriptive_stats"
output_dir.mkdir(parents=True, exist_ok=True)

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
fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)
ax.plot(
    year_stats.index,
    year_stats["mean"],
    marker="o",
    color=LINE_COLOR,
    linewidth=1.8,
    markersize=4.5,
)
ax.set_xlabel("Year")
ax.set_ylabel("Mean subsidence (mm/year)")
ax.grid(True, axis="y", color=GRID_COLOR, linewidth=0.8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
fig.tight_layout()
fig.savefig(output_dir / "yearly_mean_subsidence.png", dpi=DPI, bbox_inches="tight")
plt.show()

# 年度分布箱线图
fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)

years = sorted(df["YEAR"].unique())
box_data = [
    df.loc[df["YEAR"] == year, "annual_disp_mm_mean"].dropna()
    for year in years
]

ax.boxplot(
    box_data,
    labels=years,
    patch_artist=True,
    widths=0.5,
    boxprops={"facecolor": "white", "edgecolor": LINE_COLOR, "linewidth": 1.1},
    whiskerprops={"color": LINE_COLOR, "linewidth": 1.0},
    capprops={"color": LINE_COLOR, "linewidth": 1.0},
    medianprops={"color": MEDIAN_COLOR, "linewidth": 1.4},
    flierprops={
        "marker": "o",
        "markerfacecolor": "white",
        "markeredgecolor": "#333333",
        "markersize": 3.5,
        "linestyle": "none",
        "markeredgewidth": 0.8,
    },
)
ax.set_xlabel("Year")
ax.set_ylabel("Subsidence (mm/year)")
ax.grid(True, axis="y", color=GRID_COLOR, linewidth=0.8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
fig.tight_layout()
fig.savefig(output_dir / "subsidence_distribution_by_year.png", dpi=DPI, bbox_inches="tight")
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
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

# Make console output easier to inspect in PyCharm
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)
pd.set_option("display.max_rows", 200)
pd.set_option("display.float_format", lambda x: f"{x:.6f}")

# Paths
BASE_DIR = Path(__file__).resolve().parent
INPUT_PATH = BASE_DIR / "../data_clean/subsidence_panel_2016_2023.csv"
OUTPUT_DIR = (BASE_DIR / "../outputs").resolve()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# High-resolution figure settings
FIG_DPI = 400

# Load municipality-year subsidence panel
# Your current file appears to use these column names:
# YEAR, annual_disp_mm_count, annual_disp_mm_mean, annual_disp_mm_median
# Standardize them for easier downstream analysis.
df = pd.read_csv(INPUT_PATH)

df = df.rename(
    columns={
        "YEAR": "year",
        "annual_disp_mm_count": "n_pixels",
        "annual_disp_mm_mean": "subs_mean",
        "annual_disp_mm_median": "subs_median",
    }
)

# 1) Show the first rows so you can confirm the data loaded correctly
print("\n=== First 15 rows ===")
print(df.head(15).to_string(index=False))

# 2) Full-sample summary for subs_mean (this is the most useful output for writing Paragraph 2)
full_sample = df["subs_mean"].describe(percentiles=[0.10, 0.25, 0.50, 0.75, 0.90])
print("\n=== Full-sample summary of subs_mean ===")
print(full_sample.to_string())

# 3) Full-sample summary for n_pixels (useful for coverage discussion later)
pixel_summary = df["n_pixels"].describe(percentiles=[0.10, 0.25, 0.50, 0.75, 0.90])
print("\n=== Full-sample summary of n_pixels ===")
print(pixel_summary.to_string())

# 4) Yearly summary of subs_mean
yearly = df.groupby("year")["subs_mean"].agg(
    N="count",
    mean="mean",
    median="median",
    std="std",
    min="min",
    max="max",
)

yearly["p10"] = df.groupby("year")["subs_mean"].quantile(0.10)
yearly["p25"] = df.groupby("year")["subs_mean"].quantile(0.25)
yearly["p75"] = df.groupby("year")["subs_mean"].quantile(0.75)
yearly["p90"] = df.groupby("year")["subs_mean"].quantile(0.90)

yearly = yearly[["N", "mean", "median", "std", "min", "p10", "p25", "p75", "p90", "max"]]

print("\n=== Yearly summary of subs_mean ===")
print(yearly.to_string())

# 5) Export tables as CSV files
full_sample_df = full_sample.rename_axis("statistic").reset_index(name="subs_mean")
pixel_summary_df = pixel_summary.rename_axis("statistic").reset_index(name="n_pixels")
yearly_reset = yearly.reset_index()

full_sample_path = OUTPUT_DIR / "subs_mean_full_sample_summary.csv"
pixel_summary_path = OUTPUT_DIR / "n_pixels_full_sample_summary.csv"
yearly_path = OUTPUT_DIR / "subs_mean_yearly_summary.csv"

full_sample_df.to_csv(full_sample_path, index=False)
pixel_summary_df.to_csv(pixel_summary_path, index=False)
yearly_reset.to_csv(yearly_path, index=False)

print("\nSaved CSV files:")
print(f"- {full_sample_path}")
print(f"- {pixel_summary_path}")
print(f"- {yearly_path}")

# 6) Plot yearly mean subsidence (high-resolution line plot)
yearly_mean_fig_path = OUTPUT_DIR / "yearly_mean_subsidence.png"
yearly_means = df.groupby("year", as_index=True)["subs_mean"].mean()

plt.figure(figsize=(8, 5))
yearly_means.plot(marker="o", linewidth=2)
plt.title("Yearly Mean Subsidence (mm/year)")
plt.xlabel("Year")
plt.ylabel("Mean subsidence (mm/year)")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(yearly_mean_fig_path, dpi=FIG_DPI, bbox_inches="tight")
plt.close()

# 7) Boxplot of subsidence distribution by year (high resolution)
yearly_boxplot_fig_path = OUTPUT_DIR / "yearly_subsidence_boxplot.png"

plt.figure(figsize=(8, 6))
df.boxplot(column="subs_mean", by="year", grid=False)
plt.title("Distribution of Subsidence by Year")
plt.suptitle("")  # remove automatic pandas title
plt.xlabel("Year")
plt.ylabel("Subsidence (mm/year)")
plt.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(yearly_boxplot_fig_path, dpi=FIG_DPI, bbox_inches="tight")
plt.close()

print("Saved figure files:")
print(f"- {yearly_mean_fig_path}")
print(f"- {yearly_boxplot_fig_path}")

# 8) Optional: export annual mean values as a compact CSV for direct thesis use
yearly_means_df = yearly_means.rename("annual_mean_subsidence_mm").rename_axis("year").reset_index()
yearly_means_csv_path = OUTPUT_DIR / "yearly_mean_subsidence.csv"
yearly_means_df.to_csv(yearly_means_csv_path, index=False)
print(f"- {yearly_means_csv_path}")
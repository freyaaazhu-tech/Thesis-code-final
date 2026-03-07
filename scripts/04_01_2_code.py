# -*- coding: utf-8 -*-
"""
04_01_2_code.py

Goal:
- Detect which municipality codes are missing in Grouping (region/localité)
- Extract (refnis -> localité) from the last sheet "Par commune" in FR_immo_statbel_annee.xlsx
- Infer Region from refnis prefix rules
- Append missing rows into Grouping.xlsx (save as outputs/Grouping_updated.xlsx)

"""

from pathlib import Path
import pandas as pd

# =========================
# Paths
# =========================
BASE_DIR = Path(r"C:\Users\11841\Desktop\Thesis\Realestate")
OUT_DIR = Path(r"C:\Users\11841\Desktop\Thesis\outputs")
OUT_DIR.mkdir(parents=True, exist_ok=True)

MASTER_WITH_GROUPING = OUT_DIR / "master_panel_with_grouping.csv"

IMMO_XLSX = BASE_DIR / "FR_immo_statbel_annee.xlsx"
IMMO_SHEET = "Par commune"  # last sheet

GROUPING_XLSX = BASE_DIR / "Grouping.xlsx"
GROUPING_SHEET = "Sheet2"   # adjust if needed

GROUPING_UPDATED_XLSX = OUT_DIR / "Grouping_updated.xlsx"


# =========================
# Helper: infer region
# =========================
def infer_region_from_refnis(code5: str):
    if code5 is None or pd.isna(code5):
        return None
    code5 = str(code5).zfill(5)
    pref2 = int(code5[:2])

    # Brussels
    if pref2 == 21:
        return "brussels"

    # Flanders: Antwerp(11), Limburg(13), Flemish Brabant(23,24),
    # West Flanders(31-38), East Flanders(41-46)
    flanders = {11, 13, 23, 24} | set(range(31, 39)) | set(range(41, 47))

    # Wallonia: Walloon Brabant(25), Hainaut(51-58), Liege(61-66),
    # Luxembourg(71-73), Namur(91-93)
    wallonia = {25} | set(range(51, 59)) | set(range(61, 67)) | set(range(71, 74)) | set(range(91, 94))

    if pref2 in flanders:
        return "flanders"
    if pref2 in wallonia:
        return "wallonia"
    return None


# =========================
# 1) Missing codes from master_panel_with_grouping.csv
# =========================
df_master = pd.read_csv(MASTER_WITH_GROUPING, dtype={"code": str})
df_master["code"] = df_master["code"].str.zfill(5)

missing_codes = (
    df_master.loc[df_master["region"].isna(), "code"]
    .dropna().drop_duplicates().sort_values().tolist()
)

print("Missing grouping codes:", len(missing_codes))
print("Sample:", missing_codes[:20])

if len(missing_codes) == 0:
    print("No missing codes. Done.")
    raise SystemExit(0)


# =========================
# 2) Build lookup (refnis -> localité) from IMMO excel (auto-detect header row)
# =========================
if not IMMO_XLSX.exists():
    raise FileNotFoundError(f"Cannot find immo excel: {IMMO_XLSX}")

# read preview to detect header row
preview = pd.read_excel(IMMO_XLSX, sheet_name=IMMO_SHEET, header=None, nrows=40)

def find_header_row(df):
    for i in range(len(df)):
        row = df.iloc[i].astype(str).str.lower()
        if row.str.contains("ref").any() and row.str.contains("local").any():
            return i
    return None

header_row = find_header_row(preview)
print("Detected header row:", header_row)
if header_row is None:
    raise ValueError("Cannot detect header row for refnis/localité.")

df_immo = pd.read_excel(IMMO_XLSX, sheet_name=IMMO_SHEET, header=header_row)
print("Columns after correct header:", list(df_immo.columns))

def find_col(cols, keywords):
    for c in cols:
        c_low = str(c).lower()
        if any(k in c_low for k in keywords):
            return c
    return None

col_refnis = find_col(df_immo.columns, ["refnis", "refn", "nis"])
col_localite = find_col(df_immo.columns, ["localité", "localite", "local"])
print("Detected columns:", col_refnis, col_localite)

if col_refnis is None or col_localite is None:
    raise KeyError(f"Cannot detect refnis/localité columns. Columns: {list(df_immo.columns)}")

df_lookup = df_immo[[col_refnis, col_localite]].copy()
df_lookup.columns = ["code", "localite"]
df_lookup = df_lookup.dropna(subset=["code", "localite"])
df_lookup["code"] = df_lookup["code"].astype(str).str.strip().str.zfill(5)
df_lookup["localite"] = df_lookup["localite"].astype(str).str.strip()
df_lookup = df_lookup.drop_duplicates(subset=["code"], keep="first")

print("Lookup rows:", len(df_lookup), "| unique codes:", df_lookup["code"].nunique())
print(df_lookup.head())


# =========================
# 3) Fill missing codes using lookup + region rule
# =========================
df_fill = (
    pd.DataFrame({"refnis": missing_codes})
    .merge(df_lookup.rename(columns={"code": "refnis"}), on="refnis", how="left", validate="1:1")
)

df_fill["Region"] = df_fill["refnis"].apply(infer_region_from_refnis)
df_fill = df_fill.rename(columns={"localite": "localité"})
df_fill = df_fill[["refnis", "localité", "Region"]].copy()

print("\nFill quality:")
print("Missing localité from immo lookup:", df_fill["localité"].isna().sum())
print("Missing Region from rule:", df_fill["Region"].isna().sum())
print(df_fill.head(10))

fill_out = OUT_DIR / "grouping_fill_from_immo_missing31.csv"
df_fill.to_csv(fill_out, index=False, encoding="utf-8-sig")
print("Saved fill table:", fill_out)


# =========================
# 4) Append into Grouping.xlsx (save updated copy)
# =========================
if not GROUPING_XLSX.exists():
    raise FileNotFoundError(f"Cannot find grouping excel: {GROUPING_XLSX}")

df_group = pd.read_excel(GROUPING_XLSX, sheet_name=GROUPING_SHEET, dtype={"refnis": str})
df_group["refnis"] = df_group["refnis"].astype(str).str.zfill(5)

existing = set(df_group["refnis"].dropna().unique().tolist())
to_add = df_fill[~df_fill["refnis"].isin(existing)].copy()

print("\nRows to append into grouping:", len(to_add))
print(to_add.head(10))

df_group_updated = pd.concat([df_group, to_add], ignore_index=True)
df_group_updated = df_group_updated.drop_duplicates(subset=["refnis"], keep="first")

df_group_updated.to_excel(GROUPING_UPDATED_XLSX, sheet_name=GROUPING_SHEET, index=False)
print("\nSaved updated grouping:", GROUPING_UPDATED_XLSX)

print("\nDone.")
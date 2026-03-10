import xarray as xr
import cfgrib

file_path = r"C:\Users\11841\Desktop\Thesis\ERA5-Land monthly averaged data from 1950 to present Full Dataset\data.grib"

datasets = cfgrib.open_datasets(file_path)

print(f"number of datasets: {len(datasets)}")
for i, ds in enumerate(datasets):
    print(f"\n=== dataset {i} ===")
    print(ds)
    print("variables:", list(ds.data_vars))
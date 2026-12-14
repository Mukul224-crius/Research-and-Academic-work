"""Online Resource 1 for the Discover Geoscience manuscript: the derived tables behind Tables 5-7 and Fig. 10."""
import pathlib, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[1]
out = ROOT / "manuscript/Online_Resource_1_Bhopal_LCZ_AQ_2018.xlsx"
readme = pd.DataFrame({"Sheet": ["LCZ_profiles", "Explanatory_power", "Layer_statistics", "Station_month_means"],
    "Content": ["Cell count, area, mean, SD and % departure from the city mean of six air-quality variables per LCZ class (100 m grid, EPSG:32643)",
                "eta^2, city mean/SD, built and natural means, % difference and standardised difference d (Eqs 7-9)",
                "Minimum, maximum, mean and SD of the six 100 m air-quality layers",
                "MPPCB manual-station monthly means (Feb and Sep 2018, ug m-3) and number of valid daily records"]})
with pd.ExcelWriter(out) as w:
    readme.to_excel(w, sheet_name="README", index=False)
    pd.read_csv(ROOT / "data/LCZ_pollutant_profile_2018.csv").assign(unit=lambda d: d.unit.str.replace("$^{-2}$", "-2", regex=False).str.replace("$^{-3}$", "-3", regex=False)).to_excel(w, sheet_name="LCZ_profiles", index=False)
    pd.read_csv(ROOT / "data/LCZ_explanatory_power_2018.csv").to_excel(w, sheet_name="Explanatory_power", index=False)
    pd.read_excel(ROOT / "data/Bhopal_AQ_2018_Layer_MinMaxMeanSD.xlsx").to_excel(w, sheet_name="Layer_statistics", index=False)
    pd.read_csv(ROOT / "data/MPPCB_station_month_means_2018.csv").to_excel(w, sheet_name="Station_month_means", index=False)
print("saved", out)

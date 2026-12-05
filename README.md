# Train UrbanHeatAI for your area

This independent starter predicts land surface temperature in °C from three Landsat reflectance bands. The LPU–Phagwara dashboard shows historical results from a separate research model. This starter uses ridge regression and reports its own score. Cooling recommendations for a new area require a separate intervention analysis.

Download and extract the [own-area training kit](https://github.com/sujalkumar81/UrbanHeatAI/releases/download/v1.0.0/UrbanHeatAI_Own_Area_Source.zip). For the original LPU–Phagwara demonstration, download the [standalone English dashboard](./UrbanHeatAI_Dashboard.html) and open it in a browser.

1. Sign in to the [Earth Engine Code Editor](https://code.earthengine.google.com/) with a registered Earth Engine project. Draw one rectangle around your town. Keep the default geometry name `geometry`.
2. Paste `export_area.js` into the editor. Adjust the dates if needed (the end date is exclusive). Click **Run**, then **Tasks → Run**. When the task finishes, download `urbanheat_area.csv` from your Google Drive. Large regions can exceed export quotas. Start with one town.
3. Put the CSV beside `train_local.py`. Open that folder in VS Code and choose **Terminal → New Terminal**. Run the commands below with Python 3.11 or newer. Use `python3` on macOS/Linux or `py -3` on Windows in place of `python` if needed.

```sh
python -m pip install numpy
python train_local.py urbanheat_area.csv --output my_town_model.json
```

You can supply your own CSV with columns `date,red,nir,swir,lst_c`. Dates use YYYY-MM-DD. Supply scaled surface reflectance and temperature in Celsius. Use at least five distinct observation dates. The script trains on the earlier dates, holds out the latest dates and prints test RMSE in °C. The JSON contains the fitted model, data fingerprint, split date and score. Choose a fresh output name for another run. Keep your CSV and generated model on your computer.

Satellite source: [USGS Landsat 8 Level 2, Collection 2](https://developers.google.com/earth-engine/datasets/catalog/LANDSAT_LC08_C02_T1_L2).

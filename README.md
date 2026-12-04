# UrbanHeatAI

**Urban Heat Mitigation using AI/ML · LPU–Phagwara, Punjab**  
Bharatiya Antariksh Hackathon 2026, PS1

Download the [complete VS Code project](https://github.com/sujalkumar81/UrbanHeatAI/releases/latest/download/UrbanHeatAI_VSCode.zip) for the datasets, trained models and checkpoints used by the replay. The [standalone dashboard](./UrbanHeatAI_Dashboard.html) can be downloaded and opened directly in a browser.

The study covers 208,327 observations, 1,342 grid squares and 157 satellite scenes. The independent 2026 evaluation reproduced an RMSE of 3.8051 °C and an R² of 0.8336 from archived predictions. The dashboard compares 20 cooling scenarios and uses planning units for its budget. Cooling estimates still need field testing.

## Run in VS Code

Open the extracted UrbanHeatAI_VSCode folder in VS Code. The folder contains the local replay notebook, frozen model, research inputs, saved checkpoints and the offline dashboard for LPU–Phagwara.

## Run the project

1. Install 64-bit Python 3.11–3.14 and VS Code if needed. Python 3.13 is a suitable choice for a new laptop. On Windows, include the Python launcher during installation.
2. Extract the entire ZIP into a short path such as C:\Projects on Windows. In VS Code use **File → Open Folder** and choose the folder containing **run_project.py**.
3. Use **Terminal → Run Build Task** to start **Run UrbanHeatAI**. The shortcut is **Ctrl+Shift+B** on Windows or **Cmd+Shift+B** on macOS. The first run installs the listed packages into the project's .venv if the active Python needs them. Allow internet and write access for that setup.
4. When the terminal prints the dashboard path, open **outputs/UrbanHeatAI_Dashboard.html** from Explorer or Finder in a browser. The heat map, land-cover map and site recommendations work offline. Choose **Street map** to see the selected location on a street map with internet access. The **What can we do here?** card shows the cooling approach, expected surface cooling and planning units for that location.

You can also run the same entry point in the VS Code terminal.

**Windows**

```powershell
py -3 run_project.py
```

**macOS or Linux**

```sh
python3 run_project.py
```

If Windows has Python on PATH but lacks the py launcher, use `python run_project.py`. Once dependencies are installed, later runs work offline. A missing file or failed integrity check stops the run before it creates a new dashboard.

## Open the notebook

Run the project once to prepare Python dependencies. Install the **Python** and **Jupyter** extensions in VS Code and open **UrbanHeatAI.ipynb**. Under **Select Kernel → Python Environments**, choose the project’s **.venv**, or the interpreter that already contains the three packages in **requirements.txt**. Accept the ipykernel installation prompt if it appears. Then choose **Run All**. The Python script and notebook use the same verification functions. The final notebook cell prints the local HTML path. The appendix preserves the source of the historical research workflow for reference.

## What the run checks

The runner verifies the SHA-256 of 551 bundled research inputs, the original HPO experiment identity and all 245 fold checkpoints. It checks the dataset splits and archived metrics, and replays the frozen Physics_Augmented_XGB trees on 35,832 validation rows from 2025. The compatible native XGBoost runtime is optional for this numerical replay. The dashboard includes four budget plans and 20 cooling scenarios.

The 2026 test Parquet differs from the digest in the frozen test manifest. The run checks all 27,769 saved 2026 targets against the current test rows and recomputes RMSE and R² using the archived predictions. Fresh independent inference requires the exact frozen test file. The original research exports remain in the Drive project. The portable copy includes the inputs used by this replay.

"""Streamlit entry point for the UrbanHeatAI research demo and Landsat starter."""
import csv
import hashlib
import io
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import streamlit as st

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from train_local import train


def fit_csv(payload):
    """Run the repository's CLI trainer in a private, temporary directory."""
    if len(payload) > 10 * 1024 * 1024:
        raise ValueError("Choose a CSV up to 10 MB.")
    with io.TextIOWrapper(io.BytesIO(payload), encoding="utf-8-sig", newline="") as data:
        rows = csv.reader(data, strict=True)
        header = next(rows, [])
        if len(set(header)) != len(header):
            raise ValueError("Remove duplicate column names from the CSV.")
        for row in rows:
            if row and len(row) != len(header):
                raise ValueError(f"Check the column count near line {rows.line_num}.")

    with TemporaryDirectory(prefix="urbanheat-") as directory:
        dataset = Path(directory) / "area.csv"
        model = Path(directory) / "model.json"
        dataset.write_bytes(payload)
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            train(dataset, model)
        result = json.loads(model.read_text(encoding="utf-8"))
        if result["dataset_sha256"] != hashlib.sha256(payload).hexdigest():
            raise ValueError("The file changed during training. Please upload it again.")
        return result


@st.fragment
def training_panel():
    st.header("Train a temperature model for your area")
    st.write(
        "Use Landsat observations to fit a ridge regression model. "
        "The model learns from earlier dates and tests on the latest dates. "
        "Cooling plans and the K-means map cover LPU–Phagwara only."
    )
    with st.expander("How to get a CSV for your area"):
        st.markdown(
            "1. Open the [Earth Engine editor](https://code.earthengine.google.com/) "
            "with a registered project. Draw a rectangle and keep the name `geometry`.\n"
            "2. Paste the script below, choose your dates and click **Run**.\n"
            "3. Under **Tasks**, run the export. Download `urbanheat_area.csv` from Drive."
        )
        st.code((ROOT / "export_area.js").read_text(encoding="utf-8"), language="javascript")
    st.markdown(
        "Use **at least five distinct dates**. Include `date` (YYYY-MM-DD), "
        "scaled reflectance columns `red`, `nir`, `swir` and surface temperature `lst_c` (°C)."
    )
    st.caption(
        "Uploading sends the CSV to this app for processing. For on-device training, "
        "use the [local training kit](https://github.com/sujalkumar81/UrbanHeatAI#readme)."
    )
    upload = st.file_uploader("Landsat observations", type=["csv"], max_upload_size=10)
    if upload is None:
        st.session_state.pop("result", None)
        return

    payload = upload.getvalue()
    digest = hashlib.sha256(payload).hexdigest()
    result = st.session_state.get("result")
    if result and result["dataset_sha256"] != digest:
        st.session_state.pop("result")
        result = None
    if st.button("Train model", type="primary"):
        st.session_state.pop("result", None)
        try:
            with st.spinner("Training and checking the latest observations…"):
                result = fit_csv(payload)
        except (UnicodeError, csv.Error):
            st.error("Save the data as a UTF-8 CSV with valid quotes and commas.")
            return
        except (FloatingPointError, np.linalg.LinAlgError):
            st.error("Check the numeric ranges in your reflectance and temperature columns.")
            return
        except ValueError as error:
            st.error(str(error))
            return
        st.session_state.result = result

    if result:
        st.subheader("Results for your area")
        error, training, test = st.columns(3)
        error.metric("Test RMSE", f"{result['rmse_c']:.3f} °C")
        training.metric("Training rows", f"{result['train_rows']:,}")
        test.metric("Test rows", f"{result['test_rows']:,}")
        st.write(f"Testing starts on {result['first_test_date']}. A lower RMSE means smaller errors.")
        st.download_button(
            "Download your model", json.dumps(result, indent=2, allow_nan=False),
            file_name="urbanheat_ridge.json", mime="application/json", on_click="ignore",
        )


def main():
    st.set_page_config(page_title="UrbanHeatAI", layout="wide")
    demo, training = st.tabs(["LPU–Phagwara cooling map", "Train on your own CSV"])
    with demo:
        st.iframe(WEB / "dashboard.html", height="content", alt="UrbanHeatAI cooling planner")
    with training:
        training_panel()


if __name__ == "__main__":
    main()

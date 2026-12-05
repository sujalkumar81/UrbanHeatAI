"""Fit a local surface-temperature baseline from an area-specific Landsat CSV."""
import argparse
import csv
import hashlib
import json
from datetime import date
from pathlib import Path

import numpy as np

FEATURES = ["red", "nir", "swir"]


def train(dataset, output):
    digest = hashlib.sha256()
    rows = []
    with dataset.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
        stream.seek(0)
        import io
        reader = csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig", newline=""))
        if not set(FEATURES + ["date", "lst_c"]).issubset(reader.fieldnames or []):
            raise ValueError("CSV needs date, red, nir, swir and lst_c columns.")
        for line, row in enumerate(reader, 2):
            try:
                day = date.fromisoformat(row["date"])
                values = [float(row[key]) for key in FEATURES + ["lst_c"]]
                if not np.isfinite(values).all():
                    raise ValueError
            except (ValueError, TypeError) as exc:
                raise ValueError(f"Invalid date or number at CSV line {line}.") from exc
            rows.append((day, values))
    days = sorted({day for day, _ in rows})
    if len(days) < 5:
        raise ValueError("Export at least five distinct clear observation dates.")
    cutoff = days[4 * len(days) // 5]
    training = np.array([v for day, v in rows if day < cutoff])
    test = np.array([v for day, v in rows if day >= cutoff])
    x, y = training[:, :-1], training[:, -1]
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    z = (x - center) / scale
    weights = np.linalg.solve(z.T @ z + np.eye(len(FEATURES)), z.T @ (y - y.mean()))
    predicted = ((test[:, :-1] - center) / scale) @ weights + y.mean()
    rmse = float(np.sqrt(np.mean((test[:, -1] - predicted) ** 2)))
    result = dict(model="ridge", features=FEATURES, mean=center.tolist(), scale=scale.tolist(),
                  coefficients=weights.tolist(), intercept=float(y.mean()), dataset_sha256=digest.hexdigest(),
                  first_test_date=cutoff.isoformat(), train_rows=len(y), test_rows=len(test), rmse_c=rmse)
    payload = json.dumps(result, indent=2, allow_nan=False)
    with output.open("x", encoding="utf-8") as file:
        file.write(payload + "\n")
    print(f"Test RMSE: {rmse:.3f} °C | {len(y)} training rows | {len(test)} test rows | {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--output", type=Path, default=Path("local_model.json"))
    args = parser.parse_args()
    try:
        train(args.csv, args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")

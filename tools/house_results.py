"""Prices a random forest predicts for the ten houses of the first worksheet.

    python tools/house_results.py       # writes data/house-results.json

The forest learns from every house except those ten.
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestRegressor

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools.lecture import load  # noqa: E402

FEATURES = ["age", "station", "shops"]
house, sheet = load("house"), load("sheet-house")
asked = sheet[sheet.known == 0]
rows = house.reset_index().merge(asked[FEATURES + ["price"]], on=FEATURES + ["price"])["index"].unique()
rest = house.drop(index=rows)
guess = RandomForestRegressor(500, random_state=0).fit(rest[FEATURES], rest.price).predict(asked[FEATURES])
out = {"learned_from": len(rest), "guess": [round(float(g), 1) for g in guess],
       "error": round(float(np.abs(guess - asked.price).mean()), 1),
       "mean_only": round(float(np.abs(rest.price.mean() - asked.price).mean()), 1)}
(ROOT / "data" / "house-results.json").write_text(json.dumps(out, indent=1) + "\n")
print(out)

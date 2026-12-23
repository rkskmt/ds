"""Compare the methods of the course on the rental bikes with scikit-learn.

    python tools/bike_results.py        # writes data/bike-results.json

The decks read the saved numbers, so rendering trains no forest.
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tools.lecture import load  # noqa: E402

FEATURES = ["temp", "dayoff", "clear", "humidity", "wind"]
bike = load("bike")
y = bike.rides.values.astype(float)
X = bike[FEATURES].values.astype(float)
noise = np.random.default_rng(0).random((len(bike), 10))
folds = [KFold(5, shuffle=True, random_state=s) for s in range(3)]


def forest(trees=200):
    return RandomForestRegressor(trees, max_features=0.5, random_state=0, n_jobs=4)


def mae(model, X):
    return round(float(np.mean([np.abs(cross_val_predict(model, X, y, cv=f) - y).mean() for f in folds])))


models = {"line": LinearRegression(), "tree": DecisionTreeRegressor(max_depth=4, random_state=0),
          "knn": make_pipeline(StandardScaler(), KNeighborsRegressor(5, metric="manhattan")), "forest": forest()}
out = {"mean": round(float(np.abs(y - y.mean()).mean())),
       "models": {n: mae(m, X) for n, m in models.items()},
       "noise": {n: mae(m, np.c_[X, noise]) for n, m in models.items()},
       "trees": {str(n): mae(forest(n), X) for n in (1, 3, 10, 30, 100, 300)}}

# Shuffle one column of the days held out and see how much the error grows.
Z, names = np.c_[X, noise[:, 0]], FEATURES + ["random"]
base, grown = [], {n: [] for n in names}
for f in folds:
    for train, test in f.split(Z):
        model = forest().fit(Z[train], y[train])
        error = np.abs(model.predict(Z[test]) - y[test]).mean()
        base.append(error)
        rng = np.random.default_rng(len(base))
        for j, n in enumerate(names):
            shuffled = Z[test].copy()
            shuffled[:, j] = rng.permutation(shuffled[:, j])
            grown[n].append(np.abs(model.predict(shuffled) - y[test]).mean() - error)
out["importance"] = {n: round(float(np.mean(g))) for n, g in grown.items()}

# Train on the cooler days only, then predict warmer ones.
cool, grid = bike.temp.values < 20, np.arange(-5, 33, 1.0)
t = X[:, :1]
out["outside"] = {"temp": grid.tolist(),
                  "line": LinearRegression().fit(t[cool], y[cool]).predict(grid[:, None]).round().tolist(),
                  "forest": RandomForestRegressor(200, min_samples_leaf=15, random_state=0).fit(t[cool], y[cool]).predict(grid[:, None]).round().tolist()}
line = LinearRegression().fit(X[:, :2], y)
out["two_features"] = {"constant": round(float(line.intercept_)), "temp": round(float(line.coef_[0])), "dayoff": round(float(line.coef_[1]))}
(ROOT / "data" / "bike-results.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({k: v for k, v in out.items() if k != "outside"}))

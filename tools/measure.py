"""Print doc/measured-log.md: every number the slides and the worksheets rely on.

    python tools/measure.py > doc/measured-log.md
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tools.lecture import *  # noqa: E402,F403


def table(head, rows):
    print("\n| " + " | ".join(map(str, head)) + " |\n|" + "---|" * len(head))
    for row in rows:
        print("| " + " | ".join(map(str, row)) + " |")
    print()


print("# Measured log\n\nWritten by `python tools/measure.py > doc/measured-log.md`. Do not edit by hand.\n"
      "The answers of the worksheets are here too; the samples are the rows of `data/sheet-*.csv`.")

print("\n## Threshold: mails (100 on the worksheet)")
d = load("sheet-mail")
table(["line", "TP", "FN", "FP", "TN", "errors"],
      [[t, *(c := counts(d.exclaim >= t, d.spam)), c[1] + c[2]] for t in (0.01, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0)])

print("## Metrics: tumors (100 on the worksheet)")
d = load("sheet-tumor")
rows = []
for t in range(10, 19):
    TP, FN, FP, TN = counts(d.radius >= t, d.malignant)
    rows.append([t, TP, FN, FP, TN, f"{(TP + TN) / 100:.2f}", f"{TP / (TP + FP):.2f}", f"{TP / (TP + FN):.2f}", *[FN * w + FP for w in (1, 10, 100)]])
table(["line", "TP", "FN", "FP", "TN", "Accuracy", "Precision", "Recall", "w=1", "w=10", "w=100"], rows)

print("## Gini: penguins (100 on the worksheet)")
d = load("sheet-penguin")
X, y = d[["length", "depth"]].values, (d.species == "Adelie").values.astype(int)
table(["line", "left Adelie, Chinstrap", "right Adelie, Chinstrap", "weighted Gini"],
      [[f"{name} {t}", f"{y[L].sum()}, {(1 - y[L]).sum()}", f"{y[~L].sum()}, {(1 - y[~L]).sum()}", f"{weighted_gini(L, y):.3f}"]
       for f, name, ts in ((0, "length", (40, 42, 44, 44.75, 46)), (1, "depth", (17, 18, 18.65, 19))) for t in ts for L in [X[:, f] < t]])
print("Best split:", ", ".join(f"{n} {best_split(X, y, [f])[2]:.2f} ({best_split(X, y, [f])[0]:.3f})" for f, n in ((0, "length"), (1, "depth"))))

print("\n## Decision tree: Titanic (100 on the worksheet)")
d = load("sheet-titanic")
alive, female = d.survived.values == 1, (d.sex == "female").values
ask = {"female": female, "1st class": (d.pclass == 1).values, "1st or 2nd class": (d.pclass <= 2).values, "under 16": (d.age < 16).values}
rows = []
for group, g in (("all", np.ones(100, bool)), ("women", female), ("men", ~female)):
    for name, q in ask.items():
        if group != "all" and name == "female":
            continue
        rows.append([group, name, f"{(g & q & alive).sum()}, {(g & q & ~alive).sum()}", f"{(g & ~q & alive).sum()}, {(g & ~q & ~alive).sum()}",
                     f"{weighted_gini(q[g], alive[g]):.3f}"])
table(["group", "question", "yes: survived, died", "no: survived, died", "weighted Gini"], rows)
print("Correct out of 100: always 'died' 69, one question 73, two levels 79.")

print("\n## Overfitting: rain in Tokyo")
F = ["humidity", "pressure"]
s, r = load("sheet-rain"), load("rain")
sets = {"worksheet, 100 days each": [s[s.year == v] for v in (2024, 2025)], "all days": [r[r.date.str.startswith(v)] for v in ("2024", "2025")]}
for name, (a, b) in sets.items():
    print(f"\n{name}: rainy {a.rainy.sum()} of {len(a)} (2024), {b.rainy.sum()} of {len(b)} (2025)")
    rows = []
    for k in (1, 2, 3, 4, 6, 8, 99):
        t = grow(a[F].values, a.rainy.values, k)
        rows.append(["no limit" if k == 99 else k, leaves(t), len(boxes(t, [0, 101, 900, 1100])),
                     *[f"{np.mean(predict(t, v[F].values) == v.rainy.values):.3f}" for v in (a, b)]])
    table(["depth", "leaves", "rain boxes", "2024", "2025"], rows)

print("## k-NN: rental bikes (731 days, MAE, mean of 5 random foldings, distance = sum of absolute differences)")
b = load("bike")
y, C = b.rides.values.astype(float), ["temp", "dayoff", "clear", "humidity", "wind"]


def mae(X, **o):
    return f"{np.mean([knn_error(X, y, seed=i, **o) for i in range(5)]):.0f}"


W = np.array([1, 10, 5.0])
print(f"\nAlways the mean: {np.abs(y - y.mean()).mean():.0f}")
table(["features", "weights 1, 10, 5", "as they are", "standardized"],
      [[", ".join(C[:n]), mae(b[C[:n]].values * W[:n]) if n <= 3 else "", mae(b[C[:n]].values), mae(b[C[:n]].values, standardize=True)] for n in range(1, 6)])
noise = [np.random.default_rng(i).random((len(b), 10)) for i in range(4)]
print("Ten random columns added, standardized, four draws:", ", ".join(mae(np.c_[b[C].values, z], standardize=True) for z in noise))
s = load("sheet-bike")
days, asked = s[:100], s[100:]
rows = []
for n in (1, 3):
    for _, t in asked.iterrows():
        i = nearest(days[C[:n]].values * W[:n], t[C[:n]].values.astype(float) * W[:n], 5)
        guess = days.rides.values[i].mean()
        rows.append([t.no, ", ".join(C[:n]), ", ".join(days.no.values[i]), f"{guess:.1f}", t.rides, f"{abs(guess - t.rides):.1f}"])
table(["day", "features", "closest days", "prediction", "actual", "error"], rows)

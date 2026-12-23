"""Shared by the decks' hidden cells, the worksheets and tools/measure.py:
loading data/, the classification tree, k-NN, and the drawing of the figures
that appear both on a slide and on paper.

The tree is written out here instead of taken from scikit-learn so that ties
between equally good splits are always broken the same way (lower feature
index, then lower threshold) and no library update changes a figure.
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"


def load(name):
    return pd.read_csv(DATA / f"{name}.csv")


# ---- classification ---------------------------------------------------------

def counts(positive, actual):
    """TP, FN, FP, TN for boolean/0-1 arrays: judged positive, actually positive."""
    positive, actual = np.asarray(positive, bool), np.asarray(actual, bool)
    return (int(np.sum(positive & actual)), int(np.sum(~positive & actual)),
            int(np.sum(positive & ~actual)), int(np.sum(~positive & ~actual)))


def gini(a, b):
    n = a + b
    return 0.0 if n == 0 else 1 - (a / n) ** 2 - (b / n) ** 2


def weighted_gini(left, y):
    left, y = np.asarray(left, bool), np.asarray(y, int)
    total = 0.0
    for side in (y[left], y[~left]):
        total += len(side) * gini(np.sum(side == 1), np.sum(side == 0))
    return total / len(y)


def best_split(X, y, features=None):
    """(weighted Gini, feature, threshold); left is value < threshold. None if nothing to split."""
    best = None
    for f in range(X.shape[1]) if features is None else features:
        values = np.unique(X[:, f])
        for t in (values[1:] + values[:-1]) / 2:
            g = weighted_gini(X[:, f] < t, y)
            if best is None or g < best[0] - 1e-12:
                best = (g, f, float(t))
    return best


def grow(X, y, depth):
    """Tree as nested tuples (feature, threshold, left, right); a leaf is the majority label."""
    majority = int(2 * np.sum(y == 1) >= len(y))
    split = None if depth == 0 or len(np.unique(y)) == 1 else best_split(X, y)
    if split is None:
        return majority
    _, f, t = split
    left = X[:, f] < t
    return (f, t, grow(X[left], y[left], depth - 1), grow(X[~left], y[~left], depth - 1))


def predict(tree, X):
    if not isinstance(tree, tuple):
        return np.full(len(X), tree)
    f, t, left, right = tree
    return np.where(X[:, f] < t, predict(left, X), predict(right, X))


def leaves(tree):
    return leaves(tree[2]) + leaves(tree[3]) if isinstance(tree, tuple) else 1


def depth_of(tree):
    return 1 + max(depth_of(tree[2]), depth_of(tree[3])) if isinstance(tree, tuple) else 0


def boxes(tree, box):
    """Rectangles [x0, x1, y0, y1] of the leaves labelled 1, for a tree on two features."""
    if not isinstance(tree, tuple):
        return [box] if tree == 1 else []
    f, t, left, right = tree
    low, high = list(box), list(box)
    low[2 * f + 1], high[2 * f] = t, t
    return boxes(left, low) + boxes(right, high)


# ---- regression tree ----------------------------------------------------------

def gain(left, right):
    """How much a cut lowers the squared error: nL nR / n (mean L - mean R)^2."""
    a, b = len(left), len(right)
    return a * b / (a + b) * (np.mean(left) - np.mean(right)) ** 2


def best_cut(X, y, features=None, min_leaf=1):
    """(gain, feature, threshold) of the cut that lowers the squared error most, or None."""
    best = None
    n = len(y)
    for f in range(X.shape[1]) if features is None else features:
        order = np.argsort(X[:, f], kind="stable")
        x, total = X[order, f], np.cumsum(y[order])
        for k in range(min_leaf, n - min_leaf + 1):
            if k in (0, n) or x[k - 1] == x[k]:
                continue
            g = k * (n - k) / n * (total[k - 1] / k - (total[-1] - total[k - 1]) / (n - k)) ** 2
            if best is None or g > best[0] + 1e-9:
                best = (g, f, float((x[k - 1] + x[k]) / 2))
    return best


def grow_mean(X, y, depth, pick=None, min_leaf=1):
    """Regression tree as nested tuples (feature, threshold, left, right); a leaf is a mean.
    `pick()` returns the features a question may use (random forest)."""
    cut = None if depth == 0 or len(y) < 2 * min_leaf else best_cut(X, y, pick() if pick else None, min_leaf)
    if cut is None or cut[0] < 1e-9:
        return float(np.mean(y))
    _, f, t = cut
    left = X[:, f] < t
    return (f, t, grow_mean(X[left], y[left], depth - 1, pick, min_leaf), grow_mean(X[~left], y[~left], depth - 1, pick, min_leaf))


def draw_sheet(frame, number, n=30):
    """The days on worksheet `number` of the class forest: n rows drawn with replacement."""
    rows = np.random.default_rng(1000 + number).integers(0, len(frame), n)
    return frame.iloc[rows].sort_values("temp", kind="stable").reset_index(drop=True)


def forest_days():
    """The bike days a forest may use, and the five days the class predicts (not among them)."""
    bike = load("bike")
    asked = np.random.default_rng(1).permutation(len(bike))[:5]
    return bike.drop(index=asked).reset_index(drop=True), bike.iloc[sorted(asked)].reset_index(drop=True)


# ---- k-NN regression --------------------------------------------------------

# Distance is the sum of the absolute differences (Manhattan distance): it is
# what the students add up by hand on the worksheets.

def nearest(train, x, k):
    """Row numbers of the k rows closest to x (ties: the earlier row first)."""
    distance = np.sum(np.abs(train - x), axis=1).round(9)
    return np.argsort(distance, kind="stable")[:k]


def knn_error(X, y, k=5, folds=5, standardize=False, seed=0):
    """Mean absolute error of k-NN, each row predicted from the other folds."""
    X = np.asarray(X, float)
    fold = np.random.default_rng(seed).permutation(len(y)) % folds
    miss = np.zeros(len(y))
    for i in range(folds):
        train, test = X[fold != i], X[fold == i]
        if standardize:
            mean, std = train.mean(axis=0), train.std(axis=0)
            train, test = (train - mean) / std, (test - mean) / std
        guess = [y[fold != i][nearest(train, x, k)].mean() for x in test]
        miss[fold == i] = np.abs(y[fold == i] - guess)
    return float(miss.mean())

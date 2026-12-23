"""Figures of the decks, in color. The printed versions are in worksheets.py;
both use the same marks: filled for the positive class, open for the other."""
import matplotlib.pyplot as plt
import numpy as np

from tools.lecture import boxes, counts, predict

POSITIVE, NEGATIVE, LINE, GRAY = "#d1495b", "#2f6fb0", "#e08a00", "#8a93a0"
plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})


def bars(values, positive, edges, xlabel, names, line=None, ticks=None, size=(10, 4.4)):
    """Counts of the positive class upward, of the other class downward."""
    values, positive = np.asarray(values), np.asarray(positive)
    fig, ax = plt.subplots(figsize=size)
    up, _ = np.histogram(values[positive == 1], edges)
    down, _ = np.histogram(values[positive == 0], edges)
    width = np.diff(edges)
    ax.bar(edges[:-1], up, width, align="edge", color=POSITIVE, edgecolor="white", label=names[0])
    ax.bar(edges[:-1], -down, width, align="edge", color="white", edgecolor=NEGATIVE, linewidth=1.5, label=names[1])
    for x, w, u, d in zip(edges, width, up, down):
        if u:
            ax.text(x + w / 2, u + 0.4, u, ha="center", va="bottom", color=POSITIVE)
        if d:
            ax.text(x + w / 2, -d - 0.4, d, ha="center", va="top", color=NEGATIVE)
    ax.axhline(0, color="black", linewidth=0.8)
    if line is not None:
        ax.axvline(line, color=LINE, linewidth=3)
        ax.text(line, ax.get_ylim()[1] * 1.12, f" judged {names[0]}: {line:g} or more →", color=LINE, fontweight="bold", va="bottom")
    ax.set_ylim(-down.max() * 1.18, up.max() * 1.25)
    ax.set_xlim(edges[0], edges[-1])
    if ticks is not None:
        ax.set_xticks(*ticks)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel(xlabel)
    ax.legend(loc="lower right", frameon=False)
    fig.tight_layout()
    plt.show()


def points(ax, x, y, positive, names, marker="o", size=36):
    positive = np.asarray(positive, bool)
    ax.scatter(x[~positive], y[~positive], s=size, marker=marker, facecolor="white", edgecolor=NEGATIVE, linewidth=1.3, label=names[1], zorder=3)
    ax.scatter(x[positive], y[positive], s=size, facecolor=POSITIVE, edgecolor="white", linewidth=0.5, label=names[0], zorder=4)


def region(ax, tree, limits, color=POSITIVE):
    """Shade where the tree answers 1."""
    for x0, x1, y0, y1 in boxes(tree, list(limits)):
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=color, edgecolor=color, alpha=0.22, linewidth=1.2))
    ax.set_xlim(*limits[:2])
    ax.set_ylim(*limits[2:])


def tree_figure(root, size=(10.5, 4.6)):
    """Tree given as (question, yes, no) or (survived, died); leaves show counts and majority."""
    fig, ax = plt.subplots(figsize=size)
    ax.axis("off")

    def total(node):
        if isinstance(node[0], str):
            a, b = total(node[1]), total(node[2])
            return a[0] + b[0], a[1] + b[1]
        return node

    def draw(node, x, y, half):
        p, n = total(node)
        if isinstance(node[0], str):
            for child, dx, word in ((node[1], -half, "yes"), (node[2], half, "no")):
                ax.plot([x, x + dx], [y, y - 1], color=GRAY, linewidth=1.5, zorder=1)
                ax.text(x + dx * 0.62, y - 0.48, word, ha="right" if dx < 0 else "left", va="bottom", fontsize=11, color=GRAY)
                draw(child, x + dx, y - 1, half / 2)
            ax.text(x, y, f"{node[0]}\nsurvived {p}, died {n}", ha="center", va="center", fontsize=12.5, zorder=3,
                    bbox=dict(boxstyle="square,pad=0.45", facecolor="white", edgecolor="black", linewidth=1.4))
        else:
            color = POSITIVE if p >= n else NEGATIVE
            ax.text(x, y, f"survived {p}, died {n}\n→ {'survived' if p >= n else 'died'}", ha="center", va="center", fontsize=12.5, zorder=3, color="white",
                    fontweight="bold", bbox=dict(boxstyle="square,pad=0.45", facecolor=color, edgecolor=color))

    def depth(node):
        return 1 + max(depth(node[1]), depth(node[2])) if isinstance(node[0], str) else 0

    draw(root, 0, 0, 1)
    ax.set_xlim(-2, 2)
    ax.set_ylim(-depth(root) - 0.35, 0.35)
    fig.tight_layout()
    plt.show()


def errors(names, values, highlight=None, xlabel="Mean absolute error (rentals)", size=(9.5, 4.2)):
    """Horizontal bars of mean absolute errors, top to bottom in the given order."""
    fig, ax = plt.subplots(figsize=size)
    color = [POSITIVE if highlight and n in highlight else NEGATIVE for n in names]
    ax.barh(range(len(names)), values, color=color, height=0.62)
    for i, v in enumerate(values):
        ax.text(v + max(values) * 0.012, i, f"{v:.0f}", va="center", fontsize=13, fontweight="bold")
    ax.set_yticks(range(len(names)), names, fontsize=12.5)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.set_xlabel(xlabel)
    fig.tight_layout()
    plt.show()


def staircase(tree, x):
    """Prediction of a regression tree on one feature, for drawing."""
    return predict(tree, np.asarray(x, float)[:, None])


def markdown_table(head, rows):
    print("| " + " | ".join(map(str, head)) + " |")
    print("|" + ":--:|" * len(head))
    for row in rows:
        print("| " + " | ".join(map(str, row)) + " |")


def accuracy(tree, X, y):
    return float(np.mean(predict(tree, X) == y))


__all__ = [n for n in dir() if not n.startswith("_")]

"""Build the A4 worksheets: worksheets/<name>.md -> pdf/worksheet-<name>.pdf.

    python tools/worksheets.py              # all
    python tools/worksheets.py threshold    # one or more by name

The text of a worksheet is Markdown. A placeholder {{name}} on it is filled by
the function of that name below, from data/. Pandoc (`quarto pandoc`) makes one
HTML file and headless Chromium prints it. Black and white only: shapes and
lines, no color or shading, so the sheets survive a stencil duplicator.
"""
import io
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lecture import counts, load, nearest

ROOT = Path(__file__).resolve().parent.parent
SOURCE, OUT = ROOT / "worksheets", ROOT / "pdf"
MM = 1 / 25.4
plt.rcParams.update({"font.size": 9, "svg.fonttype": "path", "axes.linewidth": 0.8})


# ---- pieces -----------------------------------------------------------------

def svg(fig):
    buffer = io.StringIO()
    fig.savefig(buffer, format="svg")
    plt.close(fig)
    text = buffer.getvalue()
    # ids repeat between figures of one page; keep each figure's own
    tag = f"f{svg.count}-"
    svg.count += 1
    text = re.sub(r'id="', f'id="{tag}', text)
    text = re.sub(r'(xlink:href="#|url\(#)', rf"\g<1>{tag}", text)
    return "<figure>" + text[text.index("<svg"):] + "</figure>"


svg.count = 0


def table(head, rows, cls=""):
    out = [f'<table class="{cls}"><thead><tr>', *[f"<th>{h}</th>" for h in head], "</tr></thead><tbody>"]
    for row in rows:
        out += ["<tr>", *[f"<td>{'' if c is None else c}</td>" for c in row], "</tr>"]
    return "".join(out) + "</tbody></table>"


def cells(texts):
    """100 small cells, 10 by 10; thick lines cut them into four shares of 25."""
    out = ['<div class="cells">']
    for i, text in enumerate(texts):
        share = ("below " if i // 10 == 4 else "") + ("beside" if i % 10 == 4 else "")
        out.append(f'<div class="{share}">{text}</div>')
    return "".join(out) + "</div>"


def mirrored_bars(values, positive, edges, ticks, labels, xlabel, names, height=46):
    """Counts of the positive class upward (filled), of the other downward (open)."""
    fig, ax = plt.subplots(figsize=(180 * MM, height * MM))
    up, _ = np.histogram(values[positive == 1], edges)
    down, _ = np.histogram(values[positive == 0], edges)
    width = np.diff(edges)
    ax.bar(edges[:-1], up, width, align="edge", facecolor="black", edgecolor="white", linewidth=0.8)
    ax.bar(edges[:-1], -down, width, align="edge", facecolor="white", edgecolor="black", linewidth=0.8)
    top = max(up.max(), down.max())
    for x, w, u, d in zip(edges, width, up, down):
        if u:
            ax.text(x + w / 2, u + top * 0.03, u, ha="center", va="bottom", fontsize=8)
        if d:
            ax.text(x + w / 2, -d - top * 0.03, d, ha="center", va="top", fontsize=8)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_ylim(-down.max() * 1.22, up.max() * 1.3)
    ax.set_xlim(edges[0], edges[-1])
    ax.set_xticks(ticks, labels)
    ax.set_yticks([])
    ax.set_xlabel(xlabel)
    margin = edges[0] - (edges[-1] - edges[0]) * 0.012
    ax.text(margin, up.max() * 0.55, names[0], ha="right", va="center")
    ax.text(margin, -down.max() * 0.4, names[1], ha="right", va="center")
    for side in ("top", "left", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout(pad=0.3)
    return svg(fig)


def scatter(x, y, filled, xlim, ylim, xstep, ystep, xlabel, ylabel, size, marker="o"):
    """Filled circles against open markers, over a grid fine enough to copy lines from."""
    if x.min() < xlim[0] or x.max() > xlim[1] or y.min() < ylim[0] or y.max() > ylim[1]:
        raise ValueError("a point lies outside the axes")
    fig, ax = plt.subplots(figsize=(size[0] * MM, size[1] * MM))
    ax.scatter(x[~filled], y[~filled], s=26, marker=marker, facecolor="white", edgecolor="black", linewidth=0.8, zorder=3)
    ax.scatter(x[filled], y[filled], s=26, marker="o", facecolor="black", edgecolor="black", linewidth=0.8, zorder=4)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xticks(np.arange(xlim[0], xlim[1] + 1e-9, xstep))
    ax.set_yticks(np.arange(ylim[0], ylim[1] + 1e-9, ystep))
    ax.set_xticks(np.arange(xlim[0], xlim[1] + 1e-9, xstep / 5), minor=True)
    ax.set_yticks(np.arange(ylim[0], ylim[1] + 1e-9, ystep / 5), minor=True)
    ax.grid(which="major", color="0.55", linewidth=0.5)
    ax.grid(which="minor", color="0.82", linewidth=0.3)
    ax.set_axisbelow(True)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    fig.tight_layout(pad=0.3)
    return svg(fig)


# ---- threshold --------------------------------------------------------------

def mail_bars():
    d = load("sheet-mail")
    edges = np.r_[np.arange(0, 1.01, 0.1), 1.1]
    return mirrored_bars(d.exclaim.clip(upper=1.05).values, d.spam.values, edges, np.r_[np.arange(0, 1.01, 0.1)],
                         [f"{v:.1f}" for v in np.arange(0, 1.01, 0.1)],
                         '"!" per 100 characters (last bar: 1.0 or more)', ("● spam", "○ normal"), height=66)


def mail_cells():
    d = load("sheet-mail")
    return cells([f'<span class="mark">{"●" if s else "○"}</span> {v:.2f}' for v, s in zip(d.exclaim, d.spam)])


# ---- metrics ----------------------------------------------------------------

LINES = range(10, 19)


def tumor_bars():
    d = load("sheet-tumor")
    low, high = int(d.radius.min()), int(d.radius.max()) + 1
    edges = np.arange(low, high + 1)
    return mirrored_bars(d.radius.values, d.malignant.values, edges, edges, edges,
                         "Size of the cell nuclei (mean radius)", ("● malignant", "○ benign"), height=46)


def tumor_table():
    d = load("sheet-tumor")
    rows = []
    for t in LINES:
        TP, FN, FP, TN = counts(d.radius >= t, d.malignant)
        score = [None] * 3 if t in (12, 14, 16) else [f"{(TP + TN) / 100:.2f}", f"{TP / (TP + FP):.2f}", f"{TP / (TP + FN):.2f}"]
        rows.append([f"{t} 以上", TP, FN, FP, TN, *score])
    return table(["悪性と判定", "TP", "FN<br>見逃し", "FP<br>誤報", "TN", "Accuracy", "Precision", "Recall"], rows)


def tumor_cost():
    return table(["重さ", *[f"線 {t}" for t in LINES]], [[f"FN × {w} ＋ FP", *[None] * len(LINES)] for w in (1, 10, 100)])


# ---- gini, decision tree ----------------------------------------------------

def penguin_scatter():
    d = load("sheet-penguin")
    return scatter(d.length.values, d.depth.values, (d.species == "Adelie").values, (32, 60), (15, 22), 2, 1,
                   "Bill length (mm)", "Bill depth (mm)", (180, 86), marker="s")


def gini_table():
    share = range(50, 101, 5)
    return table(["多いほうの割合", *[f"{s}%" for s in share]],
                 [["ジニ不純度", *[f"{2 * (s / 100) * (1 - s / 100):.2f}" for s in share]]], cls="full")


def titanic_cells():
    d = load("sheet-titanic")
    text = [f'<span class="mark">{"●" if s else "○"}</span> {"女" if x == "female" else "男"}<br>{c}等 {a:.0f}歳'
            for x, c, a, s in zip(d.sex, d.pclass, d.age, d.survived)]
    return cells(text)


def blank_tree():
    fig, ax = plt.subplots(figsize=(180 * MM, 88 * MM))
    ax.set_xlim(0, 180)
    ax.set_ylim(0, 88)
    ax.axis("off")
    box = dict(facecolor="white", edgecolor="black", linewidth=1)

    def rect(x, y, w, h):
        ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, zorder=3, **box))

    def link(x0, y0, x1, y1, text):
        ax.plot([x0, x1], [y0, y1], color="black", linewidth=1, zorder=1)
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 2, text, ha="right" if x1 < x0 else "left", va="bottom", fontsize=9)

    rect(90, 80, 60, 12)
    for x, side in ((47, "yes"), (133, "no")):
        link(90, 74, x, 56, side)
        rect(x, 50, 58, 12)
        for dx, answer in ((-22, "yes"), (22, "no")):
            link(x, 44, x + dx, 28, answer)
            ax.add_patch(matplotlib.patches.Ellipse((x + dx, 20), 36, 17, zorder=3, **box))
            ax.text(x + dx - 9, 20, "●", ha="center", va="center", fontsize=9, zorder=4)
            ax.text(x + dx + 5, 20, "○", ha="center", va="center", fontsize=9, zorder=4)
            ax.plot([x + dx - 12, x + dx + 12], [3, 3], color="black", linewidth=0.8)
    fig.subplots_adjust(0, 0, 1, 1)
    return svg(fig)


# ---- overfitting ------------------------------------------------------------

def rain_map(year, height):
    d = load("sheet-rain")
    d = d[d.year == year]
    return scatter(d.humidity.values, d.pressure.values, (d.rainy == 1).values, (30, 100), (995, 1035), 5, 5,
                   f"Mean humidity (%), 100 days of {year}", "Mean sea-level pressure (hPa)", (180, height))


def rain_2024():
    return rain_map(2024, 178)


def rain_2025():
    return rain_map(2025, 178)


# ---- k-NN -------------------------------------------------------------------

def yes(flag, text, other):
    return text if flag else other


def bike_days():
    d = load("sheet-bike")
    return d[:100], d[100:]


def bike_table():
    days, _ = bike_days()
    head = ["番号", "日付", "気温", "休日か", "天気", "貸出数"]
    halves = []
    for part in (days[:50], days[50:]):
        rows = [[r.no, r.date.replace("-", "/"), f"{r.temp:.1f}", yes(r.dayoff, "休日", "平日"),
                 yes(r.clear, "晴れ", "その他"), r.rides] for r in part.itertuples()]
        text = table(head, rows)
        body = text.split("<tr>")
        for i in range(6, len(body), 5):  # a heavier rule under every fifth day
            body[i] = "RULE" + body[i]
        text = "<tr>".join(body).replace("<tr>RULE", '<tr class="rule">')
        halves.append(text)
    return f'<div class="days">{halves[0]}{halves[1]}</div>'


def bike_asked():
    _, asked = bike_days()
    return table(["", "日付", "気温", "休日か", "天気"],
                 [[r.no, r.date.replace("-", "/"), f"{r.temp:.1f} ℃", yes(r.dayoff, "休日", "平日"),
                   yes(r.clear, "晴れ", "その他")] for r in asked.itertuples()])


SCALE_FEATURES = ["temp", "humidity", "dayoff"]
SCALE_STD = {"temp": 9, "humidity": 15, "dayoff": 0.5}  # standard deviations of the 100 days, rounded


def scale_days():
    """Day A and the days that are among its five closest under either distance."""
    days, asked = bike_days()
    X = days[SCALE_FEATURES].values.astype(float)
    for value, (name, rounded) in zip(X.std(axis=0), SCALE_STD.items()):
        if abs(value - rounded) > 0.06 * rounded + 0.03:
            raise ValueError(f"{name}: standard deviation {value:.2f} is not about {rounded}")
    target = asked.iloc[0]
    x = target[SCALE_FEATURES].values.astype(float)
    std = np.array(list(SCALE_STD.values()))
    rows = sorted(set(nearest(X, x, 5)) | set(nearest(X / std, x / std, 5)))
    return target, days.iloc[rows]


def scale_target():
    t, _ = scale_days()
    return f"{t.date.replace('-', '/')}　気温 {t.temp:.1f} ℃、湿度 {t.humidity} %、{yes(t.dayoff, '休日', '平日')}　（実際の貸出数は {t.rides} 台）"


def scale_raw():
    _, days = scale_days()
    return table(["番号", "気温", "湿度", "休日か", "貸出数", "気温の差", "湿度の差", "休日の差", "合計", "順位"],
                 [[r.no, f"{r.temp:.1f}", r.humidity, yes(r.dayoff, "休日", "平日"), r.rides, *[None] * 5] for r in days.itertuples()])


def scale_std():
    return "　".join(f"{name} {SCALE_STD[key]:g}" for name, key in (("気温", "temp"), ("湿度", "humidity"), ("休日か", "dayoff")))


def scale_std_table():
    _, days = scale_days()
    return table(["番号", "貸出数", "気温の差 ÷ 9", "湿度の差 ÷ 15", "休日の差 ÷ 0.5", "合計", "順位"],
                 [[r.no, r.rides, *[None] * 5] for r in days.itertuples()])


# ---- Markdown -> PDF ----------------------------------------------------------

def chromium():
    """The same search order as qmd2pdf of the theme repository."""
    home = Path.home()
    found = [Path(os.environ["CSK_CHROME"])] if "CSK_CHROME" in os.environ else []
    found += sorted((home / ".local/share/quarto/chromium").rglob("chrome"))
    found += sorted((home / ".cache/ms-playwright").glob("chromium-*/chrome-linux*/chrome"))
    found += [Path(p) for p in ("/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/google-chrome")]
    for path in found:
        if path.is_file():
            return str(path)
    raise FileNotFoundError("no Chromium: run `quarto install chromium`, or set CSK_CHROME")


def fill(name):
    text = (SOURCE / f"{name}.md").read_text(encoding="utf-8")
    title = re.search(r"^title: (.+)$", text, re.M).group(1)
    body = text.split("---\n", 2)[2]
    for part in re.findall(r"\{\{(\w+)\}\}", body):
        html = globals()[part]()
        inline = part in ("scale_target", "scale_std")
        body = body.replace("{{" + part + "}}", html if inline else f"```{{=html}}\n{html}\n```")
    return title, f"# {title}\n\n" + '```{=html}\n<div class="name"><span>番号</span><span>名前</span></div>\n```\n\n' + body


def build(name, title, markdown, chrome):
    OUT.mkdir(exist_ok=True)
    target = OUT / f"worksheet-{name}.pdf"
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        (Path(tmp) / "page.md").write_text(markdown, encoding="utf-8")
        subprocess.run(["quarto", "pandoc", f"{tmp}/page.md", "-o", str(page), "--standalone", "--mathml", "--embed-resources",
                        "--css", str(SOURCE / "style.css"), "--metadata", f"pagetitle={title}"], check=True)
        target.unlink(missing_ok=True)
        run = subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                              f"--user-data-dir={tmp}/profile", f"--print-to-pdf={target}", page.as_uri()],
                             capture_output=True, text=True)
        if not target.exists():
            raise RuntimeError(f"no PDF for {name}:\n{run.stderr}")
    return target


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(p.stem for p in SOURCE.glob("*.md"))
    pages = [(name, *fill(name)) for name in names]  # matplotlib is not thread-safe
    chrome = chromium()
    with ThreadPoolExecutor(4) as pool:
        for path in pool.map(lambda p: build(*p, chrome), pages):
            print("wrote", path.relative_to(ROOT))

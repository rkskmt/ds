"""Build data/*.csv from the original public datasets.

    python tools/make_data.py

Originals are downloaded once into .raw/ (not committed). Every sample printed
on a worksheet is drawn here with a fixed seed and written to
data/sheet-*.csv, so the slides, the worksheets and the measured numbers all
read the same rows. The seed is 0 everywhere: a sample is never redrawn to get
a nicer result.
"""
import html
import io
import re
import time
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, DATA = ROOT / ".raw", ROOT / "data"
UCI = "https://archive.ics.uci.edu/static/public"
JMA = ("https://www.data.jma.go.jp/stats/etrn/view/daily_s1.php"
       "?prec_no=44&block_no=47662&year={y}&month={m}&day=&view=")
YEARS = (2024, 2025)


def raw(name, url):
    path = RAW / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        path.write_bytes(urllib.request.urlopen(request, timeout=60).read())
        time.sleep(1)
    return path


def draw(frame, n, seed=0):
    """n random rows, numbered 1..n in the order drawn."""
    rows = np.random.default_rng(seed).permutation(len(frame))[:n]
    sample = frame.iloc[rows].reset_index(drop=True)
    sample.insert(0, "no", np.arange(1, n + 1))
    return sample


def mail():
    """Spambase: share of '!' among the characters of a mail (%), spam or not."""
    text = zipfile.ZipFile(raw("spambase.zip", f"{UCI}/94/spambase.zip")).read("spambase.data").decode()
    table = np.loadtxt(io.StringIO(text), delimiter=",")
    frame = pd.DataFrame({"exclaim": table[:, 51], "spam": table[:, 57].astype(int)})
    # Counted by hand from the printed values, so the sheet holds what is printed.
    return frame, draw(frame, 100).round({"exclaim": 2})


def tumor():
    """Breast Cancer Wisconsin (Diagnostic): mean radius of the cell nuclei, malignant or not."""
    text = zipfile.ZipFile(raw("wdbc.zip", f"{UCI}/17/breast+cancer+wisconsin+diagnostic.zip")).read("wdbc.data").decode()
    table = pd.read_csv(io.StringIO(text), header=None)
    frame = pd.DataFrame({"radius": table[2], "malignant": (table[1] == "M").astype(int)})
    return frame, draw(frame, 100)


def penguin():
    """Palmer penguins: bill length and depth (mm) of Adelie and Chinstrap."""
    path = raw("penguins.csv", "https://raw.githubusercontent.com/allisonhorst/palmerpenguins/main/inst/extdata/penguins.csv")
    table = pd.read_csv(path)
    table = table[table.species.isin(["Adelie", "Chinstrap"])].dropna(subset=["bill_length_mm"])
    frame = pd.DataFrame({"length": table.bill_length_mm, "depth": table.bill_depth_mm,
                          "species": table.species}).reset_index(drop=True)
    sheet = pd.concat([draw(frame[frame.species == s], 50) for s in ("Adelie", "Chinstrap")], ignore_index=True)
    sheet["no"] = np.arange(1, len(sheet) + 1)
    return frame, sheet


def titanic():
    """Titanic passengers whose age is recorded: sex, class, age, survived."""
    table = pd.read_csv(raw("titanic.csv", "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/titanic.csv"))
    table = table.dropna(subset=["age"])
    frame = table[["sex", "pclass", "age", "survived"]].reset_index(drop=True)
    return frame, draw(frame, 100)


def number(text):
    text = text.strip()
    if text == "--":  # JMA: the phenomenon did not occur
        return 0.0
    return float(re.match(r"-?\d+(\.\d+)?", text).group())


def rain():
    """Tokyo, daily: mean humidity (%), mean sea-level pressure (hPa), rain total (mm)."""
    rows = []
    for y in YEARS:
        for m in range(1, 13):
            page = raw(f"jma/{y}-{m}.html", JMA.format(y=y, m=m)).read_text(encoding="utf-8")
            for tr in re.findall(r'<tr class="mtx" style="text-align:right;">(.*?)</tr>', page, re.S):
                cell = [html.unescape(re.sub("<[^>]+>", "", c)) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
                rows.append([f"{y}-{m:02}-{int(cell[0]):02}", number(cell[9]), number(cell[2]), number(cell[3])])
    frame = pd.DataFrame(rows, columns=["date", "humidity", "pressure", "rain_mm"])
    if len(frame) != 366 + 365:
        raise ValueError(f"expected every day of {YEARS}, got {len(frame)}")
    frame["rainy"] = (frame.rain_mm >= 1).astype(int)
    year = frame.date.str[:4].astype(int)
    sheet = pd.concat([draw(frame[year == y], 100).assign(year=y) for y in YEARS], ignore_index=True)
    return frame, sheet


def bike():
    """Capital Bikeshare, daily: weather and calendar, rentals by people who are not members."""
    table = pd.read_csv(io.BytesIO(zipfile.ZipFile(raw("bike.zip", f"{UCI}/275/bike+sharing+dataset.zip")).read("day.csv")))
    frame = pd.DataFrame({
        "date": table.dteday,
        "temp": (table.temp * 47 - 8).round(1),  # see data/README.md
        "dayoff": 1 - table.workingday,
        "clear": (table.weathersit == 1).astype(int),
        "humidity": (table.hum * 100).round().astype(int),
        "wind": (table.windspeed * 67).round(1),
        "rides": table.casual,
    })
    sample = draw(frame, 104)
    # 100 days in order of temperature, so that a day of similar temperature is
    # easy to find on paper, then four days A to D to predict.
    known = sample[:100].sort_values("temp", kind="stable")
    known["no"] = [str(i) for i in range(1, 101)]
    asked = sample[100:].assign(no=list("ABCD"))
    return frame, pd.concat([known, asked], ignore_index=True)


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    for make in (mail, tumor, penguin, titanic, rain, bike):
        frame, sheet = make()
        frame.to_csv(DATA / f"{make.__name__}.csv", index=False)
        sheet.to_csv(DATA / f"sheet-{make.__name__}.csv", index=False)
        print(f"{make.__name__}: {len(frame)} rows, worksheet {len(sheet)}")

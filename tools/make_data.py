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
import json
import re
import time
import urllib.parse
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


def xlsx(raw_bytes):
    """First sheet of a small Excel file, first row as column names."""
    book = zipfile.ZipFile(io.BytesIO(raw_bytes))
    strings = [re.sub("<[^>]+>", "", t) for t in re.findall(r"<si>(.*?)</si>", book.read("xl/sharedStrings.xml").decode(), re.S)]
    rows = []
    for row in re.findall(r"<row [^>]*>(.*?)</row>", book.read("xl/worksheets/sheet1.xml").decode(), re.S):
        rows.append([strings[int(v)] if 't="s"' in a else float(v) for a, v in re.findall(r"<c ([^>]*)><v>(.*?)</v>", row)])
    return pd.DataFrame(rows[1:], columns=rows[0]).astype(float)


def house():
    """Real estate valuation, New Taipei: age (years), distance to the station (m), convenience stores, price."""
    book = zipfile.ZipFile(raw("estate.zip", f"{UCI}/477/real+estate+valuation+data+set.zip"))
    table = xlsx(book.read(next(n for n in book.namelist() if n.endswith(".xlsx"))))
    frame = pd.DataFrame({"age": table.iloc[:, 2], "station": table.iloc[:, 3].round().astype(int),
                          "shops": table.iloc[:, 4].astype(int), "price": table.iloc[:, 7]})
    sample = draw(frame, 110)
    # ten houses to guess, and 100 with their prices in order of distance
    asked = sample[:10].assign(no=[str(i) for i in range(1, 11)], known=0)
    known = sample[10:].sort_values("station", kind="stable").assign(no="", known=1)
    return frame, pd.concat([asked, known], ignore_index=True)


def car():
    """Auto MPG: weight (kg) and fuel economy (km/L) of cars sold 1970 to 1982."""
    text = zipfile.ZipFile(raw("autompg.zip", f"{UCI}/9/auto+mpg.zip")).read("auto-mpg.data").decode()
    rows = []
    for line in text.strip().splitlines():
        numbers, name = line.split("\t")
        value = numbers.split()
        rows.append([round(float(value[4]) * 0.45359237), round(float(value[0]) * 0.42514371, 1), 1900 + int(value[6]), name.strip().strip('"')])
    frame = pd.DataFrame(rows, columns=["weight", "economy", "year", "name"])
    return frame, draw(frame, 100)


def sprint():
    """Winning times (s) of the Olympic 100 m, from the event pages of Wikipedia.

    A Games without a time on its page (three women's finals) or without a
    winner (women, 2000) is left out."""
    men = [1896, 1900, 1904, 1908, 1912] + [y for y in range(1920, 2025, 4) if y not in (1940, 1944)]
    rows = []
    for sex, years in (("men", men), ("women", [y for y in men if y >= 1928])):
        titles = "|".join(f"Athletics at the {y} Summer Olympics \u2013 {sex.capitalize()}'s 100 metres" for y in years)
        query = urllib.parse.urlencode({"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main",
                                        "rvsection": 0, "redirects": 1, "format": "json", "titles": titles})
        pages = json.loads(raw(f"olympic-{sex}.json", "https://en.wikipedia.org/w/api.php?" + query).read_text())["query"]["pages"]
        for page in pages.values():
            text = page["revisions"][0]["slots"]["main"]["*"]
            time_ = re.search(r"\|\s*win_value\s*=\s*(\d+\.\d+)", text)
            if time_:
                rows.append([sex, int(re.search(r"\d{4}", page["title"]).group()), round(float(time_.group(1)), 2)])
    frame = pd.DataFrame(rows, columns=["event", "year", "time"]).sort_values(["event", "year"], ignore_index=True)
    return frame, None


def concrete():
    """Concrete compressive strength: age (days), cement (kg/m3), strength (MPa)."""
    table = pd.read_csv(raw("concrete.csv", f"{UCI}/165/data.csv"))
    frame = pd.DataFrame({"age": table["Age"], "cement": table["Cement"].round().astype(int),
                          "strength": table["Concrete compressive strength"].round().astype(int)})
    return frame, draw(frame, 44)


def bakery():
    """One bakery, one product, by day: the store whose mean sales are the median of the 35 stores."""
    base = "https://raw.githubusercontent.com/opimwue/ddop/HEAD/ddop/datasets/data"
    table = pd.read_csv(raw("bakery_data.csv", f"{base}/bakery_data.csv"), parse_dates=["date"])
    table["sales"] = pd.read_csv(raw("bakery_target.csv", f"{base}/bakery_target.csv")).demand
    table = table[table["product"] == 101]
    means = table.groupby("store").sales.mean().sort_values()
    shop = table[table.store == means.index[len(means) // 2]].sort_values("date").reset_index(drop=True)
    frame = pd.DataFrame({
        "date": shop.date.dt.strftime("%Y-%m-%d"),
        "weekday": shop.date.dt.dayofweek,        # from the date; see data/README.md
        "month": shop.date.dt.month,
        "holiday": shop.is_holiday, "school": shop.is_schoolholiday, "promotion": shop.promotion_currentweek,
        "temp": shop.temperature, "rain": shop.rain,
        "lastweek": shop.sales.shift(7),                       # same weekday, one week earlier
        "recent": shop.sales.shift(7).rolling(28).mean().round(1),   # the four weeks that end one week earlier
        "sales": shop.sales.astype(int),
    }).dropna().reset_index(drop=True)
    frame["lastweek"] = frame.lastweek.astype(int)
    frame["part"] = np.where(frame.date < "2018-07-01", "train", np.where(frame.date < "2019-01-01", "valid", "test"))
    # for explorer/bakery.html, which must also open without a web server
    (ROOT / "explorer" / "bakery-data.js").write_text(
        "// Written by tools/make_data.py from data/bakery.csv\nvar BAKERY = "
        + json.dumps({"columns": list(frame.columns), "rows": frame.values.tolist()}, separators=(",", ":")) + ";\n"
        + "if (typeof module !== 'undefined') module.exports = BAKERY;\n", encoding="utf-8")
    # the last eleven weeks before the validation period: ten to study, one to guess
    return frame, frame[frame.date.between("2018-04-15", "2018-06-30")].reset_index(drop=True)


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    for make in (mail, tumor, penguin, titanic, rain, bike, house, car, sprint, concrete, bakery):
        frame, sheet = make()
        frame.to_csv(DATA / f"{make.__name__}.csv", index=False)
        if sheet is not None:
            sheet.to_csv(DATA / f"sheet-{make.__name__}.csv", index=False)
        print(f"{make.__name__}: {len(frame)} rows, worksheet {0 if sheet is None else len(sheet)}")

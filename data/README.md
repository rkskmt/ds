# data/

Written by `python tools/make_data.py` from the original datasets. Do not edit by hand. `sheet-*.csv` holds the rows printed on a worksheet, drawn at random from the full file.

| File | Content | Source | License |
|---|---|---|---|
| `mail.csv` | `exclaim`: "!" per 100 characters, `spam` | [Spambase](https://archive.ics.uci.edu/dataset/94/spambase) (Hopkins, Reeber, Forman, Suermondt) | CC BY 4.0 |
| `tumor.csv` | `radius`: mean radius of the cell nuclei, `malignant` | [Breast Cancer Wisconsin (Diagnostic)](https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic) (Wolberg, Mangasarian, Street, Street) | CC BY 4.0 |
| `penguin.csv` | bill `length` and `depth` (mm), `species` (Adelie, Chinstrap) | [Palmer Penguins](https://allisonhorst.github.io/palmerpenguins/) (Horst, Hill, Gorman) | CC0 |
| `titanic.csv` | `sex`, `pclass`, `age`, `survived`; passengers with a recorded age | [seaborn-data](https://github.com/mwaskom/seaborn-data) | none stated |
| `rain.csv` | Tokyo by day: mean `humidity` (%), mean sea-level `pressure` (hPa), `rain_mm`, `rainy` (1 mm or more) | [気象庁「過去の気象データ検索」](https://www.data.jma.go.jp/stats/etrn/), processed | terms of the JMA website (credit the source) |
| `bike.csv` | Washington, D.C. by day: `temp` (°C), `dayoff`, `clear`, `humidity` (%), `wind` (km/h), `rides`: rentals by people who are not members | [Bike Sharing Dataset](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset) (Fanaee-T, Gama) | CC BY 4.0 |

- `temp` of `bike.csv` is `47 t - 8` for the original value `t`. The Readme inside the archive says to multiply by 41, which would make January in Washington, D.C. about 10 °C; with `47 t - 8` it is about 3 °C, which fits the climate.
- `rides` counts rentals, not people: write 貸出数（台）, not 利用者（人）.

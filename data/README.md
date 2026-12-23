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
| `house.csv` | New Taipei: `age` (years), `station`: distance to the nearest station (m), `shops`: convenience stores nearby, `price` (10,000 New Taiwan dollars per ping, 3.3 m²; a ping is one 坪) | [Real Estate Valuation](https://archive.ics.uci.edu/dataset/477/real+estate+valuation+data+set) (Yeh) | CC BY 4.0 |
| `car.csv` | cars of 1970 to 1982: `weight` (kg), `economy` (km/L), `year`, `name` | [Auto MPG](https://archive.ics.uci.edu/dataset/9/auto+mpg) (Quinlan) | CC BY 4.0 |
| `sprint.csv` | winning `time` (s) of the Olympic 100 m by `year` | event pages of the English Wikipedia | facts, no license needed |
| `concrete.csv` | `age` (days), `cement` (kg/m³), `strength` (MPa) | [Concrete Compressive Strength](https://archive.ics.uci.edu/dataset/165/concrete+compressive+strength) (Yeh) | CC BY 4.0 |
| `bakery.csv` | one shop, one product by day: calendar, weather, `lastweek` (sales 7 days before), `recent` (mean of the four weeks up to 7 days before), `sales`, `part` (train, valid, test) | [ddop](https://github.com/opimwue/ddop), bakery dataset | BSD-3-Clause |

`house-results.json`, `bike-results.json` and `bakery-results.json` hold the output of the tools of the same name in `tools/`; the decks read them, so rendering trains no forest.

- `sprint.csv` leaves out three women's finals whose page gives no time (1932, 1936, 1960) and the women's final of 2000, which has no winner. Hand-timed and electronic times are mixed, as on the pages.
- `bakery.csv` is the shop whose mean sales are the median of the 35 shops. `weekday` (0 is Monday) is computed from the date: the weekday column of the source is one day off, while its holidays match the dates.
- `temp` of `bike.csv` is `47 t - 8` for the original value `t`. The Readme inside the archive says to multiply by 41, which would make January in Washington, D.C. about 10 °C; with `47 t - 8` it is about 3 °C, which fits the climate.
- `rides` counts rentals, not people: write 貸出数（台）, not 利用者（人）.

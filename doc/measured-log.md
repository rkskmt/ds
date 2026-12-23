# Measured log

Written by `python tools/measure.py > doc/measured-log.md`. Do not edit by hand.
The answers of the worksheets are here too; the samples are the rows of `data/sheet-*.csv`.

## Threshold: mails (100 on the worksheet)

| line | TP | FN | FP | TN | errors |
|---|---|---|---|---|---|
| 0.01 | 34 | 6 | 19 | 41 | 25 |
| 0.05 | 32 | 8 | 17 | 43 | 25 |
| 0.1 | 31 | 9 | 14 | 46 | 23 |
| 0.15 | 29 | 11 | 11 | 49 | 22 |
| 0.2 | 27 | 13 | 10 | 50 | 23 |
| 0.25 | 25 | 15 | 7 | 53 | 22 |
| 0.3 | 24 | 16 | 6 | 54 | 22 |
| 0.4 | 19 | 21 | 4 | 56 | 25 |
| 0.5 | 13 | 27 | 3 | 57 | 30 |
| 0.6 | 12 | 28 | 2 | 58 | 30 |
| 0.8 | 8 | 32 | 1 | 59 | 33 |
| 1.0 | 5 | 35 | 0 | 60 | 35 |

## Metrics: tumors (100 on the worksheet)

| line | TP | FN | FP | TN | Accuracy | Precision | Recall | w=1 | w=10 | w=100 |
|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 32 | 0 | 60 | 8 | 0.40 | 0.35 | 1.00 | 60 | 60 | 60 |
| 11 | 31 | 1 | 54 | 14 | 0.45 | 0.36 | 0.97 | 55 | 64 | 154 |
| 12 | 31 | 1 | 39 | 29 | 0.60 | 0.44 | 0.97 | 40 | 49 | 139 |
| 13 | 30 | 2 | 26 | 42 | 0.72 | 0.54 | 0.94 | 28 | 46 | 226 |
| 14 | 29 | 3 | 13 | 55 | 0.84 | 0.69 | 0.91 | 16 | 43 | 313 |
| 15 | 24 | 8 | 5 | 63 | 0.87 | 0.83 | 0.75 | 13 | 85 | 805 |
| 16 | 21 | 11 | 1 | 67 | 0.88 | 0.95 | 0.66 | 12 | 111 | 1101 |
| 17 | 20 | 12 | 1 | 67 | 0.87 | 0.95 | 0.62 | 13 | 121 | 1201 |
| 18 | 13 | 19 | 0 | 68 | 0.81 | 1.00 | 0.41 | 19 | 190 | 1900 |

## Gini: penguins (100 on the worksheet)

| line | left Adelie, Chinstrap | right Adelie, Chinstrap | weighted Gini |
|---|---|---|---|
| length 40 | 30, 0 | 20, 50 | 0.286 |
| length 42 | 39, 1 | 11, 49 | 0.199 |
| length 44 | 48, 5 | 2, 45 | 0.129 |
| length 44.75 | 49, 5 | 1, 45 | 0.110 |
| length 46 | 50, 9 | 0, 41 | 0.153 |
| depth 17 | 5, 7 | 45, 43 | 0.498 |
| depth 18 | 21, 19 | 29, 31 | 0.499 |
| depth 18.65 | 37, 27 | 13, 23 | 0.478 |
| depth 19 | 40, 32 | 10, 18 | 0.484 |

Best split: length 44.75 (0.110), depth 18.65 (0.478)

## Decision tree: Titanic (100 on the worksheet)

| group | question | yes: survived, died | no: survived, died | weighted Gini |
|---|---|---|---|---|
| all | female | 17, 13 | 14, 56 | 0.371 |
| all | 1st class | 11, 10 | 20, 59 | 0.403 |
| all | 1st or 2nd class | 18, 22 | 13, 47 | 0.402 |
| all | under 16 | 6, 7 | 25, 62 | 0.421 |
| women | 1st class | 5, 1 | 12, 12 | 0.456 |
| women | 1st or 2nd class | 11, 1 | 6, 12 | 0.328 |
| women | under 16 | 4, 5 | 13, 8 | 0.478 |
| men | 1st class | 6, 9 | 8, 47 | 0.298 |
| men | 1st or 2nd class | 7, 21 | 7, 35 | 0.317 |
| men | under 16 | 2, 2 | 12, 54 | 0.309 |

Correct out of 100: always 'died' 69, one question 73, two levels 79.

## Overfitting: rain in Tokyo

worksheet, 100 days each: rainy 30 of 100 (2024), 25 of 100 (2025)

| depth | leaves | rain boxes | 2024 | 2025 |
|---|---|---|---|---|
| 1 | 2 | 1 | 0.890 | 0.870 |
| 2 | 4 | 2 | 0.890 | 0.870 |
| 3 | 7 | 4 | 0.920 | 0.820 |
| 4 | 11 | 6 | 0.960 | 0.810 |
| 6 | 14 | 7 | 0.980 | 0.810 |
| 8 | 16 | 8 | 0.990 | 0.810 |
| no limit | 17 | 8 | 1.000 | 0.810 |


all days: rainy 105 of 366 (2024), 84 of 365 (2025)

| depth | leaves | rain boxes | 2024 | 2025 |
|---|---|---|---|---|
| 1 | 2 | 1 | 0.863 | 0.893 |
| 2 | 4 | 2 | 0.863 | 0.893 |
| 3 | 8 | 5 | 0.863 | 0.885 |
| 4 | 14 | 6 | 0.888 | 0.879 |
| 6 | 30 | 11 | 0.915 | 0.868 |
| 8 | 48 | 22 | 0.945 | 0.860 |
| no limit | 82 | 39 | 0.992 | 0.814 |

## k-NN: rental bikes (731 days, MAE, mean of 5 random foldings, distance = sum of absolute differences)

Always the mean: 521

| features | weights 1, 10, 5 | as they are | standardized |
|---|---|---|---|
| temp | 443 | 443 | 443 |
| temp, dayoff | 277 | 276 | 277 |
| temp, dayoff, clear | 259 | 261 | 259 |
| temp, dayoff, clear, humidity |  | 339 | 251 |
| temp, dayoff, clear, humidity, wind |  | 350 | 248 |

Ten random columns added, standardized, four draws: 347, 334, 357, 346

| day | features | closest days | prediction | actual | error |
|---|---|---|---|---|---|
| A | temp | 24, 23, 22, 21, 20 | 316.8 | 198 | 118.8 |
| B | temp | 53, 52, 50, 51, 54 | 1055.0 | 2 | 1053.0 |
| C | temp | 78, 79, 80, 77, 81 | 1118.4 | 1488 | 369.6 |
| D | temp | 38, 37, 39, 40, 41 | 528.0 | 373 | 155.0 |
| A | temp, dayoff, clear | 22, 15, 12, 31, 35 | 200.2 | 198 | 2.2 |
| B | temp, dayoff, clear | 52, 48, 47, 45, 44 | 244.0 | 2 | 242.0 |
| C | temp, dayoff, clear | 78, 80, 76, 82, 83 | 988.6 | 1488 | 499.4 |
| D | temp, dayoff, clear | 40, 35, 50, 51, 31 | 639.0 | 373 | 266.0 |

## Introduction: houses

| house | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | mean error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| actual | 25.3 | 47.4 | 27.7 | 48.5 | 31.6 | 36.9 | 40.2 | 26.6 | 45.4 | 22.3 |  |
| forest | 18.8 | 46.1 | 27.3 | 36.5 | 31.9 | 47.7 | 38.8 | 26.0 | 49.0 | 22.6 | 3.7 |

Forest trained on the other 404 houses (`tools/house_results.py`); their mean for every house: 8.7.

## Linear regression: cars

- the ten cars: slope -0.00813, intercept 20.88, SSE 21.3, mean absolute error 1.13, above 5, below 5, zero at 2568 kg

- the 100 cars: slope -0.00720, intercept 20.06, SSE 392.2, mean absolute error 1.50, above 50, below 50, zero at 2787 kg

- all 398 cars: slope -0.00719, intercept 19.69, SSE 1347.0, mean absolute error 1.40, above 187, below 211, zero at 2739 kg

## Using the line: Olympic 100 m

- men: slope -0.01187 s per year, 1900: 11.02 s, 2000: 9.84 s, 2028: 9.50 s, 2050: 9.24 s, 9 s in 2070, 0 s in 2829

- women: slope -0.01490 s per year, 1900: 12.33 s, 2000: 10.84 s, 2028: 10.42 s, 2050: 10.09 s, 9 s in 2123, 0 s in 2727

- the lines cross in 2330 at 5.92 s

## Regression tree: concrete (40 on the worksheet, four to predict)

| cut | above: n | mean | below: n | mean | squared error removed |
|---|---|---|---|---|---|
| cement 327.5 | 31 | 28.0 | 9 | 53.3 | 4476 |
| cement 365 | 35 | 29.7 | 5 | 61.4 | 4385 |
| cement 311.5 | 29 | 27.6 | 11 | 49.9 | 3986 |
| cement 382.5 | 36 | 30.4 | 4 | 63.5 | 3947 |
| cement 318.5 | 30 | 28.0 | 10 | 50.8 | 3899 |
| age 21 | 16 | 21.6 | 24 | 41.8 | 3888 |
| cement 334 | 33 | 29.2 | 7 | 54.7 | 3747 |
| cement 331.5 | 32 | 28.9 | 8 | 52.9 | 3677 |

Strengths of A to D: 24, 33, 46, 44

## Random forest: rental bikes

| day | A | B | C | D | E |
|---|---|---|---|---|---|
| actual | 1576 | 1246 | 376 | 1208 | 2224 |
| mean of the best cuts of the 50 sheets | 1204 | 1245 | 582 | 796 | 1245 |
| mean of the squared errors | 188554 | 36225 | 157190 | 315741 | 995535 |
| squared error of the mean | 138328 | 2 | 42424 | 169793 | 959312 |


| five trees on paper | A | B | C | D | E |
|---|---|---|---|---|---|
| tree 1 | 1966 | 934 | 354 | 354 | 1966 |
| tree 2 | 2027 | 888 | 178 | 888 | 2027 |
| tree 3 | 1313 | 1313 | 338 | 338 | 1313 |
| tree 4 | 1678 | 886 | 343 | 659 | 2127 |
| tree 5 | 1294 | 1294 | 1040 | 1040 | 1294 |
| mean | 1655 | 1063 | 451 | 656 | 1745 |
| actual | 1576 | 1246 | 376 | 1208 | 2224 |

Comparison of the methods, scikit-learn, mean of 3 random 5-foldings (`tools/bike_results.py`):

|  | line | tree | knn | forest |
|---|---|---|---|---|
| five features | 300 | 258 | 251 | 231 |
| and ten random columns | 308 | 271 | 350 | 247 |

Trees: 1: 345, 3: 276, 10: 247, 30: 236, 100: 233, 300: 230

Permutation importance: temp: 291, dayoff: 230, clear: 11, humidity: 28, wind: 16, random: -2

## Bakery (`tools/bakery_results.js`, the forest of `explorer/bakery.html`)

| features | depth | trees | train | validation | test |
|---|---|---|---|---|---|
| temp | no limit | 100 | 59.2 | 54 | 69.6 |
| temp, rain | no limit | 100 | 56.2 | 52.4 | 62.2 |
| weekday | no limit | 100 | 36.8 | 40.7 | 53.6 |
| weekday, holiday | no limit | 100 | 36.1 | 42.6 | 54.7 |
| weekday, holiday, lastweek | no limit | 100 | 24.9 | 30.8 | 37.6 |
| weekday, holiday, recent | no limit | 100 | 21.9 | 21.6 | 24.2 |
| weekday, holiday, recent, temp, rain | no limit | 100 | 18.7 | 23.5 | 29.8 |
| weekday, month, holiday, school, promotion, temp, rain, lastweek, recent | no limit | 100 | 17.4 | 23.6 | 25.1 |
| weekday, holiday, recent | 1 | 100 | 44.2 | 43.1 | 54.6 |
| weekday, holiday, recent | 2 | 100 | 32.7 | 38.2 | 51.1 |
| weekday, holiday, recent | 3 | 100 | 28.1 | 30.6 | 42.9 |
| weekday, holiday, recent | 4 | 100 | 26.5 | 26.9 | 36.8 |
| weekday, holiday, recent | 6 | 100 | 24.6 | 21.7 | 24.8 |
| weekday, holiday, recent | 8 | 100 | 23.4 | 21.7 | 24.1 |
| weekday, holiday, recent | no limit | 100 | 21.9 | 21.6 | 24.2 |
| weekday, month, holiday, school, promotion, temp, rain, lastweek, recent | no limit | 1 | 18.7 | 26.2 | 19.4 |
| weekday, month, holiday, school, promotion, temp, rain, lastweek, recent | no limit | 10 | 18.4 | 23.5 | 26.3 |
| weekday, month, holiday, school, promotion, temp, rain, lastweek, recent | no limit | 100 | 17.4 | 23.6 | 25.1 |

Always the mean: {'valid': 48.1, 'test': 57}. Same as last week: {'valid': 27.5, 'test': 28.8}.

The seven days of the worksheet: 0, 170, 179, 166, 150, 143, 176 (same as last week: error 28.9)

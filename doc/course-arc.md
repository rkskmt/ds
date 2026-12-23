# Course arc

## What the course is

One thread in fifteen lectures, from guessing by hand to a random forest: a line → a better line → a tree → overfitting → similar days → a straight line → a forest → predicting sales and deciding. A lecture is 90 minutes.

## Decisions

- **Only what the random forest needs.** ROC, clustering, KD-trees, the curse of dimensionality as a topic, k-fold cross-validation, gradient descent, regularization, gradient boosting and data cleaning are left out. Before adding a topic, say what it is needed for on the thread and what goes in exchange.
- **No coding in class.** Copying a program leaves the student nothing to decide. Slides show no code except one （参考） slide at the end of a deck.
- **Paper instead.** About 60 minutes of explanation, about 25 minutes of work on an A4 worksheet, the rest for comparing results. The student does by hand what the algorithm does: judge 100 cases, draw a line, choose a question, look for similar days.
- **In the last lecture the program is finished and the student decides**: features, depth and number of trees on [explorer/bakery.html](../explorer/bakery.html), with one try on the test data.
- **A different subject in every lecture.** The exception is a comparison that only works on the same data: k-NN and the random forest on the rental bikes, and the two bakery lectures.
- **Real data, and a lot of it.** Paper has room for 100 cases. Groups of four share the counting.

## Lectures

| | Lecture | Subject | Deck | What the paper shows |
|---|---|---|---|---|
| 1 | Prediction, error, machine learning | house prices | `introduction` | people predict too; whose error is smaller? |
| 2 | Threshold, confusion matrix | spam mails | `threshold` | moving the line trades one kind of error for the other |
| 3 | Accuracy, precision, recall, cost | tumors | `metrics` | the best line depends on how heavy a miss is |
| 4 | Two features, Gini impurity | penguins | `gini` | a line can be scored; one feature is useless |
| 5 | Decision tree | Titanic passengers | `decision-tree` | choosing questions by counting |
| 6 | Overfitting, test data | rain in Tokyo | `overfitting` | boxes that fit 2024 fail in 2025 |
| 7 | k-NN regression, adding features | rental bikes | `knn` | day off and weather improve the prediction; a hurricane cannot be predicted |
| 8 | Units, standardization, useless features | rental bikes | `knn-scale` | dividing by the standard deviation changes who is similar |
| 9 | Linear regression, least squares | cars: weight and fuel economy | `linear-regression` | everyone's line has a sum of squared errors, and one line has the smallest |
| 10 | Slope, extrapolation, degree | Olympic 100 m | `line-use` | an extended line says absurd things (0 seconds in 2829) |
| 11 | Regression tree | strength of concrete | `regression-tree` | the best cut by means and counts |
| 12 | Bootstrap, random forest | rental bikes | `random-forest` | every student has other data; the class is the forest |
| 13 | Comparing methods, permutation importance | rental bikes | `forest-use` | five printed trees followed by hand |
| 14 | Making features, leakage, splitting by time, baseline | bakery sales | `bakery` | weather does not matter, the weekday does |
| 15 | Choosing, one test, deciding | bakery sales | `bakery-final` | fewer features win; the test comes once |

## Facts the lectures rest on

- **Mean of predictions** (lecture 12): the squared error of a mean of predictions is never larger than the mean of their squared errors. This holds for any class and any lines the students draw. That the class beats most of its members is not guaranteed; do not promise it.
- **Reduction of the squared error** (lecture 11): `n1 n2 / (n1 + n2) (mean1 - mean2)^2` equals the squared error removed by a cut, so students can score a cut without squaring every deviation.
- **Ten cars** (lecture 9): the competition is on the ten cars the line is drawn for, so nobody can beat the least-squares line. On other cars a drawn line may win by chance.
- **Outside the range** (lectures 10, 11, 13): a line keeps going, a tree and a forest repeat the mean of their last leaf.
- **Bakery**: the weekday column of the source is one day off its date column. The holiday column matches the German calendar on the dates, so the date is right, and the weekday is computed from it.

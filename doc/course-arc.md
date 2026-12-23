# Course arc

## What the course is

One thread, from drawing a line by hand to a random forest: threshold → better threshold → tree → overfitting → regression with k-NN → linear regression → random forest → predicting on one's own. A lecture is 90 minutes.

## Decisions

- **Only what the random forest needs.** ROC, clustering, KD-trees, the curse of dimensionality as a topic, gradient descent, regularization, gradient boosting and data cleaning are left out. Before adding a topic, say what it is needed for on the thread and what goes in exchange.
- **No coding in class.** Copying a program leaves the student nothing to decide. Slides show no code except one （参考） slide at the end of a deck.
- **Paper instead.** About 60 minutes of explanation, about 25 minutes of work on an A4 worksheet, the rest for comparing results. The student does by hand what the algorithm does: judge 100 cases, draw a line, choose a question, look for similar days.
- **A different subject in every lecture.** The exception is a comparison that only works on the same data (k-NN and the random forest on the rental bikes).
- **Real data, and a lot of it.** Paper has room for 100 cases. Groups of four share the counting.

## Lectures

| Lecture | Subject | Deck | What the paper shows |
|---|---|---|---|
| Threshold, confusion matrix | spam mails | `threshold` | moving the line trades one kind of error for the other |
| Accuracy, precision, recall, cost | tumors | `metrics` | the best line depends on how heavy a miss is |
| Two features, Gini impurity | penguins | `gini` | a line can be scored; one feature is useless |
| Decision tree | Titanic passengers | `decision-tree` | choosing questions by counting |
| Overfitting, test data | rain in Tokyo | `overfitting` | boxes that fit 2024 fail in 2025 |
| k-NN regression, adding features | rental bikes | `knn` | day off and weather improve the prediction; a hurricane cannot be predicted |
| Units, standardization, useless features | rental bikes | `knn-scale` | dividing by the standard deviation changes who is similar |

## Lectures without a deck yet

| Lecture | Subject | Idea |
|---|---|---|
| Linear regression (2) | tomorrow's highest temperature from today's | draw the line with a ruler and compete on the sum of squared errors; then read the slope, predict outside the range, raise the degree |
| Regression tree and random forest (3) | rental bikes | everyone gets a different draw of the data and draws one line; the mean of the class is a random forest. The squared error of the mean is never larger than the mean of the squared errors |
| Predicting (2) | bakery sales | finished code is handed out; students choose only the features and the depth, and are scored on days nobody has seen |

- A tree answers with the mean of a leaf, so a random forest cannot go beyond the range of its training data; a line can. Compare the two.
- The random columns of `knn-scale` are the reason to move to the forest: compare its error on the same data.
- Bakery data: [ddop](https://github.com/opimwue/ddop) (BSD-3-Clause). Its weekday column does not match the weekday of its date column. Find out why before using it.

# Deck conventions this course adds

- **Slides carry no code**, except the last slide `（参考）Python で…`. It reads one CSV the slide links to and must run as a script on its own (`python tools/check_cells.py`).
- **Tables of results are printed by the cell that computes them** (`#| output: asis`, `markdown_table` in `tools/figures.py`), so a table cannot disagree with the data. Prose states the property, not the number.
- **Frames have square corners and dark lines**: no rounded corners, pale outlines or drop shadows, in figures, boxes, worksheets and on the index page. Circles stay for what is a point or a node (a data point, a lecture on the index, a leaf to fill in on paper).
- **Marks are the same on slides and on paper**: filled for the class to be found (spam, malignant, survived, rain), open for the other.
- **Trees and k-NN come from `tools/lecture.py`**, not from scikit-learn: ties are always broken the same way, so a figure and a worksheet answer never change with a library version. scikit-learn appears on the （参考） slides, whose results no other slide quotes, and in the tools that save `data/*-results.json` for the comparison of methods.
- **A worksheet has a slide of its own**, titled `## ワークシート：… {.badge-practice}`, with the link to the PDF and the steps in 体言止め. The slides after it show the result of the same data.

# tools/

| Tool | What it does |
|---|---|
| `make_data.py` | downloads the original datasets once into `.raw/` and writes `data/*.csv` and the worksheet samples `data/sheet-*.csv` |
| `lecture.py` | confusion matrix, Gini impurity, decision tree, k-NN: used by the decks, the worksheets and `measure.py` |
| `figures.py` | figures of the decks and `markdown_table` |
| `worksheets.py` | `worksheets/*.md` → `pdf/worksheet-*.pdf`; a placeholder `{{name}}` in the text is the function of that name |
| `measure.py` | `python tools/measure.py > doc/measured-log.md`: every number the slides and worksheets rely on |
| `check_cells.py` | runs each deck's cells, and the code students see as a script in an empty folder; `-v` shows the output |
| `handouts` | rendered decks → `pdf/<deck>.pdf` |
| `preview-style` | preview of one deck without running its cells, for CSS and wording |
| `fig_cap.py` | limits displayed figures to 1920x1080 and 256 colors; loaded at kernel start through `_environment` and `.ipython/` |

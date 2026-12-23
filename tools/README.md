# tools/

| Tool | What it does |
|---|---|
| `make_data.py` | downloads the original datasets once into `.raw/` and writes `data/*.csv` and the worksheet samples `data/sheet-*.csv` |
| `lecture.py` | confusion matrix, Gini impurity, decision tree, k-NN: used by the decks, the worksheets and `measure.py` |
| `figures.py` | figures of the decks and `markdown_table` |
| `worksheets.py` | `worksheets/*.md` → `pdf/worksheet-*.pdf`; a placeholder `{{name}}` in the text is the function of that name; `copies: 50` in the header prints 50 numbered sheets, each with its own data |
| `house_results.py`, `bike_results.py`, `bakery_results.js` | train the forests the slides quote and save the numbers to `data/*-results.json`. Run them after a change to their data; the last one is `node tools/bakery_results.js > data/bakery-results.json` |
| `measure.py` | `python tools/measure.py > doc/measured-log.md`: every number the slides and worksheets rely on |
| `check_cells.py` | runs each deck's cells, and the code students see as a script in an empty folder; `-v` shows the output |
| `handouts` | rendered decks → `pdf/<deck>.pdf` |
| `preview-style` | preview of one deck without running its cells, for CSS and wording |
| `fig_cap.py` | limits displayed figures to 1920x1080 and 256 colors; loaded at kernel start through `_environment` and `.ipython/` |

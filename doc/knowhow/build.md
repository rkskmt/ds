# Build

```bash
quarto preview --port 4323       # local dev server (fixed port; ai-lectures uses 4321)
python tools/check_cells.py      # run every deck's cells in parallel, without rendering
python tools/worksheets.py       # worksheets -> pdf/worksheet-*.pdf
quarto render                    # build to _site/ (copies pdf/ too)
tools/handouts                   # slides -> pdf/*.pdf and _site/pdf/
```

- `tools/worksheets.py` and `tools/handouts` need a Chromium: `quarto install chromium`, or set `CSK_CHROME`.
- `tools/handouts` needs the [theme repository](https://github.com/rkskmt/quarto-cleanslidekit-revealjs) cloned next to this one, and node.

# Project

Quarto-based lecture website ("Data Science Lectures"): slide decks in Japanese, each with an A4 worksheet for paper. Tech stack and site structure are those of [ai-lectures](https://github.com/rkskmt/ai-lectures): the vendored **cleanslidekit-revealjs** extension, Python 3 via Jupyter, MathJax, D2, Quarto's lightbox.

## Structure

- `*.qmd`: decks; `index.qmd`: list of lectures; `handouts.qmd`: list of the PDFs
- `cluster-index.js`, `cluster-index.css`: draw the list of `index.qmd` as a scatter plot, one cluster per category. They read the Markdown list, so a new lecture or category needs only a line there. In a window narrower than 900px, or without JavaScript, the page shows the theme's network layout
- `worksheets/`: text (`*.md`) and print style (`style.css`) of the worksheets
- `data/`: the CSV files the decks, the worksheets and the students read ([data/README.md](../data/README.md))
- `tools/`: data preparation, worksheets, checks, measurements ([tools/README.md](../tools/README.md))
- `pdf/`: generated worksheets and slide handouts (not committed)
- `_quarto.yml`, `_metadata.yaml`, `_extensions/`: site configuration and theme

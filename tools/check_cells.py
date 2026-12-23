"""Run the decks' Python cells without rendering; every deck in its own process, in parallel.

    python tools/check_cells.py [deck.qmd ...]

1. The cells Quarto executes, in order (printed text goes to stdout with -v).
2. The code students see, in order, as one script in an empty folder that holds
   only the CSV files the deck links to.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def cells(text):
    for body in re.findall(r"^```\{python\}\n(.*?)^```", text, re.S | re.M):
        options = dict(re.findall(r"^#\| (\w[\w-]*): (.+)$", body, re.M))
        yield options, body


def run(code, folder, paths=()):
    head = "import sys\nsys.path[:0] = %r\nimport matplotlib\nmatplotlib.use('Agg')\n" % (list(map(str, paths)),)
    return subprocess.run([sys.executable, "-c", head + code], cwd=folder, capture_output=True, text=True)


def check(deck):
    text = deck.read_text(encoding="utf-8")
    found = list(cells(text))
    render = run("\n".join(b for o, b in found if o.get("eval") != "false"), ROOT, [ROOT])
    visible = [b for o, b in found if o.get("echo") == "true"]
    student = None
    if visible:
        with tempfile.TemporaryDirectory() as tmp:
            for name in re.findall(r"\]\(data/([\w-]+\.csv)\)", text):
                shutil.copy(ROOT / "data" / name, tmp)
            student = run("\n".join(visible), tmp)
    return deck.name, render, student


if __name__ == "__main__":
    verbose = "-v" in sys.argv
    decks = [ROOT / a for a in sys.argv[1:] if a != "-v"] or sorted(ROOT.glob("*.qmd"))
    failed = False
    with ThreadPoolExecutor(4) as pool:
        for name, render, student in pool.map(check, decks):
            for kind, result in (("render", render), ("student", student)):
                if result is None:
                    continue
                print(f"{'ok  ' if result.returncode == 0 else 'FAIL'} {name} {kind}")
                failed |= result.returncode != 0
                if result.returncode:
                    print(result.stderr[-1500:])
                elif verbose:
                    print(result.stdout)
    sys.exit(failed)

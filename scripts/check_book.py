"""Check all source chapters and execute every standalone Python code block.

The rendering uses Quarto Markdown code fences so examples remain copyable,
even without a notebook kernel. This separate check makes sure they actually run.
"""

import contextlib
import io
import json
import os
from pathlib import Path
import re
import sys
import traceback
from urllib.parse import urlsplit

import yaml
from PIL import Image
import zxingcpp

os.environ.setdefault("MPLBACKEND", "Agg")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from build_labs import CALLOUT, PYTHON, extract_exercises


ROOT = Path(__file__).resolve().parents[1]
SUPPORT_URL = "https://buymeacoffee.com/appliedai"
plt.show = lambda *args, **kwargs: None  # Retain graph creation; never open a GUI in CI.


def fail(message):
    raise AssertionError(message)


def check_notebook(path, questions, solved):
    nb = json.loads(path.read_text(encoding="utf-8"))
    if nb["nbformat"] != 4 or nb["metadata"]["kernelspec"]["name"] != "python3":
        fail(f"Invalid notebook metadata: {path.name}")
    cells = nb["cells"]
    ids = [cell["id"] for cell in cells]
    if len(set(ids)) != len(ids):
        fail(f"Duplicate cell IDs: {path.name}")
    for ex in questions:
        if f"exercise-{ex.number}" not in ids:
            fail(f"Missing exercise {ex.number} in {path.name}")
        if solved and f"solution-{ex.number}" not in ids:
            fail(f"Missing solution {ex.number} in {path.name}")
        if not solved and f"solution-{ex.number}" in ids:
            fail(f"A solution leaked into the practice notebook: {path.name}")
    for cell in cells:
        if cell["cell_type"] == "code":
            if cell["outputs"] or cell["execution_count"] is not None:
                fail(f"Unexpected output in source notebook: {path.name}")
            compile("".join(cell["source"]), str(path), "exec")


def main():
    config = yaml.safe_load((ROOT / "_quarto.yml").read_text())
    assert config["project"]["type"] == "book"
    assert config["execute"]["freeze"] == "auto"
    assert config["format"]["html"]["html-math-method"] == "mathjax"
    assert config["format"]["html"]["reference-location"] == "margin"
    assert config["book"]["search"]["location"] == "sidebar"
    assert config["book"]["sidebar"]["style"] == "docked"
    paths = []
    for item in config["book"]["chapters"]:
        paths.extend(item["chapters"] if isinstance(item, dict) else [item])
    paths += config["book"]["appendices"]
    actual = sorted((ROOT / "chapters").glob("*.qmd"))
    declared = sorted(ROOT / p for p in paths if p.startswith("chapters/"))
    assert len(actual) == 16 and actual == declared

    failures = []
    num_code = num_exercises = num_python_problems = 0
    figs = set()
    for name in paths:
        path = ROOT / name
        source = path.read_text(encoding="utf-8")
        if re.search(r"\b(?:TODO|TBD|FIXME|PLACEHOLDER)\b", source):
            fail(f"Unfinished text in {name}")
        for ref in re.findall(r"\]\(([^)\n]+\.(?:png|ipynb|qmd))\)", source):
            if urlsplit(ref).scheme or urlsplit(ref).netloc:
                # External Colab launch links are checked against the expected
                # repository paths by check_render.py.
                continue
            if not (path.parent / ref).is_file():
                fail(f"Missing linked resource in {name}: {ref}")
            if ref.endswith(".png"):
                figs.add((path.parent / ref).resolve())
        if source.count("$$") % 2:
            fail(f"Unbalanced display-math delimiters: {name}")
        if name.startswith("chapters/"):
            exercises = extract_exercises(path)
            assert len(exercises) >= 5 and source.count(CALLOUT) == len(exercises)
            n_py = sum(e.computational for e in exercises)
            assert n_py >= 2
            assert "::: {.column-margin}" in source and "{.aside}" in source
            num_exercises += len(exercises)
            num_python_problems += n_py
            for kind, solved in [("practice", False), ("solutions", True)]:
                nb = ROOT / "labs" / f"{path.name[:2]}-{kind}.ipynb"
                check_notebook(nb, exercises, solved)

        blocks = list(PYTHON.finditer(source))
        for match in blocks:
            num_code += 1
            line = source.count("\n", 0, match.start())+2
            output = io.StringIO()
            try:
                with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                    exec(compile(match.group(1), f"{name}:{line}", "exec"),
                         {"__name__": "__main__"})
            except Exception:
                failures.append((name, line, traceback.format_exc(), output.getvalue()))
            finally:
                plt.close("all")
        print(f"{name}: {len(blocks)} Python blocks checked", flush=True)

    if failures:
        for name, line, error, output in failures:
            print(f"\nFAILED {name}:{line}\n{error}\n{output}", file=sys.stderr)
        raise SystemExit(1)
    qr = ROOT / "assets" / "support" / "buy-me-a-coffee.png"
    assert qr.resolve() in figs and len(figs - {qr.resolve()}) == 20
    result = zxingcpp.read_barcode(Image.open(qr))
    assert result is not None and result.text == SUPPORT_URL, "Support QR does not decode to the intended URL"
    assert any(tool.get("href") == SUPPORT_URL for tool in config["book"]["sidebar"]["tools"])
    assert SUPPORT_URL in config["book"]["page-footer"]["right"]
    print(f"PASS: 16 chapters, {num_exercises} complete exercises "
          f"({num_python_problems} Python problems), {num_code} successfully executed "
          "Python blocks, 32 notebooks, 20 educational figures, and a verified support QR code.")


if __name__ == "__main__":
    main()

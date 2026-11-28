"""Build downloadable Jupyter notebooks from the book's actual exercises."""

from dataclasses import dataclass
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = ROOT / "chapters"
LABS = ROOT / "labs"
CALLOUT = '::: {.callout-note collapse="true" title="Show Solution"}'
EXERCISE = re.compile(r"^### Exercise (\d+): (.+)$", flags=re.MULTILINE)
PYTHON = re.compile(r"^~~~python[ \t]*\n(.*?)^~~~[ \t]*$", re.MULTILINE | re.DOTALL)


@dataclass(frozen=True)
class Exercise:
    number: int
    title: str
    prompt: str
    solution: str

    @property
    def computational(self):
        return bool(PYTHON.search(self.solution))


def extract_exercises(path):
    """Return ordered questions and complete solution text; fail on omissions."""
    source = path.read_text(encoding="utf-8")
    marker = re.search(r"^## Practice problems\s*$", source, re.MULTILINE)
    if not marker:
        raise ValueError(f"No practice section in {path.name}")
    practice = source[marker.end():]
    next_section = re.search(r"^## ", practice, re.MULTILINE)
    if next_section:
        practice = practice[:next_section.start()]
    headings = list(EXERCISE.finditer(practice))
    exercises = []
    for idx, heading in enumerate(headings):
        end = headings[idx+1].start() if idx+1 < len(headings) else len(practice)
        body = practice[heading.end():end]
        if body.count(CALLOUT) != 1:
            raise ValueError(f"Expected exactly one solution: {path.name}, {heading.group()}")
        prompt, callout = body.split(CALLOUT, maxsplit=1)
        match = re.search(r"^:::[ \t]*$", callout, re.MULTILINE)
        if not match or callout[match.end():].strip():
            raise ValueError(f"Malformed solution ending: {path.name}, {heading.group()}")
        solution = callout[:match.start()].strip()
        if not prompt.strip() or not solution:
            raise ValueError(f"Empty question or solution: {path.name}, {heading.group()}")
        if int(heading.group(1)) != idx+1:
            raise ValueError(f"Out-of-order question numbers: {path.name}")
        exercises.append(Exercise(idx+1, heading.group(2).strip(), prompt.strip(), solution))
    return exercises


def markdown_cell(cell_id, text):
    return {"cell_type": "markdown", "id": cell_id, "metadata": {},
            "source": text.strip().splitlines(keepends=True)}


def code_cell(cell_id, code):
    return {"cell_type": "code", "id": cell_id, "metadata": {},
            "execution_count": None, "outputs": [],
            "source": code.strip().splitlines(keepends=True)}


def solution_cells(exercise):
    """Keep surrounding derivations in Markdown, with working code in real cells."""
    cells = [markdown_cell(f"solution-{exercise.number}", "**Worked solution**")]
    end = 0
    for idx, match in enumerate(PYTHON.finditer(exercise.solution), start=1):
        before = exercise.solution[end:match.start()].strip()
        if before:
            cells.append(markdown_cell(f"explanation-{exercise.number}-{idx}", before))
        cells.append(code_cell(f"code-{exercise.number}-{idx}", match.group(1)))
        end = match.end()
    after = exercise.solution[end:].strip()
    if after:
        cells.append(markdown_cell(f"conclusion-{exercise.number}", after))
    return cells


def create_notebook(path, exercises, solved):
    title = path.read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")
    title = re.sub(r"\s*\{#sec-[^}]+\}$", "", title)
    kind = "Worked solutions" if solved else "Practice"
    intro = (
        f"# {title} — {kind}\n\n"
        "From *Probability and Statistics* by Shashikant Chaudhary.\n\n"
        "Use Python 3 with NumPy, SciPy and Matplotlib. "
        "Every dataset here is generated from a specified model. "
    )
    intro += ("The cells under each question contain the mathematical derivation "
              "and runnable code. Run them and compare with the theory."
              if solved else
              "Attempt each question before looking at its worked solution. "
              "Write derivations in Markdown and put your code in the supplied working cells.")
    cells = [markdown_cell("introduction", intro)]
    for ex in exercises:
        cells.append(markdown_cell(f"exercise-{ex.number}", f"## Exercise {ex.number}: {ex.title}\n\n{ex.prompt}"))
        if solved:
            cells.extend(solution_cells(ex))
        else:
            cells.append(markdown_cell(f"work-{ex.number}", "**Your work:**\n\nWrite your reasoning and conclusions here."))
            if ex.computational:
                cells.append(code_cell(f"attempt-{ex.number}", "# Your implementation"))
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "file_extension": ".py",
                              "mimetype": "text/x-python", "pygments_lexer": "ipython3"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def main():
    LABS.mkdir(exist_ok=True)
    paths = sorted(CHAPTERS.glob("[0-9][0-9]-*.qmd"))
    if len(paths) != 16:
        raise ValueError(f"Expected 16 chapters, found {len(paths)}")
    total = 0
    for path in paths:
        exercises = extract_exercises(path)
        if len(exercises) < 5 or sum(ex.computational for ex in exercises) < 2:
            raise ValueError(f"Incomplete exercises in {path.name}")
        total += len(exercises)
        number = path.name[:2]
        for kind, solved in [("practice", False), ("solutions", True)]:
            notebook = create_notebook(path, exercises, solved)
            target = LABS / f"{number}-{kind}.ipynb"
            target.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n",
                              encoding="utf-8")
        print(f"  {number}: {len(exercises)} questions, {sum(ex.computational for ex in exercises)} Python labs")
    print(f"Generated {2*len(paths)} notebooks from {total} exercises.")


if __name__ == "__main__":
    main()

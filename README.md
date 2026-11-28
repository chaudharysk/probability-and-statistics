# Probability and Statistics

**From mathematical foundations to computational practice**

An original calculus-based web textbook by Shashikant Chaudhary.

The book develops probability and statistics from first principles, using
derivations, worked examples, plots, simulations, and analytical and Python
exercises. It is intended for students with single-variable calculus and
basic Python, including students returning to the mathematics behind machine
learning. Multivariable integration and matrix operations are reviewed where
they enter the argument.

**Read online:** <https://chaudharysk.github.io/probability-and-statistics/>

If the book helps you, you can [buy me a coffee](https://buymeacoffee.com/appliedai) to support the work behind it. The full textbook remains free to read.

## Work through the book

Every chapter contains a mathematical development and applications, with
exercises whose solutions can be expanded only when needed. The companion
notebooks are complete Jupyter documents; use the practice version to attempt
the questions and the solutions version to compare your work. Each chapter
includes a direct **Open in Colab** button and a file download for both notebooks,
and the [notebook index](https://chaudharysk.github.io/probability-and-statistics/appendices/practice-labs.html)
lists every lab. All computational
examples use NumPy, SciPy and Matplotlib and run on Python 3.12.

## Build locally

Install [Quarto](https://quarto.org/docs/getting-started/) and Python 3.12.
From the repository root:

~~~bash
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/generate_figures.py
python scripts/build_labs.py
python scripts/check_book.py
quarto render
python scripts/check_render.py
quarto preview
~~~

No notebook kernel is needed for rendering. Python examples are intentionally
copy-pasteable fenced blocks; the validation script executes them separately.
All figures are generated reproducibly by the scripts using seeded simulations.
Quarto creates the table of contents, search index, MathJax mathematical
typesetting, previous/next chapter navigation and collapsible callouts.

## Publishing

The workflow at .github/workflows/publish.yml runs the checks and renders the
book on every push to main (and on manual dispatch). Quarto publishes the
rendered _book directory to gh-pages. This repository's publishing branch is
already initialized, and GitHub Pages serves it from the root of gh-pages.

If you reuse this project in a completely new repository, initialize the
gh-pages branch once before running the workflow. With a GitHub remote and
write access, run the following from the project root:

~~~bash
quarto publish gh-pages
~~~

Alternatively, initialize a dedicated gh-pages branch containing a .nojekyll
file and let the workflow populate it. In GitHub's Settings > Pages, select
**Deploy from a branch**, then **gh-pages**, **/(root)**, if the source has not
been configured automatically. The workflow requires the repository's Actions
permissions to allow its explicitly declared contents: write permission.

## Source organization

- _quarto.yml: the Quarto book configuration
- index.qmd, chapters/: original textbook content
- appendices/: mathematical and Python reference and notebook index
- assets/: deterministically generated PNG figures
- labs/: downloadable practice and solution notebooks
- scripts/: figure generation, notebook generation and validation

The source is new educational writing. The reading design is inspired by
academic Quarto books, including He Wang's open course websites; their
text, worked examples and figures are not reproduced here.

Copyright 2026 Shashikant Chaudhary.

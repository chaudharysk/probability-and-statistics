"""Validate the rendered website before publishing to GitHub Pages."""

from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from build_labs import extract_exercises


ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "_book"
SUPPORT_URL = "https://buymeacoffee.com/appliedai"
COLAB_BASE = "https://colab.research.google.com/github/chaudharysk/probability-and-statistics/blob/main/labs/"


class Document(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.ids = set()
        self.feed(raw)

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        self.tags.append((tag, attrs))
        if attrs.get("id"):
            self.ids.add(attrs["id"])

    handle_startendtag = handle_starttag

    def select(self, tag=None, **criteria):
        return [a for t, a in self.tags
                if (tag is None or tag == t)
                and all(a.get(key) == value for key, value in criteria.items())]

    def has_class(self, class_name):
        return any(class_name in a.get("class", "").split() for _, a in self.tags)


def check_pdf_edition(doc):
    purchase_url = "https://buymeacoffee.com/appliedai/e/604128"
    sample_pdf = Path("assets/probability-and-statistics-sample.pdf")
    assert "pdf-edition" in doc.ids and doc.has_class("pdf-edition-purchase")
    assert doc.has_class("pdf-edition-sample"), "Missing separate PDF sample card"
    purchase = doc.select("a", href=purchase_url)
    assert any("pdf-edition-buy" in a.get("class", "").split() for a in purchase)
    sample_links = doc.select("a", href=sample_pdf.as_posix())
    assert any(a.get("target") == "_blank" and "download" not in a for a in sample_links)
    assert any(a.get("download") == sample_pdf.name for a in sample_links)
    source = (ROOT / sample_pdf).read_bytes()
    assert source.startswith(b"%PDF-") and (BOOK / sample_pdf).read_bytes() == source


def check_notebook_actions(doc, number, rel):
    for kind, label in [("practice", "practice"), ("solutions", "solution")]:
        filename = f"{number:02d}-{kind}.ipynb"
        downloads = doc.select("a", href=f"../labs/{filename}")
        assert downloads and all(a.get("download") == filename for a in downloads), (
            f"Notebook opens as JSON rather than downloading: {rel}, {filename}"
        )
        assert all(a.get("aria-label") == f"Download chapter {number} {label} notebook"
                   for a in downloads), f"Missing accessible download name: {rel}, {filename}"
        launch = doc.select("a", href=COLAB_BASE + filename)
        assert launch and all(a.get("target") == "_blank" for a in launch), (
            f"Missing direct Colab launch: {rel}, {filename}"
        )
        assert all({"noopener", "noreferrer"} <= set(a.get("rel", "").split())
                   and a.get("aria-label") == f"Open chapter {number} {label} notebook in Google Colab"
                   for a in launch), f"Incomplete Colab link attributes: {rel}, {filename}"


def main():
    sources = [ROOT / "index.qmd", *sorted((ROOT / "chapters").glob("*.qmd")),
               *sorted((ROOT / "appendices").glob("*.qmd"))]
    pages = {}
    for src in sources:
        rel = src.relative_to(ROOT).with_suffix(".html")
        path = BOOK / rel
        assert path.is_file(), f"Missing page: {rel}"
        html = path.read_text(encoding="utf-8")
        doc = Document(html)
        pages[path.resolve()] = doc
        assert "quarto-sidebar" in doc.ids, f"No native book sidebar in {rel}"
        assert "quarto-search" in doc.ids, f"No search textbox in {rel}"
        assert "quarto-margin-sidebar" in doc.ids, f"No margin navigation in {rel}"
        assert doc.has_class("page-navigation"), f"No previous/next navigation in {rel}"
        assert '"location": "sidebar"' in html and '"type": "textbox"' in html
        support_links = doc.select("a", href=SUPPORT_URL)
        assert any("quarto-navigation-tool" in a.get("class", "").split()
                   and a.get("aria-label") == "Buy me a coffee" for a in support_links), (
            f"Missing accessible sidebar support link in {rel}"
        )
        assert any("book-support-footer" in a.get("class", "").split()
                   for a in support_links), f"Missing footer support link in {rel}"
        if src.name == "index.qmd":
            check_pdf_edition(doc)
            assert doc.has_class("book-support-card")
            assert any("book-support-button" in a.get("class", "").split()
                       for a in support_links), "Missing homepage support button"
            assert any("assets/support/buy-me-a-coffee.png" in a.get("src", "")
                       for a in doc.select("img")), "Missing homepage support QR code"
        assert "{mermaid}" not in html and "??sec-" not in html, f"Unrendered markup in {rel}"
        assert not re.search(r"\?{2,}sec-",html), f"Unresolved cross-reference in {rel}"
        for attr in doc.select("img"):
            # The plots are accessible as well as visually informative.
            if "/assets/" in attr.get("src","") or attr.get("src","").startswith("assets/"):
                assert attr.get("alt"), f"Missing plot alt text: {rel}, {attr}"

        if src.parent.name == "chapters":
            expected = len(extract_exercises(src))
            actual = len(doc.select("div", **{
                "aria-label": "Toggle callout", "aria-expanded": "false",
                "data-bs-toggle": "collapse",
            }))
            assert html.count("Show Solution") == actual == expected, (
                f"Expected {expected} initially collapsed solutions in {rel}, got {actual}"
            )
            assert doc.has_class("margin-aside") and doc.has_class("column-margin"), (
                f"Missing rendered margin material in {rel}"
            )
            assert doc.has_class("math") and "mathjax" in html.lower(), f"Math missing in {rel}"
            assert doc.has_class("code-copy-button"), f"Code copying missing in {rel}"
            number = int(src.name[:2])
            # The active chapter label and the study schedule must agree.
            assert re.search(
                r'<a [^>]+class="[^"]*sidebar-link active[^"]*"[^>]*>\s*'
                r'<span class="menu-text"><span class="chapter-number">'
                + str(number) + r"</span>", html
            ), f"Incorrect chapter numbering in {rel}"
            assert doc.has_class("notebook-actions"), f"No notebook controls in {rel}"
            check_notebook_actions(doc, number, rel)
            if "{mermaid}" in src.read_text():
                assert doc.has_class("mermaid-js"), f"Unrendered diagram in {rel}"
                assert "mermaid.min.js" in html, f"Missing Mermaid renderer in {rel}"
        if src.name == "practice-labs.qmd":
            for number in range(1, 17):
                check_notebook_actions(doc, number, rel)
        print(f"Verified {rel}")

    search = json.loads((BOOK / "search.json").read_text(encoding="utf-8"))
    indexed = {urlsplit(item["href"]).path for item in search if item.get("text")}
    for src in sources:
        rel = src.relative_to(ROOT).with_suffix(".html").as_posix()
        assert rel in indexed, f"Page not indexed for search: {rel}"

    # Check all relative page and resource links, including cross-chapter anchors.
    failures = []
    for path, doc in pages.items():
        for tag, attrs in doc.tags:
            target = attrs.get("href") if tag in ("a", "link") else attrs.get("src")
            if target is None:
                continue
            url = urlsplit(target)
            if url.scheme or url.netloc:
                continue
            path_part = unquote(url.path)
            if not path_part:
                # In-page anchors used by Quarto are often managed by JavaScript.
                continue
            if path_part.startswith("/probability-and-statistics/"):
                local = BOOK / path_part.removeprefix("/probability-and-statistics/")
            elif path_part.startswith("/"):
                local = BOOK / path_part.lstrip("/")
            else:
                local = path.parent / path_part
            local = local.resolve()
            if not local.exists():
                failures.append(f"{path.relative_to(BOOK)} -> {target}")
            elif local in pages and url.fragment and unquote(url.fragment) not in pages[local].ids:
                failures.append(f"{path.relative_to(BOOK)} -> missing anchor {target}")
    if failures:
        raise AssertionError("Broken relative links:\n"+"\n".join(failures))

    for dirname, glob, count in [("assets","*.png",20),("labs","*.ipynb",32)]:
        originals = sorted((ROOT / dirname).glob(glob))
        assert len(originals) == count, f"Wrong source {dirname} count"
        for original in originals:
            rendered = BOOK / dirname / original.name
            assert rendered.read_bytes() == original.read_bytes(), f"Stale or missing resource {rendered}"
    qr = Path("assets/support/buy-me-a-coffee.png")
    assert (BOOK / qr).read_bytes() == (ROOT / qr).read_bytes()
    print(f"PASS: {len(pages)} HTML pages, {len(search)} indexed sections, "
          "all internal links, 20 figures, 32 notebooks, MathJax, Mermaid, copy buttons, "
          "chapter navigation, margin notes, initially collapsed solutions, "
          "all Colab launch and notebook download links, and the support links and QR.")


if __name__ == "__main__":
    main()

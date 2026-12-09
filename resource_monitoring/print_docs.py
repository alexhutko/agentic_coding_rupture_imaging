"""Print the current Markdown and public text documents under pdfs/."""

from html import escape
import base64
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

import textwrap

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import REPO, STATE, write

TEXT_TITLES = {"STATUS.txt": "Project status", "STATUS_detailed.txt": "Detailed project status",
               "README_prompt": "Handoff prompt", "USAGE_CAP.txt": "Shared resource limits"}


def wrap_lines(text, width=88, continuation="    "):
    """Keep existing records and indentation, wrapping long entries for reading."""
    return "\n".join(line if len(line) <= width else textwrap.fill(
        line.expandtabs(4), width=width, subsequent_indent=continuation,
        replace_whitespace=False, break_long_words=True, break_on_hyphens=False)
        for line in text.splitlines()) + "\n"


def wrapped_markdown(source):
    """Write a reading copy of a text report or a station table. Preserve the raw file."""
    original = source.read_text()
    title = TEXT_TITLES.get(source.name)
    if title is None:
        if source.suffix != ".txt":
            return
        if max(map(len, original.splitlines()), default=0) <= 100:
            # A revised caption can fit on shorter lines. Refresh any reading
            # copy we previously generated from a longer version of the text.
            companion = source.with_suffix(".md")
            if not companion.is_file():
                return
            sections = companion.read_text().split("\n\n", 2)
            if (len(sections) != 3
                    or not sections[1].startswith(f"[Plain text]({source.name}) · [PDF](")
                    or not sections[2].startswith(("One station per entry.", "```text\n"))):
                return
    title = title or source.stem.replace("_", " ").replace("beam interval", "stack sampling")
    if source.parent == REPO:
        pdf = f"pdfs/{source.stem}.pdf"
    else:
        import os
        pdf = os.path.relpath(REPO / "pdfs" / source.relative_to(REPO).with_suffix(".pdf"), source.parent)
    header = f"# {title}\n\n[Plain text]({source.name}) · [PDF]({pdf})\n\n"
    if source.name == "README_prompt":
        header += ("[Working decisions](Working_Decisions.md) · [Catalog figures and movies](catalog_results/README.md) · "
                   "[Open questions](Current_sticking_points.md) · [Detailed status](STATUS_detailed.md) · "
                   "[Palu MUSIC review](validation/music-reference/README.md)\n\n")
    if source.stem.startswith("stations_"):
        header += "One station per entry. An indented line continues the preceding entry. The plain text retains the original columns.\n\n"
    write(source.with_suffix(".md"), header + "```text\n" + wrap_lines(original) + "```\n", 0o644)


DOCS = (
    "README.md",
    "AGENTS.md",
    "REFERENCES.md",
    "metaprompt.md",
    "DECISIONS.md",
    "Current_sticking_points.md",
    "Working_Decisions.md",
    "guides/wphase.md",
    "Project_iteration.md",
    "TILLICUM.md",
    "USAGE_CAP.txt",
    "STATUS.txt",
    "STATUS_detailed.txt",
    "README_prompt",
)
# Public study trees may acquire a new page after this module was imported.
PUBLIC_STUDIES = ("reference_results", "validation", "guides", "paper")


def public_study_document(path):
    if not path.is_relative_to(REPO) or path.resolve() != path or not path.is_file():
        return False
    return path.relative_to(REPO).parts[0] in PUBLIC_STUDIES and (
        path.suffix == ".txt"
        or (path.suffix == ".md" and not path.with_suffix(".txt").is_file())
    )


DOCS += tuple(
    str(p.relative_to(REPO))
    for root in PUBLIC_STUDIES
    for p in sorted((REPO / root).rglob("*"))
    if p.suffix in (".txt", ".md") and public_study_document(p)
)
catalog_site = REPO / "catalog_results"
DOCS += tuple(str(p.relative_to(REPO)) for p in
              [catalog_site / "README.md", *sorted(catalog_site.glob("[0-9][0-9][0-9][0-9]/*/README.md"))]
              if p.is_file() and p.resolve() == p)
for event_catalog in ("paired_results", "catalog_comparisons"):
    directory = REPO / event_catalog
    pages = [directory / "README.md", *sorted(directory.glob("[0-9][0-9][0-9][0-9]/*/*/README.md"))]
    DOCS += tuple(str(p.relative_to(REPO)) for p in pages if p.is_file() and p.resolve() == p)
for event_catalog in ("catalog_comparisons", "catalog_results"):
    DOCS += tuple(str(p.relative_to(REPO)) for p in sorted((REPO / event_catalog / "sort").glob("*.md"))
                  if p.is_file() and p.resolve() == p)
WEB = "https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/main/"
STYLE = """
@page {size:Letter;margin:.7in; @bottom-right {content:counter(page);font:9pt sans-serif;color:#566}}
body{font:10.5pt/1.4 'DejaVu Sans',sans-serif;color:#192d37}
h1,h2,h3{color:#174c60;break-after:avoid;line-height:1.2}
h1{font-size:21pt}h2{font-size:15pt}h3{font-size:12pt}
a{color:#15586c}img{max-width:100%;height:auto}pre{white-space:pre-wrap;overflow-wrap:anywhere}
pre,code{font:8.5pt/1.4 monospace}table{border-collapse:collapse;width:100%;font-size:9pt}
td,th{padding:5pt;border-bottom:1px solid #ccd6da;text-align:left;vertical-align:top}
th{background:#eaf0f2}tr,img{break-inside:avoid}th:first-child{min-width:16%}
"""


def print_docs(names):
    if (STATE / "doc-packages").is_dir():
        sys.path.insert(0, str(STATE / "doc-packages"))
    from markdown_it import MarkdownIt
    from weasyprint import HTML

    markdown = MarkdownIt("commonmark", {"html": False}).enable("table")

    def asset(url):
        if url.startswith("data:image/png;base64,"):
            return {
                "string": base64.b64decode(url.split(",", 1)[1], validate=False),
                "mime_type": "image/png",
            }
        if not url.startswith(WEB):
            raise ValueError("Only local copies of repository figures are printable")
        path = REPO / unquote(urlsplit(url).path.split("/blob/main/", 1)[1])
        if (
            path.resolve() != path
            or not path.is_relative_to(REPO)
            or path.suffix not in {".png", ".svg"}
        ):
            raise ValueError("Invalid PDF resource")
        return {
            "string": path.read_bytes(),
            "mime_type": "image/svg+xml" if path.suffix == ".svg" else "image/png",
        }

    for name in names:
        catalog_page = re.fullmatch(r"(?:catalog_results/(?:[0-9]{4}/[\w.-]+/)?|(?:paired_results|catalog_comparisons)/(?:[0-9]{4}/[\w.-]+/(?:fast|full)/)?)README\.md", name)
        root_page = re.fullmatch(r"validation/bp-roots/catalog/(?:[0-9]{4}/)?README\.md", name)
        if (name not in DOCS and not public_study_document(REPO / name)
                and not ((catalog_page or root_page) and (REPO / name).resolve() == REPO / name)):
            raise ValueError("Unknown document")
        if name in TEXT_TITLES or (name.endswith(".txt") and not (REPO / name).is_symlink()):
            wrapped_markdown(REPO / name)
        text = (
            (REPO / name)
            .read_text()
            .replace("<!-- live -->", "")
            .replace("<!-- /live -->", "")
        )
        event_page = re.fullmatch(r"catalog_results/[0-9]{4}/[\w.-]+/README\.md", name)
        if name == "Working_Decisions.md" or event_page:
            # Section markers belong to the publishing job and are hidden on GitHub.
            text = re.sub(r"(?m)^<!--[^\n]*?-->[ \t]*\n?", "", text)
        if name == "README.md":
            text = re.sub(r"(?m)^</?details>|^<summary>.*?</summary>$", "", text)
        if name == "validation/mccc-review/README.md":
            from resource_monitoring.print_record_sections import print_sections
            intro = text.split("## ",1)[0]
            tail = "## Earthquakes without a record section"
            if tail in text:
                intro += "\n" + tail + text.split(tail,1)[1]
            covers = {}
            for part, title in (("overview", "First-P record sections"), ("windows", "Four MCCC window trials")):
                heading = "# Catalog first-P alignment review"
                volume = intro.replace(heading, f"{heading} — {title}", 1)
                html = "<style>" + STYLE + "</style>" + markdown.render(volume)
                covers[part] = HTML(string=html, base_url=WEB + name, url_fetcher=asset).write_pdf()
            print_sections(text, REPO / name, REPO / "pdfs" / Path(name).with_suffix(".pdf"), covers)
            continue
        body = (
            markdown.render(text)
            if name.endswith(".md")
            else "<pre>" + escape(text) + "</pre>"
        )
        extra = (
            "table{table-layout:fixed}th:first-child{width:26%}"
            if name in {"Project_iteration.md", "DECISIONS.md"}
            else ""
        )
        if event_page:
            extra += "th:first-child,td:first-child{white-space:nowrap}table{margin-bottom:.15in}"
        if name == "guides/README.md":
            extra += "pre,table{break-inside:avoid}td:first-child{min-width:23%}"
        if name == "guides/multi-cmt.md":
            extra += "table{table-layout:fixed}th:first-child{width:52%}"
        if name == "paper/comparisons/README.md":
            # Put the six-event portrait figure on the page with its introduction.
            extra += "p>img{display:block;max-height:6.35in;object-fit:contain;margin:auto}"
        body = re.sub(
            r"<p>(<img [^>]*>)</p>\s*<p>(<strong>[^<]+</strong>.*?)</p>",
            r"<figure>\1<figcaption>\2</figcaption></figure>",
            body,
            flags=re.S,
        )
        extra += "figure{margin:.15in 0;break-inside:avoid}figure img{max-height:5.9in;object-fit:contain}figcaption{font-size:9pt}"
        if name == "STATUS_detailed.txt":
            sections = re.split(r"(?m)^([1-4]\. [^\n]+)\n\n", text)
            pieces = []
            for number, (title, content) in enumerate(
                zip(sections[1::2], sections[2::2])
            ):
                pieces.append("<h2>" + escape(title) + "</h2>")
                if number == 0:
                    pieces.append("<pre>" + escape(content.strip()) + "</pre>")
                else:
                    pieces.extend(
                        "<p>" + escape(" ".join(p.splitlines())) + "</p>"
                        for p in content.strip().split("\n\n")
                    )
            body = "".join(pieces)
        html = (
            "<html lang='en'><meta charset='utf-8'><style>"
            + STYLE
            + extra
            + "</style><body>"
            + body
            + "</body></html>"
        )
        result = HTML(string=html, base_url=WEB + name, url_fetcher=asset).write_pdf()
        dest = REPO / "pdfs" / Path(name).with_suffix(".pdf")
        if not dest.exists() or dest.read_bytes() != result:
            write(dest, result, 0o644)


if __name__ == "__main__":
    print_docs(sys.argv[1:] or DOCS)

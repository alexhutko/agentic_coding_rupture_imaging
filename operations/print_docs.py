"""Print the current Markdown and public text documents under pdfs/."""

from html import escape
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit

from common import REPO, STATE, write

DOCS = (
    "README.md",
    "AGENTS.md",
    "metaprompt.md",
    "DECISIONS.md",
    "Project_iteration.md",
    "TILLICUM.md",
    "guides/backprojection.md",
    "USAGE_CAP.txt",
    "STATUS.txt",
    "STATUS_detailed.txt",
    "README_prompt",
)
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
        if not url.startswith(WEB):
            raise ValueError("Only local copies of repository figures are printable")
        path = REPO / unquote(urlsplit(url).path.split("/blob/main/", 1)[1])
        if path.resolve() != path or not path.is_relative_to(REPO) or path.suffix != ".png":
            raise ValueError("Invalid PDF resource")
        return {"string": path.read_bytes(), "mime_type": "image/png"}

    for name in names:
        if name not in DOCS:
            raise ValueError("Unknown document")
        text = (REPO / name).read_text().replace("<!-- live -->", "").replace("<!-- /live -->", "")
        body = markdown.render(text) if name.endswith(".md") else "<pre>" + escape(text) + "</pre>"
        extra = (
            "table{table-layout:fixed}th:first-child{width:26%}"
            if name in {"Project_iteration.md", "DECISIONS.md"}
            else ""
        )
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

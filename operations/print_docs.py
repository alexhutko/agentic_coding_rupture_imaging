"""Print the current Markdown and public text documents under pdfs/."""

from html import escape
import base64
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

from common import REPO, STATE, write

DOCS = (
    "README.md",
    "AGENTS.md",
    "metaprompt.md",
    "DECISIONS.md",
    "Current_sticking_points.md",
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
        if name not in DOCS:
            raise ValueError("Unknown document")
        text = (REPO / name).read_text().replace("<!-- live -->", "").replace("<!-- /live -->", "")
        body = markdown.render(text) if name.endswith(".md") else "<pre>" + escape(text) + "</pre>"
        extra = (
            "table{table-layout:fixed}th:first-child{width:26%}"
            if name in {"Project_iteration.md", "DECISIONS.md"}
            else ""
        )
        if name == "guides/backprojection.md":
            # One Markdown caption supplies the inline guide and the standalone
            # figure plates. Keep the printable caption on the artwork's page.
            figures = []

            def plate(match):
                graphic, caption = match.groups()
                graphic = graphic.replace('.png"', '.svg"')
                figures.append(f"<figure>{graphic}<figcaption>{caption}</figcaption></figure>")
                label = re.search(r"<strong>(.*?)</strong>", caption).group(1)
                return f'<p class="plate-ref"><a href="#plate-{len(figures)}">{label}</a></p>'

            body = re.sub(
                r"<p>(<img [^>]*>)</p>\s*<p>(<strong>Figure \d+\..*?)</p>", plate, body, flags=re.S
            )
            if not figures or len(figures) != text.count("!["):
                raise ValueError("Each guide figure needs a numbered caption directly below it")
            widths = {
                "Feature": (20, 31, 33, 16),
                "Station-weighted injection, at 0 s": (50, 25, 25),
                "Measured Palu stage": (46, 20, 18, 16),
            }

            def table_columns(match):
                columns = "".join(f'<col style="width:{w}%">' for w in widths.get(match[2], ()))
                return "<table><colgroup>" + columns + "</colgroup>" + match[1]

            body = re.sub(r"<table>(\s*<thead>\s*<tr>\s*<th>([^<]+)</th>)", table_columns, body)
            extra += "table{table-layout:fixed;break-inside:avoid}th:first-child{min-width:0}h2.run-guide{break-before:page}"
            body = body.replace(
                "<h2>Reproduction and measured resources</h2>",
                '<h2 class="run-guide">Reproduction and measured resources</h2>',
            )
            extra += 'figure{margin:0;break-inside:avoid}figure img{display:block;width:100%;max-height:7.45in;object-fit:contain}figcaption{font:9.5pt/1.4 "DejaVu Sans",sans-serif;margin-top:10pt}.plate{break-before:page}.plate-ref{margin:.4em 0;font-size:9pt}'
            plates = "".join(
                f'<section class="plate" id="plate-{i}">{fig}</section>'
                for i, fig in enumerate(figures, 1)
            )
            packet = HTML(
                string="<html lang='en'><meta charset='utf-8'><title>Palu backprojection figure plates</title><style>"
                + STYLE
                + extra
                + "</style><body>"
                + plates
                + "</body></html>",
                base_url=WEB + name,
                url_fetcher=asset,
            ).write_pdf()
            write(REPO / "pdfs/guides/palu-figures.pdf", packet, 0o644)
            body += plates
        if name == "STATUS_detailed.txt":
            sections = re.split(r"(?m)^([1-4]\. [^\n]+)\n\n", text)
            pieces = []
            for number, (title, content) in enumerate(zip(sections[1::2], sections[2::2])):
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

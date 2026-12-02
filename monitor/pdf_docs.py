"""Build print copies of reviewed project documents, using only local image assets."""
from functools import lru_cache
from html import escape
import os
from pathlib import Path
import sys
import tempfile

from limits import HERE, REPO

WEB = "https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/main/"
LIVE = ("STATUS.txt", "STATUS_detailed.txt", "README_prompt", "README.md")
GUIDES = ("backprojection", "music", "compressive-sensing", "multi-cmt")
STATIC = ("AGENTS.md", "DECISIONS.md", "Project_iteration.md", "TILLICUM.md", "USAGE_CAP.txt", "metaprompt.md",
          "guides/comparisons.md", "guides/backprojection-audit.md", *(f"guides/{name}.md" for name in GUIDES))
CSS = """
@page { size: Letter; margin: 0.68in 0.72in 0.65in;
  @bottom-left { content: 'Earthquake rupture imaging'; font: 8pt sans-serif; color: #4b5b61 }
  @bottom-right { content: counter(page) ' / ' counter(pages); font: 8pt sans-serif; color: #4b5b61 } }
body { font: 10.5pt/1.4 'DejaVu Sans', sans-serif; color: #1c3038; overflow-wrap: anywhere }
h1,h2,h3 { color: #125459; line-height: 1.17; break-after: avoid }
h1 { font-size: 23pt; margin: 0 0 12pt } h2 { font-size: 15pt; margin: 17pt 0 6pt }
h3 { font-size: 12pt } p, li { orphans: 2; widows: 2 } a { color: #12626b }
pre, code { font: 8.5pt/1.4 'DejaVu Sans Mono', monospace }
pre { white-space: pre-wrap; background: #f1f5f5; padding: 7pt; overflow-wrap: anywhere }
table { border-collapse: collapse; width: 100%; font-size: 8.5pt }
thead { display: table-header-group } th,td { border-bottom: 0.6pt solid #c2cbce; padding: 4pt; text-align: left }
th { background: #e8f0ef } tr,img { break-inside: avoid } img { width: 100%; height: auto; display: block }
.text { white-space: pre-wrap; margin: 0; font: 9pt/1.4 'DejaVu Sans Mono', monospace }
.gap { height: 7pt } .note { color:#526268; font-size:8.5pt }
"""


def pdf_path(name):
    return str(Path("pdf") / Path(name).with_suffix(".pdf"))


@lru_cache(maxsize=1)
def engines():
    # The host timer uses system Python. Optional private packages stay outside Git.
    if (HERE / "doc-packages").is_dir():
        sys.path.insert(0, str(HERE / "doc-packages"))
    from markdown_it import MarkdownIt
    from weasyprint import HTML
    return MarkdownIt("commonmark", {"html": False}).enable("table"), HTML


def render(name, source):
    markdown, html = engines()
    if name.endswith(".md"):
        body = markdown.render(source.replace("<!-- status:start -->", "").replace("<!-- status:end -->", ""))
    else:
        body = ''.join('<p class="text">' + escape(line) + '</p>' if line else '<div class="gap"></div>'
                       for line in source.splitlines())
    title = Path(name).name
    images = {}
    if name in (f"guides/{guide}.md" for guide in GUIDES):
        img = "guides/figures/" + Path(name).stem + ".png"
        images[WEB + img] = REPO / img
        for kind in ("stations", "waveforms"):
            observed = f"guides/figures/{Path(name).stem}-palu-{kind}.png"
            images[WEB + observed] = REPO / observed

    if name == "Project_iteration.md":
        path = "guides/figures/sumatra-eu-clusters.png"
        images[WEB + path] = REPO / path

    if name == "guides/backprojection-audit.md":
        for filename in ("sumatra-eu-clusters.png", "tohoku-bp-review.png"):
            path = "guides/figures/" + filename
            images[WEB + path] = REPO / path

    if name == "guides/backprojection.md":
        observed = "guides/figures/backprojection-palu.png"
        images[WEB + observed] = REPO / observed

    for guide, files in {
        "multi-cmt": ("multi-cmt-palu-rupture", "multi-cmt-palu-records"),
        "music": ("music-palu-rupture",),
        "compressive-sensing": ("compressive-sensing-palu-rupture",),
    }.items():
        if name == f"guides/{guide}.md":
            for file in files:
                path = f"guides/figures/{file}.png"
                images[WEB + path] = REPO / path

    def load_image(url):
        # No external fetching, arbitrary local files or relative path traversal.
        path = images.get(url)
        if path is None or path.resolve() != path or not path.is_file():
            raise ValueError("Unexpected PDF resource")
        return {"string": path.read_bytes(), "mime_type": "image/png"}

    styles = CSS
    if name == "guides/backprojection-audit.md":
        styles += """
table { break-inside: avoid; overflow-wrap: normal }
th, td { overflow-wrap: normal }
table:first-of-type th:first-child, table:first-of-type td:first-child,
table:first-of-type th:nth-child(2) { white-space: nowrap }
"""
    if name == "Project_iteration.md":
        styles += """
table { table-layout: fixed }
th:first-child { width: 26% }
li { break-inside: avoid }
h3:nth-of-type(2), h3:nth-of-type(3) { break-before: page }
"""
    if name == "DECISIONS.md":
        styles += """
table { table-layout: fixed; overflow-wrap: normal }
th:first-child { width: 22% }
th:nth-child(2) { width: 39% }
"""
    markup = ('<!doctype html><html lang="en"><meta charset="utf-8"><title>' + escape(title) +
              '</title><style>' + styles + '</style><body>' + body + '</body></html>')
    return html(string=markup, base_url=WEB + name, url_fetcher=load_image).write_pdf()


def write_pdfs(sources):
    outputs = {}
    for name, source in sources.items():
        relative = pdf_path(name)
        path = REPO / relative
        if path.resolve() != path:
            raise ValueError("Unexpected PDF destination")
        path.parent.mkdir(parents=True, exist_ok=True)
        data = render(name, source)
        if not path.exists() or path.read_bytes() != data:
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
                temp = Path(f.name)
                try:
                    f.write(data)
                    f.flush()
                    os.fchmod(f.fileno(), 0o644)
                    os.replace(temp, path)
                finally:
                    temp.unlink(missing_ok=True)
        outputs[relative] = data
    return outputs


if __name__ == "__main__":
    write_pdfs({name: (REPO / name).read_text() for name in (*LIVE, *STATIC)})

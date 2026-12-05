"""Check links and heading anchors in the tracked Markdown pages, including generated galleries."""

import argparse
import csv
import html
import re
import subprocess
import threading
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import requests
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
PARSER = MarkdownIt("commonmark").enable("table")
SAME = "/alexhutko/agentic_coding_rupture_imaging/"
LINK = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)""", re.I)
PAGE = re.compile(r"https?://[^\s<>)\]]+")
GATES = defaultdict(lambda: threading.Semaphore(2))


@lru_cache(maxsize=128)
def read_page(file):
    return PARSER.parse(file.read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def anchors(file):
    result = set()
    tokens = read_page(file)
    for i, t in enumerate(tokens):
        if t.type == "heading_open":
            name = "".join(c.content for c in tokens[i+1].children if c.type in ("text", "code_inline"))
            slug = re.sub(r"[^\w\- ]", "", name.lower()).replace(" ", "-")
            base, n = slug, 0
            while slug in result:
                n += 1
                slug = f"{base}-{n}"
            result.add(slug)
        if t.type in ("inline", "html_block"):
            result.update(re.findall(r'(?:id|name)="([^"]+)"', t.content))
    return result


def links(file):
    def visit(tokens):
        for t in tokens:
            if t.type in ("link_open", "image"):
                yield t.attrGet("href" if t.type == "link_open" else "src")
            elif t.type in ("html_inline","html_block"):
                yield from LINK.findall(t.content)
            elif t.type == "text":
                yield from (u.rstrip(".,;") for u in PAGE.findall(t.content))
            if t.children:
                yield from visit(t.children)
    return set(visit(read_page(file)))


class PageAnchors(HTMLParser):
    """HTML ids and named links, including GitHub's heading permalinks."""
    def __init__(self):
        super().__init__()
        self.names = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("id", "name") and value:
                self.names.add(value.removeprefix("user-content-"))
            elif tag == "a" and key == "href" and value and value.startswith("#"):
                self.names.add(unquote(value[1:]))


def remote(url):
    host = urlsplit(url).netloc.lower()
    with GATES[host]:
        try:
            with requests.get(url, stream=True, timeout=(7, 14),
                              headers={"User-Agent": "RuptureImaging-citation-check/1.0"}) as response:
                code, destination = response.status_code, response.url
                fragment = unquote(urlsplit(url).fragment)
                kind = response.headers.get("Content-Type", "")
                if fragment and 200 <= code < 300 and "html" in kind:
                    # GitHub inserts line targets in the browser. Check the real line
                    # numbers against the raw file at the very same commit.
                    region = re.fullmatch(r"L(\d+)(?:-L(\d+))?", fragment)
                    if host == "github.com" and "/blob/" in urlsplit(url).path and region:
                        owner, repo, _, ref, file = urlsplit(url).path.lstrip("/").split("/", 4)
                        raw = requests.get(f"https://raw.githubusercontent.com/{owner}/{repo}/{ref}/{file}",
                                           timeout=(7, 14))
                        raw.raise_for_status()
                        first, last = map(int, (region[1], region[2] or region[1]))
                        if 1 <= first <= last <= len(raw.content.splitlines()):
                            return "ok", destination
                    doc = PageAnchors()
                    doc.feed(response.text)
                    if fragment not in doc.names:
                        return "missing external heading", destination
            if 200 <= code < 300 and code != 202:
                return "ok", destination
            issue = f"HTTP {code}"
        except requests.RequestException as error:
            issue, destination = type(error).__name__, url
        if host == "doi.org":
            doi = urlsplit(url).path[1:]
            for registry in ("https://api.crossref.org/works/", "https://api.datacite.org/dois/"):
                try:
                    response = requests.get(registry+doi, timeout=(7,15))
                    if response.ok:
                        entry = response.json()
                        identifier = (entry.get("message", {}).get("DOI") or
                                      entry.get("data",{}).get("attributes",{}).get("doi"))
                        if identifier and identifier.lower() == doi.lower():
                            return "verified DOI registration", destination
                except (requests.RequestException, ValueError, AttributeError):
                    continue
        return issue, destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--local-only", action="store_true")
    args = parser.parse_args()
    files = subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard","-z","--","*.md"], cwd=ROOT).decode().split("\0")
    external, issues, count, pages = defaultdict(set), [], 0, 0
    for name in filter(None, files):
        file = ROOT / name
        if not file.is_file():
            continue
        pages += 1
        for url in links(file):
            count += 1
            u = urlsplit(html.unescape(url))
            if u.scheme in ("mailto","tel"):
                continue
            if u.netloc in ("github.com","raw.githubusercontent.com") and u.path.startswith(SAME) and any(k in u.path for k in ("/blob/main/","/tree/main/","/raw/refs/heads/main/","/main/")):
                part = u.path.split("/main/",1)[1]
                target = ROOT / unquote(part)
            elif u.netloc or u.scheme:
                external[url].add(name)
                continue
            else:
                target = (file.parent/unquote(u.path)).resolve() if u.path else file
            if target.is_dir():
                if not u.fragment:
                    continue
                target = target/"README.md"
            error = "missing local target" if not target.is_file() else ""
            if not error and u.fragment and target.suffix == ".md" and unquote(u.fragment).lower() not in anchors(target):
                error = "missing heading"
            if error:
                issues.append((name,url,error,""))
    args.out.mkdir(parents=True, exist_ok=True)
    def table(file, header, data):
        with (args.out/file).open("w") as stream:
            w=csv.writer(stream,delimiter="\t",lineterminator="\n"); w.writerow(header); w.writerows(data)
    table("local.tsv",("page","url","result","destination"),issues)
    print(f"{pages} pages, {count:,} links counted once per page, {len(issues)} local issues, {len(external)} external URLs",flush=True)
    if not args.local_only:
        with ThreadPoolExecutor(12) as pool:
            checked = list(pool.map(remote, sorted(external)))
        table("external.tsv",("url","result","destination","example_page","pages"),
              [(u,*v,min(external[u]),len(external[u])) for u,v in zip(sorted(external),checked)])
        print(Counter(v[0] for v in checked),flush=True)


if __name__ == "__main__":
    main()

"""Published pages are written without the first person."""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Capital MY, OUR and US are network codes or column names. "us" inside a name,
# address or identifier is not a word.
WORDS = re.compile(
    r"(?<![\w./@:=&-])(?:[Ww]e|[Oo]urs?|us|[Mm]y|[Mm]yself|[Oo]urselves|I(?:'m|'ve|'ll)?|[Ww]e(?:'re|'ve|'ll))"
    r"(?![\w/@=&-]|\.\w)"
)


def test_pages_have_no_first_person():
    listed = subprocess.run(["git", "ls-files", "*.md"], cwd=ROOT, capture_output=True, text=True, check=True)
    found = []
    for name in listed.stdout.split():
        page = ROOT / name
        if name in ("AGENTS.md", "CLAUDE.md") or not page.is_file():  # both name the words to avoid
            continue
        text = re.sub(r"https?://\S+|`[^`]*`", "", page.read_text())
        found += [f"{name}: {text[max(0, m.start() - 40):m.end() + 40]!r}" for m in WORDS.finditer(text)]
    assert not found, "\n".join(found[:20])

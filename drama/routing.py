"""Read a small topic index, then one section. Never load all skills at startup."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def topic(name):
    catalog = read_json(ROOT / "ROUTER.yaml")
    group, _, key = name.partition("/")
    if group in catalog and key:
        item = read_json(ROOT / catalog[group]).get(key)
        if item:
            path, _, heading = item.partition("#")
            body = (ROOT / path).read_text(encoding="utf-8")
            if heading:
                sections = re.split(r"^## (.+)$", body, flags=re.MULTILINE)
                for title, section in zip(sections[1::2], sections[2::2]):
                    if heading == title:
                        return "## " + title + section.rstrip()
                raise ValueError(f"Missing section {heading} in {path}")
            return body.strip()
    raise ValueError("Unknown route. Check the index, then use workflow/update.")


def index():
    for category, file in read_json(ROOT / "ROUTER.yaml").items():
        for name in read_json(ROOT / file):
            yield f"{category}/{name}"


PAGES = {"D": 61, "A": 50, "B": 34, "C": 6, "T": 8, "X": 13, "Y": 16, "P": 159}


def source(code, first, last=None):
    """Print a selected range from a locally supplied PDF without an index."""
    import subprocess

    last = first if last is None else last
    if code not in PAGES or not 1 <= first <= last <= PAGES[code]:
        raise ValueError("Check the source ID and inclusive page range in docs/evidence.md")
    path = ROOT / "private" / "sources" / f"{code}.pdf"
    if not path.is_file():
        raise ValueError(f"Provide private/sources/{code}.pdf or open your original PDF")
    try:
        return subprocess.run(
            ["pdftotext", "-layout", "-enc", "UTF-8", "-f", str(first), "-l", str(last),
             str(path), "-"], stdout=subprocess.PIPE, encoding="utf-8", check=True
        ).stdout
    except FileNotFoundError:
        raise ValueError("For text lookup install Poppler or open the original PDF") from None

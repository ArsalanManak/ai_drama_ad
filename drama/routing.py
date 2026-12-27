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
    raise ValueError("Unknown route. Check the index, then use learning/discover.")


def index():
    for category, file in read_json(ROOT / "ROUTER.yaml").items():
        for name in read_json(ROOT / file):
            yield f"{category}/{name}"

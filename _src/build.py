"""Build the site: content/resume.json + _src/index.html.j2 -> _site/

Usage: python _src/build.py
"""

import hashlib
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlsplit

from jinja2 import Environment, FileSystemLoader, StrictUndefined, TemplateError
from markupsafe import Markup, escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
PUBLIC = ["css", "js", "admin", "favicon.ico", "Faraz_Omar_Resume.pdf"]

SECTIONS = [
    ("about", "About"),
    ("experience", "Experience"),
    ("projects", "Projects"),
    ("skills", "Toolkit"),
    ("education", "Education"),
    ("contact", "Contact"),
]

# Text that must not be blank. "experience.company" means every item in the list.
REQUIRED = [
    "person.name", "person.headline", "person.location", "person.email",
    "site.description", "hero.eyebrow", "hero.intro", "about.lede", "contact.title",
    "experience.company", "experience.role", "experience.start", "experience.end",
    "projects.title", "skills.title", "certifications.name",
    "education.school", "education.degree",
]


class ContentError(Exception):
    pass


def rich(text):
    """Escape text, then turn **bold** and *italic* into HTML."""
    html = str(escape(text))
    html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html)
    html = re.sub(r"\*(.+?)\*", r"<em>\1</em>", html)
    return Markup(html)


def asset(path):
    """Add a content hash so browsers fetch the file again when it changes."""
    digest = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:8]
    return f"{path}?v={digest}"


def check(data):
    for path in REQUIRED:
        group, field = path.split(".")
        if group not in data:
            raise ContentError(f"'{group}' is missing")
        value = data[group]
        for number, item in enumerate(value if isinstance(value, list) else [value], 1):
            if not str(item.get(field) or "").strip():
                where = f"{group} #{number}" if isinstance(value, list) else group
                raise ContentError(f"{where}: '{field}' is empty")

    urls = [data["person"].get("linkedin")]
    urls += [item.get("url") for key in ("projects", "certifications") for item in data[key]]
    for url in filter(None, urls):
        if urlsplit(url).scheme not in ("http", "https"):
            raise ContentError(f"link must start with https:// : {url}")


def resume_file(data):
    """Return the uploaded resume's path relative to the repo, or None."""
    name = (data["person"].get("resume_pdf") or "").lstrip("/")
    if not name:
        return None
    path = (ROOT / name).resolve()
    if not path.is_relative_to(ROOT / "assets") or path.suffix.lower() != ".pdf":
        raise ContentError(f"resume must be a PDF inside assets/: {name}")
    if not path.is_file():
        raise ContentError(f"resume file not found: {name}")
    return path.relative_to(ROOT)


def build():
    data = json.loads((ROOT / "content/resume.json").read_text(encoding="utf-8"))
    check(data)
    resume = resume_file(data)

    # A section backed by an empty list is hidden, along with its nav links.
    sections = [
        {"id": id_, "label": label}
        for id_, label in SECTIONS
        if data.get(id_) or (id_ == "skills" and data["certifications"])
    ]
    for number, section in enumerate(sections, 1):
        section["index"] = f"{number:02d}"

    env = Environment(
        loader=FileSystemLoader(ROOT / "_src"),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["rich"] = rich
    env.globals["asset"] = asset
    html = env.get_template("index.html.j2").render(
        **data,
        sections=sections,
        index={s["id"]: s["index"] for s in sections},
        resume_url=quote(resume.as_posix()) if resume else None,
        year=date.today().year,
    )

    # Everything rendered, so it is safe to replace the previous output.
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    for name in PUBLIC:
        source = ROOT / name
        if source.is_dir():
            shutil.copytree(source, OUT / name, ignore=shutil.ignore_patterns(".*"))
        elif source.is_file():
            shutil.copy2(source, OUT / name)
    if resume:
        (OUT / resume).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / resume, OUT / resume)
    (OUT / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    try:
        build()
    except (ContentError, TemplateError, json.JSONDecodeError) as error:
        sys.exit(f"Build failed: {error}")
    print(f"Built {OUT / 'index.html'}")

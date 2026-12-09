#!/usr/bin/env python3
"""Dependency-free smoke checks for the project's static HTML experiences."""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PAGES = (
    "index.html",
    "hub.html",
    "ayaskant-comparison.html",
    "ayaskant-poc-demo/index.html",
    "ayaskant-flightdeck/index.html",
    "kalpa-ayaskant/dashboard.html",
    "pilot-console/index.html",
)


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.refs: list[str] = []
        self.h1_count = 0
        self.labels_for: set[str] = set()
        self.inputs: list[dict[str, str]] = []
        self.images: list[dict[str, str]] = []
        self.canvases: list[dict[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = {key: value or "" for key, value in attrs}
        if attrs_dict.get("id"):
            self.ids.append(attrs_dict["id"])
        if tag in {"a", "link", "script", "img", "source"}:
            ref_key = "src" if tag in {"script", "img", "source"} else "href"
            if attrs_dict.get(ref_key):
                self.refs.append(attrs_dict[ref_key])
        if tag == "h1":
            self.h1_count += 1
        if tag == "label" and attrs_dict.get("for"):
            self.labels_for.add(attrs_dict["for"])
        if tag == "input":
            self.inputs.append(attrs_dict)
        if tag == "img":
            self.images.append(attrs_dict)
        if tag == "canvas":
            self.canvases.append(attrs_dict)


def check_page(relative: str) -> list[str]:
    page = ROOT / relative
    parser = PageParser()
    parser.feed(page.read_text(encoding="utf-8"))
    parser.close()
    errors: list[str] = []

    duplicates = sorted({item for item in parser.ids if parser.ids.count(item) > 1})
    if duplicates:
        errors.append(f"duplicate id(s): {', '.join(duplicates)}")
    if parser.h1_count != 1:
        errors.append(f"expected one h1, found {parser.h1_count}")

    ids = set(parser.ids)
    for ref in parser.refs:
        url = urlsplit(ref)
        if url.scheme or url.netloc:
            continue
        if url.fragment and not url.path and url.fragment not in ids:
            errors.append(f"missing in-page target #{url.fragment}")
        if url.path:
            target = (page.parent / url.path).resolve()
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                errors.append(f"missing local resource: {ref}")
            elif url.fragment and target.suffix.lower() == ".html":
                target_parser = PageParser()
                target_parser.feed(target.read_text(encoding="utf-8"))
                target_parser.close()
                if url.fragment not in set(target_parser.ids):
                    errors.append(f"missing target in {ref}")

    for field in parser.inputs:
        if field.get("type", "text") in {"hidden", "submit", "button", "reset"}:
            continue
        if not (field.get("aria-label") or field.get("aria-labelledby") or field.get("id") in parser.labels_for):
            errors.append(f"input {field.get('id') or '(no id)'} has no explicit label")
    for image in parser.images:
        if "alt" not in image:
            errors.append(f"image {image.get('src', '(no src)')} has no alt attribute")
    for canvas in parser.canvases:
        if canvas.get("role") == "img" and not (canvas.get("aria-label") or canvas.get("aria-labelledby")):
            errors.append(f"canvas {canvas.get('id', '(no id)')} has no accessible name")

    return errors


def main() -> int:
    failed = False
    for page in PAGES:
        errors = check_page(page)
        if errors:
            failed = True
            for error in errors:
                print(f"FAIL {page}: {error}")
        else:
            print(f"OK   {page}")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())

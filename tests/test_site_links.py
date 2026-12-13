"""Every local reference in the site resolves to a file (next-site 9.9.15).

A static crawl of site/: each page's href and src, each script's imports and the links it writes, each
stylesheet's url() and @import, and each literal fetch path. Data paths (data/...) are built by the
export and checked by the export tests; addresses with a template placeholder (${...}) are skipped.
After the cutover a reference left pointing at a moved or archived file shows up here, not on the
live site."""
from __future__ import annotations

import re
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"

HTML_REF = re.compile(r"""\b(?:href|src)\s*=\s*["']([^"'<>]+)["']""")
JS_IMPORT = re.compile(r"""(?:\bimport\s+(?:[^"';]*?\s+from\s+)?|\bimport\(\s*|\bexport\s+[^"';]*?\s+from\s+)["']([^"']+)["']""")
JS_FETCH = re.compile(r"""\bfetch(?:Data)?\(\s*["']([^"']+)["']""")
CSS_REF = re.compile(r"""url\(\s*["']?([^"')]+)["']?\s*\)|@import\s+["']([^"']+)["']""")


def _local(ref: str) -> str | None:
    """The file part of a local reference, or None for one that is not a site file."""
    ref = ref.strip()
    if not ref or ref.startswith(("#", "http:", "https:", "mailto:", "tel:", "data:", "javascript:", "//")) or "${" in ref:
        return None
    path = re.split(r"[?#]", ref, maxsplit=1)[0]
    if not path:
        return None
    return path


def references(site: Path = SITE) -> list[tuple[Path, str]]:
    """(file, reference) for every local reference in the site's pages, scripts and stylesheets."""
    found = []
    for f in sorted(site.iterdir()):
        if not f.is_file():
            continue
        text = f.read_text(encoding="utf-8")
        if f.suffix == ".html":
            refs = HTML_REF.findall(text)
            for script in re.findall(r"<script[^>]*>(.*?)</script>", text, flags=re.S):
                refs += JS_IMPORT.findall(script) + JS_FETCH.findall(script)
            for style in re.findall(r"<style[^>]*>(.*?)</style>", text, flags=re.S):
                refs += [a or b for a, b in CSS_REF.findall(style)]
        elif f.suffix == ".js":
            refs = JS_IMPORT.findall(text) + JS_FETCH.findall(text) + HTML_REF.findall(text)
        elif f.suffix == ".css":
            refs = [a or b for a, b in CSS_REF.findall(text)]
        else:
            continue
        found += [(f, r) for r in refs]
    return found


def broken(site: Path = SITE) -> list[str]:
    problems = []
    for f, ref in references(site):
        path = _local(ref)
        if path is None:
            continue
        target = (site / path.lstrip("/")) if path.startswith("/") else (f.parent / path)
        rel = target.resolve().relative_to(site.resolve()).as_posix() if target.resolve().is_relative_to(site.resolve()) else None
        if rel is None:
            problems.append(f"{f.name}: {ref} points outside site/")
            continue
        if rel.startswith("data/") or rel == "version.json":
            continue                     # built by the export and by stamp-site, not in git
        if rel in ("", ".") or target.is_dir():
            if not (target / "index.html").exists():
                problems.append(f"{f.name}: {ref} has no index.html")
            continue
        if not target.exists():
            problems.append(f"{f.name}: {ref} does not exist")
    return problems


def test_every_reference_resolves():
    assert len(references()) > 100, "the crawl found the site's references"
    problems = broken()
    assert not problems, "\n".join(problems)


def test_a_broken_reference_is_found(tmp_path):
    (tmp_path / "page.html").write_text('<link href="gone.css"><script type="module" src="./here.js"></script><a href="/">Home</a>',
                                        encoding="utf-8")
    (tmp_path / "here.js").write_text('import { x } from "./missing.js?v=__BUILD__";\nfetchData("data/x.json");\n', encoding="utf-8")
    (tmp_path / "index.html").write_text("", encoding="utf-8")
    assert sorted(broken(tmp_path)) == ["here.js: ./missing.js?v=__BUILD__ does not exist", "page.html: gone.css does not exist"]

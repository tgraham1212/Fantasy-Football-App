"""Recap text (weekly-recap 2.13.6): the developer page next/_recap-check.html prints every recap of the
season through next/recap-text.js; every finding, story and award has text with no empty values."""

from __future__ import annotations

import json
import re

import pytest

from tests.layout.controls import SITE_DATA

SRC = SITE_DATA.parent.parent / "src" / "ffapp" / "recap.py"
TEXT_JS = SITE_DATA.parent / "next" / "recap-text.js"
BAD = re.compile(r"undefined|NaN|null|\[object|: ,|, \.|\$\{")


def recap_files(league: str) -> list[dict]:
    folder = SITE_DATA / league / "recaps"
    index = json.loads((folder / "index.json").read_text(encoding="utf-8"))
    return [json.loads((folder / w["file"]).read_text(encoding="utf-8")) for w in index["weeks"]]


def test_finding_kinds_match_templates():
    kinds = set(re.findall(r'finding\("(\w+)"', SRC.read_text(encoding="utf-8")))
    kinds |= {"clinched", "out"}  # made from a loop over (edge, kind)
    js = TEXT_JS.read_text(encoding="utf-8")
    templates = set(re.findall(r"^  (\w+): \{$", js.split("const KINDS = {", 1)[1].split("\n};", 1)[0], flags=re.M))
    assert kinds == templates


@pytest.mark.parametrize("league", ["dynasty", "redraft"])
def test_every_kind_has_a_template(open_page, league):
    recaps = recap_files(league)
    assert recaps, "the build writes recaps for the finished weeks"
    page, _ = open_page(f"next/_recap-check.html?league={league}", 1280)
    page.wait_for_selector("body[data-ready]")
    sections = page.locator("section[data-week]")
    assert sections.count() == len(recaps)
    for i, r in enumerate(recaps):
        sec = sections.nth(i)
        assert sec.locator(".lead").count() == (1 if r["lead"] else 0)
        assert sec.locator(".story").count() == len(r["stories"])
        assert sec.locator(".award").count() == len(r["awards"])
        assert sec.locator(".finding").count() == len(r["findings"])
        assert sec.locator(".record").count() == len(r["records_held"])
        assert sec.locator(".best").count() == len(r["season_best_players"])
        for line in sec.locator("p, li").all_inner_texts():
            assert line.strip() and not BAD.search(line), f"week {r['week']}: {line!r}"

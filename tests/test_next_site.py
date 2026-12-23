"""The site (next-site 9.9, docs/next-site.md): checks that need no browser.

Browser checks are in tests/layout/test_next_shell.py."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from ffapp.bracket import BracketRules
from ffapp.config import COLOUR_SLOTS, ConfigError, load_config
from ffapp.export import playoff_weeks

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
TABS = ("index.html", "week.html", "season.html", "managers.html", "players.html", "history.html")
OKLCH = re.compile(r"--([a-z0-9-]+):\s*oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\)")


def next_tokens() -> dict[str, tuple[float, float, float]]:
    css = (SITE / "tokens.css").read_text(encoding="utf-8")
    return {name: (float(L), float(C), float(h)) for name, L, C, h in OKLCH.findall(css)}


def hue_gap(a: float, b: float) -> float:
    d = abs(a - b) % 360
    return min(d, 360 - d)


# -- 9.9.7.1 playoff weeks -----------------------------------------------------------------------


@pytest.mark.parametrize("start, weeks", [(15, [15, 16, 17]), (14, [14, 15, 16])])
def test_playoff_chips_follow_league_settings(start, weeks):
    """9.9.7.1: the export lists one playoff week per bracket round from the league's start week."""
    rules = BracketRules.from_league({"settings": {"playoff_week_start": start, "playoff_teams": 6}})
    assert playoff_weeks(rules) == weeks


# -- 9.9.5 Manager colours -----------------------------------------------------------------------


def test_manager_colours_fixed_and_clear_of_blue_and_red():
    """9.9.5: each current Manager has one slot from the Manager directory, no slot repeats among a league's current
    Managers, a person in two leagues has the same slot in both, and every slot's hue is at least 20 degrees from
    blue (250) and red (25)."""
    tokens = next_tokens()
    for slot in COLOUR_SLOTS:
        assert f"mgr-{slot}" in tokens, f"tokens.css has no --mgr-{slot}"
        h = tokens[f"mgr-{slot}"][2]
        assert hue_gap(h, 250) >= 20 and hue_gap(h, 25) >= 20, f"--mgr-{slot} hue {h} is too close to blue or red"
    config = load_config(ROOT / "config" / "leagues.yaml")
    colours = config.manager_colours
    for key in config.leagues:
        data = SITE / "data" / f"{key}.json"
        if not data.exists():
            pytest.skip("site/data not built (python -m ffapp build)")
        teams = json.loads(data.read_text(encoding="utf-8"))["teams"]
        current = {str(t["user_id"]) for t in teams}
        assert current <= set(colours), f"{key}: Managers without a colour: {sorted(current - set(colours))}"
        assert len({colours[u] for u in current}) == len(current), f"{key}: a slot is used twice among the current Managers"
        assert all(t["colour"] == colours[str(t["user_id"])] for t in teams)                  # the same slot in every league: one directory


# -- 9.9, 9.9.16.1 and 9.9.17: at the root, the classic files archived, open to search ----------------


def test_pages_deploy_at_the_root():
    """9.9: the six tab pages sit at the site root, each loading the shared shell, with no /next/ folder, and the
    deploy uploads the whole site/ folder."""
    assert not (SITE / "next").exists(), "site/next/ is gone after the cutover"
    for page in TABS:
        html = (SITE / page).read_text(encoding="utf-8")
        for ref in ("tokens.css?v=__BUILD__", "shell.css?v=__BUILD__", "shell.js?v=__BUILD__"):
            assert ref in html, f"{page} does not load {ref}"
    # the cold run publishes the site folder of the deployed code it runs from (refresh-scheduling 5.6.3)
    for wf, folder in (("refresh.yml", "deployed/site"), ("site.yml", "site")):
        text = (ROOT / ".github" / "workflows" / wf).read_text(encoding="utf-8")
        assert re.search(r"upload-pages-artifact@v\d+[\s\S]*?path:\s*" + re.escape(folder) + r"\s*$", text, re.M), f"{wf} no longer uploads {folder}/"


def test_pages_open_to_search():
    """9.9.17: no page carries a noindex robots tag."""
    for page in sorted(SITE.glob("*.html")):
        assert "noindex" not in page.read_text(encoding="utf-8"), f"{page.name} carries noindex"


def test_classic_archive_outside_the_deploy():
    """9.9.16.1: the classic site's files are kept in archive/classic-site/ with a README, and nothing in the
    deploy refers into the archive or to a classic file."""
    archive = ROOT / "archive" / "classic-site"
    assert (archive / "README.md").exists() and (archive / "app.js").exists() and (archive / "styles.css").exists()
    for name in ("app.js", "styles.css", "refresh.js", "vendor/chart.umd.js"):
        assert not (SITE / name).exists(), f"site/{name} is a classic file"
    for path in [*SITE.glob("*.html"), *SITE.glob("*.js"), *SITE.glob("*.css")]:
        text = path.read_text(encoding="utf-8")
        assert "archive/" not in text, f"{path.name} refers into the archive"
        assert not re.search(r"""["'`(]\.\./""", text), f"{path.name} refers above the site root"

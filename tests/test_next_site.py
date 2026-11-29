"""The redesign at /next/ (next-site 9.9, docs/next-site.md): checks that need no browser.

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
NEXT = SITE / "next"
TABS = ("index.html", "week.html", "season.html", "managers.html", "players.html", "history.html")
OKLCH = re.compile(r"--([a-z0-9-]+):\s*oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\)")


def next_tokens() -> dict[str, tuple[float, float, float]]:
    css = (NEXT / "tokens.css").read_text(encoding="utf-8")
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
    """9.9.5: each current Manager has one slot, no slot repeats in a league, every listed Manager is
    in the league, and every slot's hue is at least 20 degrees from blue (250) and red (25)."""
    tokens = next_tokens()
    for slot in COLOUR_SLOTS:
        assert f"mgr-{slot}" in tokens, f"next/tokens.css has no --mgr-{slot}"
        h = tokens[f"mgr-{slot}"][2]
        assert hue_gap(h, 250) >= 20 and hue_gap(h, 25) >= 20, f"--mgr-{slot} hue {h} is too close to blue or red"
    config = load_config(ROOT / "config" / "leagues.yaml")
    for key, league in config.leagues.items():
        assert len(set(league.colours.values())) == len(league.colours), f"{key}: a slot is used twice"
        data = SITE / "data" / f"{key}.json"
        if not data.exists():
            pytest.skip("site/data not built (python -m ffapp build)")
        teams = json.loads(data.read_text(encoding="utf-8"))["teams"]
        current = {str(t["user_id"]) for t in teams}
        assert current <= set(league.colours), f"{key}: Managers without a colour: {sorted(current - set(league.colours))}"
        assert set(league.colours) <= current, f"{key}: colours listed for Managers not in the league: {sorted(set(league.colours) - current)}"
        assert all(t["colour"] == league.colours[str(t["user_id"])] for t in teams)


def _league_yaml(tmp_path: Path, colours: str) -> Path:
    path = tmp_path / "leagues.yaml"
    path.write_text(f'leagues:\n  dynasty:\n    league_id: "1"\n    colours:\n{colours}', encoding="utf-8")
    return path


@pytest.mark.parametrize("colours, message", [
    ('      "1": h1-light\n      "2": h1-light\n', "twice"),
    ('      "1": blue\n', "must be one of"),
    ('      abc: h1-light\n', "Sleeper user ids"),
])
def test_bad_colour_config_is_refused(tmp_path, colours, message):
    with pytest.raises(ConfigError, match=message):
        load_config(_league_yaml(tmp_path, colours))


# -- 9.9 and 9.9.1: beside the current site, kept out of search --------------------------------------

CURRENT_PAGES = ("index.html", "calibration.html", "pick-values.html")


def test_next_pages_deploy_beside_current():
    """9.9: the six tab pages sit in site/next/ (deployed with the rest of site/), each loading the
    shared shell, while the current site's pages stay at the site root."""
    for page in TABS:
        html = (NEXT / page).read_text(encoding="utf-8")
        for ref in ("tokens.css?v=__BUILD__", "shell.css?v=__BUILD__", "shell.js?v=__BUILD__"):
            assert ref in html, f"next/{page} does not load {ref}"
    for page in CURRENT_PAGES:
        assert (SITE / page).exists(), f"the current site's {page} moved"
    # one upload: both workflows deploy the whole site/ folder, so next/ goes with it
    for wf in ("refresh.yml", "site.yml"):
        text = (ROOT / ".github" / "workflows" / wf).read_text(encoding="utf-8")
        assert re.search(r"upload-pages-artifact@v\d+[\s\S]*?path:\s*site\s*$", text, re.M), f"{wf} no longer uploads site/"


def test_next_pages_noindex_and_unlinked():
    """9.9.1: every /next/ page asks not to be indexed, and no current-site page or script links to it."""
    for page in sorted(NEXT.glob("*.html")):
        assert re.search(r'<meta name="robots" content="noindex">', page.read_text(encoding="utf-8")), f"next/{page.name} lacks noindex"
    for path in [*SITE.glob("*.html"), *SITE.glob("*.js")]:
        # an address to /next/ in an attribute or a string (comments may mention it)
        assert not re.search(r"""["'`][^"'`\s]*\bnext/""", path.read_text(encoding="utf-8")), f"{path.name} links to /next/"

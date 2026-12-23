"""Feature docs stay living documents (the feature-docs standard in openspec/config.yaml and CLAUDE.md).

Every docs/<feature>.md is registered in FEATURE_DOCS with the code files whose changes must update it.
For each doc this test checks:
- the structure: a title, a "## Diagram" section showing images/<feature>/diagram.svg, and a
  "## Keeping This Document Current" section;
- the diagram is generated: tools/<feature>_diagram.py rebuilds exactly the committed SVG (so an edit
  to the generator without a redraw, or a hand edit to the SVG, fails). A generator that draws several
  SVGs also exposes build_all() (path to SVG), and every one is compared;
- every registered code file exists and is named in the doc;
- every repository path and every "Calc N" (Calculations.txt section) the doc or its generator cites exists.

Adding a feature doc means adding it here. Docs drawn before the standard are listed in
tests/baselines/feature_docs.json, which may only shrink.
"""
from __future__ import annotations

import re
import runpy
from pathlib import Path

import pytest

from tests import baselines
from tests.test_calculations_doc import sections

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

FEATURE_DOCS = {
    "next-site.md": {
        "diagram": "tools/next_site_diagram.py",
        "code": ("site/shell.js", "site/timeline.js", "site/charts.js", "site/tokens.css", "site/data.js",
                 "site/week.js", "site/week-game.js", "site/week-util.js", "site/names.js",
                 "site/week-recap.js", "site/week-bracket.js",
                 "site/home.js", "site/home-watch.js", "site/home-text.js", "site/movement.js",
                 "site/season.js", "site/season-tables.js", "site/season-text.js",
                 "site/history.js", "site/history-overview.js", "site/history-records.js", "site/history-text.js",
                 "site/history-trades.js", "site/history-trade.js", "site/history-trades-text.js", "site/trades-scored.js",
                 "site/history-drafts.js", "site/history-draft-charts.js", "site/history-drafts-text.js", "site/drafts-graded.js",
                 "site/list.js", "site/help.js", "site/leaders.js",
                 "site/tree-layout.js", "site/season-detail.css", "site/method.js", "site/method.css",
                 "site/forward.js", "site/404.html", "tests/layout/test_cutover.py"),
    },
    "players-hub.md": {
        "diagram": "tools/players_hub_diagram.py",
        "code": ("src/ffapp/players_hub.py", "site/players.html", "site/players.js", "site/players-awards.js", "site/players-standings.js",
                 "site/players-charts.js", "site/players-positions.js", "site/players-text.js", "site/players.css",
                 "tests/test_players_hub.py", "tests/layout/test_next_players.py", "tests/layout/players_states.py", "tests/layout/textfit.py"),
    },
    "player-profile.md": {
        "diagram": "tools/player_profile_diagram.py",
        "code": ("src/ffapp/player_profile.py", "src/ffapp/player_journey.py", "site/player.html", "site/player.js", "site/player-cards.js", "site/player-log.js",
                 "site/player-journey.js", "site/player-against.js", "site/player-compare.js", "tests/test_player_journey.py", "tests/layout/test_next_player_tabs.py",
                 "tools/player_profile_check.py",
                 "site/player-text.js", "site/player.css", "site/medals.js", "tests/test_player_profile.py", "tests/layout/test_next_player.py",
                 "tests/layout/player_states.py", "tests/layout/test_next_player_links.py"),
    },
    "player-awards.md": {
        "diagram": "tools/player_awards_diagram.py",
        "code": ("src/ffapp/awards.py", "src/ffapp/bios.py", "tools/awards_analysis.py", "tests/test_awards.py", "tests/test_bios.py"),
    },
    "manager-club-page.md": {
        "diagram": "tools/manager_club_page_diagram.py",
        "code": ("site/managers.html", "site/managers.js", "site/managers-wall.js", "site/managers-overview.js", "site/managers-h2h.js",
                 "site/managers-players.js", "site/managers-records.js", "src/ffapp/manager_report.py", "tools/report_card_analysis.py", "tests/layout/test_next_manager_tabs.py",
                 "site/managers-text.js", "site/managers.css", "tests/layout/test_next_managers.py", "tests/layout/managers_states.py",
                 "tests/layout/test_next_manager_links.py", "site/managers-trades.js", "site/managers-drafts.js",
                 "tools/manager_tabs_analysis.py", "tests/layout/test_next_manager_trades.py"),
    },
    "roster-war.md": {
        "diagram": "tools/roster_war_diagram.py",
        "code": ("src/ffapp/roster_war.py", "tools/club_tiers_analysis.py", "tests/test_roster_war.py"),
    },
    "leaders.md": {
        "diagram": "tools/leaders_diagram.py",
        "code": ("src/ffapp/leaders.py", "site/leaders.js", "site/leaders.css", "tests/test_leaders.py", "tests/layout/test_next_leaders.py"),
    },
    "recap.md": {
        "diagram": "tools/recap_diagram.py",
        "code": ("src/ffapp/recap.py", "site/recap-text.js"),
    },
    "layout-check.md": {
        "diagram": "tools/layout_check_diagram.py",
        "code": ("tests/layout/conftest.py", "tests/layout/snapshot.py", "src/ffapp/layout_snapshot.py", "src/ffapp/clock.py",
                 "tools/layout_run.py", "tests/test_layout_snapshots.py", ".github/workflows/site.yml"),
    },
    "refresh-modes.md": {
        "diagram": "tools/refresh_modes_diagram.py",
        "code": ("relay/worker.js", ".github/workflows/hot.yml", ".github/workflows/refresh.yml", "site/updates.js"),
    },
    "simulation.md": {
        "diagram": "tools/simulation_diagram.py",
        "code": ("src/ffapp/simulate.py", "src/ffapp/odds.py", "src/ffapp/forecast.py", "src/ffapp/games.py", "src/ffapp/live.py", "site/updates.js",
                 "site/calibration.html", "site/calibration.js"),
    },
    "requirements.md": {
        "diagram": "tools/requirements_diagram.py",
        "code": ("openspec/specs/", "openspec/glossary.md", "openspec/inspection-checklist.md", "tools/requirements_model.py"),
    },
    "league-records.md": {
        "diagram": "tools/league_records_diagram.py",
        "code": ("src/ffapp/league_records.py", "site/history-records.js"),
    },
    "strength-of-schedule.md": {
        "diagram": "tools/strength_of_schedule_diagram.py",
        "code": ("src/ffapp/schedule_strength.py", "site/schedule.html", "site/schedule.js"),
    },
    "pick-values.md": {
        "diagram": "tools/pick_values_diagram.py",
        "code": ("src/ffapp/pick_values.py", "src/ffapp/mizelle.py", "site/pick-values.html", "site/pick-values.js"),
    },
    "trades.md": {
        "diagram": "tools/trades_diagram.py",
        "code": ("src/ffapp/trades.py", "site/history-trades.js", "site/history-trade.js",
                 "site/tree-layout.js", "tests/js/tree_layout.test.mjs", "tests/test_tree_layout.py"),
    },
    "preseason.md": {
        "diagram": "tools/preseason_diagram.py",
        "code": ("src/ffapp/preseason.py", "site/preseason.html", "site/preseason.js"),
    },
    "draft.md": {
        "diagram": "tools/draft_diagram.py",
        "code": ("src/ffapp/draft.py", "src/ffapp/injury_reports.py", "site/history-drafts.js", "site/history-draft-charts.js"),
    },
    "games-page-states.md": {
        "diagram": None,  # drawn by hand before the standard (baseline)
        "code": ("src/ffapp/card_states.py", "src/ffapp/games_export.py", "site/week-game.js"),
    },
}

PATH_ROOTS = ("src/", "site/", "tests/", "tools/", "relay/", ".github/", "docs/", "config/")
PATH_RE = re.compile(r"`([\w./-]+\.(?:py|mjs|js|yml|yaml|md|txt|toml|html|css|svg))`")
CALC_RE = re.compile(r"\bCalc ((?:\d+)(?:,\s*\d+)*)")


def doc_text(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def test_every_doc_is_registered():
    on_disk = {p.name for p in DOCS.glob("*.md")}
    assert on_disk == set(FEATURE_DOCS), (
        f"unregistered docs: {sorted(on_disk - set(FEATURE_DOCS))}; registered but missing: {sorted(set(FEATURE_DOCS) - on_disk)}")


@pytest.mark.parametrize("name", sorted(FEATURE_DOCS))
def test_doc_structure(name):
    text = doc_text(name)
    assert re.match(r"# \S", text), f"{name}: starts with a title"
    assert re.search(r"^## Diagram$", text, re.M), f"{name}: has a '## Diagram' section"
    image = re.search(r"\((images/[\w-]+/diagram\.svg)\)", text)
    assert image, f"{name}: shows its diagram (images/<feature>/diagram.svg)"
    assert (DOCS / image.group(1)).exists(), f"{name}: {image.group(1)} exists"
    assert re.search(r"^## Keeping This Document Current$", text, re.M), f"{name}: has a '## Keeping This Document Current' section"


@pytest.mark.parametrize("name", sorted(FEATURE_DOCS))
def test_registered_code_exists_and_is_named(name):
    text = doc_text(name)
    for path in FEATURE_DOCS[name]["code"]:
        assert (ROOT / path).exists(), f"{name}: registered code {path} does not exist"
        assert path in text, f"{name}: does not name {path}, a file whose changes must update it"


def test_diagrams_are_generated_and_current():
    gaps = set()
    for name, entry in sorted(FEATURE_DOCS.items()):
        generator = entry["diagram"]
        if generator is None:
            gaps.add(f"{name}: diagram not generated by a tools/<feature>_diagram.py script")
            continue
        module = runpy.run_path(str(ROOT / generator))
        out = Path(module["OUT"])
        committed = out.read_text(encoding="utf-8").replace("\r\n", "\n")
        assert module["build"]().replace("\r\n", "\n") == committed, (
            f"{out.relative_to(ROOT)} is out of date: run python -X utf8 {generator}")
        for path, svg in module.get("build_all", dict)().items():
            path = Path(path)
            assert path.exists() and path.read_text(encoding="utf-8").replace("\r\n", "\n") == svg.replace("\r\n", "\n"), (
                f"{path.relative_to(ROOT)} is out of date: run python -X utf8 {generator}")
        assert f"python -X utf8 {generator}" in doc_text(name), f"{name}: gives the redraw command for {generator}"
    assert not baselines.compare("feature_docs", gaps, "feature-doc gap")


@pytest.mark.parametrize("name", sorted(FEATURE_DOCS))
def test_cited_paths_and_calculations_exist(name):
    texts = [doc_text(name)]
    if FEATURE_DOCS[name]["diagram"]:
        texts.append((ROOT / FEATURE_DOCS[name]["diagram"]).read_text(encoding="utf-8"))
    numbers = {int(title.split(".")[0]) for title in sections()}
    for text in texts:
        for path in PATH_RE.findall(text):
            if path.startswith(PATH_ROOTS) and not path.startswith("site/data/"):
                assert (ROOT / path).exists(), f"{name}: cites {path}, which does not exist"
        for group in CALC_RE.findall(text):
            for n in re.findall(r"\d+", group):
                assert int(n) in numbers, f"{name}: cites Calc {n}, which is not a Calculations.txt section"

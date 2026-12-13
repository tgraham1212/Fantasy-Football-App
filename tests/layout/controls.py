"""The layout check's registry: every control on the site, the view it lives in, the states the
check drives it through, and what each control is designed to change.

Every new button, toggle, selector, expander or link on the site must be listed here
(test_every_control_is_listed fails otherwise). A control's declared effect:

- ``regions``: elements inside these may change in any way (a page's content when a tab switches);
- ``grow``: these may change height only (a card whose Full Lineup opens);
- ``below``: anything whose top is at or under the bottom of this element (``"self"`` = the
  control) may move down or up (content pushed by an expander).

Everything else, the control itself included, must keep its position and size, and no state
may make the page scroll sideways.
"""

from __future__ import annotations

import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Callable

LEAGUE = "dynasty"
SITE_DATA = Path(__file__).resolve().parents[2] / "site" / "data"  # what the layout check serves
FINAL_WEEK = 10  # a finished week: cards have the Model | Actual toggle


def _first_game_key(week: int) -> str:
    """The key of a game in the league's week file (the Week page's ?game= address)."""
    try:
        payload = json.loads((SITE_DATA / LEAGUE / "games" / f"week_{week:02d}.json").read_text(encoding="utf-8"))
        return payload["games"][0]["key"]
    except (OSError, KeyError, IndexError, ValueError):
        return "1-2"


NEXT_GAME = _first_game_key(FINAL_WEEK)

# Elements whose boxes are compared before and after every state.
LANDMARKS = (
    "header.top > *", "#refresh-btn", "#theme-toggle", "#subtabs", "#subtabs button",
    "main section.card", ".card-head", "#games-controls > *", ".game-card", ".game-card .view-toggle",
    ".war-table", "#war-controls", "#war-dialog", "#war-dialog .dialog-head", "#war-dialog-close",
    "#outcome-switcher", "footer", "#positions-controls", ".pos-card",
    "#mgr-picker", ".mgr-bar", ".mgr-season", ".mgr-cardtabs", ".mgr-card",
    "#lg-tabs", "#lg-views", "#lg-dialog", "#lg-dialog .dialog-head", "#lg-dialog-close", "#sos-controls",
    "#dr-controls", "#ps-controls",
    # the redesign at /next/ (docs/next-site.md)
    ".site-header > *", ".timeline-row", ".stepper", ".tab-bar", "main.main",
)
# Elements that must stay inside the screen horizontally.
INSIDE = ("header.top > *", "#refresh-note", "#version-note", "#subtabs", ".site-header > *", ".stepper", ".tab-bar", ".timeline-row")
# What the coverage test treats as a control.
CONTROL_QUERY = "button, select, summary, a[href], [tabindex]:not([tabindex='-1'])"


@dataclass(frozen=True)
class View:
    name: str
    path: str
    setup: Callable | None = None  # extra steps after the page loads


def _method_ready(page):
    page.wait_for_selector("body[data-method-ready]", state="attached")


def _war_all(page):
    page.select_option("#war-season", "all")
    page.wait_for_timeout(400)


def _war_dialog(page):
    page.click("button.expand")
    page.wait_for_timeout(300)


def _games_final(page):
    page.wait_for_selector(".view-toggle")


def _games_states(page):
    """The fixture week with one card per state (tests/layout/game_states.py)."""
    from tests.layout.game_states import open_states
    open_states(page)


PAST_SEASON = "2024"
RETIRED = "TateFM"  # a dynasty manager who left after 2023, by Sleeper account name: an address from before the Manager directory still opens him


def shown_name(account: str, league: str = "dynasty") -> str:
    """The name the site shows for a Sleeper account (manager-history 4.5.13): the Manager directory's name,
    found through the account name the Manager file keeps beside it."""
    managers = json.loads((Path(__file__).resolve().parents[2] / "site" / "data" / league / "managers.json").read_text(encoding="utf-8"))["managers"]
    return next(m["name"] for m in managers if m.get("sleeper_name") == account)


def account_id(account: str, league: str = "dynasty") -> str:
    """The Sleeper user id of an account name."""
    managers = json.loads((Path(__file__).resolve().parents[2] / "site" / "data" / league / "managers.json").read_text(encoding="utf-8"))["managers"]
    return next(m["user_id"] for m in managers if m.get("sleeper_name") == account)
CLUB_MANAGER = "780972667925991424"    # the club page of the layout check: a dynasty Manager with titles, a rival, IR and taxi slots
RETIRED_ID = "740044489435017216"  # TateFM's Sleeper id: a former Manager (the Record Book's Manager filter; the grey club page)
NO_TRADES_ID = "698579722984046592"  # a former dynasty Manager who made no trade: the Trades tab's tiles and one line
TRADE = "878107333237170176"           # Trades tab: the Sep 21, 2022 dynasty trade (the longest tree)
TRADE_UID = "785995674914312192"       # alwaysflexin, whose side of it has the tree
REDRAFT_TRADE = "891498445729611776"   # a redraft trade: the panel has no Tree view
NEXT_TRADE = "896122270311948288"      # /next/ trade page: week 10, 2022, Gixxersean1 and corygraham12 (a four-trade tree)


def _moves_card(page):
    """On a phone only one card shows: open the Moves card (desktop shows all four anyway)."""
    page.locator("[data-card-tab='moves']").first.evaluate("e => e.click()")
    page.wait_for_timeout(200)


def _league_dialog(page):
    page.locator("#lg-weekly [data-record='weekly:blowout']").first.evaluate("e => e.click()")
    page.wait_for_timeout(400)


def _positions_past(page):
    page.select_option("#positions-season", PAST_SEASON)
    page.wait_for_timeout(500)


def _next_sheet(page):
    """The redesign's season sheet, opened from the week stepper (phones only: on wider screens the
    chip row shows and the stepper is hidden)."""
    if page.locator("#step-open").is_visible():
        page.click("#step-open")
        page.wait_for_timeout(300)


def _home(state):
    """Home in one of its states (home-page 2.14; tests/layout/home_states.py)."""
    def setup(page):
        from tests.layout.home_states import install_home  # imports this module, so loaded late
        install_home(page, state)
    return setup


PROFILE_PLAYER = "9221"     # Jahmyr Gibbs: on a dynasty roster since 2023, with honours and four seasons
PROFILE_DEFENCE = "MIN"
PROFILE_VERSUS = "7594"     # Chuba Hubbard: a second running back for the Compare view


def _player(state="now", ready=None):
    def setup(page):
        from tests.layout.player_states import install_player  # imports this module, so loaded late
        install_player(page, state, ready=ready)
    return setup


def _managers(state="now", ready=None):
    """The Managers tab in one of its states (manager-club-page 4.16; tests/layout/managers_states.py)."""
    def setup(page):
        from tests.layout.managers_states import install_managers  # imports this module, so loaded late
        install_managers(page, state, ready=ready)
    return setup


def _players(state="now"):
    """Players in one of its states (players-page 3.8; tests/layout/players_states.py)."""
    def setup(page):
        from tests.layout.players_states import install_players  # imports this module, so loaded late
        install_players(page, state)
    return setup


def _season(state):
    """Season in one of its states (season-page 1.6; tests/layout/season_states.py)."""
    def setup(page):
        from tests.layout.season_states import install_season  # imports this module, so loaded late
        install_season(page, state)
    return setup


VIEWS = {
    "predictions": View("predictions", f"index.html#{LEAGUE}"),
    "games": View("games", f"index.html#{LEAGUE}/games"),
    "games-final": View("games-final", f"index.html#{LEAGUE}/games/{FINAL_WEEK}", _games_final),
    "games-states": View("games-states", f"index.html#{LEAGUE}/games", _games_states),
    "positions": View("positions", f"index.html#{LEAGUE}/positions"),
    "positions-past": View("positions-past", f"index.html#{LEAGUE}/positions", _positions_past),
    "war": View("war", f"index.html#{LEAGUE}/war"),
    "war-all": View("war-all", f"index.html#{LEAGUE}/war", _war_all),
    "war-dialog": View("war-dialog", f"index.html#{LEAGUE}/war", _war_dialog),
    "calibration": View("calibration", "calibration.html"),
    "pick-values": View("pick-values", "pick-values.html"),
    "managers": View("managers", f"index.html#{LEAGUE}/managers"),
    "managers-retired": View("managers-retired", f"index.html#{LEAGUE}/managers/{RETIRED}"),
    "managers-redraft": View("managers-redraft", "index.html#redraft/managers"),
    "managers-moves": View("managers-moves", f"index.html#{LEAGUE}/managers", _moves_card),
    "league": View("league", f"index.html#{LEAGUE}/league/records"),
    "league-players": View("league-players", f"index.html#{LEAGUE}/league/records/players"),
    "league-dialog": View("league-dialog", f"index.html#{LEAGUE}/league/records", _league_dialog),
    "league-schedule": View("league-schedule", f"index.html#{LEAGUE}/league/schedule"),
    "league-swap": View("league-swap", f"index.html#{LEAGUE}/league/schedule/swap"),
    "league-draft": View("league-draft", f"index.html#{LEAGUE}/league/draft"),
    "league-draft-table": View("league-draft-table", f"index.html#{LEAGUE}/league/draft/table"),
    "league-preseason": View("league-preseason", f"index.html#{LEAGUE}/league/preseason"),
    "league-preseason-redraft": View("league-preseason-redraft", "index.html#redraft/league/preseason"),
    "league-trades": View("league-trades", f"index.html#{LEAGUE}/league/trades/history"),
    "league-trades-panel": View("league-trades-panel", f"index.html#{LEAGUE}/league/trades/{TRADE}"),
    "league-trades-tree": View("league-trades-tree", f"index.html#{LEAGUE}/league/trades/{TRADE}/tree/{TRADE_UID}"),
    "league-trades-rankings": View("league-trades-rankings", f"index.html#{LEAGUE}/league/trades"),
    "league-trades-redraft": View("league-trades-redraft", f"index.html#redraft/league/trades/history/{REDRAFT_TRADE}"),
    # the redesign at /next/ (next-site 9.9): six tab pages, the Week stepper's season sheet
    "next-home": View("next-home", f"next/index.html?league={LEAGUE}"),
    "next-week": View("next-week", f"next/week.html?league={LEAGUE}"),
    "next-season": View("next-season", f"next/season.html?league={LEAGUE}"),
    # Managers (manager-club-page 4.16): the wall, a club page's two tabs, a former Manager, an unknown Manager
    "next-managers": View("next-managers", f"next/managers.html?league={LEAGUE}", _managers()),
    "next-manager": View("next-manager", f"next/managers.html?league={LEAGUE}&manager={CLUB_MANAGER}", _managers()),
    "next-manager-h2h": View("next-manager-h2h", f"next/managers.html?league={LEAGUE}&manager={CLUB_MANAGER}&tab=h2h", _managers()),
    "next-manager-players": View("next-manager-players", f"next/managers.html?league={LEAGUE}&manager={CLUB_MANAGER}&tab=players", _managers()),
    "next-manager-records": View("next-manager-records", f"next/managers.html?league={LEAGUE}&manager={CLUB_MANAGER}&tab=records", _managers()),
    "next-manager-trades": View("next-manager-trades", f"next/managers.html?league={LEAGUE}&manager={CLUB_MANAGER}&tab=trades", _managers()),
    "next-manager-drafts": View("next-manager-drafts", f"next/managers.html?league={LEAGUE}&manager={CLUB_MANAGER}&tab=drafts", _managers()),
    "next-manager-former-trades": View("next-manager-former-trades", f"next/managers.html?league={LEAGUE}&manager={RETIRED_ID}&tab=trades", _managers()),
    "next-manager-former-drafts": View("next-manager-former-drafts", f"next/managers.html?league={LEAGUE}&manager={RETIRED_ID}&tab=drafts", _managers()),
    "next-manager-no-trades": View("next-manager-no-trades", f"next/managers.html?league={LEAGUE}&manager={NO_TRADES_ID}&tab=trades", _managers()),
    "next-manager-former-players": View("next-manager-former-players", f"next/managers.html?league={LEAGUE}&manager={RETIRED_ID}&tab=players", _managers()),
    "next-manager-former-records": View("next-manager-former-records", f"next/managers.html?league={LEAGUE}&manager={RETIRED_ID}&tab=records", _managers()),
    "next-manager-former": View("next-manager-former", f"next/managers.html?league={LEAGUE}&manager={RETIRED_ID}", _managers()),
    "next-manager-unknown": View("next-manager-unknown", f"next/managers.html?league={LEAGUE}&manager=nobody", _managers(ready="body[data-managers-ready='unknown']")),
    # Players (players-page 3.8): the hub, Positions, an earlier final season, redraft, a league with no hub files
    "next-players": View("next-players", f"next/players.html?league={LEAGUE}", _players()),
    "next-players-positions": View("next-players-positions", f"next/players.html?league={LEAGUE}&tab=positions", _players()),
    "next-players-earlier": View("next-players-earlier", f"next/players.html?league={LEAGUE}&season=2022&tab=standings", _players()),
    "next-players-redraft": View("next-players-redraft", "next/players.html?league=redraft&tab=charts", _players()),
    "next-players-nodata": View("next-players-nodata", f"next/players.html?league={LEAGUE}", _players("nodata")),
    # the Player profile (player-profile 3.9): a running back, his Game Log, a defence, and an address with no Player
    "next-player": View("next-player", f"next/player.html?league={LEAGUE}&id={PROFILE_PLAYER}", _player()),
    "next-player-log": View("next-player-log", f"next/player.html?league={LEAGUE}&id={PROFILE_PLAYER}&tab=log", _player()),
    "next-player-defence": View("next-player-defence", f"next/player.html?league={LEAGUE}&id={PROFILE_DEFENCE}", _player()),
    "next-player-journey": View("next-player-journey", f"next/player.html?league={LEAGUE}&id={PROFILE_PLAYER}&tab=journey", _player()),
    "next-player-against": View("next-player-against", f"next/player.html?league={LEAGUE}&id={PROFILE_PLAYER}&tab=against", _player()),
    "next-player-compare": View("next-player-compare", f"next/player.html?league={LEAGUE}&id={PROFILE_PLAYER}&tab=compare&vs={PROFILE_VERSUS},", _player(ready="body[data-compare-ready='true']")),
    "next-player-unknown": View("next-player-unknown", f"next/player.html?league={LEAGUE}&id=nobody", _player(ready="body[data-player-ready='unknown']")),
    "next-history": View("next-history", "next/history.html?league=redraft"),
    "next-week-sheet": View("next-week-sheet", f"next/week.html?league={LEAGUE}", _next_sheet),
    # the Week page with one game open (week-page 2.12.2): the game's own page below 1000 px
    "next-week-game": View("next-week-game", f"next/week.html?league={LEAGUE}&week={FINAL_WEEK}&game={NEXT_GAME}"),
    # a finished week: the recap above the games (week-page 2.12.7); a playoff week: the bracket (2.12.6.1)
    "next-week-final": View("next-week-final", f"next/week.html?league={LEAGUE}&week={FINAL_WEEK}"),
    "next-week-playoffs": View("next-week-playoffs", f"next/week.html?league={LEAGUE}&week=15"),
    # Home in each of its states (home-page 2.14.1, 2.14.7 to 2.14.9)
    "next-home-board": View("next-home-board", f"next/index.html?league={LEAGUE}", _home("board")),
    "next-home-ahead": View("next-home-ahead", f"next/index.html?league={LEAGUE}", _home("ahead")),
    "next-home-preseason": View("next-home-preseason", f"next/index.html?league={LEAGUE}", _home("preseason")),
    "next-home-playoffs": View("next-home-playoffs", f"next/index.html?league={LEAGUE}", _home("playoffs")),
    "next-home-offseason": View("next-home-offseason", f"next/index.html?league={LEAGUE}", _home("offseason")),
    # Season's states (season-page 1.6): preseason, playoffs (bracket band), a past season (summary and bracket)
    "next-season-preseason": View("next-season-preseason", f"next/season.html?league={LEAGUE}", _season("preseason")),
    "next-season-playoffs": View("next-season-playoffs", f"next/season.html?league={LEAGUE}", _season("playoffs")),
    "next-season-past": View("next-season-past", f"next/season.html?league={LEAGUE}&season=2024"),
    # History (history-page 4.14): Overview, the Record Book (teams and Players)
    "next-history-dynasty": View("next-history-dynasty", f"next/history.html?league={LEAGUE}"),
    "next-history-records": View("next-history-records", f"next/history.html?league={LEAGUE}&tab=records"),
    "next-history-players": View("next-history-players", f"next/history.html?league={LEAGUE}&tab=records&kind=players&mgr={RETIRED_ID}"),
    # History's Trades tab (history-page 4.14.9): the tab, redraft, one trade, the longest tree, How Trades Are Scored
    "next-history-trades": View("next-history-trades", f"next/history.html?league={LEAGUE}&tab=trades"),
    "next-history-trades-redraft": View("next-history-trades-redraft", "next/history.html?league=redraft&tab=trades"),
    "next-history-trade": View("next-history-trade", f"next/history.html?league={LEAGUE}&tab=trades&trade={NEXT_TRADE}"),
    "next-history-tree": View("next-history-tree", f"next/history.html?league={LEAGUE}&tab=trades&trade={TRADE}&view=tree&side={TRADE_UID}"),
    "next-trades-scored": View("next-trades-scored", f"next/trades-scored.html?league={LEAGUE}"),
    # History's Drafts tab (history-page 4.14.10): this season's rookie draft, redraft, an earlier rookie draft with
    # picks selected, the Table, How Drafts Are Graded
    "next-history-drafts": View("next-history-drafts", f"next/history.html?league={LEAGUE}&tab=drafts"),
    "next-history-drafts-redraft": View("next-history-drafts-redraft", "next/history.html?league=redraft&tab=drafts"),
    "next-history-drafts-earlier": View("next-history-drafts-earlier", f"next/history.html?league={LEAGUE}&tab=drafts&draft=2023&picks=1.01,2.11"),
    "next-history-drafts-table": View("next-history-drafts-table", f"next/history.html?league={LEAGUE}&tab=drafts&draft=2023&dview=table"),
    "next-drafts-graded": View("next-drafts-graded", f"next/drafts-graded.html?league={LEAGUE}"),
    # Season's detail pages (season-page 1.6.4.1, 1.6.7.1)
    "next-schedule": View("next-schedule", f"next/schedule.html?league={LEAGUE}"),
    "next-schedule-swap": View("next-schedule-swap", f"next/schedule.html?league={LEAGUE}&view=swap"),
    "next-preseason": View("next-preseason", f"next/preseason.html?league={LEAGUE}&season=2025"),
    "next-preseason-current": View("next-preseason-current", f"next/preseason.html?league={LEAGUE}"),
    "next-preseason-redraft": View("next-preseason-redraft", "next/preseason.html?league=redraft&season=2025"),
    # The method pages (odds-calibration 7.9.3, pick-values-page 8.3.6)
    "next-calibration": View("next-calibration", f"next/calibration.html?league={LEAGUE}", _method_ready),
    "next-pick-values": View("next-pick-values", f"next/pick-values.html?league={LEAGUE}", _method_ready),
}
NEXT_VIEWS = ("next-home", "next-week", "next-season", "next-managers", "next-players", "next-history", "next-week-sheet", "next-week-game",
              "next-week-final", "next-week-playoffs", "next-home-board", "next-home-ahead", "next-home-preseason", "next-home-playoffs",
              "next-home-offseason", "next-season-preseason", "next-season-playoffs", "next-season-past",
              "next-history-dynasty", "next-history-records", "next-history-players",
              "next-history-trades", "next-history-trades-redraft", "next-history-trade", "next-history-tree", "next-trades-scored",
              "next-history-drafts", "next-history-drafts-redraft", "next-history-drafts-earlier", "next-history-drafts-table", "next-drafts-graded",
              "next-schedule", "next-schedule-swap", "next-preseason", "next-preseason-current", "next-preseason-redraft",
              "next-calibration", "next-pick-values",
              "next-players-positions", "next-players-earlier", "next-players-redraft", "next-players-nodata",
              "next-player", "next-player-log", "next-player-defence", "next-player-unknown",
              "next-player-journey", "next-player-against", "next-player-compare",
              "next-manager", "next-manager-h2h", "next-manager-former", "next-manager-unknown",
              "next-manager-players", "next-manager-records", "next-manager-former-players", "next-manager-former-records",
              "next-manager-trades", "next-manager-drafts", "next-manager-former-trades", "next-manager-former-drafts", "next-manager-no-trades")


def _bench_group(page, relay, ctx):
    """Fold or unfold the first bench group of the open game (week-page 2.12.2.2)."""
    page.click("details.b-group summary")
    page.wait_for_timeout(250)


def _sheet_act(action: str):
    """Open or close the redesign's season sheet where the stepper shows (below 700 px)."""
    def act(page, relay, ctx):
        if not page.locator("#step-open").is_visible():
            return
        page.click("#step-open" if action == "open" else "#sheet-close")
        page.wait_for_timeout(300)
    return act


@dataclass(frozen=True)
class State:
    name: str
    act: Callable  # act(page, relay, ctx)


@dataclass(frozen=True)
class Control:
    name: str
    view: str
    selector: str
    states: tuple[State, ...] = ()
    regions: tuple[str, ...] = ()
    grow: tuple[str, ...] = ()
    below: str | None = None
    self_moves: bool = False  # the control itself is replaced or hidden by its own action


# -- actions -------------------------------------------------------------------------------------

def click(selector: str, wait: int = 400):
    """A script click: unlike a pointer click it does not scroll the control into view, so the
    page and any scrolling table stay where the visitor had them."""
    def act(page, relay, ctx):
        page.locator(selector).first.evaluate("e => e.click()")
        page.wait_for_timeout(wait)
    return act


def focus_first(selector: str):
    """Keyboard focus without scrolling (SVG dots have no click() method; focus shows the popup)."""
    def act(page, relay, ctx):
        page.locator(selector).first.evaluate("e => e.focus({ preventScroll: true })")
        page.wait_for_timeout(200)
    return act


def on_strip(act):
    """A leaders strip action (next-site 9.9.12), done only where the strip is drawn (1000 px and wider)."""
    def wrapped(page, relay, ctx):
        if page.locator(".ld-strip").count():
            act(page, relay, ctx)
    return wrapped


def blur_active(page, relay, ctx):
    page.evaluate("document.activeElement && document.activeElement.blur()")
    page.wait_for_timeout(200)


def select_first_other(selector: str):
    def act(page, relay, ctx):
        values = page.eval_on_selector(selector, "s => [...s.options].map(o => o.value).filter(v => v !== s.value)")
        page.select_option(selector, values[0])
        page.wait_for_timeout(500)
    return act


def select_value(selector: str, value: str):
    """Choose an option by script, as a visitor's change would (like ``click``: no actionability
    wait, which timed out on the CI runner's WebKit while the select was on screen)."""
    def act(page, relay, ctx):
        page.locator(selector).first.evaluate("(s, v) => { s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); }", value)
        page.wait_for_timeout(500)
    return act


def refresh_answer(code, body=None):
    def act(page, relay, ctx):
        relay.refresh = "abort" if code == "abort" else (code, body or {})
        page.locator("#refresh-btn").evaluate("e => e.click()")
        page.wait_for_timeout(500)
    return act


def relay_status(status):
    """The relay reports this /status (held after a press, a refresh running, games live)."""
    def act(page, relay, ctx):
        relay.status = status
        page.reload()
        page.wait_for_load_state("networkidle")
        ctx["setup"](page)
        page.wait_for_timeout(400)
    return act


relay_held = relay_status({"available": False, "minutes": 3, "reason": "cooldown", "mode": "quiet"})


def live_bundle(site_data: Path, league: str, week: int, label: str, generated_at: str = "2099-01-01T00:00:00+00:00") -> dict:
    """A live bundle as the hot run builds it, from the deployed files, with week ``week``'s label in
    the games index changed to ``label`` so a test can see which copy the page shows."""
    games_index = json.loads((site_data / league / "games" / "index.json").read_text(encoding="utf-8"))
    for entry in games_index["weeks"]:
        if entry["week"] == week:
            entry["label"] = label
    week_file = f"{league}/games/week_{week:02d}.json"
    return {
        "generated_at": generated_at,
        "games": {"2099-01-KC@BUF": "in_progress"},
        "files": {
            f"{league}.json": json.loads((site_data / f"{league}.json").read_text(encoding="utf-8")),
            f"{league}/games/index.json": games_index,
            week_file: json.loads((site_data / week_file).read_text(encoding="utf-8")),
        },
    }


def new_bundle(page, relay, ctx):
    """The hot run writes a newer live bundle: the page swaps it in place."""
    relay.live = live_bundle(SITE_DATA, LEAGUE, FINAL_WEEK, "Week 10 (live)")
    _trigger_check(page)


def _trigger_check(page):
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_timeout(800)


def new_data(page, relay, ctx):
    """A newer data/index.json is deployed: the page swaps it in place."""
    def handle(route):
        body = json.loads(route.fetch().text())
        body["last_refresh"] = "2099-01-01T00:00:00+00:00"
        route.fulfill(status=200, json=body)
    page.route("**/data/index.json", handle)
    _trigger_check(page)


def new_version(page, relay, ctx):
    """New site code is deployed: the page pins the new version note."""
    page.route("**/version.json", lambda route: route.fulfill(status=200, json={"code": "0000000000"}))
    _trigger_check(page)


# failures first: a started refresh disables the button for the cooldown
REFRESH_STATES = (
    State("failed", refresh_answer(500)),
    State("unreachable", refresh_answer("abort")),
    State("started", refresh_answer(202, {"started": True, "minutes": 5, "mode": "quiet"})),
)
UPDATE_STATES = (State("new data", new_data), State("new bundle", new_bundle), State("new version", new_version))
HELD_STATES = (
    State("held", relay_held),
    State("running", relay_status({"available": False, "minutes": 1, "reason": "running", "mode": "quiet"})),
    State("live", relay_status({"available": False, "minutes": 0, "reason": "live", "mode": "live"})),
)


# -- the registry ------------------------------------------------------------------------------------

CONTROLS: tuple[Control, ...] = (
    # header, on every page
    Control("refresh", "predictions", "#refresh-btn", REFRESH_STATES),
    Control("refresh held", "predictions", "#refresh-btn", HELD_STATES),
    Control("refresh (calibration)", "calibration", "#refresh-btn", REFRESH_STATES),
    Control("theme", "predictions", "#theme-toggle", (State("toggled", click("#theme-toggle")), State("back", click("#theme-toggle")))),
    Control("theme (calibration)", "calibration", "#theme-toggle", (State("toggled", click("#theme-toggle")),)),
    Control("refresh (pick values)", "pick-values", "#refresh-btn", REFRESH_STATES),
    Control("theme (pick values)", "pick-values", "#theme-toggle", (State("toggled", click("#theme-toggle")),)),
    Control("odds link (pick values)", "pick-values", ".pages a.nav-link"),
    Control("footer links (pick values)", "pick-values", "footer a, #pv-method a"),
    Control("update check (pick values)", "pick-values", "body", UPDATE_STATES, regions=("#version-note",)),
    Control("league switcher", "predictions", "#league-switcher button",
            (State("other league", click("#league-switcher button[aria-pressed='false']", 900)),),
            regions=("#page-predictions", "#page-games", "#page-positions", "#page-managers", "#page-war"), below="#subtabs"),
    Control("odds link", "calibration", ".pages a.nav-link"),
    Control("footer link", "predictions", "footer a"),
    Control("footer link (calibration)", "calibration", "footer a"),
    # on a phone the sub-tab strip scrolls to keep the picked tab in view, so the tabs move inside it
    Control("sub-tabs", "predictions", "#subtabs button",
            (State("games", click("#subtabs [data-page='games']", 900)), State("positions", click("#subtabs [data-page='positions']", 900)),
             State("managers", click("#subtabs [data-page='managers']", 900)),
             State("war", click("#subtabs [data-page='war']", 900)), State("league", click("#subtabs [data-page='league']", 900)),
             State("predictions", click("#subtabs [data-page='predictions']", 900))),
            regions=("#page-predictions", "#page-games", "#page-positions", "#page-managers", "#page-war", "#page-league", "#subtabs"), below="self", self_moves=True),
    Control("update check", "predictions", "body", UPDATE_STATES, regions=("#version-note",)),
    Control("update check (games)", "games-final", "body", UPDATE_STATES, regions=("#version-note",)),
    Control("update check (calibration)", "calibration", "body", UPDATE_STATES, regions=("#version-note",)),
    Control("version note", "predictions", "#version-note button"),
    # scrolling table boxes are focusable so keyboard users can scroll them (no states of their own)
    Control("table scroll region", "predictions", ".table-wrap[tabindex], .war-scroll[tabindex]"),

    # Predictions page
    Control("odds sort", "predictions", "#odds-table thead button.sort",
            (State("sorted", click("#odds-table thead button.sort >> nth=2")), State("flipped", click("#odds-table thead button.sort >> nth=2")))),
    Control("odds row", "predictions", "#odds-body tr",
            (State("highlight", click("#odds-body tr >> nth=0")), State("clear", click("#odds-body tr >> nth=0"))),
            grow=("main section.card",), below="#chart-note"),
    Control("chart metric", "predictions", "#metric-switcher button",
            (State("other metric", click("#metric-switcher button[aria-pressed='false']")),),
            grow=("main section.card",), below="#metric-switcher"),
    Control("rating metric", "predictions", "#rating-metric button",
            (State("other metric", click("#rating-metric button[aria-pressed='false']")),),
            grow=("main section.card",), below="#rating-card .card-head"),
    # the range buttons sit below the rating chart; picking a range redraws the chart above them
    Control("rating range", "predictions", "#rating-range button",
            (State("other range", click("#rating-range button[aria-pressed='false']")),),
            grow=("main section.card",), below="#rating-range"),

    # Games page
    Control("week arrows", "games", "#games-prev, #games-next",
            (State("previous", click("#games-prev", 700)), State("next", click("#games-next", 700))),
            regions=("#games-content",), grow=("main section.card",), below="#games-note"),
    Control("week select", "games", "#games-week", (State("other week", select_first_other("#games-week")),),
            regions=("#games-content",), grow=("main section.card",), below="#games-note"),
    # the Full Lineup control exists only in states with key players: checked on the fixture week, which always has them
    Control("full lineup", "games-states", "details.lineup summary",
            (State("open", click("details.lineup summary")), State("close", click("details.lineup summary"))),
            grow=(".game-card",), below="self"),
    Control("lineup view", "games-final", ".view-toggle button",
            (State("model", click(".game-card[data-card='0'] .view-toggle button[data-view='model']")),
             State("actual", click(".game-card[data-card='0'] .view-toggle button[data-view='actual']"))),
            grow=(".game-card",), below=".game-card[data-card='0'] .view-toggle", self_moves=False),
    Control("full lineup (final)", "games-final", "details.lineup summary",
            (State("open", click("details.lineup summary")),), grow=(".game-card",), below="self"),

    # Positions page
    Control("positions season", "positions", "#positions-season", (State("other season", select_first_other("#positions-season")),),
            regions=("#positions-content", "#positions-note"), grow=("main section.card",), below="#positions-controls"),
    Control("position dot", "positions", ".pos-dot",
            (State("focused", focus_first(".pos-card[data-pos='RB'] .pos-dot")), State("blurred", blur_active),
             State("injured", focus_first(".pos-dot[data-status]")), State("taxi", focus_first(".pos-dot[data-taxi]"))),
            # a focused dot draws a thicker outline (its designed focus state); Firefox counts it in the box
            regions=(".pos-pop",), self_moves=True),
    Control("position dot (past)", "positions-past", ".pos-dot",
            (State("focused", focus_first(".pos-card[data-pos='QB'] .pos-dot")),), regions=(".pos-pop",), self_moves=True),

    # Player WAR page
    Control("war season", "war", "#war-season", (State("other season", select_first_other("#war-season")),),
            regions=("#war-content", "#war-note", "#war-controls"), grow=("main section.card",), below="#war-controls"),
    Control("war mode", "war-all", "#war-mode button",
            (State("careers", click("#war-mode button[aria-pressed='false']", 600)),),
            regions=("#war-content", "#war-note"), grow=("main section.card",), below="#war-controls"),
    Control("full list", "war", "button.expand", (State("open", click("button.expand")),), regions=("#war-dialog",)),
    Control("full list sort", "war-dialog", "#war-full thead button.sort",
            (State("sorted", click("#war-full thead button.sort >> nth=4")), State("flipped", click("#war-full thead button.sort >> nth=4"))),
            regions=("#war-full",)),
    Control("full list close", "war-dialog", "#war-dialog-close", (State("closed", click("#war-dialog-close")),),
            regions=("#war-dialog",), self_moves=True),

    # League page (Records)
    Control("league tabs", "league", "#lg-tabs button",
            (State("schedule", click("#lg-tabs [data-lg-tab='schedule']", 600)), State("draft", click("#lg-tabs [data-lg-tab='draft']", 900)),
             State("preseason", click("#lg-tabs [data-lg-tab='preseason']", 900)), State("trades", click("#lg-tabs [data-lg-tab='trades']", 900)),
             State("records", click("#lg-tabs [data-lg-tab='records']", 600))),
            # the tab swaps the Records view switch for the Strength of Schedule or Draft controls and the page below
            regions=("#lg-managers", "#lg-players", "#sos-page", "#lg-views", "#sos-controls", "#dr-page", "#dr-controls", "#ps-page", "#ps-controls",
                     "#tr-page", "#tr-controls", "#lg-unavailable"),
            below="#lg-tabs"),
    Control("records view", "league", "#lg-views button",
            (State("players", click("#lg-views [data-lg-view='players']", 500)), State("managers", click("#lg-views [data-lg-view='managers']", 500))),
            regions=("#lg-managers", "#lg-players"), below="#lg-views"),
    Control("record rows", "league", "#page-league tr.lg-click, #page-league .lg-rowbtn",
            (State("open", click("#lg-weekly [data-record='weekly:blowout']")),), regions=("#lg-dialog",)),
    Control("record top 25", "league", "#page-league .lg-more",
            (State("open", click("#lg-season .lg-more")),), regions=("#lg-dialog",)),
    Control("luck explanation", "league", ".lg-tip-luck", (State("focused", focus_first(".lg-tip-luck")), State("blurred", blur_active))),
    Control("lineup choices explanation", "league", ".lg-tip-lineup",
            (State("focused", focus_first(".lg-tip-lineup")), State("blurred", blur_active))),
    Control("manager name links (league)", "league", "#page-league a.manager-link, #lg-dialog a.manager-link"),
    Control("position filters", "league-players", ".lg-pos-btn",
            (State("QB", click("#lg-players [data-card='best_games'] [data-lg-pos='QB']", 500)),
             State("K", click("#lg-players [data-card='career'] [data-lg-pos='K']", 500))),
            # a filter changes its card's height (a league without kickers lists none), moving what is below
            regions=("#lg-players",), below="self"),
    Control("player top 25", "league-players", "#lg-players .lg-more",
            (State("open", click("#lg-players [data-card='career'] .lg-more")),), regions=("#lg-dialog",)),
    Control("record pop-up list", "league-dialog", "#lg-dialog-body"),

    # League page (Strength of Schedule)
    Control("strength of schedule view", "league-schedule", "#sos-views button",
            (State("swap", click("#sos-views [data-sos-view='swap']", 500)), State("ranks", click("#sos-views [data-sos-view='ranks']", 500))),
            regions=("#sos-page",), below="#sos-controls"),
    Control("strength of schedule season", "league-schedule", "#sos-season",
            (State("2025", select_value("#sos-season", "2025")),), regions=("#sos-page",), below="#sos-controls"),
    Control("weekly ranks sort", "league-schedule", "#sos-ranks thead button.sort",
            (State("season", click("#sos-ranks thead [data-col='season'] button.sort")), State("flipped", click("#sos-ranks thead [data-col='season'] button.sort"))),
            regions=("#sos-ranks .sos-wrap",)),
    Control("schedule swap sort", "league-swap", "#sos-swap thead button.sort",
            (State("index", click("#sos-swap thead [data-col='index'] button.sort")), State("own", click("#sos-swap thead [data-col='own'] button.sort"))),
            regions=("#sos-swap .sos-wrap",)),
    Control("strength of schedule tables", "league-schedule", "#sos-page .sos-wrap"),
    Control("manager name links (schedule)", "league-schedule", "#sos-page a.manager-link"),
    Control("schedule swap table", "league-swap", "#sos-swap .sos-wrap"),

    # League page (Draft)
    Control("draft view", "league-draft", "#dr-views button",
            (State("table", click("#dr-views [data-dr-view='table']", 600)), State("board", click("#dr-views [data-dr-view='board']", 600))),
            # the table replaces the board, and the board-only grade switch hides
            regions=("#dr-page", "#dr-grades"), below="#dr-controls"),
    Control("draft grade", "league-draft", "#dr-grades button",
            (State("results", click("#dr-grades [data-dr-grade='results']", 500)), State("day", click("#dr-grades [data-dr-grade='day']", 500))),
            regions=("#dr-page",), below="#dr-controls"),
    Control("draft season", "league-draft", "#dr-season",
            (State("2024", select_value("#dr-season", "2024")),), regions=("#dr-page",), below="#dr-controls"),
    Control("draft managers span", "league-draft", "#dr-span button",
            (State("all", click("#dr-span [data-dr-span='all']", 500)), State("draft", click("#dr-span [data-dr-span='draft']", 500))),
            regions=("#dr-managers",), below="#dr-span"),  # All Drafts lists former Managers too: the card and the footer below it grow
    Control("draft table sort", "league-draft-table", "#dr-table thead button.sort",
            (State("war", click("#dr-table thead [data-col='war'] button.sort")), State("flipped", click("#dr-table thead [data-col='war'] button.sort"))),
            regions=("#dr-table",)),
    Control("draft board", "league-draft", "#dr-board"),
    Control("draft table", "league-draft-table", "#dr-table .dr-wide"),
    Control("draft managers table", "league-draft", "#dr-managers .dr-mgr-table"),
    Control("manager name links (draft)", "league-draft", "#dr-page a.manager-link"),
    Control("manager name links (draft table)", "league-draft-table", "#dr-page a.manager-link"),

    # League page (Preseason)
    Control("preseason season", "league-preseason", "#ps-season",
            (State("2024", select_value("#ps-season", "2024")),), regions=("#ps-page",), below="#ps-controls"),
    Control("preseason sort", "league-preseason", "#ps-card thead button.sort",
            (State("saved", click("#ps-card thead [data-col='saved'] button.sort")), State("flipped", click("#ps-card thead [data-col='saved'] button.sort"))),
            regions=("#ps-card .ps-wide",)),
    Control("preseason table", "league-preseason", "#ps-card .ps-wide"),
    Control("preseason table (redraft)", "league-preseason-redraft", "#ps-card .ps-wide"),
    Control("manager name links (preseason)", "league-preseason", "#ps-page a.manager-link"),
    Control("manager name links (preseason redraft)", "league-preseason-redraft", "#ps-page a.manager-link"),
    Control("manager name links (swap)", "league-swap", "#sos-swap a.manager-link"),

    # League page (Trades)
    Control("trades view", "league-trades", "#tr-views button",
            (State("rankings", click("#tr-views [data-tr-view='rankings']", 600)), State("history", click("#tr-views [data-tr-view='history']", 600))),
            # Rankings replaces the list and hides the Season and Manager filters
            regions=("#tr-page", "#tr-controls"), below="#tr-controls"),
    Control("trades season", "league-trades", "#tr-season",
            (State("2022", select_value("#tr-season", "2022")),), regions=("#tr-page",), below="#tr-controls"),
    Control("trades manager", "league-trades", "#tr-manager",
            (State("alwaysflexin", select_value("#tr-manager", TRADE_UID)),), regions=("#tr-page",), below="#tr-controls"),
    Control("trades sort", "league-trades", "#tr-sort",
            (State("full chain", select_value("#tr-sort", "chain")),), regions=("#tr-page",), below="#tr-controls"),
    Control("trade rows", "league-trades", "#tr-rows .tr-row",
            (State("open", click("#tr-rows .tr-row", 800)),), regions=("#tr-page",), below="self"),
    Control("trade panel view", "league-trades-panel", "#tr-panel-views button",
            (State("tree", click("#tr-panel-views [data-tr-panel='tree']", 800)), State("trade", click("#tr-panel-views [data-tr-panel='trade']", 800))),
            regions=("#tr-trade", "#tr-tree"), grow=("main section.card",), below="#tr-panel-views"),
    Control("asset season by season", "league-trades-panel", "#tr-trade .tr-more",
            (State("opened", click("#tr-trade .tr-more", 300)),), regions=("#tr-trade",), grow=("main section.card",), below="self"),
    Control("tree side", "league-trades-tree", "#tr-tree [data-tr-tree-uid]",
            (State("other side", click("#tr-tree [data-tr-tree-uid][aria-pressed='false']", 800)),), regions=("#tr-tree",),
            grow=("main section.card",), below="self"),
    Control("tree box", "league-trades-tree", "#tr-tree .tr-tree-desk"),
    Control("phone tree branch", "league-trades-tree", "#tr-tree [data-tr-branch]",
            (State("opened", click("#tr-tree .tr-tree-phone [data-tr-branch]", 400)),), regions=("#tr-tree",),
            grow=("main section.card",), below="self"),
    Control("trade superlatives", "league-trades-rankings", "#tr-sups .tr-sup",
            (State("open", click("#tr-sups [data-sup='lopsided']", 800)),), regions=("#tr-page",), below="self"),
    Control("trade rankings sort", "league-trades-rankings", "#tr-rankings thead button.sort",
            (State("trades", click("#tr-rankings thead [data-col='trades'] button.sort")), State("flipped", click("#tr-rankings thead [data-col='trades'] button.sort"))),
            regions=("#tr-rankings .tr-wide",)),
    Control("trade rankings table", "league-trades-rankings", "#tr-rankings .tr-wide"),
    Control("manager trades", "league-trades-rankings", "#tr-rankings button[data-tr-mgr]",
            (State("open", click(f"#tr-rankings button[data-tr-mgr='{TRADE_UID}']", 500)), State("closed", click(f"#tr-rankings button[data-tr-mgr='{TRADE_UID}']", 500))),
            regions=("#tr-rankings",), grow=("main section.card",), below="self"),
    Control("manager trade links", "league-trades-rankings", "#tr-rankings .tr-open"),
    Control("history list", "league-trades", "#tr-rows"),
    Control("pick values link (trades)", "league-trades-rankings", "#tr-method a"),
    Control("manager name links (trades)", "league-trades-rankings", "#tr-page a.manager-link"),
    Control("record pop-up close", "league-dialog", "#lg-dialog-close", (State("closed", click("#lg-dialog-close")),),
            regions=("#lg-dialog",), self_moves=True),

    # Managers page
    Control("manager arrows", "managers", "#mgr-prev, #mgr-next",
            (State("previous", click("#mgr-prev", 600)), State("next", click("#mgr-next", 600))), regions=("#mgr-content",), below="#mgr-picker"),
    Control("manager select", "managers", "#mgr-select", (State("other manager", select_first_other("#mgr-select")),), regions=("#mgr-content",), below="#mgr-picker"),
    Control("manager link", "managers", "#mgr-content a[data-manager]",
            (State("rival", click("#mgr-content .mgr-fact a[data-manager]", 600)),), regions=("#mgr-content",), below="#mgr-picker", self_moves=True),
    Control("manager page link", "managers", "#mgr-content a[data-goto], #mgr-content a.mgr-story, #mgr-content a.mgr-feat"),
    Control("history tabs", "managers", ".mgr-htabs button",
            (State("head to head", click(".mgr-htabs [data-htab='h2h']")), State("records", click(".mgr-htabs [data-htab='rec']")),
             State("history", click(".mgr-htabs [data-htab='hist']"))), regions=(".mgr-history .mgr-scroll",), below=".mgr-cardtabs"),
    Control("card tabs", "managers", ".mgr-cardtabs button",
            (State("history", click(".mgr-cardtabs [data-card-tab='history']")), State("moves", click(".mgr-cardtabs [data-card-tab='moves']")),
             State("news", click(".mgr-cardtabs [data-card-tab='news']")), State("roster", click(".mgr-cardtabs [data-card-tab='roster']"))),
            regions=(".mgr-cards",), below=".mgr-cardtabs"),
    Control("moves season arrows", "managers-moves", ".mgr-moves-prev, .mgr-moves-next",
            (State("older", click(".mgr-moves-prev")), State("newer", click(".mgr-moves-next"))), regions=("#mgr-moves",), below=".mgr-cardtabs"),
    Control("moves season", "managers-moves", "#mgr-moves-season", (State("other season", select_first_other("#mgr-moves-season")),), regions=("#mgr-moves",), below=".mgr-cardtabs"),
    Control("moves all seasons", "managers-moves", "#mgr-moves-season", (State("all seasons", select_value("#mgr-moves-season", "all")),),
            regions=("#mgr-moves",), below=".mgr-cardtabs"),
    Control("moves filter", "managers-moves", "#mgr-moves-filter",
            (State("waivers", select_value("#mgr-moves-filter", "waiver")), State("free agents", select_value("#mgr-moves-filter", "free_agent")),
             State("trades", select_value("#mgr-moves-filter", "trade"))), regions=("#mgr-moves",), below=".mgr-cardtabs"),
    Control("manager scroll region", "managers", ".mgr-scroll[tabindex]"),
    Control("news show more", "managers", ".mgr-showmore", (State("shown", click(".mgr-showmore")),), regions=(".mgr-news",), below=".mgr-cardtabs", self_moves=True),
    # manager names elsewhere link here (inline text links; app.js opens the Managers page)
    Control("manager name links", "predictions", "a.manager-link"),
    Control("manager name links (games)", "games", "a.manager-link"),
    Control("manager name links (game states)", "games-states", "a.manager-link"),
    Control("lineup view (game states)", "games-states", ".view-toggle button",
            (State("model", click(".game-card[data-state='scoring'] .view-toggle button[data-view='model']")),
             State("actual", click(".game-card[data-state='scoring'] .view-toggle button[data-view='actual']"))),
            grow=(".game-card",), below=".game-card[data-state='scoring'] .view-toggle", self_moves=False),
    Control("manager name links (positions)", "positions", "a.manager-link"),
    Control("manager name links (war)", "war", "a.manager-link"),
    Control("manager arrows (retired)", "managers-retired", "#mgr-prev, #mgr-next", (State("next", click("#mgr-next", 600)),), regions=("#mgr-content",), below="#mgr-picker"),

    # Calibration page
    Control("outcome", "calibration", "#outcome-switcher button",
            (State("other outcome", click("#outcome-switcher button[aria-pressed='false']", 600)),),
            grow=("main section.card",), below="#outcome-switcher"),

    # How Pick Values Work page
    Control("pick value round", "pick-values", "#pv-round-switcher button",
            (State("2nd round", click("#pv-round-switcher button:nth-child(2)", 600)),),
            grow=("main section.card",), below="#pv-round-switcher"),
    Control("pick value table views", "pick-values", ".pv-table-view summary",
            (State("opened", click(".pv-table-view summary", 400)),),
            grow=("main section.card",), below="self"),
    Control("pick value table scroll", "pick-values", ".table-wrap[tabindex]"),

    # The redesign at /next/ (next-site 9.9): links that open another page, and the season sheet
    Control("next brand", "next-home", "a.brand"),
    Control("next tabs", "next-home", "a.tab-link"),
    Control("next tab bar", "next-home", "a.bar-link"),
    Control("next league switch", "next-home", "a.league-link"),
    Control("next current site link", "next-home", "#old-link"),
    Control("next timeline chips", "next-week", ".timeline-row a.chip"),
    Control("next week stepper", "next-week", "a.step-btn"),
    Control("next season sheet", "next-week", "#step-open",
            (State("opened", _sheet_act("open")), State("closed", _sheet_act("close"))), regions=("#season-sheet",)),
    Control("next sheet chips", "next-week-sheet", ".sheet-grid a.chip"),
    Control("next sheet close", "next-week-sheet", "#sheet-close"),
    # the Week page (week-page 2.12): cards and game steps change the address and redraw; bench groups fold
    Control("next game cards", "next-week", "a.game-card"),
    Control("next all games", "next-week-game", "a.all-games"),
    Control("next game step", "next-week-game", "a.game-step"),
    Control("next bracket games", "next-week-playoffs", "a.bracket-game"),
    Control("next bracket scroll", "next-week-playoffs", ".br-scroll[tabindex]"),
    Control("next season table scroll", "next-week-final", ".st-scroll[tabindex]"),
    # Home (home-page 2.14): cards and links open other pages
    Control("next home game cards", "next-home-board", "a.home-card"),
    Control("next home open week", "next-home-board", "a.home-more"),
    Control("next home recap link", "next-home-board", "a.recap-card"),
    Control("next home movement link", "next-home-board", "a.move-link"),
    Control("next home matchup cards", "next-home-ahead", "a.home-card"),
    Control("next home stakes rows", "next-home-ahead", "a.stake-row"),
    Control("next home draft link", "next-home-preseason", "a.recap-card"),
    Control("next season switch", "next-season", "a.sn-year"),
    Control("next season standings row", "next-season", "button.sn-open"),
    Control("next season heat row", "next-season", "button.hx-open"),
    Control("next season detail card", "next-season", "a.sn-card"),
    Control("next season schedule link", "next-season", "a.sn-link"),
    Control("next season movement chart", "next-season", ".sn-pre .move-row"),
    Control("next season bracket", "next-season-past", ".sn-summary .bracket-game"),
    Control("next season club page link", "next-season-past", "a.sn-hist"),
    Control("next recap record link", "next-week-final", "a.record-link"),
    # History (history-page 4.14): sub-tabs, record links, Record Book filters
    Control("next history sub-tab", "next-history-dynasty", "a.hx-tab"),
    Control("next history champion row", "next-history-dynasty", "button.hc-open"),
    Control("next history standings row", "next-history-dynasty", ".hs-tog button"),
    Control("next history record cards", "next-history-dynasty", "a.hr-card"),
    Control("next history record book link", "next-history-dynasty", "a.hx-link"),
    Control("next history record filter", "next-history-records", ".rb-seg button"),
    Control("next history manager filter", "next-history-records", "select[data-filter='mgr']"),
    Control("next history top 25", "next-history-records", "button.rb-top25"),
    Control("next history category picker", "next-history-records", "select[data-filter='cat']"),
    Control("next history show all", "next-history-records", "button.rb-showall"),
    Control("next history card close", "next-history-card", "button.hx-close"),
    # History's Trades tab and the trade page (history-page 4.14.9)
    Control("next trades standout card", "next-history-trades", "a.ts-card"),
    Control("next trades longest tree card", "next-history-trades", "a.lt-card"),
    Control("next trades links", "next-history-trades", "a.hx-link"),
    Control("next trades season picker", "next-history-trades", "select[data-filter='tseason']"),
    Control("next trades manager picker", "next-history-trades", "select[data-filter='tmgr']"),
    Control("next trades sort", "next-history-trades", ".tl-sorts button"),
    Control("next trades sort picker", "next-history-trades", "select[data-filter='tsort']"),
    Control("next trades direction", "next-history-trades", "button.tl-dir"),
    Control("next trades row", "next-history-trades", "a.tl-link"),
    Control("next trades show all", "next-history-trades", "button.tl-showall"),
    Control("next trades rankings row", "next-history-trades", "button.tw-pick"),
    Control("next trades measure help", "next-history-trades", "button.tx-help"),
    Control("next trade links", "next-history-trade", "a.hx-link"),
    Control("next trade view switch", "next-history-trade", ".tp-views button"),
    Control("next trade side switch", "next-history-tree", ".tt-sides button"),
    Control("next trade tree card", "next-history-tree", "a.tn-open"),
    Control("next trade tree branch", "next-history-tree", "button.tn-branch"),
    Control("next trade tree box", "next-history-tree", ".tt-desk"),
    Control("next trades scored links", "next-trades-scored", ".sc-page a"),
    # History's Drafts tab (history-page 4.14.10)
    Control("next drafts links", "next-history-drafts", "#hx-drafts a.hx-link"),
    Control("next drafts draft picker", "next-history-drafts", "select[data-filter='dseason']"),
    Control("next drafts manager picker", "next-history-drafts", "select[data-filter='dmgr']"),
    Control("next drafts view switch", "next-history-drafts", ".dr-views button"),
    Control("next drafts measure help", "next-history-drafts", "#dr-head button.tx-help"),
    Control("next drafts board box", "next-history-drafts", ".dc-scroll"),
    Control("next drafts traded pick tag", "next-history-drafts", "a.dc-from"),
    Control("next drafts managers row", "next-history-drafts", "button[data-dmgr-row]"),
    Control("next drafts class row", "next-history-drafts", "a.dk-link"),
    Control("next drafts classes box", "next-history-drafts", "#dr-each .dt-scroll"),
    Control("next drafts redraft traded pick tag", "next-history-drafts-redraft", "a.dc-from"),
    Control("next drafts redraft managers row", "next-history-drafts-redraft", "button[data-dmgr-row]"),
    Control("next drafts keeper eligible box", "next-history-drafts-redraft", "#dr-keepers .dt-scroll"),
    Control("next drafts pick cell", "next-history-drafts-earlier", "button.dc-pick"),
    Control("next drafts selection chip", "next-history-drafts-earlier", "button.ds-chip"),
    Control("next drafts clear selection", "next-history-drafts-earlier", "button.ds-clear"),
    Control("next drafts table header", "next-history-drafts-table", "button.dt-sort"),
    Control("next drafts table box", "next-history-drafts-table", "#dr-board .dt-scroll"),
    Control("next drafts graded links", "next-drafts-graded", ".sc-page a"),
    # Strength of Schedule (season-page 1.6.4.1)
    Control("next schedule back link", "next-schedule", "a.sd-back"),
    Control("next schedule season links", "next-schedule", "a.sd-year"),
    Control("next schedule view switch", "next-schedule", "button.sd-view"),
    Control("next schedule sort headers", "next-schedule", "button.sd-sort"),
    Control("next schedule week cells", "next-schedule", "td.sw-cell"),
    Control("next schedule manager names", "next-schedule", "a.sd-name"),
    Control("next schedule swap back link", "next-schedule-swap", "a.sd-back"),
    Control("next schedule swap season links", "next-schedule-swap", "a.sd-year"),
    Control("next schedule swap view switch", "next-schedule-swap", "button.sd-view"),
    Control("next schedule swap sort headers", "next-schedule-swap", "button.sd-sort"),
    Control("next schedule swap manager names", "next-schedule-swap", "a.sd-name"),
    # Preseason Grades (season-page 1.6.7.1)
    Control("next preseason back link", "next-preseason", "a.sd-back"),
    Control("next preseason season links", "next-preseason", "a.sd-year"),
    Control("next preseason sort headers", "next-preseason", "button.sd-sort"),
    Control("next preseason grade", "next-preseason", ".pg-grade button.tx-help"),
    Control("next preseason measure help", "next-preseason", "th button.tx-help"),
    Control("next preseason manager names", "next-preseason", "a.sd-name"),
    Control("next preseason sort picker", "next-preseason", "select#pg-sort"),
    Control("next preseason season link", "next-preseason-current", "a#pg-season-link"),
    Control("next preseason redraft sort headers", "next-preseason-redraft", "button.sd-sort"),
    # The method pages: back link, switches, charts (one tab stop each), table views, table boxes, links
    Control("next calibration back link", "next-calibration", "a.mt-back"),
    Control("next calibration outcome switch", "next-calibration", "button[data-outcome]"),
    Control("next calibration charts", "next-calibration", "svg.mt-svg"),
    Control("next calibration table views", "next-calibration", "details.mt-numbers > summary"),
    Control("next calibration table boxes", "next-calibration", "div.mt-scroll"),
    Control("next pick values back link", "next-pick-values", "a.mt-back"),
    Control("next pick values round switch", "next-pick-values", "button[data-round]"),
    Control("next pick values charts", "next-pick-values", "svg.mt-svg"),
    Control("next pick values table views", "next-pick-values", "details.mt-numbers > summary"),
    Control("next pick values table boxes", "next-pick-values", "div.mt-scroll"),
    Control("next pick values credit links", "next-pick-values", "#pv-method a[href]"),
    Control("next calibration links", "next-season", "a.method-link"),
    Control("next home calibration link", "next-home", "a.method-link"),
    # Players (players-page 3.8)
    Control("next players sub-tabs", "next-players", "a.px-tab"),
    Control("next players pickers", "next-players", ".px-main select[data-filter]"),
    Control("next players switches", "next-players", ".px-main .rb-seg button"),
    Control("next players explanations", "next-players", ".px-main button.tx-help"),
    Control("next players sort headers", "next-players", "button.ps-sort"),
    Control("next players show more", "next-players", "button.ps-more"),
    Control("next players steady or streaky dots", "next-players", "svg.pc-steady"),
    Control("next players positions Manager rows", "next-players-positions", ".pp-track[tabindex]"),
    Control("next players current site link", "next-players-nodata", "a.px-link"),
    Control("next Player name links", "next-players", "a.nm-link"),
    # the Player profile (player-profile 3.9)
    # Managers (manager-club-page 4.16): the wall's cards, the club page's tabs, picker and link cards, Head to Head rows
    Control("next managers wall cards", "next-managers", "a.mw-card"),
    Control("next manager tabs", "next-manager", ".mg-tabs a.px-tab"),
    Control("next manager picker", "next-manager", "#mg-pick select[data-filter]"),
    Control("next manager all Managers link", "next-manager", "a.mg-all"),
    Control("next manager game cards", "next-manager", "a.mt-game"),
    Control("next manager Club Legends explanation", "next-manager", ".mg-main button.tx-help"),
    Control("next manager head to head rows", "next-manager-h2h", "summary.mh-sum"),
    Control("next manager next meeting link", "next-manager-h2h", ".mv-next a.px-link"),
    Control("next manager wall link", "next-manager-unknown", "#mg-empty a.px-link"),
    Control("next manager lineup and grid explanations", "next-manager-players", ".mg-main button.tx-help"),
    Control("next manager grid position and sort pickers", "next-manager-players", ".gp-filters select[data-filter]"),
    Control("next manager grid search", "next-manager-players", "input[data-gq]"),
    Control("next manager grid headings", "next-manager-players", "button[data-gsort]"),
    Control("next manager grid scroll box", "next-manager-players", ".gp-box"),
    Control("next manager grid rows on a phone", "next-manager-players", "summary.gp-sum"),
    Control("next manager grid show all", "next-manager-players", "button[data-gall]"),
    Control("next manager Scored Most Against explanation", "next-manager-h2h", "[data-card='against'] button.tx-help"),
    Control("next manager trade Season and With pickers", "next-manager-trades", ".mx-filters select[data-filter]"),
    Control("next manager trade rows", "next-manager-trades", "a.mx-row"),
    Control("next manager best and worst trade rows", "next-manager-trades", "a.mx-top"),
    Control("next manager trades show all", "next-manager-trades", "button[data-tall]"),
    Control("next manager trades tab links", "next-manager-trades", ".mg-tabs a.px-tab"),
    Control("next manager pick Season, Position and Sort pickers", "next-manager-drafts", ".md-filters select[data-filter]"),
    Control("next manager pick headings", "next-manager-drafts", "button[data-psort]"),
    Control("next manager picks scroll box", "next-manager-drafts", ".md-box"),
    Control("next manager class strip", "next-manager-drafts", "ul.md-classes"),
    Control("next manager picks show all", "next-manager-drafts", "button[data-pall]"),
    Control("next manager Every Pick explanation", "next-manager-drafts", ".mg-main button.tx-help"),
    Control("next manager records explanations", "next-manager-records", ".mg-main button.tx-help"),
    Control("next manager record week links", "next-manager-records", "a.rc-rec"),
    Control("next Manager name links", "next-season", "a.mg-link"),
    Control("next player tabs", "next-player", ".pf-tabs a.px-tab"),
    Control("next player season picker", "next-player", ".pf-main select[data-filter]"),
    Control("next player find a Player", "next-player", "#pf-q"),
    Control("next player explanations", "next-player", ".pf-main button.tx-help"),
    Control("next player stats view", "next-player", ".pf-view button"),
    Control("next player health rows", "next-player", ".pf-hrow"),
    Control("next player Personal Details row", "next-player", "summary.pf-sum"),
    Control("next player stat rows", "next-player", "summary.pf-lsum"),
    Control("next player Game Log weeks", "next-player-log", ".pf-weeks button"),
    Control("next player Players page link", "next-player-unknown", "a.px-link"),
    Control("next player journey links", "next-player-journey", "a.pj-link"),
    Control("next player against sort headings", "next-player-against", "button.pa-sort"),
    Control("next player against rows", "next-player-against", "button.pa-open, summary.pa-dsum"),
    Control("next player against sort list", "next-player-against", "select[data-filter='asort']"),
    Control("next player compare search", "next-player-compare", "input[data-cfind]"),
    Control("next player compare seasons", "next-player-compare", "select[data-cseason]"),
    Control("next player compare remove", "next-player-compare", "button.cp-remove"),
    Control("next bench groups", "next-week-game", "details.b-group summary",
            (State("closed", _bench_group), State("opened", _bench_group)), grow=("main.main", ".game-view", ".benches"), below="self",
            # a shorter page can lower the scroll: the fixed tab bar and the sticky game list then sit elsewhere on the page
            regions=(".tab-bar", "#game-list")),
    # the leaders strip on every /next/ page at 1000 px and wider (next-site 9.9.12): the list moves inside its window;
    # below 1000 px there is no strip, so its states do nothing there and the page must still hold still
    Control("next leaders label", "next-home", "button.ld-label",
            (State("turned", on_strip(click("button.ld-label"))), State("turned back", on_strip(click("button.ld-label")))), regions=(".ld-strip",), self_moves=True),
    Control("next leaders pause", "next-home", "button.ld-pause",
            (State("paused", on_strip(click("button.ld-pause"))), State("playing", on_strip(click("button.ld-pause")))), regions=(".ld-strip",), self_moves=True),
    Control("next leaders list", "next-home", "div.ld-win", (State("focused", on_strip(focus_first("div.ld-win"))),), regions=(".ld-strip",)),
)


def controls_for(view: str) -> list[Control]:
    return [c for c in CONTROLS if c.view == view]


def fixed1(v: float) -> str:
    """One decimal as the page's toFixed(1) writes it: an exact half rounds up (5.25 is "5.3"), where
    Python's own formatting rounds it to even ("5.2")."""
    from decimal import ROUND_HALF_UP, Decimal
    return str(Decimal(v).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))

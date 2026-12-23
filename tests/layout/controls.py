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

from tests.layout.snapshot import site_data  # the frozen data the layout check serves (9.4.6)

LEAGUE = "dynasty"
FINAL_WEEK = 10  # a finished week


def _first_game_key(week: int) -> str:
    """The key of a game in the league's week file (the Week page's ?game= address)."""
    try:
        payload = json.loads((site_data() / LEAGUE / "games" / f"week_{week:02d}.json").read_text(encoding="utf-8"))
        return payload["games"][0]["key"]
    except (OSError, KeyError, IndexError, ValueError):
        return "1-2"


NEXT_GAME = _first_game_key(FINAL_WEEK)

# Elements whose boxes are compared before and after every state.
LANDMARKS = (
    ".site-header > *", ".timeline-row", ".stepper", ".tab-bar", "main.main", ".game-card",
)
# Elements that must stay inside the screen horizontally.
INSIDE = ("#version-note", ".site-header > *", ".stepper", ".tab-bar", ".timeline-row")
# What the coverage test treats as a control.
CONTROL_QUERY = "button, select, summary, a[href], [tabindex]:not([tabindex='-1'])"


@dataclass(frozen=True)
class View:
    name: str
    path: str
    setup: Callable | None = None  # extra steps after the page loads
    phase: str = "regular-season"  # the season phase whose frozen data the view is opened on (layout-checks 9.4.6.1)


def _method_ready(page):
    page.wait_for_selector("body[data-method-ready]", state="attached")


PAST_SEASON = "2024"
RETIRED = "TateFM"  # a dynasty manager who left after 2023, by Sleeper account name: an address from before the Manager directory still opens him


def shown_name(account: str, league: str = "dynasty") -> str:
    """The name the site shows for a Sleeper account (manager-history 4.5.13): the Manager directory's name,
    found through the account name the Manager file keeps beside it."""
    managers = json.loads((site_data() / league / "managers.json").read_text(encoding="utf-8"))["managers"]
    return next(m["name"] for m in managers if m.get("sleeper_name") == account)


def account_id(account: str, league: str = "dynasty") -> str:
    """The Sleeper user id of an account name."""
    managers = json.loads((site_data() / league / "managers.json").read_text(encoding="utf-8"))["managers"]
    return next(m["user_id"] for m in managers if m.get("sleeper_name") == account)
CLUB_MANAGER = "780972667925991424"    # the club page of the layout check: a dynasty Manager with titles, a rival, IR and taxi slots
RETIRED_ID = "740044489435017216"  # TateFM's Sleeper id: a former Manager (the Record Book's Manager filter; the grey club page)
NO_TRADES_ID = "698579722984046592"  # a former dynasty Manager who made no trade: the Trades tab's tiles and one line
TRADE = "878107333237170176"           # Trades tab: the Sep 21, 2022 dynasty trade (the longest tree)
TRADE_UID = "785995674914312192"       # alwaysflexin, whose side of it has the tree
NEXT_TRADE = "896122270311948288"      # the trade page: week 10, 2022, Gixxersean1 and corygraham12 (a four-trade tree)


def _next_sheet(page):
    """The redesign's season sheet, opened from the week stepper (phones only: on wider screens the
    chip row shows and the stepper is hidden)."""
    if page.locator("#step-open").is_visible():
        page.click("#step-open")
        page.wait_for_timeout(300)


def _leaders_turning(page):
    """Home with the leaders strip turning between the week's and the season's lists, whatever the day
    (tests/layout/leaders_states.py): its label is a button only then (next-site 9.9.12.1.1)."""
    from tests.layout.leaders_states import install_turning  # imports this module, so loaded late
    install_turning(page)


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
    # the redesign (next-site 9.9): six tab pages, the Week stepper's season sheet
    "next-home": View("next-home", f"index.html?league={LEAGUE}", _leaders_turning),
    "next-week": View("next-week", f"week.html?league={LEAGUE}"),
    "next-season": View("next-season", f"season.html?league={LEAGUE}"),
    # Managers (manager-club-page 4.16): the wall, a club page's two tabs, a former Manager, an unknown Manager
    "next-managers": View("next-managers", f"managers.html?league={LEAGUE}", _managers()),
    "next-manager": View("next-manager", f"managers.html?league={LEAGUE}&manager={CLUB_MANAGER}", _managers()),
    "next-manager-h2h": View("next-manager-h2h", f"managers.html?league={LEAGUE}&manager={CLUB_MANAGER}&tab=h2h", _managers()),
    "next-manager-players": View("next-manager-players", f"managers.html?league={LEAGUE}&manager={CLUB_MANAGER}&tab=players", _managers()),
    "next-manager-records": View("next-manager-records", f"managers.html?league={LEAGUE}&manager={CLUB_MANAGER}&tab=records", _managers()),
    "next-manager-trades": View("next-manager-trades", f"managers.html?league={LEAGUE}&manager={CLUB_MANAGER}&tab=trades", _managers()),
    "next-manager-drafts": View("next-manager-drafts", f"managers.html?league={LEAGUE}&manager={CLUB_MANAGER}&tab=drafts", _managers()),
    "next-manager-former-trades": View("next-manager-former-trades", f"managers.html?league={LEAGUE}&manager={RETIRED_ID}&tab=trades", _managers()),
    "next-manager-former-drafts": View("next-manager-former-drafts", f"managers.html?league={LEAGUE}&manager={RETIRED_ID}&tab=drafts", _managers()),
    "next-manager-no-trades": View("next-manager-no-trades", f"managers.html?league={LEAGUE}&manager={NO_TRADES_ID}&tab=trades", _managers()),
    "next-manager-former-players": View("next-manager-former-players", f"managers.html?league={LEAGUE}&manager={RETIRED_ID}&tab=players", _managers()),
    "next-manager-former-records": View("next-manager-former-records", f"managers.html?league={LEAGUE}&manager={RETIRED_ID}&tab=records", _managers()),
    "next-manager-former": View("next-manager-former", f"managers.html?league={LEAGUE}&manager={RETIRED_ID}", _managers()),
    "next-manager-unknown": View("next-manager-unknown", f"managers.html?league={LEAGUE}&manager=nobody", _managers(ready="body[data-managers-ready='unknown']")),
    # Players (players-page 3.8): the hub, Positions, an earlier final season, redraft, a league with no hub files
    "next-players": View("next-players", f"players.html?league={LEAGUE}", _players()),
    "next-players-positions": View("next-players-positions", f"players.html?league={LEAGUE}&tab=positions", _players()),
    "next-players-earlier": View("next-players-earlier", f"players.html?league={LEAGUE}&season=2022&tab=standings", _players()),
    "next-players-redraft": View("next-players-redraft", "players.html?league=redraft&tab=charts", _players()),
    "next-players-nodata": View("next-players-nodata", f"players.html?league={LEAGUE}", _players("nodata")),
    # the Player profile (player-profile 3.9): a running back, his Game Log, a defence, and an address with no Player
    "next-player": View("next-player", f"player.html?league={LEAGUE}&id={PROFILE_PLAYER}", _player()),
    "next-player-log": View("next-player-log", f"player.html?league={LEAGUE}&id={PROFILE_PLAYER}&tab=log", _player()),
    "next-player-defence": View("next-player-defence", f"player.html?league={LEAGUE}&id={PROFILE_DEFENCE}", _player()),
    "next-player-journey": View("next-player-journey", f"player.html?league={LEAGUE}&id={PROFILE_PLAYER}&tab=journey", _player()),
    "next-player-against": View("next-player-against", f"player.html?league={LEAGUE}&id={PROFILE_PLAYER}&tab=against", _player()),
    "next-player-compare": View("next-player-compare", f"player.html?league={LEAGUE}&id={PROFILE_PLAYER}&tab=compare&vs={PROFILE_VERSUS},", _player(ready="body[data-compare-ready='true']")),
    "next-player-unknown": View("next-player-unknown", f"player.html?league={LEAGUE}&id=nobody", _player(ready="body[data-player-ready='unknown']")),
    "next-history": View("next-history", "history.html?league=redraft"),
    "next-week-sheet": View("next-week-sheet", f"week.html?league={LEAGUE}", _next_sheet),
    # the Week page with one game open (week-page 2.12.2): the game's own page below 1000 px
    "next-week-game": View("next-week-game", f"week.html?league={LEAGUE}&week={FINAL_WEEK}&game={NEXT_GAME}"),
    # a finished week: the recap above the games (week-page 2.12.7); a playoff week: the bracket (2.12.6.1)
    "next-week-final": View("next-week-final", f"week.html?league={LEAGUE}&week={FINAL_WEEK}"),
    "next-week-playoffs": View("next-week-playoffs", f"week.html?league={LEAGUE}&week=15", phase="playoffs"),  # round 1 final
    # Home in each of its states (home-page 2.14.1, 2.14.7 to 2.14.9)
    "next-home-board": View("next-home-board", f"index.html?league={LEAGUE}", _home("board")),
    "next-home-ahead": View("next-home-ahead", f"index.html?league={LEAGUE}", _home("ahead")),
    "next-home-preseason": View("next-home-preseason", f"index.html?league={LEAGUE}", _home("preseason")),
    "next-home-playoffs": View("next-home-playoffs", f"index.html?league={LEAGUE}", _home("playoffs")),
    "next-home-offseason": View("next-home-offseason", f"index.html?league={LEAGUE}", _home("offseason")),
    # Season's states (season-page 1.6): preseason, playoffs (bracket band), a past season (summary and bracket)
    "next-season-preseason": View("next-season-preseason", f"season.html?league={LEAGUE}", _season("preseason")),
    "next-season-playoffs": View("next-season-playoffs", f"season.html?league={LEAGUE}", _season("playoffs")),
    "next-season-past": View("next-season-past", f"season.html?league={LEAGUE}&season=2024"),
    # History (history-page 4.14): Overview, the Record Book (teams and Players)
    "next-history-dynasty": View("next-history-dynasty", f"history.html?league={LEAGUE}"),
    "next-history-records": View("next-history-records", f"history.html?league={LEAGUE}&tab=records"),
    "next-history-players": View("next-history-players", f"history.html?league={LEAGUE}&tab=records&kind=players&mgr={RETIRED_ID}"),
    # History's Trades tab (history-page 4.14.9): the tab, redraft, one trade, the longest tree, How Trades Are Scored
    "next-history-trades": View("next-history-trades", f"history.html?league={LEAGUE}&tab=trades"),
    "next-history-trades-redraft": View("next-history-trades-redraft", "history.html?league=redraft&tab=trades"),
    "next-history-trade": View("next-history-trade", f"history.html?league={LEAGUE}&tab=trades&trade={NEXT_TRADE}"),
    "next-history-tree": View("next-history-tree", f"history.html?league={LEAGUE}&tab=trades&trade={TRADE}&view=tree&side={TRADE_UID}"),
    "next-trades-scored": View("next-trades-scored", f"trades-scored.html?league={LEAGUE}"),
    # History's Drafts tab (history-page 4.14.10): this season's rookie draft, redraft, an earlier rookie draft with
    # picks selected, the Table, How Drafts Are Graded
    "next-history-drafts": View("next-history-drafts", f"history.html?league={LEAGUE}&tab=drafts"),
    "next-history-drafts-redraft": View("next-history-drafts-redraft", "history.html?league=redraft&tab=drafts"),
    "next-history-drafts-earlier": View("next-history-drafts-earlier", f"history.html?league={LEAGUE}&tab=drafts&draft=2023&picks=1.01,2.11"),
    "next-history-drafts-table": View("next-history-drafts-table", f"history.html?league={LEAGUE}&tab=drafts&draft=2023&dview=table"),
    "next-drafts-graded": View("next-drafts-graded", f"drafts-graded.html?league={LEAGUE}"),
    # Season's detail pages (season-page 1.6.4.1, 1.6.7.1)
    "next-schedule": View("next-schedule", f"schedule.html?league={LEAGUE}"),
    "next-schedule-swap": View("next-schedule-swap", f"schedule.html?league={LEAGUE}&view=swap"),
    "next-preseason": View("next-preseason", f"preseason.html?league={LEAGUE}&season=2025"),
    "next-preseason-current": View("next-preseason-current", f"preseason.html?league={LEAGUE}"),
    "next-preseason-redraft": View("next-preseason-redraft", "preseason.html?league=redraft&season=2025"),
    # The method pages (odds-calibration 7.9.3, pick-values-page 8.3.6)
    "next-calibration": View("next-calibration", f"calibration.html?league={LEAGUE}", _method_ready),
    "next-pick-values": View("next-pick-values", f"pick-values.html?league={LEAGUE}", _method_ready),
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
    the games index and the week file changed to ``label`` so a test can see which copy the page shows."""
    games_index = json.loads((site_data / league / "games" / "index.json").read_text(encoding="utf-8"))
    for entry in games_index["weeks"]:
        if entry["week"] == week:
            entry["label"] = label
    week_file = f"{league}/games/week_{week:02d}.json"
    week_payload = json.loads((site_data / week_file).read_text(encoding="utf-8"))
    week_payload["label"] = label   # the Week page's title
    return {
        "generated_at": generated_at,
        "games": {"2099-01-KC@BUF": "in_progress"},
        "files": {
            f"{league}.json": json.loads((site_data / f"{league}.json").read_text(encoding="utf-8")),
            f"{league}/games/index.json": games_index,
            week_file: week_payload,
        },
    }


def new_bundle(page, relay, ctx):
    """The hot run writes a newer live bundle: the page swaps it in place."""
    relay.live = live_bundle(site_data(), LEAGUE, FINAL_WEEK, "Week 10 (live)")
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


UPDATE_STATES = (State("new data", new_data), State("new bundle", new_bundle), State("new version", new_version))


# -- the registry ------------------------------------------------------------------------------------

CONTROLS: tuple[Control, ...] = (
    # Every page (site-updates 5.3): new data, a newer live bundle and the new version note with its Refresh button
    Control("update check", "next-home", "body", UPDATE_STATES, regions=("#version-note",)),
    Control("update check (week)", "next-week-final", "body", UPDATE_STATES, regions=("#version-note",)),
    Control("version note refresh", "next-home", "#version-note button"),

    # Every page (next-site 9.9): links that open another page, and the season sheet
    Control("next brand", "next-home", "a.brand"),
    Control("next tabs", "next-home", "a.tab-link"),
    Control("next tab bar", "next-home", "a.bar-link"),
    Control("next league switch", "next-home", "a.league-link"),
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
    # the leaders strip on every page at 1000 px and wider (next-site 9.9.12): the list moves inside its window;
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

"""Manager names link to the club page on every /next/ page (next-site 9.9.11 and 9.9.11.1; next-managers-a
design.md, decision 8). A page writes a name as ``<span data-manager="user id">``; site/next/names.js turns it
into a link once it is in the page, by the rules Player names follow (9.9.10)."""

from __future__ import annotations

from tests.layout.controls import LEAGUE
from tests.layout.managers_states import current_ids, manager, name_of
from tests.layout.player_states import running_back

WIDE, PHONE = 1280, 390
STATE = """() => { const all = [...document.querySelectorAll('[data-manager]')];
  const league = new URLSearchParams(location.search).get('league');
  return { names: all.length,
    links: all.filter((e) => e.tagName === 'A' && e.classList.contains('mg-link') && e.getAttribute('href').startsWith('managers.html?') && e.getAttribute('href').includes('manager=' + encodeURIComponent(e.dataset.manager))).length,
    taps: all.filter((e) => e.tagName === 'SPAN' && e.classList.contains('nm-go') && e.closest('a[href]')).length,
    plain: all.filter((e) => e.tagName === 'SPAN' && e.classList.contains('nm-plain') && e.closest('button, summary, [role="button"]')).length,
    nested: document.querySelectorAll('a a').length, empty: all.filter((e) => !e.dataset.manager || !e.textContent.trim()).length,
    wrongLeague: all.filter((e) => e.tagName === 'A' && !e.getAttribute('href').includes('league=' + league)).length }; }"""
# (page, a selector to wait for, the least Manager names it must hold)
PAGES = (("next/index.html?league={league}", None, 2), ("next/week.html?league={league}", None, 2), ("next/week.html?league={league}&week=1&game=first", None, 2),
         ("next/season.html?league={league}", "#sn-standings .sn-mgr-static [data-manager]", 12), ("next/season.html?league={league}&season=2022", "#sn-standings .sn-mgr-static [data-manager]", 10),
         ("next/players.html?league={league}", ".ps-row .px-mgr-n", 10), ("next/players.html?league={league}&tab=positions", ".pp-mgr", 0), ("next/players.html?league={league}&tab=awards", None, 1),
         ("next/player.html?league={league}&id={player}", ".pf-own", 1), ("next/player.html?league={league}&id={player}&tab=against", "[data-against]", 3),
         ("next/history.html?league={league}", ".hs-row .hx-name", 12), ("next/history.html?league={league}&tab=trades", None, 0), ("next/history.html?league={league}&tab=drafts", None, 0),
         ("next/managers.html?league={league}&manager={manager}&tab=h2h", "tr.mh-tr", 10))


def test_manager_names_link(open_page):
    """9.9.11: at 700 px and wider every element that shows a Manager's name and holds the Manager's id is a link to the
    club page in the shown league (inside a card that is a link, a tap target; inside a button, plain); on a phone none is."""
    seen = 0
    for path, wait, least in PAGES:
        for league in (LEAGUE, "redraft"):
            if "season=2022" in path and league != LEAGUE:
                continue
            page, _ = open_page(path.format(league=league, player=running_back() if league == LEAGUE else "", manager=current_ids(league)[0]).replace("&id=&", "&id=x&"), WIDE)
            if "player.html" in path and league != LEAGUE:
                page.close()
                continue
            if wait:
                page.wait_for_selector(wait, state="attached", timeout=15000)
            page.wait_for_timeout(700)
            got = page.evaluate(STATE)
            assert got["links"] + got["taps"] + got["plain"] == got["names"] and got["nested"] == 0 and got["wrongLeague"] == 0 and got["empty"] == 0, (path, league, got)
            assert got["names"] >= least, (path, league, got)
            seen += got["names"]
            page.close()
    assert seen > 300
    # a name in the redraft Season standings opens that Manager's club page
    page, _ = open_page("next/season.html?league=redraft", WIDE)
    page.wait_for_selector("#sn-standings .sn-mgr-static a.mg-link")
    link = page.locator("#sn-standings .sn-mgr-static a.mg-link").first
    uid, shown = link.get_attribute("data-manager"), link.inner_text()
    assert shown == name_of("redraft")[uid] == manager(uid, "redraft")["name"]
    link.click()
    page.wait_for_selector(f"body[data-managers-ready='redraft-{uid}-overview']", state="attached", timeout=15000)
    assert "managers.html" in page.url and "league=redraft" in page.url and f"manager={uid}" in page.url and page.locator("h1.mg-name").inner_text() == shown
    # on a phone names are plain text: the club pages are reached through the Managers tab
    phone, _ = open_page(f"next/season.html?league={LEAGUE}", PHONE)
    phone.wait_for_selector("#sn-standings [data-manager]", state="attached")
    phone.wait_for_timeout(500)
    assert phone.locator("a.mg-link").count() == 0 and phone.locator("#sn-standings span[data-manager]").count() >= 12
    assert phone.locator(".bar-link[aria-current]").count() == 1 and phone.locator(".bar-link", has_text="Managers").count() == 1


def test_manager_names_in_linked_cards(open_page):
    """9.9.11.1: a Manager's name inside a card that is a link opens the club page; the rest of the card opens what it
    opened before."""
    for path, card in (("next/index.html", "a.home-card"), ("next/week.html", "a.game-card")):
        page, _ = open_page(f"{path}?league={LEAGUE}", WIDE)
        page.wait_for_selector(f"{card} [data-manager]", state="attached", timeout=15000)
        page.wait_for_timeout(500)
        name = page.locator(f"{card} span.nm-go[data-manager]").first
        assert name.evaluate("e => e.tagName") == "SPAN" and page.evaluate("document.querySelectorAll('a a').length") == 0
        uid = name.get_attribute("data-manager")
        href = name.evaluate("e => e.closest('a[href]').getAttribute('href')")
        name.click()
        page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{uid}-overview']", state="attached", timeout=15000)
        assert "managers.html" in page.url and f"manager={uid}" in page.url and f"league={LEAGUE}" in page.url
        page.go_back()
        page.wait_for_selector(f"{card} span.nm-go[data-manager]", state="attached", timeout=15000)
        rest = page.locator(f"{card}").first
        box = rest.bounding_box()
        page.mouse.click(box["x"] + box["width"] - 6, box["y"] + box["height"] - 6)      # a corner of the card, clear of the names
        page.wait_for_url(lambda url: href.split("?")[0] in url and "managers.html" not in url, timeout=15000)
        page.close()

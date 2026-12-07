"""Player names link to the profile on every /next/ page (next-site 9.9.10 to 9.9.10.2; next-players-b
design.md, decision 9). The names are turned into links by site/next/names.js once they are in the page."""

from __future__ import annotations

from tests.layout.controls import LEAGUE
from tests.layout.players_states import LONG_PLAYER, hub, install_players

WIDE, PHONE = 1280, 390
STATE = """() => { const all = [...document.querySelectorAll('.nm[data-player]')];
  return { names: all.length, links: all.filter((e) => e.tagName === 'A' && e.classList.contains('nm-link') && e.getAttribute('href').includes('id=' + encodeURIComponent(e.dataset.player))).length,
    taps: all.filter((e) => e.tagName === 'SPAN' && e.classList.contains('nm-go') && e.closest('a[href]')).length, plain: all.filter((e) => e.tagName === 'SPAN' && e.classList.contains('nm-plain') && e.closest('button, summary, [role="button"]')).length, nested: document.querySelectorAll('a a').length,
    wrongLeague: all.filter((e) => e.tagName === 'A' && !e.getAttribute('href').includes('league=' + new URLSearchParams(location.search).get('league'))).length }; }"""
PAGES = (("next/players.html?league={league}", ".ps-row .nm"), ("next/players.html?league={league}&tab=positions", ".pp-name"), ("next/history.html?league={league}", ".ht-name"),
         ("next/history.html?league={league}&tab=trades", ".tl-asset"), ("next/history.html?league={league}&tab=drafts", None),
         ("next/history.html?league={league}&tab=records&kind=players", ".rb-pname"), ("next/index.html?league={league}", None), ("next/week.html?league={league}", None),
         ("next/season.html?league={league}", None))


def test_player_names_link(open_page):
    """9.9.10: on every /next/ page, each element that shows a Player's name and holds his id is a link to his
    profile in the shown league (or, inside a card that is a link, a tap target: 9.9.10.1), and no link holds a link."""
    seen = 0
    for path, wait in PAGES:
        for league in (LEAGUE, "redraft"):
            page, _ = open_page(path.format(league=league), WIDE)
            if wait:
                page.wait_for_selector(wait, state="attached", timeout=15000)
            page.wait_for_timeout(600)
            got = page.evaluate(STATE)
            assert got["links"] + got["taps"] + got["plain"] == got["names"] and got["nested"] == 0 and got["wrongLeague"] == 0, (path, league, got)
            assert not wait or got["links"] + got["taps"] > 0, (path, league, got)      # a trade row is itself a link: its names are tap targets
            seen += got["names"]
            page.close()
    assert seen > 200
    page, _ = open_page("next/players.html?league=redraft", WIDE)
    page.wait_for_selector(".ps-row a.nm-link")
    first = max(hub(league="redraft")["players"], key=lambda p: p["war"])
    link = page.locator(".ps-row a.nm-link").first
    assert link.inner_text() == first["name"] and link.get_attribute("data-player") == first["id"]
    link.click()
    page.wait_for_selector("h1.pf-name")
    assert page.locator("h1.pf-name").inner_text() == first["name"] and "league=redraft" in page.url and f"id={first['id']}" in page.url
    phone, _ = open_page("next/players.html?league=redraft&tab=standings", PHONE)                # on a phone names are plain text
    phone.wait_for_selector(".ps-item .nm")
    phone.wait_for_timeout(400)
    assert phone.locator("a.nm-link").count() == 0 and phone.locator(".ps-item span.nm[data-player]").count() >= 10
    before = phone.url
    phone.locator(".ps-item span.nm[data-player]").first.click()
    phone.wait_for_timeout(200)
    assert phone.url == before
    page.go_back()
    page.wait_for_selector(".ps-row a.nm-link")
    # the line under a chart that names a dot's Player links to him
    page.locator("[data-read='steady']").wait_for(state="attached")
    page.locator("[data-chart='steady'] circle.pc-dot").first.click(force=True)
    who = page.locator("[data-read='steady'] a.nm-link")
    assert who.count() == 1 and page.locator("[data-read='steady']").inner_text().startswith(who.inner_text() + ", ")
    assert "player.html" in who.get_attribute("href") and "league=redraft" in who.get_attribute("href")
    pos, _ = open_page("next/players.html?league=redraft&tab=positions", WIDE)
    pos.wait_for_selector(".pp-card .pp-dot")
    pos.locator(".pp-card .pp-dot").first.click(force=True)
    assert pos.locator(".pp-card .pc-read a.nm-link").count() == 1


def test_names_in_linked_cards(open_page):
    """9.9.10.1: a name inside a card that is itself a link opens the profile; the rest of the card opens the card's
    own view; the name is not made a link inside the link."""
    pid = max(hub()["players"], key=lambda p: p["war"])["id"]
    page, _ = open_page(f"next/players.html?league={LEAGUE}", WIDE)
    page.wait_for_selector(".ps-row a.nm-link")
    page.evaluate("""(pid) => document.getElementById('main').insertAdjacentHTML('afterbegin',
      `<a id="t-card" href="season.html?league=dynasty" style="display:flex;gap:24px;padding:20px"><span class="nm" data-player="${pid}">A Player</span><span id="t-rest">the rest of the card</span></a>`)""", pid)
    page.wait_for_timeout(100)
    name = page.locator("#t-card .nm")
    assert name.evaluate("e => e.tagName") == "SPAN" and "nm-go" in name.get_attribute("class") and page.locator("#t-card a").count() == 0
    name.click()
    page.wait_for_selector("h1.pf-name")
    assert f"id={pid}" in page.url and "player.html" in page.url and f"league={LEAGUE}" in page.url
    page.go_back()
    page.wait_for_selector(".ps-row a.nm-link")
    page.evaluate("""() => document.getElementById('main').insertAdjacentHTML('afterbegin',
      '<a id="t-card" href="season.html?league=dynasty" style="display:flex;gap:24px;padding:20px"><span class="nm" data-player="x">A Player</span><span id="t-rest">the rest of the card</span></a>')""")
    page.locator("#t-rest").click()
    page.wait_for_url("**/season.html**")
    # the real cards that are links: no link inside a link on Home and Week, whatever they hold
    for path in ("next/index.html", "next/week.html"):
        real, _ = open_page(f"{path}?league={LEAGUE}", PHONE)
        real.wait_for_timeout(800)
        assert real.evaluate("document.querySelectorAll('a a').length") == 0


def test_linked_names_fit(open_page):
    """9.9.10.2: a linked name still follows the name standard: the short form when the full name does not fit, the full
    name in the tooltip, never cut off; and it still opens the profile."""
    page, _ = open_page(f"next/players.html?league={LEAGUE}&tab=standings", 768)
    install_players(page, "longest", wide=True)
    page.wait_for_selector(".ps-row a.nm-link")
    link = page.locator(".ps-row a.nm-link").first
    text = link.inner_text()
    assert text in (LONG_PLAYER, "M. Valdes-Scantling") and link.get_attribute("title") == LONG_PLAYER and link.get_attribute("data-full") == LONG_PLAYER
    cut = link.evaluate("e => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect().width - e.getBoundingClientRect().width; }")
    assert cut <= 0.5 or "is-wrap" in link.get_attribute("class")
    wide_page, _ = open_page(f"next/players.html?league={LEAGUE}", WIDE)
    wide_page.wait_for_selector(".ps-row a.nm-link")
    assert wide_page.locator(".ps-row a.nm-link").first.inner_text() == max(hub()["players"], key=lambda p: p["war"])["name"]       # room for it: the full name
    assert link.get_attribute("href").startswith("player.html?") and "id=" in link.get_attribute("href")

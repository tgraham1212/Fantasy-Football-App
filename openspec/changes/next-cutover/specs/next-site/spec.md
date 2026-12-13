## ADDED Requirements

### Requirement: 9.2 Fits a phone
Every page SHALL fit each tested phone width, down to 360 px, without the page scrolling sideways.

**Rationale:** Moved from league-odds-site by next-cutover; it now covers every page of the site.
**Traces to:** 9
**Verified by:** Test: `tests/layout/test_layout.py::test_control_keeps_the_layout`; Test: `tests/layout/test_layout.py::test_wide_fonts_do_not_scroll_sideways`

#### Scenario: Narrowest phone
- **WHEN** any page opens at 360 px
- **THEN** the page does not scroll sideways


### Requirement: 9.3 Public pages
Anyone with the link SHALL be able to view every page without signing in.

**Rationale:** Moved from league-odds-site by next-cutover.
**Traces to:** 9
**Verified by:** Inspection: the live site opened in a private browser window shows every page

#### Scenario: Private window
- **WHEN** a visitor opens any page in a private window
- **THEN** the page shows without a sign-in


### Requirement: 11.1 Static site
The site SHALL be static files, with no server code, no sign-in and no calls to Sleeper from the visitor's browser.

**Rationale:** Moved from league-odds-site by next-cutover.
**Traces to:** 11; 12
**Verified by:** Inspection: `site/` holds only HTML, CSS, JavaScript and data files, and its scripts fetch only `site/data/` and the relay

#### Scenario: Scripts fetch
- **WHEN** the site's scripts are inspected
- **THEN** they fetch only the site's data files and the relay


### Requirement: 11.1.1 Works without the relay
Every page SHALL show its published data when the refresh relay is not configured or does not answer.

**Rationale:** Moved from league-odds-site by next-cutover; its test now loads the site's pages.
**Traces to:** 11.1
**Verified by:** Test: `tests/layout/test_layout.py::test_older_bundle_and_relay_down_are_ignored`

#### Scenario: Relay down
- **WHEN** the relay does not answer
- **THEN** the page shows its published data


### Requirement: 9.9.13 Classic addresses forwarded
The site's root page SHALL open each classic address `#<league>/<page>/<extra>` as the page and address state listed for it in the forwarding table of `docs/next-site.md`, and any other classic address as that league's Home.

**Rationale:** Owner decision for next-cutover: forward old links, and the classic default (the Forecasts table) opens Home.
**Traces to:** 9.9; 9
**Verified by:** Test: `tests/layout/test_cutover.py::test_classic_addresses_forward`

#### Scenario: Classic Games week
- **WHEN** a visitor opens `/#dynasty/games/7`
- **THEN** the Week page opens with league dynasty and week 7

#### Scenario: Classic default
- **WHEN** a visitor opens `/#redraft`
- **THEN** Home opens for the redraft league


### Requirement: 9.9.13.1 Manager names in classic addresses
A classic Managers address SHALL open that Manager's club page when its name matches a directory or Sleeper name in the league, and the Managers wall otherwise.

**Traces to:** 9.9.13; 4.5.13
**Verified by:** Test: `tests/layout/test_cutover.py::test_classic_manager_address`

#### Scenario: Known name
- **WHEN** a visitor opens a classic Managers address with a current Manager's name
- **THEN** that Manager's club page opens

#### Scenario: Unknown name
- **WHEN** the name matches no Manager
- **THEN** the Managers wall opens


### Requirement: 9.9.14 Redesign addresses forwarded
A request for an address under `/next/` SHALL open the same page and query at the site root.

**Rationale:** Owner decision for next-cutover: forward both the classic and the `/next/` addresses.
**Traces to:** 9.9; 9
**Verified by:** Test: `tests/layout/test_cutover.py::test_next_addresses_forward`

#### Scenario: Bookmarked redesign page
- **WHEN** a visitor opens `/next/week.html?league=dynasty&week=7`
- **THEN** `/week.html?league=dynasty&week=7` opens


### Requirement: 9.9.15 Every link resolves
Every link, script, stylesheet and image reference in the deployed site SHALL resolve to a file in the deploy.

**Traces to:** 9.9; 9
**Verified by:** Test: `tests/test_site_links.py::test_every_reference_resolves`

#### Scenario: Moved files
- **WHEN** the site is built after the move to the root
- **THEN** no page refers to a missing file


### Requirement: 9.9.16 Classic site kept at a tag
The last classic site SHALL stay runnable from the git tag `classic-site-final`.

**Rationale:** Owner decision in the next-cutover explore: archive, not delete.
**Traces to:** 9.9; 10
**Verified by:** Inspection: `git checkout classic-site-final`, then `python -m ffapp build` and a local server show the classic Forecasts page

#### Scenario: Tag checked out
- **WHEN** the tag is checked out and built
- **THEN** the classic site runs locally


### Requirement: 9.9.16.1 Classic files in the archive folder
The classic site's files SHALL be kept under `archive/classic-site/`, outside the deploy and skipped by the site's scanners and tests.

**Traces to:** 9.9.16
**Verified by:** Test: `tests/test_next_site.py::test_classic_archive_outside_the_deploy`

#### Scenario: Deploy built
- **WHEN** the deploy uploads `site/`
- **THEN** no classic file is in it


### Requirement: 9.9.17 Open to search
No page SHALL carry a `noindex` robots tag.

**Rationale:** Replaces 9.9.1: the redesign was kept out of search only while it stood beside the classic site.
**Traces to:** 9.9; 9.3
**Verified by:** Test: `tests/test_next_site.py::test_pages_open_to_search`

#### Scenario: Any page
- **WHEN** any page's head is read
- **THEN** it has no noindex robots tag


## MODIFIED Requirements

### Requirement: 9.9 Redesigned site at the root
The redesigned site SHALL be served at the site root, each page at its own address, from one deploy of `site/`.

**Rationale:** The redesign replaced the classic site at the cutover (owner, 2026-12-13), so it takes the addresses visitors already use.
**Traces to:** 9; 10
**Verified by:** Test: `tests/test_next_site.py::test_pages_deploy_at_the_root`

#### Scenario: Deploy with both sites
- **WHEN** a deploy uploads `site/`
- **THEN** `/` serves Home and each of the other pages is served at `/<page>.html`, with no `/next/` folder


### Requirement: 9.9.3 Dark only
Every page SHALL draw in its one dark theme whatever the visitor's system colour preference.

**Rationale:** The redesign is dark only, so contrast is checked once, on dark surfaces.
**Traces to:** 9.9; 9.7
**Verified by:** Test: `tests/layout/test_next_shell.py::test_dark_whatever_the_preference`

#### Scenario: Light system preference
- **WHEN** a visitor whose system prefers light mode opens `/`
- **THEN** the page background has an OKLCH lightness of 0.17 (+/-0.03)


### Requirement: 9.9.4 Blue for better, red for worse
On every page, a value shown as better or worse than a reference SHALL be coloured blue (OKLCH hue 250, +/-10) when better and red (hue 25, +/-10) when worse, with grey at the reference.

**Traces to:** 9.9; 9.7
**Verified by:** Inspection: `site/tokens.css`, the diverging tokens and their use in `site/charts.js`

#### Scenario: WAR above and below replacement
- **WHEN** a chart shows a Player at +2.1 WAR and another at -1.4 WAR
- **THEN** the first bar is blue and the second red


### Requirement: 9.9.5 Fixed Manager colours
Each current Manager SHALL keep one colour on every page, league view and season, set once for the person in the Manager directory and chosen from 6 hues in 2 lightnesses, with no hue within 20 degrees of blue (250) or red (25), and former Managers shown in grey.

**Rationale:** Blue and red mean better and worse. Owner, 2026-12-08: one colour a person.
**Traces to:** 9.9; 9.7
**Verified by:** Test: `tests/test_next_site.py::test_manager_colours_fixed_and_clear_of_blue_and_red`

#### Scenario: Same Manager, two seasons
- **WHEN** a Manager appears in the 2024 and 2026 seasons
- **THEN** both show the colour set for that Manager in the Manager directory

#### Scenario: Same person, two leagues
- **WHEN** a person holds a roster in the dynasty league and in the redraft league
- **THEN** both leagues show that person in the same colour

#### Scenario: Manager left the league
- **WHEN** a former Manager appears in a past season
- **THEN** that Manager is drawn in grey


### Requirement: 9.9.5.1 Manager colour contrast
Every Manager colour SHALL have at least 3:1 contrast with the page and card backgrounds.

**Traces to:** 9.9.5; 9.7.1
**Verified by:** Test: `tests/test_colour_contrast.py::test_next_tokens_meet_contrast`

#### Scenario: Deep colour on a card
- **WHEN** a deep Manager colour is drawn as a line on a card
- **THEN** its contrast with the card is at least 3:1


### Requirement: 9.9.6 Six tabs
Every page SHALL show links to Home, Week, Season, Managers, Players and History, in that order, with the open tab marked as the current page.

**Traces to:** 9.9
**Verified by:** Test: `tests/layout/test_next_shell.py::test_six_tabs_in_order`

#### Scenario: Open the Season tab
- **WHEN** a visitor opens Season
- **THEN** the Season link is marked as the current page and the other five are links


### Requirement: 9.9.6.2 League switch
Every page SHALL offer a Dynasty and Redraft switch that opens the same tab for the other league, with the league in the page address.

**Traces to:** 9.9.6
**Verified by:** Test: `tests/layout/test_next_shell.py::test_league_switch_keeps_the_tab`

#### Scenario: Switch on Week
- **WHEN** a visitor on Dynasty's Week page picks Redraft
- **THEN** Redraft's Week page opens and a reload keeps Redraft


### Requirement: 9.9.8 One chart style
Charts SHALL take their colours, type and gridlines from the site's tokens.

**Traces to:** 9.9; 9.7
**Verified by:** Inspection: `site/charts.js`, every axis, grid and series colour read from the tokens

#### Scenario: New chart in a later change
- **WHEN** a later change adds a chart to a page
- **THEN** it uses the shared chart helpers and its colours come from the tokens


### Requirement: 9.9.9 Live from the NFL scoreboard
Every page SHALL mark the current week Live while the NFL scoreboard read by the last refresh shows a game in progress.

**Rationale:** One rule for Live everywhere on the redesign, from ESPN's game states rather than from rostered Players alone (owner 2026-11-29).
**Traces to:** 9.9; 5.3
**Verified by:** Test: `tests/layout/test_next_shell.py::test_live_from_the_scoreboard`

#### Scenario: Sunday 1 PM slate
- **WHEN** the current week file's scoreboard, read 2 minutes ago, shows 9 games in progress
- **THEN** Home's title, the timeline chip and the Week title all show Live

#### Scenario: Monday afternoon
- **WHEN** the scoreboard shows every game final or scheduled
- **THEN** no page shows Live


### Requirement: 9.9.10 Player names link to the profile
At 700 px and wider, on every page, a Player's name SHALL be a link to that Player's profile in the shown league.

**Rationale:** Owner decisions 2026-12-07: names link on Home, Week, Season, Players and History. Below 700 px they stay plain text: a link in every list row needs a 48 px tap area, which made the phone lists 11 to 34 percent taller.
**Traces to:** 9.9; 3.9
**Verified by:** Test: `tests/layout/test_next_player_links.py::test_player_names_link`

#### Scenario: Standings row
- **WHEN** a visitor at 1280 px picks a Player's name in the Players page standings of the redraft league
- **THEN** that Player's profile opens with `league=redraft`

#### Scenario: Every page
- **WHEN** each page is drawn with stored data at 1280 px
- **THEN** every element that shows a Player's name and holds his id is a link to his profile

#### Scenario: Phone
- **WHEN** the Players page is drawn at 390 px
- **THEN** no Player name is a link, and the profile is reached through Find a Player on a profile or from a wider screen


### Requirement: 9.9.11 Manager names link to the club page
At 700 px and wider, on every page, a Manager's name SHALL be a link to that Manager's club page in the shown league.

**Rationale:** Owner decision 2026-12-08: the rule Player names follow (9.9.10), so the club pages have a way in from every page. Below 700 px names stay plain text, for the reason given in 9.9.10.
**Traces to:** 9.9; 4.16
**Verified by:** Test: `tests/layout/test_next_manager_links.py::test_manager_names_link`

#### Scenario: Standings row
- **WHEN** a visitor at 1280 px picks a Manager's name in the Season page standings of the redraft league
- **THEN** that Manager's club page opens with `league=redraft`

#### Scenario: Every page
- **WHEN** each page is drawn with stored data at 1280 px
- **THEN** every element that shows a Manager's name and holds the Manager's id is a link to the club page

#### Scenario: Phone
- **WHEN** the Season page is drawn at 390 px
- **THEN** no Manager name is a link, and the club pages are reached through the Managers tab


### Requirement: 9.9.12 Leaders strip
At 1000 px and wider, every page SHALL show under its header a strip of the shown league's leaders file: each position's 5 leaders with rank, name and points, the positions in the order QB, RB, WR, TE, K, DEF.

**Rationale:** The owner's sports-channel ticker idea (2026-12-12, Design Pass Mockup); below 1000 px the strip is left off (owner 2026-12-12).
**Traces to:** 9.9; 6.4.3.1
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_strip_on_every_page`

#### Scenario: Season page at 1280 px
- **WHEN** a visitor opens Season in the dynasty league at 1280 px during week 14
- **THEN** a strip under the header lists 5 leaders each for QB, RB, WR, TE and DEF with their points

#### Scenario: Tablet
- **WHEN** a visitor opens any page at 768 px
- **THEN** no leaders strip shows


### Requirement: 9.9.5.3 Manager colours as text
Each Manager colour SHALL have a text tone with at least 4.5:1 contrast on the card and raised backgrounds, a deep colour raised to the lowest lightness, in steps of 0.01, that reaches it, hue and chroma kept.

**Rationale:** Owner 2026-12-12: names in their colours, not dots. Deep colours (lightness 0.535) fall below 4.5:1 as text; the tones land at 0.62 to 0.66.
**Traces to:** 9.9.5; 9.7
**Verified by:** Test: `tests/test_colour_contrast.py::test_manager_text_tones`

#### Scenario: A deep colour
- **WHEN** Willy's colour is the deep tone of hue 100
- **THEN** his name is written at lightness 0.64, chroma 0.13, hue 100, with at least 4.5:1 contrast on a card and on a raised row


## REMOVED Requirements

### Requirement: 9.9.1 Kept out of search
**Reason**: The site leaves noindex behind at the cutover: the pages are the site now.
**Migration**: Successor: 9.9.17 Open to search.

### Requirement: 9.9.2 Same data as the current site
**Reason**: There is no other site to share data with; 5.3.4 covers the live bundle on every page.
**Migration**: Successor: site-updates 5.3.4.

### Requirement: 9.9.2.1 New version note
**Reason**: There is no other site; 5.3.5 covers the new version note on every page.
**Migration**: Successor: site-updates 5.3.5.

## RENAMED Requirements

- FROM: `### Requirement: 9.9 Redesigned site beside the current one`
- TO: `### Requirement: 9.9 Redesigned site at the root`

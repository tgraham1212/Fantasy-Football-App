# Spec Delta

## ADDED Requirements

### Requirement: 9.9.10 Player names link to the profile
At 700 px and wider, on every `/next/` page, a Player's name SHALL be a link to that Player's profile in the shown league.

**Rationale:** Owner decisions 2026-12-07: names link on Home, Week, Season, Players and History. Below 700 px they stay plain text: a link in every list row needs a 48 px tap area, which made the phone lists 11 to 34 percent taller.
**Traces to:** 9.9; 3.9
**Verified by:** Test: `tests/layout/test_next_player_links.py::test_player_names_link`

#### Scenario: Standings row
- **WHEN** a visitor at 1280 px picks a Player's name in the Players page standings of the redraft league
- **THEN** that Player's profile opens with `league=redraft`

#### Scenario: Every page
- **WHEN** each `/next/` page is drawn with stored data at 1280 px
- **THEN** every element that shows a Player's name and holds his id is a link to his profile

#### Scenario: Phone
- **WHEN** the Players page is drawn at 390 px
- **THEN** no Player name is a link, and the profile is reached through Find a Player on a profile or from a wider screen

### Requirement: 9.9.10.1 Name inside a card that is a link
Where a Player's name sits inside a card that itself opens another view, picking the name SHALL open the profile, with every other part of the card still opening the card's own view.

**Rationale:** Home and Week game cards open a game. A link inside a link is invalid HTML and has no defined behaviour.
**Traces to:** 9.9.10
**Verified by:** Test: `tests/layout/test_next_player_links.py::test_names_in_linked_cards`

#### Scenario: Game card
- **WHEN** a visitor picks a Player's name on a Home game card
- **THEN** the profile opens, and picking the score on the same card opens the game

### Requirement: 9.9.10.2 Linked names keep the name standard
A linked Player name SHALL follow the Player name standard (9.8): full name, the short form only when the full name does not fit, the full name in the tooltip, and never cut off.

**Rationale:** Turning a name into a link changes its element, not its text; the fitting of 9.8 still applies.
**Traces to:** 9.9.10; 9.8
**Verified by:** Test: `tests/layout/test_next_player_links.py::test_linked_names_fit`

#### Scenario: Long name in a narrow row
- **WHEN** "Marquez Valdes-Scantling" is drawn as a link in a row too narrow for it
- **THEN** it reads "M. Valdes-Scantling" with the full name in its tooltip, and still opens his profile

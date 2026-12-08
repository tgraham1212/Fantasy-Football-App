# Spec Delta

## ADDED Requirements

### Requirement: 9.9.11 Manager names link to the club page
At 700 px and wider, on every `/next/` page, a Manager's name SHALL be a link to that Manager's club page in the shown league.

**Rationale:** Owner decision 2026-12-08: the rule Player names follow (9.9.10), so the club pages have a way in from every page. Below 700 px names stay plain text, for the reason given in 9.9.10.
**Traces to:** 9.9; 4.16
**Verified by:** Test: `tests/layout/test_next_manager_links.py::test_manager_names_link`

#### Scenario: Standings row
- **WHEN** a visitor at 1280 px picks a Manager's name in the Season page standings of the redraft league
- **THEN** that Manager's club page opens with `league=redraft`

#### Scenario: Every page
- **WHEN** each `/next/` page is drawn with stored data at 1280 px
- **THEN** every element that shows a Manager's name and holds the Manager's id is a link to the club page

#### Scenario: Phone
- **WHEN** the Season page is drawn at 390 px
- **THEN** no Manager name is a link, and the club pages are reached through the Managers tab

### Requirement: 9.9.11.1 Manager name inside a card that is a link
A Manager's name inside a card that is itself a link SHALL open the club page when picked, while the rest of the card opens what it opened before.

**Rationale:** A link cannot hold a link; the same rule as a Player's name in such a card (9.9.10.1). The Home and Week game cards are links to the game.
**Traces to:** 9.9.11
**Verified by:** Test: `tests/layout/test_next_manager_links.py::test_manager_names_in_linked_cards`

#### Scenario: Home game card
- **WHEN** a visitor at 1280 px picks a Manager's name on a Home game card
- **THEN** the club page opens, and picking the score opens the game

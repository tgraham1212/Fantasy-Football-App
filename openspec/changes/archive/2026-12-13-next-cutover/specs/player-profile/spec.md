## MODIFIED Requirements

### Requirement: 3.9 Player profile page
The page `/player.html` SHALL show one Player of the shown league, named by `id=` in the address, under a top bar with the tabs Profile, Game Log, League Journey, Against Managers and Compare, each a link.

**Rationale:** Owner decisions 2026-12-01 and 2026-12-07: every Player gets a profile drawn from a small data file; next-players-c opens the last three tabs.
**Traces to:** 3; 9.9.6
**Verified by:** Test: `tests/layout/test_next_player.py::test_profile_page`

#### Scenario: A running back
- **WHEN** a visitor opens `/player.html?league=dynasty&id=9221`
- **THEN** the page shows Jahmyr Gibbs with the Profile tab open and the six cards drawn

#### Scenario: Five tabs open
- **WHEN** the profile is shown
- **THEN** the tab row reads Profile, Game Log, League Journey, Against Managers and Compare, and picking each one shows that tab


### Requirement: 3.9.1.1 Unknown Player
When the address names no Player, or one with no profile file in the shown league, the page SHALL show a message saying so with a link to the Players page.

**Rationale:** A Player can have a profile in one league and none in the other; a stale link is told so.
**Traces to:** 3.9.1
**Verified by:** Test: `tests/layout/test_next_player.py::test_unknown_player`

#### Scenario: No such Player
- **WHEN** a visitor opens `/player.html?league=dynasty&id=nobody`
- **THEN** the page shows the message and the link, and no empty cards

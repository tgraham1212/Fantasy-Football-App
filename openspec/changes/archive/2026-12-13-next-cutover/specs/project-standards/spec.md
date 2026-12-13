## MODIFIED Requirements

### Requirement: 9.7.1 Colour contrast check
For the site's one dark mode, a test SHALL check each text colour token against its backgrounds at 4.5:1, and focus rings and chart lines against the page and card backgrounds at 3:1, naming both tokens and the ratio on failure.

**Rationale:** The redesign at `/next/` is dark only; the current site keeps both modes until the cutover.
**Traces to:** 9.7; 9
**Verified by:** Test: `tests/test_colour_contrast.py::test_next_tokens_meet_contrast`; Test: `tests/test_colour_contrast.py::test_next_check_names_site_tokens_and_ratio`

#### Scenario: Chart text too light
- **WHEN** a change sets chart axis text to a grey of 3.5:1 on cards in light mode
- **THEN** the check fails naming light mode, the two tokens and 3.5:1

#### Scenario: Redesign text too light
- **WHEN** a change sets a muted text token to 4.1:1 on the card background
- **THEN** the check fails naming the site, dark mode, the two tokens and 4.1:1


### Requirement: 9.8 Player name standard
Wherever the site shows a Player's name in a limited space, it SHALL show the full name, switching to first initial and last name ("A. St. Brown") only when the full name does not fit, a defence by its team nickname, with the full name in a tooltip and never cut off.

**Traces to:** 9
**Verified by:** Test: `tests/layout/test_next_player_links.py::test_linked_names_fit`; Test: `tests/layout/test_next_history_trades.py::test_names_fit`

#### Scenario: Name does not fit
- **WHEN** "Amon-Ra St. Brown" is wider than its space
- **THEN** "A. St. Brown" shows, with the full name on hover

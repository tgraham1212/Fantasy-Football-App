# Spec Delta

## MODIFIED Requirements

### Requirement: 9.7.1 Colour contrast check
For the current site in light and dark mode, and for the `/next/` site in its one dark mode, a test SHALL check each text colour token against its backgrounds at 4.5:1, and focus rings and chart lines against the page and card backgrounds at 3:1, naming the site, mode, both tokens and the ratio on failure.

**Rationale:** The redesign at `/next/` is dark only; the current site keeps both modes until the cutover.
**Traces to:** 9.7; 9
**Verified by:** Test: `tests/test_colour_contrast.py::test_colour_tokens_meet_contrast`; Test: `tests/test_colour_contrast.py::test_check_catches_dark_only_failure`; Test: `tests/test_colour_contrast.py::test_next_tokens_meet_contrast`

#### Scenario: Chart text too light
- **WHEN** a change sets chart axis text to a grey of 3.5:1 on cards in light mode
- **THEN** the check fails naming light mode, the two tokens and 3.5:1

#### Scenario: Redesign text too light
- **WHEN** a change sets a `/next/` muted text token to 4.1:1 on the card background
- **THEN** the check fails naming the `/next/` site, dark mode, the two tokens and 4.1:1

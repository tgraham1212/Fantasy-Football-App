# Spec Delta

## MODIFIED Requirements

### Requirement: 9.4 Layout check
A browser test SHALL load each page, including each `/next/` page, in Chromium at 360, 390, 414, 440, 768, 1000 and 1280 px, and in WebKit and Firefox at 440 and 1280 px, failing when a page scrolls sideways and naming the page, engine and width.

**Rationale:** Two widths for the other engines keep the code-push run under 20 minutes.
**Traces to:** 9; 9.5
**Verified by:** Test: `tests/layout/test_layout.py::test_wide_fonts_do_not_scroll_sideways`; Test: `tests/layout/test_layout.py::test_control_keeps_the_layout`

#### Scenario: Overflowing note
- **WHEN** a message under a button runs past the right edge at 1000 px
- **THEN** the layout check fails naming the page and the width

#### Scenario: Safari-only fault
- **WHEN** a pinned table column works in Chromium but drifts in WebKit at 440 px
- **THEN** the layout check fails naming WebKit and 440 px

#### Scenario: Redesign page at phone width
- **WHEN** the `/next/` Week page's timeline runs past the right edge at 360 px
- **THEN** the layout check fails naming the `/next/` Week page and 360 px

### Requirement: 9.4.4 Accessibility check
A browser test SHALL run axe-core's WCAG 2.2 A and AA rules on every page and its main views, in Chromium at a phone and a desktop width, in light and dark mode for the current site and in dark mode for each `/next/` page, failing on any violation not in a committed baseline and naming the rule, page, mode and element.

**Rationale:** The redesign at `/next/` has no light mode to check.
**Traces to:** 9.4; 9
**Verified by:** Test: `tests/layout/test_accessibility.py::test_accessibility_wcag_22_aa`

#### Scenario: Dark mode problem
- **WHEN** a button's label passes contrast in light mode but fails in dark mode
- **THEN** the accessibility check fails naming dark mode and the button

#### Scenario: Redesign tab bar
- **WHEN** a `/next/` tab bar link has no accessible name at 390 px
- **THEN** the accessibility check fails naming the `/next/` page, dark mode and the link

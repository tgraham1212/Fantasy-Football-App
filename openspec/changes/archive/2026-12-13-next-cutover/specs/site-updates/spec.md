## MODIFIED Requirements

### Requirement: 5.3.3 In-place data swap
When newer deployed data arrives under unchanged site code, the page SHALL redraw the open view in place, keeping the league, the state its address carries and the scroll position.

**Traces to:** 5.3; 9
**Verified by:** Test: `tests/layout/test_layout.py::test_data_swap_keeps_the_visitors_place`

#### Scenario: Live week update
- **WHEN** a cold run deploys while a visitor views week 11 with one card on Model and its lineups open
- **THEN** the cards show the new scores, week 11 is still selected, and that card is still on Model with its lineups open


### Requirement: 5.3.3.2 Week gone from the new data
When the new data no longer has the selected week, the page SHALL show its default week, as on a fresh load.

**Traces to:** 5.3.3
**Verified by:** Inspection: `site/week.js`, a missing week falls back to the index's current week

#### Scenario: A week that no longer exists
- **WHEN** the new data no longer has the selected week
- **THEN** the page shows its default week


### Requirement: 5.3.4.2 Updated time
The page's "Updated" time SHALL be the newer of the bundle's time and the static files' refresh time.

**Traces to:** 5.3.4
**Verified by:** Test: `tests/test_build_last_refresh.py::test_last_commit_time_is_the_commit_in_utc`; Inspection: `site/updates.js`, the time given to the refresh note is the newer of the two

#### Scenario: Bundle newer
- **WHEN** the bundle was written at 2:05 pm and the static files at 1:50 pm
- **THEN** the page says it was updated at 2:05 pm


### Requirement: 5.3.6 Place kept across reloads
The Week page's address SHALL carry the week and the open game, so that a reload or a shared link opens the same place.

**Traces to:** 5.3; 2.12.3.1
**Verified by:** Test: `tests/layout/test_layout.py::test_data_swap_keeps_the_visitors_place`

#### Scenario: Shared link
- **WHEN** a visitor opens a link to the Taco Tuesdays Games sub-tab at week 9
- **THEN** the page opens on Taco Tuesdays, Games, week 9


## REMOVED Requirements

### Requirement: 5.3.3.1 Updated note after a swap
**Reason**: The refresh note belonged to the dropped Refresh Data button (owner decision for next-cutover).
**Migration**: Successor: week-page 2.12.4.2 Time of the data.

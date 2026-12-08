# Spec Delta

## MODIFIED Requirements

### Requirement: 3.3.9.6.1 Club tiers
Each pair SHALL take the highest of the tiers Legend, Icon and Favorite whose rule it meets (3.3.9.6.1.5 to 3.3.9.6.1.7), each rule counted from the pair's seasons on the roster.

**Rationale:** Owner decision 2026-12-08: one club score cannot tell five average seasons from two great ones, so the tiers count seasons. The club score stays as a number.
**Traces to:** 3.3.9.6
**Verified by:** Test: `tests/test_roster_war.py::test_club_tiers`

#### Scenario: Score between cutoffs
- **WHEN** a pair's club score would have passed the Legend cutoff used before 2026-12-08 and it has two elite seasons in a dynasty league
- **THEN** it is an Icon: the club score no longer sets a tier

#### Scenario: Meets two rules
- **WHEN** a pair meets the Icon rule and the Favorite rule
- **THEN** it is an Icon

#### Scenario: Meets none
- **WHEN** a pair has one counted season with no elite season and no honour
- **THEN** it has no tier

### Requirement: 3.3.9.6.2 Club tier analysis
The tier rules SHALL come from an analysis reporting, for each candidate rule set, the pairs per tier in each league and for each Manager.

**Rationale:** Roadmap item: the tiers need an analysis before next-managers. Redone on 2026-12-08 for the season-count rules.
**Traces to:** 3.3.9.6; 3.3.9.6.1
**Verified by:** Analysis: `tools/club_tiers_analysis.py`, its report and the owner's approval recorded in `openspec/changes/next-managers-a/notes.md`

#### Scenario: Cutoffs chosen
- **WHEN** the analysis reports the tier counts and the Legends for each candidate rule set
- **THEN** the chosen rules are written into Calculations.txt section 31 and used by the build

## ADDED Requirements

### Requirement: 3.3.9.6.1.2 Counted season
A season SHALL count toward a pair's tier when the Player was on that Manager's matchup roster for at least half of the team's meaningful games that season.

**Rationale:** A week or two on a roster is not a season with the club. The share is the one the club score uses (3.3.9.6.3).
**Traces to:** 3.3.9.6.1; 3.3.9.6.3
**Verified by:** Test: `tests/test_roster_war.py::test_counted_seasons`

#### Scenario: Traded in Week 10
- **WHEN** a Player joins a roster for 6 of its 15 meaningful games
- **THEN** that season is not counted for the pair, and a Player there for 8 of 15 has it counted

### Requirement: 3.3.9.6.1.3 Elite and solid seasons
A counted season with positive roster WAR SHALL be solid when the Player's rank at his position by season WAR is within the league's starting spots for the position, and elite when it is within the top third of them (rounded down) or he made an All-Fantasy Team or won MVP for that Manager.

**Rationale:** Owner decision 2026-12-08: the top third of starting spots is fair across positions.
**Traces to:** 3.3.9.6.1; 3.7
**Verified by:** Test: `tests/test_roster_war.py::test_elite_and_solid_seasons`

#### Scenario: Running back
- **WHEN** a league starts two running backs on each of 12 teams and a back ranks 8th, then 9th
- **THEN** the first season is elite and solid, and the second is solid only

#### Scenario: Tight end
- **WHEN** a tight end ranks 5th in a league that starts one on each of 12 teams
- **THEN** the season is solid and not elite

### Requirement: 3.3.9.6.1.4 Great season
A counted season SHALL be great when it is elite, or the Player won MVP, a First Team place or Championship MVP for that Manager, or the team won the title with him in its starting lineup for at least half of his roster weeks.

**Rationale:** Owner's wording 2026-12-08: "great accomplishments (champion, MVP, All-Fantasy team)". One season counts once, however many honours it holds.
**Traces to:** 3.3.9.6.1; 3.7
**Verified by:** Test: `tests/test_roster_war.py::test_great_seasons`

#### Scenario: MVP and First Team in one season
- **WHEN** a Player wins MVP and a First Team place in the same season
- **THEN** the pair has one great season

### Requirement: 3.3.9.6.1.5 Legend
A pair SHALL be a Legend with at least 3 counted seasons and at least 3 elite seasons in a dynasty league, and at least 3 counted seasons and at least 2 elite seasons in a redraft league.

**Rationale:** Owner 2026-12-08: jersey retirement level, and rare. Few redraft Players stay three seasons.
**Traces to:** 3.3.9.6.1; 3.3.9.6.1.3
**Verified by:** Test: `tests/test_roster_war.py::test_legend_rule`

#### Scenario: Two elite seasons in five
- **WHEN** a dynasty pair has five counted seasons, two of them elite
- **THEN** it is not a Legend

### Requirement: 3.3.9.6.1.6 Icon
A pair SHALL be an Icon with at least 2 great seasons, or with a long stay, at least 2 solid seasons and roster WAR of at least 1.5 in dynasty and 1.0 in redraft, a long stay being 4 counted seasons in dynasty and 3 in redraft.

**Rationale:** Owner 2026-12-08: a long time as a good Player, or great accomplishments in a short time.
**Traces to:** 3.3.9.6.1; 3.3.9.6.1.4
**Verified by:** Test: `tests/test_roster_war.py::test_icon_rule`

#### Scenario: One MVP season
- **WHEN** a pair has one counted season, in which the Player won MVP
- **THEN** it is a Favorite, not an Icon

#### Scenario: A long stay just above zero
- **WHEN** a dynasty pair has five counted seasons, two of them solid, and 0.31 roster WAR
- **THEN** it is not an Icon

### Requirement: 3.3.9.6.1.7 Favorite
A pair SHALL be a Favorite with a long stay and roster WAR above zero, or with at least 2 counted seasons and an elite season, or with a season in which the Player won MVP, a First Team place or Championship MVP for that Manager.

**Rationale:** Owner 2026-12-08: the long-time utility Player, and Players on their way up.
**Traces to:** 3.3.9.6.1; 3.3.9.6.1.3
**Verified by:** Test: `tests/test_roster_war.py::test_favorite_rule`

#### Scenario: Five seasons around average
- **WHEN** a dynasty pair has five counted seasons and 0.31 roster WAR
- **THEN** it is a Favorite

#### Scenario: A title only
- **WHEN** a pair has one counted season, a title as a starter, and no elite season or honour of his own
- **THEN** it has no tier

### Requirement: 3.3.9.6.1.8 One step from a tier
For each pair that would reach a higher tier with one more elite season, the build SHALL write that tier with the pair.

**Rationale:** The club page names the Player nearest the next tier (4.16.4.3); with season-count rules "nearest" is one elite season away.
**Traces to:** 3.3.9.6.1; 4.16.4.3
**Verified by:** Test: `tests/test_roster_war.py::test_one_step_from_a_tier`

#### Scenario: Two elite seasons in four
- **WHEN** a dynasty Icon has four counted seasons, two of them elite
- **THEN** the pair is marked one elite season from Legend

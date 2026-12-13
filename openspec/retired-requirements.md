# Retired Requirements

Requirement IDs that are no longer in use (`project-standards` 10.6.1.1). An ID is never reused: when a requirement is cut, or takes a new ID because its primary parent changed, its old ID is listed here with the requirement's name, the date and the reason. Old commits, reviews and checklist entries then never point at the wrong requirement. The requirements check (`tests/test_requirements.py`) fails on any requirement that uses an ID listed here.

## Retired IDs

| ID | Requirement | Date | Reason |
|---|---|---|---|
| 3.9.13 | Tabs to come (`player-profile`) | 2026-12-07 | The three greyed-out tabs were built by next-players-c; the tab row is covered by 3.9 |
| 2.1.8 | Projected bracket (`games-page`) | 2026-12-13 | Moved to 1.1.8.4 in `playoff-odds-simulation` by next-cutover (its primary parent changed) |
| 2.1.8.1 | Pairing frequency (`games-page`) | 2026-12-13 | Moved to 1.1.8.4.1 in `playoff-odds-simulation` by next-cutover (its primary parent changed) |
| 2.1.8.3 | Toilet bowl (`games-page`) | 2026-12-13 | Moved to 1.1.8.4.2 in `playoff-odds-simulation` by next-cutover (its primary parent changed) |
| 1.3.7 | Bottom column (`league-odds-site`) | 2026-12-13 | Moved to 1.1.9.6 in `playoff-odds-simulation` by next-cutover (its primary parent changed) |
| 1.3.7.1 | Bottom column named in the data (`league-odds-site`) | 2026-12-13 | Moved to 1.1.9.6.1 in `playoff-odds-simulation` by next-cutover (its primary parent changed) |
| 4.2.5 | Vacant rosters hidden (`league-odds-site`) | 2026-12-13 | Moved to 4.3.2 in `manager-ratings` by next-cutover (its primary parent changed) |
| 4.2.6 | Inherited rosters (`league-odds-site`) | 2026-12-13 | Moved to 4.3.3 in `manager-ratings` by next-cutover (its primary parent changed) |
| 3.2.4 | Manager shown (`war-leaderboard-page`) | 2026-12-13 | Moved to 3.3.8.4 in `player-war` by next-cutover (its primary parent changed) |
| 3.2.6.1 | Stat totals (`war-leaderboard-page`) | 2026-12-13 | Moved to 3.3.8.5 in `player-war` by next-cutover (its primary parent changed) |
| 3.2.9 | Leaderboard data exported (`war-leaderboard-page`) | 2026-12-13 | Moved to 3.3.8.3 in `player-war` by next-cutover (its primary parent changed) |
| 3.2.9.1 | Export without WAR (`war-leaderboard-page`) | 2026-12-13 | Moved to 3.3.8.3.1 in `player-war` by next-cutover (its primary parent changed) |
| 2.1 | Games sub-tab (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.1 | Opens on the current week (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.1.1 | Week list (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.1.2 | Week arrows (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.2 | Card columns (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.3 | Team rows (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.3.1 | Forecast score (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.3.2 | Played score (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.3.3 | Score distributions (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.3.4 | Cards on a phone (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.3.5 | Win probability box on a phone (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.4 | Win probability fill (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.4.1 | Readable win probability (`games-page`) | 2026-12-13 | A contrast check on a classic colour token; the classic stylesheet leaves the deploy at the cutover. |
| 2.1.5 | Key players (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.5.1 | Full Lineup control (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.5.1.1 | Linked full lineups (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.6 | Not playing (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.6.1 | Reason shown (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.7 | Winner check (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.7.1 | Actual score on the chart (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.7.2 | Pre-week Forecast labelled (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.8.2 | Bye cards (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.9 | LIVE badge (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.9.1 | Still badge for reduced motion (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.10 | Points so far (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.11 | Player game status (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.11.1 | Final tag (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.12 | Win probability added shown (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.12.1 | Win probability added note (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.13 | Model and Actual views (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.13.1 | Opens on Actual (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.13.2 | Actual scores in both views (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.13.3 | Model view only before play (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.13.4 | Rebuilt view labelled (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.14 | Lineup choices shown (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.15 | Bench tag (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.15.1 | No win probability added in the model view (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.16 | Player rows (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.16.1 | Empty right-hand column (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.16.2 | Aligned points (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.16.3 | Lists on a phone (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.16.3.1 | Free agent on a phone (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.16.4 | Ruled-out Player (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.17 | Full lineups while games are on (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.18 | Impact-ranked key players (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.18.1 | Ties broken by position (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.18.2 | Full lineup in the model view (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.19 | Card chips (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 2.1.19.1 | Unofficial explained (`games-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7 | Draft tab (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.1 | Draft views (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.2 | Draft season picker (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.3 | Draft view and season in the URL (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.4 | Draft board (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.4.1 | Traded and kept picks on the board (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.4.2 | Grade switch (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.4.3 | Draft board on phones (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.5 | Draft table (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.5.1 | Steal or Reach in the Player column (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.5.2 | Position rank badges (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.5.3 | Traded picks in the table (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.5.4 | Sortable draft table (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.5.5 | Draft table on phones (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.6 | Grade colours (`league-draft-page`) | 2026-12-13 | A contrast check on a classic colour token; the classic stylesheet leaves the deploy at the cutover. |
| 4.9.7.6.1 | WAR colours (`league-draft-page`) | 2026-12-13 | A contrast check on a classic colour token; the classic stylesheet leaves the deploy at the cutover. |
| 4.9.7.7 | Managers card (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.8 | Draft measures explained (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.9 | Keeper Eligible matrix (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.7.9.1 | Keeper matrix on phones (`league-draft-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3 | Forecast table (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.1 | Standings order (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.2 | Manager cell (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.3 | Column alignment (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.4 | Narrow rating columns (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.5 | Projected record format (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.6 | Weekly change on hover (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.8 | Probability format (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.8.1 | Probability fill (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.8.1.1 | Readable fills (`league-odds-site`) | 2026-12-13 | A contrast check on a classic colour token; the classic stylesheet leaves the deploy at the cutover. |
| 1.3.9 | Grouped probability headers (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.10 | Sorting (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.10.1 | Sort state shown (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.10.2 | Sort keys (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.11 | Live Forecast in the table (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.11.1 | Live changes (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.3.12 | Freshness shown (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.4 | Forecast chart (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.4.1 | Chart uses as-of Forecasts (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.4.2 | Chart metric buttons (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.4.3 | Team colours (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.4.3.1 | Readable lines (`league-odds-site`) | 2026-12-13 | A contrast check on a classic colour token; the classic stylesheet leaves the deploy at the cutover. |
| 1.4.4 | Highlight a team (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 1.4.5 | Chart axis (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.1.3 | ELO change fill (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.2 | Rating chart (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.2.1 | Rating metrics (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.2.2 | Rating chart range (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.2.2.1 | Short history (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.2.3 | Manager colours (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.2.3.1 | Former Managers (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.2.4 | Highlight across charts (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.2.7 | End labels (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 9.1 | League pages (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 9.1.1 | Sub-tabs (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 9.1.1.1 | Sub-tab in the URL (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 9.1.1.2 | Sub-tab kept across leagues (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 9.2.1 | Pinned Manager column (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 9.2.1.1 | Manager names on one line (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 9.2.2 | Sub-tab strip on a phone (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 9.2.3 | Metric buttons on a phone (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 9.2.4 | Charts on a phone (`league-odds-site`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9 | League sub-tab (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.1 | Tab and view in the URL (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2 | Records views (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2.1 | Managers view (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2.1.1 | Champions table (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2.1.2 | All-time standings table (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2.1.2.1 | Former Managers (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2.1.3 | Record rows (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2.1.3.1 | Luck explained (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2.1.3.2 | Current season marker (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2.1.3.3 | Game tags (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2.1.3.4 | Lineup choices explained (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2.2 | Players view (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2.2.1 | Position filter (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.2.2.2 | Player games from this season (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.3 | Record pop-up (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.3.1 | Pop-up on phones (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.4 | Pictures with names (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.5 | Records on phones (`league-records-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9 | Trades tab (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.1 | History and Rankings views (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.2 | Trade filters (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.2.1 | History order (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.3 | History rows (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.3.1 | History list height (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.4 | Trade panel (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.4.1 | Trade sides (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.4.2 | Pick cards (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.5 | Trade tree view (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.5.1 | Desktop tree (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.5.1.1 | Tree lines (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.5.1.2 | Tree width (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.5.2 | Phone tree (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.6 | Rankings view (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.6.1 | A Manager's trades (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.7 | Manager colours (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.8 | Redraft trades (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.9 | Trades tab on phones (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.9.10 | Trades method note (`league-trades-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4 | Managers sub-tab (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.1 | Manager picker (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.1.1 | Manager in the URL (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.1.2 | Manager kept across leagues (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.2 | Manager names link to their page (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.3 | Team info bar (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.3.1 | Crest (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.3.2 | Banners (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.3.3 | Retired Manager's bar (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.3.4 | Form bars (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.3.4.1 | Form before week one (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.3.4.2 | Form for screen readers (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.4 | Season info bar (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.4.1 | Rivalry Week badge (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.4.2 | Projected top scorer (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.4.3 | Retired Manager's tiles (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.4.4 | Tile layout (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.4.5 | Tile text fits (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.4.6 | Last Result tile (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.4.7 | Tiles link to their source (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.4.8 | Tiles on a phone (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.5 | Player names on tiles and cards (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.6 | Roster card (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.6.1 | PPG chip colours (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.6.2 | Slot pills (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.6.3 | Status badges (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.6.4 | Roster points footer (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.6.5 | Keeper eligible badge (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.7 | Team History card (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.7.1 | History tab (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.7.2 | Head to Head tab (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.7.3 | Records tab (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.7.3.1 | All-time rank tag (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.7.4 | League History chart (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.7.4.1 | Current season on the chart (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.8 | Team News card (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.8.1 | Feature result picture (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.8.2 | Show more on a phone (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.9 | Moves card (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.9.1 | Moves season picker (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.9.2 | Moves filter (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.9.3 | FAAB meter (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.9.4 | Players block (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.10 | Move rows (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.10.1 | Moves list headers (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.10.2 | Overpay tag (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.10.3 | No games (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.10.4 | Trade blocks (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.10.5 | Moves text never cut (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.11 | Cards on desktop (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.11.1 | Cards on a phone (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.4.12 | Managers sub-tab accessible (`manager-pages`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 5.4.4 | Refresh button (`manual-refresh`) | 2026-12-13 | The Refresh Data button is dropped (owner decision for next-cutover). |
| 5.4.4.1 | Refresh note (`manual-refresh`) | 2026-12-13 | The Refresh Data button is dropped (owner decision for next-cutover). |
| 5.4.4.2 | Note keeps its space (`manual-refresh`) | 2026-12-13 | The Refresh Data button is dropped (owner decision for next-cutover). |
| 5.4.4.3 | Refresh that never lands (`manual-refresh`) | 2026-12-13 | The Refresh Data button is dropped (owner decision for next-cutover). |
| 9.9.1 | Kept out of search (`next-site`) | 2026-12-13 | The site leaves noindex behind at the cutover: the pages are the site now. |
| 9.9.2 | Same data as the current site (`next-site`) | 2026-12-13 | There is no other site to share data with; 5.3.4 covers the live bundle on every page. |
| 9.9.2.1 | New version note (`next-site`) | 2026-12-13 | There is no other site; 5.3.5 covers the new version note on every page. |
| 3.1 | Positions sub-tab (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.1 | Opens on the current season (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.1.1 | Season list (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.1.2 | Current season label (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.2 | Charts by position (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.2.1 | Two columns (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.2.2 | Shared row height (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.2.3 | Manager rows (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.2.3.1 | Long labels (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.2.4 | Points-per-game axis (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.3 | Row order (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.3.1 | Empty rows last (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.4 | Replacement line (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.5 | Player dots (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.5.1 | Shared Manager colours (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.6 | Taxi and injury markers (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.7 | Top player label (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.7.1 | Label inside the card (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.8 | Out-of-range values (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.9 | Overlapping dots (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.9.1 | Stable offsets (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.10 | Dot popup (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.10.1 | Status line (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.10.2 | Taxi line (`positional-rankings-page`) | 2026-12-13 | A contrast check on a classic colour token; the classic stylesheet leaves the deploy at the cutover. |
| 3.1.11 | Positions on a phone (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.1.12 | Data swapped in place (`positional-rankings-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.8 | Preseason tab (`preseason-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.8.1 | Preseason season picker (`preseason-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.8.2 | Preseason season in the URL (`preseason-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.8.3 | Preseason table (`preseason-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.8.3.1 | Share bars (`preseason-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.8.3.2 | Sortable preseason table (`preseason-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.8.3.3 | Preseason table on phones (`preseason-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.8.3.4 | Draft Strength column (`preseason-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.8.4 | Grade colours (`preseason-page`) | 2026-12-13 | A contrast check on a classic colour token; the classic stylesheet leaves the deploy at the cutover. |
| 4.9.8.5 | Grades explained (`preseason-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 5.3.3.1 | Updated note after a swap (`site-updates`) | 2026-12-13 | The refresh note belonged to the dropped Refresh Data button (owner decision for next-cutover). |
| 4.9.6 | Strength of Schedule tab (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.1 | Strength of Schedule views (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.2 | Season selector (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.3 | View and season in the URL (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.4 | Weekly Ranks table (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.4.1 | Week cell (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.4.2 | Weekly Ranks colours (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.4.3 | Forecast weeks (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.5 | Schedule Swap table (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.5.1 | Schedule Swap colours (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.6 | Cell text colour (`strength-of-schedule-page`) | 2026-12-13 | A contrast check on a classic colour token; the classic stylesheet leaves the deploy at the cutover. |
| 4.9.6.7 | Sortable columns (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.8 | Measures explained (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.9 | Pinned Manager column on phones (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.9.6.9.1 | Summary columns first on phones (`strength-of-schedule-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 4.7 | Team News stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.1 | Result and streak stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.2 | Record stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.3 | Forecast move stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.4 | Rivalry stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.5 | Injury stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.6 | Practice and depth chart stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.7 | Trending add stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.8 | WAR milestone stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.9 | Team of the Week (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.10 | Trade stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.11 | Big bid stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.12 | Pickup pays off (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.13 | Got away stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.14 | Outbid stories (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.15 | Moves stories per week (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.16 | Editable templates (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.17 | Story order (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.17.1 | Feature story (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.18 | Retired Managers' news (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.19 | Trending adds saved (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 4.7.19.1 | Trending failure (`team-news`) | 2026-12-13 | Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed. |
| 3.2 | Player WAR sub-tab (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.1 | Opens on the current season (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.1.1 | Season list (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.1.2 | Current season label (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.1.3 | Cut note (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.2 | Leaderboards (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.2.1 | Leaderboard columns (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.2.2 | Two columns (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.2.3 | Leaderboards on a phone (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.3 | All-Time modes (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.3.1 | Seasons by default (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.4.1 | Other holders on hover (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.4.2 | Unrostered Player (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.4.3 | Career Manager (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.5 | Expanded list (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.5.1 | One scroll area (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.5.2 | Pinned names on a phone (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.5.3 | Closing the overlay (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.6 | Position stat columns (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.7 | Expanded list sorting (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.8 | Calculation explained (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.8.1 | Worked example (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.8.2 | Missed weeks (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |
| 3.2.8.3 | No 2024 file (`war-leaderboard-page`) | 2026-12-13 | The classic page is retired at the cutover; the redesigned site at the root replaces it. |

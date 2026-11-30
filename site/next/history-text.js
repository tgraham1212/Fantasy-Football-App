/* Words on the History tab (history-page 4.14, docs/next-site.md). Every string carries a copy ID
   (site-copy.txt); history.js, history-overview.js and history-records.js only fill in names and numbers. */

export const H = {
  tabs: { overview: /*copy:NX-388*/"Overview", records: /*copy:NX-389*/"Record Book", trades: /*copy:NX-390*/"Trades", drafts: /*copy:NX-391*/"Drafts" },
  tabsLabel: /*copy:NX-392*/"History sections",
  champions: /*copy:NX-393*/"Champions",
  standings: /*copy:NX-394*/"All-Time Standings",
  leagueRecords: /*copy:NX-395*/"League Records",
  titles: /*copy:NX-396*/"Players With the Most Titles",
  recordBookLink: /*copy:NX-397*/"Record Book",
  championTag: /*copy:NX-398*/"Champion",
  inProgressTag: /*copy:NX-399*/"In progress",
  champLine: (w, l, pts) => /*copy:NX-400*/`${w}–${l}, ${pts} points`,
  runnerUp: (name) => /*copy:NX-401*/`Runner-up: ${name}`,
  last: (name) => /*copy:NX-402*/`Last: ${name}`,
  bestPlayer: (name, war) => /*copy:NX-403*/`Best Player: ${name}, ${war} WAR`,
  favourite: (pct) => /*copy:NX-404*/`Forecast favourite, ${pct} to win the title`,
  detailsOf: (season) => /*copy:NX-405*/`${season} details`,
  moreOf: (name) => /*copy:NX-406*/`More about ${name}`,
  titleCount: (n) => n === 1 ? /*copy:NX-407*/"1 title" : /*copy:NX-408*/`${n} titles`,
  finishes: (a, b, c) => /*copy:NX-409*/`${a} first, ${b} second and ${c} third place finishes`,
  recWeek: (name, week, season) => /*copy:NX-476*/`${name}, week ${week}, ${season}`,
  recOver: (a, b, season) => /*copy:NX-477*/`${a} over ${b}, ${season}`,
  recPlayer: (player, mgr, season) => /*copy:NX-478*/`${player} for ${mgr}, ${season}`,
  aFreeAgent: /*copy:NX-479*/"a free agent",
};

export const COL = {
  rank: /*copy:NX-410*/"Rank",
  manager: /*copy:NX-411*/"Manager",
  seasons: /*copy:NX-412*/"Seasons",
  record: /*copy:NX-413*/"Record",
  pct: /*copy:NX-414*/"Win %",
  finishes: /*copy:NX-415*/"Finishes",
  playoffs: /*copy:NX-416*/"Playoffs",
  diff: /*copy:NX-417*/"Points Diff",
  value: /*copy:NX-418*/"Value",
};

/* Record Book categories (4.14.6, 4.14.6.1); the keys are the records.json list keys. */
export const CAT = {
  high_team: /*copy:NX-419*/"Highest score",
  low_team: /*copy:NX-420*/"Lowest score",
  blowout: /*copy:NX-421*/"Biggest blowout",
  closest: /*copy:NX-422*/"Closest game",
  high_loss: /*copy:NX-423*/"Highest losing score",
  low_win: /*copy:NX-424*/"Lowest winning score",
  high_matchup: /*copy:NX-425*/"Highest combined",
  low_matchup: /*copy:NX-426*/"Lowest combined",
  best_games: /*copy:NX-427*/"Best game",
  season_war: /*copy:NX-428*/"Best season WAR",
  career_war: /*copy:NX-429*/"Career WAR",
  career: /*copy:NX-430*/"Career points",
  bench_games: /*copy:NX-431*/"Best game on a bench",
  championships: /*copy:NX-432*/"Most titles",
  bestPlayerGame: /*copy:NX-433*/"Best Player game",
};

export const RB = {
  teams: /*copy:NX-434*/"Teams",
  players: /*copy:NX-435*/"Players",
  kindLabel: /*copy:NX-436*/"Record type",
  allSeasons: /*copy:NX-437*/"All seasons",
  seasonLabel: /*copy:NX-438*/"Seasons",
  manager: /*copy:NX-439*/"Manager",
  everyone: /*copy:NX-440*/"Everyone",
  position: /*copy:NX-441*/"Position",
  allPositions: /*copy:NX-442*/"All",
  category: /*copy:NX-443*/"Category",
  top25: /*copy:NX-444*/"Top 25",
  showAll: /*copy:NX-445*/"Show all 25",
  top25Of: (cat) => /*copy:NX-446*/`${cat}: top 25`,
  close: /*copy:NX-447*/"Close",
  newWeek: /*copy:NX-448*/"New this week",
  allSeasonsNote: /*copy:NX-449*/"All seasons",
  empty: /*copy:NX-452*/"No entries yet.",
  freeAgent: /*copy:NX-453*/"Free agent",
  week: (w, season) => /*copy:NX-454*/`Wk ${w} ${season}`,
  versus: (when, opp) => /*copy:NX-455*/`${when} vs ${opp}`,
  others: (n) => n === 1 ? /*copy:NX-456*/"and 1 other" : /*copy:NX-457*/`and ${n} others`,
  span: (first, last) => first === last ? String(first) : /*copy:NX-458*/`${first} to ${last}`,
  careerLine: (games, ppg) => /*copy:NX-459*/`${games} games, ${ppg} per game`,
};

/* The former Manager card (4.14.5) */
export const CARDT = {
  former: /*copy:NX-461*/"Former Manager",
  seasons: (first, last, n) => n === 1 ? /*copy:NX-462*/`${first}, 1 season` : /*copy:NX-463*/`${first} to ${last}, ${n} seasons`,
  record: (w, l, pct) => /*copy:NX-464*/`${w}–${l} (${pct})`,
  playoffs: (n) => n === 1 ? /*copy:NX-465*/"Made the playoffs once" : n ? /*copy:NX-466*/`Made the playoffs ${n} times` : /*copy:NX-467*/"Never made the playoffs",
  diff: /*copy:NX-468*/"Points difference",
  lastPlaces: (n) => n === 1 ? /*copy:NX-469*/"Finished last once" : n ? /*copy:NX-470*/`Finished last ${n} times` : /*copy:NX-471*/"Never finished last",
  best: (name, war) => /*copy:NX-472*/`Best Player: ${name}, ${war} WAR on the roster`,
  held: /*copy:NX-473*/"League records held",
  heldNone: /*copy:NX-474*/"No league records.",
  finishes: /*copy:NX-475*/"Finishes",
  lastPlace: /*copy:NX-480*/"Last place",
};

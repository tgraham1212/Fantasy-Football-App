/* Words on History's Drafts tab (history-page 4.14.10, docs/next-site.md). Every string carries a copy ID
   (site-copy.txt); history-drafts.js and history-draft-charts.js only fill in names and numbers. */

export const DR = {
  noDrafts: /*copy:NX-602*/"No drafts on record yet.",
  titleRookie: (season) => /*copy:NX-603*/`${season} Rookie Draft`,
  titleRedraft: (season) => /*copy:NX-604*/`${season} Draft`,
  draft: /*copy:NX-605*/"Draft",
  manager: /*copy:NX-606*/"Manager",
  everyone: /*copy:NX-607*/"All Managers",
  viewLabel: /*copy:NX-608*/"Show the draft as",
  board: /*copy:NX-609*/"Board",
  table: /*copy:NX-610*/"Table",
  gradedLink: /*copy:NX-611*/"How drafts are graded",

  /* what the shading means, by state (4.14.10.2, 4.14.10.3) */
  legendSteal: /*copy:NX-612*/"Steal",
  legendReach: /*copy:NX-613*/"Reach",
  legendAbove: /*copy:NX-614*/"Above",
  legendBelow: /*copy:NX-615*/"Below",

  /* pills (4.14.10.1, 4.14.10.1.2, 4.14.10.3, 4.14.10.3.1) */
  steal: /*copy:NX-616*/"Steal",
  reach: /*copy:NX-617*/"Reach",
  hit: /*copy:NX-618*/"Hit",
  bust: /*copy:NX-619*/"Bust",
  unlucky: /*copy:NX-620*/"Unlucky",
  keeper: /*copy:NX-621*/"Keeper",
  unluckyTip: (games, possible) => /*copy:NX-622*/`Played ${games} of his team's ${possible} games`,

  /* the pick cell (4.14.10.1, 4.14.10.1.1) */
  adp: (rank) => /*copy:NX-623*/`ADP ${rank}`,
  from: (name) => /*copy:NX-624*/`from ${name}`,
  fromTrade: (name) => /*copy:NX-625*/`Traded from ${name}: open the trade`,
  exp: (v) => /*copy:NX-626*/`exp ${v}`,
  slot: (v) => /*copy:NX-627*/`slot ${v}`,
  war: (v) => /*copy:NX-628*/`WAR ${v}`,
  boardScroll: /*copy:NX-629*/"Draft board, scrolls sideways",
  round: (n) => /*copy:NX-630*/`Round ${n}`,
  graphOf: (name, text) => /*copy:NX-631*/`${name}, WAR against expected: ${text}`,
  graphPoint: (season, gap) => /*copy:NX-632*/`${gap} after ${season}`,
  selectPick: (label, name) => /*copy:NX-633*/`${label} ${name}: add to the chart`,
  unselectPick: (label, name) => /*copy:NX-634*/`${label} ${name}: remove from the chart`,

  /* measure explanations (4.14.10.12) */
  helpDay: /*copy:NX-635*/"Steal and Reach",
  helpDayShort: /*copy:NX-636*/"Steal, Reach",
  helpDayRookie: /*copy:NX-637*/"Draft day against ADP. A Steal went 6 or more picks later than the Player's ADP rank among this draft's Players; a Reach went 6 or more earlier.",
  helpDayRedraft: /*copy:NX-638*/"Draft day against ADP. A Steal went 12 or more picks later than the Player's ADP; a Reach went 12 or more earlier.",
  helpResult: /*copy:NX-639*/"Hit and Bust",
  helpResultShort: /*copy:NX-640*/"Hit, Bust",
  helpResultRookie: /*copy:NX-641*/"A Hit is 1.0 WAR or more above expected over the pick's first three seasons; a Bust is 1.0 or more below. Unlucky replaces Bust when the Player missed more than half of his team's games injured.",
  helpResultRedraft: /*copy:NX-642*/"A Hit is 0.75 WAR or more above the draft slot's usual WAR that season; a Bust is 0.75 or more below. Unlucky replaces Bust when the Player missed more than half of his team's games injured.",
  helpGap: /*copy:NX-643*/"WAR against expected",
  helpGapShort: /*copy:NX-644*/"vs expected",
  helpGapRookie: /*copy:NX-645*/"The Player's WAR since the draft, on any roster, minus what picks in that round and third of the round have earned by the same point. A season in progress counts by the weeks played.",
  helpGapRedraft: /*copy:NX-646*/"The Player's WAR this season, on any roster, minus what picks around that draft slot have averaged in this league. A season in progress counts by the weeks played.",

  /* the Table (4.14.10.5) */
  colPick: /*copy:NX-647*/"Pick",
  colPlayer: /*copy:NX-648*/"Player",
  colAdp: /*copy:NX-649*/"ADP Rank",
  colDay: /*copy:NX-650*/"Draft Day",
  colWar: /*copy:NX-651*/"WAR",
  colExpected: /*copy:NX-652*/"Expected",
  colSlot: /*copy:NX-653*/"Slot WAR",
  colGap: /*copy:NX-654*/"Difference",
  colResult: /*copy:NX-655*/"Result",
  colGames: /*copy:NX-656*/"Games",
  colAfter: (season) => /*copy:NX-657*/`After ${season}`,
  colCareer: /*copy:NX-658*/"Career WAR",
  sortBy: (col) => /*copy:NX-659*/`Sort by ${col}`,
  tableScroll: /*copy:NX-660*/"Draft table, scrolls sideways",

  /* the chart of selected picks (4.14.10.6) */
  selected: /*copy:NX-661*/"Selected Picks Against Expected",
  selectHint: /*copy:NX-662*/"Select picks on the board to compare them here, up to six.",
  selectFull: /*copy:NX-663*/"Six picks is the most. Remove one to add another.",
  clear: /*copy:NX-664*/"Clear",
  remove: (label) => /*copy:NX-665*/`Remove ${label}`,
  hitLine: /*copy:NX-666*/"Hit line",
  bustLine: /*copy:NX-667*/"Bust line",
  atDraft: /*copy:NX-668*/"Draft",
  chartOf: (n) => /*copy:NX-669*/`${n} selected picks: WAR minus expected WAR after each season, with the Hit and Bust lines`,

  /* draft day against the result (4.14.10.7) */
  dayResult: /*copy:NX-670*/"Draft Day Against the Result",
  axisDay: /*copy:NX-671*/"Picks later (+) or earlier (−) than ADP",
  axisResult: /*copy:NX-672*/"WAR against expected",
  axisResultSlot: /*copy:NX-673*/"WAR against slot WAR",
  quadStealHit: /*copy:NX-674*/"Steal and Hit",
  quadReachBust: /*copy:NX-675*/"Reach and Bust",
  dotOf: (label, name, mgr, day, gap) => /*copy:NX-676*/`${label} ${name}, ${mgr}: ${day} against ADP, ${gap} WAR`,
  scatterOf: (n) => /*copy:NX-677*/`${n} picks by ADP difference and WAR against expected`,

  /* Managers in the draft (4.14.10.8) */
  managersIn: (season) => /*copy:NX-678*/`Managers in the ${season} Draft`,
  colPicks: /*copy:NX-679*/"Picks",
  colSteals: /*copy:NX-680*/"Steals",
  colReaches: /*copy:NX-681*/"Reaches",
  colHits: /*copy:NX-682*/"Hits",
  colBusts: /*copy:NX-683*/"Busts",
  colUnlucky: /*copy:NX-684*/"Unlucky",
  colTotal: /*copy:NX-685*/"WAR vs Expected",
  colTotalSlot: /*copy:NX-686*/"WAR vs Slot",
  colPerPick: /*copy:NX-687*/"Per Pick",
  colBest: /*copy:NX-688*/"Best Pick",
  picksOf: (name) => /*copy:NX-689*/`Show ${name}'s picks`,

  /* draft classes (4.14.10.9) */
  classes: /*copy:NX-690*/"Draft Classes, Ranked",
  classesSub: /*copy:NX-691*/"Career WAR of each class's picks against expected",
  eachClass: /*copy:NX-692*/"Each Manager's Classes",
  eachClassSub: /*copy:NX-693*/"Career WAR against expected; the small number is the picks made",
  classBest: (label, name, gap) => /*copy:NX-694*/`Best: ${label} ${name} ${gap}`,
  colAll: /*copy:NX-695*/"All",
  openDraft: (season) => /*copy:NX-696*/`Open the ${season} draft`,

  /* all drafts, redraft (4.14.10.10) */
  allDrafts: /*copy:NX-697*/"All Drafts",
  colMeanAdp: /*copy:NX-698*/"Mean vs ADP",
  colMeanGap: /*copy:NX-699*/"Mean vs Slot",
  bestOf: (label, season, name) => /*copy:NX-700*/`${label}, ${season}: ${name}`,

  /* Keeper Eligible (4.14.10.11) */
  keepers: (season) => /*copy:NX-701*/`Keeper Eligible for ${season}`,
  keepersNotFinal: /*copy:NX-702*/"Not final until the season ends",
  rd: (round) => /*copy:NX-703*/`Rd ${round}`,
  noKeepers: /*copy:NX-704*/"None eligible",
  keptMark: /*copy:NX-728*/"K",
  keptLabel: /*copy:NX-729*/"kept this season",
  keeperTip: (name, pos, team, drafted, price) => /*copy:NX-730*/`${name}, ${pos} ${team}. Drafted in round ${drafted}. Price: a pick in round ${price}.`,
  keeperTipKept: (name, pos, team, drafted, price) => /*copy:NX-731*/`${name}, ${pos} ${team}. Drafted in round ${drafted} (kept this season). Price: a pick in round ${price}.`,
  keepersScroll: /*copy:NX-732*/"Keeper Eligible table, scrolls sideways",

  /* phone (4.14.10.13) */
  mapOf: (title, n) => /*copy:NX-705*/`${title}: ${n} picks, one square each, shaded as in the list below`,
  picksOfTitle: (name) => /*copy:NX-706*/`${name}'s Picks`,
};

/* Words on the Season tab (season-page 1.6, docs/next-site.md). Every string carries a copy ID
   (site-copy.txt); season.js and season-tables.js only fill in names and numbers. */

export const T = {
  title: (season) => /*copy:NX-296*/`${season} Season`,
  statusPlayed: (week, weeks, teams, first, last) => /*copy:NX-297*/`After week ${week} of ${weeks}. ${teams} make the playoffs, weeks ${first} to ${last}.`,
  statusPreseason: (weeks, teams) => /*copy:NX-298*/`Before week 1. ${weeks} regular-season weeks; ${teams} make the playoffs.`,
  statusPlayoffs: (week) => /*copy:NX-299*/`Playoffs, week ${week}.`,
  statusComplete: (champion) => /*copy:NX-300*/`Season complete. ${champion} won the title.`,
  statusPredraft: (next) => /*copy:NX-301*/`The ${next} draft is next. Until then, this is how last season ended.`,
  switchLabel: /*copy:NX-302*/"Season",
  standings: /*copy:NX-303*/"Standings",
  finalStandings: /*copy:NX-304*/"Final Standings",
  howGood: /*copy:NX-1831*/"How good are these Forecasts?",
  preseasonToNow: /*copy:NX-305*/"Preseason to Now",
  sos: /*copy:NX-306*/"Strength of Schedule",
  sosLink: /*copy:NX-307*/"Weekly ranks and schedule swap",
  seeds: /*copy:NX-308*/"Where Each Manager Finishes",
  weekByWeek: /*copy:NX-309*/"Week by Week",
  summary: (season) => /*copy:NX-310*/`How ${season} Ended`,
  bracketTitle: /*copy:NX-311*/"Playoff Bracket",
  recordsTitle: (season) => /*copy:NX-312*/`League Records Set in ${season}`,
  seasonRecordsTitle: (season) => /*copy:NX-381*/`${season} Season Records`,
  champion: (season) => /*copy:NX-313*/`${season} Champion`,
  championLine: (w, l, pts) => /*copy:NX-314*/`${w}-${l}, ${pts} points`,
  bestPlayer: (name, war) => /*copy:NX-315*/`Best Player: ${name}, ${war} WAR`,
};

/* Column headers (1.6.2, 1.6.4, 1.6.5) */
export const COL = {
  manager: /*copy:NX-316*/"Manager",
  record: /*copy:NX-317*/"Record",
  pf: /*copy:NX-318*/"For",
  pa: /*copy:NX-319*/"Against",
  elo: /*copy:NX-320*/"ELO",
  form: /*copy:NX-321*/"Form",
  grade: /*copy:NX-322*/"Preseason Grade",
  next: /*copy:NX-323*/"Next 3",
  firstGame: /*copy:NX-324*/"First Game",
  playoffs: /*copy:NX-326*/"Playoffs",
  bye: /*copy:NX-327*/"Bye",
  semis: /*copy:NX-328*/"Semis",
  final: /*copy:NX-329*/"Final",
  title: /*copy:NX-330*/"Title",
  tbTitle: /*copy:NX-378*/"TB Title",
  seed: (n) => /*copy:NX-331*/`Seed ${n}`,
  played: /*copy:NX-332*/"Played",
  toPlay: /*copy:NX-333*/"Still to Play",
  season: /*copy:NX-334*/"Season",
  week: (n) => /*copy:NX-335*/`W${n}`,
};

export const WORD = {
  historyCard: /*copy:NX-482*/"Club page",
  win: /*copy:NX-336*/"W",
  loss: /*copy:NX-337*/"L",
  tie: /*copy:NX-338*/"T",
  bye: /*copy:NX-339*/"Bye",
  locked: /*copy:NX-340*/"Seed locked",
  mostPoints: /*copy:NX-341*/"Most points",
  fewest: /*copy:NX-342*/"Fewest",
  won: /*copy:NX-343*/"Won",
  lost: /*copy:NX-344*/"Lost",
  champion: /*copy:NX-345*/"Champion",
  runnerUp: /*copy:NX-346*/"Runner-up",
  third: /*copy:NX-379*/"3rd Place",
  toilet: /*copy:NX-380*/"Toilet Bowl",
  open: (name) => /*copy:NX-347*/`Show the rest of ${name}'s row`,
};

/* A heat-table row's numbers, opened on phones by tapping the Manager (1.6.15.2) */
export const CELL = {
  week: (week, pts, result, opp) => /*copy:NX-349*/`Week ${week}: ${pts}, ${result} v ${opp}`,
  upcoming: (week, opp) => /*copy:NX-350*/`Week ${week}: plays ${opp}`,
  seed: (seed, share) => /*copy:NX-351*/`Seed ${seed}: ${share}`,
  share: (column, share) => /*copy:NX-352*/`${column}: ${share}`,
  resultWon: /*copy:NX-353*/"won",
  resultLost: /*copy:NX-354*/"lost",
  resultTied: /*copy:NX-355*/"tied",
};

/* The biggest climb under Preseason to now (1.6.3.1) */
export const climb = (name, grade, before, after) =>
  /*copy:NX-356*/`${name} was graded ${grade} in August, with a ${before} Playoff Forecast. They are at ${after} now.`;

/* The Draft and Preseason cards (1.6.7) */
export const CARD = {
  draft: (season) => /*copy:NX-357*/`${season} Draft`,
  draftText: /*copy:NX-358*/"The draft board with each pick's steal or reach and how it has played out so far.",
  draftLink: /*copy:NX-359*/"Open the draft",
  preseason: (season) => /*copy:NX-360*/`${season} Preseason Grades`,
  preseasonText: /*copy:NX-361*/"August's grades with the Forecast wins behind them, and how each one has held up.",
  preseasonLink: /*copy:NX-362*/"Open the preseason grades",
};

/* League record categories in the season summary (the same names as the League records tab) */
export const RECORD = {
  high_team: /*copy:NX-363*/"Highest Team Score",
  low_team: /*copy:NX-364*/"Lowest Team Score",
  high_matchup: /*copy:NX-365*/"Highest Matchup Score",
  low_matchup: /*copy:NX-366*/"Lowest Matchup Score",
  blowout: /*copy:NX-367*/"Biggest Blowout",
  closest: /*copy:NX-368*/"Closest Game",
  high_loss: /*copy:NX-369*/"Highest Score in a Loss",
  low_win: /*copy:NX-370*/"Lowest Score in a Win",
  most_points: /*copy:NX-371*/"Most Points",
  fewest_points: /*copy:NX-372*/"Fewest Points",
  best_record: /*copy:NX-373*/"Best Record",
  worst_record: /*copy:NX-374*/"Worst Record",
  best_game: /*copy:NX-375*/"Best Player Game",
  pos_game: (pos) => /*copy:NX-382*/`Best ${pos} Game`,
  league: /*copy:NX-383*/"League record",
  season: /*copy:NX-384*/"Season best",
};
export const playerRow = (label, player, value, manager, week) => /*copy:NX-385*/`${label}: ${player} ${value}${manager ? `, ${manager}` : ""}, week ${week}`;
export const recordRow = (label, name, value, week) =>
  week ? /*copy:NX-376*/`${label}: ${name}, ${value}, week ${week}` : /*copy:NX-377*/`${label}: ${name}, ${value}`;

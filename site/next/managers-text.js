/* Every piece of text on the Managers tab at /next/ (manager-club-page 4.16; site-copy.txt). */

export const DASH = "–";
export const ord = (n) => `${n}${n % 100 >= 11 && n % 100 <= 13 ? "th" : ({ 1: "st", 2: "nd", 3: "rd" })[n % 10] || "th"}`;
const plural = (n, one, many) => (Number(n) === 1 ? one : many);

export const T = {
  /* the page and the wall (4.16, 4.16.2) */
  title: /*copy:NX-1235*/"Managers",
  former: /*copy:NX-1236*/"Former Managers",
  unknownTitle: /*copy:NX-1237*/"Manager Not Found",
  unknown: /*copy:NX-1238*/"No Manager of this league has that address.",
  toWall: /*copy:NX-1239*/"All Managers",
  noData: /*copy:NX-1240*/"The Managers of this league are not on record yet.",
  wall: {
    record: /*copy:NX-1241*/"Record",
    playoffs: /*copy:NX-1242*/"Playoff Forecast",
    elo: /*copy:NX-1243*/"ELO",
    allTime: /*copy:NX-1244*/"All Time",
    form: /*copy:NX-1245*/"Last five results",
    place: (n) => /*copy:NX-1246*/`${ord(n)} place`,
    seasons: (first, last, n) => /*copy:NX-1247*/`${first === last ? first : `${first} to ${last}`} · ${n} ${plural(n, "season", "seasons")}`,
    open: (name) => /*copy:NX-1248*/`${name}: open the club page`,
  },
  results: { W: /*copy:NX-1249*/"W", L: /*copy:NX-1250*/"L", T: /*copy:NX-1251*/"T" },
  resultWords: { W: /*copy:NX-1252*/"Won", L: /*copy:NX-1253*/"Lost", T: /*copy:NX-1254*/"Tied" },

  /* the club page's top bar, tabs and picker (4.16.3) */
  since: (team, first) => /*copy:NX-1255*/`${team ? `${team}, ` : ""}since ${first}`,
  formerSince: (team, first, last) => /*copy:NX-1256*/`${team ? `${team}, ` : ""}${first === last ? first : `${first} to ${last}`} · Former Manager`,
  figs: { allTime: /*copy:NX-1257*/"All Time", playoffs: /*copy:NX-1258*/"Playoffs", elo: /*copy:NX-1259*/"ELO", rival: /*copy:NX-1260*/"Rival" },
  playoffsOf: (n, of) => /*copy:NX-1261*/`${n} of ${of}`,
  medals: /*copy:NX-1262*/"Titles and toilet bowls",
  champion: (season) => /*copy:NX-1263*/`${season} Champion`,
  toiletBowl: (season) => /*copy:NX-1264*/`${season} Toilet Bowl`,
  tabs: { overview: /*copy:NX-1265*/"Overview", h2h: /*copy:NX-1266*/"Head to Head", players: /*copy:NX-1267*/"Players", records: /*copy:NX-1268*/"Records", trades: /*copy:NX-1269*/"Trades", drafts: /*copy:NX-1270*/"Drafts" },
  tabsLabel: /*copy:NX-1271*/"Club page",
  soon: /*copy:NX-1272*/", not built yet",
  manager: /*copy:NX-1273*/"Manager",
  formerOption: (name) => /*copy:NX-1274*/`${name} (former)`,

  /* Overview: Roster (4.16.4.5) */
  roster: /*copy:NX-1275*/"Roster",
  cols: { rank: /*copy:NX-1276*/"Pos Rank", war: (season) => /*copy:NX-1277*/`${season} WAR`, warShort: /*copy:NX-1278*/"WAR", ppg: /*copy:NX-1279*/"PPG" },
  groups: { starters: /*copy:NX-1280*/"Starters", bench: /*copy:NX-1281*/"Bench", ir: /*copy:NX-1282*/"Injured Reserve", taxi: /*copy:NX-1283*/"Taxi Squad" },
  slots: { BN: /*copy:NX-1284*/"BN", IR: /*copy:NX-1285*/"IR", TX: /*copy:NX-1286*/"TX", FLEX: /*copy:NX-1287*/"FLEX" },
  slotWords: { BN: /*copy:NX-1288*/"Bench", IR: /*copy:NX-1289*/"Injured reserve", TX: /*copy:NX-1290*/"Taxi squad", FLEX: /*copy:NX-1291*/"Flex: running back, wide receiver or tight end" },
  keeper: /*copy:NX-1362*/"KE",
  keeperWords: /*copy:NX-1363*/"Keeper eligible",
  noRoster: /*copy:NX-1292*/"No roster on record.",
  warOf: (name, war) => /*copy:NX-1293*/`${name}: ${war} WAR`,

  /* Overview: This Season (4.16.4.1) */
  thisSeason: /*copy:NX-1294*/"This Season",
  now: { record: /*copy:NX-1295*/"Record", place: /*copy:NX-1296*/"Place", points: /*copy:NX-1297*/"Points For", elo: /*copy:NX-1298*/"ELO" },
  forecast: /*copy:NX-1299*/"Playoff Forecast by Week",
  forecastOf: (pct, weeks, low, high) => /*copy:NX-1300*/`Playoff Forecast after each of ${weeks} ${plural(weeks, "week", "weeks")}: now ${pct}, lowest ${low}, highest ${high}`,
  weekOf: (n) => /*copy:NX-1301*/`Week ${n}`,
  nextWeek: (n) => /*copy:NX-1302*/`Week ${n}, next`,
  wonBy: (a, b) => /*copy:NX-1303*/`Won ${a} to ${b}`,
  lostBy: (a, b) => /*copy:NX-1304*/`Lost ${a} to ${b}`,
  tiedAt: (a, b) => /*copy:NX-1305*/`Tied ${a} to ${b}`,
  against: (name) => /*copy:NX-1306*/`against ${name}`,
  winForecast: (pct) => /*copy:NX-1307*/`Win Forecast ${pct}`,
  seasonOver: /*copy:NX-1308*/"No game left this season",

  /* Overview: Every Season (4.16.4.2) */
  everySeason: /*copy:NX-1309*/"Every Season",
  key: { playoffs: /*copy:NX-1310*/"Playoffs", missed: /*copy:NX-1311*/"Missed", now: /*copy:NX-1312*/"In progress" },
  seasonLine: (season, place, how) => /*copy:NX-1313*/`${season}: ${ord(place)}, ${how}`,
  how: { playoffs: /*copy:NX-1314*/"made the playoffs", missed: /*copy:NX-1315*/"missed the playoffs", now: /*copy:NX-1316*/"in progress" },
  honourSaid: { champion: /*copy:NX-1364*/", league champion", toilet_bowl: /*copy:NX-1365*/", toilet bowl winner" },

  /* Overview: Club Legends (4.16.4.3) */
  legends: /*copy:NX-1317*/"Club Legends",
  legendsNote: /*copy:NX-1318*/"Club WAR on this roster",
  tiers: { legend: /*copy:NX-1319*/"Legends", icon: /*copy:NX-1320*/"Icons", favorite: /*copy:NX-1321*/"Favorites" },
  noneYet: /*copy:NX-1325*/"None yet",
  seasonsOf: (n) => /*copy:NX-1326*/`${n} ${plural(n, "season", "seasons")}`,
  legendsHelp: /*copy:NX-1328*/"A Legend has three seasons here in the top third of the league's starters at his position (two in redraft). An Icon has two great seasons, or a long stay as a solid starter. A Favorite has a long stay with WAR above zero, one elite season in two, or a season with a major honour.",

  /* Overview: a former Manager's summary (4.16.4.4) */
  inLeague: /*copy:NX-1329*/"In This League",
  sum: { seasons: /*copy:NX-1330*/"Seasons", record: /*copy:NX-1331*/"Record", pct: /*copy:NX-1332*/"Win Percentage", places: /*copy:NX-1333*/"Final Places", playoffs: /*copy:NX-1334*/"Playoff Appearances",
    diff: /*copy:NX-1335*/"Points Difference", last: /*copy:NX-1336*/"Last Places", best: /*copy:NX-1337*/"Best Player" },
  seasonsSum: (first, last, n) => /*copy:NX-1338*/`${first === last ? first : `${first} to ${last}`}, ${n} ${plural(n, "season", "seasons")}`,
  bestOf: (war) => /*copy:NX-1339*/`${war} WAR`,

  /* Head to Head (4.16.5) */
  h: { opponent: /*copy:NX-1340*/"Opponent", record: /*copy:NX-1341*/"Record", playoffs: /*copy:NX-1342*/"Playoffs", diff: /*copy:NX-1343*/"Points Difference", points: /*copy:NX-1344*/"Points", last: /*copy:NX-1345*/"Last Meeting" },
  small: /*copy:NX-1346*/"small sample",
  rivalTag: /*copy:NX-1347*/"Rival",
  lastOf: (word, a, b, week, season) => /*copy:NX-1348*/`${word} ${a}–${b}, Week ${week} ${season}`,
  diffOf: (name, diff) => /*copy:NX-1349*/`${name}: ${diff} points`,
  noGames: /*copy:NX-1350*/"No games on record.",
  rival: /*copy:NX-1351*/"Rival",
  meetings: (n) => /*copy:NX-1352*/`${n} ${plural(n, "meeting", "meetings")}`,
  playoffLosses: (n, of) => /*copy:NX-1353*/`${n} of the ${of} ${plural(of, "loss", "losses")} came in the playoffs.`,
  playoffWins: (n, of) => /*copy:NX-1354*/`${n} of the ${of} ${plural(of, "win", "wins")} came in the playoffs.`,
  nextMeeting: (week) => /*copy:NX-1355*/`Next meeting: Week ${week}`,
  titles: /*copy:NX-1356*/"Opponents",
  favourite: /*copy:NX-1357*/"Favourite Opponent",
  toughest: /*copy:NX-1358*/"Toughest Opponent",
  mostPlayed: /*copy:NX-1359*/"Most Played",
  games: (n) => /*copy:NX-1360*/`${n} ${plural(n, "game", "games")}`,
  need: (n) => /*copy:NX-1361*/`Rival, favourite and toughest need ${n} games against the opponent.`,
};

/* Words on History's Trades tab and the trade page (history-page 4.14.9, docs/next-site.md). Every string
   carries a copy ID (site-copy.txt); history-trades.js and history-trade.js only fill in names and numbers. */

const ORD = { 1: /*copy:NX-483*/"1st", 2: /*copy:NX-484*/"2nd", 3: /*copy:NX-485*/"3rd" };
export const ordinal = (n) => ORD[n] || /*copy:NX-486*/`${n}th`;

export const TR = {
  standout: /*copy:NX-487*/"Standout Trades",
  longest: /*copy:NX-488*/"The Longest Tree",
  allTrades: /*copy:NX-489*/"All Trades",
  whoWon: /*copy:NX-490*/"Trade Results",
  noTrades: /*copy:NX-491*/"This league has no trades yet.",
  noMatch: /*copy:NX-492*/"No trades match these filters.",
  scoredLink: /*copy:NX-493*/"How trades are scored",

  /* standout cards (4.14.9.1) */
  lopsided: /*copy:NX-494*/"Most lopsided",
  blockbuster: /*copy:NX-495*/"Blockbuster",
  longestTree: /*copy:NX-496*/"Longest tree",
  oneSided: /*copy:NX-497*/"Most one-sided",
  frequent: /*copy:NX-498*/"Most frequent",
  over: (a, b) => /*copy:NX-499*/`${a} over ${b}`,
  and: (a, b) => /*copy:NX-500*/`${a} and ${b}`,
  aheadOf: (a, b) => /*copy:NX-501*/`${a} ahead of ${b}`,
  warTotal: (v) => /*copy:NX-502*/`${v} WAR`,
  nTrades: (n) => n === 1 ? /*copy:NX-503*/"1 trade" : /*copy:NX-504*/`${n} trades`,
  tradesNet: (n, v) => /*copy:NX-505*/`${n} trades, ${v}`,
  chainOf: (name, v) => /*copy:NX-506*/`${name}, ${v} Full Chain WAR`,

  /* the longest tree (4.14.9.2) */
  longestLine: (name, when, partner, n, v) => /*copy:NX-507*/`${name}'s ${when} trade with ${partner}: ${n} trades, ${v} Full Chain WAR`,
  openTree: /*copy:NX-508*/"Open the full tree",
  theTrade: /*copy:NX-509*/"The trade",
  thenStep: (n) => /*copy:NX-510*/`Then ${n}`,
  withName: (name) => /*copy:NX-511*/`with ${name}`,

  /* All Trades (4.14.9.3) */
  when: (week, season) => /*copy:NX-512*/`Week ${week}, ${season}`,
  whenLower: (week, season) => /*copy:NX-513*/`week ${week}, ${season}`,
  inTree: (n) => /*copy:NX-514*/`${n} trades in the tree`,
  season: /*copy:NX-515*/"Season",
  allSeasons: /*copy:NX-516*/"All seasons",
  manager: /*copy:NX-517*/"Manager",
  everyone: /*copy:NX-518*/"Everyone",
  sortBy: /*copy:NX-519*/"Sort by",
  sorts: { date: /*copy:NX-520*/"Date", initial: /*copy:NX-521*/"Initial WAR", chain: /*copy:NX-522*/"Full Chain WAR", tree: /*copy:NX-523*/"Tree length" },
  dir: {
    date: { desc: /*copy:NX-524*/"Newest first", asc: /*copy:NX-525*/"Oldest first" },
    initial: { desc: /*copy:NX-526*/"Highest first", asc: /*copy:NX-527*/"Lowest first" },
    chain: { desc: /*copy:NX-528*/"Highest first", asc: /*copy:NX-529*/"Lowest first" },
    tree: { desc: /*copy:NX-530*/"Longest first", asc: /*copy:NX-531*/"Shortest first" },
  },
  switchTo: (text) => /*copy:NX-532*/`Switch to ${text}`,
  count: (n) => n === 1 ? /*copy:NX-533*/"1 trade" : /*copy:NX-534*/`${n} trades`,
  showAll: (n) => /*copy:NX-535*/`Show all ${n} trades`,
  won: /*copy:NX-536*/"Won",
  lost: /*copy:NX-537*/"Lost",
  even: /*copy:NX-538*/"Even",
  wonBy: (name, margin) => /*copy:NX-1631*/`${name} won by ${margin}`,
  runningTotal: /*copy:NX-1632*/"Running total",
  faab: (n) => /*copy:NX-539*/`$${n} FAAB`,
  pickOf: (season, round) => /*copy:NX-540*/`${season} ${round}`,
  pickUsed: (pick, player) => /*copy:NX-541*/`${pick} (${player})`,

  /* Who Has Won the Trades (4.14.9.4) */
  colManager: /*copy:NX-542*/"Manager",
  colTrades: /*copy:NX-543*/"Trades",
  colRecord: /*copy:NX-544*/"Won–Lost–Even",
  colInitial: /*copy:NX-545*/"Net Initial WAR",
  colChain: /*copy:NX-546*/"Net Full Chain WAR",
  colInitialShort: /*copy:NX-547*/"Initial",
  colChainShort: /*copy:NX-548*/"Full Chain",
  tradesOf: (name) => /*copy:NX-549*/`Show ${name}'s trades`,
  helpInitial: /*copy:NX-550*/"Initial WAR: the WAR a side's assets earned while that Manager held them.",
  helpChain: /*copy:NX-551*/"Full Chain WAR: Initial WAR plus the WAR of everything those assets were later traded for.",

  /* one trade (4.14.9.5) */
  back: /*copy:NX-552*/"All trades",
  viewLabel: /*copy:NX-553*/"View",
  viewTrade: /*copy:NX-554*/"Trade",
  viewTree: /*copy:NX-555*/"Tree",
  sideLabel: /*copy:NX-556*/"Side to follow",
  sideOf: (name) => /*copy:NX-557*/`${name}'s side`,
  fullChain: (v) => /*copy:NX-558*/`Full Chain ${v}`,
  got: /*copy:NX-559*/"got",
  colWar: /*copy:NX-601*/"WAR",
  notFound: /*copy:NX-560*/"That trade is not in this league's history.",

  /* assets (4.14.9.5.1, 4.14.9.5.2) */
  pick: /*copy:NX-561*/"Pick",
  neverPlayed: /*copy:NX-562*/"Never played for this team",
  neverPlayedShort: /*copy:NX-600*/"No games here",
  pickSlot: (pick, slot) => /*copy:NX-563*/`${pick}, pick ${slot}`,
  pickTradedOn: (pick) => /*copy:NX-564*/`${pick}, traded before the draft`,
  pickNotUsed: /*copy:NX-565*/"Not used by this team",
  basisThird: (third, round) => /*copy:NX-566*/`${third} ${round}`,
  basisForecast: (text) => /*copy:NX-567*/`${text} (forecast)`,
  basisRound: /*copy:NX-568*/"Round average",
  pickValue: /*copy:NX-569*/"pick value",
  exit: {
    roster: /*copy:NX-570*/"On roster", traded: /*copy:NX-571*/"Traded", dropped: /*copy:NX-572*/"Dropped",
    kept: /*copy:NX-573*/"Kept", gone: /*copy:NX-574*/"Gone", open: /*copy:NX-575*/"Still open",
  },

  /* trees (4.14.9.5.3) */
  treeOf: (name) => /*copy:NX-576*/`${name}'s side of the trade tree`,
  thenTradedOn: /*copy:NX-577*/"Then traded on",
  initial: /*copy:NX-578*/"Initial",
  chain: /*copy:NX-579*/"Full Chain",
  stillOpen: /*copy:NX-580*/"still open",
  shownAbove: (when) => /*copy:NX-581*/`Also went into the ${when} trade above`,
  openBranch: (asset, when) => /*copy:NX-582*/`${asset}: show the ${when} trade it went into`,
  treeScroll: /*copy:NX-583*/"Trade tree, scrolls sideways",
};

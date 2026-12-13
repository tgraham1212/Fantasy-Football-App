/* Home's words (home-page 2.14; docs/next-site.md): titles, card lines, the record watch, the storylines
   and the last-recap card. Every template carries a copy ID (NX-213 and on) so the wording can be
   changed in site-copy.txt. Nomenclature: "win probability" and "Forecast", never "chance" or "odds". */

import { POSITION_TEXT, RECORD_TEXT } from "./recap-text.js?v=__BUILD__";

const pct = (p) => `${Math.round(p * 100)}%`;
const pts = (x) => Number(x).toFixed(1);
const NUMBER_WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"];
const count = (n) => NUMBER_WORDS[n] || String(n);
const ORDINALS = ["First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth", "Tenth", "Eleventh",
  "Twelfth", "Thirteenth", "Fourteenth", "Fifteenth", "Sixteenth", "Seventeenth", "Eighteenth", "Nineteenth", "Twentieth",
  "Twenty-first", "Twenty-second", "Twenty-third", "Twenty-fourth", "Twenty-fifth"];

/* A win probability as a card reads it: never 0% or 100% for a game not yet decided. */
export function winText(p) {
  if (p < 0.01) return /*copy:NX-213*/"under 1%";
  if (p > 0.99) return /*copy:NX-214*/"over 99%";
  return pct(p);
}

export const T = {
  openWeek: /*copy:NX-215*/"Open Week",
  season: /*copy:NX-216*/"Season",
  live: /*copy:NX-217*/"Live",
  updated: (time) => /*copy:NX-218*/`Updated ${time}`,
  gamesTitle: (n) => /*copy:NX-219*/`Week ${n} games`,
  matchupsTitle: (n) => /*copy:NX-220*/`Week ${n} matchups`,
  storiesTitle: /*copy:NX-221*/"This week's storylines",
  aheadTitle: /*copy:NX-222*/"Looking ahead",
  moveLive: /*copy:NX-223*/"Playoff Forecast, live",
  moveWeek: /*copy:NX-224*/"Playoff Forecast this week",
  moveLast: (n) => /*copy:NX-225*/`How week ${n} moved the Playoff Forecast`,
  movePreseason: /*copy:NX-226*/"Playoff Forecast, preseason",
  howGood: /*copy:NX-1832*/"How good are these Forecasts?",
  moveTitle: /*copy:NX-227*/"Title Forecast",
  moveFinal: /*copy:NX-228*/"Final",
  moveSemis: /*copy:NX-229*/"Semis",
  noGames: /*copy:NX-230*/"This week's games are not available yet.",
  leads: (p, name) => `${p} ${name}`,
  swing: (name, points, wpa) => /*copy:NX-231*/`${name} ${pts(points)}, ${wpa >= 0 ? "+" : "−"}${Math.round(Math.abs(wpa) * 100)}%`,
  stakes: (win, loss) => (win != null && loss != null
    ? /*copy:NX-232*/`Playoffs ${pct(win)} with a win, ${pct(loss)} with a loss`
    : win != null ? /*copy:NX-233*/`Playoffs ${pct(win)} with a win` : /*copy:NX-234*/`Playoffs ${pct(loss)} with a loss`),
  toWin: (p) => /*copy:NX-235*/`${winText(p)} to win`,
};

/* -- the record watch (2.14.4) ---------------------------------------------------------------------- */

export const WATCH_TAG = { league_record: /*copy:NX-236*/"League record, live", season_best: /*copy:NX-237*/"Season best, live" };

export function watchText(band, { teamName, userName, season }) {
  const mgr = teamName(band.rosterId);
  const passedName = band.passed.name || (band.passed.user ? userName(band.passed.user) : null);
  const past = passedName ? /*copy:NX-238*/`past ${passedName}'s ${pts(band.passed.value)}` : /*copy:NX-239*/`past ${pts(band.passed.value)}`;
  const posText = POSITION_TEXT[band.scope] || band.scope;
  const record = band.tag === "league_record";
  let head;
  if (band.scope === "team") {
    head = record ? /*copy:NX-240*/`${mgr} has ${pts(band.points)}, the highest team score in league history, ${past}.`
      : /*copy:NX-241*/`${mgr} has ${pts(band.points)}, the highest team score of ${season}, ${past}.`;
  } else if (band.scope === "ALL") {
    head = record ? /*copy:NX-242*/`${band.player.name} has ${pts(band.points)} for ${mgr}, the best Player game in league history, ${past}.`
      : /*copy:NX-243*/`${band.player.name} has ${pts(band.points)} for ${mgr}, already the best Player game of ${season}, ${past}.`;
  } else {
    head = record ? /*copy:NX-244*/`${band.player.name} has ${pts(band.points)} for ${mgr}, the best ${posText} game in league history, ${past}.`
      : /*copy:NX-245*/`${band.player.name} has ${pts(band.points)} for ${mgr}, the best ${posText} game of ${season}, ${past}.`;
  }
  const rank = band.rank ? /*copy:NX-246*/`${ORDINALS[band.rank - 1]} in league history so far` : "";
  const recordLine = band.record ? /*copy:NX-247*/`League record ${pts(band.record.value)}` : "";
  const short = band.record && band.points < band.record.value
    ? /*copy:NX-248*/`${pts(band.record.value - band.points)} short of ${band.record.name || userName(band.record.user) || ""}'s ${pts(band.record.value)}${band.record.season ? ` from ${band.record.season}` : ""}` : "";
  const also = band.also ? /*copy:NX-249*/`${band.player.name.split(" ").slice(-1)[0]} is also the season's best ${POSITION_TEXT[band.also] || band.also} game` : "";
  return { head, rank, recordLine, short, also };
}

/* -- storylines (2.14.5, 2.14.5.1) ------------------------------------------------------------------ */

export function bubbleTitle(n) {
  if (n === 1) return /*copy:NX-250*/"One bubble team is playing for its season";
  if (n === 2) return /*copy:NX-251*/"Both bubble teams are playing for their season";
  return /*copy:NX-252*/`All ${count(n)} bubble teams are playing for their season`;
}

export const STORY = {
  leading: /*copy:NX-253*/"Leading",
  trailing: /*copy:NX-254*/"Trailing",
  level: /*copy:NX-255*/"Level",
  won: /*copy:NX-256*/"Won",
  lost: /*copy:NX-257*/"Lost",
  scoreLine: (mine, theirs, opp, p) => /*copy:NX-258*/`${pts(mine)} to ${pts(theirs)} against ${opp}, ${winText(p)} to win`,
  beforeLine: (opp, p) => /*copy:NX-259*/`Against ${opp}, ${winText(p)} to win`,
  swingsTitle: /*copy:NX-260*/"These Players have moved their games the most",
  swingSub: (mgr, points) => /*copy:NX-261*/`${mgr}, ${pts(points)} points`,
  stakesTitle: /*copy:NX-262*/"Most at stake this week",
  stakesGame: (a, b) => /*copy:NX-263*/`${a} against ${b}`,
  stakesSub: (mgr, win, loss) => /*copy:NX-264*/`${mgr}: Playoffs ${pct(win)} with a win, ${pct(loss)} with a loss`,
  nextTitle: /*copy:NX-265*/"The bubble teams' next games",
};

/* -- the last recap card (2.14.6) -------------------------------------------------------------------- */

const PLUS = {
  record: (n) => (n === 1 ? /*copy:NX-266*/"a league record" : /*copy:NX-267*/`${count(n)} league records`),
  upset: (n) => (n === 1 ? /*copy:NX-268*/"an upset" : /*copy:NX-269*/`${count(n)} upsets`),
  close_game: (n) => (n === 1 ? /*copy:NX-270*/"a close finish" : /*copy:NX-271*/`${count(n)} close finishes`),
  lineup_choices: () => /*copy:NX-272*/"lineup choices that swung games",
  streak: (n) => (n === 1 ? /*copy:NX-273*/"a long streak" : /*copy:NX-274*/`${count(n)} long streaks`),
  forecast_move: (n) => (n === 1 ? /*copy:NX-275*/"a big Forecast move" : /*copy:NX-276*/`${count(n)} big Forecast moves`),
  clinched: (n) => (n === 1 ? /*copy:NX-277*/"a playoff place settled" : /*copy:NX-278*/`${count(n)} playoff places settled`),
  out: (n) => (n === 1 ? /*copy:NX-279*/"a season ended" : /*copy:NX-280*/`${count(n)} seasons ended`),
};

/* "Plus …": up to 3 of the recap's other findings (not in the lead story) and its new records, by
   score, one phrase per kind. */
export function plusLine(recap) {
  const lead = new Set(((recap.lead && recap.lead.findings) || []).map((f) => JSON.stringify(f)));
  const groups = new Map();
  const newRecords = (recap.records_held || []).filter((r) => r.new).length;
  if (newRecords) groups.set("record", { n: newRecords, score: 2 });
  for (const f of recap.findings || []) {
    if (lead.has(JSON.stringify(f)) || !PLUS[f.kind]) continue;
    const g = groups.get(f.kind) || { n: 0, score: 0 };
    groups.set(f.kind, { n: g.n + 1, score: Math.max(g.score, f.score) });
  }
  const parts = [...groups].sort((a, b) => b[1].score - a[1].score).slice(0, 3).map(([k, g]) => PLUS[k](g.n));
  if (!parts.length) return "";
  const list = parts.length === 1 ? parts[0] : `${parts.slice(0, -1).join(", ")} and ${parts[parts.length - 1]}`;
  return /*copy:NX-281*/`Plus ${list}.`;
}

export const RECAP = {
  label: (n) => /*copy:NX-282*/`Week ${n} recap`,
  read: (n) => /*copy:NX-283*/`Read the week ${n} recap`,
  pending: (n) => /*copy:NX-284*/`The week ${n} recap is being written.`,
};

/* -- preseason and off-season (2.14.7, 2.14.9) ------------------------------------------------------- */

export const SEASON = {
  gradesTitle: /*copy:NX-285*/"Preseason grades",
  gradePlayoffs: (p) => /*copy:NX-286*/`Playoffs ${pct(p)}`,
  draftTitle: /*copy:NX-287*/"This season's draft",
  draftLink: /*copy:NX-288*/"See the draft on the Season tab",
  champion: (season) => /*copy:NX-289*/`${season} champion`,
  championLine: (w, l, points) => /*copy:NX-290*/`${w}–${l}, ${pts(points)} points`,
  recordsTitle: (season) => /*copy:NX-291*/`League records ${season} holds`,
  recordRow: (kind, value, name, week) => /*copy:NX-292*/`${RECORD_TEXT[kind] || kind}: ${pts(value)}, ${name}, week ${week}`,
};

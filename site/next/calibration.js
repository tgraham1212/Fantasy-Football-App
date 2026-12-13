/* How Good Are These Forecasts? at /next/ (odds-calibration 7.9.3 to 7.9.3.5; docs/next-site.md, docs/simulation.md).
   The calibration report (data/calibration.json, python -m ffapp calibrate) drawn in the redesign's shell: what
   was checked, how the Forecasts are made with each league's live model numbers (8.1, 8.1.1, 8.1.2), the
   season outcome chart with its switch, the score noise chart, and the tables, each chart with a legend, its
   value on hover and focus, and a table of its numbers. Without a report the page says calibration has not
   been run. The classic page (site/calibration.js) draws the same report. */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { token } from "./charts.js?v=__BUILD__";
import { figureHtml, svgOpen, tableHtml, scale, f1, wireCharts } from "./method.js?v=__BUILD__";

const POSITIONS = ["QB", "RB", "WR", "TE", "K", "DEF"];
const HEADLINE_OUTCOMES = ["playoffs", "bye", "title"];
const SERIES = ["better-2", "gold", "pos-rb", "pos-te"];

const C = {
  outcome: {
    playoffs: [/*copy:NX-1734*/"Make playoffs", /*copy:NX-1735*/"made the playoffs"],
    bye: [/*copy:NX-1736*/"First-round bye", /*copy:NX-1737*/"earned a bye"],
    final: [/*copy:NX-1738*/"Reach final", /*copy:NX-1739*/"reached the final"],
    title: [/*copy:NX-1740*/"Win championship", /*copy:NX-1741*/"won the title"],
    losers_bracket: [/*copy:NX-1742*/"Losers bracket", /*copy:NX-1743*/"landed in the losers bracket"],
    last: [/*copy:NX-1744*/"Finish last", /*copy:NX-1745*/"finished last"],
    avoid_losers_bye: [/*copy:NX-1746*/"Avoid bottom two", /*copy:NX-1747*/"stayed out of the bottom two"],
  },
  checked: /*copy:NX-1748*/"What Was Checked",
  checkedText: /*copy:NX-1749*/"Every completed season was replayed week by week with the schedule, rosters, Sleeper Projections and scoring it really had, using score noise learned from the other seasons only. The Forecasts the site would have shown after each week are then compared with the real result. If the Forecasts are honest, teams shown at 30% should reach the outcome about 30% of the time.",
  meta: (n, leagues, span, runs, scale, floor, drift, date) => /*copy:NX-1750*/`${n} league-seasons (${leagues} leagues, ${span}); ${runs} simulations per replay; ${scale}; ${floor}; ${drift}. Report computed ${date}.`,
  noScale: /*copy:NX-1751*/"no residual scaling",
  scaleOf: (v) => /*copy:NX-1752*/`residual scale ${v}`,
  floorOff: /*copy:NX-1753*/"replacement floor off",
  floorOn: (n) => /*copy:NX-1754*/`replacement floor on${n ? ` (best ${n} free agents)` : ""}`,
  driftOn: /*copy:NX-1755*/"roster drift on",
  driftOff: /*copy:NX-1756*/"roster drift off",
  headline: (label, at, noun, happened, count) => /*copy:NX-1757*/`${label}: teams shown at about ${at} ${noun} ${happened} of the time (${count} cases).`,
  headlineCases: (label, count) => /*copy:NX-1758*/`${label}: ${count} cases.`,
  skill: (v) => /*copy:NX-1759*/` Skill against the standings: ${v}.`,
  noise: (in80, in95, weeks) => /*copy:NX-1760*/`Score noise: real scores fell inside the simulated 80% range ${in80} of the time and inside the 95% range ${in95} of the time, over ${weeks} team-weeks.`,
  how: /*copy:NX-1761*/"How the Forecasts Are Made",
  howProj: /*copy:NX-1762*/"Projections. Every Player starts from Sleeper's weekly Projection, scored with the league's own rules.",
  howNoise: /*copy:NX-1763*/"Noise. Real scores miss Projections, so every simulated score adds a miss drawn from how Players at that position and Projection level have missed in past seasons.",
  howNoiseCheck: (n, in80) => /*copy:NX-1764*/` Checked against ${n} past seasons, the real score fell inside the simulated 80% range ${in80} of the time, so the noise is about the right width.`,
  howLineups: /*copy:NX-1765*/"Lineups. Each team starts its best projected lineup every week. No slot is ever worth less than a replacement-level Player: the average of the best few free agents by Projection, which is what a Manager would pick up for a bye, an injury or a thin bench.",
  howFloor: (n) => /*copy:NX-1766*/` Here that means the best ${n} free agents at each position, averaged, using this week's Sleeper Projections.`,
  howDrift: /*copy:NX-1767*/"Roster drift. Rosters change, so a team's edge today only partly survives. From past seasons the model knows how much of an edge usually remains some weeks out, and how much random change to allow for.",
  driftKeep: (name, two, twelve, spread) => /*copy:NX-1768*/` In ${name}, a team 20 points a week better than average is expected to keep about ${two} of those points two weeks out and ${twelve} twelve weeks out${spread}.`,
  driftFull: (name, spread) => /*copy:NX-1769*/` In ${name}, past seasons show a team's edge holding up once its lineup holes are filled, so the model keeps the full edge${spread}.`,
  driftSpread: (sd) => /*copy:NX-1770*/` and allows about ${sd} points of random roster change either way by twelve weeks out`,
  driftOffFor: (name) => /*copy:NX-1771*/` ${name}: drift is switched off.`,
  repTitle: (name) => /*copy:NX-1772*/`${name}: What a Replacement-Level Player Scores`,
  repWeek: (w) => /*copy:NX-1773*/`Week ${w} (Sleeper Projections)`,
  repSeason: /*copy:NX-1774*/"Season value (actual, shrunk)",
  repNote: /*copy:NX-1775*/"Points a week under the league's scoring. The season value is what those pickups have really scored so far, blended with earlier seasons early in the year.",
  repNone: /*copy:NX-1776*/"Live replacement levels and drift factors are not published yet; they appear after the next daily refresh.",
  outcomes: /*copy:NX-1777*/"Forecast Against What Happened",
  outcomePick: /*copy:NX-1778*/"Outcome",
  relTitle: (label) => /*copy:NX-1779*/`${label}: Forecast against how often it happened`,
  relLabel: /*copy:NX-1780*/"Each dot is one 10-point band of Forecast percentage, sized by its number of cases. Dots on the diagonal are well calibrated; above it the Forecasts were too cautious, below it too confident.",
  diagonal: /*copy:NX-1781*/"Perfect calibration",
  xForecast: /*copy:NX-1782*/"Forecast",
  yHappened: /*copy:NX-1783*/"Happened",
  relTip: (league, lo, hi, at, happened, count) => /*copy:NX-1784*/`${league}: shown at ${lo}–${hi}% (average ${at}%), happened ${happened}% of the time, ${count} cases`,
  binHead: [/*copy:NX-1785*/"League", /*copy:NX-1786*/"Band", /*copy:NX-1787*/"Forecast", /*copy:NX-1788*/"Happened", /*copy:NX-1789*/"Cases"],
  seasonHead: [/*copy:NX-1790*/"Cases", /*copy:NX-1791*/"Team-seasons", /*copy:NX-1792*/"Happened", /*copy:NX-1793*/"Brier", /*copy:NX-1794*/"Baseline", /*copy:NX-1795*/"Skill"],
  all: /*copy:NX-1796*/"All seasons",
  brierNote: /*copy:NX-1797*/"Brier score: the mean squared error of the Forecasts (0 is perfect, 0.25 is a coin flip on a 50/50 outcome). The baseline reads the standings: the base rate before the season, then each team's record carried over the remaining weeks. Skill is how much better the simulation is than that baseline (1 is perfect, 0 no better).",
  noiseH: /*copy:NX-1798*/"Is the Score Noise the Right Width?",
  pitTitle: /*copy:NX-1799*/"Where each real score landed within its simulated range",
  pitBars: /*copy:NX-1800*/"Team-weeks in each tenth",
  pitFlat: (n) => /*copy:NX-1801*/`Flat: ${n} a tenth`,
  pitLabel: /*copy:NX-1802*/"Bars for each tenth of the simulated range; a flat chart is the right width.",
  pitTip: (lo, hi, n, share) => /*copy:NX-1803*/`Real score in the ${lo}th to ${hi}th percentile of its simulation: ${n} team-weeks (${share})`,
  pitX: /*copy:NX-1804*/"Percentile of the real score",
  pitHead: [/*copy:NX-1805*/"Percentile", /*copy:NX-1806*/"Team-weeks", /*copy:NX-1807*/"Share"],
  pitNote: /*copy:NX-1808*/"Right noise gives a flat chart; piles at the ends mean the simulation is too narrow, a hump in the middle means too wide. The table shows how often the real score fell inside the simulated 50%, 80% and 95% ranges, which should match the figure in the second column. \"Simulated lineup\" scores the Players the simulation started rather than the lineup the Manager started.",
  covHead: (scopes) => [/*copy:NX-1809*/"Simulated range", /*copy:NX-1810*/"Should contain", ...scopes, /*copy:NX-1811*/"Simulated lineup (all)"],
  covRange: (l) => /*copy:NX-1812*/`${l}% range`,
  allShort: /*copy:NX-1813*/"All",
  bias: (b, bs, sd) => /*copy:NX-1814*/`On average the simulation expected ${b} points more than teams scored (${bs} against the simulated lineup's own points). Typical simulated spread for one team-week: ±${sd} points.`,
  games: /*copy:NX-1815*/"Head-to-Head Games",
  gamesSum: (n, brier) => /*copy:NX-1816*/`${n} regular-season games; Brier ${brier} (0.25 is a coin flip).`,
  gamesHead: [/*copy:NX-1817*/"Favourite's Forecast", /*copy:NX-1818*/"Mean Forecast", /*copy:NX-1819*/"Favourite won", /*copy:NX-1820*/"Games"],
  favourite: (lo, hi) => /*copy:NX-1821*/`Favourite at ${lo}–${hi}%`,
  lineup: /*copy:NX-1822*/"Lineup Gap",
  lineupHead: [/*copy:NX-1823*/"League", /*copy:NX-1824*/"Team-weeks", /*copy:NX-1825*/"Points left on the bench by Sleeper Projection", /*copy:NX-1826*/"Actual points left on the bench"],
  lineupNote: /*copy:NX-1827*/"The simulation starts each team's best projected lineup. Real Managers do not always. The gap is what the best projected lineup would have added, in projected points and in the points those Players scored.",
  caveats: /*copy:NX-1828*/"Caveats",
  notRun: /*copy:NX-1829*/"Calibration has not been run yet",
  notRunText: /*copy:NX-1830*/"The other pages work as usual. This page fills in once the calibration report has been built and published.",
};

const page = { report: null, leagues: {}, names: {}, outcome: "playoffs", width: 640 };
let wired = false;

/* Charts are drawn at the width they are shown (300 to 640 units), so their text stays at 12 px on phones. */
function chartWidth() {
  const body = document.getElementById("mt-body");
  const pad = window.matchMedia("(max-width: 699.98px)").matches ? 26 : 34;
  return Math.max(300, Math.min(640, Math.floor((body ? body.clientWidth : 640) - pad)));
}

const pct = (v, d = 0) => (v == null ? "–" : `${(v * 100).toFixed(d)}%`);
const num = (v, d = 3) => (v == null ? "–" : v.toFixed(d));
const signed = (v, d = 1) => (v == null ? "–" : v > 0 ? `+${v.toFixed(d)}` : v < 0 ? `−${Math.abs(v).toFixed(d)}` : v.toFixed(d));
const label = (k) => (C.outcome[k] || [k])[0];
const nameOf = (k) => page.names[k] || k;
const keys = () => Object.keys(page.report.leagues);
const date = (iso) => { const d = new Date(iso); return Number.isNaN(d.getTime()) ? iso : d.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" }); };
const sec = (id, title, body) => `<section class="mt-sec" id="${id}"><h2>${escapeHtml(title)}</h2>${body}</section>`;

function metaText() {
  const R = page.report;
  const years = R.seasons.map((s) => Number(s.season));
  const span = years.length ? `${Math.min(...years)}–${Math.max(...years)}` : "";
  return C.meta(R.seasons.length, new Set(R.seasons.map((s) => s.league_key)).size, span, R.runs.toLocaleString("en-US"),
    R.residual_scale === 1 ? C.noScale : C.scaleOf(R.residual_scale),
    R.replacement_floor === false ? C.floorOff : C.floorOn(R.replacement_top_n), R.roster_drift === false ? C.driftOff : C.driftOn, date(R.generated_at));
}

function headlines() {
  const O = page.report.overall;
  const out = [];
  for (const k of HEADLINE_OUTCOMES) {
    const s = O.season[k];
    if (!s) continue;
    const bins = s.bins.filter((b) => b.count >= 25 && b.lo >= 0.1 && b.hi <= 0.9);
    const mid = bins.length ? bins.reduce((best, b) => (Math.abs(b.predicted - 0.3) < Math.abs(best.predicted - 0.3) ? b : best), bins[0]) : null;
    const skill = s.skill == null ? "" : C.skill(signed(s.skill, 2));
    out.push((mid ? C.headline(label(k), pct(mid.predicted), C.outcome[k][1], pct(mid.observed), mid.count) : C.headlineCases(label(k), s.cases)) + skill);
  }
  const sc = O.score;
  out.push(C.noise(pct(sc.coverage["80"], 1), pct(sc.coverage["95"], 1), sc.team_weeks.toLocaleString("en-US")));
  return `<ul class="mt-list" id="mt-headlines">${out.map((t) => `<li>${escapeHtml(t)}</li>`).join("")}</ul>`;
}

const keepOf = (m, k) => { const s = m && m.drift && m.drift.slopes; return s && s.length ? s[Math.min(Math.max(k, 1), s.length) - 1] : null; };
const sdOf = (m, k) => { const s = m && m.drift && m.drift.sds; return s && s.length ? s[Math.min(Math.max(k, 1), s.length) - 1] : null; };

function howHtml() {
  const R = page.report;
  const cov = R.overall && R.overall.score && R.overall.score.coverage;
  const noise = cov && cov["80"] != null ? C.howNoiseCheck(R.seasons.length, pct(cov["80"], 1)) : "";
  const withData = keys().filter((k) => page.leagues[k] && (page.leagues[k].replacement || page.leagues[k].model));
  const n = R.replacement_top_n || (withData.length && page.leagues[withData[0]].replacement && page.leagues[withData[0]].replacement.top_n);
  let drift = "";
  const tables = [];
  for (const k of keys()) {
    const L = page.leagues[k];
    if (!L) continue;
    const rep = L.replacement;
    if (rep && rep.levels) {
      const cells = (o) => POSITIONS.map((p) => (o && o[p] != null ? o[p].toFixed(1) : "–"));
      tables.push(`<div data-replacement="${escapeHtml(k)}"><h3>${escapeHtml(C.repTitle(nameOf(k)))}</h3>
        ${tableHtml(["", ...POSITIONS], [[escapeHtml(C.repWeek(rep.week)), ...cells(rep.levels)], [escapeHtml(C.repSeason), ...cells(rep.season)]], C.repTitle(nameOf(k)))}</div>`);
    }
    const m = L.model;
    if (m && m.roster_drift && keepOf(m, 2) != null) {
      const two = Math.round(20 * keepOf(m, 2)), twelve = Math.round(20 * keepOf(m, 12));
      const sd = sdOf(m, 12);
      const spread = sd ? C.driftSpread(sd.toFixed(1)) : "";
      drift += twelve >= 20 ? C.driftFull(nameOf(k), spread) : C.driftKeep(nameOf(k), two, twelve, spread);
    } else if (m && m.roster_drift === false) drift += C.driftOffFor(nameOf(k));
  }
  const items = [C.howProj, C.howNoise + noise, C.howLineups + (n ? C.howFloor(n) : ""), C.howDrift + drift];
  return `<ul class="mt-list" id="mt-how-list">${items.map((t) => `<li>${escapeHtml(t)}</li>`).join("")}</ul>
    ${tables.length ? `<div class="mt-split">${tables.join("")}</div><p class="mt-note">${escapeHtml(C.repNote)}</p>` : ""}
    ${tables.length && drift ? "" : `<p class="mt-note">${escapeHtml(C.repNone)}</p>`}`;
}

/* -- the season outcome chart (7.9.1, 7.9.3.2) ---------------------------------------------------------- */

function reliabilityFigure() {
  const R = page.report, k = page.outcome;
  const W = page.width, H = Math.round(Math.min(400, W * 0.7)), L = 48, B = 46, T = 10, Rt = 16;
  const x = scale([0, 100], [L, W - Rt]), y = scale([0, 100], [H - B, T]);
  const ticks = W < 420 ? [0, 50, 100] : [0, 25, 50, 75, 100];
  const maxCount = Math.max(1, ...keys().flatMap((lk) => R.leagues[lk].season[k].bins.map((b) => b.count)));
  const radius = (c) => (4 + 10 * Math.sqrt(c / maxCount)) * Math.max(0.65, W / 640);
  let s = svgOpen("mt-rel", W, H, C.relLabel);
  for (const v of ticks) {
    s += `<line class="mt-grid" x1="${x(0)}" x2="${x(100)}" y1="${f1(y(v))}" y2="${f1(y(v))}"/><line class="mt-grid" y1="${y(0)}" y2="${y(100)}" x1="${f1(x(v))}" x2="${f1(x(v))}"/>`;
    s += `<text x="${f1(x(v))}" y="${H - B + 18}" text-anchor="middle">${v}%</text><text x="${L - 8}" y="${f1(y(v) + 4)}" text-anchor="end">${v}%</text>`;
  }
  s += `<text x="${(L + W - Rt) / 2}" y="${H - 6}" text-anchor="middle">${escapeHtml(C.xForecast)}</text>`;
  s += `<text transform="translate(14 ${(T + H - B) / 2}) rotate(-90)" text-anchor="middle">${escapeHtml(C.yHappened)}</text>`;
  s += `<line class="mt-ref" x1="${x(0)}" y1="${y(0)}" x2="${x(100)}" y2="${y(100)}"/>`;
  const rows = [];
  keys().forEach((lk, i) => {
    const colour = token(SERIES[i % SERIES.length]);
    for (const b of R.leagues[lk].season[k].bins.filter((bb) => bb.count > 0)) {
      const tip = C.relTip(nameOf(lk), Math.round(b.lo * 100), Math.round(b.hi * 100), Math.round(b.predicted * 100), Math.round(b.observed * 100), b.count);
      s += `<circle class="mt-pt" data-tip="${escapeHtml(tip)}" data-league="${escapeHtml(lk)}" cx="${f1(x(b.predicted * 100))}" cy="${f1(y(b.observed * 100))}" r="${f1(radius(b.count))}" fill="${colour}"/>`;
      rows.push([escapeHtml(nameOf(lk)), `${Math.round(b.lo * 100)}–${Math.round(b.hi * 100)}%`, pct(b.predicted), pct(b.observed), b.count]);
    }
  });
  s += "</svg>";
  const legend = [...keys().map((lk, i) => ({ label: nameOf(lk), colour: token(SERIES[i % SERIES.length]) })), { label: C.diagonal, colour: token("ink-2"), kind: "line" }];
  return figureHtml({ id: "mt-rel", title: C.relTitle(label(k)), legend, svg: s, table: tableHtml(C.binHead, rows, C.relTitle(label(k))) });
}

function seasonTable() {
  const R = page.report, k = page.outcome;
  const scopes = [["overall", C.all], ...keys().map((lk) => [lk, nameOf(lk)])];
  const rows = scopes.map(([lk, name]) => {
    const s = lk === "overall" ? R.overall.season[k] : R.leagues[lk].season[k];
    return [escapeHtml(name), s.cases.toLocaleString("en-US"), s.team_seasons, pct(s.observed_rate, 1), num(s.brier, 4), num(s.baseline_brier, 4), signed(s.skill, 3)];
  });
  return `<div id="mt-season-table">${tableHtml([escapeHtml(label(k)), ...C.seasonHead], rows)}</div>`;
}

function outcomeHtml() {
  const buttons = page.report.outcomes.map((k) => `<button type="button" data-outcome="${escapeHtml(k)}" aria-pressed="${k === page.outcome}">${escapeHtml(label(k))}</button>`).join("");
  return `<div class="mt-seg" role="group" aria-label="${escapeHtml(C.outcomePick)}" id="mt-outcomes">${buttons}</div>
    <div id="mt-rel-wrap">${reliabilityFigure()}</div>${seasonTable()}<p class="mt-note">${escapeHtml(C.brierNote)}</p>`;
}

/* -- the score noise chart (7.9.1, 7.9.3.2) ------------------------------------------------------------- */

function pitFigure() {
  const sc = page.report.overall.score;
  const counts = sc.pit_histogram || [];
  const total = counts.reduce((a, b) => a + b, 0);
  const flat = total / Math.max(1, counts.length);
  const W = page.width, H = Math.round(Math.min(300, W * 0.6)), L = 44, B = 46, T = 10, Rt = 8;
  const top = Math.max(flat, ...counts) * 1.1;
  const y = scale([0, top], [H - B, T]);
  const band = (W - L - Rt) / Math.max(1, counts.length);
  let s = svgOpen("mt-pit", W, H, C.pitLabel);
  const most = Math.max(3, Math.floor((H - B - T) / 36));
  const step = [10, 25, 50, 100, 200, 250, 500, 1000, 2500].find((v) => top / v <= most) || 5000;
  for (let v = 0; v <= top; v += step) s += `<line class="mt-grid" x1="${L}" x2="${W - Rt}" y1="${f1(y(v))}" y2="${f1(y(v))}"/><text x="${L - 8}" y="${f1(y(v) + 4)}" text-anchor="end">${v}</text>`;
  const rows = [];
  counts.forEach((c, i) => {
    const x0 = L + i * band + band * 0.1;
    const tip = C.pitTip(i * 10, (i + 1) * 10, c, pct(c / Math.max(1, total), 1));
    s += `<rect class="mt-bar" data-tip="${escapeHtml(tip)}" x="${f1(x0)}" y="${f1(y(c))}" width="${f1(band * 0.8)}" height="${f1(y(0) - y(c))}" rx="3" fill="${token("better-2")}"/>`;
    s += `<text x="${f1(L + i * band + band / 2)}" y="${H - B + 18}" text-anchor="middle">${i * 10}</text>`;
    rows.push([`${i * 10}–${(i + 1) * 10}`, c.toLocaleString("en-US"), pct(c / Math.max(1, total), 1)]);
  });
  s += `<line class="mt-ref is-dash" x1="${L}" x2="${W - Rt}" y1="${f1(y(flat))}" y2="${f1(y(flat))}"/>`;
  s += `<text x="${(L + W - Rt) / 2}" y="${H - 6}" text-anchor="middle">${escapeHtml(C.pitX)}</text></svg>`;
  const legend = [{ label: C.pitBars, colour: token("better-2"), kind: "bar" }, { label: C.pitFlat(Math.round(flat)), colour: token("ink-2"), kind: "dash" }];
  return figureHtml({ id: "mt-pit", title: C.pitTitle, legend, svg: s, table: tableHtml(C.pitHead, rows, C.pitTitle) });
}

function coverageHtml() {
  const R = page.report;
  const scopes = [["overall", C.allShort], ...keys().map((lk) => [lk, nameOf(lk)])];
  const rows = ["50", "80", "95"].map((lvl) => [C.covRange(lvl), `${lvl}%`, ...scopes.map(([lk]) => pct((lk === "overall" ? R.overall : R.leagues[lk]).score.coverage[lvl], 1)), pct(R.overall.score.coverage_sim_lineup[lvl], 1)]);
  const sc = R.overall.score;
  return `<div id="mt-coverage">${tableHtml(C.covHead(scopes.map(([, n]) => escapeHtml(n))), rows)}</div>
    <p class="mt-note">${escapeHtml(C.bias(signed(sc.mean_bias, 1), signed(sc.mean_bias_sim_lineup, 1), num(sc.mean_sim_sd, 1)))}</p><p class="mt-note">${escapeHtml(C.pitNote)}</p>`;
}

function gamesHtml() {
  const g = page.report.overall.game;
  const rows = g.bins.filter((b) => b.count > 0).map((b) => [C.favourite(Math.round(b.lo * 100), Math.round(b.hi * 100)), pct(b.predicted, 1), pct(b.observed, 1), b.count]);
  return `<p>${escapeHtml(C.gamesSum(g.games.toLocaleString("en-US"), num(g.brier, 4)))}</p><div id="mt-games">${tableHtml(C.gamesHead, rows)}</div>`;
}

function lineupHtml() {
  const R = page.report;
  const rows = [...keys().map((lk) => [lk, nameOf(lk)]), ["overall", C.allShort]].map(([lk, name]) => {
    const l = lk === "overall" ? R.overall.lineup : R.leagues[lk].lineup;
    return [escapeHtml(name), l.team_weeks.toLocaleString("en-US"), signed(l.projected_gap, 1), signed(l.actual_gap, 1)];
  });
  return `<div id="mt-lineup">${tableHtml(C.lineupHead, rows)}</div><p class="mt-note">${escapeHtml(C.lineupNote)}</p>`;
}

function draw() {
  const el = document.getElementById("mt-body");
  page.width = chartWidth();
  if (!page.report) {
    el.innerHTML = `<section class="mt-empty" id="mt-not-run"><h2>${escapeHtml(C.notRun)}</h2><p>${escapeHtml(C.notRunText)}</p></section>`;
    document.body.dataset.methodReady = "1";
    return;
  }
  el.innerHTML = sec("mt-checked", C.checked, `<p class="mt-meta" id="mt-meta">${escapeHtml(metaText())}</p><p>${escapeHtml(C.checkedText)}</p>${headlines()}`)
    + sec("mt-how", C.how, howHtml())
    + sec("mt-outcome", C.outcomes, outcomeHtml())
    + sec("mt-noise", C.noiseH, `<div id="mt-pit-wrap">${pitFigure()}</div>` + coverageHtml())
    + sec("mt-h2h", C.games, gamesHtml())
    + sec("mt-gap", C.lineup, lineupHtml())
    + sec("mt-caveats", C.caveats, `<ul class="mt-list" id="mt-caveat-list">${(page.report.caveats || []).map((c) => `<li>${escapeHtml(c)}</li>`).join("")}</ul>`);
  document.body.dataset.methodReady = "1";
}

function redrawOutcome() {
  for (const b of document.querySelectorAll("[data-outcome]")) b.setAttribute("aria-pressed", String(b.dataset.outcome === page.outcome));
  document.getElementById("mt-rel-wrap").innerHTML = reliabilityFigure();
  document.getElementById("mt-season-table").outerHTML = seasonTable();
}

async function load(snap) {
  document.getElementById("mt-back").href = withLeague("season.html");
  if (!wired) { wireCharts(); wired = true; }
  for (const l of snap.index.leagues || []) page.names[l.key] = l.name;
  const entry = snap.index.calibration;
  page.report = entry && entry.file ? await fetchData(`data/${entry.file}`).catch(() => null) : null;
  if (page.report) {
    const files = await Promise.all((snap.index.leagues || []).map((l) => (l.key === snap.league.key ? snap.leagueData : fetchData(`data/${l.file}`).catch(() => null))));
    (snap.index.leagues || []).forEach((l, i) => { if (files[i]) page.leagues[l.key] = files[i]; });
    const wanted = new URLSearchParams(location.search).get("outcome");
    if (page.report.outcomes.includes(wanted)) page.outcome = wanted;
    else if (!page.report.outcomes.includes(page.outcome)) page.outcome = page.report.outcomes[0];
  }
  draw();
}

document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-outcome]");
  if (!b || !page.report) return;
  page.outcome = b.dataset.outcome;
  const q = new URLSearchParams(location.search);
  q.set("outcome", page.outcome);
  history.replaceState(null, "", `${location.pathname}?${q}`);
  redrawOutcome();
});

window.addEventListener("resize", () => {
  if (!page.report || !document.getElementById("mt-pit-wrap")) return;
  const w = chartWidth();
  if (Math.abs(w - page.width) < 24) return;
  page.width = w;
  document.getElementById("mt-rel-wrap").innerHTML = reliabilityFigure();
  document.getElementById("mt-pit-wrap").innerHTML = pitFigure();
});

onShell((snap) => { load(snap); });

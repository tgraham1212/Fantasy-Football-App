/* How Pick Values Work at /next/ (pick-values-page 8.3.6 to 8.3.6.4; docs/next-site.md, docs/pick-values.md).
   The rookie pick value model (data/pick-values.json, python -m ffapp pick-values) drawn in the redesign's shell:
   the nine-group table, total WAR by third of a round, WAR in each season by round, value by draft slot, the
   method and the credits. Each chart has a legend, its value on hover and keyboard focus, and a table of its
   numbers. Without a model the page says pick values have not been built. The classic page (site/pick-values.js)
   draws the same model. */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { token } from "./charts.js?v=__BUILD__";
import { figureHtml, svgOpen, tableHtml, scale, f1, wireCharts } from "./method.js?v=__BUILD__";

const THIRDS = ["Early", "Middle", "Late"];
const FIRST_SLOT = { Early: 1, Middle: 5, Late: 9 };
const SERIES = ["better-2", "gold", "pos-rb"];

const P = {
  round: (r) => [/*copy:NX-1844*/"1st", /*copy:NX-1845*/"2nd", /*copy:NX-1846*/"3rd"][r - 1],
  third: { Early: /*copy:NX-1847*/"Early", Middle: /*copy:NX-1848*/"Middle", Late: /*copy:NX-1849*/"Late" },
  worth: /*copy:NX-1850*/"What a Pick Is Worth",
  meta: (picks, first, last, through, built) => /*copy:NX-1851*/`${picks} picks from the ${first}–${last} rookie classes; WAR through the ${through} season; built ${built}.`,
  worthText: /*copy:NX-1852*/"Every dynasty rookie pick is valued by the WAR its Players have produced over the eight seasons after their draft, wherever they played. Picks are grouped by round and by third of the round: early (picks 1 to 4), middle (5 to 8) and late (9 to 12). A pick not used yet is worth its group's value; trade scores use these values.",
  groupHead: [/*copy:NX-1853*/"Pick", /*copy:NX-1854*/"Slots", /*copy:NX-1855*/"Measured, 8 seasons", /*copy:NX-1856*/"80% range", /*copy:NX-1857*/"Picks (season 1 / 8)", /*copy:NX-1858*/"Model value"],
  groupLabel: /*copy:NX-1859*/"Pick group values",
  groupNote: /*copy:NX-1860*/"Measured: the average of every pick in the group. Model value: the same, with any group worth more than the group before it averaged with it, so an earlier pick is never worth less than a later one. The range is where the group's average falls 80% of the time when the picks are resampled; single picks vary far more.",
  total: /*copy:NX-1861*/"Total WAR Over Eight Seasons",
  roundPick: /*copy:NX-1862*/"Round",
  roundBtn: (r) => /*copy:NX-1863*/`${P.round(r)} round`,
  totalTitle: (r) => /*copy:NX-1864*/`${P.round(r)} round: total WAR by seasons since the draft`,
  totalLabel: /*copy:NX-1865*/"A line for each third of the round, rising as each season adds its WAR.",
  totalNote: /*copy:NX-1866*/"The running total of the average pick in each third of the round. Later seasons rest on fewer classes: season eight on the earliest classes alone.",
  totalTip: (name, k, v, n) => /*copy:NX-1867*/`${name}, through season ${k}: ${v} WAR (${n} picks)`,
  throughHead: /*copy:NX-1868*/"Through season",
  each: /*copy:NX-1869*/"WAR in Each Season",
  eachTitle: /*copy:NX-1870*/"Average WAR in each season since the draft, by round",
  eachLabel: /*copy:NX-1871*/"A line for each round, one point per season.",
  eachNote: /*copy:NX-1872*/"The same picks by round, one season at a time. First-round Players add the most in their third season and little by their eighth. Second- and third-round Players score below replacement level as rookies and rarely make it back.",
  eachTip: (name, k, v, n) => /*copy:NX-1873*/`${name}, season ${k}: ${v} WAR (${n} picks)`,
  seasonHead: /*copy:NX-1874*/"Season",
  slot: /*copy:NX-1875*/"Value by Draft Slot",
  slotTitle: /*copy:NX-1876*/"Average WAR at each rookie draft slot",
  slotLabel: /*copy:NX-1877*/"Two bars for each slot: through three seasons and through eight.",
  slotNote: /*copy:NX-1878*/"The average pick at each slot through three seasons and through eight. Single slots swing with one Player, which is why the values are set by thirds of the round instead.",
  three: /*copy:NX-1879*/"Through 3 seasons",
  eight: /*copy:NX-1880*/"Through 8 seasons",
  slotTip: (label, which, v, n, best) => /*copy:NX-1881*/`Pick ${label}, ${which.toLowerCase()}: ${v} WAR (${n} picks)${best}`,
  bestTip: (name, cls, war) => /*copy:NX-1882*/`. Best: ${name} (${cls}), ${war}`,
  slotHead: [/*copy:NX-1883*/"Pick", /*copy:NX-1884*/"Through 3 seasons", /*copy:NX-1885*/"Picks", /*copy:NX-1886*/"Through 8 seasons", /*copy:NX-1887*/"Picks", /*copy:NX-1888*/"Best pick so far"],
  xSeasons: /*copy:NX-1889*/"Seasons since the draft",
  xSlot: /*copy:NX-1890*/"Rookie draft slot",
  picks: (n) => /*copy:NX-1891*/`${n} picks`,
  how: /*copy:NX-1892*/"How the Values Are Made",
  steps: [
    /*copy:NX-1893*/"<strong>Rookie order.</strong> The 2013 to 2021 classes are ranked by each rookie's average pick in <a href=\"https://dynastyleaguefootball.com/\">Dynasty League Football</a> startup mock drafts held from May to August, after the NFL draft, as collected by <a href=\"https://mizelle.net/mfl/\">mizelle.net</a>. From 2022 the classes are this league's own rookie drafts. Where both exist, the two orders agree closely.",
    /*copy:NX-1894*/"<strong>WAR.</strong> Every season uses this site's Player WAR with the dynasty league's scoring and lineup, over weeks 1 to 14. A season a Player did not play counts zero.",
    /*copy:NX-1895*/"<strong>Eight seasons.</strong> A group's value adds up the average WAR of its picks in each of the eight seasons after the draft, using every class that has reached that season.",
    /*copy:NX-1896*/"<strong>Picks not used yet.</strong> A pick whose draft order is set takes its group's value. A pick in the next draft takes the third of the round its team's place in the current Forecast gives it, worst finish first. A pick further away takes its round's average.",
    /*copy:NX-1897*/"<strong>Updates.</strong> The values are rebuilt once a year, after a season ends, as each class adds a season.",
  ],
  credit: /*copy:NX-1898*/"Data from the Sleeper API and ESPN. 2013 to 2021 rookie order from Dynasty League Football mock drafts via mizelle.net.",
  notBuilt: /*copy:NX-1899*/"Pick values have not been built yet",
  notBuiltText: /*copy:NX-1900*/"Trade scores and draft grades work as usual. This page fills in once the pick values have been built and published.",
};

const page = { model: null, round: 1, width: 640 };
let wired = false;
const $ = (id) => document.getElementById(id);

const signed = (v, d = 2) => {
  if (v == null) return "–";
  const s = Math.abs(v).toFixed(d);
  if (Number(s) === 0) return s;
  return v > 0 ? `+${s}` : `−${s}`;
};
const slotLabel = (slot) => `${Math.ceil(slot / 12)}.${String(((slot - 1) % 12) + 1).padStart(2, "0")}`;
const groupName = (r, t) => `${P.round(r)} ${P.third[t]}`;
const date = (iso) => { const d = new Date(iso); return Number.isNaN(d.getTime()) ? iso : d.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" }); };
const sec = (id, title, body) => `<section class="mt-sec" id="${id}"><h2>${escapeHtml(title)}</h2>${body}</section>`;

function chartWidth() {
  const body = $("mt-body");
  const pad = window.matchMedia("(max-width: 699.98px)").matches ? 26 : 34;
  return Math.max(300, Math.min(940, Math.floor((body ? body.clientWidth : 640) - pad)));
}

/* A value axis: rounded ticks covering [lo, hi], at most `most` of them. */
function ticksOf(lo, hi, most) {
  const span = hi - lo || 1;
  const step = [0.25, 0.5, 1, 2, 2.5, 5, 10].find((v) => span / v <= most) || 20;
  const out = [];
  const top = Math.ceil(hi / step - 1e-9) * step;
  for (let v = Math.floor(lo / step + 1e-9) * step; v <= top + 1e-9; v += step) out.push(Math.round(v * 100) / 100);
  out.digits = step < 0.5 ? 2 : 1;
  return out;
}

/* The value axis runs from the tick at or below the lowest value to the tick at or above the highest. */
function axes(W, H, L, B, T, Rt, lo, hi, xTitle) {
  const ticks = ticksOf(lo, hi, Math.max(3, Math.floor((H - B - T) / 40)));
  const y = scale([ticks[0], ticks[ticks.length - 1]], [H - B, T]);
  let s = "";
  for (const v of ticks) {
    s += `<line class="${v === 0 ? "mt-axis" : "mt-grid"}" x1="${L}" x2="${W - Rt}" y1="${f1(y(v))}" y2="${f1(y(v))}"/><text x="${L - 8}" y="${f1(y(v) + 4)}" text-anchor="end">${signed(v, ticks.digits)}</text>`;
  }
  s += `<text x="${(L + W - Rt) / 2}" y="${H - 6}" text-anchor="middle">${escapeHtml(xTitle)}</text>`;
  return { y, s };
}

/* A line chart: series [{ name, colour, points: [{ v, tip }] }], x = season 1..n. */
function lineChart(id, label, series, xTitle) {
  const W = page.width, H = Math.round(Math.min(320, W * 0.62)), L = 46, B = 46, T = 10, Rt = 14;
  const n = Math.max(...series.map((s) => s.points.length));
  const vals = series.flatMap((s) => s.points.map((p) => p.v));
  const lo = Math.min(0, ...vals), hi = Math.max(0, ...vals);
  const ax = axes(W, H, L, B, T, Rt, lo, hi, xTitle);
  const x = scale([1, Math.max(2, n)], [L + 12, W - Rt - 8]);
  let s = svgOpen(id, W, H, label) + ax.s;
  for (let k = 1; k <= n; k++) s += `<text x="${f1(x(k))}" y="${H - B + 18}" text-anchor="middle">${k}</text>`;
  for (const ser of series) {
    s += `<polyline fill="none" stroke="${ser.colour}" stroke-width="2.5" points="${ser.points.map((p, k) => `${f1(x(k + 1))},${f1(ax.y(p.v))}`).join(" ")}"/>`;
  }
  for (const ser of series) {
    ser.points.forEach((p, k) => {
      s += `<circle class="mt-pt" data-tip="${escapeHtml(p.tip)}" cx="${f1(x(k + 1))}" cy="${f1(ax.y(p.v))}" r="${W < 420 ? 4.5 : 5.5}" fill="${ser.colour}"/>`;
    });
  }
  return `${s}</svg>`;
}

function groupsTable() {
  const M = page.model;
  const rows = [];
  for (const r of [1, 2, 3]) {
    for (const t of THIRDS) {
      const g = M.groups[`${r}-${t}`];
      if (!g) continue;
      const first = (r - 1) * 12 + FIRST_SLOT[t];
      const full = g.seasons.length ? g.seasons[g.seasons.length - 1].picks : 0;
      rows.push([groupName(r, t), `${slotLabel(first)}–${slotLabel(first + 3)}`, signed(g.measured), `${signed(g.range[0])} to ${signed(g.range[1])}`, `${g.picks} / ${full}`, `<strong>${signed(g.value)}</strong>`]);
    }
  }
  return `<div id="pv-groups">${tableHtml(P.groupHead, rows, P.groupLabel)}</div>`;
}

function totalFigure() {
  const M = page.model, r = page.round;
  const groups = THIRDS.map((t) => [t, M.groups[`${r}-${t}`]]).filter(([, g]) => g);
  const series = groups.map(([t, g], i) => ({ name: groupName(r, t), colour: token(SERIES[i]),
    points: g.seasons.map((s, k) => ({ v: s.total, tip: P.totalTip(groupName(r, t), k + 1, signed(s.total), s.picks) })) }));
  const n = Math.max(...groups.map(([, g]) => g.seasons.length));
  const rows = Array.from({ length: n }, (_, k) => [String(k + 1), ...groups.map(([, g]) => { const s = g.seasons[k]; return s ? `${signed(s.total)} <span class="mt-sub-num">(${escapeHtml(P.picks(s.picks))})</span>` : "–"; })]);
  return figureHtml({ id: "pv-total", title: P.totalTitle(r), legend: series.map((s) => ({ label: s.name, colour: s.colour })),
    svg: lineChart("pv-total", P.totalLabel, series, P.xSeasons), table: tableHtml([P.throughHead, ...series.map((s) => s.name)], rows, P.totalTitle(r)) });
}

function eachFigure() {
  const R = page.model.rounds;
  const series = [1, 2, 3].filter((r) => R[r]).map((r, i) => ({ name: P.roundBtn(r), colour: token(SERIES[i]),
    points: R[r].seasons.map((s, k) => ({ v: s.mean, tip: P.eachTip(P.roundBtn(r), k + 1, signed(s.mean), s.picks) })) }));
  const n = Math.max(...series.map((s) => s.points.length));
  const rows = Array.from({ length: n }, (_, k) => [String(k + 1), ...[1, 2, 3].filter((r) => R[r]).map((r) => { const s = R[r].seasons[k]; return s ? `${signed(s.mean)} <span class="mt-sub-num">(${escapeHtml(P.picks(s.picks))})</span>` : "–"; })]);
  return figureHtml({ id: "pv-each", title: P.eachTitle, legend: series.map((s) => ({ label: s.name, colour: s.colour })),
    svg: lineChart("pv-each", P.eachLabel, series, P.xSeasons), table: tableHtml([P.seasonHead, ...series.map((s) => s.name)], rows, P.eachTitle) });
}

function slotFigure() {
  const S = page.model.slots;
  const W = page.width, H = Math.round(Math.min(320, W * 0.62)), L = 46, B = 46, T = 10, Rt = 8;
  const vals = S.flatMap((s) => [s.total3, s.total8]).filter((v) => v != null);
  const lo = Math.min(0, ...vals), hi = Math.max(0, ...vals);
  const ax = axes(W, H, L, B, T, Rt, lo, hi, P.xSlot);
  const band = (W - L - Rt) / S.length;
  const bw = Math.max(2, band * 0.4);
  const c3 = token(SERIES[0]), c8 = token(SERIES[1]);
  let s = svgOpen("pv-slot", W, H, P.slotLabel) + ax.s;
  const every = W < 420 ? 6 : W < 760 ? 3 : 2;
  S.forEach((d, i) => {
    const x0 = L + i * band + band * 0.1;
    const best = d.best ? P.bestTip(d.best.name, d.best.class, signed(d.best.war)) : "";
    for (const [k, v, n, which, c] of [[0, d.total3, d.picks3, P.three, c3], [1, d.total8, d.picks8, P.eight, c8]]) {
      if (v == null) continue;
      const y0 = ax.y(Math.max(0, v)), h = Math.abs(ax.y(v) - ax.y(0));
      s += `<rect class="mt-bar" data-tip="${escapeHtml(P.slotTip(d.label, which, signed(v), n, best))}" x="${f1(x0 + k * bw)}" y="${f1(y0)}" width="${f1(bw)}" height="${f1(Math.max(1, h))}" rx="1.5" fill="${c}"/>`;
    }
    if (i % every === 0) s += `<text x="${f1(L + i * band + band / 2)}" y="${H - B + 18}" text-anchor="middle">${d.label}</text>`;
  });
  s += "</svg>";
  const rows = S.map((d) => [d.label, signed(d.total3), d.picks3, signed(d.total8), d.picks8, d.best ? `${escapeHtml(d.best.name)} (${d.best.class}) ${signed(d.best.war)}` : "–"]);
  return figureHtml({ id: "pv-slot", title: P.slotTitle, legend: [{ label: P.three, colour: c3, kind: "bar" }, { label: P.eight, colour: c8, kind: "bar" }],
    svg: s, table: tableHtml(P.slotHead, rows, P.slotTitle) });
}

function roundSwitch() {
  return `<div class="mt-seg" role="group" aria-label="${escapeHtml(P.roundPick)}" id="pv-rounds">${[1, 2, 3].map((r) =>
    `<button type="button" data-round="${r}" aria-pressed="${r === page.round}">${escapeHtml(P.roundBtn(r))}</button>`).join("")}</div>`;
}

function draw() {
  const el = $("mt-body");
  page.width = chartWidth();
  const M = page.model;
  if (!M) {
    el.innerHTML = `<section class="mt-empty" id="pv-not-built"><h2>${escapeHtml(P.notBuilt)}</h2><p>${escapeHtml(P.notBuiltText)}</p></section>`;
    document.body.dataset.methodReady = "1";
    return;
  }
  const classes = Object.keys(M.classes || {}).sort();
  const picks = Object.values(M.classes || {}).reduce((a, c) => a + c.picks, 0);
  el.innerHTML = sec("pv-worth", P.worth, `<p class="mt-meta" id="pv-meta">${escapeHtml(P.meta(picks, classes[0], classes[classes.length - 1], M.through_season, date(M.built_at)))}</p>
      <p>${escapeHtml(P.worthText)}</p>${groupsTable()}<p class="mt-note">${escapeHtml(P.groupNote)}</p>`)
    + sec("pv-total-sec", P.total, `${roundSwitch()}<div id="pv-total-wrap">${totalFigure()}</div><p class="mt-note">${escapeHtml(P.totalNote)}</p>`)
    + sec("pv-each-sec", P.each, `<div id="pv-each-wrap">${eachFigure()}</div><p class="mt-note">${escapeHtml(P.eachNote)}</p>`)
    + sec("pv-slot-sec", P.slot, `<div id="pv-slot-wrap">${slotFigure()}</div><p class="mt-note">${escapeHtml(P.slotNote)}</p>`)
    + sec("pv-method", P.how, `<ol class="mt-list mt-steps">${P.steps.map((t) => `<li>${t}</li>`).join("")}</ol><p class="mt-note" id="pv-credit">${escapeHtml(P.credit)}</p>`);
  document.body.dataset.methodReady = "1";
}

function redrawCharts() {
  $("pv-total-wrap").innerHTML = totalFigure();
  $("pv-each-wrap").innerHTML = eachFigure();
  $("pv-slot-wrap").innerHTML = slotFigure();
}

async function load(snap) {
  $("mt-back").href = withLeague("trades-scored.html");
  if (!wired) { wireCharts(); wired = true; }
  const entry = snap.index.pick_values;
  page.model = entry && entry.file ? await fetchData(`data/${entry.file}`).catch(() => null) : null;
  const wanted = Number(new URLSearchParams(location.search).get("round"));
  if ([1, 2, 3].includes(wanted)) page.round = wanted;
  draw();
}

document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-round]");
  if (!b || !page.model) return;
  page.round = Number(b.dataset.round);
  for (const x of document.querySelectorAll("[data-round]")) x.setAttribute("aria-pressed", String(x === b));
  const q = new URLSearchParams(location.search);
  q.set("round", String(page.round));
  history.replaceState(null, "", `${location.pathname}?${q}`);
  $("pv-total-wrap").innerHTML = totalFigure();
});

window.addEventListener("resize", () => {
  if (!page.model || !$("pv-total-wrap")) return;
  const w = chartWidth();
  if (Math.abs(w - page.width) < 24) return;
  page.width = w;
  redrawCharts();
});

onShell((snap) => { load(snap); });

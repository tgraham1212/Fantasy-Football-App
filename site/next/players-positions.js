/* The Players tab's Positions sub-tab (players-page 3.8.10, 3.8.10.1; positional-rankings-page 3.1.2 to
   3.1.10 redrawn for /next/): one chart a position, a row a Manager, each of his Players a dot on a
   shared points-per-game axis, with the position's replacement line. Drawn from positions/<season>.json.

   positionsHtml() returns the cards; layoutPositions() then spreads dots that would cover each other
   into lanes from the track's real width (3.1.9) and wires each chart: a dot is picked by tap and named
   on hover, in the line under the chart. From the keyboard each Manager's row takes focus and the left
   and right arrow keys step through his Players (a whole chart is taller than a phone's screen, so it
   cannot be one focus target; layout-checks 9.4.5). An injured Player is drawn as the site's red cross
   (3.8.10.2).

   Fit (3.8.13): no names are written inside the plot; the Manager and his best Player sit in the label
   column, where they wrap. */

import { escapeHtml, crossHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml } from "./names.js?v=__BUILD__";
import { helpHtml } from "./help.js?v=__BUILD__";
import { P } from "./players-text.js?v=__BUILD__";
import { wireDots } from "./players-charts.js?v=__BUILD__";

const ORDER = ["QB", "RB", "WR", "TE", "K", "DEF"];
const DOT = 12, GAP = 2, ROW = 48;
const f1 = (n) => Number(n).toFixed(1);
const f2 = (n) => Number(n).toFixed(2);

function ticksOf([lo, hi]) {
  const step = (hi - lo) <= 15 ? 5 : (hi - lo) <= 30 ? 5 : 10;
  const out = [];
  for (let v = lo; v <= hi + 1e-9; v += step) out.push(v);
  return out;
}

/* The rows of one position: each Manager's Players there, the Manager with the best Player first and
   Managers with none last (3.1.3, 3.1.3.1). */
export function rowsFor(pos, file) {
  return (file.teams || []).map((t) => ({ team: t, players: (t.players || []).filter((p) => p.position === pos && p.ppg != null).sort((a, b) => b.ppg - a.ppg) }))
    .sort((a, b) => (b.players.length > 0) - (a.players.length > 0) || ((b.players[0] || {}).ppg || 0) - ((a.players[0] || {}).ppg || 0)
      || String(a.team.display_name).localeCompare(String(b.team.display_name)));
}

function cardHtml(pos, file, ctx) {
  const info = file.positions[pos];
  const [lo, hi] = info.axis;
  const pct = (v) => (Math.max(0, Math.min(1, (v - lo) / (hi - lo))) * 100).toFixed(2);
  const rows = rowsFor(pos, file);
  let i = 0;
  const body = rows.map((row) => {
    const uid = String(row.team.owner_id);
    const best = row.players[0];
    const dots = row.players.map((p) => `<span class="pp-dot${p.injured ? " is-hurt" : ""}${p.taxi ? " is-taxi" : ""}" data-i="${i++}" data-pid="${escapeHtml(p.id)}" data-x="${pct(p.ppg)}" style="left:${pct(p.ppg)}%">${p.injured ? crossHtml("pp-cross", DOT) : ""}</span>`).join("");
    const mgr = ctx.nameOf(uid) || row.team.display_name || "";
    const focus = row.players.length ? ` tabindex="0" role="group" aria-label="${escapeHtml(P.posRow(mgr, row.players.length))}"` : "";
    return `<div class="pp-row" data-uid="${escapeHtml(uid)}" style="--mc:${ctx.colourOf(uid)}">
      <div class="pp-label"><span class="pp-mgr">${escapeHtml(mgr)}</span>${best ? `<span class="pp-best">${nameHtml(best.name, best.position, "nm pp-name", best.id)}<span class="pp-ppg">${f1(best.ppg)}</span></span>` : ""}</div>
      <div class="pp-track"${focus}><span class="pp-repl" style="left:${pct(info.replacement)}%"></span>${dots}</div></div>`;
  }).join("");
  const items = rows.flatMap((row) => row.players.map((p) => ({ p, uid: String(row.team.owner_id) })));
  const ticks = ticksOf(info.axis);
  const axis = ticks.map((v, n) => `<span class="pp-tick${n === 0 ? " is-first" : n === ticks.length - 1 ? " is-last" : ""}" style="left:${pct(v)}%">${v}</span>`).join("");
  const label = P.posNames[pos] || pos;
  return { items, html: `<article class="pp-card" data-card="positions-${pos}" data-pos="${pos}">
    <div class="px-top"><h3 class="pp-h">${escapeHtml(label)}</h3><span class="pp-key"><span class="pp-repl-key" aria-hidden="true"></span>${escapeHtml(P.replacement(f2(info.replacement)))}</span></div>
    <div class="pp-chart" role="group" aria-label="${escapeHtml(P.posOf(label, items.length))}">
      <div class="pp-row is-axis"><div class="pp-label"></div><div class="pp-axis">${axis}</div></div>${body}</div>
    <p class="pc-axis">${escapeHtml(P.ppgAxis)}</p>
    <p class="pc-read" data-read="${pos}" aria-live="polite">${escapeHtml(P.dotHint)}</p></article>` };
}

/* The sub-tab's HTML and, per position, the Players its dots stand for. ctx: { file, season, nameOf, colourOf } */
export function positionsHtml(ctx) {
  const file = ctx.file;
  const keys = file ? ORDER.filter((k) => file.positions && file.positions[k]) : [];
  if (!keys.length) return { html: `<p class="rb-empty pp-none">${escapeHtml(P.noPositions)}</p>`, items: {} };
  const cards = keys.map((k) => [k, cardHtml(k, file, ctx)]);
  return { html: `<div class="px-top"><h2 class="px-h">${helpHtml("px-tip-positions", P.positions(ctx.season), P.positions(ctx.season), P.posHelp)}</h2></div><div class="pp-grid">${cards.map(([, c]) => c.html).join("")}</div>`,
    items: Object.fromEntries(cards.map(([k, c]) => [k, c.items])) };
}

/* After drawing and on resize: lanes for dots that would cover each other, then the row heights. */
export function layoutPositions(root) {
  for (const track of root.querySelectorAll(".pp-track")) {
    const W = track.clientWidth;
    if (!W) continue;
    const dots = [...track.querySelectorAll(".pp-dot")].sort((a, b) => Number(a.dataset.x) - Number(b.dataset.x));
    const lanes = [];
    for (const d of dots) {
      const x = (Number(d.dataset.x) / 100) * W;
      let lane = lanes.findIndex((last) => x - last >= DOT + GAP);
      if (lane < 0) { lane = lanes.length; lanes.push(x); } else lanes[lane] = x;
      d.dataset.lane = String(lane);
    }
    const n = Math.max(1, lanes.length);
    track.style.minHeight = `${Math.max(ROW, n * (DOT + GAP) + 10)}px`;
    for (const d of dots) d.style.top = `calc(50% + ${((Number(d.dataset.lane) - (n - 1) / 2) * (DOT + GAP)).toFixed(1)}px)`;
  }
}

export function wirePositions(root, items, ctx) {
  for (const card of root.querySelectorAll(".pp-card")) {
    const chart = card.querySelector(".pp-chart");
    if (chart.dataset.wired) continue;
    chart.dataset.wired = "1";
    const dots = wireDots(chart, items[card.dataset.pos] || [], card.querySelector(".pc-read"), ({ p, uid }) =>
      [P.posDot(p.name, ctx.nameOf(uid), f1(p.ppg)), p.status, p.taxi ? P.taxi : ""].filter(Boolean).join(", "), ({ p }) => ({ id: p.id, name: p.name }));
    /* A focused row names its best Player; left steps to the next lower scorer, right back up. */
    for (const track of chart.querySelectorAll(".pp-track[tabindex]")) {
      const mine = () => [...track.querySelectorAll(".pp-dot")].map((d) => Number(d.dataset.i)).sort((a, b) => a - b);   /* best first */
      track.addEventListener("focus", () => { if (!mine().includes(Number(chart.dataset.at))) dots.show(mine()[0]); });
      track.addEventListener("keydown", (e) => {
        const step = { ArrowLeft: 1, ArrowDown: 1, ArrowRight: -1, ArrowUp: -1 }[e.key];
        if (!step) return;
        e.preventDefault();
        e.stopPropagation();
        const ids = mine();
        const now = ids.indexOf(Number(chart.dataset.at));
        dots.show(ids[Math.max(0, Math.min(ids.length - 1, (now < 0 ? 0 : now + step)))]);
      });
    }
  }
}

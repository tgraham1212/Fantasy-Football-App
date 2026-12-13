/* The Players tab's Charts section (players-page 3.8.6 to 3.8.9; board R11-PlayersHub): What a Roster
   Spot Is Worth, Steady or Streaky, Top Pickups and Age Curves, from the hub files (3.8.11). The age
   curves are points per game by age for a typical Player at each position (3.8.11.3).

   chartsHtml() returns the section with an empty holder for each chart; drawCharts() then draws each
   SVG at its holder's real width, so chart text is never scaled down, and again on resize. Colours come
   from classes styled in players.css (next-site 9.9.8).

   Fit (3.8.13.1; next-players-a design.md, decision 5): lines carry no written labels (each position's
   leading value is in the key); Steady or Streaky writes at most five names, each at the spot around
   its dot that covers the fewest other dots (3.8.7.3), and drops any whose measured box would cross
   another name, a tick, a corner label or the plot's frame. Every dot still names its Player in the
   line under the chart, on hover, tap and the arrow keys (3.8.7.1).

   Steady or Streaky also draws the usual spread line (3.8.7.2; Calculations.txt section 33): the
   least-squares line of spread on points per game across the dots. Higher scorers have wider spreads,
   so a dot is read against the line: above it is streakier than usual for that scoring, below steadier. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml, profileHref, namesLink } from "./names.js?v=__BUILD__";
import { helpHtml } from "./help.js?v=__BUILD__";
import { P } from "./players-text.js?v=__BUILD__";
import { pillHtml, mgrHtml } from "./players-awards.js?v=__BUILD__";

const ORDER = ["QB", "RB", "WR", "TE", "K", "DEF"];
const RANKS = 36;            /* Players drawn at each position (3.8.6) */
export const MIN_WEEKS = 8;  /* weeks played for a dot on Steady or Streaky (3.8.7) */
const LABELS = 5;
const f1 = (n) => Number(n).toFixed(1);
const f2 = (n) => Number(n).toFixed(2);
const cls = (pos) => `pos-${String(pos).toLowerCase()}`;

const keyHtml = (items) => `<ul class="pc-key">${items.map(([pos, text]) => `<li><span class="pc-swatch ${cls(pos)}" aria-hidden="true"></span><span>${escapeHtml(text)}</span></li>`).join("")}</ul>`;
const headHtml = (id, title, help, extra = "") => `<div class="px-top"><h2 class="px-h">${helpHtml(id, title, title, help)}</h2>${extra}</div>`;

export const weeksPlayed = (p) => (p.weekly || []).filter((v) => v != null).length;
export const steadyPlayers = (hub) => (hub.players || []).filter((p) => weeksPlayed(p) >= MIN_WEEKS && p.ppg != null && p.spread != null);

function byPosition(hub) {
  const out = {};
  for (const p of hub.players || []) (out[p.position] ||= []).push(p);   /* the file is already highest WAR first */
  return out;
}

function pickupsHtml(rows, ctx) {
  if (!rows || !rows.length) return `<p class="rb-empty">${escapeHtml(P.noPickups)}</p>`;
  const top = Math.max(...rows.map((r) => r.war), 0) || 1;
  return `<ol class="pk-list">${rows.map((r, i) => `<li class="pk-row" data-pid="${escapeHtml(r.id)}"><span class="aw-n">${i + 1}</span>
    <span class="pk-who"><span class="aw-line">${nameHtml(r.name, r.position, "nm pk-name", r.id)}${pillHtml(r.position)}</span>
      <span class="aw-note">${mgrHtml(ctx, r.manager)}<span class="aw-detail">${escapeHtml(`${P.week(r.week)}, ${r.season}`)}</span><span class="aw-detail">${escapeHtml(r.bid != null && r.via !== "free_agent" ? P.bid(r.bid) : P.freeAgent)}</span></span></span>
    <span class="px-bar pk-bar" aria-hidden="true"><span style="width:${(Math.max(0, r.war / top) * 100).toFixed(1)}%"></span></span><span class="aw-v">${f2(r.war)}</span></li>`).join("")}</ol>`;
}

/* The section's HTML. ctx: { hub, index, season, nameOf, colourOf } */
export function chartsHtml(ctx) {
  const { hub, index } = ctx;
  if (!hub) return "";
  const pos = byPosition(hub);
  const valueKey = keyHtml(ORDER.filter((k) => (pos[k] || []).length).map((k) => [k, P.leader(k, f2(pos[k][0].war))]));
  const dots = steadyPlayers(hub);
  const steadyKey = keyHtml(ORDER.filter((k) => dots.some((p) => p.position === k)).map((k) => [k, k]))
    .replace("</ul>", `<li><span class="pc-swatch-line" aria-hidden="true"></span><span>${escapeHtml(P.usualKey)}</span></li></ul>`);
  const curves = (index || {}).age_curves || {};
  const rules = (index || {}).curve_rules || {};
  const ageKey = keyHtml(ORDER.filter((k) => (curves[k] || []).length).map((k) => [k, k]));
  const anyAges = Object.values(curves).some((c) => c.length > 1);
  const pk = (index || {}).pickups || { all_time: [], by_season: {} };
  return `<div class="pc-grid">
    <article class="pc-card" data-card="chart-value">${headHtml("px-tip-value", P.value, P.valueHelp)}${valueKey}
      <div class="pc-plot" data-chart="value"></div><p class="pc-axis">${escapeHtml(P.valueAxis)}</p></article>
    <article class="pc-card" data-card="chart-steady">${headHtml("px-tip-steady", P.steady, P.steadyHelp)}${steadyKey}
      <p class="pc-axis pc-axis-y">${escapeHtml(P.steadyAxisY)}</p><div class="pc-plot" data-chart="steady"></div><p class="pc-axis">${escapeHtml(P.steadyAxisX)}</p><p class="pc-read" data-read="steady">${escapeHtml(P.dotHint)}</p></article>
    <article class="pc-card pk-card" data-card="chart-pickups">${headHtml("px-tip-pickups", P.pickups, P.pickupsHelp)}
      <div class="pk-cols"><div class="pk-col" data-list="season"><h3 class="pk-h">${escapeHtml(P.pickupsSeason(ctx.season))}</h3>${pickupsHtml((pk.by_season || {})[ctx.season], ctx)}</div>
      <div class="pk-col" data-list="all"><h3 class="pk-h">${escapeHtml(P.pickupsAll)}</h3>${pickupsHtml(pk.all_time, ctx)}</div></div></article>
    <article class="pc-card" data-card="chart-ages">${headHtml("px-tip-ages", P.ages(rules.from, rules.to), P.agesHelp(rules.min_games, rules.min_pairs, rules.from, rules.to))}${anyAges ? ageKey : ""}
      ${anyAges ? `<p class="pc-axis pc-axis-y">${escapeHtml(P.agesAxisY)}</p><div class="pc-plot" data-chart="ages"></div><p class="pc-axis">${escapeHtml(P.agesAxis)}</p>` : `<p class="rb-empty">${escapeHtml(P.noAges)}</p>`}</article>
  </div>`;
}

/* -- drawing ------------------------------------------------------------------------------------------------ */

/* The left margin holds the widest tick: 7.5 px a character covers the wider font of other machines. */
const frame = (W, chars = 2) => ({ W, H: Math.round(Math.max(210, Math.min(330, W * 0.52))), l: Math.round(12 + chars * 7.5), r: 12, t: 10, b: 22 });
const tickChars = (lo, hi) => { const step = niceStep(hi - lo, 6); let n = 1; for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) n = Math.max(n, String(Number(v.toFixed(2))).length); return n; };
const niceStep = (span, target) => [0.25, 0.5, 1, 2, 4, 5, 10, 20].find((s) => span / s <= target) || 50;

function yAxis(F, lo, hi, y, zero = true) {
  const step = niceStep(hi - lo, 6);
  let s = "";
  for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) {
    s += `<line class="${Math.abs(v) < 1e-9 && zero ? "pc-zero" : "pc-gridline"}" x1="${F.l}" x2="${F.W - F.r}" y1="${f1(y(v))}" y2="${f1(y(v))}"/>`
      + `<text class="pc-tick" x="${F.l - 6}" y="${f1(y(v) + 4)}" text-anchor="end">${Number(v.toFixed(2))}</text>`;
  }
  return s;
}

function valueSvg(hub, W, season) {
  const pos = byPosition(hub);
  const keys = ORDER.filter((k) => (pos[k] || []).length);
  const all = keys.flatMap((k) => pos[k].slice(0, RANKS).map((p) => p.war));
  const lo = Math.min(-0.5, ...all), hi = Math.max(1, ...all) + 0.2;
  const F = frame(W, tickChars(lo, hi));
  const x = (i) => F.l + ((i - 1) * (F.W - F.l - F.r)) / (RANKS - 1);
  const y = (v) => F.t + ((hi - v) / (hi - lo)) * (F.H - F.t - F.b);
  let s = yAxis(F, lo, hi, y);
  for (const i of (W < 340 ? [1, 12, 24, 36] : [1, 6, 12, 18, 24, 30, 36])) s += `<text class="pc-tick" x="${f1(x(i))}" y="${F.H - 6}" text-anchor="${i === 1 ? "start" : i === RANKS ? "end" : "middle"}">${i}</text>`;
  for (const k of [...keys].reverse()) {
    const vals = pos[k].slice(0, RANKS).map((p) => p.war);
    s += `<polyline class="pc-line ${cls(k)}" data-pos="${k}" points="${vals.map((v, i) => `${f1(x(i + 1))},${f1(y(v))}`).join(" ")}"/><circle class="pc-lead ${cls(k)}" cx="${f1(x(1))}" cy="${f1(y(vals[0]))}" r="4"/>`;
  }
  return `<svg class="pc-svg" width="${F.W}" height="${F.H}" viewBox="0 0 ${F.W} ${F.H}" role="img" aria-label="${escapeHtml(P.valueOf(season))}">${s}</svg>`;
}

/* The least-squares line of spread on points per game: { a, b } for spread = a + b x ppg (3.8.7.2). */
export function usualSpread(dots) {
  const n = dots.length;
  if (n < 3) return null;
  const mx = dots.reduce((t, p) => t + p.ppg, 0) / n, my = dots.reduce((t, p) => t + p.spread, 0) / n;
  const sxx = dots.reduce((t, p) => t + (p.ppg - mx) ** 2, 0);
  if (!sxx) return null;
  const b = dots.reduce((t, p) => t + (p.ppg - mx) * (p.spread - my), 0) / sxx;
  return { a: my - b * mx, b };
}

function steadySvg(hub, W) {
  const dots = steadyPlayers(hub).sort((a, b) => a.ppg - b.ppg || a.id.localeCompare(b.id));
  const xhi = Math.max(10, ...dots.map((p) => p.ppg)) + 2, yhi = Math.max(6, ...dots.map((p) => p.spread)) + 1.5;
  const F = frame(W, tickChars(0, yhi));
  const x = (v) => F.l + (v / xhi) * (F.W - F.l - F.r);
  const y = (v) => F.t + ((yhi - v) / yhi) * (F.H - F.t - F.b);
  let s = yAxis(F, 0, yhi, y, false);
  const xs = niceStep(xhi, W < 340 ? 4 : 7);
  for (let v = 0; v <= xhi; v += xs) s += `<text class="pc-tick" x="${f1(x(v))}" y="${F.H - 6}" text-anchor="${v === 0 ? "start" : "middle"}">${v}</text>`;
  const line = usualSpread(dots);
  if (line) {
    const x0 = dots[0].ppg, x1 = dots[dots.length - 1].ppg;
    const clampY = (v) => Math.max(0, Math.min(yhi, v));
    s += `<line class="pc-usual" data-a="${line.a.toFixed(4)}" data-b="${line.b.toFixed(4)}" x1="${f1(x(x0))}" y1="${f1(y(clampY(line.a + line.b * x0)))}" x2="${f1(x(x1))}" y2="${f1(y(clampY(line.a + line.b * x1)))}"/>`
      + `<text class="pc-zone" x="${F.l + 6}" y="${F.t + 12}" text-anchor="start">${escapeHtml(P.streakier)}</text>`
      + `<text class="pc-zone" x="${F.W - F.r - 4}" y="${F.H - F.b - 7}" text-anchor="end">${escapeHtml(P.steadier)}</text>`;
  }
  s += dots.map((p, i) => `<circle class="pc-dot ${cls(p.position)}" data-i="${i}" data-pid="${escapeHtml(p.id)}" cx="${f1(x(p.ppg))}" cy="${f1(y(p.spread))}" r="4.5"/>`).join("");
  const named = [...new Set([...[...dots].sort((a, b) => b.ppg - a.ppg).slice(0, LABELS - 1), [...dots].sort((a, b) => b.spread - a.spread)[0]].filter(Boolean))];
  s += named.map((p) => `<text class="pc-name" data-for="${escapeHtml(p.id)}" data-x="${f1(x(p.ppg))}" data-y="${f1(y(p.spread))}" x="${f1(x(p.ppg) - 8)}" y="${f1(y(p.spread) - 7)}" text-anchor="end">${escapeHtml(p.name)}</text>`).join("");
  return { svg: `<svg class="pc-svg pc-steady" width="${F.W}" height="${F.H}" viewBox="0 0 ${F.W} ${F.H}" tabindex="0" role="group" aria-label="${escapeHtml(P.steadyOf(dots.length))}">${s}</svg>`, dots, F };
}

function agesSvg(index, W) {
  const curves = index.age_curves || {};
  const keys = ORDER.filter((k) => (curves[k] || []).length > 1);
  const pts = keys.flatMap((k) => curves[k]);
  const a0 = Math.min(...pts.map((p) => p.age)), a1 = Math.max(...pts.map((p) => p.age));
  const lo = 0, hi = Math.max(10, ...pts.map((p) => p.ppg)) + 1;
  const F = frame(W, tickChars(lo, hi));
  const x = (a) => F.l + ((a - a0) / Math.max(1, a1 - a0)) * (F.W - F.l - F.r);
  const y = (v) => F.t + ((hi - v) / (hi - lo)) * (F.H - F.t - F.b);
  let s = yAxis(F, lo, hi, y, false);
  const step = W < 340 ? 4 : 2;
  for (let a = a0; a <= a1; a += step) s += `<text class="pc-tick" x="${f1(x(a))}" y="${F.H - 6}" text-anchor="${a === a0 ? "start" : a + step > a1 && a === a1 ? "end" : "middle"}">${a}</text>`;
  for (const k of keys) {
    s += `<polyline class="pc-line ${cls(k)}" data-pos="${k}" points="${curves[k].map((p) => `${f1(x(p.age))},${f1(y(p.ppg))}`).join(" ")}"/>`;
    s += curves[k].map((p) => `<circle class="pc-pt ${cls(k)}" cx="${f1(x(p.age))}" cy="${f1(y(p.ppg))}" r="3"><title>${escapeHtml(p.n ? P.agePoint(k, p.age, f1(p.ppg), p.n) : P.ageStart(k, p.age, f1(p.ppg)))}</title></circle>`).join("");
  }
  return `<svg class="pc-svg" width="${F.W}" height="${F.H}" viewBox="0 0 ${F.W} ${F.H}" role="img" aria-label="${escapeHtml(P.agesOf)}">${s}</svg>`;
}

const crosses = (a, b, pad = 1) => a.x < b.x + b.width + pad && b.x < a.x + a.width + pad && a.y < b.y + b.height + pad && b.y < a.y + a.height + pad;

const MAX_COVER = 1;   /* a name that would cover more dots than this is left out; its dot still names the Player */
/* The eight spots a name can take around its dot: [text-anchor, dx, dy to the baseline]. */
const SPOTS = [["end", -8, -7], ["start", 8, -7], ["end", -8, 15], ["start", 8, 15], ["middle", 0, -10], ["middle", 0, 19], ["end", -9, 4], ["start", 9, 4]];

/* Place each name at the spot whose measured box clears the frame, the ticks, the corner labels and
   the names already kept (3.8.13.1) and covers the fewest dots (3.8.7.3); drop a name with no such spot,
   or whose best spot still covers more than MAX_COVER dots. */
function placeNames(svg, F) {
  const at = svg.getBoundingClientRect();                  /* drawn boxes, as the fit check reads them (engines differ on getBBox) */
  const boxOf = (el) => { const r = el.getBoundingClientRect(); return { x: r.left - at.left, y: r.top - at.top, width: r.width, height: r.height }; };
  const fixed = [...svg.querySelectorAll(".pc-tick, .pc-zone")].map(boxOf);
  const dots = [...svg.querySelectorAll(".pc-dot")].map(boxOf);
  const inside = (b) => b.x >= F.l + 1 && b.x + b.width <= F.W - F.r && b.y >= 1 && b.y + b.height <= F.H - F.b;
  const put = (t, [side, dx, dy]) => { t.setAttribute("text-anchor", side); t.setAttribute("x", f1(Number(t.dataset.x) + dx)); t.setAttribute("y", f1(Number(t.dataset.y) + dy)); };
  const kept = [];
  for (const t of svg.querySelectorAll(".pc-name")) {
    let best = null;
    for (const spot of SPOTS) {
      put(t, spot);
      const b = boxOf(t);
      if (!inside(b) || fixed.some((o) => crosses(b, o)) || kept.some((o) => crosses(b, o, 4))) continue;
      const covers = dots.filter((d) => crosses(b, d, 0)).length;
      if (!best || covers < best.covers) best = { spot, covers, b };
      if (!covers) break;
    }
    if (!best || best.covers > MAX_COVER) { t.remove(); continue; }
    put(t, best.spot);
    t.dataset.covers = String(best.covers);
    kept.push(best.b);
  }
}

/* Draw every chart holder under `root` at its own width. */
export function drawCharts(root, ctx) {
  const { hub, index } = ctx;
  if (!hub) return;
  for (const holder of root.querySelectorAll(".pc-plot")) {
    const W = Math.floor(holder.clientWidth);
    if (W < 120) continue;                       /* hidden (a phone tab that is not open): drawn when shown */
    const kind = holder.dataset.chart;
    if (holder.dataset.w === String(W) && holder.dataset.for === `${hub.league_key}-${hub.season}`) continue;
    holder.dataset.w = String(W);
    holder.dataset.for = `${hub.league_key}-${hub.season}`;
    if (kind === "value") holder.innerHTML = valueSvg(hub, W, ctx.season);
    if (kind === "ages") holder.innerHTML = agesSvg(index || {}, W);
    if (kind === "steady") {
      const { svg, dots, F } = steadySvg(hub, W);
      holder.innerHTML = svg;
      const el = holder.firstElementChild;
      placeNames(el, F);
      wireDots(el, dots, root.querySelector('[data-read="steady"]'), (p) => P.dotOf(p.name, p.position, f1(p.ppg), f2(p.spread)), (p) => ({ id: p.id, name: p.name }));
    }
  }
}

/* One focusable chart whose dots are stepped through with the arrow keys, picked by tap and named on
   hover (3.8.7.1); `read` is the line under the chart that names the Player. */
export function wireDots(svg, items, read, say, who = null) {
  const circles = [...svg.querySelectorAll("[data-i]")];
  let at = -1;
  const show = (i) => {
    if (i === at || !circles[i]) return;
    if (circles[at]) circles[at].classList.remove("is-on");
    at = i;
    circles[i].classList.add("is-on");
    if (circles[i] instanceof SVGElement) circles[i].parentNode.appendChild(circles[i]);   /* drawn over its neighbours */
    if (read) {
      const text = say(items[i]);
      const named = who ? who(items[i]) : null;                 /* { id, name }: the line's leading name links to his profile (9.9.10) */
      if (named && named.id && namesLink() && text.startsWith(named.name)) {
        const a = document.createElement("a");
        a.className = "nm-link pc-who";
        a.href = profileHref(named.id);
        a.textContent = named.name;
        read.replaceChildren(a, text.slice(named.name.length));
      } else read.textContent = text;
    }
    svg.dataset.at = String(i);
  };
  const nearest = (e, reach) => {
    const box = svg.getBoundingClientRect();
    const px = e.clientX - box.left, py = e.clientY - box.top;
    let best = -1, d = reach * reach;
    circles.forEach((c) => {
      const r = c.getBoundingClientRect();
      const dx = r.left + r.width / 2 - box.left - px, dy = r.top + r.height / 2 - box.top - py;
      if (dx * dx + dy * dy < d) { d = dx * dx + dy * dy; best = Number(c.dataset.i); }
    });
    return best;
  };
  svg.addEventListener("mousemove", (e) => { const i = nearest(e, 14); if (i >= 0) show(i); });
  svg.addEventListener("click", (e) => { const i = nearest(e, 28); if (i >= 0) show(i); });
  const move = (step) => show(at < 0 ? (step > 0 ? 0 : items.length - 1) : Math.max(0, Math.min(items.length - 1, at + step)));
  svg.addEventListener("keydown", (e) => {
    const step = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key];
    if (e.key === "Home") { e.preventDefault(); return show(0); }
    if (e.key === "End") { e.preventDefault(); return show(items.length - 1); }
    if (!step || !items.length) return;
    e.preventDefault();
    move(step);
  });
  return { show };
}

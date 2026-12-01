/* The Drafts tab's three charts at /next/ (history-page 4.14.10.4, 4.14.10.6, 4.14.10.7; next-history-c
   design.md, decision 7): the graph in a pick's cell, the chart of selected picks and draft day against the
   result. Pure functions returning SVG text; colours come from classes styled in history-drafts.css. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { DR } from "./history-drafts-text.js?v=__BUILD__";

/* A signed figure; a value that rounds to zero carries no sign. */
export function signed(v, d = 2) {
  if (v == null) return "–";
  const text = Math.abs(v).toFixed(d);
  return Number(text) === 0 ? text : `${v < 0 ? "−" : "+"}${text}`;
}
const f1 = (n) => n.toFixed(1);

/* A pick's WAR minus expected WAR at the draft (0) and after each season of its window so far. */
export const gapsOf = (pick) => [0, ...(pick.track || []).map((t) => t.gap)];

/* The graph in a cell (4.14.10.4): the pick's line between level Hit and Bust lines. */
export function cellGraphSvg(pick, rules, name) {
  const gaps = gapsOf(pick);
  const W = 96, H = 36, lo = -3.2, hi = 4.6, steps = Math.max(rules.window, gaps.length - 1);
  const x = (i) => 3 + (i * (W - 6)) / steps;
  const y = (v) => 2 + ((hi - Math.max(lo, Math.min(hi, v))) / (hi - lo)) * (H - 4);
  const pts = gaps.map((v, i) => `${f1(x(i))},${f1(y(v))}`).join(" ");
  const text = (pick.track || []).map((t) => DR.graphPoint(t.season, signed(t.gap))).join(", ");
  return `<svg class="dg-cell" viewBox="0 0 ${W} ${H}" role="img" aria-label="${escapeHtml(DR.graphOf(name, text))}" data-points="${gaps.length}">
    <line class="dg-hit" x1="0" x2="${W}" y1="${f1(y(rules.hit))}" y2="${f1(y(rules.hit))}"/><line class="dg-bust" x1="0" x2="${W}" y1="${f1(y(-rules.hit))}" y2="${f1(y(-rules.hit))}"/>
    <line class="dg-zero" x1="0" x2="${W}" y1="${f1(y(0))}" y2="${f1(y(0))}"/>
    <polyline class="dg-line" points="${pts}"/><circle class="dg-end" cx="${f1(x(gaps.length - 1))}" cy="${f1(y(gaps[gaps.length - 1]))}" r="2.6"/></svg>`;
}

const DASH = ["", "6 4", "2 4"];   /* a Manager's second and third selected picks */

/* The chart of selected picks (4.14.10.6): one line per pick, labelled at its end. `picks` carry
   { pick, name, colour }. */
export function picksChartSvg(picks, rules) {
  const W = 1100, H = 340, l = 44, r = 220, t = 14, b = 34;
  const all = picks.flatMap((p) => gapsOf(p.pick));
  const lo = Math.min(-rules.hit, ...all) - 0.4, hi = Math.max(rules.hit, ...all) + 0.4;
  const seasons = picks.reduce((a, p) => ((p.pick.track || []).length > a.length ? p.pick.track.map((s) => s.season) : a), []);
  const steps = Math.max(rules.window, seasons.length);
  const x = (i) => l + (i * (W - l - r)) / steps;
  const y = (v) => t + ((hi - v) / (hi - lo)) * (H - t - b);
  let s = "";
  for (let v = Math.ceil(lo); v <= Math.floor(hi); v++) {
    s += `<line class="dg-grid" x1="${l}" x2="${W - r}" y1="${f1(y(v))}" y2="${f1(y(v))}"/><text class="dg-tick" x="${l - 8}" y="${f1(y(v) + 4)}" text-anchor="end">${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v)}</text>`;
  }
  [DR.atDraft, ...seasons.map((se) => DR.colAfter(se))].forEach((lab, i) => { s += `<text class="dg-tick" x="${f1(x(i))}" y="${H - 12}" text-anchor="middle">${escapeHtml(lab)}</text>`; });
  s += `<rect class="dg-band" x="${l}" y="${f1(y(rules.hit))}" width="${W - l - r}" height="${f1(y(-rules.hit) - y(rules.hit))}"/>`;
  s += `<line class="dg-hit" x1="${l}" x2="${W - r}" y1="${f1(y(rules.hit))}" y2="${f1(y(rules.hit))}"/><line class="dg-bust" x1="${l}" x2="${W - r}" y1="${f1(y(-rules.hit))}" y2="${f1(y(-rules.hit))}"/>`;
  const ends = [{ text: DR.hitLine, v: rules.hit, cls: "dg-lab is-hit" }, { text: DR.bustLine, v: -rules.hit, cls: "dg-lab is-bust" }];
  const seen = new Map();
  for (const p of picks) {
    const gaps = gapsOf(p.pick);
    const nth = seen.get(p.colour) || 0;
    seen.set(p.colour, nth + 1);
    const dash = DASH[nth % DASH.length];
    s += `<polyline class="dg-pick" data-line="${escapeHtml(p.pick.label)}" points="${gaps.map((v, i) => `${f1(x(i))},${f1(y(v))}`).join(" ")}" style="stroke:${p.colour}"${dash ? ` stroke-dasharray="${dash}"` : ""}/>`;
    s += gaps.slice(1).map((v, i) => `<circle cx="${f1(x(i + 1))}" cy="${f1(y(v))}" r="3.5" style="fill:${p.colour}"/>`).join("");
    ends.push({ text: `${p.pick.label} ${p.name} ${signed(gaps[gaps.length - 1], 1)}`, v: gaps[gaps.length - 1], cls: "dg-lab", at: gaps.length - 1 });
  }
  const used = [];
  for (const e of ends.sort((a, c) => c.v - a.v)) {
    let yy = y(e.v) + 4;
    while (used.some((u) => Math.abs(yy - u) < 14)) yy += 14;
    used.push(yy);
    s += `<text class="${e.cls}" x="${W - r + 10}" y="${f1(yy)}">${escapeHtml(e.text)}</text>`;
  }
  return `<svg class="dg-chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${escapeHtml(DR.chartOf(picks.length))}">${s}</svg>`;
}

/* Draft day against the result (4.14.10.7): one dot per pick with both grades. `points` carry
   { pick, name, mgr, colour }; x is clamped to the chart's edge so far reaches and steals stay on it. The
   picks furthest from the middle carry their pick number and name; every other dot shows them on hover. */
export function scatterSvg(points, rules, rookie) {
  const W = 1100, H = 400, l = 48, r = 16, t = 14, b = 44;
  const edge = rules.steal * 2.75;
  const gapOf = (p) => p.pick.war_gap;
  const lo = Math.min(-rules.hit, ...points.map(gapOf)) - 0.4, hi = Math.max(rules.hit, ...points.map(gapOf)) + 0.4;
  const x = (v) => l + ((Math.max(-edge, Math.min(edge, v)) + edge) / (2 * edge)) * (W - l - r);
  const y = (v) => t + ((hi - v) / (hi - lo)) * (H - t - b);
  let s = `<rect class="dg-quad is-good" x="${f1(x(rules.steal))}" y="${t}" width="${f1(W - r - x(rules.steal))}" height="${f1(y(rules.hit) - t)}"/>`
    + `<rect class="dg-quad is-bad" x="${l}" y="${f1(y(-rules.hit))}" width="${f1(x(-rules.steal) - l)}" height="${f1(H - b - y(-rules.hit))}"/>`;
  for (let v = Math.ceil(lo); v <= Math.floor(hi); v++) s += `<text class="dg-tick" x="${l - 8}" y="${f1(y(v) + 4)}" text-anchor="end">${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v)}</text>`;
  s += `<line class="dg-zero" x1="${l}" x2="${W - r}" y1="${f1(y(0))}" y2="${f1(y(0))}"/>`;
  s += `<line class="dg-hit" x1="${l}" x2="${W - r}" y1="${f1(y(rules.hit))}" y2="${f1(y(rules.hit))}"/><line class="dg-bust" x1="${l}" x2="${W - r}" y1="${f1(y(-rules.hit))}" y2="${f1(y(-rules.hit))}"/>`;
  for (const v of [-rules.steal, rules.steal]) s += `<line class="dg-mark" x1="${f1(x(v))}" x2="${f1(x(v))}" y1="${t}" y2="${H - b}"/>`;
  for (const v of [-2 * rules.steal, -rules.steal, 0, rules.steal, 2 * rules.steal]) s += `<text class="dg-tick" x="${f1(x(v))}" y="${H - b + 16}" text-anchor="middle">${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v)}</text>`;
  s += `<text class="dg-tick" x="${f1((l + W - r) / 2)}" y="${H - 6}" text-anchor="middle">${escapeHtml(DR.axisDay)}</text>`;
  s += `<text class="dg-lab is-hit" x="${W - r - 6}" y="${t + 14}" text-anchor="end">${escapeHtml(DR.quadStealHit)}</text><text class="dg-lab is-bust" x="${l + 6}" y="${H - b - 8}">${escapeHtml(DR.quadReachBust)}</text>`;
  const far = (p) => Math.hypot(p.pick.adp_diff / rules.steal, gapOf(p) / rules.hit);
  const named = new Set([...points].sort((a, c) => far(c) - far(a)).slice(0, 10));
  const lastName = (p) => p.name.split(" ").slice(1).join(" ") || p.name;
  const dotHtml = (p) => {
    const tip = DR.dotOf(p.pick.label, p.name, p.mgr, signed(p.pick.adp_diff, 0), signed(gapOf(p)));
    const right = p.pick.adp_diff < edge * 0.45;
    const on = named.has(p);
    const text = on ? `${p.pick.label} ${lastName(p)}` : `${p.pick.label} ${p.name}`;
    return `<g class="dg-pt${on ? " is-named" : ""}"><circle class="dg-dot" data-dot="${escapeHtml(p.pick.label)}" role="img" aria-label="${escapeHtml(tip)}" cx="${f1(x(p.pick.adp_diff))}" cy="${f1(y(gapOf(p)))}" r="6" style="fill:${p.colour}"><title>${escapeHtml(tip)}</title></circle>`
      + `<text class="dg-name" x="${f1(x(p.pick.adp_diff) + (right ? 10 : -10))}" y="${f1(y(gapOf(p)) + 4)}" text-anchor="${right ? "start" : "end"}">${escapeHtml(text)}</text></g>`;
  };
  /* named picks first, so a hovered dot's label is drawn over them */
  s += [...points].sort((a, c) => named.has(c) - named.has(a)).map(dotHtml).join("");
  return `<svg class="dg-chart dg-scatter" viewBox="0 0 ${W} ${H}" role="group" aria-label="${escapeHtml(DR.scatterOf(points.length))}" data-axis="${escapeHtml(rookie ? DR.axisResult : DR.axisResultSlot)}">${s}</svg>`;
}

/* The Player profile's Against Managers tab (player-profile 3.9.15 to 3.9.15.4, 3.9.10.2; board
   R13-ProfileTabs): one row for each Manager he started against in a Meaningful Game, over every season, from
   his file's `against`. Starts, points and points per game are counted here from the listed games; the
   difference from his usual game comes from the build (Calculations.txt section 35).

   ctx: { me, sort, aopen (Set of opened Manager ids, 700 px and wider), nameOf, colourOf, phone }

   At 700 px and wider it is a table: a heading sorts (aria-sort), and the button in a row opens its games in
   the row below. Below 700 px each Manager is a tap-to-open row with the remaining columns inside, and the
   sort is a list, since three of the six headings are out of view. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { selectHtml } from "./list.js?v=__BUILD__";
import { T } from "./player-text.js?v=__BUILD__";
import { mgrHtml, f1, signed } from "./player-cards.js?v=__BUILD__";

export const SORTS = ["points", "starts", "ppg", "usual", "record", "manager"];
const SMALL = 3;                                   /* fewer starts than this: a small sample (3.9.15.3) */

export function againstRows(ctx) {
  const rows = (ctx.me.against || []).map((r) => {
    const points = r.games.reduce((sum, g) => sum + g.pts, 0);
    const w = r.games.filter((g) => g.res === "W").length;
    const l = r.games.filter((g) => g.res === "L").length;
    return { ...r, name: ctx.nameOf(r.m), starts: r.games.length, points, ppg: points / r.games.length, w, l, t: r.games.length - w - l, small: r.games.length < SMALL };
  });
  const key = { points: (r) => r.points, starts: (r) => r.starts, ppg: (r) => r.ppg, usual: (r) => r.usual ?? -Infinity, record: (r) => (r.w + r.t / 2) / r.starts };
  const sort = SORTS.includes(ctx.sort) ? ctx.sort : "points";
  const byName = (a, b) => a.name.localeCompare(b.name, undefined, { sensitivity: "base" });
  rows.sort(sort === "manager" ? byName : (a, b) => key[sort](b) - key[sort](a) || b.points - a.points || b.starts - a.starts || byName(a, b));
  return { rows, sort, top: Math.max(0, ...rows.map((r) => r.points)) };
}

const usualHtml = (r) => (r.usual == null ? "" : `<span class="${r.small ? "is-small" : r.usual > 0 ? "is-up" : r.usual < 0 ? "is-down" : ""}">${escapeHtml(signed(r.usual, 1))}</span>`);
const smallHtml = (r) => (r.small ? `<span class="pa-small">${escapeHtml(T.small)}</span>` : "");
const barHtml = (r, top) => `<span class="px-bar pa-bar" role="img" aria-label="${escapeHtml(T.barOf(f1(r.points), r.name))}"><span style="width:${(top > 0 ? Math.max(0, 100 * r.points / top) : 0).toFixed(1)}%"></span></span>`;

function gamesHtml(ctx, r) {
  return `<ul class="pa-games" aria-label="${escapeHtml(T.gamesOf(r.name))}">${r.games.map((g) => `<li class="pa-game"><span class="pa-g1">${escapeHtml(T.gameWhen(g.s, g.w))}</span><strong class="pa-g2">${f1(g.pts)}</strong>
    <span class="pa-g3 ${g.res === "W" ? "is-up" : g.res === "L" ? "is-down" : ""}">${escapeHtml(T.results[g.res] || g.res)}</span>
    <span class="pa-g4">${T.playedFor(mgrHtml(ctx, g.for))}${g.kind ? `<span class="pf-po">${escapeHtml(T.gameKinds[g.kind] || g.kind)}</span>` : ""}</span></li>`).join("")}</ul>`;
}

function tableHtml(ctx, rows, sort, top) {
  const th = (k, cls = "") => `<th scope="col" class="pa-th${cls ? ` ${cls}` : ""}" aria-sort="${k === sort ? (k === "manager" ? "ascending" : "descending") : "none"}"><button type="button" class="pa-sort" data-asort="${k}" aria-label="${escapeHtml(T.sortBy(T.a[k]))}">${escapeHtml(T.a[k])}<span class="pa-arrow" aria-hidden="true">${k === sort ? (k === "manager" ? "▴" : "▾") : ""}</span></button></th>`;
  const body = rows.map((r) => {
    const open = ctx.aopen.has(r.m);
    return `<tr class="pa-row" data-against="${escapeHtml(r.m)}"><td class="pa-l"><button type="button" class="pa-open" data-arow="${escapeHtml(r.m)}" aria-expanded="${open}" aria-controls="pa-g-${escapeHtml(r.m)}" aria-label="${escapeHtml(T.gamesOf(r.name))}"><span class="pf-chev" aria-hidden="true">▾</span></button>${mgrHtml(ctx, r.m)}</td>
      <td class="pa-n" data-a="starts">${r.starts}</td><td class="pa-pts"><strong data-a="points">${f1(r.points)}</strong>${barHtml(r, top)}</td>
      <td class="pa-n${r.small ? " is-small" : ""}" data-a="ppg">${f1(r.ppg)}${smallHtml(r)}</td><td class="pa-n" data-a="usual">${usualHtml(r)}</td><td class="pa-n" data-a="record">${escapeHtml(T.recordOf(r.w, r.l, r.t))}</td></tr>
      <tr class="pa-grow" id="pa-g-${escapeHtml(r.m)}"${open ? "" : " hidden"}><td colspan="6">${gamesHtml(ctx, r)}</td></tr>`;
  }).join("");
  return `<table class="pf-table pa-table" data-table="against"><thead><tr>${th("manager", "pa-l")}${th("starts")}${th("points", "pa-l")}${th("ppg")}${th("usual")}${th("record")}</tr></thead><tbody>${body}</tbody></table>`;
}

function listHtml(ctx, rows, sort, top) {
  const pick = selectHtml(T.sortLabel, "asort", SORTS.map((k) => [k, T.a[k]]), sort, "pa-pick");
  return `${pick}<div class="pa-list"><div class="pa-lhead" aria-hidden="true"><span>${escapeHtml(T.a.manager)}</span><span>${escapeHtml(T.a.starts)}</span><span>${escapeHtml(T.a.points)}</span></div>
    ${rows.map((r) => `<details class="pa-drow" data-arow="${escapeHtml(r.m)}" data-against="${escapeHtml(r.m)}"><summary class="pa-dsum"><span class="pa-d1"><span class="pf-chev" aria-hidden="true">▾</span>${mgrHtml(ctx, r.m)}</span><span class="pa-d2" data-a="starts">${r.starts}</span>
      <span class="pa-d3"><strong data-a="points">${f1(r.points)}</strong>${barHtml(r, top)}</span></summary>
      <dl class="pa-more"><div><dt>${escapeHtml(T.a.ppg)}</dt><dd class="${r.small ? "is-small" : ""}" data-a="ppg">${f1(r.ppg)}</dd></div><div><dt>${escapeHtml(T.a.usual)}</dt><dd data-a="usual">${usualHtml(r) || "–"}</dd></div>
      <div><dt>${escapeHtml(T.a.record)}</dt><dd data-a="record">${escapeHtml(T.recordOf(r.w, r.l, r.t))}</dd></div></dl>${r.small ? `<p class="pa-small is-line">${escapeHtml(T.small)}</p>` : ""}${gamesHtml(ctx, r)}</details>`).join("")}</div>`;
}

export function againstHtml(ctx) {
  const { rows, sort, top } = againstRows(ctx);
  const title = `<h2 class="pf-h">${escapeHtml(T.against)}</h2>`;
  if (!rows.length) return `<article class="pf-card pf-c-against" data-card="against">${title}<p class="pf-note" data-against-none>${escapeHtml(T.againstNone)}</p></article>`;
  const starts = rows.reduce((sum, r) => sum + r.starts, 0);
  return `<article class="pf-card pf-c-against" data-card="against">${title}<p class="pf-note pa-lead">${escapeHtml(T.againstLead(starts, rows.length))} ${escapeHtml(T.usualNote)}</p>
    ${ctx.phone ? listHtml(ctx, rows, sort, top) : tableHtml(ctx, rows, sort, top)}</article>`;
}

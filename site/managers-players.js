/* The club page's Players tab (manager-club-page 4.16.8 to 4.16.8.4; canvas board "Manager: Players tab").

   Three cards for a current Manager: Best Lineup on Paper, WAR by Position and WAR Earned on This Roster.
   A former Manager has no lineup card (4.16.8.4). Every number is written by the build: the lineup
   comparison in managers.json (`lineup`, manager-history 4.5.14), the rest in roster-war.json. This file
   formats, orders and filters; the only arithmetic is a Player's weeks and running total, which are sums
   of his seasons.

   The grid (4.16.8.3) holds every Player the roster WAR file has for the Manager. At 700 px and wider it is
   one table in a box that scrolls on its own, with headings that sort; on a phone a list of rows that open.
   `playersHtml` returns the tab without the grid's rows; `gridHtml` returns the rows for one state of the
   filters, so typing in the search redraws the rows and leaves the search box alone.

   ctx: see managers.js (me, list, rw, season, phone) and ctx.grid { pos, q, sort, dir, all }. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml } from "./names.js?v=__BUILD__";
import { helpHtml } from "./help.js?v=__BUILD__";
import { selectHtml, showMoreHtml } from "./list.js?v=__BUILD__";
import { pillHtml } from "./players-awards.js?v=__BUILD__";
import { slotHtml } from "./managers-overview.js?v=__BUILD__";
import { T, DASH, ord } from "./managers-text.js?v=__BUILD__";

export const GRID_ROWS = 12;             /* rows the scrolling box shows (4.16.8.3.3) */
export const PHONE_ROWS = 15;            /* rows the phone list shows before "Show all" (4.16.8.3.4) */
export const HEAT_FULL = 3;              /* a season cell is the deepest colour at this many wins */
const POSITIONS = ["QB", "RB", "WR", "TE", "K", "DEF"];
const f1 = (n) => Number(n).toFixed(1);
const f2 = (n) => Number(n).toFixed(2);
const signed = (v, d) => { const t = Math.abs(v).toFixed(d); return Number(t) === 0 ? t : `${v < 0 ? "−" : "+"}${t}`; };
const head = (title, extra = "") => `<div class="px-top"><h2 class="mg-h">${title}</h2>${extra}</div>`;
const mineOf = (ctx) => ((((ctx.rw || {}).managers || {})[String(ctx.me.user_id)]) || {});

/* A rank as a chip from blue (best) to red (worst): five steps over the number ranked (4.16.9.1). */
export function rankChip(rank, of, tied, text) {
  if (rank == null) return "";
  const at = of > 1 ? 1 + ((rank - 1) / (of - 1)) * 11 : 1;         /* the rank as if of twelve, the board's scale */
  const step = at <= 3 ? "b2" : at <= 5 ? "b1" : at <= 7 ? "mid" : at <= 9 ? "w1" : "w2";
  return `<span class="mg-rank is-${step}" data-rank="${rank}">${escapeHtml(text || (tied ? T.tiedRank(rank) : T.rankOf(rank, of)))}</span>`;
}

/* -- Best Lineup on Paper (4.16.8.1) ------------------------------------------------------------------------- */

function radarSvg(rows, league, name) {
  const n = rows.length, c = 100, R = 66;
  const at = (i, f) => { const a = ((-90 + (i * 360) / n) * Math.PI) / 180; return [c + Math.cos(a) * R * f, c + Math.sin(a) * R * f]; };
  const scale = (r, v) => { const [lo, hi] = league[r.pos]; return v == null ? 0 : 0.1 + 0.9 * (hi > lo ? (v - lo) / (hi - lo) : 0.5); };
  const poly = (fs) => fs.map((f, i) => at(i, f).map((x) => x.toFixed(1)).join(",")).join(" ");
  const rings = [1 / 3, 2 / 3, 1].map((f) => `<polygon class="mp-ring" points="${poly(rows.map(() => f))}"/>`).join("");
  const spokes = rows.map((_, i) => { const [x, y] = at(i, 1); return `<line class="mp-ring" x1="${c}" y1="${c}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}"/>`; }).join("");
  const labels = rows.map((r, i) => { const [x, y] = at(i, 1.22); return `<text class="mp-spoke" x="${x.toFixed(1)}" y="${(y + 3.5).toFixed(1)}" text-anchor="middle">${escapeHtml(r.pos)}</text>`; }).join("");
  const mine = rows.map((r) => scale(r, r.value));
  const dots = mine.map((f, i) => { const [x, y] = at(i, f); return `<circle class="mp-dot" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="3"/>`; }).join("");
  return `<svg class="mp-radar" viewBox="0 0 200 200" role="img" aria-label="${escapeHtml(T.radar(name))}">${rings}${spokes}
    <polygon class="mp-avg" points="${poly(rows.map((r) => scale(r, r.average)))}"/><polygon class="mp-mine" points="${poly(mine)}"/>${dots}${labels}</svg>`;
}

export function lineupHtml(ctx) {
  const lineup = ctx.me.lineup;
  const rows = (lineup && lineup.positions) || [];
  const n = (lineup && lineup.min_games) || 3;
  const title = helpHtml("mp-help-lineup", T.lineup, T.lineup, T.lineupHelp(n));
  if (!rows.some((r) => r.value != null)) return `<section class="mg-card mp-lineup" data-card="lineup">${head(title)}<p class="px-none">${escapeHtml(T.lineupNone(n))}</p></section>`;
  const league = {};                       /* position -> [lowest, highest] over the current Managers, for the radar's scale */
  for (const m of ctx.list) for (const r of ((m.lineup || {}).positions) || []) {
    if (r.value == null) continue;
    const span = league[r.pos] || (league[r.pos] = [r.value, r.value]);
    span[0] = Math.min(span[0], r.value); span[1] = Math.max(span[1], r.value);
  }
  for (const r of rows) if (!league[r.pos]) league[r.pos] = [0, 0];
  const body = rows.map((r) => {
    const who = r.players.length ? r.players.map((p) => nameHtml(p.name, p.position, "nm mp-who", p.player_id)).join(`<span class="mp-sep" aria-hidden="true">, </span>`) : `<span class="mp-nobody">${escapeHtml(T.noStarter)}</span>`;
    const dir = r.value == null || r.average == null ? "" : r.value >= r.average ? " is-up" : " is-down";
    /* the roles keep the table a table on a phone, where each row is a grid of two lines and the labels stand in for the hidden heading row */
    return `<tr class="mp-row" role="row" data-lpos="${escapeHtml(r.pos)}"><th scope="row" role="rowheader" class="mp-c-pos">${slotHtml(r.pos)}</th><td role="cell" class="mp-c-who">${who}</td>
      <td role="cell" class="mp-c-v"><strong class="mp-v${dir}" data-lvalue>${r.value == null ? DASH : signed(r.value, 1)}</strong></td>
      <td role="cell" class="mp-c-avg"><span class="mp-lab">${escapeHtml(T.lineupCols.league)}</span><span data-laverage>${r.average == null ? DASH : signed(r.average, 1)}</span></td>
      <td role="cell" class="mp-c-rank">${r.rank == null ? DASH : rankChip(r.rank, r.of, r.tied, r.tied ? T.tiedRank(r.rank) : T.rankOf(r.rank, r.of))}</td></tr>`;
  }).join("");
  return `<section class="mg-card mp-lineup" data-card="lineup">${head(title, `<span class="mg-note">${escapeHtml(T.lineupNote)}</span>`)}
      <div class="mp-lineup-in">${radarSvg(rows, league, ctx.me.name)}
        <table class="mp-table" role="table"><thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader" class="mp-c-pos"><span class="visually-hidden">${escapeHtml(T.lineupCols.pos)}</span></th>
          <th scope="col" role="columnheader" class="mp-c-who">${escapeHtml(T.lineupCols.starters)}</th><th scope="col" role="columnheader" class="mp-c-v">${escapeHtml(ctx.me.name)}</th>
          <th scope="col" role="columnheader" class="mp-c-avg">${escapeHtml(T.lineupCols.league)}</th><th scope="col" role="columnheader" class="mp-c-rank">${escapeHtml(T.lineupCols.rank)}</th></tr></thead><tbody role="rowgroup">${body}</tbody></table></div>
    </section>`;
}

/* -- WAR by Position (4.16.8.2) ------------------------------------------------------------------------------ */

export function byPositionHtml(ctx) {
  const by = (((mineOf(ctx).totals || {}).all || {}).by_position) || {};
  const rows = POSITIONS.filter((p) => by[p] != null).map((p) => [p, by[p]]).sort((a, b) => b[1] - a[1]);
  const top = Math.max(...rows.map(([, v]) => Math.abs(v)), 0) || 1;
  const body = rows.map(([pos, v]) => {
    const w = ((Math.abs(v) / top) * 100).toFixed(1);
    return `<li class="mb-row" data-bpos="${pos}">${pillHtml(pos)}<span class="mb-div" aria-hidden="true"><span class="mb-neg"><i style="width:${v < 0 ? w : 0}%"></i></span><span class="mb-pos"><i style="width:${v > 0 ? w : 0}%"></i></span></span>
      <strong class="mb-v ${v >= 0 ? "is-up" : "is-down"}" data-bvalue>${signed(v, 1)}</strong></li>`;
  }).join("");
  return `<section class="mg-card mb-card" data-card="bypos">${head(escapeHtml(T.byPosition), `<span class="mg-note">${escapeHtml(T.allSeasons)}</span>`)}
      ${rows.length ? `<ul class="mb-rows">${body}</ul>` : `<p class="px-none">${escapeHtml(T.noPlayers)}</p>`}</section>`;
}

/* -- WAR Earned on This Roster (4.16.8.3) -------------------------------------------------------------------- */

/* The grid's rows: every Player with his weeks, total and seasons, as the file holds them. */
export function gridRows(ctx) {
  return (mineOf(ctx).players || []).map((p) => ({ id: String(p.player_id), name: p.name, pos: p.position, tier: p.tier || "", war: p.war, seasons: p.seasons || {},
    weeks: Object.values(p.seasons || {}).reduce((t, s) => t + (s.weeks || 0), 0) }));
}

export const gridSeasons = (ctx) => ((ctx.rw || {}).seasons || []).filter((s) => (mineOf(ctx).totals || {})[s]);

/* Filter by position and name, then order (4.16.8.3.1, 4.16.8.3.2). A season sort puts Players off the
   roster that season last, in either direction. */
export function gridList(rows, g) {
  const q = (g.q || "").trim().toLowerCase();
  const list = rows.filter((r) => (!g.pos || r.pos === g.pos) && (!q || String(r.name || "").toLowerCase().includes(q)));
  const flip = g.dir === "asc" ? -1 : 1;
  const byName = (a, b) => String(a.name).localeCompare(String(b.name));
  const cmp = g.sort === "name" ? (a, b) => -flip * byName(a, b)
    : g.sort === "total" ? (a, b) => flip * (b.war - a.war) || byName(a, b)
    : g.sort === "weeks" ? (a, b) => flip * (b.weeks - a.weeks) || b.war - a.war || byName(a, b)
    : (a, b) => { const x = a.seasons[g.sort], y = b.seasons[g.sort]; return (x ? 0 : 1) - (y ? 0 : 1) || (x && y ? flip * (y.war - x.war) : 0) || byName(a, b); };
  return list.sort(cmp);
}

function heat(war) {
  const a = Math.min(Math.abs(war) / HEAT_FULL, 1);
  const step = a >= 0.5 ? 3 : a >= 0.2 ? 2 : 1;
  return Math.abs(war) < 0.005 ? "is-zero" : `is-${war > 0 ? "b" : "w"}${step}`;
}

const cellHtml = (season, s) => (s ? `<span class="gp-cell ${heat(s.war)}" data-gseason="${season}" title="${escapeHtml(T.seasonWar(season, signed(s.war, 2)))}">${signed(s.war, 2)}</span>`
  : `<span class="gp-cell is-off" data-gseason="${season}" aria-hidden="true"></span>`);

function sparkSvg(row, seasons, top) {
  let run = 0;
  const pts = [];
  seasons.forEach((s, i) => { if (row.seasons[s]) { run += row.seasons[s].war; pts.push([seasons.length > 1 ? 4 + (i * 92) / (seasons.length - 1) : 50, 14 - (run / top) * 11]); } });
  if (!pts.length) return "";
  const [ex, ey] = pts[pts.length - 1];
  return `<svg class="gp-spark${row.tier ? ` is-${row.tier}` : ""}" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true" focusable="false"><line class="gp-zero" x1="0" y1="14" x2="100" y2="14"/>
    ${pts.length > 1 ? `<path d="${pts.map(([x, y], i) => `${i ? "L" : "M"}${x.toFixed(1)} ${y.toFixed(1)}`).join(" ")}"/>` : ""}<circle cx="${ex.toFixed(1)}" cy="${ey.toFixed(1)}" r="2.5"/></svg>`;
}

const tierHtml = (tier) => (tier ? `<span class="gp-tier is-${tier}" data-gtier="${tier}">${escapeHtml(T.tierChip[tier])}</span>` : "");

function gridHeadHtml(ctx, seasons) {
  const g = ctx.grid, totals = mineOf(ctx).totals || {};
  const th = (key, label, cls, under = "") => {
    const on = g.sort === key;
    return `<th scope="col" class="${cls}${on ? " is-sort" : ""}"${on ? ` aria-sort="${g.dir === "asc" ? "ascending" : "descending"}"` : ""}><button type="button" class="ps-sort gp-sort" data-gsort="${escapeHtml(key)}"
      aria-label="${escapeHtml(on ? T.sortedBy(label, g.dir) : T.sortOn(label))}"><span>${escapeHtml(label)}</span>${on ? `<span class="ps-arrow" aria-hidden="true">${g.dir === "asc" ? "▲" : "▼"}</span>` : ""}</button>${under}</th>`;
  };
  const rank = (s) => { const t = totals[s] || {}; return t.rank ? `<span class="gp-rank" title="${escapeHtml(T.rosterRank(t.rank, t.of))}"><span aria-hidden="true">${escapeHtml(ord(t.rank))}</span><span class="visually-hidden">${escapeHtml(T.rosterRank(t.rank, t.of))}</span></span>` : ""; };
  return `<thead><tr>${th("name", T.gridCols.player, "gp-c-name")}<th scope="col" class="gp-c-tier">${escapeHtml(T.gridCols.tier)}</th>${seasons.map((s) => th(s, s, "gp-c-s", rank(s))).join("")}
    <th scope="col" class="gp-c-spark">${escapeHtml(T.gridCols.adding)}</th>${th("weeks", T.gridCols.weeks, "gp-c-n")}${th("total", T.gridCols.total, "gp-c-n")}</tr></thead>`;
}

/* The rows for one state of the filters: a table when wide, rows that open on a phone. */
export function gridHtml(ctx) {
  const g = ctx.grid, seasons = gridSeasons(ctx);
  const all = gridRows(ctx);
  const list = gridList(all, g);
  const count = `<p class="gp-count" aria-live="polite" data-gcount="${list.length}">${escapeHtml(T.shown(list.length))}</p>`;
  if (!all.length) return `<p class="px-none">${escapeHtml(T.noPlayers)}</p>`;
  if (!list.length) return `${count}<p class="rb-empty gp-none">${escapeHtml(T.noMatch)}</p>`;
  const top = Math.max(...all.map((r) => Math.abs(r.war)), 1);
  const dir = (v) => (v >= 0 ? "is-up" : "is-down");
  if (ctx.phone) {
    const shown = g.all ? list : list.slice(0, PHONE_ROWS);
    const rows = shown.map((r) => `<li class="gp-item"><details class="gp-d" data-grow="${escapeHtml(r.id)}"><summary class="gp-sum">${pillHtml(r.pos)}<span class="gp-who">${nameHtml(r.name, r.pos, "nm gp-name", r.id)}${tierHtml(r.tier)}</span>
        <span class="gp-wk">${escapeHtml(T.weeksOf(r.weeks))}</span><strong class="gp-total ${dir(r.war)}">${signed(r.war, 2)}</strong></summary>
        <ul class="gp-seasons">${seasons.filter((s) => r.seasons[s]).map((s) => `<li><span class="gp-yr">${escapeHtml(s)}</span>${cellHtml(s, r.seasons[s])}</li>`).join("")}</ul></details></li>`).join("");
    return `${count}<ul class="gp-list">${rows}</ul>${list.length > shown.length ? showMoreHtml(T.showAll(list.length), "data-gall", "gp-more") : ""}`;
  }
  const rows = list.map((r) => `<tr class="gp-row" data-grow="${escapeHtml(r.id)}"><th scope="row" class="gp-c-name"><span class="gp-who">${pillHtml(r.pos)}${nameHtml(r.name, r.pos, "nm gp-name", r.id)}</span></th>
      <td class="gp-c-tier">${tierHtml(r.tier)}</td>${seasons.map((s) => `<td class="gp-c-s">${cellHtml(s, r.seasons[s])}</td>`).join("")}
      <td class="gp-c-spark">${sparkSvg(r, seasons, top)}</td><td class="gp-c-n" data-gweeks>${r.weeks}</td><td class="gp-c-n"><strong class="${dir(r.war)}" data-gtotal>${signed(r.war, 2)}</strong></td></tr>`).join("");
  return `${count}<div class="gp-box" tabindex="0" role="group" aria-label="${escapeHtml(T.gridBox)}" style="--rows:${GRID_ROWS}"><table class="gp-table">${gridHeadHtml(ctx, seasons)}<tbody>${rows}</tbody></table></div>`;
}

/* The card without its rows: heading, tier key and the controls, none of which depend on the filters. */
function gridCardHtml(ctx) {
  const all = gridRows(ctx);
  const has = new Set(all.map((r) => r.pos));
  const seasons = gridSeasons(ctx);
  const key = `<span class="gp-key">${["legend", "icon", "favorite"].map((t) => tierHtml(t)).join("")}</span>`;
  const sorts = [["weeks", T.gridCols.weeks], ["total", T.gridCols.total], ["name", T.gridCols.player], ...seasons.map((s) => [s, s])];
  const controls = all.length ? `<div class="ps-filters gp-filters">${selectHtml(T.position, "gpos", [["", T.allPositions], ...POSITIONS.filter((p) => has.has(p)).map((p) => [p, p])], "")}
      ${selectHtml(T.sortBy, "gsort", sorts, "weeks", "gp-sortpick")}
      <label class="ps-find gp-find"><span class="visually-hidden">${escapeHtml(T.find)}</span><input type="search" data-gq placeholder="${escapeHtml(T.find)}" autocomplete="off" spellcheck="false"></label></div>` : "";
  return `<section class="mg-card gp-card" data-card="grid">${head(helpHtml("mp-help-grid", T.grid, T.grid, T.gridHelp), key)}${controls}<div class="gp-body" data-gridbody></div></section>`;
}

export function playersHtml(ctx) {
  return (ctx.me.current ? lineupHtml(ctx) : "") + byPositionHtml(ctx) + gridCardHtml(ctx);
}

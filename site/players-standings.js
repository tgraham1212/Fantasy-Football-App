/* The Players tab's Standings section (players-page 3.8.5; boards R11-PlayersHub and PH-Players): every
   Player of the season in one list that filters, sorts and grows by 25, drawn from the season's hub
   file (3.8.11). A table at 700 px and wider, two-line rows below that (3.8.5.6). Pure functions.

   Fit (3.8.13): the table has a fixed layout with number columns sized in ch; the Player column takes
   what is left and its name shortens, then wraps (fitNames). Nothing is clipped. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml } from "./names.js?v=__BUILD__";
import { helpHtml } from "./help.js?v=__BUILD__";
import { selectHtml, segHtml, showMoreHtml } from "./list.js?v=__BUILD__";
import { P } from "./players-text.js?v=__BUILD__";
import { pillHtml, mgrHtml, signed } from "./players-awards.js?v=__BUILD__";

export const POSITIONS = ["QB", "RB", "WR", "TE", "K", "DEF"];
export const SORTS = ["war", "mvp", "wpa", "ppg", "games", "name", "mgr"];
export const FIRST_ROWS = 10, MORE_ROWS = 25;
const FIELD = { war: "war", mvp: "mvp_score", wpa: "wpa", ppg: "ppg", games: "games" };
const f2 = (v) => (v == null ? "–" : Number(v).toFixed(2));
const f1 = (v) => (v == null ? "–" : Number(v).toFixed(1));

export const sortsOf = (hub) => SORTS.filter((s) => s !== "wpa" || hub.has_wpa);

/* The Players that pass the filters, in the sort's order (3.8.5.1, 3.8.5.2). A Player with no value for
   the sorted measure comes last either way. f: { pos, mgr, held, q, sort, dir } */
export function standingsList(hub, f, nameOf) {
  const q = (f.q || "").trim().toLowerCase();
  const rows = (hub.players || []).filter((p) => (!f.pos || p.position === f.pos) && (!f.mgr || String(p.manager) === f.mgr)
    && (f.held === "rostered" ? !!p.manager : f.held === "free" ? !p.manager : true) && (!q || String(p.name || "").toLowerCase().includes(q)));
  const sort = sortsOf(hub).includes(f.sort) ? f.sort : "war";
  const up = f.dir === "asc" ? 1 : -1;
  const text = sort === "name" ? (p) => String(p.name || "") : sort === "mgr" ? (p) => (p.manager ? nameOf(p.manager) : "") : null;
  return rows.sort((a, b) => {
    if (text) return up * -1 * text(a).localeCompare(text(b)) || a.id.localeCompare(b.id);   /* high to low on names reads A to Z */
    const x = a[FIELD[sort]], y = b[FIELD[sort]];
    if (x == null || y == null) return (x == null) - (y == null) || b.war - a.war;
    return up * (x - y) || b.war - a.war || a.id.localeCompare(b.id);
  });
}

function stripSvg(p, weeks, top) {
  const W = 110, H = 24, bw = W / Math.max(1, weeks.length);
  const bars = (p.weekly || []).map((v, i) => (v == null
    ? `<rect class="ps-wk is-out" x="${(i * bw + 1).toFixed(1)}" y="${H - 2}" width="${(bw - 2).toFixed(1)}" height="2"/>`
    : `<rect class="ps-wk" x="${(i * bw + 1).toFixed(1)}" y="${(H - Math.max(2, Math.min(H, (v / top) * H))).toFixed(1)}" width="${(bw - 2).toFixed(1)}" height="${Math.max(2, Math.min(H, (v / top) * H)).toFixed(1)}" rx="1.5"/>`)).join("");
  const list = (p.weekly || []).map((v, i) => `${weeks[i]}: ${v == null ? P.didNotPlay : f1(v)}`).join(", ");
  return `<svg class="ps-strip" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${escapeHtml(P.weeklyOf(p.name, list))}">${bars}</svg>`;
}

const wpaHtml = (v) => (v == null ? "–" : `<span class="${v > 0 ? "is-up" : v < 0 ? "is-down" : ""}">${escapeHtml(signed(v))}</span>`);

function controlsHtml(hub, ctx) {
  const f = ctx.f;
  const users = [...new Set((hub.players || []).map((p) => p.manager).filter(Boolean).map(String))].sort((a, b) => ctx.nameOf(a).localeCompare(ctx.nameOf(b)));
  const sorts = sortsOf(hub);
  const label = { war: P.col.war, mvp: P.col.mvp, wpa: P.col.wpa, ppg: P.colLong.ppg, games: P.colLong.games, name: P.col.name, mgr: P.col.mgr };
  return `<div class="ps-filters">
    ${selectHtml(P.position, "pos", [["", P.allPositions], ...POSITIONS.filter((x) => hub.players.some((p) => p.position === x)).map((x) => [x, x])], f.pos)}
    ${selectHtml(P.manager, "mgr", [["", P.everyone], ...users.map((u) => [u, ctx.nameOf(u)])], f.mgr)}
    ${segHtml(P.held, [["data-held", "all", P.heldAll, f.held === "all"], ["data-held", "rostered", P.heldRostered, f.held === "rostered"], ["data-held", "free", P.heldFree, f.held === "free"]], "ps-held")}
    ${selectHtml(P.held, "held", [["all", P.heldAll], ["rostered", P.heldRostered], ["free", P.heldFree]], f.held, "ps-heldpick")}
    ${selectHtml(P.sortBy, "sort", sorts.map((x) => [x, label[x]]), f.sort, "ps-sortpick")}
    <label class="ps-find"><span class="visually-hidden">${escapeHtml(P.find)}</span><input type="search" data-q value="${escapeHtml(f.q)}" placeholder="${escapeHtml(P.find)}" autocomplete="off" spellcheck="false"></label>
  </div>`;
}

function headHtml(hub, ctx) {
  const f = ctx.f;
  const th = (key, label, cls, help) => {
    const on = f.sort === key;
    const btn = `<button type="button" class="ps-sort" data-sort="${key}" aria-label="${escapeHtml(on ? P.sortedBy(label, f.dir) : P.sortOn(label))}"><span>${escapeHtml(label)}</span>${on ? `<span class="ps-arrow" aria-hidden="true">${f.dir === "asc" ? "▲" : "▼"}</span>` : ""}</button>`;
    return `<th scope="col" class="${cls}${on ? " is-sort" : ""}"${on ? ` aria-sort="${f.dir === "asc" ? "ascending" : "descending"}"` : ""}><span class="ps-th">${btn}${help || ""}</span></th>`;
  };
  const q = (id, text, label) => helpHtml(id, "", "", text, P.about(label));
  return `<thead><tr><th scope="col" class="ps-c-n"><span aria-hidden="true">#</span><span class="visually-hidden">${escapeHtml(P.col.rank)}</span></th>${th("name", P.col.name, "ps-c-name")}${th("mgr", P.col.mgr, "ps-c-mgr")}
    ${th("games", P.col.games, "ps-c-g")}${th("ppg", P.col.ppg, "ps-c-ppg")}${th("war", P.col.war, "ps-c-war", q("px-tip-col-war", P.helpWar, P.col.war))}${th("mvp", P.col.mvp, "ps-c-mvp", q("px-tip-col-mvp", P.helpMvp, P.col.mvp))}
    ${hub.has_wpa ? th("wpa", P.col.wpa, "ps-c-wpa", q("px-tip-col-wpa", P.helpWpa, P.col.wpa)) : ""}<th scope="col" class="ps-c-wk">${escapeHtml(P.col.weekly)}</th></tr></thead>`;
}

/* The list's rows: a table when wide, two-line rows on a phone. */
export function bodyHtml(hub, ctx) {
  const f = ctx.f;
  const list = standingsList(hub, f, ctx.nameOf);
  const shown = list.slice(0, f.rows);
  const more = list.length > shown.length ? showMoreHtml(P.more, "data-more", "ps-more") : "";
  const count = `<p class="ps-count" aria-live="polite">${escapeHtml(P.shown(list.length))}</p>`;
  if (!list.length) return `${count}<p class="rb-empty ps-none">${escapeHtml(P.none)}</p>`;
  const measure = f.measure === "wpa" && hub.has_wpa ? "wpa" : "war";
  const maxOf = Math.max(...hub.players.map((p) => p[measure] || 0), 0) || 1;
  const top = Math.max(...hub.players.flatMap((p) => p.weekly || []).map((v) => v || 0), 1);
  const barOf = (p) => `<span class="px-bar ps-bar" aria-hidden="true"><span style="width:${(Math.max(0, Math.min(1, (p[measure] || 0) / maxOf)) * 100).toFixed(1)}%"></span></span>`;
  if (ctx.phone) {
    const sort = sortsOf(hub).includes(f.sort) ? f.sort : "war";
    const key = FIELD[sort] ? sort : "war";
    const unit = { war: P.col.war, mvp: P.colLong.mvpShort, wpa: P.col.wpa, ppg: P.col.ppg, games: P.col.games }[key];
    const val = (p) => (key === "wpa" ? wpaHtml(p.wpa) : key === "games" ? escapeHtml(String(p.games)) : key === "ppg" ? f1(p.ppg) : f2(p[FIELD[key]]));
    return `${count}<ol class="ps-list">${shown.map((p, i) => `<li class="ps-item" data-pid="${escapeHtml(p.id)}"><span class="ps-n">${i + 1}</span>
      <span class="ps-who"><span class="ps-line">${nameHtml(p.name, p.position, "nm ps-name", p.id)}${pillHtml(p.position)}</span>
        <span class="ps-under">${mgrHtml(ctx, p.manager)}<span class="ps-ppg">${escapeHtml(P.aGame(f1(p.ppg)))}</span></span></span>
      <span class="ps-val"><strong>${val(p)}</strong><span class="ps-unit">${escapeHtml(unit)}</span></span></li>`).join("")}</ol>${more}`;
  }
  const rows = shown.map((p, i) => `<tr class="ps-row" data-pid="${escapeHtml(p.id)}"><td class="ps-c-n">${i + 1}</td>
    <th scope="row" class="ps-c-name"><span class="ps-line">${nameHtml(p.name, p.position, "nm ps-name", p.id)}${pillHtml(p.position)}<span class="ps-team">${escapeHtml(p.team || "")}</span></span>${mgrHtml(ctx, p.manager, "ps-under-mgr")}</th>
    <td class="ps-c-mgr">${mgrHtml(ctx, p.manager)}</td><td class="ps-c-g">${p.games}</td><td class="ps-c-ppg">${f1(p.ppg)}</td>
    <td class="ps-c-war"><span class="ps-warcell">${measure === "war" ? barOf(p) : ""}<strong>${f2(p.war)}</strong></span></td><td class="ps-c-mvp">${f2(p.mvp_score)}</td>
    ${hub.has_wpa ? `<td class="ps-c-wpa"><span class="ps-warcell">${measure === "wpa" ? barOf(p) : ""}${wpaHtml(p.wpa)}</span></td>` : ""}<td class="ps-c-wk">${stripSvg(p, hub.weeks || [], top)}</td></tr>`).join("");
  return `${count}<table class="ps-table${hub.has_wpa ? "" : " no-wpa"}" data-bar="${measure}">${headHtml(hub, ctx)}<tbody>${rows}</tbody></table>${more}`;
}

/* The Standings section. ctx: { hub, f: { pos, mgr, held, q, sort, dir, measure, rows }, phone, nameOf, colourOf } */
export function standingsHtml(ctx) {
  const hub = ctx.hub;
  if (!hub) return "";
  const above = hub.players.filter((p) => p.war > 0).length;
  const measure = hub.has_wpa ? segHtml(P.measure, [["data-measure", "war", P.col.war, ctx.f.measure !== "wpa"], ["data-measure", "wpa", P.col.wpa, ctx.f.measure === "wpa"]], "ps-measure") : "";
  return `<div class="px-top"><h2 class="px-h">${escapeHtml(P.standings)}</h2><span class="px-sub">${escapeHtml(P.count(hub.players.length, above))}</span>${measure}</div>
    ${controlsHtml(hub, ctx)}<div id="ps-body" class="ps-body">${bodyHtml(hub, ctx)}</div>`;
}

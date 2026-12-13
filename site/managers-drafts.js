/* The club page's Drafts tab (manager-club-page 4.16.11 to 4.16.11.5 and 4.16.12; board R16-ManagerTabs,
   sections 2, 3 and 6).

   One Manager's part of the draft file (league-draft 4.11): six tiles from the all-drafts summary with the
   rank the build wrote (4.11.4.2), a cell for each of the league's drafts from that draft's own summary,
   every pick in one table, and the three best and worst graded picks. Nothing is calculated here beyond a
   share of picks as a percentage: this file picks the Manager's rows, orders and filters them, and formats.

   Every Pick (4.16.11.4) reuses the roster WAR grid's scrolling box and sorting headings (managers-players.js);
   on a phone it is a list of two-line rows with "Show all". Its Season picker opens on all drafts for a
   Manager with ALL_AT picks or fewer and on the latest draft above that (4.16.11.4.1).

   ctx: see managers.js (me, draft, pf { season, pos, sort, dir, all }, phone). */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml } from "./names.js?v=__BUILD__";
import { helpHtml } from "./help.js?v=__BUILD__";
import { selectHtml, showMoreHtml } from "./list.js?v=__BUILD__";
import { pillHtml } from "./players-awards.js?v=__BUILD__";
import { rankChip, GRID_ROWS } from "./managers-players.js?v=__BUILD__";
import { tileHtml, divergeHtml, signed } from "./managers-trades.js?v=__BUILD__";
import { T, DASH } from "./managers-text.js?v=__BUILD__";

export const ALL_AT = 30;                /* picks up to which Every Pick opens on all drafts (4.16.11.4.1) */
export const PHONE_PICKS = 15;           /* picks the phone list shows before "Show all" (4.16.11.5) */
export const TINT = 0.2;                 /* a class is tinted beyond this much WAR either way (4.16.11.2) */
export const BEST = 3;
const POSITIONS = ["QB", "RB", "WR", "TE", "K", "DEF"];
const f2 = (v) => (v == null ? DASH : `${v < 0 ? "−" : ""}${Math.abs(v).toFixed(2)}`);
const gapText = (v) => (v == null ? DASH : signed(v, 2));
const tone = (v) => (v == null || Math.abs(v) < 0.005 ? "" : v > 0 ? "is-up" : "is-down");
const head = (title, extra = "") => `<div class="px-top"><h2 class="mg-h">${title}</h2>${extra}</div>`;
const nameOf = (p) => `${p.player.first || ""} ${p.player.last || ""}`.trim();
const keyOf = (p) => `${p.season}:${p.no}`;
const who = (p, cls) => nameHtml(nameOf(p), p.player.pos, `nm ${cls}`, p.player.id);

/* The Manager's picks, latest draft first and in pick order (4.16.11.4). */
export function picksOf(ctx) {
  const D = ctx.draft || {};
  const uid = String(ctx.me.user_id);
  const out = [];
  for (const season of Object.keys(D.seasons || {}).sort().reverse()) {
    out.push(...(D.seasons[season].picks || []).filter((p) => String(p.user) === uid).sort((a, b) => a.no - b.no));
  }
  return out;
}

/* The Season picker as it opens (4.16.11.4.1): "" is all drafts. */
export const openingSeason = (ctx, mine) => (mine.length > ALL_AT ? String((ctx.draft || {}).latest || "") : "");
const seasonOf = (ctx, mine) => (ctx.pf.season == null ? openingSeason(ctx, mine) : ctx.pf.season);

/* -- the tiles (4.16.11.1) ------------------------------------------------------------------------------------- */

function tilesHtml(ctx, row, mine) {
  const note = (text) => `<span class="mx-note">${escapeHtml(text)}</span>`;
  const share = (n) => (row.picks ? note(T.shareOf(Math.round((n / row.picks) * 100))) : "");
  const drafts = new Set(mine.map((p) => p.season)).size;
  const tiles = [
    tileHtml("picks", T.dt.picks, String(row.picks), note(T.draftsOf(drafts))),
    tileHtml("gap", T.dt.gap, gapText(row.war_gap_total), row.rank == null ? "" : rankChip(row.rank, row.of, false, T.rankOf(row.rank, row.of)), tone(row.war_gap_total)),
    tileHtml("hits", T.dt.hits, String(row.hits), share(row.hits), "is-up"), tileHtml("busts", T.dt.busts, String(row.busts), share(row.busts), "is-down"),
    tileHtml("steals", T.dt.steals, String(row.steals), note(T.stealNote)), tileHtml("reaches", T.dt.reaches, String(row.reaches), note(T.reachNote)),
  ];
  return `<dl class="mx-tiles md-tiles" data-card="dtiles" style="--tiles:${tiles.length}">${tiles.join("")}</dl>`;
}

/* -- Class by Class (4.16.11.2, 4.16.11.2.1) --------------------------------------------------------------------- */

function classesHtml(ctx) {
  const D = ctx.draft || {};
  const uid = String(ctx.me.user_id);
  const seasons = Object.keys(D.seasons || {}).sort();
  const cells = seasons.map((season) => {
    const body = D.seasons[season];
    const row = (body.summary || []).find((r) => String(r.user) === uid);
    if (!row) return `<li class="md-class is-none" data-class="${escapeHtml(season)}"><strong class="md-yr">${escapeHtml(season)}</strong><span class="md-cline">${escapeHtml(T.classNone)}</span></li>`;
    const total = row.war_gap_total;
    const tint = total == null ? "is-flat" : total > TINT ? "is-up" : total < -TINT ? "is-down" : "is-flat";
    const best = row.best;
    return `<li class="md-class ${tint}" data-class="${escapeHtml(season)}"><span class="md-ctop"><strong class="md-yr">${escapeHtml(season)}</strong>${body.window_complete ? "" : `<span class="md-moving">${escapeHtml(T.moving)}</span>`}</span>
      <strong class="md-ctotal" data-ctotal>${escapeHtml(gapText(total))}</strong><span class="md-cline">${escapeHtml(T.classPicks(row.picks))}</span>
      ${best ? `<span class="md-cline md-cbest">${escapeHtml(T.classBest(`${best.player.first} ${best.player.last}`, signed(best.war_gap, 2)))}</span>` : ""}</li>`;
  }).join("");
  return `<section class="mg-card md-classcard" data-card="classes">${head(escapeHtml(T.classes), `<span class="mg-note">${escapeHtml(T.classesNote)}</span>`)}
      <ul class="md-classes"${ctx.phone ? ` tabindex="0" role="list" aria-label="${escapeHtml(T.classesBox)}"` : ""}>${cells}</ul></section>`;
}

/* -- Every Pick (4.16.11.4 to 4.16.11.4.2, 4.16.11.5) ---------------------------------------------------------------- */

const SORTS = ["order", "name", "war", "slot", "gap"];
const VALUE = { war: (p) => p.war, slot: (p) => p.slot_war, gap: (p) => p.war_gap };

/* Filter by draft and position, then order; a pick without the sorted figure goes last either way. */
export function pickList(mine, f, season) {
  const list = mine.filter((p) => (!season || String(p.season) === String(season)) && (!f.pos || p.player.pos === f.pos));
  const sort = SORTS.includes(f.sort) ? f.sort : "order";
  const flip = f.dir === "asc" ? -1 : 1;
  const order = (a, b) => Number(b.season) - Number(a.season) || a.no - b.no;
  if (sort === "order") return f.dir === "asc" ? list.sort((a, b) => Number(a.season) - Number(b.season) || a.no - b.no) : list;
  if (sort === "name") return list.sort((a, b) => -flip * nameOf(a).localeCompare(nameOf(b)) || order(a, b));
  const v = VALUE[sort];
  return list.sort((a, b) => (v(a) == null ? 1 : 0) - (v(b) == null ? 1 : 0) || (v(a) == null ? 0 : flip * (v(b) - v(a))) || order(a, b));
}

function marksHtml(p) {
  const keys = [p.hit_bust, p.steal_reach].filter((k) => T.marks[k]);
  if (p.keeper) keys.push("keeper");
  return keys.map((k) => `<span class="md-mark is-${k}" data-mark="${k}" title="${escapeHtml(T.markWords[k])}">${escapeHtml(T.marks[k])}</span>`).join("");
}

function headHtml(ctx) {
  const f = ctx.pf;
  const th = (key, label, cls) => {
    const on = (SORTS.includes(f.sort) ? f.sort : "order") === key;
    const dir = f.dir === "asc" ? "asc" : "desc";
    return `<th scope="col" class="${cls}${on ? " is-sort" : ""}"${on ? ` aria-sort="${dir === "asc" ? "ascending" : "descending"}"` : ""}><button type="button" class="ps-sort gp-sort" data-psort="${key}"
      aria-label="${escapeHtml(on ? T.sortedBy(label, dir) : T.sortOn(label))}"><span>${escapeHtml(label)}</span>${on ? `<span class="ps-arrow" aria-hidden="true">${dir === "asc" ? "▲" : "▼"}</span>` : ""}</button></th>`;
  };
  return `<thead><tr>${th("order", T.pc2.season, "md-c-yr")}<th scope="col" class="md-c-pick">${escapeHtml(T.pc2.pick)}</th><th scope="col" class="md-c-pos"><span class="visually-hidden">${escapeHtml(T.pc2.pos)}</span></th>
    ${th("name", T.pc2.player, "md-c-name")}${th("war", T.pc2.war, "md-c-n")}${th("slot", T.pc2.slot, "md-c-n")}${th("gap", T.pc2.gap, "md-c-gap")}<th scope="col" class="md-c-marks">${escapeHtml(T.pc2.marks)}</th></tr></thead>`;
}

function picksBodyHtml(ctx, mine) {
  const f = ctx.pf;
  const list = pickList(mine, f, seasonOf(ctx, mine));
  const count = `<p class="gp-count md-count" aria-live="polite" data-pcount="${list.length}">${escapeHtml(T.pickCount(list.length))}</p>`;
  if (!list.length) return `${count}<p class="rb-empty md-none">${escapeHtml(T.noPickMatch)}</p>`;
  if (ctx.phone) {
    const shown = f.all ? list : list.slice(0, PHONE_PICKS);
    const rows = shown.map((p) => `<li class="md-item" data-pick="${escapeHtml(keyOf(p))}">${pillHtml(p.player.pos)}<span class="md-who">${who(p, "md-name")}<span class="md-sub"><span class="md-when">${escapeHtml(`${p.season} ${p.label}`)}</span>${marksHtml(p)}</span></span>
        <strong class="md-gapv ${tone(p.war_gap)}" data-pgap>${escapeHtml(gapText(p.war_gap))}</strong></li>`).join("");
    return `${count}<ul class="md-list">${rows}</ul>${list.length > shown.length ? showMoreHtml(T.showAll(list.length), "data-pall", "md-more") : ""}`;
  }
  const top = Math.max(...mine.map((p) => Math.abs(p.war_gap || 0)), 0);
  const rows = list.map((p) => `<tr class="md-row" data-pick="${escapeHtml(keyOf(p))}"><th scope="row" class="md-c-yr">${escapeHtml(p.season)}</th><td class="md-c-pick">${escapeHtml(p.label)}</td><td class="md-c-pos">${pillHtml(p.player.pos)}</td>
      <td class="md-c-name">${who(p, "md-name")}</td><td class="md-c-n" data-pwar>${f2(p.war)}</td><td class="md-c-n md-slot" data-pslot>${f2(p.slot_war)}</td>
      <td class="md-c-gap"><span class="md-gap">${divergeHtml(p.war_gap, top)}<strong class="md-gapv ${tone(p.war_gap)}" data-pgap>${escapeHtml(gapText(p.war_gap))}</strong></span></td><td class="md-c-marks"><span class="md-marks">${marksHtml(p)}</span></td></tr>`).join("");
  return `${count}<div class="gp-box md-box" tabindex="0" role="group" aria-label="${escapeHtml(T.picksBox)}" style="--rows:${GRID_ROWS}"><table class="gp-table md-table">${headHtml(ctx)}<tbody>${rows}</tbody></table></div>`;
}

function picksCardHtml(ctx, mine) {
  const f = ctx.pf;
  const seasons = [...new Set(mine.map((p) => String(p.season)))].sort().reverse();
  const has = new Set(mine.map((p) => p.player.pos));
  const sort = SORTS.includes(f.sort) ? f.sort : "order";
  const kind = ((ctx.draft || {}).rules || {}).kind === "rookie" ? "rookie" : "redraft";
  const sorts = [["order", T.pc2.order], ["gap", T.pc2.gap], ["war", T.pc2.war], ["slot", T.pc2.slot], ["name", T.pc2.player]];
  const pickers = `<div class="ps-filters md-filters">${selectHtml(T.pSeason, "pseason", [["", T.pAllDrafts], ...seasons.map((s) => [s, s])], seasonOf(ctx, mine))}
      ${selectHtml(T.position, "ppos", [["", T.allPositions], ...POSITIONS.filter((p) => has.has(p)).map((p) => [p, p])], f.pos)}${selectHtml(T.sortBy, "psort", sorts, sort, "gp-sortpick")}</div>`;
  return `<section class="mg-card md-picks" data-card="picks">${head(helpHtml("md-help-picks", T.everyPick, T.everyPick, T.everyPickHelp[kind]), pickers)}${picksBodyHtml(ctx, mine)}</section>`;
}

/* -- Best Picks and Worst Picks (4.16.11.3) ------------------------------------------------------------------------ */

function extremesHtml(ctx, mine) {
  const graded = mine.filter((p) => p.war_gap != null).sort((a, b) => b.war_gap - a.war_gap || Number(b.season) - Number(a.season) || a.no - b.no);
  const best = graded.slice(0, BEST);
  const worst = graded.slice(best.length).slice(-BEST).reverse();          /* no pick is on both lists */
  const row = (p) => `<li class="md-top" data-pick="${escapeHtml(keyOf(p))}"><span class="md-when">${escapeHtml(`${p.season} ${p.label}`)}</span>${pillHtml(p.player.pos)}${who(p, "md-name")}<strong class="md-gapv ${tone(p.war_gap)}" data-pgap>${escapeHtml(gapText(p.war_gap))}</strong></li>`;
  const card = (key, cls, title, rows, none) => `<section class="mg-card ${cls}" data-card="${key}">${head(escapeHtml(title))}${rows.length ? `<ol class="md-tops">${rows.map(row).join("")}</ol>` : `<p class="mx-none">${escapeHtml(none)}</p>`}</section>`;
  return card("best-picks", "md-best", T.bestPicks, best, T.picksNone) + card("worst-picks", "md-worst", T.worstPicks, worst, graded.length ? T.picksNoOther : T.picksNone);
}

export function draftsHtml(ctx) {
  const D = ctx.draft || {};
  const row = (D.all_drafts || []).find((r) => String(r.user) === String(ctx.me.user_id));
  const mine = picksOf(ctx);
  if (!row || !mine.length) return `<section class="mg-card mx-nonecard" data-card="nopicks"><p class="mx-noline">${escapeHtml(T.noPicks(ctx.me.name))}</p></section>`;
  return `${tilesHtml(ctx, row, mine)}${classesHtml(ctx)}${picksCardHtml(ctx, mine)}<div class="md-side">${extremesHtml(ctx, mine)}</div>`;
}

/* History Record Book at /next/ (history-page 4.14.6 to 4.14.7, board R8-RecordBook, phone option H2).
   Pure drawing from record-book.json (league-records 4.8.9): every entry that makes a top 25 under some
   Manager, season and position filter, with its league rank (rank) and position rank (prank). A filter keeps
   the matching entries in rank order, so a Manager's or a season's list fills its top 5 and top 25 while
   keeping the league ranks. history.js owns state, the address and events.

   ctx (from history.js) adds: B (record-book.json), kind ("teams" | "players"), cat, f { season, mgr, pos },
   latestWeek, managersList. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml } from "./names.js?v=__BUILD__";
import { CAT, RB } from "./history-text.js?v=__BUILD__";
import { whoHtml, posPill } from "./history-overview.js?v=__BUILD__";

export const TEAM_CATS = ["high_team", "low_team", "blowout", "closest", "high_loss", "low_win", "high_matchup", "low_matchup"];
export const PLAYER_CATS = ["best_games", "season_war", "bench_games", "career_war", "career", "championships"];
const SEASONLESS = new Set(["career_war", "career", "championships"]);   // no season to filter on (owner, 2026-11-29)
const EITHER_SIDE = new Set(["high_matchup", "low_matchup", "closest"]); // both Managers share the game
const POSITIONS = ["ALL", "QB", "RB", "WR", "TE", "DEF", "K"];

export const kindOf = (cat) => (PLAYER_CATS.includes(cat) ? "players" : "teams");

export function valueText(cat, v) {
  if (v == null) return "";
  if (cat === "closest" || cat === "season_war" || cat === "career_war") return Number(v).toFixed(2);
  if (cat === "career") return Math.round(v).toLocaleString("en-US");
  if (cat === "championships") return String(v);
  return Number(v).toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
}

/* Positions the league has a Player list for (K only where the league starts one). */
export function positionsOf(B) {
  const have = new Set(((B.players || {}).best_games || []).map((e) => e.position));
  return POSITIONS.filter((p) => p === "ALL" || have.has(p));
}

/* The rows a list shows under the filters (4.14.6.4), in rank order with their league (or position) ranks. */
export function entriesFor(B, cat, f) {
  const notes = [];
  let rows;
  if (kindOf(cat) === "teams") rows = (B.teams || {})[cat] || [];
  else {
    rows = (B.players || {})[cat] || [];
    if (f.pos && f.pos !== "ALL") rows = rows.filter((e) => e.position === f.pos).map((e) => ({ ...e, rank: e.prank })).sort((a, b) => a.rank - b.rank);
  }
  if (f.season) {
    if (SEASONLESS.has(cat)) notes.push(RB.allSeasonsNote);
    else rows = rows.filter((e) => String(e.season) === String(f.season));
  }
  if (f.mgr) rows = rows.filter((e) => String(e.user) === f.mgr || (EITHER_SIDE.has(cat) && String(e.opp) === f.mgr));
  return { rows, notes };
}

function subLine(e, cat, ctx) {
  const mgr = e.user ? ctx.nameOf(e.user) : RB.freeAgent;
  switch (cat) {
    case "best_games": case "bench_games": return `${mgr}, ${RB.week(e.week, e.season)}`;
    case "season_war": return `${mgr}${e.others ? ` ${RB.others(e.others)}` : ""}, ${e.season}`;
    case "career_war": return RB.span(e.first, e.last);
    case "career": return RB.careerLine(e.games, Number(e.ppg).toFixed(1));
    case "championships": return (e.seasons || []).join(", ");
    default: return RB.versus(RB.week(e.week, e.season), ctx.nameOf(e.opp));
  }
}

export function rowHtml(e, cat, ctx) {
  const gold = e.rank === 1;
  const current = e.season != null && String(e.season) === String(ctx.B.current_season);
  const tags = [];
  if (current) tags.push(`<span class="award-tag tag-silver">${escapeHtml(e.season)}</span>`);
  if (current && e.week && e.week === ctx.latestWeek) tags.push(`<span class="award-tag tag-new">${escapeHtml(RB.newWeek)}</span>`);
  const who = kindOf(cat) === "teams" ? whoHtml(ctx, e.user, "", false) :   /* former names link from Overview, not from 52 px rows */ `<span class="hx-who">${posPill(e.position)}${nameHtml(e.name || e.player_id, e.position, "nm rb-pname")}</span>`;
  return `<li class="rb-row${gold ? " is-gold" : ""}">
    <span class="rb-rank">${e.rank ?? "–"}</span>
    <span class="rb-main">${who}<span class="rb-meta"><span class="rb-sub">${escapeHtml(subLine(e, cat, ctx))}</span>${tags.join("")}</span></span>
    <span class="rb-v">${escapeHtml(valueText(cat, e.value))}</span></li>`;
}

/* The rank column widens to the longest rank in the list (ranks reach four digits under a filter). */
const rankWidth = (rows) => `style="--rk:${Math.max(2, ...rows.map((e) => String(e.rank ?? "").length))}"`;

function listHtml(cat, ctx, n) {
  const { rows, notes } = entriesFor(ctx.B, cat, ctx.f);
  const shown = rows.slice(0, n);
  const note = notes.length ? `<p class="rb-note">${escapeHtml(notes.join(" · "))}</p>` : "";
  if (!shown.length) return `${note}<p class="rb-empty">${escapeHtml(RB.empty)}</p>`;
  return `${note}<ol class="rb-list" ${rankWidth(shown)}>${shown.map((e) => rowHtml(e, cat, ctx)).join("")}</ol>`;
}

function cardHtml(cat, ctx) {
  const { rows } = entriesFor(ctx.B, cat, ctx.f);
  const more = rows.length > 0 ? `<button type="button" class="hx-link rb-top25" data-top25="${cat}">${escapeHtml(RB.top25)}</button>` : "";
  return `<section class="rb-card${ctx.target === cat ? " is-target" : ""}" id="rb-${cat}" data-cat="${cat}">
    <div class="hx-top"><h3 class="rb-h">${escapeHtml(CAT[cat])}</h3>${more}</div>${listHtml(cat, ctx, 5)}</section>`;
}

function segHtml(label, items) {
  return `<div class="rb-seg" role="group" aria-label="${escapeHtml(label)}">${items.map(([attr, value, text, on]) =>
    `<button type="button" ${attr}="${escapeHtml(value)}" aria-pressed="${on}">${escapeHtml(text)}</button>`).join("")}</div>`;
}

function filtersHtml(ctx) {
  const season = String(ctx.L.season);
  const opts = ctx.managersList.map((u) => `<option value="${escapeHtml(u)}"${u === ctx.f.mgr ? " selected" : ""}>${escapeHtml(ctx.nameOf(u))}</option>`).join("");
  const pos = ctx.kind === "players" ? segHtml(RB.position, positionsOf(ctx.B).map((p) => ["data-pos", p, p === "ALL" ? RB.allPositions : p, (ctx.f.pos || "ALL") === p])) : "";
  return `<div class="rb-filters">
    ${segHtml(RB.kindLabel, [["data-kind", "teams", RB.teams, ctx.kind === "teams"], ["data-kind", "players", RB.players, ctx.kind === "players"]])}
    ${segHtml(RB.seasonLabel, [["data-season-f", "", RB.allSeasons, !ctx.f.season], ["data-season-f", season, season, ctx.f.season === season]])}
    <label class="rb-select"><span class="rb-select-k">${escapeHtml(RB.manager)}</span><select data-filter="mgr"><option value="">${escapeHtml(RB.everyone)}</option>${opts}</select></label>
    ${pos}</div>`;
}

export function recordBookHtml(ctx) {
  const cats = ctx.kind === "players" ? PLAYER_CATS : TEAM_CATS;
  const pick = cats.includes(ctx.cat) ? ctx.cat : cats[0];
  const { rows } = entriesFor(ctx.B, pick, ctx.f);
  const phone = `<div class="rb-phone">
      <label class="rb-picker"><span class="visually-hidden">${escapeHtml(RB.category)}</span><select data-filter="cat">${cats.map((c) => `<option value="${c}"${c === pick ? " selected" : ""}>${escapeHtml(CAT[c])}</option>`).join("")}</select></label>
      <section class="rb-card is-phone" data-cat="${pick}">${listHtml(pick, ctx, 10)}${rows.length > 10 ? `<button type="button" class="rb-showall" data-top25="${pick}">${escapeHtml(RB.showAll)}</button>` : ""}</section>
    </div>`;
  return `${filtersHtml(ctx)}<div class="rb-grid">${cats.map((c) => cardHtml(c, ctx)).join("")}</div>${phone}`;
}

export function top25Html(cat, ctx) {
  const { rows, notes } = entriesFor(ctx.B, cat, ctx.f);
  const note = notes.length ? `<p class="rb-note">${escapeHtml(notes.join(" · "))}</p>` : "";
  return `<h2 class="hk-name" id="hk-title" tabindex="-1" autofocus>${escapeHtml(RB.top25Of(CAT[cat]))}</h2>${note}<ol class="rb-list" ${rankWidth(rows.slice(0, 25))}>${rows.slice(0, 25).map((e) => rowHtml(e, cat, ctx)).join("")}</ol>`;
}

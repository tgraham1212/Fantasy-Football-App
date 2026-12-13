/* The Player profile's Compare tab (player-profile 3.9.16 to 3.9.16.8, 3.9.10.3; board R13-ProfileTabs),
   laid out after the Baseball Savant comparison tool: three columns, the profile's Player in the middle and a
   picked Player on each side, each under his picture, name, season and NFL team; the measures in the groups
   Value, Scoring and Stats; and in each cell a bar with the value in a bubble at its end.

   The bar's length and colour are the Player's percentile for the measure that season against the Players
   at his own position with 6 or more weeks played: every one is in his file already (the build works them
   out), so a value here equals the same value on his Profile tab. The colour runs from --pct-low through
   --neutral to --better-3 (player.css). The best value in a row is bold.

   ctx: { me, season, names, cmp: [left, middle, right] }, each slot null (empty) or
        { side, id, name, position, team, body (his file, or null while loading, or false when it failed), season }

   The address keeps the outer columns as vs=<left>,<right>, each empty or <id> or <id>:<season>. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml } from "./names.js?v=__BUILD__";
import { pillHtml } from "./players-awards.js?v=__BUILD__";
import { T } from "./player-text.js?v=__BUILD__";
import { SILHOUETTE, photoUrl, f1, f2, signed } from "./player-cards.js?v=__BUILD__";

export const SIDES = ["left", "mid", "right"];
const FLEX = new Set(["RB", "WR", "TE"]);
const LOWER = new Set(["consistency", "pos_rank", "pass_int", "pts_allow"]);     /* fewer is better */
const GROUPS = [["value", ["war", "wpa", "points", "pos_rank"]], ["scoring", ["ppg", "floor", "ceiling", "consistency", "weeks"]]];
const ICON = {
  value: '<path d="M7 3h10v3h3v3a4 4 0 0 1-4 4h-.6A4 4 0 0 1 13 15.4V18h3v3H8v-3h3v-2.6A4 4 0 0 1 8.6 13H8a4 4 0 0 1-4-4V6h3zM6 8v1a2 2 0 0 0 1 1.7V8zm12 0h-1v2.7A2 2 0 0 0 18 9z"/>',
  scoring: '<path d="M4 20V10h3.5v10zM10.2 20V4h3.6v16zM16.5 20v-7H20v7z"/>',
  stats: '<path d="M2.5 12C5 7.4 8.4 5.4 12 5.4s7 2 9.5 6.6c-2.5 4.6-5.9 6.6-9.5 6.6S5 16.6 2.5 12zm9.5-3v6m-1.8-4.6h3.6m-3.6 3.2h3.6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
};

/* Quarterbacks; running backs, wide receivers and tight ends together; kickers; defences (3.9.16.1). */
export const groupOf = (position) => (FLEX.has(position) ? "FLEX" : position);

/* vs= -> [left, right], each null or { id, season } */
export function parseVs(text) {
  const parts = String(text || "").split(",").slice(0, 2);
  return [0, 1].map((i) => {
    const [id, season] = String(parts[i] || "").split(":");
    return id ? { id, season: season || null } : null;
  });
}

export function vsText(pair) {
  const one = (s) => (s ? `${s.id}${s.season ? `:${s.season}` : ""}` : "");
  const text = `${one(pair[0])},${one(pair[1])}`;
  return text === "," ? "" : text.replace(/,$/, "");
}

/* The season a column opens on: the current season where he has it and it is not shown for him already,
   else his latest season not shown, else his latest (3.9.16.2). */
export function openSeason(body, current, shown) {
  const seasons = Object.keys(body.seasons).sort();
  const free = seasons.filter((s) => !shown.has(`${body.id}:${s}`));
  if (free.includes(current)) return current;
  return free.length ? free[free.length - 1] : seasons[seasons.length - 1];
}

/* The search results for one empty column: up to eight Players of the comparison group. */
export function compareFoundHtml(names, text, group, side) {
  const q = text.trim().toLowerCase();
  if (q.length < 2) return "";
  const hits = names.filter((n) => groupOf(n.position) === group && String(n.name).toLowerCase().includes(q)).slice(0, 8);
  if (!hits.length) return `<p class="pf-found-none">${escapeHtml(T.findNone)}</p>`;
  return `<ul class="pf-found-list">${hits.map((n) => `<li><button type="button" class="pf-found-a cp-pick" data-cpick="${escapeHtml(n.id)}" data-side="${side}"><span class="pf-found-n">${escapeHtml(n.name)}</span>${pillHtml(n.position)}<span class="pf-found-t">${escapeHtml(n.team || "")}</span></button></li>`).join("")}</ul>`;
}

const seasonOf = (slot) => (slot && slot.body ? slot.body.seasons[slot.season] : null);
const rated = (S) => Boolean(S && S.ratings.rows.ppg && S.ratings.rows.ppg.p != null);
const whole = (v) => Math.round(Number(v)).toLocaleString("en-US");

/* [value, percentile, text] of one measure for one column, or null when he has none. */
function measure(slot, key) {
  const S = seasonOf(slot);
  if (!S) return null;
  const row = S.ratings.rows[key];
  if (row) {
    if (row.v == null) return null;
    const text = key === "weeks" ? T.weeksOf(row.v, S.scored) : key === "consistency" ? `${Math.round(row.v * 100)}%` : key === "wpa" ? signed(row.v, 2) : key === "war" ? f2(row.v) : f1(row.v);
    return [row.v, row.p, text];
  }
  const pct = S.pct || {};
  if (key === "points") return S.points == null ? null : [S.points, pct.points ?? null, f1(S.points)];
  if (key === "pos_rank") return S.pos_rank == null ? null : [S.pos_rank, pct.pos_rank ?? null, T.rankOfPos(slot.body.position, S.pos_rank)];
  const at = slot.body.columns.indexOf(key);
  if (at < 0 || S.totals[at] == null) return null;
  return [S.totals[at], (pct.cols || [])[at] ?? null, whole(S.totals[at])];
}

/* The rows to draw: [group, [[key, label], ...]]. Win probability added only where every shown season has it;
   the stat columns only where every shown position has them (3.9.16.4). */
export function compareRows(slots) {
  const shown = slots.filter((s) => s && s.body);
  const out = GROUPS.map(([g, keys]) => [g, keys.filter((k) => k !== "wpa" || shown.every((s) => measure(s, "wpa"))).map((k) => [k, T.cr[k]])]);
  if (shown.length) {
    const shared = shown[0].body.columns.filter((k) => shown.every((s) => s.body.columns.includes(k)));
    const mixed = new Set(shown.map((s) => s.body.position)).size > 1;
    if (shared.length) out.push([mixed ? "shared" : "stats", shared.map((k) => [k, T.colLong[k] || T.col[k] || k])]);
  }
  return out;
}

/* The column holding the best value of a row, or -1: the lowest where fewer is better, none on a tie, and
   none for position ranks at different positions (3.9.16.3). */
export function bestOf(key, slots, values) {
  const have = values.map((v, i) => (v ? [v[0], i] : null)).filter(Boolean);
  if (have.length < 2) return -1;
  if (key === "pos_rank" && new Set(have.map(([, i]) => slots[i].body.position)).size > 1) return -1;
  const best = LOWER.has(key) ? Math.min(...have.map(([v]) => v)) : Math.max(...have.map(([v]) => v));
  const at = have.filter(([v]) => v === best);
  return at.length === 1 ? at[0][1] : -1;
}

function cellHtml(slot, key, label, value, best) {
  if (!slot) return `<span class="cp-cell is-empty"></span>`;
  if (!value) return `<span class="cp-cell is-empty" data-ccell="${key}" data-side="${slot.side}"></span>`;
  const [, pct, text] = value;
  const who = `${slot.name}, ${slot.season}`;
  if (pct == null) {
    return `<span class="cp-cell" data-ccell="${key}" data-side="${slot.side}" role="img" aria-label="${escapeHtml(`${who}. ${T.cellBare(label, text)}`)}"><span class="cp-track"><span class="cp-val${best ? " is-best" : ""}">${escapeHtml(text)}</span></span></span>`;
  }
  const share = Math.min(100, Math.abs(pct - 50) * 2).toFixed(1);
  return `<span class="cp-cell" data-ccell="${key}" data-side="${slot.side}" data-pct="${pct}" role="img" aria-label="${escapeHtml(`${who}. ${T.cellOf(label, text, Math.round(pct))}`)}"><span class="cp-track"><span class="cp-fill ${pct >= 50 ? "is-hi" : "is-lo"}" style="width:${Math.max(0, Math.min(100, pct)).toFixed(1)}%;--k:${share}%"><span class="cp-bub${best ? " is-best" : ""}">${escapeHtml(text)}</span></span></span></span>`;
}

function headHtml(ctx, slot, side) {
  if (!slot) {
    const group = groupOf(ctx.me.position);
    return `<div class="cp-head is-open" data-chead="${side}"><span class="cp-plus" aria-hidden="true">+</span><div class="cp-find"><span class="cp-find-k">${escapeHtml(T.addPlayer)}</span>
      <input id="cp-q-${side}" type="search" autocomplete="off" placeholder="${escapeHtml(ctx.phone ? T.find : T.findIn[group] || T.find)}" aria-label="${escapeHtml(T.findSide[side])}" data-cfind="${side}"><div class="pf-found cp-found" id="cp-found-${side}" hidden></div></div></div>`;
  }
  const mid = side === "mid";
  const remove = mid ? `<span class="cp-mine">${escapeHtml(T.thisProfile)}</span>`
    : `<button type="button" class="cp-remove" data-cremove="${side}" aria-label="${escapeHtml(T.remove(slot.name))}"><span aria-hidden="true">✕</span> ${escapeHtml(T.removeShort)}</button>`;
  if (slot.body === false) return `<div class="cp-head is-failed" data-chead="${side}"><p class="pf-note" data-cfailed>${escapeHtml(T.couldNot(slot.name))}</p>${remove}</div>`;
  const who = { id: slot.id, position: slot.position, team: slot.team };
  const seasons = slot.body ? Object.keys(slot.body.seasons).sort().reverse() : [slot.season].filter(Boolean);
  const few = slot.body && !rated(seasonOf(slot));
  return `<div class="cp-head" data-chead="${side}" data-cid="${escapeHtml(slot.id)}"><span class="pf-photo cp-photo${slot.position === "DEF" ? " is-logo" : ""}"><img class="pf-img" src="${photoUrl(who)}" alt="" width="64" height="64" loading="lazy" decoding="async" data-photo>${SILHOUETTE}</span>
    <span class="cp-who">${nameHtml(slot.name, slot.position, "nm cp-nm", mid ? null : slot.id)}</span>
    <label class="cp-season"><span class="visually-hidden">${escapeHtml(T.seasonOf(slot.name))}</span><select data-cseason="${side}">${seasons.map((s) => `<option value="${escapeHtml(s)}"${s === slot.season ? " selected" : ""}>${escapeHtml(s)}</option>`).join("")}</select></label>
    <span class="cp-team">${pillHtml(slot.position)}<span>${escapeHtml(slot.team || "")}</span></span>${few ? `<span class="cp-few" data-cfew>${escapeHtml(T.tooFewCompare)}</span>` : ""}${remove}</div>`;
}

export function compareHtml(ctx) {
  const slots = ctx.cmp;
  const alone = !slots[0] && !slots[2];
  const heads = `<div class="cp-heads"><div class="cp-title"><h2 class="pf-h">${escapeHtml(T.compare)}</h2><p class="pf-note">${escapeHtml(T.compareSub)}</p></div>${SIDES.map((side, i) => headHtml(ctx, slots[i], side)).join("")}</div>`;
  const groups = compareRows(slots).map(([g, rows]) => `<section class="cp-group" data-cgroup="${g}"><h3 class="cp-gh"><svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true">${ICON[g === "shared" ? "stats" : g]}</svg>${escapeHtml(T.cg[g])}</h3>
    ${rows.map(([key, label]) => {
      const values = slots.map((s) => (s && s.body ? measure(s, key) : null));
      const best = bestOf(key, slots, values);
      return `<div class="cp-row" data-crow="${key}"><span class="cp-k">${escapeHtml(label)}${LOWER.has(key) ? `<span class="cp-low">${escapeHtml(T.lower)}</span>` : ""}</span>${slots.map((s, i) => cellHtml(s && s.body ? s : null, key, label, values[i], i === best)).join("")}</div>`;
    }).join("")}</section>`).join("");
  return `<article class="pf-card pf-c-compare" data-card="compare">${heads}${groups}${alone ? `<p class="cp-ask" data-cask>${escapeHtml(T.compareAsk)}</p>` : ""}<p class="pf-note cp-note">${escapeHtml(T.compareNote)}</p></article>`;
}

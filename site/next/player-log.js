/* The Player profile's Game Log tab (player-profile 3.9.9 to 3.9.9.2): every scored week of the picked
   season from the Player's file, with opponent, lineup slot or roster state, points, the stat line and
   win probability added where stored; a week he did not play says why; a filter shows all weeks, the
   regular season or the league's playoff weeks.

   ctx: { me, season, S, weeks ("all" | "regular" | "playoffs"), nameOf, colourOf, phone } */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { segHtml } from "./list.js?v=__BUILD__";
import { T } from "./player-text.js?v=__BUILD__";
import { DASH, f1, signed, th, td, statCells, statHeads, statPairs, lineSlot, listHead } from "./player-cards.js?v=__BUILD__";

export const WEEKS = ["all", "regular", "playoffs"];
const played = (l) => l.state === "play" || l.state === "q";

export function logLines(S, weeks) {
  return S.log.filter((l) => weeks === "all" || (weeks === "playoffs") === Boolean(l.po));
}

const weekCell = (l) => `${escapeHtml(T.week(l.w))}${l.po ? ` <span class="pf-po">${escapeHtml(T.playoffTag)}</span>` : ""}`;

export function logHtml(ctx) {
  const { me, S } = ctx;
  const weeks = WEEKS.includes(ctx.weeks) ? ctx.weeks : "all";
  const seg = segHtml(T.weeksLabel, WEEKS.map((k) => ["data-weeks", k, T.weeks[k], k === weeks]), "pf-weeks");
  const lines = logLines(S, weeks);
  const anyWpa = S.log.some((l) => l.wpa != null);
  let body;
  if (!lines.length) {
    body = `<p class="pf-note" data-log-none>${escapeHtml(weeks === "playoffs" ? T.noPlayoffs : T.noWeeks)}</p>`;
  } else if (ctx.rows) {
    body = `<div class="pf-list">${listHead([T.c.week, T.c.opp, T.c.slot, T.c.pts, T.c.rank])}${lines.map((l) => (played(l)
      ? `<details class="pf-lrow" data-week="${l.w}"><summary class="pf-lsum"><span class="pf-l1">${weekCell(l)}</span><span class="pf-l2">${escapeHtml(l.opp || DASH)}</span><span class="pf-l3">${escapeHtml(lineSlot(l))}</span>
          <span class="pf-l4"><strong>${f1(l.pts)}</strong></span><span class="pf-l5">${l.rk ? escapeHtml(T.weekRank(me.position, l.rk)) : ""}</span></summary>${statPairs(me, l.st, l.wpa == null ? [] : [[T.c.wpa, signed(l.wpa, 3)]])}</details>`
      : `<div class="pf-lrow is-out" data-week="${l.w}"><div class="pf-lsum"><span class="pf-l1">${weekCell(l)}</span><span class="pf-lwhy">${escapeHtml(T.notPlayed[l.state] ?? T.notPlayed[""])}</span></div></div>`)).join("")}</div>`;
  } else {
    const span = 4 + me.columns.length + (anyWpa ? 1 : 0);
    body = `<table class="pf-table" data-table="log"><thead><tr>${th(T.c.week, "", "pf-t-l")}${th(T.c.opp, T.cLong.opp, "pf-t-l")}${th(T.c.slot, "", "pf-t-l")}${th(T.c.pts, T.cLong.pts)}${th(T.c.rank, T.rankLong)}${statHeads(me)}${anyWpa ? th(T.c.wpa, "") : ""}</tr></thead>
      <tbody>${lines.map((l) => (played(l)
        ? `<tr data-week="${l.w}">${td(weekCell(l), "pf-t-l")}${td(escapeHtml(l.opp || DASH), "pf-t-l")}${td(escapeHtml(lineSlot(l)), "pf-t-l")}${td(`<strong>${f1(l.pts)}</strong>`)}${td(l.rk ? escapeHtml(T.weekRank(me.position, l.rk)) : DASH, "pf-t-rk")}${statCells(l.st)}${
          anyWpa ? td(l.wpa == null ? DASH : `<span class="${l.wpa >= 0 ? "is-up" : "is-down"}">${signed(l.wpa, 3)}</span>`) : ""}</tr>`
        : `<tr class="is-out" data-week="${l.w}">${td(weekCell(l), "pf-t-l")}<td class="pf-t-l pf-why" colspan="${span}">${escapeHtml(T.notPlayed[l.state] ?? T.notPlayed[""])}</td></tr>`)).join("")}</tbody></table>`;
  }
  return `<article class="pf-card pf-c-log" data-card="log"><div class="px-top"><h2 class="pf-h">${escapeHtml(T.log(ctx.season))}</h2>${seg}</div>${body}</article>`;
}

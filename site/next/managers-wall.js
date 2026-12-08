/* The wall of Manager cards (manager-club-page 4.16.2 to 4.16.2.2; board R14-Managers).

   One card for each current Manager in standings order, the whole card a link to the club page; former
   Managers follow under their own heading in grey. Below 700 px the same cards are rows of a list
   (managers.css): place, colour, name, last five results, record and Playoff Forecast.

   ctx: see managers.js. A card's place, record and Playoff Forecast are the league export's; ELO, the last
   five results and the all-time record are the Manager file's. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { T, DASH, ord } from "./managers-text.js?v=__BUILD__";

export const recordText = (r) => (r ? `${r.wins}–${r.losses}${r.ties ? `–${r.ties}` : ""}` : DASH);
export const pctText = (v) => (v == null ? DASH : v > 0 && v < 0.01 ? "<1%" : v < 1 && v > 0.99 ? ">99%" : `${Math.round(v * 100)}%`);

/* The last results, oldest first: a letter in a coloured square, spoken as one phrase. */
export function formHtml(form) {
  if (!form || !form.length) return "";
  const said = `${T.wall.form}: ${form.map((r) => T.resultWords[r] || r).join(", ")}`;
  return `<span class="mg-form" role="img" aria-label="${escapeHtml(said)}">${form.map((r) => `<span class="mg-res res-${escapeHtml(r)}" aria-hidden="true">${escapeHtml(T.results[r] || r)}</span>`).join("")}</span>`;
}

function cardHtml(ctx, m) {
  const team = ctx.teams.get(String(m.user_id)) || {};
  const tiles = m.tiles || {};
  const place = tiles.position;
  const record = team.wins != null ? recordText(team) : recordText(tiles.record);
  const playoffs = team.playoffs != null ? team.playoffs : (tiles.forecast || {}).playoffs;
  const fig = (k, v, key) => `<span class="mw-fig" data-wfig="${key}"><span class="mw-k">${escapeHtml(k)}</span><strong class="mw-v">${escapeHtml(v)}</strong></span>`;
  return `<li class="mw-item"><a class="mw-card" href="${escapeHtml(ctx.clubHref(m.user_id))}" data-wall="${escapeHtml(m.user_id)}" data-card="wall-${escapeHtml(m.user_id)}" style="--mc:${ctx.colourOf(m.user_id)}">
      <span class="mw-band" aria-hidden="true"></span>
      <span class="mw-place">${place ? `<span class="visually-hidden">${escapeHtml(T.wall.place(place))}</span><span aria-hidden="true">${escapeHtml(ord(place))}</span>` : ""}</span>
      <span class="mw-who"><strong class="mw-name">${escapeHtml(m.name)}</strong><span class="mw-team">${escapeHtml(m.team_name || "")}</span></span>
      <span class="mw-formc">${formHtml(m.form)}</span>
      ${fig(T.wall.record, record, "record")}${fig(T.wall.playoffs, pctText(playoffs), "playoffs")}${fig(T.wall.elo, m.rating ? String(Math.round(m.rating.mu)) : DASH, "elo")}${fig(T.wall.allTime, recordText(m.all_time), "alltime")}
    </a></li>`;
}

function formerHtml(ctx, m) {
  const n = ((m.history || {}).finishes || []).length;
  return `<li class="mw-item"><a class="mw-card is-former" href="${escapeHtml(ctx.clubHref(m.user_id))}" data-wall="${escapeHtml(m.user_id)}" data-card="wall-${escapeHtml(m.user_id)}" style="--mc:var(--mgr-former)">
      <span class="mw-band" aria-hidden="true"></span>
      <span class="mw-who"><strong class="mw-name">${escapeHtml(m.name)}</strong><span class="mw-team">${escapeHtml(T.wall.seasons(m.first, m.last, n))}</span></span>
      <span class="mw-fig" data-wfig="alltime"><span class="mw-k">${escapeHtml(T.wall.allTime)}</span><strong class="mw-v">${escapeHtml(recordText(m.all_time))}</strong></span>
    </a></li>`;
}

export function wallHtml(ctx) {
  const now = ctx.list.filter((m) => m.current);
  const former = ctx.list.filter((m) => !m.current);
  return `<h1 class="page-title">${escapeHtml(T.title)}</h1>
    <ul class="mw-grid" data-wallgroup="current">${now.map((m) => cardHtml(ctx, m)).join("")}</ul>
    ${former.length ? `<h2 class="mw-h">${escapeHtml(T.former)}</h2><ul class="mw-grid is-former" data-wallgroup="former">${former.map((m) => formerHtml(ctx, m)).join("")}</ul>` : ""}`;
}

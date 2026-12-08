/* The club page's Overview tab (manager-club-page 4.16.4 to 4.16.4.5.1; boards R7-Overview and R15-ClubPage).

   A current Manager: Roster, This Season, Every Season and Club Legends. A former Manager: a summary of
   their time in the league in place of the first two (4.16.4.4). Each function returns HTML from files the
   build writes; the only arithmetic here is a Player's rank at his position within the Players hub file.

   ctx: see managers.js (me, L, rw, hub, records, colourOf, nameOf, weekHref, season, teamCount).

   Fit (4.16.7): rows are grids or table rows whose text cells shrink and wrap; numbers never wrap. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml } from "./names.js?v=__BUILD__";
import { helpHtml } from "./help.js?v=__BUILD__";
import { pillHtml } from "./players-awards.js?v=__BUILD__";
import { T, DASH, ord } from "./managers-text.js?v=__BUILD__";
import { formHtml, recordText, pctText } from "./managers-wall.js?v=__BUILD__";

export const WAR_SCALE = 1.5;                               /* the roster's WAR bar is full at this many wins (board R7-Overview) */
const FLEX_SLOTS = new Set(["FLEX", "WRRB_FLEX", "REC_FLEX", "WRRBTE_FLEX"]);
const GROUP_OF = { BN: "bench", IR: "ir", TX: "taxi" };
const f1 = (n) => Number(n).toFixed(1);
const f2 = (n) => Number(n).toFixed(2);
export const signed = (v, d) => { const t = Math.abs(v).toFixed(d); return Number(t) === 0 ? t : `${v < 0 ? "−" : "+"}${t}`; };
const thousands = (n, d = 1) => Number(n).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
const head = (title, extra = "") => `<div class="px-top"><h2 class="mg-h">${title}</h2>${extra}</div>`;

/* Player id -> { war, rank } from the hub file: rank at his position by season WAR, 1 the best. */
export function hubRanks(hub) {
  const out = new Map();
  const groups = new Map();
  for (const p of (hub && hub.players) || []) { if (!groups.has(p.position)) groups.set(p.position, []); groups.get(p.position).push(p); }
  for (const list of groups.values()) [...list].sort((a, b) => b.war - a.war).forEach((p, i) => out.set(String(p.id), { war: p.war, rank: i + 1 }));
  return out;
}

/* -- Roster (4.16.4.5, 4.16.4.5.1) ---------------------------------------------------------------------------- */

/* A lineup slot: a starting slot in its position's colour, FLEX in the three it can hold, injured reserve
   and taxi tinted (not solid, so neither reads as a starter), bench plain. */
export function slotHtml(slot) {
  const s = String(slot || "");
  const kind = FLEX_SLOTS.has(s) ? "flex" : GROUP_OF[s] || "start";
  const cls = kind === "start" ? ` pos-${escapeHtml(s.toLowerCase())}` : "";
  const text = FLEX_SLOTS.has(s) ? T.slots.FLEX : T.slots[s] || s;
  const said = FLEX_SLOTS.has(s) ? T.slotWords.FLEX : T.slotWords[s];
  return `<span class="ms-slot is-${kind}${cls}" data-slot="${escapeHtml(s)}"${said ? ` title="${escapeHtml(said)}"` : ""}>${escapeHtml(text)}</span>`;
}

function rosterRow(p, rec) {
  const war = rec ? rec.war : null;
  const half = war == null ? 0 : Math.min(Math.abs(war) / WAR_SCALE, 1) * 50;
  const dir = war == null ? "" : war >= 0 ? "is-up" : "is-down";
  const bar = war == null ? "" : `<i class="mr-bar ${dir}" style="left:${(war >= 0 ? 50 : 50 - half).toFixed(1)}%;width:${half.toFixed(1)}%"></i>`;
  const sub = [`${p.position || ""}${rec ? rec.rank : ""}`, p.nfl_team, p.status].filter(Boolean).map((t) => escapeHtml(t)).join(" · ");
  return `<tr class="mr-row" data-rplayer="${escapeHtml(p.player_id)}">
      <td class="mr-slot">${slotHtml(p.slot)}</td>
      <td class="mr-who"><span class="mr-line">${nameHtml(p.name, p.position, "nm mr-name", p.player_id)}<span class="mr-team">${escapeHtml(p.nfl_team || "")}</span>${p.status ? `<span class="mr-status">${escapeHtml(p.status)}</span>` : ""}</span><span class="mr-sub">${sub}</span></td>
      <td class="mr-rank">${pillHtml(p.position)}<span class="mr-rk" data-rrank>${rec ? rec.rank : DASH}</span></td>
      <td class="mr-warc"><span class="mr-track" aria-hidden="true">${bar}</span><strong class="mr-warv ${dir}" data-rwar>${war == null ? DASH : signed(war, 2)}</strong></td>
      <td class="mr-ppg">${p.ppg == null ? DASH : f1(p.ppg)}</td>
    </tr>`;
}

export function rosterHtml(ctx) {
  const roster = ctx.me.roster || [];
  const ranks = hubRanks(ctx.hub);
  const groups = [];
  for (const p of roster) {
    const key = GROUP_OF[p.slot] || "starters";
    if (!groups.length || groups[groups.length - 1][0] !== key) groups.push([key, []]);
    groups[groups.length - 1][1].push(p);
  }
  const body = groups.map(([key, rows]) => `<tbody class="mr-group" data-group="${key}"><tr class="mr-ghead${key === "starters" ? " is-first" : ""}"><th colspan="${ctx.phone ? 4 : 5}" scope="rowgroup">${escapeHtml(T.groups[key])}</th></tr>${rows.map((p) => rosterRow(p, ranks.get(String(p.player_id)))).join("")}</tbody>`).join("");
  return `<section class="mg-card mr-card" data-card="roster">${head(escapeHtml(T.roster))}
      ${roster.length ? `<table class="mr-table"><thead><tr><th class="mr-slot" scope="col"><span class="visually-hidden">${escapeHtml(T.slotWords.BN)}</span></th><th class="mr-who" scope="col"><span class="visually-hidden">${escapeHtml(T.roster)}</span></th>
        <th class="mr-rank" scope="col">${escapeHtml(T.cols.rank)}</th><th class="mr-warc" scope="col"><span class="mr-long">${escapeHtml(T.cols.war(ctx.season))}</span><span class="mr-short">${escapeHtml(T.cols.warShort)}</span></th><th class="mr-ppg" scope="col">${escapeHtml(T.cols.ppg)}</th></tr></thead>${body}</table>`
    : `<p class="px-none">${escapeHtml(T.noRoster)}</p>`}
    </section>`;
}

/* -- This Season (4.16.4.1) --------------------------------------------------------------------------------- */

/* The Playoff Forecast after each week as a line, one point a forecast week. The figure beside the heading is
   the league file's Forecast now; when that is newer than the last weekly point (games of the week in
   progress), a dashed step leads to a ring at today's value. */
function forecastHtml(ctx) {
  const hist = ((ctx.L.history || {}).teams || {})[String(ctx.me.roster_id)] || {};
  const series = (hist.playoffs || []).filter((v) => v != null);
  const team = ctx.teams.get(String(ctx.me.user_id)) || {};
  const now = team.playoffs != null ? team.playoffs : series[series.length - 1];
  if (!series.length || now == null) return "";
  const moved = Math.abs(now - series[series.length - 1]) >= 0.005;
  const w = 400, h = 84, n = series.length + (moved ? 1 : 0);
  const at = (v, i) => [n > 1 ? (i * (w - 12)) / (n - 1) + 6 : w / 2, h - 6 - v * (h - 12)];
  const pts = series.map(at);
  const path = pts.map(([x, y], i) => `${i ? "L" : "M"}${x.toFixed(1)} ${y.toFixed(1)}`).join(" ");
  const end = moved ? at(now, n - 1) : null;
  const last = pts[pts.length - 1];
  const all = [...series, now];
  const said = T.forecastOf(pctText(now), series.length, pctText(Math.min(...all)), pctText(Math.max(...all)));
  return `<div class="mt-fc"><div class="mt-fchead"><span class="mt-k">${escapeHtml(T.forecast)}</span><strong class="mt-fcv" data-forecast>${escapeHtml(pctText(now))}</strong></div>
      <svg class="mt-line" viewBox="0 0 ${w} ${h}" role="img" aria-label="${escapeHtml(said)}"><line class="mt-mid" x1="0" y1="${h / 2}" x2="${w}" y2="${h / 2}"/><path class="mt-path" d="${path}"/>
        ${end ? `<path class="mt-path is-now" d="M${last[0].toFixed(1)} ${last[1].toFixed(1)} L${end[0].toFixed(1)} ${end[1].toFixed(1)}"/><circle class="mt-now" data-now cx="${end[0].toFixed(1)}" cy="${end[1].toFixed(1)}" r="4.5"/>` : ""}
        ${pts.map(([x, y], i) => `<circle class="mt-pt${i === pts.length - 1 && !end ? " is-last" : ""}" data-pt cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${i === pts.length - 1 && !end ? 4.5 : 2.5}"/>`).join("")}</svg></div>`;
}

function gamesHtml(ctx) {
  const tiles = ctx.me.tiles || {};
  const last = tiles.last_result, next = tiles.next;
  const box = (href, key, inner) => (href ? `<a class="mt-game" href="${escapeHtml(href)}" data-game="${key}">${inner}</a>` : `<div class="mt-game" data-game="${key}">${inner}</div>`);
  const lastHtml = last ? box(String(last.season) === ctx.season ? ctx.weekHref(last.week) : null, "last",
    `<span class="mt-k">${escapeHtml(T.weekOf(last.week))}</span><strong class="mt-gv">${escapeHtml((last.result === "W" ? T.wonBy : last.result === "L" ? T.lostBy : T.tiedAt)(f1(last.points), f1(last.opp_points)))}</strong><span class="mt-gs">${escapeHtml(T.against(ctx.nameOf(last.opp_user)))}</span>`) : "";
  const nextHtml = next && !next.final ? box(ctx.weekHref(next.week), "next",
    `<span class="mt-k">${escapeHtml(T.nextWeek(next.week))}</span><strong class="mt-gv">${escapeHtml(ctx.nameOf(next.opp_user))}</strong><span class="mt-gs">${escapeHtml(next.win_prob == null ? "" : T.winForecast(pctText(next.win_prob)))}</span>`)
    : box(null, "next", `<span class="mt-gs">${escapeHtml(T.seasonOver)}</span>`);
  return `<div class="mt-games">${lastHtml}${nextHtml}</div>`;
}

export function seasonHtml(ctx) {
  const m = ctx.me, tiles = m.tiles || {};
  const team = ctx.teams.get(String(m.user_id)) || {};
  const figs = [[T.now.record, team.wins != null ? recordText(team) : recordText(tiles.record), "record"], [T.now.place, tiles.position ? ord(tiles.position) : DASH, "place"],
    [T.now.points, tiles.points_for == null ? DASH : thousands(tiles.points_for), "points"], [T.now.elo, m.rating ? String(Math.round(m.rating.mu)) : DASH, "elo"]];
  return `<section class="mg-card mt-card" data-card="season">${head(escapeHtml(T.thisSeason), formHtml(m.form))}
      <dl class="mt-figs">${figs.map(([k, v, key]) => `<div class="mt-fig" data-now="${key}"><dt>${escapeHtml(k)}</dt><dd>${escapeHtml(v)}</dd></div>`).join("")}</dl>
      ${forecastHtml(ctx)}${gamesHtml(ctx)}
    </section>`;
}

/* -- Every Season (4.16.4.2) -------------------------------------------------------------------------------- */

export function everyHtml(ctx) {
  const m = ctx.me;
  const finishes = (m.history || {}).finishes || [];
  const playoffs = new Set((((m.history || {}).honours || {}).playoffs) || []);
  const n = ctx.teamCount;
  const bars = finishes.map((f) => {
    const kind = !f.final ? "now" : playoffs.has(f.season) ? "playoffs" : "missed";
    const share = Math.max(0, Math.min(1, (n + 1 - f.place) / n));
    return `<li class="me-col" data-season="${escapeHtml(f.season)}" data-kind="${kind}"><span class="me-place" aria-hidden="true">${escapeHtml(ord(f.place))}</span><span class="me-bar is-${kind}" style="--h:${share.toFixed(3)}"></span>
        <span class="me-year" aria-hidden="true">${escapeHtml(f.season)}</span><span class="visually-hidden">${escapeHtml(T.seasonLine(f.season, f.place, T.how[kind]))}</span></li>`;
  }).join("");
  const key = `<span class="me-key"><span><i class="me-sw is-playoffs"></i>${escapeHtml(T.key.playoffs)}</span><span><i class="me-sw is-missed"></i>${escapeHtml(T.key.missed)}</span>${finishes.some((f) => !f.final) ? `<span><i class="me-sw is-now"></i>${escapeHtml(T.key.now)}</span>` : ""}</span>`;
  return `<section class="mg-card me-card" data-card="every">${head(escapeHtml(T.everySeason), key)}<ol class="me-bars">${bars}</ol></section>`;
}

/* -- Club Legends (4.16.4.3) -------------------------------------------------------------------------------- */

export function legendsHtml(ctx) {
  const uid = String(ctx.me.user_id);
  const mine = ((((ctx.rw || {}).managers || {})[uid] || {}).players || []);
  const tiers = ["legend", "icon", "favorite"].map((tier) => {
    const rows = mine.filter((p) => p.tier === tier).sort((a, b) => b.war - a.war);
    const chips = rows.length ? rows.map((p) => `<li class="ml-chip" data-legend="${escapeHtml(p.player_id)}">${nameHtml(p.name, p.position, "nm ml-name", p.player_id)}<strong class="ml-war">${f2(p.war)}</strong><span class="ml-n">${escapeHtml(T.seasonsOf((p.tier_counts || {}).counted || p.season_count))}</span></li>`).join("")
      : `<li class="ml-none">${escapeHtml(T.noneYet)}</li>`;
    return `<div class="ml-tier" data-tier="${tier}"><h3 class="ml-t is-${tier}">${escapeHtml(T.tiers[tier])}</h3><ul class="ml-chips">${chips}</ul></div>`;
  }).join("");
  /* one elite season from Legend or Icon, for Players still on the roster: only they can add a season here */
  const on = new Set((ctx.me.roster || []).map((p) => String(p.player_id)));
  const near = !ctx.me.current ? [] : mine.filter((p) => on.has(String(p.player_id)) && (p.next_tier === "legend" || p.next_tier === "icon")).sort((a, b) => (a.next_tier === b.next_tier ? b.war - a.war : a.next_tier === "legend" ? -1 : 1));
  const lines = near.map((p) => `<li class="ml-step" data-step="${escapeHtml(p.next_tier)}">${nameHtml(p.name, p.position, "nm ml-stepn", p.player_id)}<span class="ml-stept">${escapeHtml(T.oneStep(T.tierOne[p.next_tier]))}</span></li>`).join("");
  return `<section class="mg-card ml-card" data-card="legends">${head(helpHtml("ml-help", T.legends, T.legends, T.legendsHelp), `<span class="mg-note">${escapeHtml(T.legendsNote)}</span>`)}
      ${tiers}${lines ? `<ul class="ml-steps">${lines}</ul>` : ""}</section>`;
}

/* -- a former Manager's summary (4.16.4.4) ------------------------------------------------------------------ */

export function summaryHtml(ctx) {
  const m = ctx.me;
  const s = (((ctx.records || {}).standings) || []).find((x) => String(x.user) === String(m.user_id)) || {};
  const finishes = (m.history || {}).finishes || [];
  const diff = s.diff != null ? s.diff : (m.head_to_head || []).reduce((t, r) => t + r.pf - r.pa, 0);
  const lastPlaces = s.last_place != null ? s.last_place : finishes.filter((f) => f.place === ctx.teamCount).length;
  const best = (m.players || {}).best;
  const rows = [
    [T.sum.seasons, escapeHtml(T.seasonsSum(m.first, m.last, finishes.length)), "seasons"], [T.sum.record, escapeHtml(recordText(m.all_time)), "record"],
    [T.sum.pct, escapeHtml(m.all_time && m.all_time.win_rate != null ? `${(m.all_time.win_rate * 100).toFixed(1)}%` : DASH), "pct"],
    [T.sum.places, escapeHtml(finishes.map((f) => ord(f.place)).join(", ") || DASH), "places"], [T.sum.playoffs, escapeHtml(String(((((m.history || {}).honours || {}).playoffs) || []).length)), "playoffs"],
    [T.sum.diff, `<span class="${diff >= 0 ? "is-up" : "is-down"}">${escapeHtml(signed(diff, 1))}</span>`, "diff"], [T.sum.last, escapeHtml(String(lastPlaces)), "last"],
    [T.sum.best, best ? `${nameHtml(best.name, null, "nm ms-best", best.player_id)} <span class="ms-bestw">${escapeHtml(T.bestOf(f2(best.war)))}</span>` : DASH, "best"],
  ];
  return `<section class="mg-card ms-card" data-card="summary">${head(escapeHtml(T.inLeague))}<dl class="ms-rows">${rows.map(([k, v, key]) => `<div class="ms-kv" data-sum="${key}"><dt>${escapeHtml(k)}</dt><dd>${v}</dd></div>`).join("")}</dl></section>`;
}

export function overviewHtml(ctx) {
  return ctx.me.current ? seasonHtml(ctx) + rosterHtml(ctx) + everyHtml(ctx) + legendsHtml(ctx) : summaryHtml(ctx) + everyHtml(ctx) + legendsHtml(ctx);
}

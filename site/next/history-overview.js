/* History Overview at /next/ (history-page 4.14.2 to 4.14.5, board R8-History, phone option H2).
   Pure drawing from records.json, managers.json and the league export; history.js owns state and events.

   ctx: { R (records.json), L (league export), nameOf(u), colourOf(u), isCurrent(u), managerHref(u),
          recordHref(cat), open (Set of opened phone rows), bestOf(u) } */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml } from "./names.js?v=__BUILD__";
import { H, COL, CAT, CARDT } from "./history-text.js?v=__BUILD__";

const fmt1 = (v) => Number(v).toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const fmt2 = (v) => Number(v).toFixed(2);
const pct1 = (p) => `${(p * 100).toFixed(1)}%`;
const posClass = (p) => `pos-${String(p || "").toLowerCase()}`;
const chevron = (open) => `<svg class="hx-chev${open ? " is-open" : ""}" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg>`;

export const tick = (colour) => `<span class="hx-tick" style="background:${colour}"></span>`;

/* A Manager's name: grey and linking to the History card for a former Manager (4.14.3.1, 4.14.5). */
export function whoHtml(ctx, user, cls = "", link = true) {
  const name = escapeHtml(ctx.nameOf(user));
  const label = ctx.isCurrent(user) || !link ? `<span class="hx-name${ctx.isCurrent(user) ? "" : " is-former"}">${name}</span>`
    : `<a class="hx-name hx-former" href="${ctx.managerHref(user)}" data-manager="${escapeHtml(user)}">${name}</a>`;
  return `<span class="hx-who ${cls}">${tick(ctx.colourOf(user))}${label}</span>`;
}

export const posPill = (pos) => pos ? `<span class="pill ${posClass(pos)}">${escapeHtml(pos)}</span>` : "";

/* -- Champions (4.14.2, 4.14.2.1, 4.14.8.1) --------------------------------------------------------------- */

function championHtml(c, ctx) {
  const r = c.record || {};
  const id = `hc-${c.season}`;
  const open = ctx.open.has(id);
  const bp = c.best_player;
  return `<article class="hc-card is-champ${open ? " is-open" : ""}" data-season="${escapeHtml(c.season)}">
    <div class="hc-top"><span class="hc-year">${escapeHtml(c.season)}</span><span class="award-tag tag-gold">${escapeHtml(H.championTag)}</span></div>
    <div class="hc-champ">${whoHtml(ctx, c.champion)}</div>
    <span class="hc-rec">${r.wins}–${r.losses}</span>
    <button type="button" class="hc-open hx-toggle" data-open="${id}" aria-expanded="${open}" aria-controls="${id}-more"><span class="visually-hidden">${escapeHtml(H.detailsOf(c.season))}</span>${chevron(open)}</button>
    <div class="hc-more" id="${id}-more">
      <span class="hc-team">${escapeHtml(c.team_name || "")}${c.team_name ? " · " : ""}${escapeHtml(H.champLine(r.wins, r.losses, fmt1(c.points)))}</span>
      <span>${escapeHtml(H.runnerUp(ctx.nameOf(c.runner_up)))}</span>
      <span>${escapeHtml(H.last(ctx.nameOf(c.last)))}</span>
      ${bp ? `<span>${escapeHtml(H.bestPlayer(bp.name, fmt2(bp.war)))}</span>` : ""}
    </div>
  </article>`;
}

/* The dashed card while the current season has no champion: the Title Forecast leader and the next two. */
function inProgressHtml(ctx) {
  const L = ctx.L;
  if (ctx.R.champions.some((c) => String(c.season) === String(L.season))) return "";
  const teams = (L.teams || []).filter((t) => t.title > 0).sort((a, b) => b.title - a.title);
  if (!teams.length) return "";
  const [fav, ...rest] = teams;
  const pc = (t) => `${(t.title * 100).toFixed(1)}%`;
  return `<article class="hc-card is-progress">
    <div class="hc-top"><span class="hc-year">${escapeHtml(L.season)}</span><span class="award-tag tag-progress">${escapeHtml(H.inProgressTag)}</span></div>
    <div class="hc-champ">${whoHtml(ctx, String(fav.user_id))}</div>
    <span class="hc-rec hc-fc">${pc(fav)}</span>
    <div class="hc-more is-always">
      <span class="hc-team">${escapeHtml(H.favourite(pc(fav)))}</span>
      <span>${rest.slice(0, 2).map((t) => `${escapeHtml(t.display_name)} ${pc(t)}`).join(" · ")}</span>
    </div>
  </article>`;
}

export function championsHtml(ctx) {
  const champs = [...ctx.R.champions].sort((a, b) => String(a.season).localeCompare(String(b.season)));
  return `<h2 class="hx-h">${escapeHtml(H.champions)}</h2><div class="hc-list">${champs.map((c) => championHtml(c, ctx)).join("")}${inProgressHtml(ctx)}</div>`;
}

/* -- All-time standings (4.14.3 to 4.14.3.2) --------------------------------------------------------------- */

function medalsHtml(s) {
  const one = (n, cls) => n ? `<span class="hx-medal ${cls}">${n}</span>` : "";
  return `<span class="hx-medals" title="${escapeHtml(H.finishes(s.first_place, s.second_place, s.third_place))}">${one(s.first_place, "m-gold")}${one(s.second_place, "m-silver")}${one(s.third_place, "m-bronze")}<span class="visually-hidden">${escapeHtml(H.finishes(s.first_place, s.second_place, s.third_place))}</span></span>`;
}

export function diffHtml(diff, max) {
  const w = max ? Math.min(50, Math.abs(diff) / max * 50) : 0;
  const pos = diff >= 0;
  const txt = `${pos ? "+" : "−"}${Math.round(Math.abs(diff)).toLocaleString("en-US")}`;
  return `<span class="hx-diff"><span class="hx-track"><span class="hx-axis"></span><span class="hx-fill ${pos ? "is-up" : "is-down"}" style="${pos ? "left:50%" : `left:${50 - w}%`};width:${w}%"></span></span><span class="hx-dv ${pos ? "is-up" : "is-down"}">${txt}</span></span>`;
}

export function standingsHtml(ctx) {
  const rows = [...ctx.R.standings].sort((a, b) => (a.current === b.current ? (a.rank ?? 99) - (b.rank ?? 99) || b.pct - a.pct : a.current ? -1 : 1));
  const max = Math.max(1, ...rows.map((s) => Math.abs(s.diff)));
  const body = rows.map((s, i) => {
    const r = s.record;
    const id = `hs-${s.user}`;
    const open = ctx.open.has(id);
    const first = !s.current && (i === 0 || rows[i - 1].current);
    return `<tr class="hs-row${s.current ? "" : " is-former"}${first ? " is-divider" : ""}${open ? " is-open" : ""}" data-user="${escapeHtml(s.user)}">
      <td class="hs-rank">${s.rank ?? ""}</td>
      <th scope="row" class="hs-mgr">${whoHtml(ctx, s.user)}</th>
      <td class="hs-seasons">${s.seasons}</td>
      <td class="hs-rec">${r.wins}–${r.losses}${r.ties ? `–${r.ties}` : ""}</td>
      <td class="hs-pct">${pct1(s.pct)}</td>
      <td class="hs-fin">${medalsHtml(s)}</td>
      <td class="hs-po">${s.playoffs}</td>
      <td class="hs-diff">${diffHtml(s.diff, max)}</td>
      <td class="hs-tog"><button type="button" class="hx-toggle" data-open="${id}" aria-expanded="${open}" aria-controls="${id}-more"><span class="visually-hidden">${escapeHtml(H.moreOf(ctx.nameOf(s.user)))}</span>${chevron(open)}</button></td>
    </tr>
    <tr class="hs-more${open ? " is-open" : ""}" id="${id}-more"><td colspan="9"><span>${escapeHtml(COL.seasons)} ${s.seasons}</span><span>${escapeHtml(COL.playoffs)} ${s.playoffs}</span><span>${escapeHtml(COL.diff)} ${diffHtml(s.diff, max)}</span></td></tr>`;
  }).join("");
  return `<h2 class="hx-h">${escapeHtml(H.standings)}</h2>
    <table class="hs-table">
      <thead><tr><th scope="col" class="hs-rank"><span class="visually-hidden">${escapeHtml(COL.rank)}</span></th><th scope="col" class="hs-mgr">${escapeHtml(COL.manager)}</th>
        <th scope="col" class="hs-seasons">${escapeHtml(COL.seasons)}</th><th scope="col" class="hs-rec">${escapeHtml(COL.record)}</th><th scope="col" class="hs-pct">${escapeHtml(COL.pct)}</th>
        <th scope="col" class="hs-fin">${escapeHtml(COL.finishes)}</th><th scope="col" class="hs-po">${escapeHtml(COL.playoffs)}</th><th scope="col" class="hs-diff">${escapeHtml(COL.diff)}</th>
        <th scope="col" class="hs-tog"><span class="visually-hidden">${escapeHtml(COL.manager)}</span></th></tr></thead>
      <tbody>${body}</tbody>
    </table>`;
}

/* -- League record cards (4.14.4) and most titles (4.14.4.1) ----------------------------------------------- */

export function teamRecordLine(e, ctx, cat) {
  if (cat === "high_team" || cat === "low_team") return H.recWeek(ctx.nameOf(e.user), e.week, e.season);
  return H.recOver(ctx.nameOf(e.user), ctx.nameOf(e.opp), e.season);
}

export function leagueRecordsHtml(ctx) {
  const row = (cat, label, value, line) => `<a class="hr-card" href="${ctx.recordHref(cat)}">
      <span class="hr-txt"><span class="hr-k">${escapeHtml(label)}</span><span class="hr-who">${escapeHtml(line)}</span></span>
      <span class="hr-v">${value}</span></a>`;
  const out = [];
  for (const cat of ["high_team", "low_team", "blowout", "closest"]) {
    const e = (ctx.R.weekly[cat] || [])[0];
    if (e) out.push(row(cat, CAT[cat], cat === "closest" ? fmt2(e.value) : fmt1(e.value), teamRecordLine(e, ctx, cat)));
  }
  const g = (((ctx.R.players || {}).best_games || {}).ALL || [])[0];
  if (g) out.push(row("best_games", CAT.bestPlayerGame, fmt1(g.value), H.recPlayer(g.name, g.user ? ctx.nameOf(g.user) : H.aFreeAgent, g.season)));
  return `<div class="hx-top"><h2 class="hx-h">${escapeHtml(H.leagueRecords)}</h2><a class="hx-link" href="${ctx.recordHref("")}">${escapeHtml(H.recordBookLink)}</a></div><div class="hr-list">${out.join("")}</div>`;
}

export function titlesHtml(ctx) {
  const rows = ((((ctx.R.players || {}).championships || {}).ALL) || []).slice(0, 5);
  if (!rows.length) return "";
  return `<h2 class="hx-h">${escapeHtml(H.titles)}</h2><ol class="ht-list">${rows.map((t) => `<li class="ht-row">${posPill(t.position)}${nameHtml(t.name, t.position, "nm ht-name", t.player_id)}
      <span class="ht-dots" title="${escapeHtml(H.titleCount(t.value))}">${"<span class=\"ht-dot\"></span>".repeat(t.value)}<span class="visually-hidden">${escapeHtml(H.titleCount(t.value))}</span></span></li>`).join("")}</ol>`;
}

/* -- The former Manager card (4.14.5) ------------------------------------------------------------------------ */

export function cardHtml(ctx, user) {
  const s = ctx.R.standings.find((x) => String(x.user) === String(user));
  if (!s) return "";
  const r = s.record;
  const held = [];
  for (const [cat, list] of Object.entries(ctx.R.weekly || {})) for (const e of list) if (e.rank === 1 && String(e.user) === String(user)) held.push(`${CAT[cat]}: ${cat === "closest" ? fmt2(e.value) : fmt1(e.value)} (${e.season})`);
  const best = ctx.bestOf(user);
  const max = Math.max(1, ...ctx.R.standings.map((x) => Math.abs(x.diff)));
  return `<div class="hk-head">${tick(ctx.colourOf(user))}<h2 class="hk-name" id="hk-title">${escapeHtml(ctx.nameOf(user))}</h2></div>
    <p class="hk-sub">${escapeHtml(s.current ? "" : CARDT.former)}${s.current ? "" : " · "}${escapeHtml(CARDT.seasons(s.first, s.last_season, s.seasons))}</p>
    <dl class="hk-facts">
      <div><dt>${escapeHtml(COL.record)}</dt><dd>${escapeHtml(CARDT.record(r.wins, r.losses, pct1(s.pct)))}</dd></div>
      <div><dt>${escapeHtml(CARDT.finishes)}</dt><dd>${s.first_place || s.second_place || s.third_place ? medalsHtml(s) : "–"}</dd></div>
      <div><dt>${escapeHtml(COL.playoffs)}</dt><dd>${escapeHtml(CARDT.playoffs(s.playoffs))}</dd></div>
      <div><dt>${escapeHtml(CARDT.diff)}</dt><dd>${diffHtml(s.diff, max)}</dd></div>
      <div><dt>${escapeHtml(CARDT.lastPlace)}</dt><dd>${escapeHtml(CARDT.lastPlaces(s.last_place))}</dd></div>
    </dl>
    ${best ? `<p class="hk-best">${escapeHtml(CARDT.best(best.name, fmt2(best.war)))}</p>` : ""}
    <h3 class="hk-h3">${escapeHtml(CARDT.held)}</h3>
    ${held.length ? `<ul class="hk-held">${held.map((h) => `<li>${escapeHtml(h)}</li>`).join("")}</ul>` : `<p class="hk-none">${escapeHtml(CARDT.heldNone)}</p>`}`;
}

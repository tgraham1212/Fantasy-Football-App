/* The Players tab's Awards section (players-page 3.8.3, 3.8.4; boards R11-PlayersHub and PH-Players):
   the award race cards, the Playoff Awards, Manager of the Year and the All-Fantasy teams, from the
   league's awards file (player-awards 3.7.10). Pure functions returning HTML.

   Fit (3.8.13; next-players-a design.md, decision 5): every row is a grid whose text tracks are
   minmax(0, 1fr) and whose number tracks are sized in ch; Player names go through nameHtml and
   fitNames; nothing is clipped or given an ellipsis. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { managerHtml, nameHtml } from "./names.js?v=__BUILD__";
import { helpHtml } from "./help.js?v=__BUILD__";
import { selectHtml } from "./list.js?v=__BUILD__";
import { P } from "./players-text.js?v=__BUILD__";

export const AWARDS = ["mvp", "rookie", "comeback", "improved", "twelfth_man", "playoff", "moy"];
const RACES = ["mvp", "rookie", "comeback", "improved", "twelfth_man"];

const f2 = (v) => Number(v).toFixed(2);
const f1 = (v) => Number(v).toFixed(1);
export function signed(v, d = 2) {
  const text = Math.abs(v).toFixed(d);
  return Number(text) === 0 ? text : `${v < 0 ? "−" : "+"}${text}`;
}

export const pillHtml = (pos) => (pos ? `<span class="px-pill pos-${escapeHtml(String(pos).toLowerCase())}">${escapeHtml(pos)}</span>` : "");

/* A Manager's name beside his colour tick; a Player on no roster reads "Free agent". `link` false keeps the name
   plain where it sits right under a Player's linked name: two links 17 px apart are too close to pick (WCAG 2.5.8). */
export function mgrHtml(ctx, user, cls = "", link = true) {
  if (!user) return `<span class="px-mgr is-free ${cls}"><span class="px-mgr-n">${escapeHtml(P.freeAgent)}</span></span>`;
  return `<span class="px-mgr ${cls}"><span class="px-tick" style="background:${ctx.colourOf(user)}"></span>${managerHtml(ctx.nameOf(user), link ? user : null, "px-mgr-n")}</span>`;
}

const barHtml = (frac, lead) => `<span class="px-bar${lead ? " is-lead" : ""}" aria-hidden="true"><span style="width:${(Math.max(0, Math.min(1, frac)) * 100).toFixed(1)}%"></span></span>`;

function headHtml(key, extra = "") {
  return `<div class="aw-head"><h3 class="aw-h">${helpHtml(`px-tip-${key}`, P.names[key], P.names[key], P.help[key])}</h3>${extra}</div>`;
}

const VALUE = {
  mvp: (e) => f2(e.score), rookie: (e) => f2(e.score), comeback: (e) => f2(e.score), improved: (e) => signed(e.score), twelfth_man: (e) => f1(e.score),
};
const DETAIL = {
  mvp: (e) => P.detail.war(f2(e.war)),
  rookie: () => "",
  comeback: (e, ctx) => (e.previous_games == null ? "" : P.detail.gamesLast(e.previous_games, Number(ctx.season) - 1)),
  improved: (e) => (e.previous_war == null ? "" : P.detail.fromTo(f2(e.previous_war), f2(e.war))),
  twelfth_man: (e) => (e.bench_weeks == null ? "" : P.detail.benchWeeks(e.bench_weeks)),
};

/* One award race (3.8.3): the leaders in the file's order; "Lead" in progress, "Winner" once final
   (3.8.3.1); a line when the award was not given (3.8.3.2). */
function raceHtml(key, ctx) {
  const race = (ctx.A.player || {})[key];
  const leaders = (race && race.leaders) || [];
  const picked = ctx.award === key ? " is-picked" : "";
  if (!leaders.length) return `<article class="aw-card${picked}" data-card="award-${key}" data-award="${key}">${headHtml(key)}<p class="aw-none">${escapeHtml(P.notGiven)}</p></article>`;
  const top = Math.max(...leaders.map((e) => e.score), 0) || 1;
  const lead = !ctx.final && race.gap != null && leaders.length > 1 ? `<span class="aw-lead">${escapeHtml(P.lead(VALUE[key]({ score: race.gap }).replace(/^\+/, "")))}</span>` : "";
  const rows = leaders.map((e, i) => {
    const detail = DETAIL[key](e, ctx);
    return `<li class="aw-row${i === 0 ? " is-first" : ""}" data-pid="${escapeHtml(e.id)}">
      <span class="aw-n">${i + 1}</span>
      <span class="aw-who"><span class="aw-line">${nameHtml(e.name, e.position, "nm aw-name", e.id)}${pillHtml(e.position)}${i === 0 && ctx.final ? `<span class="px-tag is-gold aw-win">${escapeHtml(P.winner)}</span>` : ""}</span>
        ${barHtml(e.score / top, i === 0)}
        <span class="aw-note">${mgrHtml(ctx, e.manager)}${detail ? `<span class="aw-detail">${escapeHtml(detail)}</span>` : ""}</span></span>
      <span class="aw-v">${escapeHtml(VALUE[key](e))}</span></li>`;
  }).join("");
  return `<article class="aw-card${key === "mvp" ? " is-mvp" : ""}${picked}" data-card="award-${key}" data-award="${key}">${headHtml(key, lead)}<ol class="aw-list">${rows}</ol></article>`;
}

/* The Playoff Awards (3.8.3.3): the Player, Manager and points of a final game; the week of one to come. */
function playoffHtml(ctx) {
  const po = ctx.A.playoff || {};
  const games = [...(po.semi_finals || []).map((g, i) => [P.semi(i + 1), g]), ...(po.championship ? [[P.final, po.championship]] : [])];
  const rows = games.map(([label, g]) => {
    const done = g.status === "final" && g.id;
    const body = done
      ? `<span class="aw-line">${nameHtml(g.name, g.position, "nm aw-name", g.id)}${pillHtml(g.position)}</span><span class="aw-note">${mgrHtml(ctx, g.manager)}<span class="aw-detail">${escapeHtml(P.points(f1(g.points)))}</span></span>`
      : `<span class="aw-note"><span class="aw-detail">${escapeHtml(P.toCome)}</span></span>`;
    return `<li class="po-row${done ? "" : " is-pending"}" data-kind="${escapeHtml(g.kind || "")}"><span class="po-k"><span class="po-label">${escapeHtml(label)}</span><span class="po-week">${escapeHtml(P.week(g.week))}</span></span>${body}</li>`;
  }).join("");
  return `<article class="aw-card${ctx.award === "playoff" ? " is-picked" : ""}" data-card="award-playoff" data-award="playoff">${headHtml("playoff")}${rows ? `<ul class="po-list">${rows}</ul>` : `<p class="aw-none">${escapeHtml(P.notGiven)}</p>`}</article>`;
}

/* Manager of the Year (3.8.3.4): the first five by total, with the record; the first Manager's four parts. */
function moyHtml(ctx) {
  const list = (ctx.A.manager_of_the_year || []).slice(0, 5);
  const rows = list.map((m, i) => {
    const parts = i === 0 ? `<span class="my-parts">${["lineup", "trades", "draft", "pickups"].map((k) =>
      `<span class="my-part" data-part="${k}"><span class="my-part-k">${escapeHtml(P.parts[k])}</span><span class="my-part-v">${escapeHtml(signed(m[k] || 0))}</span></span>`).join("")}</span>` : "";
    return `<li class="my-row${i === 0 ? " is-first" : ""}" data-uid="${escapeHtml(m.user)}"><span class="aw-n">${i + 1}</span>
      <span class="my-who">${mgrHtml(ctx, m.user)}${i === 0 && ctx.final ? `<span class="px-tag is-gold aw-win">${escapeHtml(P.winner)}</span>` : ""}</span>
      <span class="my-rec">${escapeHtml(P.record(m.wins, m.losses))}</span><span class="aw-v">${escapeHtml(f2(m.total))}</span>${parts}</li>`;
  }).join("");
  return `<article class="aw-card${ctx.award === "moy" ? " is-picked" : ""}" data-card="award-moy" data-award="moy">${headHtml("moy")}${rows ? `<ol class="my-list">${rows}</ol>` : `<p class="aw-none">${escapeHtml(P.notGiven)}</p>`}</article>`;
}

/* The All-Fantasy teams (3.8.4): the file's slots in order; WAR for the two teams, points for the rookies. */
function teamHtml(key, title, rows, ctx, value) {
  const body = (rows || []).map((e) => `<li class="tm-row" data-pid="${escapeHtml(e.id)}"><span class="tm-slot">${escapeHtml(e.slot || e.position || "")}</span>
    <span class="tm-who">${nameHtml(e.name, e.position, "nm tm-name", e.id)}${mgrHtml(ctx, e.manager, "tm-mgr", false)}</span><span class="tm-v">${escapeHtml(value(e))}</span></li>`).join("");
  return `<article class="tm-card is-${key}" data-card="team-${key}"><h3 class="tm-h">${escapeHtml(title)}</h3>${body ? `<ol class="tm-list">${body}</ol>` : `<p class="aw-none">${escapeHtml(P.notGiven)}</p>`}</article>`;
}

/* The Awards section's HTML. ctx: { A, season, final, award, nameOf, colourOf, through }. */
export function awardsHtml(ctx) {
  const A = ctx.A;
  if (!A) return "";
  const teams = (A.player || {}).all_fantasy || {};
  const picker = selectHtml(P.award, "award", AWARDS.map((k) => [k, P.names[k]]), ctx.award, "aw-pick");
  return `<div class="px-top"><h2 class="px-h">${escapeHtml(ctx.final ? P.winners(ctx.season) : P.races(ctx.season))}</h2>${!ctx.final && ctx.through ? `<span class="px-sub">${escapeHtml(P.through(ctx.through))}</span>` : ""}</div>
    ${picker}
    <div class="aw-grid">${RACES.map((k) => raceHtml(k, ctx)).join("")}${playoffHtml(ctx)}${moyHtml(ctx)}</div>
    <div class="px-top tm-top"><h2 class="px-h">${helpHtml("px-tip-teams", P.teams, P.teams, P.teamsHelp)}</h2></div>
    <div class="tm-grid">${teamHtml("first", P.first, teams.first, ctx, (e) => f2(e.war))}${teamHtml("second", P.second, teams.second, ctx, (e) => f2(e.war))}${teamHtml("rookie", P.allRookie, (A.player || {}).all_rookie, ctx, (e) => `${f1(e.points)} ${P.pts}`)}</div>`;
}

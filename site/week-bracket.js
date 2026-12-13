/* The playoff bracket on the Week tab (week-page 2.12.6.1, docs/next-site.md).

   Draws the championship bracket from the three playoff week files: rounds as columns, each team
   with its seed and either its final score or its Forecast to reach that round, Projected pairings
   with how often they happen, the place games, and the title line until the final is played (then
   the champion's card in gold). The consolation bracket or toilet bowl follows once its games are in
   the week files. Every game links to that game on the Week page. Colours only from tokens.css.
   Meaningful games only (owner 2026-11-29): the championship bracket leaves out its 5th place game and the
   toilet bowl its 3rd and 5th place games; the consolation bracket keeps all of its games. In the first
   round seed 1's bye sits on top and seed 2's at the bottom. The 3rd place winner is marked in bronze and
   the toilet bowl's "winner" (the lower scorer of its final, who advanced there) is marked too. */

import { escapeHtml, fmt } from "./week-util.js?v=__BUILD__";
import { managerHtml } from "./names.js?v=__BUILD__";

const pct = (p) => `${Math.round(p * 100)}%`;
const REACH = { 1: "playoffs", 2: "semifinal", 3: "final" };   // league export field per round
const ordinal = (n) => `${n}${n % 10 === 1 && n % 100 !== 11 ? "st" : n % 10 === 2 && n % 100 !== 12 ? "nd" : n % 10 === 3 && n % 100 !== 13 ? "rd" : "th"}`;

function roundName(round, rounds, week) {
  const back = rounds - round;
  const name = back === 0 ? /*copy:NX-180*/"Final" : back === 1 ? /*copy:NX-179*/"Semifinals" : back === 2 ? /*copy:NX-178*/"Quarterfinals" : /*copy:NX-181*/`Round ${round}`;
  return `${name}<span class="br-week">${/*copy:NX-182*/`Week ${week}`}</span>`;
}

function teamRow(team, seed, game, ctx, winnersBracket, mark) {
  const played = game.winner != null;
  const rec = ctx.teamOf(team.roster_id);
  const user = rec ? String(rec.user_id) : null;
  const won = played && game.winner === team.roster_id;
  const champion = won && winnersBracket && game.place === 1;
  const third = mark === "third" && won;
  const toilet = mark === "toilet" && played && team.roster_id === toiletWinner(game);
  let right = "";
  if (played) right = `<strong class="br-score">${fmt(team.actual)}</strong>`;
  else if (winnersBracket && !game.place && rec && rec[REACH[game.round]] != null) {
    const p = rec[REACH[game.round]];
    right = `<span class="br-reach" title="${escapeHtml(/*copy:NX-191*/`${pct(p)} to reach this round`)}">${pct(p)}</span>`;
  }
  const badge = champion ? `<span class="br-champ">${/*copy:NX-188*/"Champion"}</span>`
    : third ? `<span class="br-champ">${/*copy:NX-386*/"3rd Place"}</span>` : toilet ? `<span class="br-champ">${/*copy:NX-387*/"Toilet Bowl"}</span>` : "";
  const cls = `${won ? " is-winner" : ""}${champion ? " is-champion" : ""}${third ? " is-third" : ""}${toilet ? " is-toilet" : ""}`;
  const data = `${champion ? ` data-champion="1"` : ""}${third ? ` data-third="1"` : ""}${toilet ? ` data-toilet="1"` : ""}`;
  return `<span class="br-team${cls}"${data}>
    <span class="br-seed">${seed == null ? "" : escapeHtml(seed)}</span>
    <span class="tick" style="background:${user ? ctx.colourOf(user) : "var(--mgr-former)"}"></span>
    <span class="br-name">${escapeHtml(team.display_name)}</span>${badge}${right}</span>`;   /* plain: a click anywhere on a bracket game opens the game */
}

/* The toilet bowl final's "winner": the lower scorer, who advanced there (managers.py: place last) */
function toiletWinner(game) {
  const [a, b] = game.teams;
  if (a.actual == null || b.actual == null) return null;
  return a.actual < b.actual ? a.roster_id : b.actual < a.actual ? b.roster_id : null;
}

function markOf(game, winnersBracket, toiletBowl) {
  if (winnersBracket && game.place === 3) return "third";
  if (!winnersBracket && toiletBowl && game.place === 1) return "toilet";
  return null;
}

/* Meaningful games: the championship bracket without its 5th place game, the toilet bowl without its 3rd
   and 5th place games; the consolation bracket keeps everything */
function shown(game, winnersBracket, toiletBowl) {
  if (winnersBracket) return game.place == null || game.place === 1 || game.place === 3;
  if (toiletBowl) return game.place == null || game.place === 1;
  return true;
}

function gameHtml(game, week, ctx, winnersBracket) {
  const seeds = game.seeds || [];
  const label = game.place && game.place > 1 ? `<span class="br-place">${/*copy:NX-184*/`${ordinal(game.place)} place`}</span>` : "";
  const projected = game.projected
    ? `<span class="br-proj">${/*copy:NX-186*/`Pairing in ${pct(game.frequency || 0)} of Forecasts`}</span>` : "";
  const same = week === ctx.week ? " data-same-week" : "";
  const names = game.teams.map((t) => t.display_name).join(" v ");
  const href = ctx.hrefFor ? ctx.hrefFor(week, game.key) : null;   // null: a past season with no week files, drawn without a link
  const mark = markOf(game, winnersBracket, ctx.toiletBowl);
  const inner = `${label}${game.teams.map((t, i) => teamRow(t, seeds[i], game, ctx, winnersBracket, mark)).join("")}${projected}`;
  if (!href) return `<div class="bracket-game" data-key="${escapeHtml(game.key)}" data-week="${week}" role="group" aria-label="${escapeHtml(names)}">${inner}</div>`;
  return `<a class="bracket-game" href="${href}" data-key="${escapeHtml(game.key)}" data-week="${week}"${same} aria-label="${escapeHtml(names)}">
    ${inner}</a>`;
}

function byeHtml(bye, ctx) {
  const rec = ctx.teamOf(bye.roster_id);
  const user = rec ? String(rec.user_id) : null;
  return `<div class="bracket-bye"><span class="br-team"><span class="br-seed">${escapeHtml(bye.seed)}</span>
    <span class="tick" style="background:${user ? ctx.colourOf(user) : "var(--mgr-former)"}"></span>
    ${managerHtml(bye.display_name, user, "br-name")}<span class="br-reach">${/*copy:NX-183*/"Bye"}</span></span></div>`;
}

function bracketHtml(title, weeks, bracket, byes, ctx) {
  const winners = bracket === "winners";
  const columns = weeks.map((w) => ({ week: w.week, games: (w.games || []).filter((g) => g.bracket === bracket && shown(g, winners, ctx.toiletBowl)) }))
    .filter((c) => c.games.length);
  if (!columns.length) return "";
  const rounds = Math.max(...columns.map((c) => Math.max(...c.games.map((g) => g.round || 1))));
  const cols = columns.map((c, i) => {
    const round = Math.max(...c.games.map((g) => g.round || 1));
    const games = [...c.games].sort((a, b) => (a.place || 0) - (b.place || 0) || (a.match || 0) - (b.match || 0));
    const order = i === 0 ? [...byes].sort((a, b) => (a.seed || 0) - (b.seed || 0)) : [];
    const top = order.slice(0, 1).map((b) => byeHtml(b, ctx)).join("");      // seed 1's bye on top
    const bottom = order.slice(1).map((b) => byeHtml(b, ctx)).join("");   // seed 2's bye at the bottom
    return `<div class="br-col"><h4 class="br-round">${roundName(round, rounds, c.week)}</h4>${top}${games.map((g) => gameHtml(g, c.week, ctx, winners)).join("")}${bottom}</div>`;
  }).join("");
  return `<section class="bracket" data-bracket="${bracket}"><h3 class="recap-h">${escapeHtml(title)}</h3><div class="br-scroll" tabindex="0" role="region" aria-label="${escapeHtml(title)}"><div class="br-cols">${cols}</div></div></section>`;
}

function titleLine(weeks, ctx) {
  const final = weeks.flatMap((w) => w.games || []).find((g) => g.bracket === "winners" && g.place === 1);
  if (final && final.winner != null) return "";
  const top = [...ctx.teams].filter((t) => t.title != null).sort((a, b) => b.title - a.title).slice(0, 3);
  if (!top.length) return "";
  const list = top.map((t) => `${t.display_name} ${pct(t.title)}`).join(", ");
  return `<p class="title-line">${/*copy:NX-187*/`Title: ${escapeHtml(list)}`}</p>`;
}

/* weeks: the playoff week files in order (or a season's stored playoffs block); ctx: { teams, colourOf(user), week, toiletBowl,
   hrefFor(week, key) returning null for no link } */
export function renderBracket(container, weeks, ctx) {
  const byRoster = new Map(ctx.teams.map((t) => [t.roster_id, t]));
  const c = { ...ctx, teamOf: (rid) => byRoster.get(rid) || null };
  const byes = (weeks[0] && weeks[0].byes) || [];
  const champ = bracketHtml(/*copy:NX-177*/"Championship", weeks, "winners", byes.filter((b) => b.bracket === "winners"), c);
  const second = bracketHtml(ctx.toiletBowl ? /*copy:NX-190*/"Toilet bowl" : /*copy:NX-189*/"Consolation", weeks, "losers",
    byes.filter((b) => b.bracket === "losers"), c);
  container.innerHTML = champ + titleLine(weeks, c) + second;
}

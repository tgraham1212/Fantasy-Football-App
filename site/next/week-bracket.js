/* The playoff bracket on the Week tab (week-page 2.12.6.1, docs/next-site.md).

   Draws the championship bracket from the three playoff week files: rounds as columns, each team
   with its seed and either its final score or its Forecast to reach that round, Projected pairings
   with how often they happen, the place games, and the title line until the final is played (then
   the champion's card in gold). The consolation bracket or toilet bowl follows once its games are in
   the week files. Every game links to that game on the Week page. Colours only from tokens.css. */

import { escapeHtml, fmt } from "./week-util.js?v=__BUILD__";

const pct = (p) => `${Math.round(p * 100)}%`;
const REACH = { 1: "playoffs", 2: "semifinal", 3: "final" };   // league export field per round
const ordinal = (n) => `${n}${n % 10 === 1 && n % 100 !== 11 ? "st" : n % 10 === 2 && n % 100 !== 12 ? "nd" : n % 10 === 3 && n % 100 !== 13 ? "rd" : "th"}`;

function roundName(round, rounds, week) {
  const back = rounds - round;
  const name = back === 0 ? /*copy:NX-180*/"Final" : back === 1 ? /*copy:NX-179*/"Semifinals" : back === 2 ? /*copy:NX-178*/"Quarterfinals" : /*copy:NX-181*/`Round ${round}`;
  return `${name}<span class="br-week">${/*copy:NX-182*/`Week ${week}`}</span>`;
}

function teamRow(team, seed, game, ctx, winnersBracket) {
  const played = game.winner != null;
  const rec = ctx.teamOf(team.roster_id);
  const user = rec ? String(rec.user_id) : null;
  const won = played && game.winner === team.roster_id;
  const champion = won && winnersBracket && game.place === 1;
  let right = "";
  if (played) right = `<strong class="br-score">${fmt(team.actual)}</strong>`;
  else if (winnersBracket && !game.place && rec && rec[REACH[game.round]] != null) {
    const p = rec[REACH[game.round]];
    right = `<span class="br-reach" title="${escapeHtml(/*copy:NX-191*/`${pct(p)} to reach this round`)}">${pct(p)}</span>`;
  }
  return `<span class="br-team${won ? " is-winner" : ""}${champion ? " is-champion" : ""}"${champion ? ` data-champion="1"` : ""}>
    <span class="br-seed">${seed == null ? "" : escapeHtml(seed)}</span>
    <span class="tick" style="background:${user ? ctx.colourOf(user) : "var(--mgr-former)"}"></span>
    <span class="br-name">${escapeHtml(team.display_name)}</span>${champion ? `<span class="br-champ">${/*copy:NX-188*/"Champion"}</span>` : ""}${right}</span>`;
}

function gameHtml(game, week, ctx, winnersBracket) {
  const seeds = game.seeds || [];
  const label = game.place && game.place > 1 ? `<span class="br-place">${/*copy:NX-184*/`${ordinal(game.place)} place`}</span>` : "";
  const projected = game.projected
    ? `<span class="br-proj">${/*copy:NX-186*/`Pairing in ${pct(game.frequency || 0)} of Forecasts`}</span>` : "";
  const same = week === ctx.week ? " data-same-week" : "";
  const names = game.teams.map((t) => t.display_name).join(" v ");
  return `<a class="bracket-game" href="${ctx.hrefFor(week, game.key)}" data-key="${escapeHtml(game.key)}" data-week="${week}"${same} aria-label="${escapeHtml(names)}">
    ${label}${game.teams.map((t, i) => teamRow(t, seeds[i], game, ctx, winnersBracket)).join("")}${projected}</a>`;
}

function byeHtml(bye, ctx) {
  const rec = ctx.teamOf(bye.roster_id);
  const user = rec ? String(rec.user_id) : null;
  return `<div class="bracket-bye"><span class="br-team"><span class="br-seed">${escapeHtml(bye.seed)}</span>
    <span class="tick" style="background:${user ? ctx.colourOf(user) : "var(--mgr-former)"}"></span>
    <span class="br-name">${escapeHtml(bye.display_name)}</span><span class="br-reach">${/*copy:NX-183*/"Bye"}</span></span></div>`;
}

function bracketHtml(title, weeks, bracket, byes, ctx) {
  const columns = weeks.map((w) => ({ week: w.week, games: (w.games || []).filter((g) => g.bracket === bracket) })).filter((c) => c.games.length);
  if (!columns.length) return "";
  const rounds = Math.max(...columns.map((c) => Math.max(...c.games.map((g) => g.round || 1))));
  const winners = bracket === "winners";
  const cols = columns.map((c, i) => {
    const round = Math.max(...c.games.map((g) => g.round || 1));
    const games = [...c.games].sort((a, b) => (a.place || 0) - (b.place || 0) || (a.match || 0) - (b.match || 0));
    const top = i === 0 ? byes.map((b) => byeHtml(b, ctx)).join("") : "";
    return `<div class="br-col"><h4 class="br-round">${roundName(round, rounds, c.week)}</h4>${top}${games.map((g) => gameHtml(g, c.week, ctx, winners)).join("")}</div>`;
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

/* weeks: the playoff week files in order; ctx: { teams, colourOf(user), week, toiletBowl, hrefFor(week, key) } */
export function renderBracket(container, weeks, ctx) {
  const byRoster = new Map(ctx.teams.map((t) => [t.roster_id, t]));
  const c = { ...ctx, teamOf: (rid) => byRoster.get(rid) || null };
  const byes = (weeks[0] && weeks[0].byes) || [];
  const champ = bracketHtml(/*copy:NX-177*/"Championship", weeks, "winners", byes.filter((b) => b.bracket === "winners"), c);
  const second = bracketHtml(ctx.toiletBowl ? /*copy:NX-190*/"Toilet bowl" : /*copy:NX-189*/"Consolation", weeks, "losers",
    byes.filter((b) => b.bracket === "losers"), c);
  container.innerHTML = champ + titleLine(weeks, c) + second;
}

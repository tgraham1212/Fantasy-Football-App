/* The Week tab of the redesign at /next/ (week-page 2.12, docs/next-site.md).

   Draws the shown week's games as a list, closest game first, and one game in full (week-game.js).
   At 1000 px and wider both sit side by side; below that the list and the game are one at a time,
   switched by ?game=<key> in the address (pushState, so links and Back work). Every value comes from
   the week file (site/data/<league>/games/week_NN.json) and the league export; the shell calls the
   draw again whenever newer data or a live bundle arrives, and the page redraws in place.
   A finished week adds its recap above the games (week-recap.js, 2.12.7) and, at 1000 px and wider,
   shows the list as a row of result cards above a full-width game (2.12.3). A playoff week adds the
   bracket (week-bracket.js, 2.12.6.1). */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { LIVE_STATES } from "./timeline.js?v=__BUILD__";
import { renderGame } from "./week-game.js?v=__BUILD__";
import { renderRecap } from "./week-recap.js?v=__BUILD__";
import { renderBracket } from "./week-bracket.js?v=__BUILD__";
import { fitNames } from "./names.js?v=__BUILD__";
import { biggestSwing, chipsHtml, escapeHtml, fmt, isPreKickoff, kickoffText, scoreOf, teamColour, wpaText } from "./week-util.js?v=__BUILD__";

const WIDE = window.matchMedia("(min-width: 1000px)");

/* Closest first (2.12.1); a finished week by how close its kickoff win probability was (2.12.5.2). */
export function orderGames(games) {
  return [...games].sort((a, b) => Math.abs(a.teams[0].win_prob - 0.5) - Math.abs(b.teams[0].win_prob - 0.5));
}

/* Playoff weeks: games under Playoffs, Consolation and Toilet bowl (2.12.6). */
const GROUP = { playoffs: /*copy:NX-51*/"Playoffs", consolation: /*copy:NX-50*/"Consolation", toilet: /*copy:NX-52*/"Toilet bowl" };
const NO_GAMES = /*copy:NX-55*/"Games for this week are not available yet.";

function groupName(game, payload) {
  if (game.bracket === "winners") return game.place && game.place > 1 ? GROUP.consolation : GROUP.playoffs;
  if (game.bracket === "losers") return payload.toilet_bowl ? GROUP.toilet : GROUP.consolation;
  return "";
}

const page = { snap: null, payload: null, recap: null, playoffWeeks: null, openGroups: new Set(), drawn: false };

/* -- the list ---------------------------------------------------------------------------------------- */

function dots(team) {
  return `<span class="dots" aria-hidden="true">${(team.lineup || []).map((r) => {
    const played = r.status === "in_progress" || r.status === "final";
    return `<i class="dot pos-${escapeHtml((r.position || "").toLowerCase())}${played ? " is-played" : ""}"></i>`;
  }).join("")}</span>`;
}

function cardHtml(game, ctx) {
  const { kind, teamOf, week, openKey } = ctx;
  const [a, b] = game.teams;
  const pre = isPreKickoff(game);
  const showDots = !pre && kind !== "upcoming";
  const pa = Math.round(a.win_prob * 100);
  const lead = pa >= 50 ? a : b;
  const swing = biggestSwing(game);
  const rows = [a, b].map((t) => {
    const s = scoreOf(t, game, kind);
    const leads = t === lead;
    return `<span class="tick" style="background:${teamColour(teamOf, t.roster_id)}"></span>
      <span class="mgr${leads ? " is-lead" : ""}">${escapeHtml(t.display_name)}</span>
      ${showDots ? dots(t) : "<span></span>"}
      <span class="proj" title="${/*copy:NX-53*/"Forecast final score"}">${pre ? "" : fmt(t.mean)}</span>
      <strong class="score${leads ? "" : " is-trail"}">${fmt(s)}</strong>`;
  }).join("");
  const pct = lead === a ? pa : 100 - pa;
  const winner = kind === "final" && game.winner != null ? game.teams.find((t) => t.roster_id === game.winner) : null;
  if (winner) {   // a finished week's result card: the margin and the winner's kickoff win probability (board R4-WeekFinal)
    const margin = Math.abs(a.actual - b.actual);
    const note = /*copy:NX-200*/`By ${fmt(margin)}, ${Math.round(winner.win_prob * 100)}% at kickoff`;
    return cardShell(game, ctx, rows, `<span class="final-note">${note}</span>`, chipsHtml(game, kind));
  }
  const swingLine = swing ? `<span class="swing">${escapeHtml(swing.name)} ${wpaText(swing.wpa)}</span>`
    : game.projected ? `<span class="swing">${/*copy:NX-84*/`This pairing happens in ${Math.round((game.frequency || 0) * 100)}% of Forecasts`}</span>` : "";
  const foot = `<span class="winbar" style="--a:${pa}%"></span><span class="pct">${pct}% ${escapeHtml(lead.display_name)}</span>`;
  return cardShell(game, ctx, rows, foot, `${chipsHtml(game, kind)}${swingLine}`);
}

function cardShell(game, ctx, rows, foot, meta) {
  const { kind, week, openKey } = ctx;
  const [a, b] = game.teams;
  const href = withLeague(`week.html?week=${week}&game=${encodeURIComponent(game.key)}`);
  const current = game.key === openKey ? ' aria-current="true"' : "";
  const label = `${a.display_name} ${fmt(scoreOf(a, game, kind))}, ${b.display_name} ${fmt(scoreOf(b, game, kind))}`;
  return `<a class="game-card" href="${href}" data-key="${escapeHtml(game.key)}" data-focus-key="card:${escapeHtml(game.key)}"${current} aria-label="${escapeHtml(label)}">
    <span class="card-rows">${rows}</span>
    <span class="card-foot">${foot}</span>
    <span class="card-meta">${meta}</span>
  </a>`;
}

function byeHtml(bye, teamOf) {
  return `<div class="bye-card"><span class="tick" style="background:${teamColour(teamOf, bye.roster_id)}"></span>
    <span class="mgr">${escapeHtml(bye.display_name)}</span><span class="bye-note">${/*copy:NX-54*/`Seed ${escapeHtml(bye.seed)}, on a bye`}</span></div>`;
}

function listHtml(ordered, ctx) {
  const { payload } = ctx;
  if (!payload.playoffs) return ordered.map((g) => cardHtml(g, ctx)).join("");
  const groups = new Map();
  for (const g of ordered) {
    const name = groupName(g, payload) || GROUP.playoffs;
    if (!groups.has(name)) groups.set(name, []);
    groups.get(name).push(g);
  }
  const order = [GROUP.playoffs, GROUP.consolation, GROUP.toilet];
  const byesFor = (n) => (payload.byes || []).filter((b) => (n === GROUP.playoffs && b.bracket === "winners") || (n === GROUP.toilet && b.bracket === "losers"));
  return order.filter((n) => groups.has(n) || byesFor(n).length).map((n) => {
    const byes = byesFor(n);
    return `<h2 class="list-group">${escapeHtml(n)}</h2>${(groups.get(n) || []).map((g) => cardHtml(g, ctx)).join("")}${byes.map((b) => byeHtml(b, ctx.teamOf)).join("")}`;
  }).join("");
}

/* -- drawing ------------------------------------------------------------------------------------------- */

function weekEntry(snap) {
  return (snap.gamesIndex && snap.gamesIndex.weeks || []).find((w) => w.week === snap.week) || null;
}

function openKeyFrom(ordered) {
  const want = new URLSearchParams(location.search).get("game");
  if (want && ordered.some((g) => g.key === want)) return want;
  return WIDE.matches && ordered.length ? ordered[0].key : null;
}

function draw() {
  const { snap, payload } = page;
  const list = document.getElementById("game-list");
  const view = document.getElementById("game-view");
  const status = document.getElementById("week-status");
  const live = document.getElementById("week-live");
  if (!snap) return;
  if (!payload) {
    list.innerHTML = `<p class="empty">${NO_GAMES}</p>`;
    view.innerHTML = "";
    return;
  }
  const keepY = window.scrollY;
  const focusKey = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.focusKey : null;
  const teams = new Map((snap.leagueData.teams || []).map((t) => [t.roster_id, t]));
  const teamOf = (rid) => teams.get(rid) || null;
  const kind = payload.kind;
  const ordered = orderGames(payload.games || []);
  const openKey = openKeyFrom(ordered);
  const ctx = { payload, kind, teamOf, week: payload.week, openKey };

  document.getElementById("week-title").textContent = payload.label || `Week ${payload.week}`;
  const isLive = (payload.games || []).some((g) => LIVE_STATES.has(g.state));
  live.hidden = !isLive;
  live.innerHTML = isLive ? `<span class="live-dot" aria-hidden="true"></span>${/*copy:NX-56*/"Live"}` : "";
  status.textContent = payload.generated_at ? /*copy:NX-57*/`Updated ${kickoffText(payload.generated_at)}` : "";

  document.body.dataset.kind = kind || "";
  document.getElementById("week-final").hidden = kind !== "final";
  document.getElementById("games-title").hidden = kind !== "final";
  drawRecap(snap, payload);
  drawBracket(snap, payload);
  list.innerHTML = ordered.length ? listHtml(ordered, ctx) : `<p class="empty">${NO_GAMES}</p>`;
  const game = ordered.find((g) => g.key === openKey);
  const i = game ? ordered.indexOf(game) : -1;
  const linkTo = (g) => withLeague(`week.html?week=${payload.week}&game=${encodeURIComponent(g.key)}`);
  if (game) {
    renderGame(view, game, {
      ...ctx,
      index: i, total: ordered.length,
      listHref: withLeague(`week.html?week=${payload.week}`),
      prevHref: i > 0 ? linkTo(ordered[i - 1]) : null,
      nextHref: i < ordered.length - 1 ? linkTo(ordered[i + 1]) : null,
      openGroups: page.openGroups,
    });
  } else {
    view.innerHTML = "";
  }
  const showGame = Boolean(new URLSearchParams(location.search).get("game")) && game;
  document.body.dataset.view = showGame ? "game" : "list";
  fitNames(view);
  if (page.drawn) {
    window.scrollTo(0, keepY);
    if (focusKey) {
      const el = document.querySelector(`[data-focus-key="${CSS.escape(focusKey)}"]`);
      if (el) el.focus({ preventScroll: true });
    }
  }
  page.drawn = true;
  document.body.dataset.weekReady = "1";
}

/* Managers by user id, for the recap and bracket (names and colours from the league export). */
function managers(snap) {
  const byUser = new Map((snap.leagueData.teams || []).map((t) => [String(t.user_id), t]));
  const names = Object.fromEntries([...byUser].map(([u, t]) => [u, t.display_name]));
  return {
    names,
    nameOf: (u) => names[u] || u,
    colourOf: (u) => { const t = byUser.get(String(u)); return t && t.colour ? `var(--mgr-${t.colour})` : "var(--mgr-former)"; },
  };
}

function drawRecap(snap, payload) {
  const box = document.getElementById("week-recap");
  box.hidden = payload.kind !== "final";
  if (box.hidden) { box.innerHTML = ""; return; }
  renderRecap(box, page.recap, { ...managers(snap), playoffTeams: snap.leagueData.playoff_teams || 0 });
}

function drawBracket(snap, payload) {
  const box = document.getElementById("week-bracket");
  box.hidden = !payload.playoffs || !page.playoffWeeks;
  if (box.hidden) { box.innerHTML = ""; return; }
  renderBracket(box, page.playoffWeeks, {
    ...managers(snap), teams: snap.leagueData.teams || [], week: payload.week, toiletBowl: Boolean(payload.toilet_bowl),
    hrefFor: (week, key) => withLeague(`week.html?week=${week}&game=${encodeURIComponent(key)}`),
  });
}

async function load(snap) {
  page.snap = snap;
  const entry = weekEntry(snap);
  const key = snap.league.key;
  page.payload = entry ? await fetchData(`data/${key}/games/${entry.file}`).catch(() => null) : null;
  const pad = (w) => String(w).padStart(2, "0");
  page.recap = page.payload && page.payload.kind === "final"
    ? await fetchData(`data/${key}/recaps/week_${pad(page.payload.week)}.json`).catch(() => null) : null;
  page.playoffWeeks = null;
  if (page.payload && page.payload.playoffs) {
    const weeks = (snap.leagueData.playoff_weeks || []).map((w) => (snap.gamesIndex.weeks || []).find((e) => e.week === w)).filter(Boolean);
    const files = await Promise.all(weeks.map((e) => (e.week === page.payload.week ? page.payload : fetchData(`data/${key}/games/${e.file}`).catch(() => null))));
    page.playoffWeeks = files.filter(Boolean);
  }
  draw();
}

/* A click on a card, a step button or All games changes the address without a reload. */
document.addEventListener("click", (e) => {
  const a = e.target.closest("a.game-card, a.game-step, a.all-games, a.bracket-game[data-same-week]");
  if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  e.preventDefault();
  history.pushState(null, "", a.href);
  const toGame = new URLSearchParams(location.search).has("game");
  draw();
  if (!WIDE.matches) window.scrollTo(0, toGame ? 0 : window.scrollY);
  const target = toGame ? document.querySelector("#game-view .game-head") : document.querySelector(`#game-list [data-key="${CSS.escape(new URL(a.href).searchParams.get("game") || "")}"]`);
  if (toGame && !WIDE.matches && target) target.focus({ preventScroll: true });
});

window.addEventListener("popstate", () => draw());
WIDE.addEventListener("change", () => draw());
let resizeTimer = null;
window.addEventListener("resize", () => {
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(() => fitNames(document.getElementById("game-view")), 150);
});

onShell((snap) => { load(snap); });

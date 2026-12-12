/* The Week tab of the redesign at /next/ (week-page 2.12, docs/next-site.md).

   Draws the shown week's games as a list, closest game first, and one game in full (week-game.js).
   At 1000 px and wider both sit side by side; below that the list and the game are one at a time,
   switched by ?game=<key> in the address (pushState, so links and Back work). Every value comes from
   the week file (site/data/<league>/games/week_NN.json) and the league export; the shell calls the
   draw again whenever newer data or a live bundle arrives, and the page redraws in place.
   A finished week adds its recap above the games (week-recap.js, 2.12.7) and, at 1000 px and wider,
   shows the list as a row of result cards above a full-width game (2.12.3). A playoff week adds the
   bracket (week-bracket.js, 2.12.6.1). When a redraw brings newer data of the week on screen, each number
   that moved is highlighted for 4 seconds, green up and red down (2.12.4.3), and each win bar slides to its
   new place (2.12.8.1). */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { liveState } from "./timeline.js?v=__BUILD__";
import { renderGame } from "./week-game.js?v=__BUILD__";
import { renderRecap } from "./week-recap.js?v=__BUILD__";
import { renderBracket } from "./week-bracket.js?v=__BUILD__";
import { fitNames, managerHtml, nameHtml } from "./names.js?v=__BUILD__";
import { biggestSwing, changesBetween, chipsHtml, escapeHtml, fmt, GROUP, groupName, isPreKickoff, kickoffText, scoreOf, shownNumbers, teamColour, teamUser, winBarHtml, wpaText } from "./week-util.js?v=__BUILD__";

const WIDE = window.matchMedia("(min-width: 1000px)");

/* Closest first (2.12.1); a finished week by how close its kickoff win probability was (2.12.5.2). */
export function orderGames(games) {
  return [...games].sort((a, b) => Math.abs(a.teams[0].win_prob - 0.5) - Math.abs(b.teams[0].win_prob - 0.5));
}

const NO_GAMES = /*copy:NX-55*/"Games for this week are not available yet.";


const page = { snap: null, payload: null, recap: null, schedule: null, leaders: null, playoffWeeks: null, openGroups: new Set(), drawn: false, shown: null };

/* -- the list ---------------------------------------------------------------------------------------- */

/* One mark per starter in his position's colour (2.12.1.1.1): a ring before his game, a pulsing dot while it
   is in progress, a tick once it is over. */
function dots(team) {
  return `<span class="dots" aria-hidden="true">${(team.lineup || []).map((r) => {
    const state = r.status === "in_progress" ? " is-live" : r.status === "final" ? " is-done" : "";
    return `<i class="dot pos-${escapeHtml((r.position || "").toLowerCase())}${state}"></i>`;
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
      ${managerHtml(t.display_name, teamUser(teamOf, t.roster_id), `mgr${leads ? " is-lead" : ""}`)}
      ${showDots ? dots(t) : "<span></span>"}
      <span class="proj" title="${/*copy:NX-53*/"Forecast final score"}">${pre ? "" : fmt(t.mean)}</span>
      <strong class="score${leads ? "" : " is-trail"}" data-flash="t:${escapeHtml(game.key)}:${t.roster_id}">${fmt(s)}</strong>`;
  }).join("");
  const winner = kind === "final" && game.winner != null ? game.teams.find((t) => t.roster_id === game.winner) : null;
  if (winner) {   // a finished week's result card: the margin and the winner's kickoff win probability (board R4-WeekFinal)
    const margin = Math.abs(a.actual - b.actual);
    const note = /*copy:NX-200*/`By ${fmt(margin)}, ${Math.round(winner.win_prob * 100)}% at kickoff`;
    return cardShell(game, ctx, rows, `<span class="final-note">${note}</span>`, chipsHtml(game, kind));
  }
  const swingLine = swing ? `<span class="swing">${nameHtml(swing.name, swing.position, "nm", swing.player_id)} ${wpaText(swing.wpa)}</span>`
    : game.projected ? `<span class="swing">${/*copy:NX-84*/`This pairing happens in ${Math.round((game.frequency || 0) * 100)}% of Forecasts`}</span>` : "";
  const foot = winBarHtml(game, teamOf);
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
    ${managerHtml(bye.display_name, teamUser(teamOf, bye.roster_id), "mgr")}<span class="bye-note">${/*copy:NX-54*/`Seed ${escapeHtml(bye.seed)}, on a bye`}</span></div>`;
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
  document.getElementById("week-title").textContent = payload.label || `Week ${payload.week}`;
  const live$ = kind === "current" ? liveState(payload) : null;
  const isLive = Boolean(live$ && live$.live);   // the scoreboard rule (9.9.9, 2.12.4.1)
  const ctx = { payload, kind, teamOf, week: payload.week, openKey, live: isLive };
  live.hidden = !isLive;
  live.innerHTML = isLive ? `<span class="live-dot" aria-hidden="true"></span>${/*copy:NX-56*/"Live"}` : "";
  // a stalled refresh (9.9.9.1): the time the scoreboard was last read, in place of Live
  const dataAt = live$ && live$.stale ? live$.at : payload.generated_at || (live$ && live$.at);
  status.textContent = dataAt ? /*copy:NX-57*/`Updated ${kickoffText(dataAt)}` : "";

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
  highlightChanges(snap, payload);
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

/* The change highlight (2.12.4.3). The numbers of the last drawn payload are kept; a redraw with a newer
   payload of the same league and week marks each number that moved (green up, red down; CSS fades it over
   4 seconds) and slides each win bar from its old place (2.12.8.1). The first draw, another week or league,
   and a redraw of the same payload (a step between games, a resize) change no number, so nothing is marked
   (2.12.4.3.2). */
function highlightChanges(snap, payload) {
  const id = `${snap.league.key}|${payload.week}`;
  const numbers = shownNumbers(payload);
  const before = page.shown;
  page.shown = { id, payload, numbers };
  if (!before || before.id !== id || before.payload === payload || payload.kind !== "current") return;
  const changes = changesBetween(before.numbers, numbers);
  if (!changes.size) return;
  for (const el of document.querySelectorAll("[data-flash]")) {
    const dir = changes.get(el.dataset.flash);
    if (dir) el.classList.add(`fl-${dir}`);
  }
  const bars = [...document.querySelectorAll(".tug[data-bar]")].filter((el) => changes.has(`b:${el.dataset.bar}`));
  for (const el of bars) {                                   // drawn at the old place without a move,
    el.classList.add("is-placing");
    el.style.setProperty("--a", `${changes.get(`b:${el.dataset.bar}`)}%`);
  }
  if (bars.length) void document.body.offsetWidth;
  for (const el of bars) {                                   // then moved to the new one
    el.classList.remove("is-placing");
    el.style.setProperty("--a", `${el.dataset.pct}%`);
  }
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
  const schedule = page.recap ? (((page.schedule || {}).seasons || {})[String(page.recap.season)] || null) : null;
  renderRecap(box, page.recap, { ...managers(snap), playoffTeams: snap.leagueData.playoff_teams || 0, schedule, leaders: page.leaders });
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
  // the opponents of the weeks to come, for the recap's season table (2.12.7.5); the recap draws without it
  page.schedule = page.recap ? await fetchData(`data/${key}/schedule.json`).catch(() => null) : null;
  // the week's top Players beside the table (2.12.7.6); the recap draws without them
  page.leaders = page.recap && snap.league.leaders ? await fetchData(`data/${snap.league.leaders.file}`).catch(() => null) : null;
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

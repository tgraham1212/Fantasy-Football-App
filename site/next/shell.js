/* The shell of the redesign at /next/ (next-site 9.9, docs/next-site.md): every tab page loads it.

   It points the shared data scripts one folder up (the redesign reads the same site/data/ files and
   live bundle as the current site, 9.9.2), reads the league and week from the address, and draws the
   header with the six tabs and the league switch (9.9.6, 9.9.6.2), the phone tab bar (9.9.6.1) and,
   on Home and Week, the season timeline (9.9.7), and at 1000 px and wider the leaders strip (9.9.12,
   leaders.js). New data and new site code arrive through the
   current site's update check (site/updates.js), which also shows the new version note (9.9.2.1).

   Tab scripts build on it:
     import { onShell } from "./shell.js?v=__BUILD__";
     onShell(({ index, league, leagueData, week }) => { ...draw the page... });
   The callback runs once the data is loaded and again whenever newer data is swapped in. */

import { dataBase, fetchData, setDataBase } from "../data.js?v=__BUILD__";
import { initUpdates } from "../updates.js?v=__BUILD__";
import { renderTimeline, timelineChips } from "./timeline.js?v=__BUILD__";

setDataBase("../");

export const TABS = [
  { key: "home", file: "index.html", label: /*copy:NX-33*/"Home" },
  { key: "week", file: "week.html", label: /*copy:NX-34*/"Week" },
  { key: "season", file: "season.html", label: /*copy:NX-35*/"Season" },
  { key: "managers", file: "managers.html", label: /*copy:NX-36*/"Managers" },
  { key: "players", file: "players.html", label: /*copy:NX-37*/"Players" },
  { key: "history", file: "history.html", label: /*copy:NX-38*/"History" },
];

const ICONS = { // 24 px line icons for the phone tab bar
  home: '<path d="M4 11 12 4l8 7v9h-5v-6H9v6H4z"/>',
  week: '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/>',
  season: '<path d="M4 19V9M10 19V5M16 19v-7M21 19H3"/>',
  managers: '<circle cx="9" cy="9" r="3.2"/><circle cx="16.5" cy="10" r="2.6"/><path d="M3.5 19c.8-3.4 3-5 5.5-5s4.7 1.6 5.5 5M14.5 15c2.6-.4 4.8.9 5.5 4"/>',
  players: '<circle cx="12" cy="7.5" r="3.5"/><path d="M5 20c1-4 3.8-6 7-6s6 2 7 6"/>',
  history: '<circle cx="12" cy="12" r="8"/><path d="M12 7v5l3 2"/>',
};

const LEAGUE_LABELS = { dynasty: /*copy:NX-39*/"Dynasty", redraft: /*copy:NX-40*/"Redraft" };

const listeners = [];
const state = { index: null, league: null, leagueData: null, gamesIndex: null, week: null };

const escapeHtml = (s) => String(s).replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);
const tab = () => document.body.dataset.tab || "home";

/* A link on /next/ that keeps the league (and, on Week, nothing else: the target sets its own week). */
export function withLeague(href) {
  const [path, query = ""] = href.split("?");
  const params = new URLSearchParams(query);
  if (state.league) params.set("league", state.league.key);
  const q = params.toString();
  return q ? `${path}?${q}` : path;
}

/* Register a page's draw function: called with the loaded data now (if loaded) and on every update. */
export function onShell(fn) {
  listeners.push(fn);
  if (state.leagueData) fn(snapshot());
}

function snapshot() {
  return { index: state.index, league: state.league, leagueData: state.leagueData, gamesIndex: state.gamesIndex, week: state.week };
}

function readAddress(index) {
  const params = new URLSearchParams(location.search);
  const leagues = index.leagues || [];
  const league = leagues.find((l) => l.key === params.get("league")) || leagues[0];
  const week = Number(params.get("week"));
  return { league, week: Number.isInteger(week) && week > 0 ? week : null };
}

function renderHeader() {
  const here = tab();
  const links = TABS.map((t) => `<a class="tab-link" href="${withLeague(t.file)}"${t.key === here ? ' aria-current="page"' : ""}>${escapeHtml(t.label)}</a>`).join("");
  const page = here === "week" && state.week ? `?week=${state.week}` : "";
  const leagues = (state.index.leagues || []).map((l) => {
    const href = `${TABS.find((t) => t.key === here).file}${page}${page ? "&" : "?"}league=${encodeURIComponent(l.key)}`;
    const label = LEAGUE_LABELS[l.key] || l.name;
    return `<a class="league-link" href="${href}"${l.key === state.league.key ? ' aria-current="true"' : ""}>${escapeHtml(label)}</a>`;
  }).join("");
  document.getElementById("site-header").innerHTML = `
    <a class="brand" href="${withLeague("index.html")}">${escapeHtml(state.league.name)}</a>
    <nav class="tabs" aria-label="${/*copy:NX-41*/"Site"}">${links}</nav>
    <div class="league-switch" role="group" aria-label="${/*copy:NX-42*/"League"}">${leagues}</div>`;
  const bar = TABS.map((t) => `<a class="bar-link" href="${withLeague(t.file)}"${t.key === here ? ' aria-current="page"' : ""}>
      <span class="bar-icon"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">${ICONS[t.key]}</svg></span>
      <span class="bar-label">${escapeHtml(t.label)}</span></a>`).join("");
  const tabBar = document.getElementById("tab-bar");
  tabBar.setAttribute("aria-label", /*copy:NX-43*/"Tabs");
  tabBar.innerHTML = bar;
  const old = document.getElementById("old-link");
  if (old) old.href = `../#${state.league.key}${document.body.dataset.old ? `/${document.body.dataset.old}` : ""}`;
}

async function renderTimelineBox() {
  const box = document.getElementById("timeline");
  if (!box || !state.gamesIndex) return;
  const current = (state.gamesIndex.weeks || []).find((w) => w.week === state.gamesIndex.current);
  const weekFile = current ? await fetchData(`data/${state.league.key}/games/${current.file}`).catch(() => null) : null;
  const chips = timelineChips(state.leagueData, state.gamesIndex, weekFile);
  renderTimeline(box, { chips, shownWeek: tab() === "week" ? state.week : null, withLeague });
}

async function load(index) {
  state.index = index;
  const { league, week } = readAddress(index);
  state.league = league;
  state.week = week;
  state.leagueData = await fetchData(`data/${league.file}`);
  state.gamesIndex = league.games ? await fetchData(`data/${league.games.file}`).catch(() => null) : null;
  if (tab() === "week" && state.week == null && state.gamesIndex) state.week = state.gamesIndex.current;
  renderHeader();
  await renderTimelineBox();
  for (const fn of listeners) fn(snapshot());
  document.body.dataset.ready = "1";
}

async function start() {
  import("./leaders.js?v=__BUILD__");   // the leaders strip (9.9.12): it registers with onShell like a tab script
  try {
    const index = await fetchData("data/index.json");
    await load(index);
    initUpdates(index, (fresh) => load(fresh || state.index));
  } catch (e) {
    const main = document.getElementById("main");
    if (main) main.insertAdjacentHTML("beforeend", `<p class="load-error" role="alert">${/*copy:NX-44*/"The data could not be loaded. Try again in a minute."}</p>`);
    console.error(e, dataBase());
  }
}

start();

/* Players at /next/ (players-page 3.8; boards R11-PlayersHub and PH-Players; docs/players-hub.md).

   The address holds what is shown (next-players-a design.md, decisions 2, 3 and 9): tab (awards |
   standings | charts | positions), season, award (the phone's award picker), and for the standings pos,
   mgr, held, q, sort, dir, measure and rows. At 700 px and wider Awards, Standings and Charts are
   sections of one page under one sub-tab, Overview (3.8.1.1); below that each has its own sub-tab.
   Positions is its own view at every width.

   Drawn from the hub index and the picked season's hub file (3.8.11), the awards file (3.7.10) and,
   when Positions opens, that season's positions file. The shell calls the draw again on every update;
   filters, focus and the scroll position survive the redraw. */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { fitNames } from "./names.js?v=__BUILD__";
import { wireHelp } from "./help.js?v=__BUILD__";
import { selectHtml } from "./list.js?v=__BUILD__";
import { P } from "./players-text.js?v=__BUILD__";
import { awardsHtml, AWARDS } from "./players-awards.js?v=__BUILD__";
import { standingsHtml, bodyHtml, sortsOf, FIRST_ROWS, MORE_ROWS } from "./players-standings.js?v=__BUILD__";
import { chartsHtml, drawCharts } from "./players-charts.js?v=__BUILD__";
import { positionsHtml, layoutPositions, wirePositions } from "./players-positions.js?v=__BUILD__";

const TABS = ["awards", "standings", "charts", "positions"];
const PHONE = window.matchMedia("(max-width: 699.98px)");
const page = { snap: null, index: null, awards: null, hubs: {}, positions: {}, loading: new Set(), scrollTo: null, key: "", drawn: {} };
const params = () => new URLSearchParams(location.search);
const $ = (id) => document.getElementById(id);

function setParams(changes, push = false) {
  const p = params();
  for (const [k, v] of Object.entries(changes)) { if (v == null || v === "") p.delete(k); else p.set(k, v); }
  const url = `${location.pathname}?${p}`;
  if (push) history.pushState(null, "", url); else history.replaceState(null, "", url);
}

const leagueEntry = (snap) => (snap.index.leagues || []).find((l) => l.key === snap.league.key) || {};

function stateOf() {
  const p = params();
  const seasons = (page.index || {}).seasons || [];
  const season = seasons.includes(p.get("season")) ? p.get("season") : (page.index || {}).current;
  const hub = page.hubs[season] || null;
  const measure = p.get("measure") === "wpa" && hub && hub.has_wpa ? "wpa" : "war";
  const sorts = hub ? sortsOf(hub) : ["war"];
  const rows = Math.max(FIRST_ROWS, Number(p.get("rows")) || FIRST_ROWS);
  return {
    tab: TABS.includes(p.get("tab")) ? p.get("tab") : "awards", season, hub,
    award: AWARDS.includes(p.get("award")) ? p.get("award") : "mvp",
    f: { pos: p.get("pos") || "", mgr: p.get("mgr") || "", held: ["rostered", "free"].includes(p.get("held")) ? p.get("held") : "all", q: p.get("q") || "",
      sort: sorts.includes(p.get("sort")) ? p.get("sort") : measure, dir: p.get("dir") === "asc" ? "asc" : "desc", measure, rows },
  };
}

function ctxOf(st) {
  const managers = (page.index || {}).managers || {};
  const teams = new Map(((page.snap.leagueData || {}).teams || []).map((t) => [String(t.user_id), t]));
  const nameOf = (u) => (teams.get(String(u)) || {}).display_name || (managers[u] || {}).name || String(u ?? "");
  const colourOf = (u) => {
    const m = managers[u] || {};
    return m.colour && m.current ? `var(--mgr-${m.colour})` : "var(--mgr-former)";
  };
  const A = ((page.awards || {}).seasons || {})[st.season] || null;
  return { ...st, nameOf, colourOf, index: page.index, A, final: (A ? A.status : (st.hub || {}).status) === "final", through: A ? A.through_week : null,
    phone: PHONE.matches, file: page.positions[st.season] || null };
}

/* A sub-tab opens a different view: four on a phone; at 700 px and wider Awards, Standings and Charts
   are one page, so they are one sub-tab, Overview (3.8.1.1). */
function tabsHtml(tab, phone) {
  const items = phone ? TABS.map((k) => [k, P.tabs[k], k === tab])
    : [["awards", P.tabs.overview, tab !== "positions"], ["positions", P.tabs.positions, tab === "positions"]];
  return items.map(([k, label, on]) => `<a class="px-tab" href="${withLeague(`players.html${k === "awards" ? "" : `?tab=${k}`}`)}" data-tab-link="${k}"${on ? ' aria-current="page"' : ""}>${escapeHtml(label)}</a>`).join("");
}

function fill(id, html) {
  const el = $(id);
  if (page.drawn[id] !== html) { el.innerHTML = html; page.drawn[id] = html; }
  return el;
}

/* The focused control, found again after a redraw. */
function focusKey() {
  const a = document.activeElement;
  if (!a || a === document.body) return null;
  for (const k of ["filter", "sort", "held", "measure", "tabLink"]) if (a.dataset[k] != null) return `[data-${k.replace(/[A-Z]/g, (c) => `-${c.toLowerCase()}`)}="${a.dataset[k]}"]`;
  if (a.dataset.q != null) return "[data-q]";
  if (a.dataset.more != null) return "[data-more]";
  return null;
}

function draw() {
  const snap = page.snap;
  if (!snap) return;
  const main = $("main");
  const st = stateOf();
  if (!page.index) {                                     /* a league with no hub files (3.8.12) */
    fill("px-empty", `<p class="px-none">${escapeHtml(P.noData)} <a id="old-link" class="px-link" href="../#${escapeHtml(snap.league.key)}/war">${escapeHtml(P.oldSite)}</a></p>`).hidden = false;
    for (const id of ["px-tabs", "px-season", "px-hub", "px-positions"]) $(id).hidden = true;
    document.body.dataset.playersReady = "empty";
    return;
  }
  $("px-empty").hidden = true;
  if (!st.hub) { loadSeason(st.season); return; }
  const ctx = ctxOf(st);
  const focus = focusKey();
  const caret = document.activeElement && document.activeElement.dataset.q != null ? document.activeElement.selectionStart : null;
  fill("px-tabs", tabsHtml(st.tab, PHONE.matches)).hidden = false;
  $("px-tabs").setAttribute("aria-label", P.tabsLabel);
  fill("px-season", selectHtml(P.season, "season", [...page.index.seasons].reverse().map((s) => [s, s]), st.season)).hidden = false;
  const onPositions = st.tab === "positions";
  $("px-hub").hidden = onPositions;
  $("px-positions").hidden = !onPositions;
  main.dataset.tab = st.tab;
  if (!onPositions) {
    fill("px-awards", awardsHtml(ctx));
    fill("px-standings", standingsHtml(ctx));
    fill("px-charts", chartsHtml(ctx));
  } else if (!ctx.file && !(st.season in page.positions)) {
    loadPositions(st.season);                            /* drawn, and marked ready, when the file arrives */
    return;
  } else {
    const made = positionsHtml(ctx);
    fill("px-positions", made.html);
    layoutPositions($("px-positions"));
    wirePositions($("px-positions"), made.items, ctx);
  }
  settle(ctx);
  if (focus) { const el = main.querySelector(focus); if (el && el !== document.activeElement) { el.focus({ preventScroll: true }); if (caret != null && el.setSelectionRange) el.setSelectionRange(caret, caret); } }
  if (page.scrollTo) {
    const target = $(`px-${page.scrollTo}`);
    page.scrollTo = null;
    if (target && !PHONE.matches) target.scrollIntoView({ block: "start" });
  }
  document.body.dataset.playersReady = `${snap.league.key}-${st.season}-${st.tab}`;
}

/* After any draw: names fitted to their boxes (9.8), charts at their holders' widths. */
function settle(ctx) {
  const main = $("main");
  fitNames(main);
  if (ctx.tab !== "positions") drawCharts($("px-charts"), ctx);
  else layoutPositions($("px-positions"));
}

function drawBody() {
  const st = stateOf();
  if (!st.hub) return;
  const body = $("ps-body");
  if (!body) return draw();
  body.innerHTML = bodyHtml(st.hub, ctxOf(st));
  delete page.drawn["px-standings"];                      /* the section no longer matches its last full draw */
  fitNames(body);
}

function wire() {
  const main = $("main");
  main.addEventListener("click", (e) => {
    const t = e.target;
    const tab = t.closest("a[data-tab-link]");
    if (tab && !e.metaKey && !e.ctrlKey) {
      e.preventDefault();
      setParams({ tab: tab.dataset.tabLink === "awards" ? null : tab.dataset.tabLink }, true);
      page.scrollTo = tab.dataset.tabLink;
      return draw();
    }
    const held = t.closest("[data-held]");
    if (held) { setParams({ held: held.dataset.held === "all" ? null : held.dataset.held, rows: null }); return draw(); }
    const measure = t.closest("[data-measure]");
    if (measure) { setParams({ measure: measure.dataset.measure === "war" ? null : measure.dataset.measure, sort: null, dir: null, rows: null }); return draw(); }
    const sort = t.closest("[data-sort]");
    if (sort) {
      const st = stateOf();
      const same = st.f.sort === sort.dataset.sort;
      setParams({ sort: sort.dataset.sort, dir: same && st.f.dir === "desc" ? "asc" : null, rows: null });
      return draw();
    }
    if (t.closest("[data-more]")) { setParams({ rows: stateOf().f.rows + MORE_ROWS }); return draw(); }
  });
  main.addEventListener("change", (e) => {
    const sel = e.target.closest("select[data-filter]");
    if (!sel) return;
    const k = sel.dataset.filter;
    if (k === "season") setParams({ season: sel.value === page.index.current ? null : sel.value, rows: null, mgr: null }, true);
    else if (k === "award") setParams({ award: sel.value === "mvp" ? null : sel.value });
    else if (k === "held") setParams({ held: sel.value === "all" ? null : sel.value, rows: null });
    else if (k === "sort") setParams({ sort: sel.value, dir: null, rows: null });
    else setParams({ [k]: sel.value, rows: null });
    draw();
  });
  main.addEventListener("input", (e) => {
    if (e.target.dataset.q == null) return;
    setParams({ q: e.target.value, rows: null });
    drawBody();
  });
  wireHelp();
  window.addEventListener("popstate", () => draw());
  let timer = 0;
  window.addEventListener("resize", () => { clearTimeout(timer); timer = setTimeout(() => { if (page.snap && page.index) settle(ctxOf(stateOf())); }, 60); });
  PHONE.addEventListener("change", () => draw());
}

/* -- loading -------------------------------------------------------------------------------------------------- */

async function load(snap) {
  const entry = leagueEntry(snap);
  const key = `${snap.league.key}|${entry.generated_at || ""}`;
  page.snap = snap;
  if (key === page.key) return draw();
  page.key = key;
  const get = (e) => (e && e.file ? fetchData(`data/${e.file}`).catch(() => null) : Promise.resolve(null));
  const [index, awards] = await Promise.all([get(entry.players), get(entry.awards)]);
  if (page.key !== key) return;
  page.index = index && (index.seasons || []).length ? index : null;
  page.awards = awards;
  page.hubs = {};
  page.positions = {};
  page.loading.clear();
  draw();
}

function loadSeason(season) {
  const league = page.snap.league.key;
  const id = `hub-${league}-${season}`;
  if (page.loading.has(id)) return;
  page.loading.add(id);
  fetchData(`data/${league}/players/${season}.json`).catch(() => null).then((hub) => {
    if (page.snap.league.key !== league) return;
    page.hubs[season] = hub || { league_key: league, season, players: [], weeks: [], has_wpa: false, status: "final" };
    draw();
  });
}

/* The positions file (about 10 kB compressed) loads only when the Positions sub-tab is opened. */
function loadPositions(season) {
  const league = page.snap.league.key;
  const id = `pos-${league}-${season}`;
  if (page.loading.has(id)) return;
  page.loading.add(id);
  const entry = leagueEntry(page.snap).positions;
  (entry ? fetchData(`data/${league}/positions/${season}.json`).catch(() => null) : Promise.resolve(null)).then((file) => {
    if (page.snap.league.key !== league) return;
    page.positions[season] = file;
    draw();
  });
}

wire();
onShell((snap) => { load(snap); });
/* Chart names are placed from their measured width, so they are placed again once the fonts have loaded. */
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => {
  for (const h of document.querySelectorAll(".pc-plot")) delete h.dataset.w;
  if (page.snap && page.index && stateOf().hub) settle(ctxOf(stateOf()));
});

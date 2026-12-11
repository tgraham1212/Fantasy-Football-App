/* The Managers tab at /next/ (manager-club-page 4.16; boards R7-Overview, R7-H2H, R14-Managers,
   R15-ClubPage and R16-ManagerTabs; docs/manager-club-page.md).

   One page, two views (4.16): without `manager=` the wall of Manager cards; with it that Manager's club
   page, whose open tab is `tab=` (overview, left out of the address, h2h, players, records, trades or drafts) (4.16.1). A `manager=` that
   matches no Manager of the shown league shows one line and a link to the wall (4.16.1.1).

   Files, all written by the build already: the league export (place, record, Playoff Forecast and its
   value after each week) and managers.json for both views; for a club page also roster-war.json (Club
   Legends), the Players hub file of the current season (the roster's WAR and position rank),
   schedule.json (the next meeting with the rival), records.json (a former Manager's summary; the league
   records held, on the Records tab), and, each on the first opening of its tab, trades.json (Trades) and
   draft.json (Drafts). Nothing is calculated here beyond formatting, ranks within a file and the
   head-to-head titles. The Players tab's grid, Every Trade and Every Pick keep their filters and order here
   (`page.grid`, `page.tf`, `page.pf`), not in the address: they are a view of one card.

   The shell calls the draw again on every update; focus and the open rows survive. */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { fitNames, managerHtml } from "./names.js?v=__BUILD__";
import { wireHelp } from "./help.js?v=__BUILD__";
import { selectHtml } from "./list.js?v=__BUILD__";
import { medalSvg } from "./medals.js?v=__BUILD__";
import { T, DASH } from "./managers-text.js?v=__BUILD__";
import { wallHtml, recordText } from "./managers-wall.js?v=__BUILD__";
import { overviewHtml } from "./managers-overview.js?v=__BUILD__";
import { h2hHtml } from "./managers-h2h.js?v=__BUILD__";
import { playersHtml, gridHtml } from "./managers-players.js?v=__BUILD__";
import { recordsHtml } from "./managers-records.js?v=__BUILD__";
import { tradesHtml } from "./managers-trades.js?v=__BUILD__";
import { draftsHtml } from "./managers-drafts.js?v=__BUILD__";

const TABS = ["overview", "h2h", "players", "records", "trades", "drafts"];      /* six open tabs (4.16.3.2) */
const PANES = { overview: "mg-overview", h2h: "mg-h2h", players: "mg-players", records: "mg-records", trades: "mg-trades", drafts: "mg-drafts" };
const DRAW = { overview: overviewHtml, h2h: h2hHtml, players: playersHtml, records: recordsHtml, trades: tradesHtml, drafts: draftsHtml };
const GRID = { pos: "", q: "", sort: "weeks", dir: "desc", all: false };   /* the grid as it opens (4.16.8.3.1) */
const TRADES = { season: "", with: "", all: false };                       /* Every Trade as it opens (4.16.10.4.1) */
const PICKS = { season: null, pos: "", sort: "order", dir: "desc", all: false };   /* Every Pick as it opens; a null season is the opening draft (4.16.11.4.1) */
const PHONE = window.matchMedia("(max-width: 699.98px)");
const page = { snap: null, key: "", files: {}, drawn: {}, asked: new Set(), grid: { ...GRID }, tf: { ...TRADES }, pf: { ...PICKS }, gridFor: "" };
const params = () => new URLSearchParams(location.search);
const $ = (id) => document.getElementById(id);

function setParams(changes, push = false) {
  const p = params();
  for (const [k, v] of Object.entries(changes)) { if (v == null || v === "") p.delete(k); else p.set(k, v); }
  const url = `${location.pathname}?${p}`;
  if (push) history.pushState(null, "", url); else history.replaceState(null, "", url);
}

const leagueEntry = (snap) => (snap.index.leagues || []).find((l) => l.key === snap.league.key) || {};
export const clubHref = (uid, tab = "overview") => withLeague(`managers.html?manager=${encodeURIComponent(uid)}${tab === "overview" ? "" : `&tab=${tab}`}`);

function stateOf() {
  const p = params();
  return { manager: p.get("manager") || "", tab: TABS.includes(p.get("tab")) ? p.get("tab") : "overview" };
}

/* Current Managers in standings order, then former Managers by their last season and name. */
function orderOf(list) {
  const now = list.filter((m) => m.current).sort((a, b) => ((a.tiles || {}).position || 99) - ((b.tiles || {}).position || 99));
  const former = list.filter((m) => !m.current).sort((a, b) => String(b.last).localeCompare(String(a.last)) || String(a.name).localeCompare(String(b.name)));
  return [...now, ...former];
}

function ctxOf(st) {
  const L = page.snap.leagueData || {};
  const list = orderOf(((page.files.managers || {}).managers) || []);
  const byId = new Map(list.map((m) => [String(m.user_id), m]));
  const teams = new Map((L.teams || []).map((t) => [String(t.user_id), t]));
  const me = byId.get(String(st.manager)) || null;
  const colourOf = (u) => { const m = byId.get(String(u)); return m && m.current && m.colour ? `var(--mgr-${m.colour})` : "var(--mgr-former)"; };
  return { ...st, L, list, byId, teams, me, colourOf, nameOf: (u) => (byId.get(String(u)) || {}).name || String(u ?? ""), clubHref, phone: PHONE.matches,
    season: String(L.season || ""), teamCount: list.filter((m) => m.current).length || (L.teams || []).length || 12,
    rw: page.files.rosterWar || null, hub: page.files.hub || null, schedule: page.files.schedule || null, records: page.files.records || null, grid: page.grid,
    trades: page.files.trades || null, draft: page.files.draft || null, tf: page.tf, pf: page.pf,
    tradeHref: (tx) => withLeague(`history.html?tab=trades&trade=${encodeURIComponent(tx)}&side=${encodeURIComponent(st.manager)}`),   /* History's trade page (4.16.10.4) */
    weekHref: (week) => withLeague(`week.html?week=${encodeURIComponent(week)}`) };
}

/* -- the club page's top bar (4.16.3, 4.16.3.3) ------------------------------------------------------------- */

const initials = (name) => String(name || "").trim().split(/\s+/).slice(0, 2).map((w) => w[0] || "").join("").toUpperCase();
const logoUrl = (m) => m.logo || (m.avatar ? `https://sleepercdn.com/avatars/thumbs/${encodeURIComponent(m.avatar)}` : "");

function topHtml(ctx) {
  const m = ctx.me;
  const hist = m.history || {};
  const finals = (hist.finishes || []).filter((f) => f.final);
  const rival = m.current && m.rival ? m.rival : null;
  const figs = [
    [T.figs.allTime, escapeHtml(recordText(m.all_time)), "alltime"],
    [T.figs.playoffs, escapeHtml(T.playoffsOf(((hist.honours || {}).playoffs || []).length, finals.length)), "playoffs"],
    [T.figs.elo, m.rating ? escapeHtml(String(Math.round(m.rating.mu))) : DASH, "elo"],
    [T.figs.rival, rival ? managerHtml(rival.name, rival.user_id) : DASH, "rival"],
  ];
  const banners = m.banners || {};
  const medal = (kind, season, text, i) => `<li><span class="mg-medal" role="img" data-honour="${kind}" aria-label="${escapeHtml(text)}" title="${escapeHtml(text)}">${medalSvg(kind, 36, `${season}-${i}`)}</span></li>`;
  const medals = (banners.champion || []).map((s, i) => medal("champion", s, T.champion(s), i)).join("") + (banners.toilet_bowl || []).map((s, i) => medal("toilet_bowl", s, T.toiletBowl(s), i)).join("");
  const url = logoUrl(m);
  const sub = m.current ? T.since(m.team_name, m.first) : T.formerSince(m.team_name, m.first, m.last);
  return `<div class="mg-band"></div>
    <div class="mg-head">
      <span class="mg-logo${url ? "" : " is-none"}">${url ? `<img class="mg-img" src="${escapeHtml(url)}" alt="" width="84" height="84" loading="lazy" decoding="async" data-logo>` : ""}<span class="mg-ini" aria-hidden="true">${escapeHtml(initials(m.name))}</span></span>
      <div class="mg-id"><p class="mg-sub">${escapeHtml(sub)}</p><h1 class="mg-name">${escapeHtml(m.name)}</h1></div>
      ${medals ? `<ul class="mg-medals" aria-label="${escapeHtml(T.medals)}">${medals}</ul>` : ""}
      <dl class="mg-figs">${figs.map(([k, v, key]) => `<div class="mg-fig" data-fig="${key}"><dt>${escapeHtml(k)}</dt><dd>${v}</dd></div>`).join("")}</dl>
    </div>`;
}

function tabsHtml(ctx) {
  return TABS.map((k) => `<a class="px-tab" href="${escapeHtml(clubHref(ctx.me.user_id, k))}" data-mtab="${k}"${k === ctx.tab ? ' aria-current="page"' : ""}>${escapeHtml(T.tabs[k])}</a>`).join("");
}

function pickHtml(ctx) {
  const options = ctx.list.map((m) => [m.user_id, m.current ? m.name : T.formerOption(m.name)]);
  return `${selectHtml(T.manager, "manager", options, ctx.me.user_id)}<a class="px-link mg-all" href="${escapeHtml(withLeague("managers.html"))}" data-wall>${escapeHtml(T.toWall)}</a>`;
}

/* -- drawing ------------------------------------------------------------------------------------------------ */

function fill(id, html) {
  const el = $(id);
  if (page.drawn[id] !== html) { el.innerHTML = html; page.drawn[id] = html; }
  return el;
}

function focusKey() {
  const a = document.activeElement;
  if (!a || a === document.body) return null;
  for (const k of ["mtab", "wall", "hrow", "filter", "gsort", "gall", "gq", "psort", "tall", "pall"]) if (a.dataset[k] != null) return `[data-${k}="${a.dataset[k]}"]`;
  return null;
}

function show(which) {
  for (const id of ["mg-empty", "mg-wall", "mg-club"]) $(id).hidden = id !== which;
}

function draw() {
  const snap = page.snap;
  if (!snap || !page.files.loaded) return;
  const st = stateOf();
  const ctx = ctxOf(st);
  const main = $("main");
  const focus = focusKey();
  const league = snap.league.key;
  if (!ctx.list.length) {                                    /* no Manager file for this league */
    fill("mg-empty", `<h1 class="page-title">${escapeHtml(T.title)}</h1><p class="px-none">${escapeHtml(T.noData)}</p>`);
    show("mg-empty");
    document.body.dataset.managersReady = `${league}-nodata`;
    return;
  }
  if (!st.manager) {                                         /* the wall (4.16.2) */
    document.title = `${T.title}: ${snap.league.name}`;
    fill("mg-wall", wallHtml(ctx));
    show("mg-wall");
    document.body.dataset.managersReady = `${league}-wall`;
    return restore(main, focus);
  }
  if (!ctx.me) {                                             /* no such Manager in this league (4.16.1.1) */
    fill("mg-empty", `<h1 class="page-title">${escapeHtml(T.unknownTitle)}</h1><p class="px-none">${escapeHtml(T.unknown)} <a class="px-link" href="${escapeHtml(withLeague("managers.html"))}">${escapeHtml(T.toWall)}</a></p>`);
    show("mg-empty");
    document.body.dataset.managersReady = "unknown";
    return;
  }
  const waiting = ask(ctx);                                  /* the club page's own files */
  document.title = `${ctx.me.name}: ${snap.league.name}`;
  const club = $("mg-club");
  club.style.setProperty("--mc", ctx.colourOf(ctx.me.user_id));
  club.classList.toggle("is-former", !ctx.me.current);
  const open = [...main.querySelectorAll("details[open]")].map((d) => (d.dataset.hrow != null ? `[data-hrow="${d.dataset.hrow}"]` : d.dataset.grow != null ? `[data-grow="${d.dataset.grow}"]` : "")).filter(Boolean);
  const mine = `${league}|${ctx.me.user_id}`;
  if (page.gridFor !== mine) { page.gridFor = mine; Object.assign(page.grid, GRID); Object.assign(page.tf, TRADES); Object.assign(page.pf, PICKS); }   /* another Manager: each list as it opens */
  fill("mg-top", topHtml(ctx));
  fill("mg-tabs", tabsHtml(ctx)).setAttribute("aria-label", T.tabsLabel);
  fill("mg-pick", pickHtml(ctx));
  main.dataset.mtab = st.tab;
  for (const [k, id] of Object.entries(PANES)) $(id).hidden = st.tab !== k;
  fill(PANES[st.tab], DRAW[st.tab](ctx));
  if (st.tab === "players") drawGrid(ctx);
  for (const key of open) { const d = main.querySelector(`details${key}`); if (d) d.open = true; }
  show("mg-club");
  if (waiting) delete document.body.dataset.managersReady; else document.body.dataset.managersReady = `${league}-${ctx.me.user_id}-${st.tab}`;
  restore(main, focus);
}

/* The grid's rows for the filters as they stand, and the controls set to match (4.16.8.3.1, 4.16.8.3.2).
   The rows are replaced only when they change, so typing in the search leaves the box and the page alone. */
function drawGrid(ctx) {
  const pane = $("mg-players");
  const box = pane.querySelector("[data-gridbody]");
  if (!box) return;
  const html = gridHtml(ctx);
  if (box.gridHtml !== html) { box.innerHTML = html; box.gridHtml = html; }
  const g = page.grid;
  const set = (sel, value) => { const el = pane.querySelector(sel); if (el && el.value !== value) el.value = value; };
  set("select[data-filter='gpos']", g.pos);
  set("select[data-filter='gsort']", g.sort);
  set("input[data-gq]", g.q);
}

function regrid(changes) {
  Object.assign(page.grid, changes);
  const main = $("main");
  const focus = focusKey();
  drawGrid(ctxOf(stateOf()));
  restore(main, focus);
}

function restore(main, focus) {
  fitNames(main);
  if (focus) { const el = main.querySelector(focus); if (el && el !== document.activeElement) el.focus({ preventScroll: true }); }
}

/* -- loading -------------------------------------------------------------------------------------------------- */

/* Fetch what the shown club page needs and has not been asked for; true while any of it is on the way. */
function ask(ctx) {
  const entry = leagueEntry(page.snap);
  const key = page.key;
  const league = page.snap.league.key;
  const want = { rosterWar: (entry.roster_war || {}).file, schedule: ctx.me.current ? (entry.schedule || {}).file : null,
    hub: ctx.me.current && entry.players && entry.players.current ? `${league}/players/${entry.players.current}.json` : null,
    records: !ctx.me.current || ctx.tab === "records" ? (entry.records || {}).file : null,
    trades: ctx.tab === "trades" ? (entry.trades || {}).file : null, draft: ctx.tab === "drafts" ? (entry.draft || {}).file : null };   /* on the tab's first opening (design.md, decision 8) */
  let waiting = false;
  for (const [name, file] of Object.entries(want)) {
    if (!file || page.files[name] !== undefined) continue;
    waiting = true;
    if (page.asked.has(name)) continue;
    page.asked.add(name);
    fetchData(`data/${file}`).catch(() => null).then((body) => {
      if (page.key !== key) return;
      page.files[name] = body || null;
      draw();
    });
  }
  return waiting;
}

async function load(snap) {
  if (!snap) return;
  const entry = leagueEntry(snap);
  const key = `${snap.league.key}|${entry.generated_at || ""}`;
  page.snap = snap;
  if (key === page.key) return draw();
  page.key = key;
  page.files = {};
  page.asked = new Set();
  page.drawn = {};
  const managers = entry.managers && entry.managers.file ? await fetchData(`data/${entry.managers.file}`).catch(() => null) : null;
  if (page.key !== key) return;
  page.files.managers = managers;
  page.files.loaded = true;
  draw();
}

function go(changes) {
  setParams(changes, true);
  draw();
  window.scrollTo(0, 0);
}

function wire() {
  const main = $("main");
  main.addEventListener("click", (e) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
    const t = e.target;
    const tab = t.closest("a[data-mtab]");
    if (tab) { e.preventDefault(); setParams({ tab: tab.dataset.mtab === "overview" ? null : tab.dataset.mtab }, true); return draw(); }
    const card = t.closest("a[data-wall]");                 /* a wall card, or the way back to the wall: no reload */
    if (card) { e.preventDefault(); return go({ manager: card.dataset.wall || null, tab: null }); }
    const sort = t.closest("button[data-gsort]");           /* a grid heading: sort by it; again reverses (4.16.8.3.1) */
    if (sort) { const key = sort.dataset.gsort, g = page.grid; return regrid({ sort: key, dir: g.sort === key ? (g.dir === "asc" ? "desc" : "asc") : key === "name" ? "asc" : "desc" }); }
    if (t.closest("button[data-gall]")) return regrid({ all: true });
    const psort = t.closest("button[data-psort]");          /* an Every Pick heading: sort by it; again reverses (4.16.11.4.1) */
    if (psort) { const key = psort.dataset.psort, f = page.pf; Object.assign(f, { sort: key, dir: f.sort === key ? (f.dir === "asc" ? "desc" : "asc") : key === "name" ? "asc" : "desc" }); return draw(); }
    if (t.closest("button[data-tall]")) { page.tf.all = true; return draw(); }
    if (t.closest("button[data-pall]")) { page.pf.all = true; return draw(); }
  });
  /* a dot on a report card strip: its Manager's name under the strip while the pointer is on it, or after a tap */
  const who = (e) => {
    const dot = e.target.closest && e.target.closest(".rc-dot[data-who]");
    const card = e.target.closest && e.target.closest(".rc-card[data-measure]");
    if (!card) return;
    const out = card.querySelector("[data-who-of]");
    for (const d of card.querySelectorAll(".rc-dot.is-on")) d.classList.remove("is-on");
    if (dot) dot.classList.add("is-on");
    if (out) out.textContent = dot && e.type !== "mouseout" ? dot.dataset.who : "";
    if (!dot || e.type === "mouseout") for (const d of card.querySelectorAll(".rc-dot.is-on")) d.classList.remove("is-on");
  };
  for (const type of ["mouseover", "mouseout", "click"]) main.addEventListener(type, who);
  main.addEventListener("input", (e) => {
    const q = e.target.closest("input[data-gq]");
    if (q) regrid({ q: q.value, all: false });
  });
  main.addEventListener("change", (e) => {
    const pos = e.target.closest("select[data-filter='gpos']");
    if (pos) return regrid({ pos: pos.value, all: false });
    const by = e.target.closest("select[data-filter='gsort']");
    if (by) return regrid({ sort: by.value, dir: by.value === "name" ? "asc" : "desc" });
    const list = e.target.closest("select[data-filter='tseason'], select[data-filter='twith'], select[data-filter='pseason'], select[data-filter='ppos'], select[data-filter='psort']");
    if (list) {                                             /* Every Trade's and Every Pick's pickers (4.16.10.4.1, 4.16.11.4.1) */
      const key = list.dataset.filter, v = list.value;
      if (key === "tseason") Object.assign(page.tf, { season: v, all: false });
      else if (key === "twith") Object.assign(page.tf, { with: v, all: false });
      else if (key === "pseason") Object.assign(page.pf, { season: v, all: false });
      else if (key === "ppos") Object.assign(page.pf, { pos: v, all: false });
      else Object.assign(page.pf, { sort: v, dir: v === "name" ? "asc" : "desc" });
      return draw();
    }
    const sel = e.target.closest("select[data-filter='manager']");
    if (!sel) return;
    setParams({ manager: sel.value }, true);                /* the open tab is kept (4.16.3.1) */
    draw();
  });
  main.addEventListener("error", (e) => {                   /* a logo that does not load: the initials (4.16.3) */
    const img = e.target;
    if (img && img.dataset && img.dataset.logo != null) { img.hidden = true; img.parentNode.classList.add("is-none"); }
  }, true);
  wireHelp();
  window.addEventListener("popstate", () => draw());
  PHONE.addEventListener("change", () => draw());
}

wire();
onShell((snap) => { load(snap); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { if (page.files.loaded) fitNames($("main")); });

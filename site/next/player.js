/* The Player profile at /next/ (player-profile 3.9; boards R11-PlayerProfile and PH-Players;
   docs/player-profile.md).

   The address holds what is shown (3.9.1): id (the Player), tab (profile | log | journey | against |
   compare), season, weeks (the Game Log's filter: all | regular | playoffs), sort (the Against Managers
   order) and vs (Compare's outer columns: <left>,<right>, each empty or <id> or <id>:<season>). The page
   reads the Player's own file, the hub index (Manager names and colours), the league's name list (Find
   a Player) and, on Compare, the file of each picked Player. The shell calls the draw again on every
   update; focus and the open details survive. */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { fitNames } from "./names.js?v=__BUILD__";
import { wireHelp } from "./help.js?v=__BUILD__";
import { selectHtml } from "./list.js?v=__BUILD__";
import { T } from "./player-text.js?v=__BUILD__";
import { topHtml, foundHtml, detailsHtml, ratingsHtml, summaryHtml, nflHtml, healthHtml, statsHtml } from "./player-cards.js?v=__BUILD__";
import { logHtml, WEEKS } from "./player-log.js?v=__BUILD__";
import { journeyHtml } from "./player-journey.js?v=__BUILD__";
import { againstHtml, SORTS } from "./player-against.js?v=__BUILD__";
import { compareHtml, compareFoundHtml, groupOf, openSeason, parseVs, vsText } from "./player-compare.js?v=__BUILD__";

const TABS = ["profile", "log", "journey", "against", "compare"];
const PANES = { profile: "pf-profile", log: "pf-log", journey: "pf-journey", against: "pf-against", compare: "pf-compare" };
const PHONE = window.matchMedia("(max-width: 699.98px)");
const ROWS = window.matchMedia("(max-width: 999.98px)");   /* the stat tables become tap-to-open rows (3.9.8.2) */
const page = { snap: null, key: "", me: null, index: null, names: null, view: "seasons", drawn: {}, missing: false, cmp: {}, asked: new Set(), aopen: new Set() };
const params = () => new URLSearchParams(location.search);
const $ = (id) => document.getElementById(id);

function setParams(changes, push = false) {
  const p = params();
  for (const [k, v] of Object.entries(changes)) { if (v == null || v === "") p.delete(k); else p.set(k, v); }
  const url = `${location.pathname}?${p}`;
  if (push) history.pushState(null, "", url); else history.replaceState(null, "", url);
}

const leagueEntry = (snap) => (snap.index.leagues || []).find((l) => l.key === snap.league.key) || {};
export const profileHref = (id) => withLeague(`player.html?id=${encodeURIComponent(id)}`);

function stateOf() {
  const p = params();
  const seasons = page.me ? Object.keys(page.me.seasons).sort() : [];
  const season = seasons.includes(p.get("season")) ? p.get("season") : seasons[seasons.length - 1];
  return { id: p.get("id") || "", tab: TABS.includes(p.get("tab")) ? p.get("tab") : "profile", season, seasons, weeks: WEEKS.includes(p.get("weeks")) ? p.get("weeks") : "all",
    sort: SORTS.includes(p.get("sort")) ? p.get("sort") : "points", vs: parseVs(p.get("vs")) };
}

/* Compare's three columns (3.9.16): the profile's Player in the middle; an outer column is dropped when its
   Player is unknown or of another comparison group (3.9.16.1). A column's file is null until it has loaded
   and false when it could not be read. */
function slotsOf(st) {
  const me = page.me;
  const names = new Map((page.names || []).map((n) => [String(n.id), n]));
  const shown = new Set([`${me.id}:${st.season}`]);
  const outer = st.vs.map((v, i) => {
    if (!v) return null;
    const self = String(v.id) === String(me.id);
    const n = self ? me : names.get(String(v.id));
    if (!n || groupOf(n.position) !== groupOf(me.position)) return null;
    const body = self ? me : page.cmp[v.id];
    let season = v.season;
    if (body) {
      if (!body.seasons[season]) season = openSeason(body, me.current, shown);
      shown.add(`${v.id}:${season}`);
    }
    return { side: i ? "right" : "left", id: String(v.id), name: (body && body.name) || n.name, position: n.position, team: (body && (body.seasons[season] || {}).team) || n.team, body: body === undefined ? null : body, season };
  });
  const mid = { side: "mid", id: String(me.id), name: me.name, position: me.position, team: (me.seasons[st.season] || {}).team || me.team, body: me, season: st.season };
  return [outer[0], mid, outer[1]];
}

/* Fetch the file of each picked Player once, then draw again. */
function askCompare(st) {
  for (const v of st.vs) {
    if (!v || String(v.id) === String(page.me.id) || page.cmp[v.id] !== undefined || page.asked.has(v.id)) continue;
    page.asked.add(v.id);
    const key = page.key;
    fetchData(`data/${page.snap.league.key}/players/p/${encodeURIComponent(v.id)}.json`).then((body) => body && body.seasons ? body : false, () => false).then((body) => {
      if (page.key !== key) return;
      page.cmp[v.id] = body;
      draw();
    });
  }
}

function ctxOf(st) {
  const managers = (page.index || {}).managers || {};
  const teams = new Map(((page.snap.leagueData || {}).teams || []).map((t) => [String(t.user_id), t]));
  const nameOf = (u) => (teams.get(String(u)) || {}).display_name || (managers[u] || {}).name || String(u ?? "");
  const colourOf = (u) => { const m = managers[u] || {}; return m.colour && m.current ? `var(--mgr-${m.colour})` : "var(--mgr-former)"; };
  const links = {
    trade: (tx) => withLeague(`history.html?tab=trades&trade=${encodeURIComponent(tx)}`),
    draft: (season) => withLeague(`history.html?tab=drafts&draft=${encodeURIComponent(season)}`),
    season: (season) => withLeague(String(season) === String(page.me.current) ? "season.html" : `season.html?season=${encodeURIComponent(season)}`),
  };
  return { ...st, me: page.me, S: page.me.seasons[st.season], nameOf, colourOf, phone: PHONE.matches, rows: ROWS.matches, view: page.view, today: new Date(),
    links, aopen: page.aopen, names: page.names || [], cmp: st.tab === "compare" ? slotsOf(st) : null };
}

function tabsHtml(st) {
  return TABS.map((k) => `<a class="px-tab" href="${escapeHtml(withLeague(`player.html?id=${encodeURIComponent(st.id)}${k === "profile" ? "" : `&tab=${k}`}`))}" data-ptab="${k}"${k === st.tab ? ' aria-current="page"' : ""}>${escapeHtml(T.tabs[k])}</a>`).join("");
}

function fill(id, html) {
  const el = $(id);
  if (page.drawn[id] !== html) { el.innerHTML = html; page.drawn[id] = html; }
  return el;
}

function focusKey() {
  const a = document.activeElement;
  if (!a || a === document.body) return null;
  for (const k of ["ptab", "pview", "weeks", "hrow", "filter", "asort", "arow", "cfind", "cremove", "cseason"]) if (a.dataset[k] != null) return `[data-${k}="${a.dataset[k]}"]`;
  return a.dataset.find != null ? "[data-find]" : null;
}

function draw() {
  const snap = page.snap;
  if (!snap) return;
  if (page.missing || !page.me) {                          /* no such Player in this league (3.9.1.1) */
    if (!page.missing) return;
    fill("pf-empty", `<h1 class="page-title">${escapeHtml(T.notFound)}</h1><p class="px-none">${escapeHtml(T.unknown)} <a class="px-link" href="${escapeHtml(withLeague("players.html"))}">${escapeHtml(T.toPlayers)}</a></p>`).hidden = false;
    $("pf-page").hidden = true;
    document.body.dataset.playerReady = "unknown";
    return;
  }
  $("pf-empty").hidden = true;
  $("pf-page").hidden = false;
  const st = stateOf();
  const ctx = ctxOf(st);
  const main = $("main");
  const focus = focusKey();
  const open = [...main.querySelectorAll("details[open]")].map((d) => d.dataset.card || d.dataset.srow || d.dataset.week || d.dataset.arow).filter(Boolean);
  document.title = `${page.me.name}: ${snap.league.name}`;
  fill("pf-top", topHtml(ctx));
  fill("pf-tabs", tabsHtml(st)).setAttribute("aria-label", T.tabsLabel);
  fill("pf-season", selectHtml(T.season, "season", [...st.seasons].reverse().map((s) => [s, s]), st.season));
  $("pf-season").hidden = st.tab !== "profile" && st.tab !== "log";       /* the other tabs cover every season, or pick one a column */
  main.dataset.ptab = st.tab;
  for (const [k, id] of Object.entries(PANES)) $(id).hidden = st.tab !== k;
  if (st.tab === "profile") fill("pf-profile", ratingsHtml(ctx) + detailsHtml(ctx) + summaryHtml(ctx) + nflHtml(ctx) + healthHtml(ctx) + statsHtml(ctx));
  else if (st.tab === "log") fill("pf-log", logHtml(ctx));
  else if (st.tab === "journey") fill("pf-journey", journeyHtml(ctx));
  else if (st.tab === "against") fill("pf-against", againstHtml(ctx));
  else { askCompare(st); fill("pf-compare", compareHtml(ctx)); }
  for (const key of open) { const d = main.querySelector(`details[data-card="${key}"], details[data-srow="${key}"], details[data-week="${key}"], details[data-arow="${key}"]`); if (d) d.open = true; }
  fitNames(main);
  if (focus) { const el = main.querySelector(focus); if (el && el !== document.activeElement) el.focus({ preventScroll: true }); }
  document.body.dataset.playerReady = `${snap.league.key}-${st.id}-${st.season}-${st.tab}`;
  document.body.dataset.compareReady = ctx.cmp ? String(ctx.cmp.every((s) => !s || s.body !== null)) : "";
}

/* Compare's outer columns: set one (0 left, 1 right) to a Player, a season, or nothing. */
function setVs(side, value, push) {
  const pair = stateOf().vs;
  pair[side] = value;
  setParams({ vs: vsText(pair) }, push);
  draw();
}

/* -- the health grid: a square is named on hover and tap; a season's row steps with the arrow keys (3.9.7.1) -- */

function showSquare(sq) {
  const read = document.querySelector("[data-hread]");
  if (!sq || !read) return;
  for (const on of document.querySelectorAll(".pf-sq.is-on")) on.classList.remove("is-on");
  sq.classList.add("is-on");
  read.textContent = sq.getAttribute("aria-label");
}

function wire() {
  const main = $("main");
  main.addEventListener("click", (e) => {
    const t = e.target;
    const tab = t.closest("a[data-ptab]");
    if (tab && !e.metaKey && !e.ctrlKey) { e.preventDefault(); setParams({ tab: tab.dataset.ptab === "profile" ? null : tab.dataset.ptab }, true); return draw(); }
    const view = t.closest("[data-pview]");
    if (view) { page.view = view.dataset.pview; return draw(); }
    const sort = t.closest("button[data-asort]");
    if (sort) { setParams({ sort: sort.dataset.asort === "points" ? null : sort.dataset.asort }); return draw(); }
    const arow = t.closest("button[data-arow]");
    if (arow) { if (page.aopen.has(arow.dataset.arow)) page.aopen.delete(arow.dataset.arow); else page.aopen.add(arow.dataset.arow); return draw(); }
    const pick = t.closest("[data-cpick]");
    if (pick) return setVs(pick.dataset.side === "right" ? 1 : 0, { id: pick.dataset.cpick, season: null }, true);
    const remove = t.closest("[data-cremove]");
    if (remove) return setVs(remove.dataset.cremove === "right" ? 1 : 0, null, true);
    const weeks = t.closest("[data-weeks]");
    if (weeks) { setParams({ weeks: weeks.dataset.weeks === "all" ? null : weeks.dataset.weeks }); return draw(); }
    const sq = t.closest("[data-sq]");
    if (sq) showSquare(sq);
    if (!t.closest(".pf-find")) closeFound();
    if (!t.closest(".cp-find")) closeCompareFound();
  });
  main.addEventListener("mouseover", (e) => { const sq = e.target.closest && e.target.closest("[data-sq]"); if (sq) showSquare(sq); });
  main.addEventListener("focusin", (e) => { const row = e.target.closest && e.target.closest("[data-hrow]"); if (row && !row.querySelector(".pf-sq.is-on")) showSquare(row.querySelector("[data-sq]")); });
  main.addEventListener("keydown", (e) => {
    if (e.key === "Escape") { closeFound(); closeCompareFound(); }
    const row = e.target.closest && e.target.closest("[data-hrow]");
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!row || !step) return;
    e.preventDefault();
    const all = [...row.querySelectorAll("[data-sq]")];
    const at = all.findIndex((s) => s.classList.contains("is-on"));
    showSquare(all[Math.max(0, Math.min(all.length - 1, (at < 0 ? 0 : at + step)))]);
  });
  main.addEventListener("change", (e) => {
    const order = e.target.closest("select[data-filter='asort']");
    if (order) { setParams({ sort: order.value === "points" ? null : order.value }); return draw(); }
    const col = e.target.closest("select[data-cseason]");
    if (col && col.dataset.cseason !== "mid") {
      const side = col.dataset.cseason === "right" ? 1 : 0;
      const now = stateOf().vs[side];
      return now ? setVs(side, { id: now.id, season: col.value }, false) : undefined;
    }
    const sel = col || e.target.closest("select[data-filter='season']");
    if (!sel) return;
    const latest = stateOf().seasons.slice(-1)[0];
    setParams({ season: sel.value === latest ? null : sel.value }, true);
    draw();
  });
  main.addEventListener("input", (e) => {
    if (e.target.dataset.cfind != null) {                   /* Compare's search for one empty column (3.9.16.1) */
      const side = e.target.dataset.cfind;
      const found = $(`cp-found-${side}`);
      const list = compareFoundHtml(page.names || [], e.target.value, groupOf(page.me.position), side);
      found.innerHTML = list;
      found.hidden = !list;
      return;
    }
    if (e.target.dataset.find == null) return;
    const box = $("pf-found");
    const html = foundHtml(page.names || [], e.target.value, profileHref);
    box.innerHTML = html;
    box.hidden = !html;
  });
  main.addEventListener("error", (e) => {                   /* a photo that does not load: the drawn placeholder (3.9.2.1) */
    const img = e.target;
    if (img && img.dataset && img.dataset.photo != null) { img.hidden = true; img.parentNode.classList.add("is-none"); }
  }, true);
  wireHelp();
  window.addEventListener("popstate", () => load(page.snap, true));
  PHONE.addEventListener("change", () => draw());
  ROWS.addEventListener("change", () => draw());
}

function closeCompareFound() {
  for (const box of document.querySelectorAll(".cp-found")) if (!box.hidden) { box.hidden = true; box.innerHTML = ""; }
}

function closeFound() {
  const box = $("pf-found");
  if (box && !box.hidden) { box.hidden = true; box.innerHTML = ""; }
}

/* -- loading -------------------------------------------------------------------------------------------------- */

async function load(snap, moved = false) {
  if (!snap) return;
  const entry = leagueEntry(snap);
  const id = params().get("id") || "";
  const key = `${snap.league.key}|${entry.generated_at || ""}|${id}`;
  page.snap = snap;
  if (key === page.key && !moved) return draw();
  if (key === page.key) return draw();
  page.key = key;
  const players = entry.players || {};
  const get = (file) => fetchData(`data/${file}`).catch(() => null);
  const [me, index, names] = await Promise.all([
    id && players.profiles ? get(`${snap.league.key}/players/p/${encodeURIComponent(id)}.json`) : Promise.resolve(null),
    players.file ? get(players.file) : Promise.resolve(null),
    players.profiles ? get(players.profiles.names) : Promise.resolve(null),
  ]);
  if (page.key !== key) return;
  page.me = me && me.seasons && Object.keys(me.seasons).length ? me : null;
  page.missing = !page.me;
  page.index = index;
  page.names = names;
  page.cmp = {};
  page.asked = new Set();
  page.aopen = new Set();
  page.drawn = {};
  draw();
}

wire();
onShell((snap) => { load(snap); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { if (page.me) fitNames($("main")); });

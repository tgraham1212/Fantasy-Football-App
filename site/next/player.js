/* The Player profile at /next/ (player-profile 3.9; boards R11-PlayerProfile and PH-Players;
   docs/player-profile.md).

   The address holds what is shown (next-players-b design.md, decision 1): id (the Player), tab
   (profile | log), season, and weeks (the Game Log's filter: all | regular | playoffs). The page reads
   the Player's own file, the hub index (Manager names and colours) and the league's name list (Find a
   Player). The shell calls the draw again on every update; focus and the open details survive. */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { fitNames } from "./names.js?v=__BUILD__";
import { wireHelp } from "./help.js?v=__BUILD__";
import { selectHtml } from "./list.js?v=__BUILD__";
import { T } from "./player-text.js?v=__BUILD__";
import { topHtml, foundHtml, detailsHtml, ratingsHtml, summaryHtml, nflHtml, healthHtml, statsHtml } from "./player-cards.js?v=__BUILD__";
import { logHtml, WEEKS } from "./player-log.js?v=__BUILD__";

const TABS = ["profile", "log"];
const PHONE = window.matchMedia("(max-width: 699.98px)");
const ROWS = window.matchMedia("(max-width: 999.98px)");   /* the stat tables become tap-to-open rows (3.9.8.2) */
const page = { snap: null, key: "", me: null, index: null, names: null, view: "seasons", drawn: {}, missing: false };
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
  return { id: p.get("id") || "", tab: TABS.includes(p.get("tab")) ? p.get("tab") : "profile", season, seasons, weeks: WEEKS.includes(p.get("weeks")) ? p.get("weeks") : "all" };
}

function ctxOf(st) {
  const managers = (page.index || {}).managers || {};
  const teams = new Map(((page.snap.leagueData || {}).teams || []).map((t) => [String(t.user_id), t]));
  const nameOf = (u) => (teams.get(String(u)) || {}).display_name || (managers[u] || {}).name || String(u ?? "");
  const colourOf = (u) => { const m = managers[u] || {}; return m.colour && m.current ? `var(--mgr-${m.colour})` : "var(--mgr-former)"; };
  return { ...st, me: page.me, S: page.me.seasons[st.season], nameOf, colourOf, phone: PHONE.matches, rows: ROWS.matches, view: page.view, today: new Date() };
}

function tabsHtml(st) {
  const live = TABS.map((k) => `<a class="px-tab" href="${escapeHtml(withLeague(`player.html?id=${encodeURIComponent(st.id)}${k === "profile" ? "" : `&tab=${k}`}`))}" data-ptab="${k}"${k === st.tab ? ' aria-current="page"' : ""}>${escapeHtml(T.tabs[k])}</a>`).join("");
  const soon = T.soon.map((t) => `<span class="px-tab is-soon" aria-disabled="true" title="${escapeHtml(T.soonNote)}">${escapeHtml(t)}<span class="visually-hidden">, ${escapeHtml(T.soonNote)}</span></span>`).join("");
  return live + soon;
}

function fill(id, html) {
  const el = $(id);
  if (page.drawn[id] !== html) { el.innerHTML = html; page.drawn[id] = html; }
  return el;
}

function focusKey() {
  const a = document.activeElement;
  if (!a || a === document.body) return null;
  for (const k of ["ptab", "pview", "weeks", "hrow", "filter"]) if (a.dataset[k] != null) return `[data-${k}="${a.dataset[k]}"]`;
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
  const open = [...main.querySelectorAll("details[open]")].map((d) => d.dataset.card || d.dataset.srow || d.dataset.week).filter(Boolean);
  document.title = `${page.me.name}: ${snap.league.name}`;
  fill("pf-top", topHtml(ctx));
  fill("pf-tabs", tabsHtml(st)).setAttribute("aria-label", T.tabsLabel);
  fill("pf-season", selectHtml(T.season, "season", [...st.seasons].reverse().map((s) => [s, s]), st.season));
  main.dataset.ptab = st.tab;
  $("pf-profile").hidden = st.tab !== "profile";
  $("pf-log").hidden = st.tab !== "log";
  if (st.tab === "profile") fill("pf-profile", ratingsHtml(ctx) + detailsHtml(ctx) + summaryHtml(ctx) + nflHtml(ctx) + healthHtml(ctx) + statsHtml(ctx));
  else fill("pf-log", logHtml(ctx));
  for (const key of open) { const d = main.querySelector(`details[data-card="${key}"], details[data-srow="${key}"], details[data-week="${key}"]`); if (d) d.open = true; }
  fitNames(main);
  if (focus) { const el = main.querySelector(focus); if (el && el !== document.activeElement) el.focus({ preventScroll: true }); }
  document.body.dataset.playerReady = `${snap.league.key}-${st.id}-${st.season}-${st.tab}`;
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
    const weeks = t.closest("[data-weeks]");
    if (weeks) { setParams({ weeks: weeks.dataset.weeks === "all" ? null : weeks.dataset.weeks }); return draw(); }
    const sq = t.closest("[data-sq]");
    if (sq) showSquare(sq);
    if (!t.closest(".pf-find")) closeFound();
  });
  main.addEventListener("mouseover", (e) => { const sq = e.target.closest && e.target.closest("[data-sq]"); if (sq) showSquare(sq); });
  main.addEventListener("focusin", (e) => { const row = e.target.closest && e.target.closest("[data-hrow]"); if (row && !row.querySelector(".pf-sq.is-on")) showSquare(row.querySelector("[data-sq]")); });
  main.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeFound();
    const row = e.target.closest && e.target.closest("[data-hrow]");
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!row || !step) return;
    e.preventDefault();
    const all = [...row.querySelectorAll("[data-sq]")];
    const at = all.findIndex((s) => s.classList.contains("is-on"));
    showSquare(all[Math.max(0, Math.min(all.length - 1, (at < 0 ? 0 : at + step)))]);
  });
  main.addEventListener("change", (e) => {
    const sel = e.target.closest("select[data-filter='season']");
    if (!sel) return;
    const latest = stateOf().seasons.slice(-1)[0];
    setParams({ season: sel.value === latest ? null : sel.value }, true);
    draw();
  });
  main.addEventListener("input", (e) => {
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
  page.drawn = {};
  draw();
}

wire();
onShell((snap) => { load(snap); });
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { if (page.me) fitNames($("main")); });

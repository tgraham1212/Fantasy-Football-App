/* History at /next/ (history-page 4.14, boards R8-History, R8-RecordBook and R8-States, phone option H2;
   docs/next-site.md).

   The address holds what is shown (next-history-a design.md, decision 2; next-history-b design.md, decision 2):
   tab (overview | records | trades), cat, pos, season, mgr, manager (the former Manager card), and on Trades
   sort, dir, all, trade, view and side. Overview and the Record Book are drawn from records.json, managers.json,
   schedule.json (the latest finished week) and the league export (the Title Forecast); Trades from trades.json,
   fetched when the tab first opens. Drafts opens the current site until next-history-c. The shell calls the
   draw again on every update; opened rows, filters, focus and the scroll position survive the redraw. */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { fitNames } from "./names.js?v=__BUILD__";
import { H, RB } from "./history-text.js?v=__BUILD__";
import { championsHtml, standingsHtml, leagueRecordsHtml, titlesHtml, cardHtml } from "./history-overview.js?v=__BUILD__";
import { recordBookHtml, top25Html, kindOf, TEAM_CATS, PLAYER_CATS } from "./history-records.js?v=__BUILD__";
import { tradesTabHtml } from "./history-trades.js?v=__BUILD__";
import { tradePageHtml } from "./history-trade.js?v=__BUILD__";

const page = { snap: null, files: {}, open: new Set(), branches: new Set(), opener: null, drawn: false, scrolledTo: null, focusTitle: false };
const TRADE_KEYS = ["sort", "dir", "all", "trade", "view", "side"];
const tabOf = (p) => (p.get("tab") === "records" ? "records" : p.get("tab") === "trades" ? "trades" : "overview");
const params = () => new URLSearchParams(location.search);

function setParams(changes, push = false) {
  const p = params();
  for (const [k, v] of Object.entries(changes)) { if (v == null || v === "") p.delete(k); else p.set(k, v); }
  const url = `${location.pathname}?${p}`;
  if (push) history.pushState(null, "", url); else history.replaceState(null, "", url);
}

const leagueEntry = (snap) => (snap.index.leagues || []).find((l) => l.key === snap.league.key) || {};

function ctxOf(snap) {
  const R = page.files.records;
  const L = snap.leagueData;
  const byUser = new Map(((page.files.managers || {}).managers || []).map((m) => [String(m.user_id), m]));
  const teams = new Map((L.teams || []).map((t) => [String(t.user_id), t]));
  const T = page.files.trades || null;
  const known = { ...((T || {}).managers || {}), ...(R.managers || {}) };
  const isCurrent = (u) => teams.has(String(u)) || !!(known[u] && known[u].current);
  const p = params();
  const listQuery = (changes = {}) => {
    const q = new URLSearchParams({ tab: "trades" });
    for (const k of ["season", "mgr", "sort", "dir"]) if (p.get(k)) q.set(k, p.get(k));
    for (const [k, v] of Object.entries(changes)) { if (v == null || v === "") q.delete(k); else q.set(k, v); }
    return q;
  };
  const cat = p.get("cat") || "";
  const kind = cat ? kindOf(cat) : (p.get("kind") === "players" ? "players" : "teams");
  const standings = R.standings || [];
  return {
    R, L, B: page.files.book || { teams: {}, players: {} }, open: page.open, kind, cat,
    target: page.scrolledTo === cat ? null : cat,
    f: { season: p.get("season") || "", mgr: p.get("mgr") || "", pos: p.get("pos") || "ALL" },
    nameOf: (u) => (teams.get(String(u)) || {}).display_name || (byUser.get(String(u)) || {}).name || (known[u] || {}).name || String(u ?? ""),
    colourOf: (u) => {
      const c = (teams.get(String(u)) || byUser.get(String(u)) || {}).colour;
      return c && isCurrent(u) ? `var(--mgr-${c})` : "var(--mgr-former)";
    },
    isCurrent,
    managerHref: (u) => withLeague(`history.html?manager=${encodeURIComponent(u)}`),
    recordHref: (c) => withLeague(`history.html?tab=records${c ? `&cat=${c}` : ""}`),
    bestOf: (u) => ((byUser.get(String(u)) || {}).players || {}).best || null,
    latestWeek: (((page.files.schedule || {}).seasons || {})[String(L.season)] || {}).played_through || 0,
    managersList: standings.map((s) => String(s.user)),
    T, tx: p.get("trade") || "", view: p.get("view") === "tree" ? "tree" : "trade", side: p.get("side") || "", branches: page.branches,
    tf: { season: p.get("season") || "", mgr: p.get("mgr") || "", sort: p.get("sort") || "date", dir: p.get("dir") === "asc" ? "asc" : "desc", all: p.get("all") === "1" },
    listHref: (changes) => withLeague(`history.html?${listQuery(changes)}`),
    tradeHref: (tx, extra = {}) => withLeague(`history.html?${listQuery({ trade: tx, ...extra })}`),
    scoredHref: withLeague("trades-scored.html"),
  };
}

function tabsHtml(tab, key) {
  const link = (k, href, on) => `<a class="hx-tab" href="${href}"${on ? ' aria-current="page"' : ""}${k ? ` data-tab-link="${k}"` : ""}>${escapeHtml(H.tabs[k || "trades"])}</a>`;
  return link("overview", withLeague("history.html"), tab === "overview")
    + link("records", withLeague("history.html?tab=records"), tab === "records")
    + link("trades", withLeague("history.html?tab=trades"), tab === "trades")
    + `<a class="hx-tab" href="../#${key}/league/draft">${escapeHtml(H.tabs.drafts)}</a>`;
}

function fill(id, html) {
  const el = document.getElementById(id);
  el.innerHTML = html;
  el.hidden = !html;
  return el;
}

/* The focused filter control, found again after a redraw. */
function focusKey() {
  const a = document.activeElement;
  const box = a && a.closest && a.closest("#hx-book, #hx-trades, #hx-trade");
  if (!box) return null;
  for (const attr of ["data-kind", "data-season-f", "data-pos", "data-filter", "data-tsort", "data-tdir", "data-tall", "data-tmgr-row", "data-tview", "data-tside", "data-branch"]) {
    if (a.hasAttribute(attr)) return `#${box.id} [${attr}="${a.getAttribute(attr)}"]`;
  }
  return null;
}

/* The Trades tab's sections, or one trade in their place (4.14.9, 4.14.9.5). */
function drawTrades(ctx, on) {
  const trade = on && !!ctx.tx;
  const parts = on && !trade && ctx.T ? tradesTabHtml(ctx) : {};
  fill("tx-empty", parts.empty || "");
  fill("tx-standout", parts.standout || "");
  fill("tx-longest", parts.longest || "");
  fill("tx-all", parts.all || "");
  fill("tx-won", parts.won || "");
  document.getElementById("hx-trades").hidden = !on || trade;
  fill("hx-trade", trade && ctx.T ? tradePageHtml(ctx) : "");
  document.body.dataset.historyTrade = trade ? ctx.tx : "";
}

function draw() {
  const snap = page.snap;
  if (!snap || !page.files.records) return;
  const keepY = window.scrollY;
  const keepTreeX = (document.querySelector(".tt-desk") || {}).scrollLeft || 0;   /* a wide tree keeps its place (4.14.9.5.3.2) */
  const refocus = focusKey();
  const ctx = ctxOf(snap);
  const tab = tabOf(params());
  document.body.dataset.historyTab = tab;
  const nav = document.getElementById("hx-tabs");
  nav.setAttribute("aria-label", H.tabsLabel);
  nav.innerHTML = tabsHtml(tab, snap.league.key);
  const overview = tab === "overview";
  const trades = tab === "trades";
  if (tab === "records" && !page.files.book) loadBook();
  if (trades && !page.files.trades) loadTrades();
  const waiting = (tab === "records" && !page.files.book) || (trades && !page.files.trades);
  fill("hx-champs", overview ? championsHtml(ctx) : "");
  fill("hx-standings", overview ? standingsHtml(ctx) : "");
  fill("hx-records", overview ? leagueRecordsHtml(ctx) : "");
  fill("hx-titles", overview ? titlesHtml(ctx) : "");
  document.getElementById("hx-overview").hidden = !overview;
  fill("hx-book", tab === "records" && page.files.book ? recordBookHtml(ctx) : "");
  drawTrades(ctx, trades);
  if (waiting) return;
  document.querySelector("#hx-dialog .hx-close").textContent = RB.close;
  fitNames(document.getElementById("main"));
  if (refocus) { const el = document.querySelector(refocus); if (el) el.focus({ preventScroll: true }); }
  if (page.focusTitle) { const h = document.getElementById("tp-title"); if (h) h.focus({ preventScroll: true }); page.focusTitle = false; }

  if (page.drawn) window.scrollTo(0, keepY);
  if (page.drawn && keepTreeX) { const tree = document.querySelector(".tt-desk"); if (tree) tree.scrollLeft = keepTreeX; }
  if (tab === "records" && ctx.target && window.matchMedia("(min-width: 700px)").matches) {
    const el = document.getElementById(`rb-${ctx.target}`);
    if (el) el.scrollIntoView({ block: "start" });
  }
  page.scrolledTo = ctx.cat;
  page.drawn = true;
  const m = params().get("manager");
  const dlg = document.getElementById("hx-dialog");
  if (m && !dlg.open) openDialog(cardHtml(ctx, m), null, m);
  document.body.dataset.historyReady = "1";
}

/* -- the dialog: the former Manager card (4.14.5) and the Top 25 lists (4.14.6.3) ---------------------------- */

function openDialog(html, opener, manager) {
  if (!html) return;
  const dlg = document.getElementById("hx-dialog");
  document.getElementById("hx-dialog-body").innerHTML = html;
  dlg.dataset.manager = manager || "";
  page.opener = opener;
  fitNames(dlg);
  if (!dlg.open) dlg.showModal();
  dlg.scrollTop = 0;                                   /* always open at the top of the list (4.14.6.3) */
  const title = dlg.querySelector("#hk-title");
  if (title) { if (!title.hasAttribute("tabindex")) title.setAttribute("tabindex", "-1"); title.focus({ preventScroll: true }); }
  if (manager) setParams({ manager });
}

function wire() {
  const dlg = document.getElementById("hx-dialog");
  const forgetCard = () => { if (dlg.dataset.manager) setParams({ manager: null }); dlg.dataset.manager = ""; };
  dlg.addEventListener("cancel", forgetCard);              /* Escape: before the dialog closes */
  dlg.addEventListener("close", () => {
    forgetCard();
    if (page.opener && document.contains(page.opener)) page.opener.focus();
    page.opener = null;
  });
  dlg.addEventListener("click", (e) => { if (e.target === dlg || e.target.closest(".hx-close")) { forgetCard(); dlg.close(); } });

  document.addEventListener("click", (e) => {
    const t = e.target;
    const tabLink = t.closest("[data-tab-link]");
    if (tabLink) {
      e.preventDefault();
      const to = tabLink.dataset.tabLink;
      setParams({ tab: to === "overview" ? null : to, cat: null, kind: null, season: null, mgr: null, pos: null, ...Object.fromEntries(TRADE_KEYS.map((k) => [k, null])) }, true);
      window.scrollTo(0, 0);
      page.drawn = false;
      return draw();
    }
    const nav = t.closest("a[data-hx-nav]");                /* a trade, or the way back to the list (4.14.9.5) */
    if (nav && !e.metaKey && !e.ctrlKey && !e.shiftKey) {
      e.preventDefault();
      history.pushState(null, "", nav.getAttribute("href"));
      window.scrollTo(0, 0);
      page.drawn = false;
      page.focusTitle = !!params().get("trade");
      return draw();
    }
    const sortBtn = t.closest("[data-tsort]");
    if (sortBtn) { setParams({ sort: sortBtn.dataset.tsort === "date" ? null : sortBtn.dataset.tsort }); return draw(); }
    const dirBtn = t.closest("[data-tdir]");
    if (dirBtn) { setParams({ dir: dirBtn.dataset.tdir === "asc" ? "asc" : null }); return draw(); }
    if (t.closest("[data-tall]")) { setParams({ all: "1" }); return draw(); }
    const mgrRow = t.closest("[data-tmgr-row]");            /* a Manager's trades from the table (4.14.9.4.1) */
    if (mgrRow) {
      setParams({ mgr: mgrRow.dataset.tmgrRow, all: null });
      draw();
      const sec = document.getElementById("tx-all");
      sec.scrollIntoView({ block: "start" });
      const sel = sec.querySelector("select[data-filter='tmgr']");
      if (sel) sel.focus({ preventScroll: true });
      return;
    }
    const viewBtn = t.closest("[data-tview]");
    if (viewBtn) { setParams({ view: viewBtn.dataset.tview === "tree" ? "tree" : null }); return draw(); }
    const sideBtn = t.closest("[data-tside]");
    if (sideBtn) { page.branches.clear(); setParams({ side: sideBtn.dataset.tside }); return draw(); }
    const branch = t.closest("[data-branch]");              /* a phone tree branch (4.14.9.5.3.3) */
    if (branch) {
      const key = branch.dataset.branch;
      if (page.branches.has(key)) page.branches.delete(key); else page.branches.add(key);
      return draw();
    }
    const help = t.closest("[data-help]");
    closeHelp(help);
    if (help) return help.classList.add("is-open");
    const former = t.closest("a[data-manager]");
    if (former && !e.metaKey && !e.ctrlKey) {
      e.preventDefault();
      const ctx = ctxOf(page.snap);
      return openDialog(cardHtml(ctx, former.dataset.manager), former, former.dataset.manager);
    }
    const toggle = t.closest(".hx-toggle");
    if (toggle) {
      const id = toggle.dataset.open;
      const open = !page.open.has(id);
      if (open) page.open.add(id); else page.open.delete(id);
      toggle.setAttribute("aria-expanded", String(open));
      const holder = toggle.closest(".hc-card, tr");
      holder.classList.toggle("is-open", open);
      const more = document.getElementById(toggle.getAttribute("aria-controls"));
      if (more && more.tagName === "TR") more.classList.toggle("is-open", open);
      toggle.querySelector(".hx-chev").classList.toggle("is-open", open);
      return;
    }
    const top = t.closest("[data-top25]");
    if (top) return openDialog(top25Html(top.dataset.top25, ctxOf(page.snap)), top);
    const kind = t.closest("[data-kind]");
    if (kind) { setParams({ kind: kind.dataset.kind === "players" ? "players" : null, cat: null, pos: null }); return draw(); }
    const season = t.closest("[data-season-f]");
    if (season) { setParams({ season: season.dataset.seasonF }); return draw(); }
    const pos = t.closest("[data-pos]");
    if (pos) { setParams({ pos: pos.dataset.pos === "ALL" ? null : pos.dataset.pos }); return draw(); }
  });

  document.addEventListener("change", (e) => {
    const sel = e.target.closest("select[data-filter]");
    if (!sel) return;
    if (sel.dataset.filter === "mgr") setParams({ mgr: sel.value });
    if (sel.dataset.filter === "cat") { setParams({ cat: sel.value }); page.scrolledTo = sel.value; }
    if (sel.dataset.filter === "tseason") setParams({ season: sel.value, all: null });
    if (sel.dataset.filter === "tmgr") setParams({ mgr: sel.value, all: null });
    if (sel.dataset.filter === "tsort") setParams({ sort: sel.value === "date" ? null : sel.value });
    draw();
  });

  /* The measure explanations (4.14.9.7): shown on hover, focus or tap; Escape or a tap elsewhere hides them. */
  for (const [on, off] of [["mouseover", "mouseout"], ["focusin", "focusout"]]) {
    document.addEventListener(on, (e) => { const h = e.target.closest && e.target.closest("[data-help]"); if (h) h.classList.add("is-open"); });
    document.addEventListener(off, (e) => { const h = e.target.closest && e.target.closest("[data-help]"); if (h) h.classList.remove("is-open"); });
  }
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeHelp(null); });

  window.addEventListener("popstate", () => { page.drawn = false; draw(); });
}

function closeHelp(keep) {
  for (const h of document.querySelectorAll("[data-help].is-open")) if (h !== keep) h.classList.remove("is-open");
}

/* -- loading -------------------------------------------------------------------------------------------------- */

async function load(snap) {
  page.snap = snap;
  const entry = leagueEntry(snap);
  const get = (e) => (e && e.file ? fetchData(`data/${e.file}`).catch(() => null) : null);
  const [records, managers, schedule] = await Promise.all([get(entry.records), get(entry.managers), get(entry.schedule)]);
  page.files = { records, managers, schedule, book: null, trades: null };
  page.bookLoading = null;
  page.tradesLoading = null;
  page.branches.clear();
  draw();
}

/* The Record Book file (about 150 kB compressed) loads only when the Record Book is opened. */
function loadBook() {
  if (page.bookLoading) return;
  const rec = (leagueEntry(page.snap) || {}).records || {};
  page.bookLoading = (rec.book ? fetchData(`data/${rec.book}`).catch(() => null) : Promise.resolve(null)).then((book) => {
    page.files.book = book || { teams: {}, players: {}, current_season: null };
    draw();
  });
}

/* The trades file (about 35 kB compressed for dynasty) loads only when the Trades tab or a trade is opened. */
function loadTrades() {
  if (page.tradesLoading) return;
  const entry = (leagueEntry(page.snap) || {}).trades || {};
  page.tradesLoading = (entry.file ? fetchData(`data/${entry.file}`).catch(() => null) : Promise.resolve(null)).then((trades) => {
    page.files.trades = trades || { trades: [], nodes: {}, managers: {}, rankings: [], superlatives: {} };
    draw();
  });
}

/* Categories known to the Record Book, for links from Week and Season (4.14.6.5). */
export const CATEGORIES = [...TEAM_CATS, ...PLAYER_CATS];

wire();
onShell((snap) => { load(snap); });
window.addEventListener("resize", () => fitNames(document.getElementById("main")));

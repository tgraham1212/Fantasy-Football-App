/* League page, Trades tab: the Managers' trade rankings and superlatives (Rankings, the default; a row
   opens that Manager's trades), every completed trade (History: newest first, or by Initial or Full Chain
   WAR), and for the trade picked a panel below with its two sides (Trade) and each
   Manager's trade tree (Tree): group boxes in generation columns from 768 px, an indented list that opens
   one "Traded for" at a time below that. Every figure comes from data/<league>/trades.json
   (src/ffapp/trades.py); this module only renders. Managers wear the site's team colours (ownerColor). */

import { crest, escapeHtml, fitNames, headshot, shortName, wireImages } from "./people.js?v=__BUILD__";
import { comparator, markSorted, wireHeaders } from "./sorting.js?v=__BUILD__";

const state = {
  leagueKey: null,
  entry: null,       // index.leagues[i].trades
  data: null,        // data/<league>/trades.json
  view: "rankings",  // "rankings" | "history"
  season: "all",
  order: "newest",   // History order: "newest" | "initial" | "chain"
  expanded: null,    // Rankings: the Manager whose trades are open
  manager: "all",
  tx: null,          // the trade in the panel
  panel: "trade",    // "trade" | "tree"
  treeUid: null,     // whose tree the Tree view shows
  open: new Set(),   // phone tree: open "Traded for" branches (node:asset)
  sort: { key: "net_initial", dir: "desc" },
  colorOf: () => null,
  onChange: () => {},
};

const $ = (id) => document.getElementById(id);
const ORD = { 1: "1st", 2: "2nd", 3: "3rd" };
const ordinal = (n) => ORD[n] || `${n}th`;
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const FIRST_DIR = { manager: "desc", trades: "desc", record: "desc", net_initial: "desc", net_chain: "desc" };
const COLUMNS = {
  manager: { text: (r) => name(r.uid) },
  trades: { value: (r) => r.trades },
  record: { value: (r) => r.won - r.lost },
  net_initial: { value: (r) => r.net_initial },
  net_chain: { value: (r) => r.net_chain },
};
// desktop tree geometry (px): card width and height, gaps, box header (taller with two partners)
const TREE = { cw: 250, ch: 104, gap: 90, vg: 10, hdr: 30, hdr2: 54, pad: 10 };   // ch leaves room for one wrapped line

async function fetchJson(path) {
  const res = await fetch(path, { cache: "no-cache" });
  if (!res.ok) throw new Error(`${path}: HTTP ${res.status}`);
  return res.json();
}

// -- loading and URL ------------------------------------------------------------------------------------

/* `route` is the URL path after /league/trades: an optional "history" (Rankings is the default), then
   an optional trade id, then "tree" and the Manager whose tree shows. */
export async function loadTrades(leagueKey, entry, route, onChange, colorOf) {
  const sameLeague = state.leagueKey === leagueKey;
  state.leagueKey = leagueKey;
  state.entry = entry || null;
  state.onChange = onChange || state.onChange;
  state.colorOf = colorOf || state.colorOf;
  if (!sameLeague) Object.assign(state, { view: "rankings", season: "all", manager: "all", order: "newest", expanded: null, tx: null, panel: "trade", treeUid: null });
  state.data = state.entry ? await fetchJson(`data/${state.entry.file}`) : null;
  if (route && route.length) {
    let parts = route;
    state.view = parts[0] === "history" ? "history" : "rankings";
    if (parts[0] === "history" || parts[0] === "rankings") parts = parts.slice(1);
    state.tx = /^\d+$/.test(parts[0] || "") ? parts[0] : null;
    state.panel = parts[1] === "tree" ? "tree" : "trade";
    state.treeUid = parts[1] === "tree" ? parts[2] || null : null;
  }
  if (state.data && state.tx && !trade(state.tx)) state.tx = null;
  if (state.data && !state.data.trees) state.panel = "trade";
  render();
}

/* The URL part after /league/trades. */
export function tradesSlug() {
  let out = state.view === "history" ? "/history" : "";
  if (state.tx) out += `/${state.tx}`;
  if (state.tx && state.panel === "tree" && state.treeUid) out += `/tree/${state.treeUid}`;
  return out;
}

export function showTrades() {
  if (state.data) fitNames($("tr-page"));
}

export function initTrades() {
  $("tr-views").addEventListener("click", (e) => {
    const b = e.target.closest("[data-tr-view]");
    if (!b) return;
    state.view = b.dataset.trView;
    render();
    state.onChange();
  });
  $("tr-season").addEventListener("change", (e) => { state.season = e.target.value; render(); state.onChange(); });
  $("tr-manager").addEventListener("change", (e) => { state.manager = e.target.value; render(); state.onChange(); });
  $("tr-sort").addEventListener("change", (e) => { state.order = e.target.value; renderList(); });
  $("tr-panel-views").addEventListener("click", (e) => {
    const b = e.target.closest("[data-tr-panel]");
    if (!b) return;
    setPanel(b.dataset.trPanel);
  });
  $("tr-page").addEventListener("click", (e) => {
    if (e.target.closest("a")) return;
    const row = e.target.closest("[data-tr-open]");
    if (row) { openTrade(row.dataset.trOpen, row.dataset.trTree || null); return; }
    const mgrRow = e.target.closest("[data-tr-mgr]");
    if (mgrRow) {
      const uid = mgrRow.dataset.trMgr;
      state.expanded = state.expanded === uid ? null : uid;
      renderRankings();
      const again = $("tr-rankings").querySelector(`button[data-tr-mgr="${CSS.escape(uid)}"]:not([hidden])`);
      if (again && mgrRow.matches("button")) again.focus();
      return;
    }
    const who = e.target.closest("[data-tr-tree-uid]");
    if (who) { state.treeUid = who.dataset.trTreeUid; state.open.clear(); renderPanel(); state.onChange(); return; }
    const branch = e.target.closest("[data-tr-branch]");
    if (branch) {
      const key = branch.dataset.trBranch;
      if (state.open.has(key)) state.open.delete(key); else state.open.add(key);
      renderTree();
      const again = $("tr-tree").querySelector(`[data-tr-branch="${CSS.escape(key)}"]`);
      if (again) again.focus();
      return;
    }
    const more = e.target.closest("[data-tr-seasons]");
    if (more) {
      const box = more.closest(".tr-asset").querySelector(".tr-by-season");
      const open = more.getAttribute("aria-expanded") !== "true";
      more.setAttribute("aria-expanded", String(open));
      box.hidden = !open;
    }
  });
  addEventListener("resize", () => { if (!$("tr-page").hidden && state.data) fitNames($("tr-page")); });
}

function openTrade(tx, treeUid) {
  state.tx = tx;
  state.open.clear();
  if (treeUid && state.data.trees) { state.panel = "tree"; state.treeUid = treeUid; }
  else { state.panel = "trade"; state.treeUid = null; }
  for (const b of $("tr-rows").querySelectorAll(".tr-row")) b.setAttribute("aria-pressed", String(b.dataset.trOpen === tx));
  renderPanel();
  state.onChange();
  $("tr-panel").scrollIntoView({ block: "start", behavior: "smooth" });
}

function setPanel(panel) {
  state.panel = panel === "tree" && state.data.trees ? "tree" : "trade";
  if (state.panel === "tree" && !state.treeUid) state.treeUid = defaultTreeUid(trade(state.tx));
  renderPanel();
  state.onChange();
}

// -- shared pieces --------------------------------------------------------------------------------------

const trade = (tx) => state.data.trades.find((t) => t.tx === tx);
const node = (id) => state.data.nodes[id];
const name = (uid) => state.data.managers[uid]?.name || /*copy:LG-134*/"Former Manager";
const colour = (uid) => `var(${state.colorOf(uid) || "--former-3"})`;
const sideOf = (t, uid) => t.sides.map(node).find((n) => n.uid === uid);
const signed = (x) => (x == null ? "–" : `${x > 0.004 ? "+" : x < -0.004 ? "−" : ""}${Math.abs(x).toFixed(2)}`);
const tone = (x) => (x == null || Math.abs(x) < 0.005 ? "" : x > 0 ? "tr-pos" : "tr-neg");
const yy = (s) => `’${String(s).slice(2)}`;

function longDate(iso) {
  const [y, m, d] = iso.split("-").map(Number);
  return `${MONTHS[m - 1]} ${String(d).padStart(2, "0")}, ${y}`;
}

function mgrCrest(uid, size = "xs") {
  const m = state.data.managers[uid];
  return crest(m ? { ...m, user_id: uid } : null, size, state.colorOf(uid));
}

function mgrName(uid) {
  const m = state.data.managers[uid];
  if (!m) return `<span class="tr-mname">${escapeHtml(name(uid))}</span>`;
  return `<a class="manager-link tr-mname" href="#${state.leagueKey}/managers/${encodeURIComponent(m.name)}" data-manager-link="${escapeHtml(m.name)}">${escapeHtml(m.name)}</a>`;
}

function chip(uid, text) {
  return `<span class="tr-chip" style="--mc: ${colour(uid)}"><span class="tr-dot" aria-hidden="true"></span>${escapeHtml(text)}</span>`;
}

function posPill(pos) {
  return pos ? `<span class="mgr-pill tr-pos-pill ${pos.toLowerCase()}">${escapeHtml(pos)}</span>` : "";
}

function value(x, label) {
  return `<span class="tr-val"><span class="tr-num ${tone(x)}">${signed(x)}</span><span class="tr-unit">${label}</span></span>`;
}

function exitChip(a) {
  const ex = a.exit || {};
  if (a.unresolved) return `<span class="tr-flag">${/*copy:LG-135*/"Unresolved"}</span>`;
  if (ex.type === "roster") return `<span class="tr-flag tr-on">${/*copy:LG-136*/"On Roster"}</span>`;
  if (ex.type === "traded") return chip(ex.to, `→ ${name(ex.to)} ${yy(ex.season)} wk ${ex.week}`);
  if (ex.type === "dropped") return `<span class="tr-exit">${/*copy:LG-137*/"Dropped"} ${yy(ex.season)} wk ${ex.week}</span>`;
  if (ex.type === "kept") return `<span class="tr-exit">${/*copy:LG-138*/"Kept to season end"}</span>`;
  return `<span class="tr-exit muted">${/*copy:LG-139*/"Left the team"}</span>`;
}

function assetHead(a) {
  if (a.kind === "pick" && !a.drafted) return `<span class="tr-badge" aria-hidden="true">R${a.round}</span>`;
  return headshot(a.pid);
}

const THIRD = { slot: "", forecast: /*copy:LG-140*/" (forecast)" };

/* (title html, line 1, line 2, value html, tooltip) for an asset card; `short` for the narrow tree cards,
   where a drafted pick's line drops the pick's season (its seasons on the team follow). */
function assetLines(a, short = false) {
  const pickName = (p) => `${p.season} ${ordinal(p.round)}`;
  if (a.kind === "pick" && a.unresolved) {
    const basis = a.basis === "round_average" ? /*copy:LG-141*/"Round average"
      : a.basis === "round_slot_war" ? /*copy:LG-142*/"Round average slot WAR"
      : `${a.group ? a.group.split("-")[1] : ""} ${ordinal(a.round)}${THIRD[a.basis] || ""}`;
    const v = a.value == null ? `<span class="tr-val"><span class="tr-unit">${/*copy:LG-144*/"No pick value yet"}</span></span>` : value(a.value, /*copy:LG-145*/"pick value");
    return [escapeHtml(pickName(a)), `${basis} · ${/*copy:LG-146*/"from"} ${name(a.from)}`, /*copy:LG-147*/"Not used yet", v, ""];
  }
  if (a.kind === "pick" && !a.drafted) {
    const b = a.became;
    if (b) {
      const tip = `${/*copy:LG-148*/"Traded on before the"} ${a.season} ${/*copy:LG-149*/"draft"}. ${name(b.by)} ${/*copy:LG-150*/"drafted"} ${b.name} (${b.pos}) ${/*copy:LG-151*/"with it at pick"} ${b.slot}.`;
      return [escapeHtml(pickName(a)), `${/*copy:LG-152*/"Became"} ${b.name} (${b.pos})`, `${/*copy:LG-153*/"Pick"} ${b.slot} · ${name(b.by)}`, "", tip];
    }
    if (a.exit?.type === "traded") return [escapeHtml(pickName(a)), /*copy:LG-154*/"Traded on before the draft", /*copy:LG-155*/"Not drafted yet", "", ""];
    return [escapeHtml(pickName(a)), /*copy:LG-156*/"Not used by this team", "", "", ""];
  }
  const seasons = a.seasons || /*copy:LG-157*/"Never played for this team";
  const line1 = a.kind !== "pick" ? seasons
    : short ? `${/*copy:LG-234*/"Pick"} ${a.slot} · ${seasons}` : `${pickName(a)} · ${/*copy:LG-158*/"pick"} ${a.slot} · ${seasons}`;
  const line2 = a.games ? `${a.games} GP · ${a.ppg.toFixed(1)} PPG` : a.pending ? /*copy:LG-159*/"No games yet" : "0 GP";
  return [`${shortName(a.name, a.pos)}${posPill(a.pos)}`, line1, line2, value(a.war, "WAR"), ""];
}

function assetCard(a, i) {
  const [title, l1, l2, v, tip] = assetLines(a);
  const seasons = Object.entries(a.by_season || {});
  const more = seasons.length
    ? `<button type="button" class="tr-more" data-tr-seasons aria-expanded="false">${/*copy:LG-160*/"Season by season"}</button>`
    : "";
  const box = seasons.length
    ? `<div class="tr-by-season" hidden>${seasons.map(([s, r]) => `<span><b>${s}</b> <span class="${tone(r.war)}">${signed(r.war)}</span> <span class="muted">${r.games} GP${r.ppg != null ? ` · ${r.ppg.toFixed(1)}` : ""}</span></span>`).join("")}</div>`
    : "";
  return `<li class="tr-asset" data-asset="${i}"${tip ? ` title="${escapeHtml(tip)}"` : ""}>
    <div class="tr-asset-top">${assetHead(a)}<span class="tr-asset-text"><span class="tr-asset-name">${title}</span>
      <span class="tr-line">${escapeHtml(l1)}</span>${l2 ? `<span class="tr-line">${escapeHtml(l2)}</span>` : ""}</span>${v}</div>
    <div class="tr-asset-foot">${exitChip(a)}${more}</div>${box}</li>`;
}

function totals(n) {
  const chain = n.chain == null ? "" : `<span class="tr-total"><span class="tr-unit">${/*copy:LG-161*/"Full Chain"}</span><span class="tr-num ${tone(n.chain)}">${signed(n.chain)}</span></span>`;
  return `<span class="tr-totals"><span class="tr-total"><span class="tr-unit">${/*copy:LG-162*/"Initial"}</span><span class="tr-num ${tone(n.initial)}">${signed(n.initial)}</span></span>${chain}</span>`;
}

function shortAsset(a) {
  if (a.kind === "player") return a.name;
  if (a.drafted) return `${a.name} (${a.season} ${ordinal(a.round)})`;
  return `${a.season} ${ordinal(a.round)}`;
}

// -- rendering ------------------------------------------------------------------------------------------

function render() {
  const has = !!state.data;
  $("tr-unavailable").hidden = has;
  for (const b of $("tr-views").querySelectorAll("button")) b.setAttribute("aria-pressed", String(b.dataset.trView === state.view));
  // the filters keep their space in Rankings, so the view toggle never moves
  for (const label of document.querySelectorAll("#tr-controls .tr-filter")) label.classList.toggle("dr-off", state.view !== "history");
  $("tr-history").hidden = !has || state.view !== "history";
  $("tr-rankings").hidden = !has || state.view !== "rankings";
  if (!has) { $("tr-panel").hidden = true; return; }
  renderFilters();
  renderList();
  renderRankings();
  renderPanel();
}

function renderFilters() {
  const seasons = state.data.seasons;
  if (state.season !== "all" && !seasons.includes(state.season)) state.season = "all";
  $("tr-season").innerHTML = [`<option value="all">${/*copy:LG-163*/"All seasons"}</option>`, ...seasons.map((s) => `<option value="${s}"${s === state.season ? " selected" : ""}>${s}</option>`)].join("");
  const uids = [...new Set(state.data.trades.flatMap((t) => t.sides.map((n) => node(n).uid)))].sort((a, b) => name(a).localeCompare(name(b)));
  if (state.manager !== "all" && !uids.includes(state.manager)) state.manager = "all";
  $("tr-manager").innerHTML = [`<option value="all">${/*copy:LG-164*/"All Managers"}</option>`, ...uids.map((u) => `<option value="${u}"${u === state.manager ? " selected" : ""}>${escapeHtml(name(u))}</option>`)].join("");
  const orders = [["newest", /*copy:LG-214*/"Newest first"], ["initial", /*copy:LG-215*/"Most Initial WAR"]];
  if (state.data.trees) orders.push(["chain", /*copy:LG-216*/"Most Full Chain WAR"]);
  if (!orders.some(([k]) => k === state.order)) state.order = "newest";
  $("tr-sort").innerHTML = orders.map(([k, label]) => `<option value="${k}"${k === state.order ? " selected" : ""}>${label}</option>`).join("");
}

/* A trade's value for the History order: the chosen Manager's side, or with all Managers its best side. */
function orderValue(t, key) {
  const sides = t.sides.map(node);
  const own = state.manager !== "all" ? sides.find((n) => n.uid === state.manager) : null;
  return own ? own[key] ?? -Infinity : Math.max(...sides.map((n) => n[key] ?? -Infinity));
}

function filtered() {
  const rows = state.data.trades.filter((t) => (state.season === "all" || t.season === state.season)
    && (state.manager === "all" || t.sides.some((n) => node(n).uid === state.manager)));
  if (state.order === "newest") return rows;   // the file is newest first
  return [...rows].sort((a, b) => orderValue(b, state.order) - orderValue(a, state.order) || b.ts - a.ts);
}

function sideBlock(n) {
  const tag = n.result === "won" ? `<span class="tr-tag tr-won">${/*copy:LG-165*/"Won by"} ${n.margin.toFixed(2)}</span>`
    : n.result === "even" ? `<span class="tr-tag">${/*copy:LG-166*/"Even"}</span>` : "";
  const chain = n.chain == null ? "" : `<span class="tr-sub">${/*copy:LG-167*/"chain"} ${signed(n.chain)}</span>`;
  return `<span class="tr-side">${mgrCrest(n.uid)}<span class="tr-side-text"><span class="tr-side-who">${escapeHtml(name(n.uid))} <span class="muted">${/*copy:LG-168*/"got"}</span></span>
    <span class="tr-side-assets">${escapeHtml(n.assets.map(shortAsset).join(", ") || (n.faab ? `$${n.faab} FAAB` : "–"))}</span>${tag}</span>
    <span class="tr-side-vals"><span class="tr-num ${tone(n.initial)}">${signed(n.initial)}</span>${chain}</span></span>`;
}

function renderList() {
  const rows = filtered();
  const how = { newest: /*copy:LG-171*/"newest first", initial: /*copy:LG-217*/"most Initial WAR first", chain: /*copy:LG-218*/"most Full Chain WAR first" }[state.order];
  $("tr-count").textContent = `${rows.length} ${rows.length === 1 ? /*copy:LG-169*/"trade" : /*copy:LG-170*/"trades"} · ${how} · ${/*copy:LG-219*/"values are WAR for the team that got them"}`;
  $("tr-none").hidden = rows.length > 0;
  $("tr-rows").innerHTML = rows.map((t) => `<li><button type="button" class="tr-row" data-tr-open="${t.tx}" aria-pressed="${t.tx === state.tx}" style="--sides: ${t.sides.length}" aria-label="${escapeHtml(`${longDate(t.date)}: ${t.sides.map((n) => name(node(n).uid)).join(" and ")}. ${/*copy:LG-213*/"Open the trade"}`)}">
      <span class="tr-when"><b>${longDate(t.date)}</b><span class="tr-sub">${t.season} · ${/*copy:LG-172*/"week"} ${t.week}</span></span>
      ${t.sides.map((n) => sideBlock(node(n))).join("")}</button></li>`).join("");
  wireImages($("tr-rows"));
  // the list scrolls inside its own box: bring the open trade into it (the page itself stays put)
  const list = $("tr-rows"), open = state.tx && list.querySelector(`[data-tr-open="${state.tx}"]`);
  list.scrollTop = open ? Math.max(0, open.parentElement.offsetTop - list.clientHeight / 3) : 0;
}

function supCard(kind, s, title, big, line1, line2, uids, tree = null) {
  return `<button type="button" class="tr-sup" data-sup="${kind}" data-tr-open="${s.tx}"${tree ? ` data-tr-tree="${tree}"` : ""}>
    <span class="tr-sup-title">${title}</span><span class="tr-sup-big">${big}</span>
    <span class="tr-sup-line">${uids.map((u) => mgrCrest(u)).join("")}<span>${escapeHtml(line1)}</span></span>
    <span class="tr-sub">${escapeHtml(line2)}</span></button>`;
}

function renderRankings() {
  const s = state.data.superlatives || {};
  const date = (tx) => longDate(trade(tx).date);
  const cards = [];
  if (s.lopsided) cards.push(supCard("lopsided", s.lopsided, /*copy:LG-173*/"Most Lopsided", `${s.lopsided.gap.toFixed(2)} WAR`, `${name(s.lopsided.winner)} ${/*copy:LG-174*/"over"} ${name(s.lopsided.loser)}`, date(s.lopsided.tx), [s.lopsided.winner, s.lopsided.loser]));
  if (s.blockbuster) cards.push(supCard("blockbuster", s.blockbuster, /*copy:LG-175*/"Largest Blockbuster", `${s.blockbuster.total.toFixed(2)} WAR ${/*copy:LG-176*/"traded"}`, s.blockbuster.uids.map(name).join(" and "), `${date(s.blockbuster.tx)} · ${/*copy:LG-177*/"both sides' Initial WAR, added up"}`, s.blockbuster.uids));
  if (s.longest_tree) cards.push(supCard("longest", s.longest_tree, /*copy:LG-178*/"Longest Tree", `${s.longest_tree.size} ${/*copy:LG-179*/"trades"}`, name(s.longest_tree.uid), `${/*copy:LG-180*/"From the"} ${date(s.longest_tree.tx)} ${/*copy:LG-181*/"trade"}`, [s.longest_tree.uid], s.longest_tree.uid));
  if (s.biggest_chain) cards.push(supCard("chain", s.biggest_chain, /*copy:LG-182*/"Biggest Full Chain", `${signed(s.biggest_chain.chain)} WAR`, name(s.biggest_chain.uid), `${/*copy:LG-183*/"Everything the"} ${date(s.biggest_chain.tx)} ${/*copy:LG-184*/"trade turned into"}`, [s.biggest_chain.uid], s.biggest_chain.uid));
  if (s.one_sided) cards.push(supCard("one_sided", s.one_sided, /*copy:LG-185*/"Most One-Sided Partners", `${s.one_sided.net.toFixed(2)} WAR`, `${name(s.one_sided.ahead)} ${/*copy:LG-186*/"over"} ${name(s.one_sided.behind)}`, `${s.one_sided.trades} ${/*copy:LG-187*/"trades between them"}`, [s.one_sided.ahead, s.one_sided.behind]));
  if (s.frequent) cards.push(supCard("frequent", s.frequent, /*copy:LG-188*/"Most Frequent Partners", `${s.frequent.trades} ${/*copy:LG-189*/"trades"}`, s.frequent.uids.map(name).join(" and "), `${/*copy:LG-190*/"Latest"}: ${date(s.frequent.tx)}`, s.frequent.uids));
  $("tr-sups").innerHTML = cards.join("");

  const chains = state.data.trees;
  const col = COLUMNS[state.sort.key] || COLUMNS.net_initial;
  const rows = [...state.data.rankings].sort(comparator(col, state.sort.dir, (a, b) => b.net_initial - a.net_initial));
  const scale = (key) => Math.max(1, ...rows.map((r) => Math.abs(r[key] || 0)));
  const bar = (x, key) => {
    const w = Math.min(50, (Math.abs(x) / scale(key)) * 50);
    return `<span class="tr-bar" aria-hidden="true"><span class="tr-bar-fill ${x >= 0 ? "pos" : "neg"}" style="${x >= 0 ? "left" : "right"}: 50%; width: ${w.toFixed(1)}%"></span></span>`;
  };
  const head = (key, label, cls = "num") => `<th scope="col" class="${cls}" data-col="${key}"><button type="button" class="sort">${label}</button></th>`;
  const rec = (r) => `${r.won}-${r.lost}-${r.even}`;
  const cols = chains ? 6 : 5;
  const expander = (r) => `<button type="button" class="tr-expand" data-tr-mgr="${r.uid}" aria-expanded="${state.expanded === r.uid}" aria-label="${escapeHtml(`${/*copy:LG-220*/"Show the trades of"} ${name(r.uid)}`)}"><span aria-hidden="true">${state.expanded === r.uid ? "▾" : "▸"}</span></button>`;
  const wide = $("tr-rankings").querySelector(".tr-wide");
  wide.innerHTML = `<table class="plain tr-table"><thead><tr><th scope="col">#</th>${head("manager", "Manager", "")}${head("trades", "Trades")}${head("record", "Record (W-L-Even)")}
      ${head("net_initial", "Net Initial WAR")}${chains ? head("net_chain", "Net Full Chain WAR") : ""}</tr></thead>
    <tbody>${rows.map((r, i) => `<tr class="tr-mgr-row${state.expanded === r.uid ? " open" : ""}" data-tr-mgr="${r.uid}"><td class="muted"><span class="tr-rank-cell">${expander(r)}${i + 1}</span></td><td><span class="lg-who">${mgrCrest(r.uid)}${mgrName(r.uid)}</span></td>
      <td class="num">${r.trades}</td><td class="num">${rec(r)}</td>
      <td class="num"><span class="tr-net"><span class="tr-num ${tone(r.net_initial)}">${signed(r.net_initial)}</span>${bar(r.net_initial, "net_initial")}</span></td>
      ${chains ? `<td class="num"><span class="tr-net"><span class="tr-num ${tone(r.net_chain)}">${signed(r.net_chain)}</span>${bar(r.net_chain, "net_chain")}</span></td>` : ""}</tr>
      ${state.expanded === r.uid ? managerTrades(r.uid, "rows") : ""}`).join("")}</tbody></table>`;
  const table = wide.querySelector("table");
  markSorted(table.querySelectorAll("thead th[data-col]"), state.sort);
  wireHeaders(table, (key) => {
    state.sort = state.sort.key === key ? { key, dir: state.sort.dir === "asc" ? "desc" : "asc" } : { key, dir: FIRST_DIR[key] };
    renderRankings();
  });
  $("tr-rankings").querySelector(".tr-rank-list").innerHTML = rows.map((r, i) => `<li><span class="muted tr-rank-no">${i + 1}</span><span class="tr-rank-row">
      <span class="ps-line"><span class="lg-who">${mgrCrest(r.uid)}${mgrName(r.uid)}</span><span class="tr-num ${tone(r.net_initial)}">${signed(r.net_initial)}</span></span>
      <span class="dr-meta">${r.trades} ${/*copy:LG-191*/"trades"} · ${rec(r)}${chains ? ` · ${/*copy:LG-192*/"Full Chain"} <b class="${tone(r.net_chain)}">${signed(r.net_chain)}</b>` : ""}</span>
      <button type="button" class="tr-expand-wide" data-tr-mgr="${r.uid}" aria-expanded="${state.expanded === r.uid}">${state.expanded === r.uid ? /*copy:LG-221*/"Hide trades" : /*copy:LG-222*/"Show trades"} <span aria-hidden="true">${state.expanded === r.uid ? "▴" : "▾"}</span></button>
      ${state.expanded === r.uid ? managerTrades(r.uid, "list") : ""}</span></li>`).join("");
  wireImages($("tr-rankings"));
  fitNames($("tr-rankings"));
}

/* One Manager's trades, newest first: each opens the trade; net WAR is their side minus the mean of the
   other sides, with a bar scaled to their largest. */
function managerTrades(uid, kind) {
  const rows = state.data.trades.filter((t) => t.sides.some((n) => node(n).uid === uid)).map((t) => {
    const sides = t.sides.map(node);
    const own = sides.find((n) => n.uid === uid);
    const others = sides.filter((n) => n !== own);
    const mean = (k) => others.reduce((s, n) => s + (n[k] ?? 0), 0) / others.length;
    return { t, others, initial: own.initial - mean("initial"), chain: own.chain == null ? null : own.chain - mean("chain") };
  });
  const chains = state.data.trees;
  const top = (k) => Math.max(0.01, ...rows.map((r) => Math.abs(r[k] ?? 0)));
  const bar = (x, k) => `<span class="tr-bar" aria-hidden="true"><span class="tr-bar-fill ${x >= 0 ? "pos" : "neg"}" style="${x >= 0 ? "left" : "right"}: 50%; width: ${Math.min(50, (Math.abs(x) / top(k)) * 50).toFixed(1)}%"></span></span>`;
  const net = (x, k) => `<span class="tr-net"><span class="tr-num ${tone(x)}">${signed(x)}</span>${bar(x, k)}</span>`;
  const tree = state.data.trees ? ` data-tr-tree="${uid}"` : "";
  const open = (r) => `<button type="button" class="tr-open" data-tr-open="${r.t.tx}"${tree} aria-label="${escapeHtml(`${longDate(r.t.date)}: ${/*copy:LG-233*/"Open the trade"}`)}">${/*copy:LG-232*/"Week"} ${r.t.week}, ${r.t.season}</button>`;
  const who = (r) => r.others.map((n) => `<span class="lg-who">${mgrCrest(n.uid)}<span>${escapeHtml(name(n.uid))}</span></span>`).join(" ");
  if (kind === "list") {
    return `<ul class="tr-mgr-trades">${rows.map((r) => `<li data-tr-open="${r.t.tx}"${tree}>${open(r)}<span class="tr-mgr-who">${/*copy:LG-223*/"with"} ${who(r)}</span>
      <span class="dr-meta">${/*copy:LG-224*/"Net Initial"} <b class="${tone(r.initial)}">${signed(r.initial)}</b>${chains ? ` · ${/*copy:LG-225*/"Net Full Chain"} <b class="${tone(r.chain)}">${signed(r.chain)}</b>` : ""}</span></li>`).join("")}</ul>`;
  }
  // rows of the Rankings table: the trade under Manager, its partner across Trades and Record, each net
  // with its bar under its own column
  return rows.map((r, i) => `<tr class="tr-subrow${i === rows.length - 1 ? " last" : ""}" data-sub="${uid}" data-tr-open="${r.t.tx}"${tree}><td></td><td class="tr-sub-when">${open(r)}</td>
    <td colspan="2" class="tr-sub-who">${who(r)}</td><td class="num">${net(r.initial, "initial")}</td>${chains ? `<td class="num">${net(r.chain, "chain")}</td>` : ""}</tr>`).join("");
}

function defaultTreeUid(t) {
  if (!t) return null;
  if (state.manager !== "all" && t.sides.some((n) => node(n).uid === state.manager)) return state.manager;
  return node(t.sides[0]).uid;
}

function renderPanel() {
  const t = state.tx ? trade(state.tx) : null;
  $("tr-panel").hidden = !t;
  if (!t) return;
  const trees = state.data.trees;
  $("tr-panel-views").hidden = !trees;
  if (!trees) state.panel = "trade";
  if (state.panel === "tree" && !t.sides.some((n) => node(n).uid === state.treeUid)) state.treeUid = defaultTreeUid(t);
  for (const b of $("tr-panel-views").querySelectorAll("button")) b.setAttribute("aria-pressed", String(b.dataset.trPanel === state.panel));
  const sides = t.sides.map(node);
  $("tr-panel-h").innerHTML = sides.map((n) => `<span class="tr-title-side">${mgrCrest(n.uid, "sm")}${escapeHtml(name(n.uid))}</span>`).join(`<span class="tr-vs">${/*copy:LG-193*/"vs"}</span>`);
  $("tr-panel-sub").textContent = `${longDate(t.date)} · ${t.season} ${/*copy:LG-194*/"week"} ${t.week}`;
  $("tr-trade").hidden = state.panel !== "trade";
  $("tr-tree").hidden = state.panel !== "tree";
  $("tr-panel").classList.toggle("tr-full", state.panel === "tree");
  if (state.panel === "trade") {
    $("tr-trade").innerHTML = `<div class="tr-sides">${sides.map((n) => `<div class="tr-col" data-uid="${n.uid}">
        <div class="tr-col-head"><span class="lg-who">${mgrCrest(n.uid, "sm")}<span class="tr-col-who"><b>${escapeHtml(name(n.uid))}</b><span class="tr-unit">${/*copy:LG-195*/"Received"}</span></span></span>${totals(n)}</div>
        <ul class="tr-assets">${n.assets.map(assetCard).join("")}${n.faab ? `<li class="tr-asset tr-faab">$${n.faab} FAAB</li>` : ""}</ul></div>`).join("")}</div>`;
    wireImages($("tr-trade"));
    fitNames($("tr-trade"));
  } else {
    renderTree();
  }
}

// -- trees ----------------------------------------------------------------------------------------------

function partners(n) {
  return trade(n.tx).sides.map(node).map((s) => s.uid).filter((u) => u !== n.uid);
}

function renderTree() {
  const t = trade(state.tx);
  const root = sideOf(t, state.treeUid);
  const items = root.tree.length ? root.tree : [{ id: root.id, gen: 0, parents: [] }];
  const inTree = new Set(items.map((i) => i.id));
  const toggle = `<div class="lg-views" role="group" aria-label="${/*copy:LG-196*/"Whose tree"}">${t.sides.map(node).map((n) => `<button type="button" data-tr-tree-uid="${n.uid}" aria-pressed="${n.uid === root.uid}">${escapeHtml(name(n.uid))}</button>`).join("")}</div>`;
  const today = items.flatMap((i) => node(i.id).assets.filter((a) => a.exit?.type === "roster" && !a.unresolved));
  const strip = today.length
    ? `<div class="tr-strip"><span class="tr-unit">${/*copy:LG-197*/"Still on the team today"}</span>${today.map((a) => `<span class="tr-pill">${escapeHtml(a.name)} <span class="${tone(a.war)}">${signed(a.war)}</span></span>`).join("")}</div>`
    : "";
  const seen = [];
  for (const i of items) for (const u of partners(node(i.id))) if (!seen.includes(u)) seen.push(u);
  const legend = `<div class="tr-strip"><span class="tr-unit">${/*copy:LG-198*/"Trade partners"}</span>${seen.map((u) => chip(u, name(u) + (state.colorOf(u) ? "" : ` ${/*copy:LG-199*/"(former)"}`))).join("")}</div>`;
  const note = `<p class="hint">${/*copy:LG-200*/"Everything this Manager got in the trade, and everything it was later traded for, with the WAR each asset gave them while on the team."} ${items.length} ${items.length === 1 ? /*copy:LG-201*/"trade" : /*copy:LG-202*/"trades"}.</p>`;
  $("tr-tree").innerHTML = `<div class="tr-tree-head">${toggle}${totals(root)}</div>${note}${strip}${legend}
    <div class="table-wrap tr-tree-desk" tabindex="0" role="region" aria-label="${/*copy:LG-203*/"Trade tree"}">${desktopTree(items)}</div>
    <div class="tr-tree-phone"><p class="hint">${/*copy:LG-204*/"Tap Traded for on a card to open what it was traded for."}</p>${phoneTree(root.id, inTree, new Map())}</div>
    <p class="hint tr-tree-note">${/*copy:LG-205*/"Each box holds everything that came back in one trade, outlined in that trade partner's colour. Lines take the colour of the Manager an asset was traded to; where two lines run into one box, assets were packaged together and the later trade gets full credit from each."}</p>`;
  wireImages($("tr-tree"));
  fitNames($("tr-tree"));
}

function treeCard(a, i) {
  const [title, l1, l2, v, tip] = assetLines(a, true);
  return `<div class="tr-tcard" data-asset="${i}"${tip ? ` title="${escapeHtml(tip)}"` : ""}><div class="tr-asset-top">${assetHead(a)}<span class="tr-asset-text"><span class="tr-asset-name">${title}</span>
    <span class="tr-line">${escapeHtml(l1)}</span>${l2 ? `<span class="tr-line">${escapeHtml(l2)}</span>` : ""}</span>${v}</div><div class="tr-asset-foot">${exitChip(a)}</div></div>`;
}

/* Generation columns: each box sits beside its deepest parent asset, packed down its column. A line runs
   straight across when its card's middle is level with the box it goes to; otherwise it turns down or up
   in a lane of its own in the gap before that box, so no two lines share a stretch. Several lines into one
   box enter it at different heights. */
function desktopTree(items) {
  const { cw, ch, gap, vg, pad } = TREE;
  const hdrOf = (n) => (partners(n).length > 1 ? TREE.hdr2 : TREE.hdr);
  const colY = {}, boxAt = {}, cardAt = {}, boxH = {};
  for (const it of items) {
    const n = node(it.id);
    const hdr = hdrOf(n);
    const want = it.parents.length ? Math.max(...it.parents.map(([p, ai]) => (cardAt[`${p}:${ai}`] || [0, 0])[1] - hdr)) : 0;
    const x = pad + it.gen * (cw + gap);
    let y = Math.max(want, colY[it.gen] ?? 8);
    boxAt[it.id] = [x, y];
    y += hdr;
    n.assets.forEach((_, ai) => { cardAt[`${it.id}:${ai}`] = [x, y]; y += ch + vg; });
    boxH[it.id] = hdr + n.assets.length * (ch + vg) - vg + pad + 4;
    colY[it.gen] = y + 30;
  }
  // every line: from the middle of the card's right edge to the box's left edge
  const edges = [];
  for (const it of items) {
    const [bx, by] = boxAt[it.id];
    const top = by - 4, bottom = top + boxH[it.id];
    const hdr = hdrOf(node(it.id));
    for (const [p, ai] of it.parents) {
      const [cx, cy] = cardAt[`${p}:${ai}`];
      const sy = cy + ch / 2;
      const e = { x1: cx + cw, y1: sy, x2: bx - pad, gen: it.gen, id: it.id, from: `${p}:${ai}`, c: colour(node(p).assets[ai].exit.to) };
      if (sy >= by + hdr && sy <= bottom - pad) e.y2 = sy;                     // level with the box: straight
      else e.y2 = sy < by + hdr ? by + hdr / 2 : bottom - pad - ch / 2;       // above it: enter at the header; below: at its last card
      e.straight = e.y2 === sy;
      edges.push(e);
    }
  }
  // lines turning into the same box at the same point enter 8 px apart
  const into = {};
  for (const e of edges.filter((e) => !e.straight)) {
    const key = `${e.id}:${e.y2}`;
    const k = (into[key] = (into[key] ?? -1) + 1);
    e.y2 += (e.y2 > boxAt[e.id][1] + ch ? -8 : 8) * k;
  }
  // lanes: the turning lines in each gap, spread across it; lines going down take the left lanes, the
  // lowest-ending first, then lines going up, the highest-ending first (fewer crossings)
  const byGap = {};
  for (const e of edges.filter((e) => !e.straight)) (byGap[e.gen] ||= []).push(e);
  for (const [g, list] of Object.entries(byGap)) {
    const left = pad + (g - 1) * (cw + gap) + cw + pad, width = gap - 2 * pad;
    list.sort((a, b) => {
      const da = a.y2 > a.y1, db = b.y2 > b.y1;
      if (da !== db) return da ? -1 : 1;
      return da ? b.y2 - a.y2 : a.y2 - b.y2;
    });
    list.forEach((e, i) => { e.mid = Math.round(left + ((i + 1) * width) / (list.length + 1)); });
  }
  const parts = [];
  const hseg = (e, x1, x2, y) => parts.push(`<span class="tr-seg" data-line="${e.from}" style="left: ${Math.min(x1, x2)}px; top: ${y - 1}px; width: ${Math.abs(x2 - x1)}px; height: 0; border-top-color: ${e.c}"></span>`);
  for (const e of edges) {
    if (e.straight) { hseg(e, e.x1, e.x2, e.y1); continue; }
    hseg(e, e.x1, e.mid, e.y1);
    parts.push(`<span class="tr-seg v" data-line="${e.from}" style="left: ${e.mid - 1}px; top: ${Math.min(e.y1, e.y2) - 1}px; width: 0; height: ${Math.abs(e.y2 - e.y1) + 2}px; border-left-color: ${e.c}"></span>`);
    hseg(e, e.mid, e.x2, e.y2);
  }
  for (const it of items) {
    const n = node(it.id);
    const [x, y] = boxAt[it.id];
    const others = partners(n);
    const t = trade(n.tx);
    parts.push(`<div class="tr-box${others.length > 1 ? " two" : ""}" data-node="${n.id}" style="left: ${x - pad}px; top: ${y - 4}px; width: ${cw + 2 * pad}px; height: ${boxH[it.id]}px; --mc: ${colour(others[0])}">
      <div class="tr-box-head">${longDate(t.date)} <span class="muted">${/*copy:LG-206*/"with"}</span> ${others.map((u) => chip(u, name(u))).join(" ")}</div></div>`);
    n.assets.forEach((a, ai) => {
      const [cx, cy] = cardAt[`${n.id}:${ai}`];
      parts.push(`<div class="tr-place" style="left: ${cx}px; top: ${cy}px; width: ${cw}px; height: ${ch}px">${treeCard(a, ai)}</div>`);
    });
  }
  const width = Math.max(...items.map((i) => i.gen)) * (cw + gap) + cw + 2 * pad;
  const height = Math.max(...Object.values(colY));
  return `<div class="tr-canvas" style="width: ${width}px; height: ${height}px">${parts.join("")}</div>`;
}

/* The phone tree: each trade's assets, and under a card traded on, a "Traded for N" button that opens
   what came back. A package shown under one branch names that branch everywhere else. */
function phoneTree(id, inTree, shownBy) {
  const n = node(id);
  const t = trade(n.tx);
  const head = `<div class="tr-ph-head">${longDate(t.date)} <span class="muted">${/*copy:LG-207*/"with"}</span> ${partners(n).map((u) => chip(u, name(u))).join(" ")}</div>`;
  const cards = n.assets.map((a, ai) => {
    const next = a.next && inTree.has(a.next) ? a.next : null;
    const [title, l1, l2, v, tip] = assetLines(a, true);
    const top = `<div class="tr-asset-top">${assetHead(a)}<span class="tr-asset-text"><span class="tr-asset-name">${title}</span><span class="tr-line">${escapeHtml(l1)}</span>${l2 ? `<span class="tr-line">${escapeHtml(l2)}</span>` : ""}</span>${v}</div>`;
    if (!next) return `<li class="tr-pcard"${tip ? ` title="${escapeHtml(tip)}"` : ""}>${top}<div class="tr-asset-foot">${exitChip(a)}</div></li>`;
    const key = `${id}:${ai}`;
    const open = state.open.has(key);
    const count = node(next).assets.length;
    const btn = `<button type="button" class="tr-branch" data-tr-branch="${key}" aria-expanded="${open}">${exitChip(a)}<span class="tr-branch-label">${/*copy:LG-208*/"Traded for"} ${count}<span class="tr-arrow" aria-hidden="true">${open ? "▴" : "▾"}</span></span></button>`;
    let inner = "";
    if (open) {
      if (shownBy.has(next)) {
        inner = `<p class="hint">${/*copy:LG-209*/"Packaged with"} ${escapeHtml(shownBy.get(next))} ${/*copy:LG-210*/"into the"} ${longDate(trade(node(next).tx).date)} ${/*copy:LG-211*/"trade. Open"} ${escapeHtml(shownBy.get(next))} ${/*copy:LG-212*/"to see what came back."}</p>`;
      } else {
        shownBy.set(next, a.name || `${a.season} ${ordinal(a.round)}`);
        inner = phoneTree(next, inTree, shownBy);
      }
    } else if (!shownBy.has(next)) {
      shownBy.set(next, a.name || `${a.season} ${ordinal(a.round)}`);
    }
    return `<li class="tr-pcard tr-opens"${tip ? ` title="${escapeHtml(tip)}"` : ""}>${top}${btn}${open ? `<div class="tr-ph-kids" style="--mc: ${colour(a.exit.to)}">${inner}</div>` : ""}</li>`;
  });
  return `${head}<ul class="tr-ph-list">${cards.join("")}</ul>`;
}

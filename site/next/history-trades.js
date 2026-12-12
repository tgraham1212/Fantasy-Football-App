/* History's Trades tab at /next/ (history-page 4.14.9 to 4.14.9.4.1 and 4.14.9.6, boards R8-Trades and
   PH-Trades; docs/next-site.md, docs/trades.md). Pure drawing from trades.json (league-trades 4.13): the
   standout cards, the longest tree, All Trades under its filters and sorts, and Who Has Won the Trades.
   history.js owns state, the address and events; history-trade.js draws one trade.

   ctx (from history.js) adds: T (trades.json), tf { season, mgr, sort, dir, all }, tradeHref(tx, extra),
   listHref(changes). */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml } from "./names.js?v=__BUILD__";
import { TR, ordinal } from "./history-trades-text.js?v=__BUILD__";
import { whoHtml } from "./history-overview.js?v=__BUILD__";
import { helpHtml } from "./help.js?v=__BUILD__";
import { selectHtml, segHtml } from "./list.js?v=__BUILD__";

export const SORTS = ["date", "initial", "chain", "tree"];
export const hasTrees = (T) => !!T.trees;
export const sortsOf = (T) => (hasTrees(T) ? SORTS : ["date", "initial"]);          // redraft: no trees (4.14.9.6)

export const signed = (v, d = 2) => (v == null ? "–" : `${v < 0 ? "−" : "+"}${Math.abs(v).toFixed(d)}`);
export const tone = (v) => (v == null || Math.abs(v) < 0.005 ? "" : v > 0 ? "is-up" : "is-down");
export const whenOf = (t) => TR.when(t.week, t.season);
const uidOf = (sideId) => sideId.split(":")[1];
export const sidesOf = (T, t) => t.sides.map((id) => T.nodes[id]).filter(Boolean);

/* The value a trade is sorted by (4.14.9.3.3): the picked Manager's side, or its highest side. */
export function sortValue(T, t, sort, mgr) {
  if (sort === "date") return t.ts;
  const sides = sidesOf(T, t);
  const mine = mgr ? sides.filter((n) => n.uid === mgr) : [];
  const of = (n) => (sort === "initial" ? n.initial : sort === "chain" ? n.chain : n.tree_size || 1) ?? 0;
  return Math.max(...(mine.length ? mine : sides).map(of));
}

/* The trades All Trades lists under the filters, in order (4.14.9.3.1 to 4.14.9.3.3). */
export function tradeList(T, f) {
  const sort = sortsOf(T).includes(f.sort) ? f.sort : "date";
  const sign = f.dir === "asc" ? 1 : -1;
  return (T.trades || [])
    .filter((t) => (!f.season || String(t.season) === String(f.season)) && (!f.mgr || t.sides.some((id) => uidOf(id) === f.mgr)))
    .map((t) => ({ t, v: sortValue(T, t, sort, f.mgr) }))
    .sort((a, b) => sign * (a.v - b.v) || b.t.ts - a.t.ts)
    .map((x) => x.t);
}

/* An asset's name in a trade row (4.14.9.3.5): a pick reads as its season and round, then the Player. */
export function rowAssetHtml(a) {
  if (a.kind === "player") return nameHtml(a.name, a.pos, "nm tl-asset", a.pid);
  const pick = TR.pickOf(a.season, ordinal(a.round));
  const player = a.drafted ? a.name : a.became ? a.became.name : null;
  return `<span class="tl-asset">${escapeHtml(player ? TR.pickUsed(pick, player) : pick)}</span>`;
}

export function chipHtml(n) {
  const word = { won: TR.won, lost: TR.lost, even: TR.even }[n.result] || TR.even;
  return `<span class="tx-chip is-${escapeHtml(n.result || "even")}">${escapeHtml(word)} ${signed(n.initial)}</span>`;
}

/* The result between a two-sided trade's Managers (4.14.9.3.6, 4.14.9.5.4.1): who won and by how much, over
   a bar that fills from its centre toward the winner in his colour, full at a margin of FULL_MARGIN WAR. */
export const FULL_MARGIN = 8;
export function balanceHtml(sides, ctx) {
  const k = sides.findIndex((n) => n.result === "won");
  const win = k < 0 ? null : sides[k];
  const margin = win ? Math.abs(win.margin ?? 0) : 0;
  const share = Math.min(1, margin / FULL_MARGIN);
  const words = win ? TR.wonBy(ctx.nameOf(win.uid), margin.toFixed(2)) : TR.even;
  const fill = win ? `<i class="tb-fill" style="background:${ctx.colourOf(win.uid)};width:${(share * 50).toFixed(2)}%;${k === 0 ? "right" : "left"}:50%"></i>` : "";
  return `<span class="tb-words">${escapeHtml(words)}</span><span class="tb-bar" aria-hidden="true" data-share="${share.toFixed(3)}" data-to="${win ? escapeHtml(win.uid) : ""}">${fill}<i class="tb-axis"></i></span>`;
}

/* One asset on its own line in an exchange row: a position pill, then the name (4.14.9.3). */
function assetLineHtml(a) {
  const pill = a.kind === "player" ? `<span class="pill pos-${escapeHtml(String(a.pos || "").toLowerCase())}">${escapeHtml(a.pos || "")}</span>` : `<span class="pill pos-pick">${escapeHtml(TR.pick)}</span>`;
  return `<span class="tl-line">${pill}${rowAssetHtml(a)}</span>`;
}

/* A two-sided trade as an exchange: a Manager at each end with what he got, the result between (4.14.9.3.6). */
function pairRowHtml(T, t, ctx, sides, size) {
  const end = (n, k) => {
    const got = n.assets.map(assetLineHtml);
    if (n.faab) got.push(`<span class="tl-line"><span class="pill pos-pick">$</span><span class="tl-asset">${escapeHtml(TR.faab(n.faab))}</span></span>`);
    return `<span class="tl-side is-end is-${k}" data-uid="${escapeHtml(n.uid)}"><span class="tl-endtop">${whoHtml(ctx, n.uid, "tl-who", false)}<strong class="tl-war ${tone(n.initial)}"><span class="visually-hidden">${escapeHtml(TR.sorts.initial)} </span>${signed(n.initial)}</strong></span><span class="tl-got">${got.join("")}</span></span>`;
  };
  return `<li class="tl-row is-pair" data-tx="${escapeHtml(t.tx)}"><a class="tl-link" href="${ctx.tradeHref(t.tx, ctx.tf.mgr ? { side: ctx.tf.mgr } : {})}" data-hx-nav>
    <span class="tl-top"><span class="tl-when">${escapeHtml(whenOf(t))}</span>${size > 1 ? `<span class="tl-tree">${escapeHtml(TR.inTree(size))}</span>` : ""}</span>
    ${end(sides[0], "a")}<span class="tl-mid">${balanceHtml(sides, ctx)}</span>${end(sides[1], "b")}</a></li>`;
}

function rowHtml(T, t, ctx) {
  const sides = sidesOf(T, t);
  const size = Math.max(...sides.map((n) => n.tree_size || 1));
  if (sides.length === 2) return pairRowHtml(T, t, ctx, sides, size);
  const side = (n) => {                                      /* three or more sides stack, each with a chip (4.14.9.3.7) */
    const got = n.assets.map(rowAssetHtml);
    if (n.faab) got.push(`<span class="tl-asset">${escapeHtml(TR.faab(n.faab))}</span>`);
    return `<span class="tl-side" data-uid="${escapeHtml(n.uid)}">${whoHtml(ctx, n.uid, "tl-who", false)}<span class="tl-got">${got.join('<span class="tl-sep">, </span>')}</span>${chipHtml(n)}</span>`;
  };
  return `<li class="tl-row" data-tx="${escapeHtml(t.tx)}"><a class="tl-link" href="${ctx.tradeHref(t.tx, ctx.tf.mgr ? { side: ctx.tf.mgr } : {})}" data-hx-nav>
    <span class="tl-top"><span class="tl-when">${escapeHtml(whenOf(t))}</span>${size > 1 ? `<span class="tl-tree">${escapeHtml(TR.inTree(size))}</span>` : ""}</span>
    ${sides.map(side).join("")}</a></li>`;
}

function filtersHtml(T, ctx) {
  const f = ctx.tf;
  const sorts = sortsOf(T);
  const sort = sorts.includes(f.sort) ? f.sort : "date";
  const dir = f.dir === "asc" ? "asc" : "desc";
  const users = [...new Set((T.rankings || []).map((r) => r.uid))].sort((a, b) => (ctx.isCurrent(b) - ctx.isCurrent(a)) || ctx.nameOf(a).localeCompare(ctx.nameOf(b)));
  const other = dir === "asc" ? "desc" : "asc";
  return `<div class="tl-filters">
    ${selectHtml(TR.season, "tseason", [["", TR.allSeasons], ...(T.seasons || []).map((x) => [x, x])], f.season || "")}
    ${selectHtml(TR.manager, "tmgr", [["", TR.everyone], ...users.map((u) => [u, ctx.nameOf(u)])], f.mgr || "")}
    ${segHtml(TR.sortBy, sorts.map((x) => ["data-tsort", x, TR.sorts[x], x === sort]), "tl-sorts")}
    ${selectHtml(TR.sortBy, "tsort", sorts.map((x) => [x, TR.sorts[x]]), sort, "tl-sortpick")}
    <button type="button" class="tl-dir" data-tdir="${other}" aria-label="${escapeHtml(`${TR.dir[sort][dir]}. ${TR.switchTo(TR.dir[sort][other].toLowerCase())}`)}"><span aria-hidden="true">${dir === "asc" ? "↑" : "↓"}</span> ${escapeHtml(TR.dir[sort][dir])}</button>
  </div>`;
}

function allTradesHtml(T, ctx) {
  const list = tradeList(T, ctx.tf);
  const cap = ctx.tf.all ? list.length : 10;                 /* the phone shows 5 of these 10 (4.14.9.3.4) */
  const rows = list.slice(0, cap).map((t) => rowHtml(T, t, ctx)).join("");
  const more = list.length > 5 && !ctx.tf.all ? `<button type="button" class="rb-showall tl-showall${list.length > 10 ? "" : " is-phone-only"}" data-tall>${escapeHtml(TR.showAll(list.length))}</button>` : "";
  const body = list.length ? `<p class="tl-count">${escapeHtml(TR.count(list.length))}</p><ol class="tl-list${ctx.tf.all ? " is-all" : ""}">${rows}</ol>${more}` : `<p class="rb-empty tl-empty">${escapeHtml(TR.noMatch)}</p>`;
  return `<h2 class="hx-h">${escapeHtml(TR.allTrades)}</h2>${filtersHtml(T, ctx)}${body}`;
}

/* -- Standout Trades (4.14.9.1) ------------------------------------------------------------------------------- */

function standoutHtml(T, ctx) {
  const S = T.superlatives || {};
  const n = ctx.nameOf;
  const cards = [];
  const add = (key, label, value, line, href) => cards.push(`<a class="ts-card" data-sup="${key}" href="${href}" data-hx-nav>
    <span class="ts-k">${escapeHtml(label)}</span><strong class="ts-v">${escapeHtml(value)}</strong><span class="ts-line">${escapeHtml(line)}</span></a>`);
  if (S.lopsided) add("lopsided", TR.lopsided, signed(S.lopsided.gap), TR.over(n(S.lopsided.winner), n(S.lopsided.loser)), ctx.tradeHref(S.lopsided.tx));
  if (S.blockbuster) add("blockbuster", TR.blockbuster, TR.warTotal(S.blockbuster.total.toFixed(2)), TR.and(...S.blockbuster.uids.map(n)), ctx.tradeHref(S.blockbuster.tx));
  if (S.longest_tree) add("longest_tree", TR.longestTree, TR.nTrades(S.longest_tree.size), TR.chainOf(n(S.longest_tree.uid), signed(S.longest_tree.chain)), ctx.tradeHref(S.longest_tree.tx, { view: "tree", side: S.longest_tree.uid }));
  if (S.one_sided) add("one_sided", TR.oneSided, TR.tradesNet(S.one_sided.trades, signed(S.one_sided.net, 1)), TR.aheadOf(n(S.one_sided.ahead), n(S.one_sided.behind)), ctx.tradeHref(S.one_sided.tx));
  if (S.frequent) add("frequent", TR.frequent, TR.nTrades(S.frequent.trades), TR.and(...S.frequent.uids.map(n)), ctx.tradeHref(S.frequent.tx));
  return cards.length ? `<h2 class="hx-h">${escapeHtml(TR.standout)}</h2><div class="ts-grid">${cards.join("")}</div>` : "";
}

/* -- The Longest Tree (4.14.9.2) ------------------------------------------------------------------------------- */

function longestHtml(T, ctx) {
  const S = (T.superlatives || {}).longest_tree;
  const root = S && T.nodes[S.node];
  if (!root || !hasTrees(T)) return "";
  const t = (T.trades || []).find((x) => x.tx === root.tx);
  const partner = (n) => (T.trades.find((x) => x.tx === n.tx) || { sides: [] }).sides.map(uidOf).find((u) => u !== n.uid);
  const gens = [];
  for (const x of root.tree) (gens[x.gen] ||= []).push(T.nodes[x.id]);
  const card = (n, first) => {
    const tr = T.trades.find((x) => x.tx === n.tx) || {};
    return `<a class="lt-card${first ? " is-root" : ""}" href="${ctx.tradeHref(n.tx, { view: "tree", side: n.uid })}" data-hx-nav style="--mc:${ctx.colourOf(root.uid)}">
      <span class="lt-with"><span class="hx-tick" style="background:${ctx.colourOf(partner(n))}"></span><span>${escapeHtml(TR.withName(ctx.nameOf(partner(n))))}</span></span>
      <span class="lt-meta"><span>${escapeHtml(tr.season || "")}</span><strong class="${tone(n.initial)}">${signed(n.initial)}</strong></span></a>`;
  };
  const cols = gens.map((nodes, g) => `<div class="lt-col"><span class="lt-step">${escapeHtml(g === 0 ? TR.theTrade : TR.thenStep(g))}</span>${nodes.map((n) => card(n, g === 0)).join("")}</div>`).join("");
  const line = TR.longestLine(ctx.nameOf(root.uid), TR.whenLower(t.week, t.season), ctx.nameOf(partner(root)), root.tree_size, signed(root.chain));
  return `<div class="hx-top"><h2 class="hx-h">${escapeHtml(TR.longest)}</h2><a class="hx-link lt-open" href="${ctx.tradeHref(root.tx, { view: "tree", side: root.uid })}" data-hx-nav>${escapeHtml(TR.openTree)}</a></div>
    <p class="lt-line">${escapeHtml(line)}</p><div class="lt-cols" style="--steps:${gens.length}">${cols}</div>`;
}

/* -- Who Has Won the Trades (4.14.9.4, 4.14.9.4.1, 4.14.9.7, 4.14.9.8.1) ------------------------------------------ */

function barHtml(v, max) {
  if (v == null) return "";
  const half = max ? Math.min(Math.abs(v) / max, 1) * 50 : 0;
  return `<span class="hx-track tw-track"><span class="hx-axis"></span><span class="hx-fill ${v >= 0 ? "is-up" : "is-down"}" style="left:${v >= 0 ? 50 : 50 - half}%;width:${half}%"></span></span>`;
}

function whoWonHtml(T, ctx) {
  const rows = T.rankings || [];
  if (!rows.length) return "";
  const trees = hasTrees(T);
  const maxI = Math.max(...rows.map((r) => Math.abs(r.net_initial || 0)));
  const maxC = Math.max(...rows.map((r) => Math.abs(r.net_chain || 0)));
  const body = rows.map((r) => `<tr class="tw-row${ctx.isCurrent(r.uid) ? "" : " is-former"}" data-uid="${escapeHtml(r.uid)}">
      <th scope="row" class="tw-mgr"><button type="button" class="tw-pick" data-tmgr-row="${escapeHtml(r.uid)}" aria-label="${escapeHtml(TR.tradesOf(ctx.nameOf(r.uid)))}">${whoHtml(ctx, r.uid, "", false)}</button></th>
      <td class="tw-n">${r.trades}</td><td class="tw-rec">${r.won}–${r.lost}–${r.even}</td>
      <td class="tw-bar">${barHtml(r.net_initial, maxI)}</td><td class="tw-v ${tone(r.net_initial)}" data-col="initial">${signed(r.net_initial, 1)}</td>
      ${trees ? `<td class="tw-bar">${barHtml(r.net_chain, maxC)}</td><td class="tw-v ${tone(r.net_chain)}" data-col="chain">${signed(r.net_chain, 1)}</td>` : ""}</tr>`).join("");
  return `<div class="hx-top"><h2 class="hx-h">${escapeHtml(TR.whoWon)}</h2><a class="hx-link tx-scored" href="${ctx.scoredHref}">${escapeHtml(TR.scoredLink)}</a></div>
    <table class="hs-table tw-table${trees ? "" : " no-chain"}"><thead><tr>
      <th scope="col" class="tw-mgr"><span class="visually-hidden">${escapeHtml(TR.colManager)}</span></th><th scope="col" class="tw-n">${escapeHtml(TR.colTrades)}</th><th scope="col" class="tw-rec">${escapeHtml(TR.colRecord)}</th>
      <th scope="col" colspan="2" class="tw-hv">${helpHtml("tx-tip-initial", TR.colInitial, TR.colInitialShort, TR.helpInitial)}</th>
      ${trees ? `<th scope="col" colspan="2" class="tw-hv">${helpHtml("tx-tip-chain", TR.colChain, TR.colChainShort, TR.helpChain)}</th>` : ""}
    </tr></thead><tbody>${body}</tbody></table>`;
}

/* The tab's sections, by slot id (4.14.9); a league with no trades shows one line (4.14.9.6.1). */
export function tradesTabHtml(ctx) {
  const T = ctx.T;
  if (!T || !(T.trades || []).length) return { empty: `<p class="rb-empty tx-none">${escapeHtml(TR.noTrades)}</p>` };
  return { standout: standoutHtml(T, ctx), longest: longestHtml(T, ctx), all: allTradesHtml(T, ctx), won: whoWonHtml(T, ctx) };
}

/* The club page's Trades tab (manager-club-page 4.16.10 to 4.16.10.6 and 4.16.12; board R16-ManagerTabs,
   sections 1, 5 and 6).

   One Manager's part of the trades file (league-trades 4.13): the tiles with the ranks the build wrote
   (`rankings`, 4.13.7.1), the Managers traded with (`partners`, 4.13.10), the three best and worst trades by
   margin, and every trade, newest first, under a Season and a With picker. Each trade row is a link to that
   trade's page on History, where the tree lives (4.16.10.4); the result mark carries the margin as its hover
   and spoken text (4.16.10.4.2). Nothing is calculated here: this file picks the Manager's rows, orders and
   filters them, and formats.

   ctx: see managers.js (me, trades, tf { season, with, all }, phone, colourOf, nameOf, clubHref, tradeHref). */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { managerHtml } from "./names.js?v=__BUILD__";
import { selectHtml, showMoreHtml } from "./list.js?v=__BUILD__";
import { rankChip } from "./managers-players.js?v=__BUILD__";
import { T, DASH } from "./managers-text.js?v=__BUILD__";

export const BEST = 3;                   /* trades on each of Best Trades and Worst Trades (4.16.10.3) */
export const PHONE_TRADES = 10;          /* trades the phone list shows before "Show all" (4.16.10.6) */
const f2 = (n) => Math.abs(n).toFixed(2);
export const signed = (v, d = 2) => { const t = Math.abs(v).toFixed(d); return Number(t) === 0 ? t : `${v < 0 ? "−" : "+"}${t}`; };
const tone = (v) => (v == null || Math.abs(v) < 0.005 ? "" : v > 0 ? "is-up" : "is-down");
const head = (title, extra = "") => `<div class="px-top"><h2 class="mg-h">${title}</h2>${extra}</div>`;

/* A tile: a label, a figure and a line or rank chip under it. Shared with the Drafts tab. */
export function tileHtml(key, label, value, sub = "", cls = "") {
  return `<div class="mx-tile" data-tile="${key}"><dt class="mx-k">${escapeHtml(label)}</dt><dd class="mx-v ${cls}" data-tv>${escapeHtml(value)}</dd><dd class="mx-sub" data-tsub>${sub}</dd></div>`;
}

/* A bar from the centre: right in the better colour above zero, left in the worse colour below (the WAR by Position bars). */
export function divergeHtml(v, top) {
  const w = v == null || !top ? 0 : Math.min(Math.abs(v) / top, 1) * 100;
  const fill = Math.abs(v || 0) < 0.005 ? "" : `<i style="width:${w.toFixed(1)}%"></i>`;
  return `<span class="mb-div" aria-hidden="true"><span class="mb-neg">${v < 0 ? fill : ""}</span><span class="mb-pos">${v > 0 ? fill : ""}</span></span>`;
}

/* The Manager's sides, newest first: { t (the trade), n (the Manager's side), others (the other sides) }. */
export function sidesOf(ctx) {
  const X = ctx.trades || {};
  const uid = String(ctx.me.user_id);
  const out = [];
  for (const t of X.trades || []) {
    const nodes = t.sides.map((id) => X.nodes[id]).filter(Boolean);
    for (const n of nodes) if (String(n.uid) === uid) out.push({ t, n, others: nodes.filter((o) => o !== n) });
  }
  return out;
}

/* An asset as text (4.16.10.4): a Player's name; a pick as its season and slot, or its round until it is used,
   with the Player drafted with it. */
export function assetText(a) {
  if (a.kind === "player") return a.name;
  const slot = a.drafted ? a.slot : (a.became || {}).slot;
  const pick = slot ? T.pickSlot(a.season, slot) : T.pickRound(a.season, a.round);
  const player = a.drafted ? a.name : (a.became || {}).name;
  return player ? T.pickBecame(pick, player) : pick;
}

function gotText(n) {
  const parts = (n.assets || []).map(assetText);
  if (n.faab) parts.push(T.faab(n.faab));
  return parts.length ? parts.join(", ") : T.nothing;
}

const whenText = (t) => T.tradeWhen(t.week, t.season);
const withText = (ctx, others) => T.and(others.map((o) => ctx.nameOf(o.uid)));

/* The result as a mark; its hover and spoken text give the margin (4.16.10.4.2). */
export function resultText(n) {
  if (n.result === "even") return Math.abs(n.margin) < 0.005 ? T.evenLevel : T.evenBy(n.margin > 0 ? T.ahead : T.behind, f2(n.margin));
  return T.resBy(T.res[n.result], f2(n.margin));
}

function resultHtml(n) {
  const said = resultText(n);
  return `<span class="mx-res is-${escapeHtml(n.result)}" data-result="${escapeHtml(n.result)}" title="${escapeHtml(said)}"><span aria-hidden="true">${escapeHtml(T.res[n.result] || T.res.even)}</span><span class="visually-hidden">${escapeHtml(said)}</span></span>`;
}

/* -- the tiles (4.16.10.1, 4.16.10.5) ------------------------------------------------------------------------- */

function tilesHtml(ctx, row) {
  const X = ctx.trades || {};
  const chain = Boolean(X.trees);
  const chip = (rank) => (rank == null ? "" : rankChip(rank, row.of, false, T.rankOf(rank, row.of)));
  const tiles = !row ? [
    tileHtml("trades", T.tt.trades, "0"), tileHtml("record", T.tt.record, DASH), tileHtml("initial", T.tt.initial, DASH, `<span class="mx-note">${escapeHtml(T.noTradesShort)}</span>`),
    chain ? tileHtml("chain", T.tt.chain, DASH) : "",
  ] : [
    tileHtml("trades", T.tt.trades, String(row.trades), `<span class="mx-note">${escapeHtml(T.mostTrades(row.rank_trades))}</span>`),
    tileHtml("record", T.tt.record, `${row.won}–${row.lost}–${row.even}`, `<span class="mx-note">${escapeHtml(T.evenNote(X.even_margin))}</span>`),
    tileHtml("initial", T.tt.initial, signed(row.net_initial, 1), chip(row.rank_initial), tone(row.net_initial)),
    chain && row.net_chain != null ? tileHtml("chain", T.tt.chain, signed(row.net_chain, 1), chip(row.rank_chain), tone(row.net_chain)) : "",
  ];
  return `<dl class="mx-tiles" data-card="ttiles" style="--tiles:${tiles.filter(Boolean).length}">${tiles.join("")}</dl>`;
}

/* -- Trade Partners (4.16.10.2) --------------------------------------------------------------------------------- */

function partnersHtml(ctx) {
  const rows = ((ctx.trades || {}).partners || {})[String(ctx.me.user_id)] || [];
  const top = Math.max(...rows.map((r) => Math.abs(r.net)), 0);
  const body = rows.map((r) => `<tr class="mx-prow" data-partner="${escapeHtml(r.uid)}">
      <th scope="row" class="mx-pwho" data-pwho><span class="mh-who"><span class="px-tick" style="background:${ctx.colourOf(r.uid)}" aria-hidden="true"></span>${managerHtml(ctx.nameOf(r.uid), r.uid, "mh-name")}</span></th>
      <td class="mx-pn" data-pn>${r.trades}</td><td class="mx-prec" data-prec>${r.won}–${r.lost}–${r.even}</td><td class="mx-pbar"><span class="mx-pnetc">${divergeHtml(r.net, top)}<strong class="mx-pnet ${tone(r.net)}" data-pnet>${signed(r.net, 2)}</strong></span></td></tr>`).join("");
  return `<section class="mg-card mx-partners" data-card="partners">${head(escapeHtml(T.partners))}
      <table class="mx-ptable"><thead><tr><th scope="col" class="mx-pwho">${escapeHtml(T.pc.manager)}</th><th scope="col" class="mx-pn">${escapeHtml(T.pc.trades)}</th><th scope="col" class="mx-prec">${escapeHtml(T.pc.record)}</th>
        <th scope="col" class="mx-pbar">${escapeHtml(T.pc.net)}</th></tr></thead><tbody>${body}</tbody></table></section>`;
}

/* -- Best Trades and Worst Trades (4.16.10.3) ------------------------------------------------------------------ */

function topRowHtml(ctx, x) {
  return `<li class="mx-topli"><a class="mx-top" href="${escapeHtml(ctx.tradeHref(x.t.tx))}" data-tx="${escapeHtml(x.t.tx)}">
      <span class="mx-topwhat"><span class="mx-got"><span class="mx-lab">${escapeHtml(T.got)}</span> ${escapeHtml(gotText(x.n))}</span><span class="mx-topwhen">${escapeHtml(T.tradeWith(whenText(x.t), withText(ctx, x.others)))}</span></span>
      <strong class="mx-margin ${tone(x.n.margin)}" data-margin>${signed(x.n.margin, 2)}</strong></a></li>`;
}

function extremesHtml(ctx, mine) {
  const by = [...mine].sort((a, b) => b.n.margin - a.n.margin || b.t.ts - a.t.ts);
  const best = by.slice(0, BEST);
  const worst = by.filter((x) => x.n.margin < 0).reverse().slice(0, BEST);
  return `<section class="mg-card mx-best" data-card="best-trades">${head(escapeHtml(T.bestTrades), `<span class="mg-note">${escapeHtml(T.bestTradesNote)}</span>`)}<ol class="mx-tops">${best.map((x) => topRowHtml(ctx, x)).join("")}</ol></section>
    <section class="mg-card mx-worst" data-card="worst-trades">${head(escapeHtml(T.worstTrades))}${worst.length ? `<ol class="mx-tops">${worst.map((x) => topRowHtml(ctx, x)).join("")}</ol>` : `<p class="mx-none">${escapeHtml(T.worstNone)}</p>`}</section>`;
}

/* -- Every Trade (4.16.10.4, 4.16.10.4.1, 4.16.10.6) -------------------------------------------------------------- */

export function tradeList(mine, f) {
  return mine.filter((x) => (!f.season || String(x.t.season) === String(f.season)) && (!f.with || x.others.some((o) => String(o.uid) === String(f.with))));
}

function rowHtml(ctx, x, chain) {
  const { t, n, others } = x;
  const who = others.map((o) => `<span class="mh-who"><span class="px-tick" style="background:${ctx.colourOf(o.uid)}" aria-hidden="true"></span><span class="mh-name">${escapeHtml(ctx.nameOf(o.uid))}</span></span>`).join("");
  const size = n.tree_size || 1;
  const fig = (key, label, v) => `<span class="mx-fig mx-${key}"><span class="mx-lab mx-figk">${escapeHtml(label)}</span> <strong class="${tone(v)}" data-t${key}>${signed(v, 2)}</strong></span>`;
  return `<li class="mx-li"><a class="mx-row${chain ? "" : " no-chain"}" href="${escapeHtml(ctx.tradeHref(t.tx))}" data-tx="${escapeHtml(t.tx)}">
      <span class="mx-when">${escapeHtml(whenText(t))}</span><span class="mx-with"><span class="mx-lab mx-withk">${escapeHtml(T.tc.with)}</span>${who}</span>
      <span class="mx-deal"><span class="mx-got"><span class="mx-lab">${escapeHtml(T.got)}</span> ${escapeHtml(gotText(n))}</span><span class="mx-gave"><span class="mx-lab">${escapeHtml(T.gave)}</span> ${escapeHtml(others.map(gotText).join("; "))}</span></span>
      ${fig("init", T.tc.initial, n.initial)}${chain ? fig("chain", T.tc.chain, n.chain) : ""}<span class="mx-resc">${resultHtml(n)}</span>
      ${chain ? `<span class="mx-tree" data-ttree>${escapeHtml(T.treeOf(size))}</span>` : ""}</a></li>`;
}

function everyHtml(ctx, mine) {
  const f = ctx.tf;
  const chain = Boolean((ctx.trades || {}).trees);
  const seasons = [...new Set(mine.map((x) => String(x.t.season)))].sort().reverse();
  const partners = (((ctx.trades || {}).partners || {})[String(ctx.me.user_id)] || []).map((r) => [r.uid, ctx.nameOf(r.uid)]);
  const list = tradeList(mine, f);
  const shown = ctx.phone && !f.all ? list.slice(0, PHONE_TRADES) : list;
  const all = seasons.length ? T.tradeCount(mine.length, seasons[seasons.length - 1], seasons[0]) : "";
  const count = `<p class="mx-count" aria-live="polite" data-tcount="${list.length}">${escapeHtml(list.length === mine.length ? all : T.tradeShown(list.length))}</p>`;
  const pickers = `<div class="ps-filters mx-filters">${selectHtml(T.tSeason, "tseason", [["", T.tAll], ...seasons.map((s) => [s, s])], f.season)}${selectHtml(T.tWith, "twith", [["", T.tEveryone], ...partners], f.with)}</div>`;
  const cols = `<div class="mx-head${chain ? "" : " no-chain"}" aria-hidden="true"><span>${escapeHtml(T.tc.when)}</span><span>${escapeHtml(T.tc.with)}</span><span>${escapeHtml(T.tc.trade)}</span><span class="mx-r">${escapeHtml(T.tc.initial)}</span>
      ${chain ? `<span class="mx-r">${escapeHtml(T.tc.chain)}</span>` : ""}<span>${escapeHtml(T.tc.result)}</span>${chain ? `<span class="mx-r">${escapeHtml(T.tc.tree)}</span>` : ""}</div>`;
  const body = list.length ? `${cols}<ol class="mx-list">${shown.map((x) => rowHtml(ctx, x, chain)).join("")}</ol>${list.length > shown.length ? showMoreHtml(T.showAll(list.length), "data-tall", "mx-more") : ""}
      <p class="mg-note mx-foot">${escapeHtml(chain ? T.tradesFoot : T.tradesFootPlain)}</p>` : `<p class="rb-empty mx-none">${escapeHtml(T.noTradeMatch)}</p>`;
  return `<section class="mg-card mx-every" data-card="trades">${head(escapeHtml(T.everyTrade), pickers)}${count}${body}</section>`;
}

export function tradesHtml(ctx) {
  const X = ctx.trades || {};
  const row = (X.rankings || []).find((r) => String(r.uid) === String(ctx.me.user_id)) || null;
  const mine = sidesOf(ctx);
  if (!row || !mine.length) return `${tilesHtml(ctx, null)}<section class="mg-card mx-nonecard" data-card="notrades"><p class="mx-noline">${escapeHtml(T.noTrades(ctx.me.name))}</p></section>`;
  return `${tilesHtml(ctx, row)}${partnersHtml(ctx)}<div class="mx-side">${extremesHtml(ctx, mine)}</div>${everyHtml(ctx, mine)}`;
}

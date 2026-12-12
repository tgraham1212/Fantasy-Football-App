/* One trade on History at /next/ (history-page 4.14.9.5 to 4.14.9.5.4, boards R8-TradeTree and PH-Trades
   option T2; docs/next-site.md, docs/trades.md). Pure drawing from trades.json: the trade's header, the
   Trade view (each side's assets), and one side's tree, drawn twice: as cards in columns joined by lines
   at 700 px and wider, and as branches that open under their asset on a phone. CSS shows one of the two.

   ctx (from history.js) adds: T, tx, view ("trade" | "tree"), side (a Manager's ID), branches (a Set of the
   open phone branches, "<side id>:<asset index>"), listHref(), tradeHref(tx, extra), scoredHref. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml } from "./names.js?v=__BUILD__";
import { TR, ordinal } from "./history-trades-text.js?v=__BUILD__";
import { whoHtml } from "./history-overview.js?v=__BUILD__";
import { signed, tone, chipHtml, hasTrees, sidesOf, balanceHtml } from "./history-trades.js?v=__BUILD__";

/* The desktop tree's fixed sizes (board R8-TradeTree), so a line's ends come from the data alone. */
export const TREE = { cw: 300, gap: 100, head: 52, row: 48, vgap: 28, top: 8, lane: 14 };

const posClass = (pos) => `pos-${String(pos || "").toLowerCase()}`;
const tradeOf = (T, tx) => (T.trades || []).find((t) => t.tx === tx);
const partnersOf = (T, n) => (tradeOf(T, n.tx) || { sides: [] }).sides.filter((id) => id !== n.id).map((id) => id.split(":")[1]);
const whenOf = (T, n) => { const t = tradeOf(T, n.tx) || {}; return TR.when(t.week, t.season); };
const whenLower = (T, n) => { const t = tradeOf(T, n.tx) || {}; return TR.whenLower(t.week, t.season); };

/* What one asset shows everywhere on the trade page (4.14.9.5.1, 4.14.9.5.2; design.md, decision 8). */
export function assetParts(a, short = false) {
  if (a.kind === "player") return { pill: a.pos, name: a.name, pos: a.pos, sub: a.seasons || (short ? TR.neverPlayedShort : TR.neverPlayed), war: a.war, exit: (a.exit || {}).type || "gone" };
  const pick = TR.pickOf(a.season, ordinal(a.round));
  if (a.drafted) return { pill: TR.pick, name: a.name, pos: a.pos, sub: TR.pickSlot(pick, a.slot), war: a.war, exit: (a.exit || {}).type || "gone" };
  if (a.unresolved) {
    const third = a.group ? TR.basisThird(a.group.split("-")[1], ordinal(a.round)) : "";
    const basis = a.basis === "forecast" ? TR.basisForecast(third) : a.basis === "slot" ? third : TR.basisRound;
    return { pill: TR.pick, name: pick, sub: basis, war: a.value, unit: TR.pickValue, exit: "open" };
  }
  if (a.became) return { pill: TR.pick, name: a.became.name, pos: a.became.pos, sub: short ? pick : TR.pickTradedOn(pick), war: null, exit: (a.exit || {}).type || "traded" };
  return { pill: TR.pick, name: pick, sub: short ? "" : (a.exit || {}).type === "traded" ? TR.pickTradedOn(pick) : TR.pickNotUsed, war: null, exit: (a.exit || {}).type || "gone" };
}

function assetRowHtml(a, short = false) {
  const p = assetParts(a, short);
  const name = p.pos ? nameHtml(p.name, p.pos, "nm ta-name", a.pid) : `<span class="ta-name">${escapeHtml(p.name)}</span>`;
  return `<span class="pill ${p.pill === TR.pick ? "pos-pick" : posClass(p.pill)}">${escapeHtml(p.pill || "")}</span>
    <span class="ta-txt">${name}<span class="ta-sub">${escapeHtml(p.sub)}${p.unit && !short ? ` · ${escapeHtml(p.unit)}` : ""}</span></span>
    <span class="ta-exit is-${p.exit}">${escapeHtml(TR.exit[p.exit] || TR.exit.gone)}</span><strong class="ta-war ${tone(p.war)}">${signed(p.war)}</strong>`;
}

/* -- header (4.14.9.5, 4.14.9.5.4) ------------------------------------------------------------------------------ */

/* Two sides read as a scoreboard: each Manager at his end with his Initial WAR as the largest number and
   Full Chain WAR beneath, the result and its balance bar between (4.14.9.5.4, 4.14.9.5.4.1). Three or more
   sides keep a chip each (4.14.9.5.4.2). */
function headerHtml(T, t, ctx) {
  const trees = hasTrees(T);
  const nodes = sidesOf(T, t);
  const end = (n, k) => `<div class="tp-side is-end is-${k}" data-uid="${escapeHtml(n.uid)}">${whoHtml(ctx, n.uid, "tp-who", false)}
      <strong class="tp-war ${tone(n.initial)}">${signed(n.initial)}</strong><span class="tp-lab">${escapeHtml(TR.sorts.initial)}</span>
      ${trees && n.chain != null ? `<span class="tp-chain"><b class="${tone(n.chain)}">${signed(n.chain)}</b> ${escapeHtml(TR.sorts.chain)}</span>` : ""}</div>`;
  const chips = (n) => `<div class="tp-side" data-uid="${escapeHtml(n.uid)}">${whoHtml(ctx, n.uid, "tp-who", false)}
      <span class="tp-chips">${chipHtml(n)}${trees && n.chain != null ? `<span class="tx-chip is-chain ${tone(n.chain)}">${escapeHtml(TR.fullChain(signed(n.chain)))}</span>` : ""}</span></div>`;
  const board = nodes.length === 2
    ? `<div class="tp-board">${end(nodes[0], "a")}<div class="tp-mid">${balanceHtml(nodes, ctx)}</div>${end(nodes[1], "b")}</div>`
    : `<div class="tp-sides">${nodes.map(chips).join("")}</div>`;
  const views = trees ? `<div class="rb-seg tp-views" role="group" aria-label="${escapeHtml(TR.viewLabel)}">${[["trade", TR.viewTrade], ["tree", TR.viewTree]].map(([v, text]) =>
    `<button type="button" data-tview="${v}" aria-pressed="${ctx.view === v}">${escapeHtml(text)}</button>`).join("")}</div>` : "";
  return `<a class="hx-link tp-back" href="${ctx.listHref()}" data-hx-nav><span aria-hidden="true">‹</span> ${escapeHtml(TR.back)}</a>
    <div class="tp-head"><h2 class="tp-when" id="tp-title" tabindex="-1">${escapeHtml(TR.when(t.week, t.season))}</h2>
      <a class="hx-link tx-scored" href="${ctx.scoredHref}">${escapeHtml(TR.scoredLink)}</a></div>${board}${views ? `<div class="tp-switch">${views}</div>` : ""}`;
}

/* -- Trade view (4.14.9.5.1) ------------------------------------------------------------------------------------ */

/* How strongly a season's WAR is shaded: three steps of blue or red, as on the Season page's table. */
const heat = (v) => (v == null ? "is-none" : Math.abs(v) < 0.005 ? "is-flat" : `${v > 0 ? "is-up" : "is-down"} heat-${Math.abs(v) >= 1.5 ? 3 : Math.abs(v) >= 0.5 ? 2 : 1}`);

function seasonCellsHtml(a, seasons) {
  return `<span class="ta-seasons">${seasons.map((y) => {
    const r = (a.by_season || {})[y];
    return `<span class="ta-season ${heat(r ? r.war : null)}" data-season="${escapeHtml(y)}"><span class="ta-y">${escapeHtml(y)}</span><strong>${r ? signed(r.war) : ""}</strong></span>`;
  }).join("")}</span>`;
}

/* Every side in one table: a heading row per side, then its assets, each one row of the same height, with
   one column per season from the trade to now shared by all sides (4.14.9.5.1). */
function tradeViewHtml(T, t, ctx) {
  const all = (T.seasons || []).map(String).sort();
  const seasons = all.filter((y) => y >= String(t.season));
  const blank = { by_season: {} };
  const head = `<div class="tv-cols" aria-hidden="true"><span></span><span></span><span></span><span class="tv-colwar">${escapeHtml(TR.colWar)}</span><span class="ta-seasons">${seasons.map((y) => `<span class="tv-coly">${escapeHtml(y)}</span>`).join("")}</span></div>`;
  return `<div class="hx-sec tv-table" style="--seasons:${seasons.length}">${head}${sidesOf(T, t).map((n) => `<section class="tv-side" data-uid="${escapeHtml(n.uid)}">
      <h3 class="tv-h">${whoHtml(ctx, n.uid, "", false)} <span class="tv-got">${escapeHtml(TR.got)}</span>${chipHtml(n)}</h3>
      <ul class="tv-list">${n.assets.map((a) => `<li class="ta-card ta-row">${assetRowHtml(a)}${seasonCellsHtml(a, seasons)}</li>`).join("")}
      ${n.faab ? `<li class="ta-card ta-row"><span class="pill pos-pick">$</span><span class="ta-txt"><span class="ta-name">${escapeHtml(TR.faab(n.faab))}</span></span><strong class="ta-war"></strong><span></span>${seasonCellsHtml(blank, seasons)}</li>` : ""}</ul></section>`).join("")}</div>`;
}

/* -- one trade's card, shared by both trees --------------------------------------------------------------------- */

const isOpen = (n) => n.assets.some((a) => a.unresolved || a.pending);

function nodeHeadHtml(T, n, ctx, root) {
  const partners = partnersOf(T, n).map((u) => ctx.nameOf(u)).join(" & ");
  const chain = root && n.chain != null ? `, ${escapeHtml(TR.chain)} <b class="${tone(n.chain)}">${signed(n.chain)}</b>` : "";
  return `<span class="tn-head"><strong class="tn-title">${escapeHtml(`${whenOf(T, n)}, ${TR.withName(partners)}`)}</strong>
    <span class="tn-totals">${escapeHtml(TR.initial)} <b class="${tone(n.initial)}">${signed(n.initial)}</b>${chain}${isOpen(n) ? `, ${escapeHtml(TR.stillOpen)}` : ""}</span></span>`;
}

/* A desktop card's head: who the trade was with and when, and its Initial WAR as the card's largest number
   (4.14.9.5.3.8). The first card adds its Full Chain WAR to the date line. */
function deskHeadHtml(T, n, ctx, root) {
  const partners = partnersOf(T, n).map((u) => ctx.nameOf(u)).join(" & ");
  const chain = root && n.chain != null ? `, ${escapeHtml(TR.chain)} <b class="${tone(n.chain)}">${signed(n.chain)}</b>` : "";
  return `<span class="tn-head is-desk"><span class="tn-headtxt"><strong class="tn-title">${escapeHtml(TR.withName(partners))}</strong>
    <span class="tn-totals">${escapeHtml(whenOf(T, n))}${chain}${isOpen(n) ? `, ${escapeHtml(TR.stillOpen)}` : ""}</span></span>
    <strong class="tn-war ${tone(n.initial)}"><span class="visually-hidden">${escapeHtml(TR.initial)} </span>${signed(n.initial)}</strong></span>`;
}

/* -- desktop tree (4.14.9.5.3.1, 4.14.9.5.3.2; design.md, decision 6) ------------------------------------------- */

/* Where each card and line goes. A card sits level with the first asset that leads to it, packed down its
   column. A line leaves its asset row's right edge and enters the card's left edge: straight across when the
   row is level with a card in the next column, otherwise turning in a lane of the gap that no other line in
   that gap uses. A line to a card more than one column on drops to a level of its own below the cards, so it
   never runs behind the columns between. Lines into one card enter at least 10 px apart. */
export const treeOf = (root) => (root.tree && root.tree.length ? root.tree : [{ gen: 0, id: root.id, parents: [] }]);

export function treeLayout(T, root) {
  const { cw, gap, head, row, vgap, top, lane } = TREE;
  const tree = treeOf(root);
  const colY = {}, box = {}, rowY = {};
  for (const it of tree) {
    const n = T.nodes[it.id];
    if (!n) continue;
    const want = it.parents.length ? Math.min(...it.parents.map(([p, ai]) => (rowY[`${p}:${ai}`] ?? top) - head)) : top;
    const x = it.gen * (cw + gap);
    const y = Math.max(want, colY[it.gen] ?? top);
    const h = head + n.assets.length * row;
    box[it.id] = { x, y, h, gen: it.gen };
    n.assets.forEach((_, ai) => { rowY[`${it.id}:${ai}`] = y + head + ai * row; });
    colY[it.gen] = y + h + vgap;
  }
  const bottom = Math.max(...Object.values(colY)) - vgap;
  const edges = [];
  for (const it of tree) {
    const b = box[it.id];
    if (!b) continue;
    for (const [p, ai] of it.parents) {
      if (!box[p]) continue;
      const y1 = rowY[`${p}:${ai}`] + row / 2;
      const far = it.gen - box[p].gen > 1;
      const inside = !far && y1 >= b.y + 10 && y1 <= b.y + b.h - 10;
      const y2 = inside ? y1 : far || y1 > b.y ? b.y + b.h - row / 2 : b.y + head / 2;
      edges.push({ from: `${p}:${ai}`, to: it.id, gen: it.gen, from_gen: box[p].gen, x1: box[p].x + cw, y1, x2: b.x, y2, straight: inside, far });
    }
  }
  const taken = {};
  for (const e of edges.filter((x) => x.straight)) (taken[e.to] ||= []).push(e.y2);
  for (const e of edges.filter((x) => !x.straight)) {
    const used = (taken[e.to] ||= []);
    const step = e.y2 > box[e.to].y + head ? -10 : 10;
    while (used.some((y) => Math.abs(y - e.y2) < 10)) e.y2 += step;
    used.push(e.y2);
  }
  edges.filter((e) => e.far).forEach((e, k) => { e.yc = bottom + 16 + 12 * k; });
  /* every upright stretch asks for a lane in its gap; the gap before column g is numbered g */
  const byGap = {};
  for (const e of edges.filter((x) => !x.straight)) {
    if (e.far) {
      (byGap[e.from_gen + 1] ||= []).push({ e, key: "mid", ya: e.y1, yb: e.yc });
      (byGap[e.gen] ||= []).push({ e, key: "mid2", ya: e.yc, yb: e.y2 });
    } else (byGap[e.gen] ||= []).push({ e, key: "mid", ya: e.y1, yb: e.y2 });
  }
  for (const [g, list] of Object.entries(byGap)) {
    list.sort((a, b) => {
      const da = a.yb > a.ya, db = b.yb > b.ya;
      if (da !== db) return da ? -1 : 1;
      return da ? b.yb - a.yb : a.yb - b.yb;
    });
    const left = (g - 1) * (cw + gap) + cw + lane;
    const width = gap - 2 * lane;
    list.forEach((v, i) => { v.e[v.key] = Math.round(left + ((i + 1) * width) / (list.length + 1)); });
  }
  for (const e of edges) {
    e.d = e.straight ? `M${e.x1} ${e.y1}H${e.x2}` : e.far ? `M${e.x1} ${e.y1}H${e.mid}V${e.yc}H${e.mid2}V${e.y2}H${e.x2}` : `M${e.x1} ${e.y1}H${e.mid}V${e.y2}H${e.x2}`;
  }
  const gens = Math.max(...Object.values(box).map((b) => b.gen));
  const far = edges.filter((e) => e.far).length;
  return { box, edges, width: gens * (cw + gap) + cw, height: bottom + (far ? 16 + 12 * far : 0) + top };
}

function desktopTreeHtml(T, root, ctx) {
  const L = treeLayout(T, root);
  const lines = L.edges.map((e) => `<path data-line="${escapeHtml(e.from)}" data-to="${escapeHtml(e.to)}" d="${e.d}"/>`).join("");
  let run = 0;                                               /* Initial WAR of this column and every one before it (4.14.9.5.3.9) */
  const steps = [...new Set(Object.values(L.box).map((b) => b.gen))].sort((a, b) => a - b).map((g) => {
    run += treeOf(root).filter((it) => it.gen === g && L.box[it.id]).reduce((sum, it) => sum + (T.nodes[it.id].initial || 0), 0);
    return `<span class="tt-step" data-step="${g}" style="left:${g * (TREE.cw + TREE.gap)}px;width:${TREE.cw}px"><span>${escapeHtml(g === 0 ? TR.theTrade : TR.thenTradedOn)}</span>
      <span class="tt-run">${escapeHtml(TR.runningTotal)} <b class="${tone(run)}">${signed(run)}</b></span></span>`;
  }).join("");
  const cards = treeOf(root).filter((it) => L.box[it.id]).map((it) => {
    const n = T.nodes[it.id];
    const b = L.box[it.id];
    const first = it.id === root.id;
    return `<div class="tn-card${first ? " is-root" : ""}" data-node="${escapeHtml(n.id)}" style="left:${b.x}px;top:${b.y}px;width:${TREE.cw}px;height:${b.h}px;--mc:${ctx.colourOf(root.uid)};--pc:${ctx.colourOf(partnersOf(T, n)[0])}">
      ${first ? deskHeadHtml(T, n, ctx, true) : `<a class="tn-open" href="${ctx.tradeHref(n.tx, { view: "tree", side: n.uid })}" data-hx-nav>${deskHeadHtml(T, n, ctx, false)}</a>`}
      ${n.assets.map((a, ai) => `<span class="tn-row" data-asset="${ai}">${assetRowHtml(a, true)}</span>`).join("")}</div>`;
  }).join("");
  return `<div class="tt-desk" tabindex="0" role="group" aria-label="${escapeHtml(TR.treeScroll)}"><div class="tt-canvas" style="width:${L.width}px;height:${L.height + 28}px">
    <div class="tt-steps">${steps}</div><div class="tt-plane" style="height:${L.height}px"><svg class="tt-lines" width="${L.width}" height="${L.height}" viewBox="0 0 ${L.width} ${L.height}" aria-hidden="true">${lines}</svg>${cards}</div></div></div>`;
}

/* -- phone tree (4.14.9.5.3.3, 4.14.9.5.3.4; design.md, decision 7) ----------------------------------------------- */

function phoneNodeHtml(T, n, ctx, root, depth, seen) {
  seen.add(n.id);
  const rows = n.assets.map((a, ai) => {
    const next = a.next && T.nodes[a.next];
    if (!next) return `<div class="tn-row" data-asset="${ai}">${assetRowHtml(a)}</div>`;
    const key = `${n.id}:${ai}`;
    if (seen.has(next.id)) {
      return `<div class="tn-row" data-asset="${ai}">${assetRowHtml(a)}</div><p class="tn-above">${escapeHtml(TR.shownAbove(whenLower(T, next)))}</p>`;
    }
    seen.add(next.id);                                       /* this asset's row is where that trade opens */
    const open = ctx.branches.has(key);
    const button = `<button type="button" class="tn-row tn-branch" data-branch="${escapeHtml(key)}" data-asset="${ai}" aria-expanded="${open}" aria-label="${escapeHtml(TR.openBranch(assetParts(a).name, whenLower(T, next)))}">${assetRowHtml(a)}<svg class="hx-chev${open ? " is-open" : ""}" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M5 2l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>`;
    return open ? `${button}<div class="tn-kids${depth >= 3 ? " is-flat" : ""}">${phoneNodeHtml(T, next, ctx, false, depth + 1, seen)}</div>` : button;
  }).join("");
  return `<div class="tn-card is-phone${root ? " is-root" : ""}" data-node="${escapeHtml(n.id)}" style="--mc:${ctx.colourOf(n.uid)}">${nodeHeadHtml(T, n, ctx, root)}${rows}</div>`;
}

/* A trade two assets lead to opens under the first of them drawn; the other points up to it (4.14.9.5.3.4). */
function phoneTreeHtml(T, root, ctx) {
  return `<div class="tt-phone">${phoneNodeHtml(T, root, ctx, true, 0, new Set())}</div>`;
}

function treeViewHtml(T, t, ctx) {
  const sides = sidesOf(T, t);
  const root = sides.find((n) => n.uid === ctx.side) || sides[0];
  const pick = `<div class="rb-seg tt-sides" role="group" aria-label="${escapeHtml(TR.sideLabel)}">${sides.map((n) =>
    `<button type="button" data-tside="${escapeHtml(n.uid)}" aria-pressed="${n.uid === root.uid}">${escapeHtml(TR.sideOf(ctx.nameOf(n.uid)))}</button>`).join("")}</div>`;
  return `<section class="hx-sec tt-sec" data-side="${escapeHtml(root.uid)}" aria-label="${escapeHtml(TR.treeOf(ctx.nameOf(root.uid)))}"><div class="tt-top">${pick}</div>
    ${desktopTreeHtml(T, root, ctx)}${phoneTreeHtml(T, root, ctx)}</section>`;
}

/* The trade page (4.14.9.5): a trade the league does not have says so, with the way back. */
export function tradePageHtml(ctx) {
  const T = ctx.T;
  const t = tradeOf(T, ctx.tx);
  if (!t) return `<a class="hx-link tp-back" href="${ctx.listHref()}" data-hx-nav><span aria-hidden="true">‹</span> ${escapeHtml(TR.back)}</a><p class="rb-empty">${escapeHtml(TR.notFound)}</p>`;
  const tree = hasTrees(T) && ctx.view === "tree";
  return `${headerHtml(T, t, { ...ctx, view: tree ? "tree" : "trade" })}${tree ? treeViewHtml(T, t, ctx) : tradeViewHtml(T, t, ctx)}`;
}

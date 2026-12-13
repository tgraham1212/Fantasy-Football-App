/* The trade tree's layout at /next/ (history-page 4.14.9.5.3.1, 4.14.9.5.3.2, 4.14.9.5.3.5; docs/trades.md).

   Pure arithmetic with no imports and no page, so the page (history-trade.js) and the Node check of every tree
   (tests/js/tree_layout.test.mjs, 4.14.9.5.3.5.1) lay out a tree with the same code. Sizes are in px. */

/* The desktop tree's fixed sizes (board R8-TradeTree), so a line's ends come from the data alone. */
export const TREE = { cw: 300, gap: 100, head: 52, row: 48, vgap: 28, top: 8, lane: 14 };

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

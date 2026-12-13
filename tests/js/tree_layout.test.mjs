// Every trade tree of both leagues laid out by the site's own code and checked against history-page 4.14.9.5.3.5
// (requirement 4.14.9.5.3.5.1; docs/trades.md). Run: node --test tests/js/
//
// The rules, as the browser check in tests/layout/test_next_history_trades.py states them:
//   - no two cards overlap;
//   - no two lines share a stretch (same direction, same row or lane, overlapping by more than 1 px);
//   - no level stretch of a line runs through a card's box;
//   - lines into one card enter at least 10 px apart.
// The trades files come from site/data (python -m ffapp build); a missing file fails, it never skips.

import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { TREE, treeOf, treeLayout } from "../../site/next/tree-layout.js";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const DATA = process.env.TREE_DATA_DIR || join(ROOT, "site", "data");

/* Every line as level ("h") and upright ("v") stretches: [kind, at, from, to]. */
export function stretches(d) {
  const segs = [];
  let x = 0, y = 0;
  for (const [, cmd, nums] of d.matchAll(/([MHV])([^MHV]*)/g)) {
    const n = nums.trim().split(/[ ,]+/).map(Number);
    if (cmd === "M") [x, y] = n;
    if (cmd === "H") { segs.push(["h", y, x, n[0]]); x = n[0]; }
    if (cmd === "V") { segs.push(["v", x, y, n[0]]); y = n[0]; }
  }
  return segs;
}

/* The problems with one laid-out tree, each a sentence naming the cards or lines. */
export function treeProblems(layout) {
  const out = [];
  const boxes = Object.entries(layout.box);
  for (let i = 0; i < boxes.length; i++) {
    for (let j = i + 1; j < boxes.length; j++) {
      const [a, A] = boxes[i], [b, B] = boxes[j];
      const apart = A.x + TREE.cw <= B.x || B.x + TREE.cw <= A.x || A.y + A.h <= B.y || B.y + B.h <= A.y;
      if (!apart) out.push(`cards ${a} and ${b} overlap`);
    }
  }
  const all = layout.edges.flatMap((e) => stretches(e.d).map(([kind, at, p, q]) => ({ kind, at, lo: Math.min(p, q), hi: Math.max(p, q), line: `${e.from}->${e.to}` })));
  for (let i = 0; i < all.length; i++) {
    for (let j = i + 1; j < all.length; j++) {
      const s = all[i], t = all[j];
      if (s.line !== t.line && s.kind === t.kind && Math.abs(s.at - t.at) < 2 && Math.min(s.hi, t.hi) - Math.max(s.lo, t.lo) > 1) {
        out.push(`lines ${s.line} and ${t.line} share a stretch`);
      }
    }
  }
  for (const s of all.filter((x) => x.kind === "h")) {
    for (const [id, B] of boxes) {
      if (B.y < s.at && s.at < B.y + B.h && s.lo < B.x + TREE.cw - 1 && s.hi > B.x + 1) out.push(`line ${s.line} runs behind card ${id}`);
    }
  }
  const into = {};
  for (const e of layout.edges) (into[e.to] ||= []).push(e);
  for (const [id, list] of Object.entries(into)) {
    const ys = list.map((e) => e.y2).sort((a, b) => a - b);
    for (let k = 1; k < ys.length; k++) if (ys[k] - ys[k - 1] < 10) out.push(`lines into card ${id} enter ${ys[k] - ys[k - 1]} px apart`);
  }
  return out;
}

const index = JSON.parse(readFileSync(join(DATA, "index.json"), "utf8"));

for (const league of index.leagues) {
  test(`every ${league.key} trade tree is laid out cleanly`, () => {
    assert.ok(league.trades && league.trades.file, `${league.key}: index.json names no trades file`);
    const T = JSON.parse(readFileSync(join(DATA, league.trades.file), "utf8"));
    const roots = Object.values(T.nodes).filter((n) => n.tree && n.tree.length);
    if (T.trees) assert.ok(roots.length > 0, `${league.key}: a league with trees has no tree to check`);
    const found = [];
    for (const root of roots) {
      const trade = (T.trades || []).find((t) => t.tx === root.tx) || {};
      for (const p of treeProblems(treeLayout(T, root))) found.push(`${league.key}, tree of ${root.id} (week ${trade.week}, ${trade.season}): ${p}`);
      assert.equal(Object.keys(treeLayout(T, root).box).length, treeOf(root).filter((it) => T.nodes[it.id]).length);
    }
    assert.deepEqual(found, []);
  });
}

test("the check finds lines that share a stretch", () => {
  const layout = { box: {}, edges: [{ from: "a:0", to: "b", y2: 0, d: "M0 0H50V100" }, { from: "a:1", to: "c", y2: 40, d: "M0 0H60" }] };
  assert.deepEqual(treeProblems(layout), ["lines a:0->b and a:1->c share a stretch"]);
});

test("the check finds overlapping cards and a line behind a card", () => {
  const layout = { box: { a: { x: 0, y: 0, h: 100 }, b: { x: 100, y: 50, h: 100 } }, edges: [{ from: "a:0", to: "c", y2: 0, d: "M0 70H500" }] };
  const found = treeProblems(layout);
  assert.ok(found.includes("cards a and b overlap"), found.join("; "));
  assert.ok(found.some((p) => p.startsWith("line a:0->c runs behind card")), found.join("; "));
});

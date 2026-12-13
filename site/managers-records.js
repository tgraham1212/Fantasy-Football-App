/* The club page's Records tab (manager-club-page 4.16.9 to 4.16.9.5; canvas board "Manager: Records tab
   (with the report card)").

   A current Manager: Best At and Weakest At, the report card (Against the League), Personal Records with the
   league records held, and Luck. A former Manager has no report card (4.16.9.5): it ranks the current
   Managers. The build writes every value and rank: the report card in managers.json (`report`,
   manager-history 4.5.15), the records and luck figures beside it, and the league's lists in records.json.
   The only arithmetic here is where a dot sits on its strip, and which three measures rank best and worst.
   Hovering or tapping a dot names its Manager under the strip (managers.js listens; owner, 2026-12-08).

   ctx: see managers.js (me, records, nameOf, weekHref, season). */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml } from "./names.js?v=__BUILD__";
import { helpHtml } from "./help.js?v=__BUILD__";
import { CAT } from "./history-text.js?v=__BUILD__";
import { T, DASH } from "./managers-text.js?v=__BUILD__";
import { rankChip } from "./managers-players.js?v=__BUILD__";

export const TOP = 3;                    /* measures named under Best At and under Weakest At (4.16.9.2) */
const RECORDS = ["high_score", "season_points", "win_streak", "biggest_win", "low_score", "biggest_loss", "closest_loss", "loss_streak"];
const GOOD = new Set(["high_score", "season_points", "win_streak", "biggest_win"]);
const BAD = new Set(["low_score", "biggest_loss", "loss_streak"]);
const NOTABLE = 5;                       /* a record this high in league history gets a coloured rank */
const f1 = (n) => Number(n).toFixed(1);
const f2 = (n) => Number(n).toFixed(2);
const signed = (v, d) => { const t = Math.abs(v).toFixed(d); return Number(t) === 0 ? t : `${v < 0 ? "−" : "+"}${t}`; };
const pct = (v) => `${Math.round(v * 100)}%`;
const thousands = (n, d = 1) => Number(n).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
const sectionHead = (title) => `<h2 class="mg-h rc-h">${title}</h2>`;

/* -- the report card (4.16.9.1, 4.16.9.1.1) ------------------------------------------------------------------ */

const measureName = (m, ctx) => (m.key === "faab_overpaid" ? T.faabSeason(ctx.season) : T.measures[m.key]);

function shownValue(m) {
  const v = m.value;
  if (v == null) return null;
  if (m.key === "win_rate" || m.key === "all_play") return pct(v);
  if (m.key === "best_player") return T.warValue(f2(v));
  if (m.key === "faab_overpaid") return `$${Math.round(v)}`;
  if (m.key === "wins_above_pace" || m.key === "trade_net") return signed(v, 1);
  if (m.key === "playoffs") return T.madeOf(m.made, m.seasons);
  if (m.key === "playoff_wins") return `${m.wins}–${m.losses}`;
  return String(Math.round(v));
}

const rankText = (m) => (m.tied ? T.tiedRank(m.rank) : T.rankOf(m.rank, m.of));

/* One dot a Manager, the worst at the left; this Manager's dot larger and in their colour. */
function stripHtml(m, ctx) {
  const values = m.values || [];
  const nums = values.map((x) => x.value);
  const lo = Math.min(...nums), hi = Math.max(...nums);
  const at = (v) => { const t = hi > lo ? (v - lo) / (hi - lo) : 0.5; return ((m.higher_is_better ? t : 1 - t) * 100).toFixed(1); };
  const me = String(ctx.me.user_id);
  const dots = values.filter((x) => String(x.user_id) !== me).map((x) => `<i class="rc-dot" data-who="${escapeHtml(ctx.nameOf(x.user_id))}" style="left:${at(x.value)}%"></i>`).join("")
    + (m.value == null ? "" : `<i class="rc-dot is-me" data-me data-who="${escapeHtml(ctx.me.name)}" style="left:${at(m.value)}%"></i>`);
  const said = m.value == null ? T.stripNone(measureName(m, ctx), values.length) : T.stripOf(measureName(m, ctx), shownValue(m), rankText(m));
  return `<div class="rc-strip" role="img" aria-label="${escapeHtml(said)}" data-dots="${values.length}">${dots}</div>
    <div class="rc-ends" aria-hidden="true"><span>${escapeHtml(T.worst)}</span><span class="rc-whose" data-who-of></span><span>${escapeHtml(T.best)}</span></div>`;
}

function cardHtml(m, ctx) {
  const has = m.value != null;
  const sub = m.key === "best_player" && m.name ? `<span class="rc-sub">${nameHtml(m.name, null, "nm rc-who", m.player_id)}</span>` : "";
  return `<li class="mg-card rc-card${has ? "" : " is-none"}" data-measure="${m.key}"><div class="rc-top"><h3 class="rc-k">${escapeHtml(measureName(m, ctx))}</h3>${has ? rankChip(m.rank, m.of, m.tied) : ""}</div>
      <strong class="rc-v${has ? "" : " is-none"}" data-mvalue>${escapeHtml(has ? shownValue(m) : T.noValue[m.key] || DASH)}</strong>${sub}${stripHtml(m, ctx)}</li>`;
}

/* Up to three best-ranked measures from the upper half of the league and up to three worst-ranked from the
   lower half, every measure equal to the third included (4.16.9.2). A Manager who is 2nd at something is not
   "weakest" at it, however good the rest of the card (owner, 2026-12-08). */
export function bestAndWeakest(report) {
  const ranked = (report || []).filter((m) => m.rank != null);
  const share = (m) => (m.of > 1 ? (m.rank - 1) / (m.of - 1) : 0);      /* 0 the best, 1 the worst: measures ranked over fewer Managers compare fairly */
  const pick = (list) => { const cut = list.length > TOP ? share(list[TOP - 1]) : null; return list.filter((m, i) => i < TOP || share(m) === cut); };
  const best = pick(ranked.filter((m) => share(m) < 0.5).sort((a, b) => share(a) - share(b)));
  const weakest = pick(ranked.filter((m) => share(m) > 0.5).sort((a, b) => share(b) - share(a)));
  return { best, weakest };
}

function reportHtml(ctx) {
  const report = ctx.me.report || [];
  const { best, weakest } = bestAndWeakest(report);
  const names = (list, none) => (list.length ? list.map((m, i) => `<li data-top="${m.key}">${escapeHtml(measureName(m, ctx))}${i < list.length - 1 ? "," : ""}</li>`).join("") : `<li class="rc-topnone">${escapeHtml(none)}</li>`);
  return `<div class="rc-tops"><section class="rc-topc is-best" data-card="best"><h2 class="rc-toph">${escapeHtml(T.bestAt)}</h2><ul class="rc-topl">${names(best, T.bestNone)}</ul></section>
      <section class="rc-topc is-weak" data-card="weakest"><h2 class="rc-toph">${escapeHtml(T.weakestAt)}</h2><ul class="rc-topl">${names(weakest, T.weakestNone)}</ul></section></div>
    <section class="rc-sec" data-card="report">${sectionHead(helpHtml("rc-help-report", T.againstLeague, T.againstLeague, T.againstHelp))}<ul class="rc-cards">${report.map((m) => cardHtml(m, ctx)).join("")}</ul></section>`;
}

/* -- Personal Records (4.16.9.3) and the league records held (4.16.9.3.1) ------------------------------------ */

function recordHtml(key, r, ctx) {
  const streak = key === "win_streak" || key === "loss_streak";
  const value = streak ? String(r.value) : key === "season_points" ? thousands(r.value) : key === "biggest_win" ? signed(r.value, 1) : key === "biggest_loss" ? signed(-Math.abs(r.value), 1) : f1(r.value);
  const where = streak ? T.recStreak(r.from, r.to, r.season) : key === "season_points" ? T.recSeason(r.season) : T.recGame(r.week, r.season, ctx.nameOf(r.opp));
  const tone = r.rank <= NOTABLE ? (GOOD.has(key) ? " is-b1" : BAD.has(key) ? " is-w1" : " is-mid") : " is-mid";
  const week = streak ? r.from : r.week;
  const href = week && String(r.season) === ctx.season ? ctx.weekHref(week) : null;
  const inner = `<div class="rc-top"><h3 class="rc-k">${escapeHtml(T.rec[key])}</h3></div><strong class="rc-v ${key === "biggest_win" ? "is-up" : key === "biggest_loss" ? "is-down" : ""}" data-rvalue>${escapeHtml(value)}</strong>
      <span class="rc-where">${escapeHtml(where)}</span><span class="mg-rank rc-hist${tone}" data-rrank="${r.rank}">${escapeHtml(T.inHistory(r.rank))}</span>`;
  return `<li class="rc-item">${href ? `<a class="mg-card rc-card rc-rec" href="${escapeHtml(href)}" data-record="${key}">${inner}</a>` : `<div class="mg-card rc-card rc-rec" data-record="${key}">${inner}</div>`}</li>`;
}

function heldHtml(ctx) {
  const me = String(ctx.me.user_id);
  const held = [];
  for (const [cat, list] of Object.entries(((ctx.records || {}).weekly) || {})) {
    for (const e of list) if (e.rank === 1 && String(e.user) === me && CAT[cat]) held.push([cat, T.heldLine(CAT[cat], cat === "closest" ? f2(e.value) : f1(e.value), e.season)]);
  }
  return `<div class="rc-held" data-card="held"><h3 class="rc-heldh">${escapeHtml(T.held)}</h3>${held.length ? `<ul class="rc-heldl">${held.map(([cat, text]) => `<li data-held="${cat}">${escapeHtml(text)}</li>`).join("")}</ul>`
    : `<p class="rc-heldnone">${escapeHtml(T.heldNone)}</p>`}</div>`;
}

function personalHtml(ctx) {
  const recs = ctx.me.records || {};
  const cards = RECORDS.filter((k) => recs[k]).map((k) => recordHtml(k, recs[k], ctx)).join("");
  return `<section class="rc-sec" data-card="personal">${sectionHead(escapeHtml(T.personal))}${cards ? `<ul class="rc-recs">${cards}</ul>` : `<p class="px-none">${escapeHtml(T.noRecords)}</p>`}${heldHtml(ctx)}</section>`;
}

/* -- Luck (4.16.9.4) ---------------------------------------------------------------------------------------- */

function luckHtml(ctx) {
  const luck = (ctx.me.history || {}).luck;
  if (!luck) return "";
  const ap = luck.all_play || {};
  const figs = [
    ["all_play", T.luckK.all_play, `${ap.wins}–${ap.losses}${ap.ties ? `–${ap.ties}` : ""}`, ""],
    ["pace", T.luckK.pace, signed(luck.wins_above_pace, 1), luck.wins_above_pace >= 0 ? "is-up" : "is-down"],
    ["opp", T.luckK.opp, signed(luck.pa_vs_league, 1), luck.pa_vs_league <= 0 ? "is-up" : "is-down"],       /* fewer points against is the lucky side */
    ["bench", T.luckK.bench, thousands(luck.bench_points), ""],
  ];
  return `<section class="mg-card rc-luck" data-card="luck"><div class="px-top"><h2 class="mg-h">${helpHtml("rc-help-luck", T.luck, T.luck, T.luckHelp)}</h2></div>
      <dl class="rc-luckl">${figs.map(([key, k, v, cls]) => `<div class="rc-luckf" data-luck="${key}"><dt>${escapeHtml(k)}</dt><dd class="${cls}">${escapeHtml(v)}</dd></div>`).join("")}</dl></section>`;
}

export function recordsHtml(ctx) {
  return (ctx.me.current && (ctx.me.report || []).length ? reportHtml(ctx) : "") + personalHtml(ctx) + luckHtml(ctx);
}

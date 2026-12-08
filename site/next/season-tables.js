/* Season's tables (season-page 1.6.2 to 1.6.6, docs/next-site.md): Standings, Strength of Schedule, where
   each Manager finishes and week by week. One markup serves every width: below 700 px season.css folds
   a Standings row to rank, Manager, record, Form and Playoffs (its button opens the rest, 1.6.15.1), and
   the heat cells drop their numbers, which season.js reads out on a tap or focus (1.6.15.2).

   A schedule.json cell's `points` are the OPPONENT's points that week (it is a strength of schedule
   table), so a Manager's own score is read from the opponent's row for the same week (weekTable). */

import { escapeHtml, fmt } from "./week-util.js?v=__BUILD__";
import { managerHtml } from "./names.js?v=__BUILD__";
import { heatStep } from "./week-recap.js?v=__BUILD__";
import { COL, WORD, CELL, T } from "./season-text.js?v=__BUILD__";

const pct = (p) => `${Math.round(p * 100)}%`;

/* The warm brightness scale for probabilities (9.9.4: a likely seed is neither good nor bad) */
export function probClass(p) {
  if (p == null || p < 0.005) return "prob-0";
  return `prob-${Math.min(5, 1 + Math.floor(p * 5))}`;
}

/* -- the weeks ------------------------------------------------------------------------------------------ */

/* user -> week -> { pts, opp, oppPts, result, rank, upcoming, oppRank } for one schedule.json season */
export function weekTable(entry) {
  const rows = (entry && entry.ranks) || [];
  const cellOf = new Map();
  for (const r of rows) for (const c of r.cells) cellOf.set(`${r.user}|${c.week}`, c);
  const out = new Map(rows.map((r) => [r.user, new Map()]));
  for (const r of rows) {
    for (const c of r.cells) {
      const back = cellOf.get(`${c.opp}|${c.week}`);
      const own = back ? back.points : null;   // the opponent's row holds this Manager's points
      out.get(r.user).set(c.week, { week: c.week, opp: c.opp, oppPts: c.points, pts: own, upcoming: c.upcoming, oppRank: c.opp_rank, rank: null, result: null });
    }
  }
  for (const w of entry ? entry.weeks || [] : []) {
    const played = [...out.values()].map((m) => m.get(w)).filter((x) => x && !x.upcoming && x.pts != null);
    for (const x of played) {
      x.rank = 1 + played.filter((o) => o.pts > x.pts).length;
      x.result = x.pts > x.oppPts ? "W" : x.pts < x.oppPts ? "L" : "T";
    }
  }
  return out;
}

const tick = (colour) => `<span class="tick" style="background:${colour}"></span>`;
const who = (row) => `<span class="who">${tick(row.colour)}<span class="sn-name">${escapeHtml(row.name)}</span></span>`;
/* The same outside a button: the name links to the Manager's club page (next-site 9.9.11), a former
   Manager's in grey (1.6.14). */
const whoLink = (row) => (row.user ? `<span class="who">${tick(row.colour)}${managerHtml(row.name, row.user, `sn-name${row.href ? " sn-former" : ""}`)}</span>` : who(row));

function formHtml(form) {
  return `<span class="sn-form">${form.map((r) => `<span class="sn-res res-${r}" aria-label="${r === "W" ? WORD.won : r === "L" ? WORD.lost : CELL.resultTied}">${r === "W" ? WORD.win : r === "L" ? WORD.loss : WORD.tie}</span>`).join("")}</span>`;
}

function oppClass(rank) {
  return rank == null ? "opp-mid" : rank <= 4 ? "opp-tough" : rank <= 8 ? "opp-mid" : "opp-easy";
}

function nextHtml(row) {
  if (row.firstGame) return `<span class="sn-next"><span class="sn-opp opp-mid">${escapeHtml(row.firstGame)}</span></span>`;
  return `<span class="sn-next">${(row.next || []).map((n) => `<span class="sn-opp ${oppClass(n.oppRank)}">${escapeHtml(n.name)}</span>`).join("")}</span>`;
}

const gradeClass = (g) => {
  const c = String(g || "").charAt(0);
  return c === "A" ? "grade-a" : c === "B" ? "grade-b" : c === "C" ? "grade-c" : c === "D" ? "grade-d" : c === "F" ? "grade-f" : "grade-c";
};
export const gradePill = (g) => (g ? `<span class="sn-grade ${gradeClass(g)}">${escapeHtml(g)}</span>` : "");

const recordText = (r) => `${r.w}-${r.l}${r.t ? `-${r.t}` : ""}`;

/* rows: [{ user, name, colour, rank, record{w,l,t}, pf, pa, elo, eloChange, form[], grade, next[{name, oppRank}],
   firstGame, playoffs, bye, semis, final, title, locked, gold, silver, bronze, toilet }]
   opts: { forecast: [keys] | [], next: bool, form: bool, cut: n, open: Set(user), complete: bool } */
export function standingsHtml(rows, opts) {
  const fc = opts.forecast || [];
  const nextLabel = rows.some((r) => r.firstGame) ? COL.firstGame : COL.next;
  const cols = [
    ["sn-rank", ""], ["sn-mgr", COL.manager], ["sn-rec", COL.record],
    ["sn-pf sd", COL.pf], ["sn-pa sd", COL.pa], ["sn-elo sd", COL.elo],
    ...(opts.form ? [["sn-formc", COL.form]] : []), ["sn-gr sd", COL.grade],
    ...(opts.next ? [["sn-nx sd", nextLabel]] : []),
    ...fc.map((k, i) => [`sn-fc${i === 0 ? " sn-fc-first" : " sd"}`, COL[k]]),
  ];
  const head = `<tr>${cols.map(([c, t]) => `<th scope="col" class="${c}">${escapeHtml(t)}</th>`).join("")}</tr>`;
  const body = rows.map((r, i) => {
    const open = opts.open && opts.open.has(r.user);
    const cut = opts.cut && i === opts.cut ? " is-cut" : "";
    const mark = r.gold ? " is-gold" : r.silver ? " is-silver" : r.bronze ? " is-bronze" : r.toilet ? " is-toilet" : "";
    const tag = r.gold ? `<span class="award-tag tag-gold sn-tag">${WORD.champion}</span>` : r.silver ? `<span class="award-tag tag-silver sn-tag">${WORD.runnerUp}</span>`
      : r.bronze ? `<span class="award-tag tag-bronze sn-tag">${WORD.third}</span>` : r.toilet ? `<span class="award-tag tag-toilet sn-tag">${WORD.toilet}</span>` : "";
    const lock = r.locked ? `<span class="sn-lock" role="img" aria-label="${WORD.locked}"><svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg></span>` : "";
    const ch = r.eloChange == null ? "" : Math.round(r.eloChange);
    const elo = r.elo == null ? "" : `${Math.round(r.elo)}${ch ? `<span class="sn-elo-ch ${ch > 0 ? "is-up" : "is-down"}">${ch > 0 ? "+" : "−"}${Math.abs(ch)}</span>` : ""}`;
    const cells = [
      `<td class="sn-rank">${r.rank}${lock}</td>`,
      `<th scope="row" class="sn-mgr"><button type="button" class="sn-open" aria-expanded="${open ? "true" : "false"}" data-user="${escapeHtml(r.user)}" aria-label="${escapeHtml(WORD.open(r.name))}">${who(r)}</button><span class="sn-mgr-static">${whoLink(r)}</span>${tag}${r.href ? `<a class="sn-hist" href="${escapeHtml(r.href)}">${WORD.historyCard}</a>` : ""}</th>`,
      `<td class="sn-rec">${recordText(r.record)}</td>`,
      `<td class="sn-pf sd" data-label="${COL.pf}">${fmt(r.pf)}</td>`,
      `<td class="sn-pa sd" data-label="${COL.pa}">${fmt(r.pa)}</td>`,
      `<td class="sn-elo sd" data-label="${COL.elo}"><span>${elo}</span></td>`,
      ...(opts.form ? [`<td class="sn-formc">${formHtml(r.form || [])}</td>`] : []),
      `<td class="sn-gr sd" data-label="${COL.grade}">${gradePill(r.grade)}</td>`,
      ...(opts.next ? [`<td class="sn-nx sd" data-label="${nextLabel}">${nextHtml(r)}</td>`] : []),
      ...fc.map((k, j) => `<td class="sn-fc${j === 0 ? " sn-fc-first" : " sd"}" data-label="${COL[k]}"><span class="sn-p ${probClass(r[k])}">${r[k] == null || r[k] < 0.005 ? "" : pct(r[k])}</span></td>`),
    ];
    return `<tr class="sn-row${cut}${mark}${open ? " is-open" : ""}" data-user="${escapeHtml(r.user)}">${cells.join("")}</tr>`;
  }).join("");
  return `<div class="sn-scroll"><table class="sn-table${opts.form ? "" : " no-form"}">${head}${body}</table></div>`;
}

/* -- Strength of Schedule (1.6.4) -------------------------------------------------------------------------- */

export function sosHtml(entry, ctx, link) {
  const rows = [...((entry && entry.ranks) || [])].filter((r) => r.season != null).sort((a, b) => a.season - b.season);
  if (!rows.length) return "";
  const anyPlayed = rows.some((r) => r.played != null);
  const anyAhead = rows.some((r) => r.upcoming != null);
  const bar = (v) => v == null ? "<span></span>" : `<span class="sos-bar"><i class="${v < 6.5 ? "is-tough" : "is-easy"}" style="width:${(((12 - v) / 11) * 100).toFixed(1)}%"></i><b>${v.toFixed(1)}</b></span>`;
  const cols = [anyPlayed, anyAhead].filter(Boolean).length;
  const head = `<div class="sos-row sos-head" style="--sos:${cols}"><span></span>${anyPlayed ? `<span>${COL.played}</span>` : ""}${anyAhead ? `<span>${COL.toPlay}</span>` : ""}<span class="sos-season">${COL.season}</span></div>`;
  const body = rows.map((r) => `<div class="sos-row" style="--sos:${cols}" data-user="${escapeHtml(r.user)}">${whoLink({ user: r.user, name: ctx.nameOf(r.user), colour: ctx.colourOf(r.user), href: ctx.formerHref ? ctx.formerHref(r.user) : null })}
    ${anyPlayed ? bar(r.played) : ""}${anyAhead ? bar(r.upcoming) : ""}<strong class="sos-season">${r.season.toFixed(1)}</strong></div>`).join("");
  return `<div class="sn-sec-top"><h2 class="sn-h" id="sn-sos-title">${T.sos}</h2><a class="sn-link" href="${escapeHtml(link)}">${T.sosLink}</a></div>
    <div class="sos-rows">${head}${body}</div>`;
}

/* A heat-table row: below 700 px the Manager's name is a 48 px button that opens the row's numbers in a
   grid under it (1.6.15.2); at 700 px and wider the cells print their numbers and the button is hidden. */
function heatRow(table, r, cells, items, cols, open) {
  const id = `hx-${table}-${r.user}`;
  const isOpen = open && open.has(`${table}|${r.user}`);
  const grid = items.map((t) => `<li>${escapeHtml(t)}</li>`).join("");
  return `<tr data-user="${escapeHtml(r.user)}"><th scope="row" class="sn-mgr">
      <button type="button" class="hx-open" aria-expanded="${isOpen ? "true" : "false"}" aria-controls="${id}" data-heat="${table}" data-user="${escapeHtml(r.user)}">${who(r)}</button>
      <span class="sn-mgr-static">${whoLink(r)}</span></th>${cells}</tr>
    <tr class="hx-detail${isOpen ? " is-open" : ""}" id="${id}" data-user="${escapeHtml(r.user)}"><td colspan="${cols}"><ul class="hx-grid">${grid}</ul></td></tr>`;
}

/* -- where each Manager finishes (1.6.5) -------------------------------------------------------------------- */

export function seedTableHtml(rows, opts) {
  const n = opts.teams;
  const seedsDesc = Array.from({ length: n }, (_, i) => n - i);
  const tail = ["playoffs", "bye", "semis", "final", "title"];
  const tb = !!opts.tb;   // a toilet-bowl league: the toilet bowl champion share leads, left of seed 12
  const lead = tb ? `<th scope="col" class="sd-tail sd-tb is-keep">${COL.tbTitle}</th><th class="sd-gap" aria-hidden="true"></th>` : "";
  const head = `<tr><th scope="col" class="sn-mgr"><span class="visually-hidden">${COL.manager}</span></th>${lead}
    ${seedsDesc.map((s) => `<th scope="col" class="sd-seed${s === opts.cut ? " is-cut" : ""}"><span class="sd-long">${COL.seed(s)}</span><span class="sd-short">${s}</span></th>`).join("")}
    <th class="sd-gap" aria-hidden="true"></th>${tail.map((k) => `<th scope="col" class="sd-tail${k === "playoffs" || k === "title" ? " is-keep" : ""}">${COL[k]}</th>`).join("")}</tr>`;
  const cols = n + 2 + tail.length + (tb ? 2 : 0);
  const cell = (p, keep, extra = "") => `<td class="hc sd-tail ${probClass(p)}${keep ? " is-keep" : ""}${extra}"><span class="hc-n">${p == null || p < 0.005 ? "" : pct(p)}</span></td>`;
  const body = rows.map((r) => {
    const items = [];
    if (tb && r.losers_title != null) items.push(CELL.share(COL.tbTitle, pct(r.losers_title)));
    const dist = r.seed_distribution || [];
    const seedCells = seedsDesc.map((s) => {
      const p = dist[s - 1] || 0;
      if (p >= 0.005) items.push(CELL.seed(s, pct(p)));
      return `<td class="hc ${probClass(p)}${s === opts.cut ? " is-cut" : ""}"><span class="hc-n">${p < 0.005 ? "" : Math.round(p * 100)}</span></td>`;
    }).join("");
    const tailCells = tail.map((k) => {
      if (r[k] != null) items.push(CELL.share(COL[k], pct(r[k])));
      return cell(r[k], k === "playoffs" || k === "title");
    }).join("");
    const leadCells = tb ? `${cell(r.losers_title, true, " sd-tb")}<td class="sd-gap" aria-hidden="true"></td>` : "";
    return heatRow("seeds", r, `${leadCells}${seedCells}<td class="sd-gap" aria-hidden="true"></td>${tailCells}`, items, cols, opts.open);
  }).join("");
  return `<h2 class="sn-h" id="sn-seeds-title">${T.seeds}</h2>
    <div class="sn-scroll"><table class="sd-table" aria-labelledby="sn-seeds-title">${head}${body}</table></div>`;
}

/* -- week by week (1.6.6) ---------------------------------------------------------------------------------------- */

export function weeksHtml(rows, table, weeks, ctx, open) {
  const teams = rows.length;
  const head = `<tr><th scope="col" class="sn-mgr"><span class="visually-hidden">${COL.manager}</span></th>${weeks.map((w) => `<th scope="col"><span class="sd-long">${COL.week(w)}</span><span class="sd-short">${w}</span></th>`).join("")}</tr>`;
  const body = rows.map((r) => {
    const items = [];
    const byWeek = table.get(r.user) || new Map();
    const cells = weeks.map((w) => {
      const x = byWeek.get(w);
      if (!x) return `<td class="wk-none"></td>`;
      const opp = ctx.nameOf(x.opp);
      if (x.upcoming || x.pts == null) {
        const say = CELL.upcoming(w, opp);
        items.push(say);
        return `<td class="hc wk-up"><span class="hc-n">${escapeHtml(opp)}</span></td>`;
      }
      const step = heatStep(x.rank, teams);
      const shade = step > 0 ? `heat-b${step}` : step < 0 ? `heat-w${-step}` : "heat-0";
      const res = x.result === "W" ? CELL.resultWon : x.result === "L" ? CELL.resultLost : CELL.resultTied;
      const say = CELL.week(w, fmt(x.pts), res, opp);
      items.push(say);
      return `<td class="hc wk-cell ${shade}" data-rank="${x.rank}" data-result="${x.result}"><span class="hc-n">${Math.round(x.pts)}</span><span class="st-mark mark-${x.result}" aria-hidden="true"></span><span class="visually-hidden">, ${res}</span></td>`;
    }).join("");
    return heatRow("weeks", r, cells, items, weeks.length + 1, open);
  }).join("");
  const key = `<div class="st-key" aria-hidden="true"><span>${WORD.mostPoints}</span><span class="st-ramp">${["b3", "b2", "b1", "0", "w1", "w2", "w3"].map((s) => `<i class="heat-${s}"></i>`).join("")}</span><span>${WORD.fewest}</span>
    <span><span class="st-mark mark-W"></span> ${WORD.won}</span><span><span class="st-mark mark-L"></span> ${WORD.lost}</span></div>`;
  return `<div class="sn-sec-top"><h2 class="sn-h" id="sn-weeks-title">${T.weekByWeek}</h2>${key}</div>
    <div class="sn-scroll"><table class="wk-table" aria-labelledby="sn-weeks-title">${head}${body}</table></div>`;
}

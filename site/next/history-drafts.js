/* History's Drafts tab at /next/ (history-page 4.14.10 and children, boards R10-Drafts-3 and PH-Drafts-2;
   docs/next-site.md, docs/draft.md). Pure drawing from draft.json (league-draft 4.11): one draft at a time,
   its board or table, the charts, the Managers in it, and the league's classes or all-drafts table.
   history.js owns state, the address and events; history-draft-charts.js draws the SVG.

   What a draft shows follows from its state, not from a switch (next-history-c design.md, decision 5):
     before   no regular-season week of the draft's season is played: Steal or Reach against ADP
     games    a week is played (every redraft draft; this season's rookie draft): the result beside it
     earlier  a rookie draft of an earlier season: adds each pick's graph against its Hit and Bust lines

   Only the layout in use is drawn: the board or table at 700 px and wider, the map and list below
   (df.phone); history.js draws again when the width crosses 700 px.

   ctx (from history.js) adds: D (draft.json), df { draft, view, mgr, picks, sort, dir, full, phone },
   draftHref(changes), gradedHref, tradeHref(tx). */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { nameHtml } from "./names.js?v=__BUILD__";
import { DR } from "./history-drafts-text.js?v=__BUILD__";
import { whoHtml, posPill } from "./history-overview.js?v=__BUILD__";
import { helpHtml } from "./history-trades.js?v=__BUILD__";
import { cellGraphSvg, picksChartSvg, scatterSvg, signed } from "./history-draft-charts.js?v=__BUILD__";

export const MAX_PICKS = 6;
const CROSS = `<svg class="dc-cross" width="9" height="9" viewBox="0 0 10 10" aria-hidden="true"><path d="M3.5 0.5h3v3h3v3h-3v3h-3v-3h-3v-3h3z" fill="currentColor"/></svg>`;
const SWAP = `<svg class="dc-swap" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M4 8h14l-4-4M20 16H6l4 4"/></svg>`;

export const seasonsOf = (D) => Object.keys((D && D.seasons) || {}).sort();
export const isRookie = (D) => ((D && D.rules) || {}).kind === "rookie";
export const fullName = (p) => `${p.player.first} ${p.player.last}`.trim();
const num = (v, d = 1) => (v == null ? "–" : `${v < 0 ? "−" : ""}${Math.abs(v).toFixed(d)}`);

/* The shown draft: the address's, else the latest (4.14.10). */
export function draftOf(D, df) {
  const all = seasonsOf(D);
  return all.includes(String(df.draft)) ? String(df.draft) : (all.includes(String(D.latest)) ? String(D.latest) : all[all.length - 1]);
}

/* before | games | earlier (decision 5). */
export function stateOf(D, L, season) {
  const now = Number(L.season);
  if (Number(season) > now || (Number(season) === now && !(Number(L.as_of_week) > 0))) return "before";
  return isRookie(D) && Number(season) < now ? "earlier" : "games";
}

/* Shade 3 (best) to -3 from a value and the margin that names it (the Steal or Hit margin). */
function shade(v, margin) {
  if (v == null) return 0;
  const a = Math.abs(v) / margin;
  const step = a >= 1.5 ? 3 : a >= 1 ? 2 : a >= 0.3 ? 1 : 0;
  return v < 0 ? -step : step;
}
const shadeClass = (n) => (n > 0 ? `sh-b${n}` : n < 0 ? `sh-w${-n}` : "sh-0");
export const shadeOf = (p, state, rules) => (p.keeper ? 0 : state === "before" ? shade(p.adp_diff, rules.steal) : shade(p.war_gap, rules.hit));

const DAY = { steal: DR.steal, reach: DR.reach };
const RESULT = { hit: DR.hit, bust: DR.bust, unlucky: DR.unlucky };

/* A pick's pills (4.14.10.1, 4.14.10.1.2, 4.14.10.3, 4.14.10.3.1): Keeper alone; else Steal or Reach, then the result. */
export function pillsHtml(p, state) {
  const pill = (kind, word, extra = "", inner = "") => `<span class="dc-pill is-${kind}"${extra}>${inner}${escapeHtml(word)}</span>`;
  if (p.keeper) return pill("keeper", DR.keeper);
  let out = DAY[p.steal_reach] ? pill(p.steal_reach, DAY[p.steal_reach]) : "";
  if (state !== "before" && RESULT[p.hit_bust]) {
    out += p.hit_bust === "unlucky" ? pill("unlucky", DR.unlucky, ` title="${escapeHtml(DR.unluckyTip(p.games, p.games_possible))}"`, CROSS) : pill(p.hit_bust, RESULT[p.hit_bust]);
  }
  return out;
}

/* WAR and what it is measured against, as two pieces so a narrow cell can break between them. */
const figureParts = (p, rookie) => [DR.war(num(p.war)), ...(p.slot_war == null ? [] : [(rookie ? DR.exp : DR.slot)(num(p.slot_war))])];
const figuresText = (p, rookie) => figureParts(p, rookie).join(" · ");
const figuresHtml = (p, rookie) => figureParts(p, rookie).map((t) => `<span>${escapeHtml(t)}</span>`).join("");

/* The tag on a pick made from another Manager's slot (4.14.10.1.1): a link when the file names the trade. */
function fromHtml(p, ctx) {
  if (!p.slot_user || !p.user || p.slot_user === p.user) return "";
  const text = `${SWAP}<span>${escapeHtml(DR.from(ctx.nameOf(p.slot_user)))}</span>`;
  return p.trade ? `<a class="dc-from" href="${ctx.tradeHref(p.trade)}" data-hx-nav aria-label="${escapeHtml(DR.fromTrade(ctx.nameOf(p.slot_user)))}">${text}</a>` : `<span class="dc-from">${text}</span>`;
}

const bandClass = (ctx, user) => (ctx.isCurrent(user) ? (String(ctx.colourOf(user)).includes("-light") ? "is-light" : "is-deep") : "is-former");

function cellHtml(p, v, ctx) {
  const { state, rules, rookie, df } = v;
  const selectable = state === "earlier" && p.track && p.track.length && p.track[p.track.length - 1].gap != null;
  const on = df.picks.includes(p.label);
  const who = `<span class="dc-label">${escapeHtml(p.label)} · ${escapeHtml(DR.adp(p.adp_rank ?? "–"))}</span>
    <span class="dc-name">${escapeHtml(fullName(p))}</span><span class="dc-team">${escapeHtml(p.player.team || "FA")}</span>${posPill(p.player.pos)}`;
  const body = selectable
    ? `<button type="button" class="dc-pick" data-pick="${escapeHtml(p.label)}" aria-pressed="${on}" aria-label="${escapeHtml((on ? DR.unselectPick : DR.selectPick)(p.label, fullName(p)))}">${who}</button>`
    : `<div class="dc-pick">${who}</div>`;
  const foot = state === "before" ? "" : `${state === "earlier" && selectable ? cellGraphSvg(p, rules, fullName(p)) : ""}<span class="dc-figs">${figuresHtml(p, rookie)}</span>`;
  const mine = df.mgr && p.user === df.mgr;
  /* the whole card selects (owner 2026-11-30); its button carries the state for keyboards and screen readers */
  return `<div class="dc-cell ${shadeClass(shadeOf(p, state, rules))}${on ? " is-sel" : ""}${mine ? " is-mgr" : ""}"${selectable ? ` data-select="${escapeHtml(p.label)}"` : ""} data-label="${escapeHtml(p.label)}" data-user="${escapeHtml(p.user || "")}" style="grid-column:${p.slot + 1};grid-row:${p.round + 1}">
    <span class="dc-band ${bandClass(ctx, p.user)}" style="background:${ctx.colourOf(p.user)}">${escapeHtml(ctx.nameOf(p.user))}</span>
    ${body}${fromHtml(p, ctx)}<span class="dc-foot"><span class="dc-pills">${pillsHtml(p, state)}</span>${foot}</span></div>`;
}

function boardHtml(v, ctx) {
  const { picks, rounds, teams } = v;
  const head = Array.from({ length: teams }, (_, i) => `<span class="dc-col" style="grid-column:${i + 2};grid-row:1">${i + 1}</span>`).join("");
  const rows = Array.from({ length: rounds }, (_, i) => `<span class="dc-round" style="grid-column:1;grid-row:${i + 2}">${i + 1}</span>`).join("");
  return `<div class="dc-scroll" tabindex="0" role="group" aria-label="${escapeHtml(DR.boardScroll)}"><div class="dc-board" style="--teams:${teams}">${head}${rows}${picks.map((p) => cellHtml(p, v, ctx)).join("")}</div></div>`;
}

/* -- the Table (4.14.10.5; design.md, decision 4) --------------------------------------------------------------- */

const ORDER = { steal: 2, reach: 0, hit: 3, unlucky: 1, bust: 0 };
function columnsOf(v) {
  const { state, rookie, seasons } = v;
  const cols = [
    { k: "no", label: DR.colPick, val: (p) => p.no, text: (p) => escapeHtml(p.label) },
    { k: "mgr", label: DR.manager, val: (p, ctx) => ctx.nameOf(p.user).toLowerCase(), html: (p, ctx) => whoHtml(ctx, p.user, "", false) },
    { k: "player", label: DR.colPlayer, val: (p) => `${p.player.last} ${p.player.first}`.toLowerCase(), html: (p) => `${posPill(p.player.pos)}${nameHtml(fullName(p), p.player.pos, "nm dt-name")}` },
    { k: "adp", label: DR.colAdp, num: true, val: (p) => p.adp_rank, text: (p) => p.adp_rank ?? "–" },
    { k: "day", label: DR.colDay, val: (p) => (p.keeper ? null : p.adp_diff), html: (p) => (p.keeper ? pillsHtml(p, "before") : `${DAY[p.steal_reach] ? `<span class="dc-pill is-${p.steal_reach}">${escapeHtml(DAY[p.steal_reach])}</span>` : ""}<span>${signed(p.adp_diff, 0)}</span>`), shade: (p) => (p.keeper ? 0 : shade(p.adp_diff, v.rules.steal)) },
  ];
  if (state === "before") return cols;
  cols.push({ k: "war", label: DR.colWar, num: true, val: (p) => p.war, text: (p) => num(p.war, 2) },
    { k: "exp", label: rookie ? DR.colExpected : DR.colSlot, num: true, val: (p) => p.slot_war, text: (p) => num(p.slot_war, 2) });
  if (state === "earlier") {
    seasons.forEach((s, i) => cols.push({ k: `s${i}`, label: DR.colAfter(s), num: true, val: (p) => ((p.track || [])[i] || {}).gap, text: (p) => signed(((p.track || [])[i] || {}).gap), shade: (p) => shade(((p.track || [])[i] || {}).gap, v.rules.hit) }));
  } else {
    cols.push({ k: "gap", label: DR.colGap, num: true, val: (p) => p.war_gap, text: (p) => signed(p.war_gap), shade: (p) => (p.keeper ? 0 : shade(p.war_gap, v.rules.hit)) });
  }
  cols.push({ k: "result", label: DR.colResult, val: (p) => ORDER[p.hit_bust] ?? null, html: (p) => (p.keeper ? "" : pillsHtml({ ...p, steal_reach: null }, state)) },
    { k: "games", label: DR.colGames, num: true, val: (p) => p.games, text: (p) => `${p.games}/${p.games_possible}` });
  if (state === "earlier") cols.push({ k: "career", label: DR.colCareer, num: true, val: (p) => (p.career || {}).war, text: (p) => num((p.career || {}).war, 2) });
  return cols;
}

/* The Table's rows in order: the picked column, nulls last, ties by pick number. */
export function tableRows(v, ctx) {
  const col = columnsOf(v).find((c) => c.k === v.df.sort) || columnsOf(v)[0];
  const sign = v.df.dir === "asc" ? 1 : -1;
  const rows = v.picks.filter((p) => !v.df.mgr || p.user === v.df.mgr);
  return rows.sort((a, b) => {
    const x = col.val(a, ctx), y = col.val(b, ctx);
    if (x == null || y == null) return (x == null) - (y == null) || a.no - b.no;
    return (typeof x === "string" ? sign * x.localeCompare(y) : sign * (x - y)) || a.no - b.no;
  });
}

function tableHtml(v, ctx) {
  const cols = columnsOf(v);
  const sort = cols.some((c) => c.k === v.df.sort) ? v.df.sort : "no";
  const head = cols.map((c) => `<th scope="col" class="${c.num ? "is-num" : ""}"${c.k === sort ? ` aria-sort="${v.df.dir === "asc" ? "ascending" : "descending"}"` : ""}>
      <button type="button" class="dt-sort" data-dsort="${c.k}" aria-label="${escapeHtml(DR.sortBy(c.label))}">${escapeHtml(c.label)}${c.k === sort ? `<span aria-hidden="true">${v.df.dir === "asc" ? " ↑" : " ↓"}</span>` : ""}</button></th>`).join("");
  const body = tableRows(v, ctx).map((p) => `<tr data-label="${escapeHtml(p.label)}">${cols.map((c) => {
    const sh = c.shade ? ` ${shadeClass(c.shade(p))} is-shaded` : "";
    return `<td class="${c.num ? "is-num" : ""}${sh}" data-col="${c.k}">${c.html ? c.html(p, ctx) : c.text(p, ctx)}</td>`;
  }).join("")}</tr>`).join("");
  return `<div class="dt-scroll" tabindex="0" role="group" aria-label="${escapeHtml(DR.tableScroll)}"><table class="hs-table dt-table"><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div>`;
}

/* -- the phone's map and list (4.14.10.13; decision 9) ---------------------------------------------------------- */

function phoneHtml(v, ctx) {
  const { picks, rounds, teams, state, rules, rookie, df, title } = v;
  const squares = picks.map((p) => `<span class="dm-sq ${shadeClass(shadeOf(p, state, rules))}${df.mgr && p.user === df.mgr ? " is-mgr" : ""}" style="grid-column:${p.slot + 1};grid-row:${p.round}"></span>`).join("");
  const nums = Array.from({ length: rounds }, (_, i) => `<span class="dm-round" style="grid-column:1;grid-row:${i + 1}">${i + 1}</span>`).join("");
  const map = `<div class="dm-map" role="img" aria-label="${escapeHtml(DR.mapOf(title, picks.length))}" style="--teams:${teams}">${nums}${squares}</div>`;
  const row = (p) => {
    const graph = state === "earlier" && p.track && p.track.length && p.track[p.track.length - 1].gap != null ? cellGraphSvg(p, rules, fullName(p)) : "";
    return `<li class="dl-row" data-label="${escapeHtml(p.label)}"><span class="dl-shade ${shadeClass(shadeOf(p, state, rules))}">${escapeHtml(p.label)}</span>
      <span class="dl-main">${nameHtml(fullName(p), p.player.pos, "nm dl-name")}
        <span class="dl-meta">${posPill(p.player.pos)}<span>${escapeHtml(p.player.team || "FA")}</span>${whoHtml(ctx, p.user, "dl-who", false)}</span>
        <span class="dl-figs">${escapeHtml(DR.adp(p.adp_rank ?? "–"))}${state === "before" ? "" : ` · ${escapeHtml(figuresText(p, rookie))}`}</span>${fromHtml(p, ctx)}</span>
      <span class="dl-side"><span class="dc-pills">${pillsHtml(p, state)}</span>${graph}</span></li>`;
  };
  const mine = picks.filter((p) => !df.mgr || p.user === df.mgr).sort((a, b) => a.no - b.no);
  let list;
  if (df.mgr) list = `<h3 class="dl-h">${escapeHtml(DR.picksOfTitle(ctx.nameOf(df.mgr)))}</h3><ul class="dl-list">${mine.map(row).join("")}</ul>`;
  else list = Array.from({ length: rounds }, (_, i) => `<h3 class="dl-h">${escapeHtml(DR.round(i + 1))}</h3><ul class="dl-list">${mine.filter((p) => p.round === i + 1).map(row).join("")}</ul>`).join("");
  return `<div class="dr-phone">${map}${list}</div>`;
}

/* -- the head: pickers, the view switch, the legend and the explanations (4.14.10, 4.14.10.12) -------------------- */

function headHtml(v, ctx, D) {
  const { season, state, rookie, df, title } = v;
  const opt = (val, text, on) => `<option value="${escapeHtml(val)}"${on ? " selected" : ""}>${escapeHtml(text)}</option>`;
  const users = [...new Set(v.picks.map((p) => p.user).filter(Boolean))].sort((a, b) => ctx.nameOf(a).localeCompare(ctx.nameOf(b)));
  const legend = `<span class="dr-legend"><span>${escapeHtml(state === "before" ? DR.legendSteal : DR.legendAbove)}</span><span class="dr-ramp" aria-hidden="true">${[3, 2, 1, 0, -1, -2, -3].map((n) => `<i class="${shadeClass(n)}"></i>`).join("")}</span><span>${escapeHtml(state === "before" ? DR.legendReach : DR.legendBelow)}</span></span>`;
  const help = helpHtml("dr-tip-day", DR.helpDay, DR.helpDayShort, rookie ? DR.helpDayRookie : DR.helpDayRedraft)
    + (state === "before" ? "" : helpHtml("dr-tip-result", DR.helpResult, DR.helpResultShort, rookie ? DR.helpResultRookie : DR.helpResultRedraft)
      + helpHtml("dr-tip-gap", DR.helpGap, DR.helpGapShort, rookie ? DR.helpGapRookie : DR.helpGapRedraft));
  return `<div class="hx-top"><h2 class="hx-h" id="dr-title" data-state="${state}">${escapeHtml(title)}</h2><a class="hx-link dr-graded" href="${ctx.gradedHref}">${escapeHtml(DR.gradedLink)}</a></div>
    <div class="dr-tools">
      <label class="rb-select"><span class="rb-select-k">${escapeHtml(DR.draft)}</span><select data-filter="dseason">${seasonsOf(D).map((s) => opt(s, s, s === season)).join("")}</select></label>
      <label class="rb-select"><span class="rb-select-k">${escapeHtml(DR.manager)}</span><select data-filter="dmgr">${opt("", DR.everyone, !df.mgr)}${users.map((u) => opt(u, ctx.nameOf(u), df.mgr === u)).join("")}</select></label>
      <div class="rb-seg dr-views" role="group" aria-label="${escapeHtml(DR.viewLabel)}"><button type="button" data-dview="board" aria-pressed="${df.view !== "table"}">${escapeHtml(DR.board)}</button><button type="button" data-dview="table" aria-pressed="${df.view === "table"}">${escapeHtml(DR.table)}</button></div>
      ${legend}
    </div>
    <div class="dr-helps">${help}</div>`;
}

/* -- charts (4.14.10.6, 4.14.10.7) ------------------------------------------------------------------------------- */

function chartHtml(v, ctx) {
  if (v.state !== "earlier") return "";
  const by = new Map(v.picks.map((p) => [p.label, p]));
  const chosen = v.df.picks.map((l) => by.get(l)).filter((p) => p && p.track && p.track.length);
  const chips = chosen.map((p) => `<button type="button" class="ds-chip" data-unpick="${escapeHtml(p.label)}" aria-label="${escapeHtml(DR.remove(`${p.label} ${fullName(p)}`))}"><i style="background:${ctx.colourOf(p.user)}"></i>${escapeHtml(p.label)} ${escapeHtml(p.player.last)}<span aria-hidden="true">×</span></button>`).join("");
  const body = chosen.length
    ? `<div class="ds-chips">${chips}<button type="button" class="hx-link ds-clear" data-clearpicks>${escapeHtml(DR.clear)}</button></div>${picksChartSvg(chosen.map((p) => ({ pick: p, name: fullName(p), colour: ctx.colourOf(p.user) })), v.rules)}`
    : `<p class="rb-empty ds-hint">${escapeHtml(DR.selectHint)}</p>`;
  return `<h2 class="hx-h">${escapeHtml(DR.selected)}</h2>${v.df.full ? `<p class="ds-full" role="status">${escapeHtml(DR.selectFull)}</p>` : ""}${body}`;
}

function scatterHtml(v, ctx) {
  if (v.state === "before") return "";
  const pts = v.picks.filter((p) => !p.keeper && p.adp_diff != null && p.war_gap != null);
  if (!pts.length) return "";
  return `<h2 class="hx-h">${escapeHtml(DR.dayResult)}</h2><p class="dr-sub">${escapeHtml(v.rookie ? DR.axisResult : DR.axisResultSlot)}</p>
    ${scatterSvg(pts.map((p) => ({ pick: p, name: fullName(p), mgr: ctx.nameOf(p.user), colour: ctx.colourOf(p.user) })), v.rules, v.rookie)}`;
}

/* -- Managers in the draft (4.14.10.8) --------------------------------------------------------------------------- */

const bestHtml = (b) => (b ? `<span class="dmg-best">${escapeHtml(b.label)} ${nameHtml(`${b.player.first} ${b.player.last}`, b.player.pos, "nm")} <strong>${signed(b.war_gap, 1)}</strong></span>` : "–");
const count = (n) => `<td class="is-num${n ? "" : " is-none"}">${n || "–"}</td>`;

function managersHtml(v, ctx, summary) {
  const { state, rookie, season, rules } = v;
  const rows = [...summary].sort((a, b) => (b.war_gap_total ?? -99) - (a.war_gap_total ?? -99) || ctx.nameOf(a.user).localeCompare(ctx.nameOf(b.user)));
  const after = state !== "before";
  const body = rows.map((r) => `<tr data-uid="${escapeHtml(r.user)}"${v.df.mgr === r.user ? ' class="is-on"' : ""}>
      <th scope="row"><button type="button" class="tw-pick" data-dmgr-row="${escapeHtml(r.user)}" aria-pressed="${v.df.mgr === r.user}" aria-label="${escapeHtml(DR.picksOf(ctx.nameOf(r.user)))}">${whoHtml(ctx, r.user, "", false)}</button></th>
      <td class="is-num" data-col="picks">${r.picks}</td>${count(r.steals)}${count(r.reaches)}
      ${after ? `${count(r.hits)}${count(r.busts)}${count(r.unlucky)}<td class="dmg-total" data-col="total"><span class="dmg-chip ${shadeClass(shade(r.war_gap_total, rules.hit * 1.5))}">${signed(r.war_gap_total, 1)}</span></td><td class="is-num dmg-per" data-col="per">${signed(r.war_gap)}</td><td class="dmg-bestcell">${bestHtml(r.best)}</td>` : ""}</tr>`).join("");
  const th = (t, cls = "is-num") => `<th scope="col" class="${cls}">${escapeHtml(t)}</th>`;
  return `<h2 class="hx-h">${escapeHtml(DR.managersIn(season))}</h2>
    <table class="hs-table dmg-table${after ? "" : " is-before"}"><thead><tr><th scope="col">${escapeHtml(DR.manager)}</th>${th(DR.colPicks)}${th(DR.colSteals)}${th(DR.colReaches)}
      ${after ? `${th(DR.colHits)}${th(DR.colBusts)}${th(DR.colUnlucky)}${th(rookie ? DR.colTotal : DR.colTotalSlot, "dmg-total")}${th(DR.colPerPick, "is-num dmg-per")}${th(DR.colBest, "dmg-bestcell")}` : ""}</tr></thead><tbody>${body}</tbody></table>`;
}

/* -- draft classes (4.14.10.9) ------------------------------------------------------------------------------------- */

function classesHtml(D, ctx) {
  const classes = D.classes || [];
  if (!classes.length) return "";
  const max = Math.max(...classes.map((c) => Math.abs(c.gap))) || 1;
  const bars = classes.map((c) => {
    const half = (Math.abs(c.gap) / max) * 50;
    return `<li class="dk-row" data-class="${escapeHtml(c.season)}"><a class="dk-link" href="${ctx.draftHref({ draft: c.season })}" data-hx-nav aria-label="${escapeHtml(DR.openDraft(c.season))}">
      <strong class="dk-season">${escapeHtml(c.season)}</strong>
      <span class="hx-track dk-track"><span class="hx-axis"></span><span class="hx-fill ${c.gap >= 0 ? "is-up" : "is-down"}" style="left:${c.gap >= 0 ? 50 : 50 - half}%;width:${half}%"></span></span>
      <strong class="dk-v ${c.gap >= 0 ? "is-up" : "is-down"}">${signed(c.gap, 1)}</strong>
      <span class="dk-best">${escapeHtml(DR.classBest(c.best.label, `${c.best.player.first} ${c.best.player.last}`, signed(c.best.gap, 1)))}</span></a></li>`;
  }).join("");
  const seasons = classes.map((c) => c.season).sort();
  const bySeason = new Map(classes.map((c) => [c.season, c]));
  const users = [...new Set(classes.flatMap((c) => Object.keys(c.managers)))];
  const total = (u) => seasons.reduce((a, s) => a + ((bySeason.get(s).managers[u] || {}).gap || 0), 0);
  users.sort((a, b) => total(b) - total(a));
  const grid = users.map((u) => `<tr data-uid="${escapeHtml(u)}"><th scope="row">${whoHtml(ctx, u, "", false)}</th>${seasons.map((s) => {
    const m = bySeason.get(s).managers[u];
    return m ? `<td class="dk-cell ${shadeClass(shade(m.gap, 1.5))} is-shaded">${signed(m.gap, 1)}<small>${m.picks}</small></td>` : '<td class="dk-cell is-empty"></td>';
  }).join("")}<td class="is-num dk-all ${total(u) >= 0 ? "is-up" : "is-down"}">${signed(total(u), 1)}</td></tr>`).join("");
  return {
    ranked: `<h2 class="hx-h">${escapeHtml(DR.classes)}</h2><p class="dr-sub">${escapeHtml(DR.classesSub)}</p><ol class="dk-list">${bars}</ol>`,
    each: `<h2 class="hx-h">${escapeHtml(DR.eachClass)}</h2><p class="dr-sub">${escapeHtml(DR.eachClassSub)}</p>
      <div class="dt-scroll" tabindex="0" role="group" aria-label="${escapeHtml(DR.eachClass)}"><table class="hs-table dk-table"><thead><tr><th scope="col">${escapeHtml(DR.manager)}</th>${seasons.map((s) => `<th scope="col" class="dk-cell">${escapeHtml(s)}</th>`).join("")}<th scope="col" class="is-num">${escapeHtml(DR.colAll)}</th></tr></thead><tbody>${grid}</tbody></table></div>`,
  };
}

/* -- all drafts, redraft (4.14.10.10) and Keeper Eligible (4.14.10.11) ----------------------------------------------- */

function allDraftsHtml(D, ctx) {
  const rows = D.all_drafts || [];
  if (!rows.length) return "";
  const body = rows.map((r) => `<tr data-uid="${escapeHtml(r.user)}"><th scope="row">${whoHtml(ctx, r.user)}</th><td class="is-num">${r.picks}</td><td class="is-num">${signed(r.adp_diff, 1)}</td>
    <td class="is-num ${r.war_gap >= 0 ? "is-up" : "is-down"}" data-col="gap">${signed(r.war_gap)}</td>${count(r.hits)}${count(r.busts)}
    <td class="dmg-bestcell">${r.best ? escapeHtml(DR.bestOf(r.best.label, r.best.season, `${r.best.player.first} ${r.best.player.last}`)) : "–"}</td></tr>`).join("");
  const th = (t, cls = "is-num") => `<th scope="col" class="${cls}">${escapeHtml(t)}</th>`;
  return `<h2 class="hx-h">${escapeHtml(DR.allDrafts)}</h2><table class="hs-table dmg-table da-table"><thead><tr><th scope="col">${escapeHtml(DR.manager)}</th>${th(DR.colPicks)}${th(DR.colMeanAdp)}${th(DR.colMeanGap)}${th(DR.colHits)}${th(DR.colBusts)}${th(DR.colBest, "dmg-bestcell")}</tr></thead><tbody>${body}</tbody></table>`;
}

/* Keeper Eligible in the current site's format (owner 2026-11-30): Managers down, price rounds across, each
   eligible Player a chip in his position's colour; below 700 px one list per Manager. */
function keepersHtml(entry, ctx) {
  const ke = entry.keepers;
  if (!ke) return "";
  const rows = ke.rows || [];
  const rounds = Math.max(1, ...rows.flatMap((r) => (r.players || []).map((k) => k.price_round)));
  const cols = Array.from({ length: rounds }, (_, i) => i + 1);
  const chip = (k) => {
    const name = `${k.player.first} ${k.player.last}`.trim();
    const tip = (k.second_year ? DR.keeperTipKept : DR.keeperTip)(name, k.player.pos, k.player.team || "FA", k.drafted_round, k.price_round);
    return `<span class="dke-chip pos-${escapeHtml(String(k.player.pos || "").toLowerCase())}" title="${escapeHtml(tip)}" data-price="${k.price_round}"><span class="dke-name">${escapeHtml(name)}</span>${k.second_year ? `<span class="dke-kept" aria-label="${escapeHtml(DR.keptLabel)}">${escapeHtml(DR.keptMark)}</span>` : ""}</span>`;
  };
  const body = rows.map((r) => `<tr data-uid="${escapeHtml(r.user)}"><th scope="row" class="dke-mgr">${whoHtml(ctx, r.user, "", false)}</th>${cols.map((c) => `<td data-round="${c}">${(r.players || []).filter((k) => k.price_round === c).map(chip).join("")}</td>`).join("")}</tr>`).join("");
  const list = rows.map((r) => `<li class="dke-row" data-uid="${escapeHtml(r.user)}">${whoHtml(ctx, r.user, "dke-who", false)}<span class="dke-items">${
    (r.players || []).length ? r.players.map((k) => `<span class="dke-item"><b>${escapeHtml(DR.rd(k.price_round))}</b>${chip(k)}</span>`).join("") : `<span class="dke-none">${escapeHtml(DR.noKeepers)}</span>`}</span></li>`).join("");
  return `<div class="hx-top"><h2 class="hx-h">${escapeHtml(DR.keepers(ke.for_season))}</h2>${ke.final ? "" : `<span class="dke-open">${escapeHtml(DR.keepersNotFinal)}</span>`}</div>
    <div class="dt-scroll dke-wide" tabindex="0" role="group" aria-label="${escapeHtml(DR.keepersScroll)}"><table class="hs-table dke-matrix"><thead><tr><th scope="col" class="dke-mgr">${escapeHtml(DR.manager)}</th>${cols.map((c) => `<th scope="col">${escapeHtml(DR.rd(c))}</th>`).join("")}</tr></thead><tbody>${body}</tbody></table></div>
    <ul class="dke-rows">${list}</ul>`;
}

/* The tab's sections, by slot id (4.14.10); a league with no stored draft shows one line (4.14.10.15). */
export function draftsTabHtml(ctx) {
  const D = ctx.D;
  if (!D || !seasonsOf(D).length) return { empty: `<p class="rb-empty dr-none">${escapeHtml(DR.noDrafts)}</p>` };
  const season = draftOf(D, ctx.df);
  const entry = D.seasons[season];
  const rookie = isRookie(D);
  const picks = entry.picks || [];
  const state = stateOf(D, ctx.L, season);
  const v = {
    season, entry, rookie, picks, state, rules: D.rules, df: ctx.df,
    teams: (entry.slots || []).length || 12, rounds: Math.max(entry.rounds || 0, ...picks.map((p) => p.round)),
    seasons: (picks.find((p) => (p.track || []).length) || { track: [] }).track.map((t) => t.season),
    title: (rookie ? DR.titleRookie : DR.titleRedraft)(season),
  };
  const classes = rookie ? classesHtml(D, ctx) : "";
  return {
    head: headHtml(v, ctx, D),
    board: ctx.df.phone ? phoneHtml(v, ctx)
      : `<div class="dr-wide" data-view="${ctx.df.view === "table" ? "table" : "board"}">${ctx.df.view === "table" ? tableHtml(v, ctx) : boardHtml(v, ctx)}</div>`,
    chart: chartHtml(v, ctx),
    scatter: scatterHtml(v, ctx),
    managers: managersHtml(v, ctx, entry.summary || []),
    ranked: classes ? classes.ranked : "",
    each: classes ? classes.each : "",
    all: rookie ? "" : allDraftsHtml(D, ctx),
    keepers: keepersHtml(entry, ctx),
  };
}

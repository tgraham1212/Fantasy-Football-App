/* The Player profile's top bar and the Profile tab's six cards (player-profile 3.9.2 to 3.9.8; boards
   R11-PlayerProfile and PH-Players). Each function returns HTML from the Player's own file
   (site/data/<league>/players/p/<id>.json), which holds every number already worked out; nothing is
   calculated here beyond formatting and the stat totals of a Manager's stretch.

   ctx: { me, season, S (me.seasons[season]), nameOf, colourOf, phone (below 700 px), rows (below 1000 px), view, today }

   Fit (3.9.12): rows are grids whose text tracks shrink and wrap; numbers never wrap; a tier is a
   word, not a colour alone (3.9.4.1). */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { managerHtml } from "./names.js?v=__BUILD__";
import { helpHtml } from "./help.js?v=__BUILD__";
import { segHtml } from "./list.js?v=__BUILD__";
import { pillHtml } from "./players-awards.js?v=__BUILD__";
import { T } from "./player-text.js?v=__BUILD__";
import { medalSvg } from "./medals.js?v=__BUILD__";

export const DASH = "–";
const GROUPS = [["scoring", ["ppg", "floor", "ceiling", "consistency"]], ["value", ["war", "wpa"]], ["availability", ["weeks"]]];
const PCT_KEYS = new Set(["completion_pct", "fg_pct", "snap_share"]);
const COUNT_KEYS = new Set(["pass_touchdowns", "interceptions", "sacks_taken", "touchdowns", "fumbles", "fg_40_plus", "fg_50_plus", "def_interceptions", "fumbles_recovered", "def_touchdowns"]);
const f1 = (n) => Number(n).toFixed(1);
const f2 = (n) => Number(n).toFixed(2);
const f0 = (n) => String(Math.round(Number(n)));
const signed = (v, d) => { const t = Math.abs(v).toFixed(d); return Number(t) === 0 ? t : `${v < 0 ? "−" : "+"}${t}`; };
const or = (v, fn = (x) => x) => (v == null || v === "" ? DASH : fn(v));
const head = (title, extra = "") => `<div class="px-top"><h2 class="pf-h">${title}</h2>${extra}</div>`;
const kv = (k, v, cls = "") => `<div class="pf-kv${cls ? ` ${cls}` : ""}"><dt>${escapeHtml(k)}</dt><dd>${v}</dd></div>`;

export function mgrHtml(ctx, uid) {
  if (!uid) return `<span class="px-mgr is-free"><span class="px-mgr-n">${escapeHtml(T.freeAgent)}</span></span>`;
  return `<span class="px-mgr"><span class="px-tick" style="background:${ctx.colourOf(uid)}" aria-hidden="true"></span>${managerHtml(ctx.nameOf(uid), uid, "px-mgr-n")}</span>`;
}

export function ageOf(birth, today) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(birth || ""));
  if (!m) return null;
  const before = today.getMonth() + 1 < Number(m[2]) || (today.getMonth() + 1 === Number(m[2]) && today.getDate() < Number(m[3]));
  return today.getFullYear() - Number(m[1]) - (before ? 1 : 0);
}

const sizeText = (bio) => {
  const inches = Number(bio.height);
  return inches && bio.weight ? T.size(Math.floor(inches / 12), inches % 12, bio.weight) : null;
};
const expOf = (me) => (me.bio.rookie_season ? Math.max(1, Number(me.current) - Number(me.bio.rookie_season) + 1) : null);
export const slotText = (slot) => (slot == null ? null : T.slots[slot] || String(slot));
export const honourText = (h) => T.honourOf(h.season, T.honours[h.kind] || h.kind);
/* The Summary card's honours (3.9.5): one entry for each honour, its seasons together in two digits
   ("'21, '24 Championship MVP"), the entries in the order of the first season each was won. */
export function honourGroups(honours) {
  const groups = new Map();
  honours.forEach((h) => { if (!groups.has(h.kind)) groups.set(h.kind, []); groups.get(h.kind).push(String(h.season)); });
  return [...groups].map(([kind, seasons]) => ({ kind, seasons: [...new Set(seasons)].sort() }))
    .map((g, i) => ({ ...g, i })).sort((a, b) => a.seasons[0].localeCompare(b.seasons[0]) || a.i - b.i)
    .map((g) => T.honourYears(g.seasons.map((s) => `'${s.slice(-2)}`).join(", "), T.honours[g.kind] || g.kind));
}

function nowText(me) {
  const slot = me.now.slot;
  const where = slot == null ? null : T.slots[slot] ? T.slots[slot] : T.inLineup(slot);
  return [me.now.status || T.healthy, where].filter(Boolean).join(" · ");
}

/* -- top bar (3.9.2 to 3.9.2.3) --------------------------------------------------------------------------- */

export const SILHOUETTE = `<svg class="pf-ph" viewBox="0 0 96 96" aria-hidden="true"><circle cx="48" cy="36" r="17"/><path d="M12 96c0-22 16-34 36-34s36 12 36 34z"/></svg>`;
export const photoUrl = (me) => (me.position === "DEF" ? `https://sleepercdn.com/images/team_logos/nfl/${encodeURIComponent(String(me.team || "").toLowerCase())}.png`
  : `https://sleepercdn.com/content/nfl/players/thumb/${encodeURIComponent(me.id)}.jpg`);

export function topHtml(ctx) {
  const { me } = ctx;
  const age = ageOf(me.bio.birth_date, ctx.today);
  const exp = expOf(me);
  const facts = [me.team, age != null ? T.age(age) : null, sizeText(me.bio), exp ? T.exp(exp) : null].filter(Boolean);
  const medals = me.honours.map((h, i) => `<li><span class="pf-medal" role="img" data-honour="${escapeHtml(h.kind)}" aria-label="${escapeHtml(honourText(h))}" title="${escapeHtml(honourText(h))}">${medalSvg(h.kind, 32, i)}</span></li>`).join("");
  const own = me.manager ? `${mgrHtml(ctx, me.manager)}${me.team_name ? `<span class="pf-teamname">${escapeHtml(me.team_name)}</span>` : ""}` : mgrHtml(ctx, null);
  return `<div class="pf-band" style="background:${me.manager ? ctx.colourOf(me.manager) : "var(--mgr-former)"}"></div>
    <div class="pf-head">
      <span class="pf-photo${me.position === "DEF" ? " is-logo" : ""}"><img class="pf-img" src="${photoUrl(me)}" alt="" width="96" height="96" loading="lazy" decoding="async" data-photo>${SILHOUETTE}</span>
      <div class="pf-id">
        ${medals ? `<ul class="pf-medals" aria-label="${escapeHtml(T.medalsLabel)}">${medals}</ul>` : ""}
        <h1 class="pf-name">${escapeHtml(me.name)}</h1>
        <p class="pf-facts">${pillHtml(me.position)}${facts.map((t) => `<span>${escapeHtml(t)}</span>`).join("")}</p>
        <p class="pf-own">${own}</p>
      </div>
      <div class="pf-side">
        <p class="pf-now"><span class="pf-now-k">${escapeHtml(T.week(me.now.week + 1))}</span><strong class="${me.now.status ? "is-down" : ""}">${escapeHtml(nowText(me))}</strong></p>
        <div class="pf-find"><label class="visually-hidden" for="pf-q">${escapeHtml(T.find)}</label><input id="pf-q" type="search" autocomplete="off" placeholder="${escapeHtml(T.find)}" data-find><div class="pf-found" id="pf-found" hidden></div></div>
      </div>
    </div>`;
}

/* The search results under Find a Player: up to eight names holding the typed text (3.9.2.3). */
export function foundHtml(names, text, hrefOf) {
  const q = text.trim().toLowerCase();
  if (q.length < 2) return "";
  const hits = names.filter((n) => String(n.name).toLowerCase().includes(q)).slice(0, 8);
  if (!hits.length) return `<p class="pf-found-none">${escapeHtml(T.findNone)}</p>`;
  return `<ul class="pf-found-list">${hits.map((n) => `<li><a class="pf-found-a" href="${escapeHtml(hrefOf(n.id))}"><span class="pf-found-n">${escapeHtml(n.name)}</span>${pillHtml(n.position)}<span class="pf-found-t">${escapeHtml(n.team || "")}</span></a></li>`).join("")}</ul>`;
}

/* -- Personal Details (3.9.3, 3.9.3.1) ------------------------------------------------------------------------ */

function acquiredText(a) {
  if (!a) return null;
  if (a.kind === "draft") return T.acquired.draft(a.season, a.label);
  if (a.kind === "keeper") return T.acquired.keeper(a.season);
  return (a.kind === "trade" ? T.acquired.trade : T.acquired.pickup)(a.season, a.week);
}

export function detailsHtml(ctx) {
  const { me } = ctx;
  const age = ageOf(me.bio.birth_date, ctx.today);
  const exp = expOf(me);
  const born = me.bio.birth_date ? new Date(`${me.bio.birth_date}T12:00:00`).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" }) : null;
  const rows = [
    [T.d.age, or(age)], [T.d.born, or(born, escapeHtml)], [T.d.college, or(me.bio.college, escapeHtml)], [T.d.size, or(sizeText(me.bio), escapeHtml)],
    [T.d.team, or(me.team, escapeHtml)], [T.d.position, escapeHtml(T.posNames[me.position] || me.position)], [T.d.exp, or(exp, (n) => escapeHtml(T.exp(n)))],
    [T.d.manager, me.manager ? mgrHtml(ctx, me.manager) : DASH], [T.d.teamName, or(me.team_name, escapeHtml)], [T.d.acquired, or(acquiredText(me.acquired), escapeHtml)],
    [T.d.since, or(me.since, (s) => escapeHtml(T.since(s)))], [T.d.club, or(me.club && me.club.tier, (t) => escapeHtml(T.club[t] || t))],
  ];
  const body = `<dl class="pf-dl">${rows.map(([k, v]) => kv(k, v)).join("")}</dl>`;
  if (ctx.phone) return `<details class="pf-card pf-details" data-card="details"><summary class="pf-sum"><span class="pf-h">${escapeHtml(T.details)}</span><span class="pf-chev" aria-hidden="true">▾</span></summary>${body}</details>`;
  return `<article class="pf-card pf-c-details" data-card="details">${head(escapeHtml(T.details))}${body}</article>`;
}

/* -- Fantasy Ratings (3.9.4 to 3.9.4.4) -------------------------------------------------------------------------- */

const ratingValue = (k, v, S) => (v == null ? DASH : k === "weeks" ? T.weeksOf(v, S.scored) : k === "ppg" || k === "floor" || k === "ceiling" ? f1(v) : k === "wpa" ? signed(v, 3) : f2(v));

function barHtml(pct, tier, label) {
  return `<span class="px-bar pf-bar tier-${tier}" role="img" aria-label="${escapeHtml(label)}"><span style="width:${Math.max(2, pct).toFixed(1)}%"></span></span>`;
}

export function ratingsHtml(ctx) {
  const { me, S } = ctx;
  const rows = S.ratings.rows;
  const rated = rows.ppg && rows.ppg.p != null;
  const pos = T.posPlural[me.position] || me.position;
  const groups = GROUPS.map(([g, keys]) => {
    const body = keys.filter((k) => rows[k]).map((k) => {
      const r = rows[k];
      const label = helpHtml(`pf-tip-${k}`, T.r[k], T.r[k], T.rHelp[k] + (rated ? T.pool(S.ratings.pool, pos) : ""));
      const tier = r.tier ? T.tiers[r.tier] : "";
      return `<div class="pf-rrow${r.p == null ? " is-bare" : ""}" data-rating="${k}"><span class="pf-rk">${label}</span><span class="pf-rv">${escapeHtml(ratingValue(k, r.v, S))}</span>${
        r.p == null ? "" : `${barHtml(r.p, r.tier, T.pctOf(T.r[k], f0(r.p), tier))}<span class="pf-tier tier-${r.tier}">${escapeHtml(tier)}</span>`}</div>`;
    }).join("");
    return body ? `<h3 class="pf-group">${escapeHtml(T.groups[g])}</h3>${body}` : "";
  }).join("");
  return `<article class="pf-card pf-c-ratings" data-card="ratings">${head(escapeHtml(T.ratings(ctx.season)))}${groups}${rated ? "" : `<p class="pf-note">${escapeHtml(T.tooFew)}</p>`}</article>`;
}

/* -- Summary and In a Sentence (3.9.5, 3.9.5.1) ------------------------------------------------------------------- */

export function sentenceText(ctx) {
  const { me, S } = ctx;
  const now = S.status !== "final";
  return S.facts.map((f, i) => {
    const who = i === 0 ? me.name : me.position === "DEF" ? T.theDefence : T.he;
    const nums = { ...f, war: f.war != null ? f2(f.war) : null, pos: T.posPlural[me.position] || me.position, award: T.honours[f.kind] || f.kind,
      change: f.change != null ? f2(f.change) : null, ppg: f.ppg != null ? f1(f.ppg) : DASH, rank: `${me.position}${f.pos_rank}` };
    return (T.fact[f.rule] || T.fact.line)(who, now, nums);
  }).join(" ");
}

export function summaryHtml(ctx) {
  const { me, S } = ctx;
  const mine = me.honours;
  const grade = me.draft && me.draft.grade ? T.grades[me.draft.grade] || me.draft.grade : null;
  const rows = [
    [T.s.war(ctx.season), `<strong class="${S.war >= 0 ? "is-up" : "is-down"}">${escapeHtml(f2(S.war))}</strong>`],
    [T.s.rank, escapeHtml(T.rankOf(S.rank, S.of))], [T.s.posRank, escapeHtml(`${me.position}${S.pos_rank}`)],
    [T.s.mvp, S.mvp ? escapeHtml(T.mvpOf(S.mvp.rank, f2(S.mvp.score))) : DASH], [T.s.career, escapeHtml(f2(me.career_war))], [T.s.draft, or(grade, escapeHtml)],
  ];
  const chips = mine.length ? `<ul class="pf-chips">${honourGroups(mine).map((text) => `<li class="pf-chip">${escapeHtml(text)}</li>`).join("")}</ul>` : `<p class="pf-note">${escapeHtml(T.noHonours)}</p>`;
  return `<article class="pf-card pf-c-summary" data-card="summary">${head(escapeHtml(T.summary))}<dl class="pf-dl is-big">${rows.map(([k, v]) => kv(k, v)).join("")}</dl>
    <h3 class="pf-group">${escapeHtml(T.honoursHead)}</h3>${chips}<h3 class="pf-group">${escapeHtml(T.sentenceHead)}</h3><p class="pf-sentence">${escapeHtml(sentenceText(ctx))}</p></article>`;
}

/* -- Percentile Rankings (3.9.6) ------------------------------------------------------------------------------------ */

export const nflValue = (k, v) => (v == null ? DASH : PCT_KEYS.has(k) ? `${Math.round(v * 100)}%` : COUNT_KEYS.has(k) ? f0(v) : f1(v));

export function nflHtml(ctx) {
  const { me, S } = ctx;
  const rows = S.nfl.rows || [];
  const pos = T.posPlural[me.position] || me.position;
  const title = helpHtml("pf-tip-nfl", T.nfl(ctx.season), T.nfl(ctx.season), T.nflHelp(S.nfl.pool, pos));
  const body = rows.some((r) => r.v != null) ? rows.map((r) => {
    const label = T.n[r.k] || r.k, value = nflValue(r.k, r.v);
    const tier = r.p == null ? null : r.p >= 67 ? "strong" : r.p >= 34 ? "average" : "weak";
    return `<div class="pf-nrow${r.p == null ? " is-bare" : ""}" data-nfl="${r.k}"><span class="pf-nk">${escapeHtml(label)}</span><span class="pf-rv">${escapeHtml(value)}</span>${
      r.p == null ? "" : `${barHtml(r.p, tier, T.nflOf(label, value, f0(r.p)))}<span class="pf-pct">${f0(r.p)}</span>`}</div>`;
  }).join("") : `<p class="pf-note">${escapeHtml(T.noNfl)}</p>`;
  return `<article class="pf-card pf-c-nfl" data-card="nfl"><div class="px-top"><h2 class="pf-h">${title}</h2></div>${body}</article>`;
}

/* -- Status and Health (3.9.7, 3.9.7.1) ----------------------------------------------------------------------------- */

export function healthHtml(ctx) {
  const { me, S } = ctx;
  const seasons = Object.keys(me.seasons).sort();
  const count = (list, ...states) => list.filter((s) => states.includes(s)).length;
  const all = seasons.flatMap((s) => me.seasons[s].log.map((l) => l.state));
  const mine = S.log.map((l) => l.state);
  const poss = (list) => count(list, "play", "q", "out", "ir");
  const rows = [
    [T.h.status, `<strong class="${me.now.status ? "is-down" : "is-up"}">${escapeHtml(me.now.status || T.healthy)}</strong>`],
    [T.h.missed(ctx.season), escapeHtml(T.missedOf(count(mine, "out", "ir"), poss(mine)))], [T.h.missedAll, escapeHtml(T.missedOf(count(all, "out", "ir"), poss(all)))],
    [T.h.ir, String(count(all, "ir"))], [T.h.q, String(count(all, "q"))],
  ];
  const most = Math.max(...seasons.map((s) => me.seasons[s].log.length), 1);
  const grid = seasons.map((s) => `<div class="pf-hrow" role="group" tabindex="0" data-hrow="${s}" aria-label="${escapeHtml(T.healthRow(s))}"><span class="pf-hy">${s}</span><span class="pf-sqs" style="--weeks:${most}">${
    me.seasons[s].log.map((l) => `<span class="pf-sq is-${l.state || "none"}" role="img" data-sq="${s}-${l.w}" aria-label="${escapeHtml(T.square(s, l.w, T.states[l.state]))}"></span>`).join("")}</span></div>`).join("");
  const key = ["play", "q", "out", "ir", ""].map((k) => `<li><span class="pf-sq is-${k || "none"}" aria-hidden="true"></span>${escapeHtml(T.states[k])}</li>`).join("");
  return `<article class="pf-card pf-c-health" data-card="health"><div class="px-top"><h2 class="pf-h">${helpHtml("pf-tip-health", T.health, T.health, T.healthHelp)}</h2></div>
    <dl class="pf-dl">${rows.map(([k, v]) => kv(k, v)).join("")}</dl><div class="pf-hgrid">${grid}</div><ul class="pf-hkey">${key}</ul><p class="pc-read pf-hread" data-hread aria-live="polite">${escapeHtml(T.healthHint)}</p></article>`;
}

/* -- Stats (3.9.8 to 3.9.8.2) ----------------------------------------------------------------------------------------- */

const LONGEST = new Set(["fgm_lng"]);
const played = (l) => l.state === "play" || l.state === "q";

/* The stat totals of one Manager's stretch, from the season's game lines. */
function stretchTotals(log, uid, cols) {
  const out = new Array(cols.length).fill(0);
  for (const l of log) {
    if (!played(l) || (l.mgr || null) !== uid) continue;
    (l.st || []).forEach((v, i) => { out[i] = LONGEST.has(cols[i]) ? Math.max(out[i], v) : out[i] + v; });
  }
  return out;
}

export function seasonRows(me) {
  const out = [];
  for (const s of Object.keys(me.seasons).sort().reverse()) {
    const S = me.seasons[s];
    const leads = new Set(S.leads || []);          /* marked on the row that stands for the whole season (3.9.8.4) */
    S.rows.forEach((r, i) => out.push({ season: s, first: i === 0, mgr: r.manager, games: r.games, starts: r.starts, ppg: r.games ? r.points / r.games : null, points: r.points, war: r.war,
      rank: `${me.position}${S.pos_rank}`, st: S.rows.length === 1 ? S.totals : stretchTotals(S.log, r.manager, me.columns), leads: S.rows.length === 1 ? leads : new Set() }));
    /* a season on two or more rosters (or part of it as a free agent) ends with its total (3.9.8.3) */
    if (S.rows.length > 1) out.push({ season: s, first: false, total: true, games: S.games, starts: S.rows.reduce((t, r) => t + r.starts, 0), ppg: S.ppg, points: S.points, war: S.war, rank: "", st: S.totals, leads });
  }
  return out;
}

export function recentGames(me, n = 3) {
  const out = [];
  for (const s of Object.keys(me.seasons).sort().reverse()) {
    for (const l of [...me.seasons[s].log].reverse()) if (played(l) && out.length < n) out.push({ ...l, season: s });
  }
  return out;
}

export function lineSlot(l, T_ = T) {
  if (!l.mgr) return T_.freeAgent;
  if (l.slot) return slotText(l.slot);
  return l.started ? T_.slots.started : T_.slots.bench;
}

const th = (text, long, cls = "") => `<th scope="col" class="${cls}"${long ? ` title="${escapeHtml(long)}"` : ""}>${long ? `<abbr title="${escapeHtml(long)}">${escapeHtml(text)}</abbr>` : escapeHtml(text)}</th>`;
const td = (text, cls = "") => `<td class="${cls}">${text}</td>`;
export const statCells = (st) => st.map((v) => td(f0(v))).join("");
export const statHeads = (me) => me.columns.map((k) => th(T.col[k] || k, "")).join("");
export const statPairs = (me, st, more = [], leads = null, what = "") => `<dl class="pf-line" aria-label="${escapeHtml(T.statLine)}">${me.columns.map((k, i) => `<div><dt>${escapeHtml(T.col[k] || k)}</dt><dd>${
  leads && leads.has(k) ? `<strong class="pf-lead" data-lead title="${escapeHtml(what)}">${f0(st[i] || 0)}</strong>` : f0(st[i] || 0)}</dd></div>`).join("")}${
  more.map(([k, v]) => `<div><dt>${escapeHtml(k)}</dt><dd>${escapeHtml(v)}</dd></div>`).join("")}</dl>`;

/* A value he led his position in that season: blue and bold, and said in its tooltip (3.9.8.4). */
const led = (text, on, what) => (on ? `<strong class="pf-lead" data-lead title="${escapeHtml(what)}">${text}</strong>` : text);
const leadCells = (me, r, what) => r.st.map((v, i) => td(led(f0(v), r.leads.has(me.columns[i]), what))).join("");
const leadNote = (me) => `<p class="pf-note pf-leadnote"><strong class="pf-lead">${escapeHtml(T.leadMark)}</strong> ${escapeHtml(T.leadNote(T.posPlural[me.position] || me.position))}</p>`;

/* The phone rows' column names, in the rows' own grid. */
export const listHead = (labels) => `<div class="pf-lsum pf-lhead" aria-hidden="true">${labels.map((t, i) => `<span class="pf-l${i + 1}">${escapeHtml(t)}</span>`).join("")}</div>`;

function seasonsTable(ctx) {
  const { me } = ctx;
  const rows = seasonRows(me);
  const what = T.leadTip(T.posPlural[me.position] || me.position);
  if (ctx.rows) {
    return `<div class="pf-list">${listHead([T.c.season, T.c.manager, T.c.g, T.c.ppg, T.c.war])}${rows.map((r) => `<details class="pf-lrow${r.total ? " is-total" : ""}" data-srow="${r.season}"${r.total ? " data-total" : ""}><summary class="pf-lsum"><span class="pf-l1">${r.first ? r.season : ""}</span><span class="pf-l2">${r.total ? escapeHtml(T.total) : mgrHtml(ctx, r.mgr)}</span>
      <span class="pf-l3">${r.games}</span><span class="pf-l4">${r.ppg == null ? DASH : led(f1(r.ppg), r.leads.has("ppg"), what)}</span><span class="pf-l5">${led(f2(r.war), r.leads.has("war"), what)}</span></summary>${statPairs(me, r.st, [], r.leads, what)}</details>`).join("")}</div>${leadNote(me)}`;
  }
  return `<table class="pf-table" data-table="seasons"><thead><tr>${th(T.c.season, "", "pf-t-l")}${th(T.c.manager, "", "pf-t-l pf-t-mgr")}${th(T.c.g, T.cLong.g)}${th(T.c.gs, T.cLong.gs)}${th(T.c.ppg, T.cLong.ppg)}${th(T.c.pts, T.cLong.pts)}${statHeads(me)}${th(T.c.war, "")}${th(T.c.rank, "")}</tr></thead>
    <tbody>${rows.map((r) => `<tr data-srow="${r.season}"${r.total ? ' class="is-total" data-total' : ""}>${td(r.first ? `<strong>${r.season}</strong>` : "", "pf-t-l")}${td(r.total ? escapeHtml(T.total) : mgrHtml(ctx, r.mgr), "pf-t-l pf-t-mgr")}${td(r.games)}${td(r.starts)}${td(r.ppg == null ? DASH : led(f1(r.ppg), r.leads.has("ppg"), what))}${td(led(f1(r.points), r.leads.has("points"), what))}${leadCells(me, r, what)}${
      td(led(f2(r.war), r.leads.has("war"), what))}${td(r.first ? escapeHtml(r.rank) : "")}</tr>`).join("")}</tbody></table>${leadNote(me)}`;
}

function gamesTable(ctx) {
  const { me } = ctx;
  const games = recentGames(me);
  if (!games.length) return `<p class="pf-note">${escapeHtml(T.noGames)}</p>`;
  const anyWpa = games.some((g) => g.wpa != null);
  if (ctx.rows) {
    return `<div class="pf-list">${listHead([T.c.week, T.c.opp, T.c.slot, T.c.pts, anyWpa ? T.c.wpa : ""])}${games.map((g) => `<details class="pf-lrow"><summary class="pf-lsum"><span class="pf-l1">${escapeHtml(T.week(g.w))}</span><span class="pf-l2">${escapeHtml(g.opp || DASH)}</span>
      <span class="pf-l3">${escapeHtml(lineSlot(g))}</span><span class="pf-l4"><strong>${f1(g.pts)}</strong></span><span class="pf-l5">${g.wpa == null ? "" : signed(g.wpa, 3)}</span></summary>${statPairs(me, g.st)}</details>`).join("")}</div>`;
  }
  return `<table class="pf-table" data-table="games"><caption class="visually-hidden">${escapeHtml(T.recent)}</caption><thead><tr>${th(T.c.week, "", "pf-t-l")}${th(T.c.opp, T.cLong.opp, "pf-t-l")}${th(T.c.slot, "", "pf-t-l")}${th(T.c.pts, T.cLong.pts)}${statHeads(me)}${anyWpa ? th(T.c.wpa, "") : ""}</tr></thead>
    <tbody>${games.map((g) => `<tr>${td(escapeHtml(T.weekOf(g.w, g.season)), "pf-t-l")}${td(escapeHtml(g.opp || DASH), "pf-t-l")}${td(escapeHtml(lineSlot(g)), "pf-t-l")}${td(`<strong>${f1(g.pts)}</strong>`)}${statCells(g.st)}${
      anyWpa ? td(g.wpa == null ? DASH : `<span class="${g.wpa >= 0 ? "is-up" : "is-down"}">${signed(g.wpa, 3)}</span>`) : ""}</tr>`).join("")}</tbody></table>`;
}

export function statsHtml(ctx) {
  const view = ctx.view === "games" ? "games" : "seasons";
  const seg = segHtml(T.viewLabel, [["data-pview", "seasons", T.views.seasons, view === "seasons"], ["data-pview", "games", T.views.games, view === "games"]], "pf-view");
  return `<article class="pf-card pf-c-stats" data-card="stats">${head(escapeHtml(T.stats), seg)}${view === "games" ? gamesTable(ctx) : seasonsTable(ctx)}</article>`;
}

export { f1, f2, f0, signed, th, td };

/* Preseason Grades at /next/ (season-page 1.6.7.1 to 1.6.7.1.7, board R17-PreseasonGrades; docs/next-site.md,
   docs/preseason.md). One season's preseason Forecast for the shown league: a table sorted by title share, its
   headers sorting it, with bars for the three shares and the finish in medal colours. A grade explains itself on
   hover, focus or tap (no key under the table). Redraft seasons add Draft Strength. Below 700 px the table
   becomes a list ordered by a Sort control. Every figure comes from data/<league>/preseason.json
   (src/ffapp/preseason.py); this page only draws. */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { escapeHtml, textTone } from "./week-util.js?v=__BUILD__";
import { helpHtml, wireHelp } from "./help.js?v=__BUILD__";
import { gradePill } from "./season-tables.js?v=__BUILD__";
import "./names.js?v=__BUILD__";   /* Manager names become links to their club page at 700 px and wider (9.9.11) */

const GRADE_ORDER = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D", "D-", "F"];
const FIRST_DIR = { grade: "desc", manager: "asc", title: "desc", playoffs: "desc", last: "desc", record: "desc", ppg: "desc", strength: "asc", saved: "desc", finish: "asc" };

const P = {
  title: (y) => /*copy:NX-1682*/`${y} Preseason Grades`,
  seasons: /*copy:NX-1683*/"Season",
  leadFinal: /*copy:NX-1684*/"Made once, when the draft was complete: each Manager's Forecast for the season ahead, from 10,000 simulated seasons of the drafted rosters, and where each one finished.",
  leadOpen: /*copy:NX-1685*/"Made once, when the draft was complete: each Manager's Forecast for the season ahead, from 10,000 simulated seasons of the drafted rosters. Finish fills in when the season ends;",
  leadOpenLink: /*copy:NX-1686*/"the Season page shows how each Manager has moved since.",
  grade: /*copy:NX-1687*/"Grade",
  manager: /*copy:NX-1688*/"Manager",
  titleCol: /*copy:NX-1689*/"Title",
  playoffs: /*copy:NX-1690*/"Playoffs",
  last: /*copy:NX-1691*/"Last Place",
  record: /*copy:NX-1692*/"Forecast Record",
  ppg: /*copy:NX-1693*/"Points a Week",
  strength: /*copy:NX-1694*/"Draft Strength",
  saved: /*copy:NX-1695*/"Wins Saved",
  finish: /*copy:NX-1696*/"Finish",
  recordHelp: /*copy:NX-1697*/"The mean wins and losses over the 10,000 simulated seasons.",
  savedHelp: /*copy:NX-1698*/"The Forecast wins a team's bench saves over the season: in every simulated week any Player can miss the game at his position's injury rate (about 1 in 10), and the best healthy bench Player fills in.",
  strengthHelp: /*copy:NX-1699*/"Each team's rank by its preseason points a week: its draft on paper.",
  band: {
    A: /*copy:NX-1700*/"Title Contender, a title share of 15% or more",
    B: /*copy:NX-1701*/"Playoff Team, a playoffs share of 65% or more, or a title share of 11% or more",
    C: /*copy:NX-1702*/"Playoff Bubble, a playoffs share of 35% to 65%",
    D: /*copy:NX-1703*/"Unlikely Playoffs, a playoffs share under 35%",
    F: /*copy:NX-1704*/"Last Place, a last-place share of 20% or more",
  },
  gradeTip: (g, band) => /*copy:NX-1705*/`${g} is a ${band}.`,
  plusMinus: /*copy:NX-1706*/" A plus or minus marks a team near the top or bottom of its band.",
  sortLabel: /*copy:NX-1707*/"Sort",
  sortOn: (label) => /*copy:NX-1708*/`Sort by ${label}`,
  sortedBy: (label, dir) => /*copy:NX-1709*/`Sorted by ${label}, ${dir === "asc" ? "lowest" : "highest"} first; press to reverse`,
  aWeek: (ppg) => /*copy:NX-1710*/`${ppg} a week`,
  forecast: (w, l) => /*copy:NX-1711*/`Forecast ${w}–${l}`,
  none: /*copy:NX-1712*/"Preseason Grades are not available for this league yet: its preseason file has not been built.",
};

const page = { key: null, file: null, sort: { key: "title", dir: "desc" } };
let helpWired = false;
let tipSeq = 0;

const ordinal = (n) => `${n}${n % 100 >= 11 && n % 100 <= 13 ? "th" : ({ 1: "st", 2: "nd", 3: "rd" }[n % 10] || "th")}`;
const pct = (p) => `${Math.round((p || 0) * 100)}%`;
const signed = (x) => `${x > 0 ? "+" : x < 0 ? "−" : ""}${Math.abs(x).toFixed(2)}`;
const params = () => new URLSearchParams(location.search);

function people(snap) {
  const teams = new Map((snap.leagueData.teams || []).map((t) => [String(t.user_id), t]));
  const known = (page.file && page.file.managers) || {};
  const nameOf = (u) => (teams.get(String(u)) || {}).display_name || (known[u] && known[u].name) || "–";
  const toneOf = (u) => textTone((teams.get(String(u)) || {}).colour);
  return { nameOf, html: (u) => `<span class="sd-name" data-manager="${escapeHtml(u)}" style="color:${toneOf(u)}">${escapeHtml(nameOf(u))}</span>` };
}

/* The grade pill as a control that explains its band (1.6.7.1.4). */
function gradeHtml(g) {
  if (!g) return "";
  const id = `pg-tip-${++tipSeq}`;
  const text = P.gradeTip(g, P.band[g.charAt(0)] || "") + (g.length > 1 ? P.plusMinus : "");
  return `<span class="tx-helpwrap pg-grade"><button type="button" class="tx-help" data-help aria-describedby="${id}">${gradePill(g)}</button><span class="tx-tip" id="${id}" role="tooltip">${escapeHtml(text)}</span></span>`;
}

function shareHtml(p, kind) {
  const w = Math.max(0, Math.min(1, p || 0)) * 100;
  return `<span class="pg-share"><span>${pct(p)}</span><span class="pg-track${kind === "last" ? " is-short" : ""}" aria-hidden="true"><span class="pg-fill${kind === "title" ? " is-title" : kind === "last" ? " is-last" : ""}" style="width:${w.toFixed(1)}%"></span></span></span>`;
}

function finishHtml(f, final) {
  if (!final) return "";
  if (f == null) return `<span class="pg-none">–</span>`;
  return f <= 3 ? `<span class="pg-medal is-${f}">${ordinal(f)}</span>` : ordinal(f);
}

function value(t, key, who) {
  switch (key) {
    case "grade": return GRADE_ORDER.length - GRADE_ORDER.indexOf(t.grade);
    case "manager": return who.nameOf(t.user).toLowerCase();
    case "record": return t.wins;
    case "strength": return t.draft_strength;
    case "saved": return t.wins_saved;
    default: return t[key];
  }
}

function sorted(teams, who) {
  const { key, dir } = page.sort;
  const k = dir === "asc" ? 1 : -1;
  return [...teams].sort((a, b) => {
    const x = value(a, key, who), y = value(b, key, who);
    if (x == null && y == null) return b.title - a.title;
    if (x == null) return 1;
    if (y == null) return -1;
    const c = typeof x === "string" ? x.localeCompare(y) : x - y;
    return c * k || b.title - a.title;
  });
}

function head(key, label, cls = "is-num", help = "") {
  const s = page.sort;
  const on = s.key === key;
  const name = on ? P.sortedBy(label, s.dir) : P.sortOn(label);
  const btn = `<button type="button" class="sd-sort" data-sort="${key}" aria-label="${escapeHtml(name)}"><span>${escapeHtml(label)}</span>${on ? `<span class="sd-arrow" aria-hidden="true">${s.dir === "asc" ? "▲" : "▼"}</span>` : ""}</button>`;
  return `<th scope="col" class="${cls}${on ? " is-sort" : ""}" data-col="${key}"${on ? ` aria-sort="${s.dir === "asc" ? "ascending" : "descending"}"` : ""}>${btn}${help}</th>`;
}

function tableHtml(teams, final, redraft, who) {
  const help = (key, text, label) => helpHtml(`pg-h-${key}`, "", "", text, label);
  const heads = head("grade", P.grade, "") + head("manager", P.manager, "sd-mgr") + head("title", P.titleCol) + head("playoffs", P.playoffs)
    + head("last", P.last) + head("record", P.record, "is-num", help("record", P.recordHelp, P.record)) + head("ppg", P.ppg)
    + (redraft ? head("strength", P.strength, "is-num", help("strength", P.strengthHelp, P.strength)) : "")
    + head("saved", P.saved, "is-num", help("saved", P.savedHelp, P.saved)) + head("finish", P.finish);
  const rows = teams.map((t) => `<tr data-user="${escapeHtml(t.user)}"><td data-col="grade">${gradeHtml(t.grade)}</td><th scope="row" class="sd-mgr">${who.html(t.user)}</th>
    <td class="is-num" data-col="title">${shareHtml(t.title, "title")}</td><td class="is-num" data-col="playoffs">${shareHtml(t.playoffs)}</td><td class="is-num" data-col="last">${shareHtml(t.last, "last")}</td>
    <td class="is-num" data-col="record">${t.wins.toFixed(1)}–${t.losses.toFixed(1)}</td><td class="is-num" data-col="ppg">${t.ppg.toFixed(1)}</td>
    ${redraft ? `<td class="is-num" data-col="strength">${t.draft_strength == null ? "–" : ordinal(t.draft_strength)}</td>` : ""}
    <td class="is-num" data-col="saved">${signed(t.wins_saved)}</td><td class="is-num" data-col="finish">${finishHtml(t.finish, final)}</td></tr>`).join("");
  return `<div class="sd-frame pg-table"><div class="sd-scroll"><table class="sd-table" id="pg-table"><thead><tr>${heads}</tr></thead><tbody>${rows}</tbody></table></div></div>`;
}

function listHtml(teams, final, redraft, who) {
  const keys = ["title", "playoffs", "last", "record", "ppg", ...(redraft ? ["strength"] : []), "saved", "finish", "grade", "manager"];
  const label = { title: P.titleCol, playoffs: P.playoffs, last: P.last, record: P.record, ppg: P.ppg, strength: P.strength, saved: P.saved, finish: P.finish, grade: P.grade, manager: P.manager };
  const options = keys.map((k) => `<option value="${k}"${k === page.sort.key ? " selected" : ""}>${escapeHtml(label[k])}</option>`).join("");
  const rows = teams.map((t) => `<li class="pg-row" data-user="${escapeHtml(t.user)}">${gradeHtml(t.grade)}${who.html(t.user)}<span class="pg-fin">${finishHtml(t.finish, final)}</span>
    <span class="pg-facts"><span>${escapeHtml(P.titleCol)} <b class="is-title">${pct(t.title)}</b></span><span>${escapeHtml(P.playoffs)} <b>${pct(t.playoffs)}</b></span>
    <span>${escapeHtml(P.forecast(t.wins.toFixed(1), t.losses.toFixed(1)))}</span><span>${escapeHtml(P.aWeek(t.ppg.toFixed(1)))}</span></span></li>`).join("");
  return `<div class="pg-sortbar"><label for="pg-sort">${escapeHtml(P.sortLabel)}</label><select id="pg-sort">${options}</select></div>
    <ul class="pg-list sd-frame" id="pg-list">${rows}</ul>`;
}

function draw(snap) {
  const el = document.getElementById("sd-page");
  const D = page.file;
  if (!D || !D.seasons || !Object.keys(D.seasons).length) {
    el.innerHTML = `<p class="sd-empty">${escapeHtml(P.none)}</p>`;
    return;
  }
  tipSeq = 0;
  const seasons = Object.keys(D.seasons).sort();
  const asked = params().get("season");
  const year = D.seasons[asked] ? asked : String(D.seasons[D.latest] ? D.latest : seasons[seasons.length - 1]);
  const season = D.seasons[year];
  const final = !!season.final;
  const redraft = season.teams.some((t) => t.draft_strength != null);
  const who = people(snap);
  const teams = sorted(season.teams, who);
  document.getElementById("sd-back").href = withLeague(`season.html?season=${year}`);
  const links = seasons.map((s) => `<a class="sd-year" href="${escapeHtml(withLeague(`preseason.html?season=${s}`))}"${s === year ? ' aria-current="page"' : ""}>${s}</a>`).join("");
  const lead = final ? escapeHtml(P.leadFinal)
    : `${escapeHtml(P.leadOpen)} <a href="${escapeHtml(withLeague(`season.html?season=${year}`))}" id="pg-season-link">${escapeHtml(P.leadOpenLink)}</a>`;
  el.innerHTML = `<div class="sd-head"><h1 class="page-title" id="sd-title">${escapeHtml(P.title(year))}</h1><nav class="sd-years" aria-label="${escapeHtml(P.seasons)}">${links}</nav></div>
    <div class="sd-bar"><p class="sd-lead" id="sd-lead">${lead}</p></div>
    ${tableHtml(teams, final, redraft, who)}${listHtml(teams, final, redraft, who)}`;
  document.body.dataset.preseasonReady = "1";
}

let last = null;
async function load(snap) {
  last = snap;
  const key = snap.league.key;
  if (page.key !== key) {
    page.key = key;
    const entry = ((snap.index.leagues || []).find((l) => l.key === key) || {}).preseason;
    page.file = entry && entry.file ? await fetchData(`data/${entry.file}`).catch(() => null) : null;
  }
  if (!helpWired) { wireHelp(); helpWired = true; }
  draw(snap);
}

function setSort(key, toggle) {
  const cur = page.sort;
  page.sort = toggle && cur.key === key ? { key, dir: cur.dir === "asc" ? "desc" : "asc" } : { key, dir: FIRST_DIR[key] };
}

document.addEventListener("click", (e) => {
  const s = e.target.closest("[data-sort]");
  if (!s || !last) return;
  setSort(s.dataset.sort, true);
  draw(last);
  document.querySelector(`[data-sort="${s.dataset.sort}"]`).focus();
});
document.addEventListener("change", (e) => {
  if (e.target.id !== "pg-sort" || !last) return;
  setSort(e.target.value, false);
  draw(last);
  document.getElementById("pg-sort").focus();
});

onShell((snap) => { load(snap); });

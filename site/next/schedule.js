/* Strength of Schedule at /next/ (season-page 1.6.4.1 to 1.6.4.1.8, board R18-ScheduleStrength; docs/next-site.md,
   docs/strength-of-schedule.md). One season of the shown league, in two views:
     Weekly Ranks   each Manager's opponents' rank by points, week by week; Season and Played average them
     Schedule Swap  each Manager's wins with every Manager's schedule, their own ringed in gold
   Every figure comes from data/<league>/schedule.json (src/ffapp/schedule_strength.py); this page only draws.
   The address names the season and view (?season=2024&view=swap). Below 700 px each table scrolls inside its
   box with the Manager column pinned, and only the rank and one summary column stand before the cells. */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { escapeHtml, textTone } from "./week-util.js?v=__BUILD__";
import "./names.js?v=__BUILD__";   /* Manager names become links to their club page at 700 px and wider (9.9.11) */

const PHONE = matchMedia("(max-width: 699.98px)");
const FIRST_DIR = { rank: "asc", season: "asc", played: "asc", own: "desc", avg: "desc", index: "desc" };   /* hardest first */

const S = {
  title: (y) => /*copy:NX-1652*/`${y} Strength of Schedule`,
  seasons: /*copy:NX-1653*/"Season",
  views: /*copy:NX-1654*/"View",
  ranks: /*copy:NX-1655*/"Weekly Ranks",
  swap: /*copy:NX-1656*/"Schedule Swap",
  ranksLead: /*copy:NX-1657*/"Each cell is your opponent's rank by points that week, among every team in the league. Season and Played average those ranks: the lowest average is the hardest schedule, because you met the league's best scorers.",
  swapLead: /*copy:NX-1658*/"Each row is that Manager's weekly scores played against every Manager's schedule, giving the wins in each column. Index is how many more wins the average schedule would have given than their own: the highest Index is the hardest schedule.",
  manager: /*copy:NX-1659*/"Manager",
  rank: /*copy:NX-1660*/"Rank",
  season: /*copy:NX-1661*/"Season",
  played: /*copy:NX-1662*/"Played",
  own: /*copy:NX-1663*/"Own",
  avg: /*copy:NX-1664*/"Average",
  index: /*copy:NX-1665*/"Index",
  hardest: /*copy:NX-1666*/"Hardest",
  forecast: /*copy:NX-1667*/"Forecast",
  topHalf: /*copy:NX-1668*/"opponent among the week's top scorers",
  bottomHalf: /*copy:NX-1669*/"among the lowest",
  forecastWeek: /*copy:NX-1670*/"Forecast week, not yet played",
  swapKey: /*copy:NX-1671*/"Gold ring: their own schedule. Blue: more wins than with their own; red: fewer.",
  cellTip: (w, name, pts, rank, teams, up) => /*copy:NX-1672*/`Week ${w}: ${name}, ${pts} points${up ? " (Forecast)" : ""}, ranked ${rank} of ${teams}`,
  swapTip: (who, whose, wins) => /*copy:NX-1673*/`${who} with ${whose}'s schedule: ${wins} wins`,
  ownTip: (who, wins) => /*copy:NX-1674*/`${who}'s own schedule: ${wins} wins`,
  sortOn: (label) => /*copy:NX-1675*/`Sort by ${label}`,
  sortedBy: (label, dir) => /*copy:NX-1676*/`Sorted by ${label}, ${dir === "asc" ? "lowest" : "highest"} first; press to reverse`,
  none: /*copy:NX-1677*/"Strength of Schedule is not available for this league yet: its schedule file has not been built.",
  week: /*copy:NX-1678*/"Week",
};

const page = { key: null, file: null, view: "ranks", sort: { ranks: { key: "rank", dir: "asc" }, swap: { key: "rank", dir: "asc" } } };

const ordinal = (n) => `${n}${n % 100 >= 11 && n % 100 <= 13 ? "th" : ({ 1: "st", 2: "nd", 3: "rd" }[n % 10] || "th")}`;
const fixed = (x, d) => (x == null ? "–" : Number(x).toFixed(d));
const signed = (x) => `${x > 0 ? "+" : x < 0 ? "−" : ""}${Math.abs(x).toFixed(1)}`;
const record = (r) => `${r[0]}–${r[1]}${r[2] ? `–${r[2]}` : ""}`;
const params = () => new URLSearchParams(location.search);

/* Four equal groups of the league's teams by the opponent's weekly rank (1.6.4.1.3.2): 1 = the top scorers. */
const group = (rank, teams) => Math.min(4, Math.floor(((rank - 1) * 4) / teams) + 1);

/* A swap cell's fill against the row's own-schedule wins (1.6.4.1.4.1). */
function swapShade(d) {
  const a = Math.abs(d);
  if (a <= 0.25) return "";
  const step = a >= 2 ? 3 : a >= 1 ? 2 : 1;
  return `ss-${d > 0 ? "b" : "w"}${step}`;
}

function people(snap) {
  const teams = new Map((snap.leagueData.teams || []).map((t) => [String(t.user_id), t]));
  const known = (page.file && page.file.managers) || {};
  const nameOf = (u) => (teams.get(String(u)) || {}).display_name || (known[u] && known[u].name) || "–";
  const toneOf = (u) => textTone((teams.get(String(u)) || {}).colour);
  return { nameOf, toneOf, html: (u) => `<span class="sd-name" data-manager="${escapeHtml(u)}" style="color:${toneOf(u)}">${escapeHtml(nameOf(u))}</span>` };
}

function sortHead(view, key, label, cls = "is-num") {
  const s = page.sort[view];
  const on = s.key === key;
  const name = on ? S.sortedBy(label, s.dir) : S.sortOn(label);
  return `<th scope="col" class="${cls}${on ? " is-sort" : ""}"${on ? ` aria-sort="${s.dir === "asc" ? "ascending" : "descending"}"` : ""}><button type="button" class="sd-sort" data-sort="${key}" data-view="${view}" aria-label="${escapeHtml(name)}"><span>${escapeHtml(label)}</span>${on ? `<span class="sd-arrow" aria-hidden="true">${s.dir === "asc" ? "▲" : "▼"}</span>` : ""}</button></th>`;
}

function sorted(view, rows) {
  const { key, dir } = page.sort[view];
  const k = dir === "asc" ? 1 : -1;
  return [...rows].sort((a, b) => ((a[key] ?? Infinity) - (b[key] ?? Infinity)) * k || a.rank - b.rank);
}

const rankCell = (r) => `<td class="sd-rank"><b>${ordinal(r.rank)}</b><span>${escapeHtml(S.hardest)}</span></td>`;

function ranksHtml(season, who) {
  const phone = PHONE.matches;
  const teams = season.ranks.length;
  const cells0 = season.ranks[0].cells;
  const firstUp = cells0.findIndex((c) => c.upcoming);
  const edge = (i) => (i === firstUp ? " is-up-first" : "");
  const weekHead = cells0.map((c, i) => `<th scope="col" class="sw-wk${edge(i)}"><span class="visually-hidden">${escapeHtml(S.week)} </span>${c.week}${c.upcoming ? `<small>${escapeHtml(S.forecast)}</small>` : ""}</th>`).join("");
  const anyPlayed = season.ranks.some((r) => r.played != null);
  let first = true;
  const body = sorted("ranks", season.ranks).map((r) => {
    const cells = r.cells.map((c, i) => {
      const tip = S.cellTip(c.week, who.nameOf(c.opp), c.points.toFixed(1), c.opp_rank, teams, c.upcoming);
      const tab = first ? "0" : "-1";
      first = false;
      return `<td class="sw-cell ${c.upcoming ? "is-up" : `sw-q${group(c.opp_rank, teams)}`}${edge(i)}" tabindex="${tab}" data-tip="${escapeHtml(tip)}" data-opp="${escapeHtml(c.opp)}" aria-label="${escapeHtml(tip)}">${c.opp_rank}</td>`;
    }).join("");
    return `<tr data-user="${escapeHtml(r.user)}"><th scope="row" class="sd-mgr">${who.html(r.user)}<span class="sd-sub">${escapeHtml(record(r.record))}</span></th>${rankCell(r)}
      <td class="is-num" data-col="season">${fixed(r.season, 2)}</td>${!phone && anyPlayed ? `<td class="is-num" data-col="played">${fixed(r.played, 2)}</td>` : ""}${cells}</tr>`;
  }).join("");
  const head = `<tr><th scope="col" class="sd-mgr">${escapeHtml(S.manager)}</th>${sortHead("ranks", "rank", S.rank, "")}${sortHead("ranks", "season", S.season)}${!phone && anyPlayed ? sortHead("ranks", "played", S.played) : ""}${weekHead}</tr>`;
  const key = `<p class="sd-key"><span><i class="sw-q1"></i><i class="sw-q2"></i>${escapeHtml(S.topHalf)}</span><span><i class="sw-q3"></i><i class="sw-q4"></i>${escapeHtml(S.bottomHalf)}</span>${firstUp >= 0 ? `<span><i class="is-up"></i>${escapeHtml(S.forecastWeek)}</span>` : ""}</p>`;
  return `<div class="sd-frame"><div class="sd-scroll"><table class="sd-table sw-table" id="sd-ranks"><thead>${head}</thead><tbody>${body}</tbody></table></div></div>${key}`;
}

function swapHtml(season, who) {
  const phone = PHONE.matches;
  const order = season.swap.order;
  const indexHead = sortHead("swap", "index", S.index);
  const indexCell = (r) => `<td class="is-num ss-index ${r.index > 0 ? "is-hard" : "is-easy"}" data-col="index">${signed(r.index)}</td>`;
  const heads = order.map((u) => `<th scope="col" class="ss-sched" data-sched="${escapeHtml(u)}"><span style="color:${who.toneOf(u)}">${escapeHtml(who.nameOf(u))}</span></th>`).join("");
  const body = sorted("swap", season.swap.rows).map((r) => {
    const cells = r.wins.map((v, j) => {
      const own = order[j] === r.user;
      const tip = own ? S.ownTip(who.nameOf(r.user), v.toFixed(1)) : S.swapTip(who.nameOf(r.user), who.nameOf(order[j]), v.toFixed(1));
      return `<td class="ss-cell ${own ? "is-own" : swapShade(v - r.own)}" title="${escapeHtml(tip)}">${v.toFixed(1)}</td>`;
    }).join("");
    return `<tr data-user="${escapeHtml(r.user)}"><th scope="row" class="sd-mgr">${who.html(r.user)}</th>${rankCell(r)}${phone ? indexCell(r) : ""}${cells}
      <td class="is-num" data-col="own">${r.own.toFixed(1)}</td><td class="is-num" data-col="avg">${r.avg.toFixed(1)}</td>${phone ? "" : indexCell(r)}</tr>`;
  }).join("");
  const head = `<tr><th scope="col" class="sd-mgr">${escapeHtml(S.manager)}</th>${sortHead("swap", "rank", S.rank, "")}${phone ? indexHead : ""}${heads}${sortHead("swap", "own", S.own)}${sortHead("swap", "avg", S.avg)}${phone ? "" : indexHead}</tr>`;
  return `<div class="sd-frame"><div class="sd-scroll"><table class="sd-table ss-table" id="sd-swap"><thead>${head}</thead><tbody>${body}</tbody></table></div></div>
    <p class="sd-key">${escapeHtml(S.swapKey)}</p>`;
}

function draw(snap) {
  const el = document.getElementById("sd-page");
  const D = page.file;
  if (!D || !D.seasons || !Object.keys(D.seasons).length) {
    el.innerHTML = `<p class="sd-empty">${escapeHtml(S.none)}</p>`;
    return;
  }
  const seasons = Object.keys(D.seasons).sort();
  const asked = params().get("season");
  const year = D.seasons[asked] ? asked : String(D.current_season && D.seasons[D.current_season] ? D.current_season : seasons[seasons.length - 1]);
  const season = D.seasons[year];
  document.getElementById("sd-back").href = withLeague(`season.html?season=${year}`);
  const viewQ = page.view === "swap" ? "&view=swap" : "";
  const links = seasons.map((s) => `<a class="sd-year" href="${escapeHtml(withLeague(`schedule.html?season=${s}${viewQ}`))}"${s === year ? ' aria-current="page"' : ""}>${s}</a>`).join("");
  const who = people(snap);
  const view = (v, label) => `<button type="button" class="sd-view" data-sd-view="${v}" aria-pressed="${page.view === v}">${escapeHtml(label)}</button>`;
  const table = page.view === "swap" ? swapHtml(season, who) : ranksHtml(season, who);
  el.innerHTML = `<div class="sd-head"><h1 class="page-title" id="sd-title">${escapeHtml(S.title(year))}</h1><nav class="sd-years" aria-label="${escapeHtml(S.seasons)}">${links}</nav></div>
    <div class="sd-bar"><div class="sd-views" role="group" aria-label="${escapeHtml(S.views)}">${view("ranks", S.ranks)}${view("swap", S.swap)}</div>
      <p class="sd-lead" id="sd-lead">${escapeHtml(page.view === "swap" ? S.swapLead : S.ranksLead)}</p></div>
    ${table}`;
  page.year = year;
  document.body.dataset.scheduleReady = "1";
}

function setAddress() {
  const q = params();
  q.set("season", page.year);
  if (page.view === "swap") q.set("view", "swap"); else q.delete("view");
  history.replaceState(null, "", `${location.pathname}?${q}`);
}

/* the week cells form one grid for the keyboard: one tab stop, arrow keys move (1.6.4.1.3.1) */
function moveFocus(cell, key) {
  const row = cell.parentElement;
  const rows = [...row.parentElement.children];
  const cols = [...row.querySelectorAll(".sw-cell")];
  let r = rows.indexOf(row), c = cols.indexOf(cell);
  if (key === "ArrowRight") c++; else if (key === "ArrowLeft") c--; else if (key === "ArrowDown") r++; else if (key === "ArrowUp") r--; else return false;
  const target = rows[r] && rows[r].querySelectorAll(".sw-cell")[c];
  if (!target) return true;
  cell.tabIndex = -1;
  target.tabIndex = 0;
  target.focus();
  return true;
}

let last = null;
async function load(snap) {
  last = snap;
  const key = snap.league.key;
  if (page.key !== key) {
    page.key = key;
    page.view = params().get("view") === "swap" ? "swap" : "ranks";
    const entry = ((snap.index.leagues || []).find((l) => l.key === key) || {}).schedule;
    page.file = entry && entry.file ? await fetchData(`data/${entry.file}`).catch(() => null) : null;
  }
  draw(snap);
}

document.addEventListener("click", (e) => {
  const v = e.target.closest("[data-sd-view]");
  if (v && last) { page.view = v.dataset.sdView; draw(last); setAddress(); document.querySelector(`[data-sd-view="${page.view}"]`).focus(); return; }
  const s = e.target.closest("[data-sort]");
  if (s && last) {
    const view = s.dataset.view, key = s.dataset.sort;
    const cur = page.sort[view];
    page.sort[view] = cur.key === key ? { key, dir: cur.dir === "asc" ? "desc" : "asc" } : { key, dir: FIRST_DIR[key] };
    draw(last);
    document.querySelector(`[data-sort="${key}"][data-view="${view}"]`).focus();
  }
});
document.addEventListener("keydown", (e) => {
  const cell = e.target.closest && e.target.closest(".sw-cell");
  if (cell && moveFocus(cell, e.key)) e.preventDefault();
});
PHONE.addEventListener("change", () => { if (last) draw(last); });

onShell((snap) => { load(snap); });

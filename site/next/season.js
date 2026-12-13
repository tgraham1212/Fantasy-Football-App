/* Season at /next/ (season-page 1.6, boards R5-Season and R5-SeasonStates, phone option S2; docs/next-site.md).

   One state per draw (next-season design.md, decision 1):
     predraft   the newest season has no preseason Forecast and no played week: the season before, complete,
                with the newest season's Draft card first
     preseason  preseason Forecast present, no week played: 0-0 records by grade, dots-only movement chart
     regular    regular weeks played: the main board
     locked     every regular week final, the first playoff week not under way: lock marks, first game
     playoffs   a playoff week under way and no champion: the bracket band, Semis, Final and Title
     complete   a champion recorded: final places, gold and silver rows, the season summary
   A past season is always complete, without the Forecast sections when it has no weekly Forecasts (1.6.13).
   Every value comes from files the site already loads: the league export, schedule.json, preseason.json,
   managers.json, records.json, and the playoff week files in the current season's playoffs. The shell calls
   the draw again on every update; the page redraws in place, keeping the scroll, season and opened rows. */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { liveState } from "./timeline.js?v=__BUILD__";
import { movementChart } from "./movement.js?v=__BUILD__";
import { renderBracket } from "./week-bracket.js?v=__BUILD__";
import { escapeHtml, fmt } from "./week-util.js?v=__BUILD__";
import { managerHtml } from "./names.js?v=__BUILD__";
import { T, CARD, RECORD, WORD, recordRow, playerRow, climb } from "./season-text.js?v=__BUILD__";
import { weekTable, standingsHtml, sosHtml, seedTableHtml, weeksHtml, gradePill } from "./season-tables.js?v=__BUILD__";

const CLIMB_MIN = 0.10;   // the biggest-climb sentence needs a climb of 10 points or more (1.6.3.1)
const NUMBER = ["zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"];
const pct = (p) => `${Math.round(p * 100)}%`;
const pad = (w) => String(w).padStart(2, "0");
const WEEKLY = ["high_team", "low_team", "high_matchup", "low_matchup", "blowout", "closest", "high_loss", "low_win"];
const SEASONAL = ["most_points", "fewest_points", "best_record", "worst_record"];

const page = { snap: null, files: {}, playoffWeeks: [], weekFile: null, open: new Set(), heat: new Set(), drawn: false };

/* -- reading ------------------------------------------------------------------------------------------------ */

const leagueEntry = (snap) => (snap.index.leagues || []).find((l) => l.key === snap.league.key) || {};
const asked = () => new URLSearchParams(location.search).get("season");

function seasonsOf(schedule, league) {
  const list = Object.keys((schedule && schedule.seasons) || {});
  if (league && !list.includes(String(league.season))) list.push(String(league.season));
  return list.sort();
}

function championOf(year) {
  return ((page.files.records && page.files.records.champions) || []).find((c) => String(c.season) === String(year)) || null;
}

function stateOf(year, snap) {
  const L = snap.leagueData;
  const current = String(L.season);
  if (String(year) !== current) return "complete";
  if (championOf(year)) return "complete";
  const entry = ((page.files.schedule || {}).seasons || {})[year];
  const played = (entry && entry.played_through) || 0;
  const pre = ((page.files.preseason || {}).seasons || {})[year];
  if (!played && !pre) return "predraft";
  if (!played) return "preseason";
  const regular = L.regular_season_weeks || 14;
  if (played < regular) return "regular";
  const first = (L.playoff_weeks || [])[0];
  const gi = snap.gamesIndex;
  const firstWeek = gi && (gi.weeks || []).find((w) => w.week === first);
  if (firstWeek && firstWeek.kind === "current" && !liveState(page.weekFile).underWay) return "locked";
  return firstWeek && (firstWeek.kind === "final" || firstWeek.kind === "current") ? "playoffs" : "locked";
}

function people(snap) {
  const teams = snap.leagueData.teams || [];
  const byUser = new Map(teams.map((t) => [String(t.user_id), t]));
  const known = ((page.files.schedule || {}).managers) || {};
  return {
    nameOf: (u) => (byUser.get(String(u)) || {}).display_name || (known[u] && known[u].name) || String(u ?? ""),
    colourOf: (u) => { const t = byUser.get(String(u)); return t && t.colour ? `var(--mgr-${t.colour})` : "var(--mgr-former)"; },
    current: (u) => byUser.has(String(u)),
    formerHref: (u) => (byUser.has(String(u)) ? null : withLeague(`managers.html?manager=${encodeURIComponent(u)}`)),   /* a former Manager's club page (1.6.14) */
    teamByUser: (u) => byUser.get(String(u)) || null,
    playoffTeams: snap.leagueData.playoff_teams || 6,
  };
}

/* ELO at a season's end (or now) and its last weekly change, from the league export's rating history */
function eloOf(user, year, snap) {
  const R = snap.leagueData.ratings || {};
  const series = ((R.managers || {})[user] || {}).mu || [];
  const weeks = R.weeks || [];
  let i = -1;
  for (let k = 0; k < weeks.length; k++) if (String(weeks[k].season) === String(year) && series[k] != null) i = k;
  if (i < 0) return { elo: null, change: null };
  const prev = i > 0 && String(weeks[i - 1].season) === String(year) ? series[i - 1] : null;
  return { elo: series[i], change: prev == null ? null : series[i] - prev };
}

/* -- the rows ------------------------------------------------------------------------------------------------- */

function standingRows(year, state, snap, ctx, table) {
  const L = snap.leagueData;
  const entry = ((page.files.schedule || {}).seasons || {})[year] || { ranks: [] };
  const pre = new Map((((page.files.preseason || {}).seasons || {})[year] || { teams: [] }).teams.map((t) => [String(t.user), t]));
  const live = String(year) === String(L.season);
  const finishes = new Map();
  for (const m of (page.files.managers && page.files.managers.managers) || []) {
    const f = ((m.history || {}).finishes || []).find((x) => String(x.season) === String(year));
    if (f) finishes.set(String(m.user_id), f.place);
  }
  const users = live && L.teams ? L.teams.map((t) => String(t.user_id)) : entry.ranks.map((r) => String(r.user));
  const champ = championOf(year);
  const rows = users.map((user) => {
    const weeks = table.get(user) || new Map();
    const played = [...weeks.values()].filter((x) => x.result).sort((a, b) => a.week - b.week);
    const team = live ? ctx.teamByUser(user) : null;
    const rec = team ? { w: team.wins, l: team.losses, t: team.ties || 0 }
      : { w: played.filter((x) => x.result === "W").length, l: played.filter((x) => x.result === "L").length, t: played.filter((x) => x.result === "T").length };
    const e = team ? { elo: team.elo, change: team.elo_change } : eloOf(user, year, snap);
    const p = pre.get(user) || {};
    const upcoming = [...weeks.values()].filter((x) => x.upcoming).sort((a, b) => a.week - b.week).slice(0, 3);
    return {
      user, name: ctx.nameOf(user), colour: ctx.colourOf(user), href: ctx.formerHref(user), record: rec,
      pf: team ? team.points_for : played.reduce((s, x) => s + x.pts, 0),
      pa: team ? team.points_against : played.reduce((s, x) => s + x.oppPts, 0),
      elo: e.elo, eloChange: e.change, grade: p.grade || null, preseason: p.playoffs ?? null,
      form: played.slice(-5).reverse().map((x) => x.result),
      next: upcoming.map((x) => ({ name: ctx.nameOf(x.opp), oppRank: x.oppRank })),
      place: finishes.get(user) ?? null,
      gold: !!champ && String(champ.champion) === user, silver: !!champ && String(champ.runner_up) === user,
      ...(team ? { playoffs: team.playoffs, bye: team.bye, semis: team.semifinal, final: team.final, title: team.title,
        seed_distribution: team.seed_distribution, losers_title: team.losers_title ?? null } : {}),
    };
  });
  const win = (r) => r.record.w + 0.5 * r.record.t;
  // Final Standings keep the regular season's order; the finishes are marked on the rows (owner 2026-11-29)
  if (state === "preseason") rows.sort((a, b) => gradeRank(a.grade) - gradeRank(b.grade) || (b.preseason ?? 0) - (a.preseason ?? 0));
  else rows.sort((a, b) => win(b) - win(a) || Math.round(b.pf * 100) - Math.round(a.pf * 100));
  rows.forEach((r, i) => { r.rank = i + 1; });
  if (state === "complete") {
    const toilet = toiletBowl(year);
    for (const r of rows) {
      if (r.place === 1) r.gold = true;
      if (r.place === 2) r.silver = true;
      if (r.place === 3) r.bronze = true;
      if (toilet && r.place === rows.length) r.toilet = true;
    }
  }
  if (state === "locked" || state === "playoffs") rows.forEach((r, i) => { r.locked = i < ctx.playoffTeams; });
  if (state === "locked") firstGames(rows, ctx);
  return rows;
}

/* Whether a season's losers bracket is a toilet bowl: from its stored bracket, else the league's latest rule */
function toiletBowl(year) {
  const block = (((page.files.schedule || {}).seasons || {})[year] || {}).playoffs;
  if (block && block.toilet_bowl != null) return block.toilet_bowl;
  return !!(page.files.records && page.files.records.toilet_bowl);
}

const GRADES = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D", "D-", "F"];
const gradeRank = (g) => { const i = GRADES.indexOf(g); return i < 0 ? 99 : i; };

/* Seeds locked: each playoff team's first playoff opponent, or Bye (1.6.10) */
function firstGames(rows, ctx) {
  const wf = page.weekFile;
  if (!wf) return;
  const byRoster = new Map();
  for (const g of wf.games || []) for (const t of g.teams) byRoster.set(t.roster_id, g.teams.find((o) => o.roster_id !== t.roster_id));
  const byes = new Set((wf.byes || []).filter((b) => b.bracket === "winners").map((b) => b.roster_id));
  for (const r of rows) {
    const team = ctx.teamByUser(r.user);
    if (!team || !r.locked) continue;
    if (byes.has(team.roster_id)) r.firstGame = WORD.bye;
    else if (byRoster.get(team.roster_id)) r.firstGame = byRoster.get(team.roster_id).display_name;
  }
}

/* -- sections ------------------------------------------------------------------------------------------------- */

function headerHtml(year, state, snap, ctx, seasons, showYear) {
  const L = snap.leagueData;
  const entry = ((page.files.schedule || {}).seasons || {})[year] || {};
  const po = L.playoff_weeks || [];
  const teams = NUMBER[ctx.playoffTeams] || String(ctx.playoffTeams);
  const champ = championOf(year);
  const status = state === "predraft" ? T.statusPredraft(L.season)
    : state === "complete" ? (champ ? T.statusComplete(ctx.nameOf(champ.champion)) : "")
      : state === "preseason" ? T.statusPreseason(L.regular_season_weeks || 14, teams)
        : state === "playoffs" ? T.statusPlayoffs(snap.gamesIndex ? snap.gamesIndex.current : po[0])
          : T.statusPlayed(entry.played_through, L.regular_season_weeks || 14, teams, po[0], po[po.length - 1]);
  const links = seasons.map((s) => {
    const href = withLeague(s === String(L.season) ? "season.html" : `season.html?season=${s}`);
    return `<a class="sn-year" href="${href}"${s === String(showYear) ? ' aria-current="page"' : ""}>${s}</a>`;
  }).join("");
  return `<div class="sn-head-text"><h1 class="page-title" id="sn-title">${escapeHtml(T.title(showYear))}</h1>
    <p class="sn-status">${escapeHtml(status)}</p></div>
    <nav class="sn-years" aria-label="${T.switchLabel}">${links}</nav>`;
}

function preseasonToNow(rows, state, ctx) {
  const data = rows.filter((r) => r.preseason != null);
  if (!data.length) return "";
  const chart = movementChart(data.map((r) => ({ user: r.user, before: r.preseason, after: state === "preseason" ? null : r.playoffs ?? null, grade: r.grade })),
    ctx, { id: "sn-pre-title", title: T.preseasonToNow, order: "given", lead: { label: "", htmlOf: (m) => gradePill(m.grade) } });
  let note = "";
  if (state !== "preseason") {
    const best = [...data].filter((r) => r.playoffs != null).sort((a, b) => (b.playoffs - b.preseason) - (a.playoffs - a.preseason))[0];
    if (best && best.playoffs - best.preseason >= CLIMB_MIN) note = `<p class="sn-note">${escapeHtml(climb(best.name, best.grade || "", pct(best.preseason), pct(best.playoffs)))}</p>`;
  }
  return chart + note;
}

function cardsHtml(year) {
  const one = (title, text, link, href) => `<a class="sn-card" href="${href}"><h2 class="sn-card-h">${escapeHtml(title)}</h2><span class="sn-card-text">${escapeHtml(text)}</span><span class="sn-card-link">${escapeHtml(link)}</span></a>`;
  return one(CARD.draft(year), CARD.draftText, CARD.draftLink, withLeague(`history.html?tab=drafts&draft=${year}`)) + one(CARD.preseason(year), CARD.preseasonText, CARD.preseasonLink, withLeague(`preseason.html?season=${year}`));
}

function recordsHtml(year, ctx) {
  const R = page.files.records || {};
  const rows = [];
  const add = (label, e, value) => rows.push(`<li class="sn-rec-row"><span class="award-tag tag-gold">${escapeHtml(RECORD.league)}</span><span>${escapeHtml(recordRow(label, ctx.nameOf(e.user), value, e.week))}</span></li>`);
  for (const k of WEEKLY) for (const e of (R.weekly || {})[k] || []) if (e.rank === 1 && String(e.season) === String(year)) add(RECORD[k], e, fmt(e.value));
  for (const k of SEASONAL) for (const e of (R.season || {})[k] || []) {
    if (e.rank !== 1 || String(e.season) !== String(year)) continue;
    const r = e.record || {};
    add(RECORD[k], e, k.endsWith("record") ? `${r.wins}-${r.losses}${r.ties ? `-${r.ties}` : ""}` : fmt(e.value));
  }
  for (const e of ((R.players || {}).best_games || {}).ALL || []) if (e.rank === 1 && String(e.season) === String(year)) add(RECORD.best_game, e, `${e.name} ${fmt(e.value)}`);
  const league = rows.length ? `<h3 class="sn-h3">${escapeHtml(T.recordsTitle(year))}</h3><ul class="sn-recs">${rows.join("")}</ul>` : "";
  return league + seasonRecordsHtml(year, ctx);
}

/* The season's team and Player records we track (records.json season_bests): gold when also the league record */
function seasonRecordsHtml(year, ctx) {
  const b = ((page.files.records || {}).season_bests || {})[year];
  if (!b) return "";
  const tag = (e) => `<span class="award-tag ${e.league_record ? "tag-gold" : "tag-silver"}">${escapeHtml(e.league_record ? RECORD.league : RECORD.season)}</span>`;
  const rows = [];
  for (const k of WEEKLY) {
    const e = (b.team || {})[k];
    if (e) rows.push(`<li class="sn-rec-row" data-record="${k}">${tag(e)}<span>${escapeHtml(recordRow(RECORD[k], ctx.nameOf(e.user), fmt(e.value), e.week))}</span></li>`);
  }
  for (const [pos, e] of Object.entries(b.players || {})) {
    const label = pos === "ALL" ? RECORD.best_game : RECORD.pos_game(pos);
    rows.push(`<li class="sn-rec-row" data-record="player-${pos}">${tag(e)}<span>${escapeHtml(playerRow(label, e.name, fmt(e.value), e.user ? ctx.nameOf(e.user) : "", e.week))}</span></li>`);
  }
  return rows.length ? `<h3 class="sn-h3">${escapeHtml(T.seasonRecordsTitle(year))}</h3><ul class="sn-recs">${rows.join("")}</ul>` : "";
}

function championHtml(year, ctx) {
  const c = championOf(year);
  if (!c) return "";
  const rec = c.record || {};
  const bp = c.best_player;
  return `<article class="sn-champ"><span class="award-tag tag-gold">${escapeHtml(T.champion(year))}</span>
    <h3 class="sn-champ-name"><span class="who-dot" style="background:${ctx.colourOf(c.champion)}"></span>${managerHtml(ctx.nameOf(c.champion), c.champion)}</h3>
    <p class="sn-champ-line">${escapeHtml(c.team_name || "")}</p>
    <p class="sn-champ-line">${escapeHtml(T.championLine(rec.wins ?? 0, rec.losses ?? 0, fmt(c.points)))}</p>
    ${bp ? `<p class="sn-champ-line">${escapeHtml(T.bestPlayer(bp.name, fmt(bp.war)))}</p>` : ""}</article>`;
}

/* The bracket: the playoff week files this season, the stored block for a finished season (1.6.11, 1.6.12.2) */
function drawBracket(el, year, snap, ctx) {
  const L = snap.leagueData;
  const live = String(year) === String(L.season);
  const block = (((page.files.schedule || {}).seasons || {})[year] || {}).playoffs;
  if (live && page.playoffWeeks.length && !block) {
    renderBracket(el, page.playoffWeeks, { teams: L.teams || [], colourOf: ctx.colourOf, week: null, toiletBowl: page.playoffWeeks[0].toilet_bowl,
      hrefFor: (w, k) => withLeague(`week.html?week=${w}&game=${encodeURIComponent(k)}`) });
    return true;
  }
  if (!block) return false;
  const teams = [];
  const seen = new Set();
  for (const w of block.weeks) for (const g of w.games) for (const t of g.teams) {
    if (seen.has(t.roster_id)) continue;
    seen.add(t.roster_id);
    teams.push({ roster_id: t.roster_id, user_id: t.user, display_name: t.display_name });
  }
  renderBracket(el, block.weeks, { teams, colourOf: ctx.colourOf, week: null, toiletBowl: block.toilet_bowl, hrefFor: () => null });
  return true;
}

/* -- draw ----------------------------------------------------------------------------------------------------- */

function fill(id, html) {
  const el = document.getElementById(id);
  el.innerHTML = html;
  el.hidden = !html;
  return el;
}

function draw() {
  const snap = page.snap;
  if (!snap) return;
  const keepY = window.scrollY;
  const L = snap.leagueData;
  const ctx = people(snap);
  const seasons = seasonsOf(page.files.schedule, L);
  let year = asked() && seasons.includes(asked()) ? asked() : String(L.season);
  let state = stateOf(year, snap);
  let showYear = year;
  const predraft = state === "predraft";
  if (predraft) {
    const before = seasons.filter((s) => s < String(L.season));
    if (before.length) { showYear = before[before.length - 1]; state = "complete"; }
  }
  document.body.dataset.season = predraft ? "predraft" : state;
  const live = String(showYear) === String(L.season);
  const forecasts = live && state !== "complete";
  const entry = ((page.files.schedule || {}).seasons || {})[showYear] || null;
  const table = weekTable(entry);
  const rows = standingRows(showYear, state, snap, ctx, table);

  fill("sn-head", headerHtml(year, predraft ? "predraft" : state, snap, ctx, seasons, showYear));
  const fc = !forecasts ? [] : state === "playoffs" ? ["semis", "final", "title"] : ["playoffs", "bye", "title"];
  fill("sn-standings", `<h2 class="sn-h">${state === "complete" ? T.finalStandings : T.standings}</h2>` + standingsHtml(rows, {
    forecast: fc, form: state !== "preseason", next: forecasts && (state === "regular" || state === "locked" || state === "preseason"),
    cut: state === "complete" ? 0 : ctx.playoffTeams, open: page.open, complete: state === "complete" })
    + `<a class="method-link" id="sn-calibration" href="${withLeague("calibration.html")}">${escapeHtml(T.howGood)}</a>`);

  const bracketEl = fill("sn-bracket", state === "playoffs" ? " " : "");
  if (state === "playoffs" && !drawBracket(bracketEl, showYear, snap, ctx)) fill("sn-bracket", "");

  if (state === "complete") {
    const sum = fill("sn-summary", `<h2 class="sn-h">${escapeHtml(T.summary(showYear))}</h2>${championHtml(showYear, ctx)}<div class="sn-sum-bracket"></div>${recordsHtml(showYear, ctx)}`);
    const holder = sum.querySelector(".sn-sum-bracket");
    if (!drawBracket(holder, showYear, snap, ctx)) holder.remove();
  } else fill("sn-summary", "");

  fill("sn-pre", forecasts ? preseasonToNow(rows, state, ctx) : "");
  fill("sn-sos", state === "preseason" && !entry ? "" : sosHtml(entry, ctx, withLeague(`schedule.html?season=${showYear}`)));
  fill("sn-seeds", forecasts && state !== "playoffs" ? seedTableHtml(rows, { teams: rows.length, cut: ctx.playoffTeams, tb: toiletBowl(showYear), open: page.heat }) : "");
  fill("sn-weeks", entry && state !== "preseason" ? weeksHtml(rows, table, entry.weeks || [], ctx, page.heat) : "");
  fill("sn-cards", cardsHtml(predraft ? String(L.season) : showYear));
  document.getElementById("sn-grid").classList.toggle("no-pre", !document.getElementById("sn-pre").innerHTML);

  if (page.drawn) window.scrollTo(0, keepY);
  page.drawn = true;
  document.body.dataset.seasonReady = "1";
}

/* -- events: the phone disclosures (a Standings row, a heat-table row) -------------------------------------- */

document.addEventListener("click", (e) => {
  const btn = e.target.closest(".sn-open, .hx-open");
  if (!btn) return;
  const user = btn.dataset.user;
  const heat = btn.dataset.heat;
  const row = heat ? document.getElementById(btn.getAttribute("aria-controls")) : btn.closest("tr");
  const open = !row.classList.contains("is-open");
  row.classList.toggle("is-open", open);
  btn.setAttribute("aria-expanded", String(open));
  const set = heat ? page.heat : page.open;
  const key = heat ? `${heat}|${user}` : user;
  if (open) set.add(key); else set.delete(key);
});

/* -- loading -------------------------------------------------------------------------------------------------- */

async function load(snap) {
  page.snap = snap;
  const entry = leagueEntry(snap);
  const get = (e) => (e && e.file ? fetchData(`data/${e.file}`).catch(() => null) : null);
  const [schedule, preseason, managers, records] = await Promise.all([get(entry.schedule), get(entry.preseason), get(entry.managers), get(entry.records)]);
  page.files = { schedule, preseason, managers, records };
  const L = snap.leagueData;
  const gi = snap.gamesIndex;
  const po = L.playoff_weeks || [];
  const playoffFiles = gi ? (gi.weeks || []).filter((w) => po.includes(w.week) && (w.kind === "final" || w.kind === "current")) : [];
  const current = gi && (gi.weeks || []).find((w) => w.week === gi.current);
  const key = snap.league.key;
  const [weekFile, ...weeks] = await Promise.all([
    current && po.includes(current.week) ? fetchData(`data/${key}/games/${current.file}`).catch(() => null) : null,
    ...playoffFiles.map((w) => fetchData(`data/${key}/games/week_${pad(w.week)}.json`).catch(() => null)),
  ]);
  page.weekFile = weekFile;
  page.playoffWeeks = weeks.filter(Boolean);
  draw();
}

onShell((snap) => { load(snap); });

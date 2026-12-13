/* Home at /next/ (home-page 2.14, docs/next-site.md): what is happening in the league now.

   One state per draw (design.md of next-home, decision 4):
     offseason  the last playoff week is final: the champion's card, the final recap card, the records
     preseason  week 1 is current and nothing has kicked off: grades, the draft link, preseason dots
     board      a game of the current week has kicked off (liveState().underWay): game cards, the live
                movement chart, the record watch, the storylines, the last recap card (board R3-Home)
     ahead      otherwise: the last recap card first, next week's matchups with what each game is worth,
                last week's movement and two look-ahead storylines
   Playoff weeks keep board or ahead, with games grouped by bracket and the Title Forecast chart.
   Every value comes from files the site already loads (the league export, the current week file, the
   latest recap, records.json; preseason.json in the preseason). The shell calls the draw again on every
   update and the page redraws in place, keeping the scroll position (2.14.11). */

import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { fetchData } from "../data.js?v=__BUILD__";
import { liveState } from "./timeline.js?v=__BUILD__";
import { movementChart } from "./movement.js?v=__BUILD__";
import { recordWatch } from "./home-watch.js?v=__BUILD__";
import { storyText, TAG_TEXT } from "./recap-text.js?v=__BUILD__";
import { T, STORY, RECAP, SEASON, WATCH_TAG, watchText, bubbleTitle, plusLine } from "./home-text.js?v=__BUILD__";
import { GROUP, groupName, biggestSwing, escapeHtml, fmt, isPreKickoff, kickoffText, scoreOf, teamColour, teamUser } from "./week-util.js?v=__BUILD__";
import { managerHtml, nameHtml } from "./names.js?v=__BUILD__";

const BUBBLE = [0.15, 0.85];          // Playoff Forecast range of a bubble team (2.14.5)
const STORY_ROWS = 4;
const STAKE_GAMES = 3;
const pad = (w) => String(w).padStart(2, "0");
const pct = (p) => `${Math.round(p * 100)}%`;
const TITLE = {
  preseason: (season) => /*copy:NX-294*/`The ${season} preseason`,
  offseason: (season) => /*copy:NX-295*/`The ${season} season`,
  watch: /*copy:NX-293*/"Record watch",
};

const page = { snap: null, week: null, recap: null, recapLatest: null, records: null, preseason: null, drawn: false };

/* -- reading ----------------------------------------------------------------------------------------- */

function leagueEntry(snap) {
  return (snap.index.leagues || []).find((l) => l.key === snap.league.key) || {};
}

function stateOf(snap, week) {
  const gi = snap.gamesIndex;
  const po = snap.leagueData.playoff_weeks || [];
  const last = gi && (gi.weeks || []).find((w) => w.week === po[po.length - 1]);
  if (last && last.kind === "final") return "offseason";
  const ls = liveState(week);
  if (gi && gi.current === 1 && !ls.underWay) return "preseason";
  return ls.underWay ? "board" : "ahead";
}

function people(snap) {
  const teams = snap.leagueData.teams || [];
  const byRoster = new Map(teams.map((t) => [t.roster_id, t]));
  const byUser = new Map(teams.map((t) => [String(t.user_id), t]));
  const others = (page.records && page.records.managers) || {};
  const userName = (u) => (byUser.get(String(u)) || {}).display_name || (others[u] && others[u].name) || String(u ?? "");
  const names = Object.fromEntries(Object.entries(others).map(([u, m]) => [u, m.name]));
  for (const t of teams) names[String(t.user_id)] = t.display_name;
  return {
    teams, names, userName,
    nameOf: userName,
    teamOf: (rid) => byRoster.get(rid) || null,
    teamName: (rid) => (byRoster.get(rid) || {}).display_name || "",
    colourOf: (u) => { const t = byUser.get(String(u)); return t && t.colour ? `var(--mgr-${t.colour})` : "var(--mgr-former)"; },
    playoffTeams: snap.leagueData.playoff_teams || 0,
    season: snap.leagueData.season,
  };
}

const orderGames = (games) => [...games].sort((a, b) => Math.abs(a.teams[0].win_prob - 0.5) - Math.abs(b.teams[0].win_prob - 0.5));
const gameHref = (n, key) => withLeague(`week.html?week=${n}&game=${encodeURIComponent(key)}`);

/* -- cards ------------------------------------------------------------------------------------------- */

function bar(g, ctx) {
  const [a, b] = g.teams;
  return `<span class="hc-bar" aria-hidden="true" style="--a:${(a.win_prob * 100).toFixed(1)}%"><i style="background:${teamColour(ctx.teamOf, a.roster_id)}"></i><i style="background:${teamColour(ctx.teamOf, b.roster_id)}"></i></span>`;
}

/* A game on the board (2.14.2): ticks, names, scores, the win bar, the leader's win probability and
   the biggest swing; links to the game on the Week tab. */
function gameCard(g, ctx, n, kind) {
  const [a, b] = g.teams;
  const lead = a.win_prob >= 0.5 ? a : b;
  const pLead = lead === a ? a.win_prob : 1 - a.win_prob;
  const rows = [a, b].map((t) => `<span class="hc-name${t === lead ? " is-lead" : ""}"><span class="tick" style="background:${teamColour(ctx.teamOf, t.roster_id)}"></span>${managerHtml(t.display_name, teamUser(ctx.teamOf, t.roster_id))}</span>
    <strong class="hc-score${t === lead ? "" : " is-trail"}">${fmt(scoreOf(t, g, kind))}</strong>`).join("");
  const sw = biggestSwing(g);
  const swing = sw && sw.points != null ? T.swing(sw.name, sw.points, sw.wpa) : "";
  const label = `${a.display_name} ${fmt(scoreOf(a, g, kind))}, ${b.display_name} ${fmt(scoreOf(b, g, kind))}`;
  return `<a class="home-card" href="${gameHref(n, g.key)}" data-key="${escapeHtml(g.key)}" aria-label="${escapeHtml(label)}">
    <span class="hc-rows">${rows}</span>${bar(g, ctx)}
    <span class="hc-foot"><span class="hc-pct">${escapeHtml(T.leads(pct(pLead), lead.display_name))}</span><span class="hc-swing">${escapeHtml(swing)}</span></span>
  </a>`;
}

/* What the game is worth for one Manager (1.1.9.4), or null when there is nothing to show. */
function stakeOf(ctx, rid, n) {
  const t = ctx.teamOf(rid);
  const s = t && t.stakes;
  if (!s || s.week !== n || (s.win == null && s.loss == null)) return null;
  if (s.win != null && s.loss != null && Math.round(s.win * 100) === Math.round(s.loss * 100)) return null;
  return s;
}

/* A matchup before kickoff (2.14.2.1): each side's Forecast win probability and what the game is worth. */
function matchupCard(g, ctx, n) {
  const [a, b] = g.teams;
  const rows = [[a, a.win_prob], [b, 1 - a.win_prob]].map(([t, p]) => {
    const s = stakeOf(ctx, t.roster_id, n);
    return `<span class="hc-name is-lead"><span class="tick" style="background:${teamColour(ctx.teamOf, t.roster_id)}"></span>${managerHtml(t.display_name, teamUser(ctx.teamOf, t.roster_id))}</span>
      <strong class="hc-score">${pct(p)}</strong>${s ? `<span class="hc-stake">${escapeHtml(T.stakes(s.win, s.loss))}</span>` : ""}`;
  }).join("");
  return `<a class="home-card is-matchup" href="${gameHref(n, g.key)}" data-key="${escapeHtml(g.key)}" aria-label="${escapeHtml(`${a.display_name} ${pct(a.win_prob)}, ${b.display_name} ${pct(1 - a.win_prob)}`)}">
    <span class="hc-rows">${rows}</span>${bar(g, ctx)}
  </a>`;
}

function gamesHtml(week, ctx, ahead) {
  const n = week.week;
  const ordered = orderGames(week.games || []);
  const card = (g) => (ahead ? matchupCard(g, ctx, n) : gameCard(g, ctx, n, week.kind));
  let cards;
  if (week.playoffs) {
    const groups = new Map();
    for (const g of ordered) {
      const name = groupName(g, week) || GROUP.playoffs;
      if (!groups.has(name)) groups.set(name, []);
      groups.get(name).push(g);
    }
    cards = [GROUP.playoffs, GROUP.consolation, GROUP.toilet].filter((k) => groups.has(k))
      .map((k) => `<h3 class="home-group">${escapeHtml(k)}</h3><div class="home-cards">${groups.get(k).map(card).join("")}</div>`).join("");
  } else {
    cards = ordered.length ? `<div class="home-cards">${ordered.map(card).join("")}</div>` : `<p class="home-empty">${T.noGames}</p>`;
  }
  const title = ahead ? T.matchupsTitle(n) : T.gamesTitle(n);
  return `<div class="home-h-row"><h2 class="home-h" id="home-games-title">${escapeHtml(week.playoffs && week.label ? week.label : title)}</h2>
    <a class="home-more" href="${withLeague(`week.html?week=${n}`)}">${T.openWeek}</a></div>${cards}`;
}

/* -- the movement chart (2.14.3, 2.14.7, 2.14.8) --------------------------------------------------- */

function movementHtml(state, ctx, snap, week, ls) {
  return movementChartHtml(state, ctx, snap, week, ls)
    + `<a class="method-link" id="home-calibration" href="${withLeague("calibration.html")}">${escapeHtml(T.howGood)}</a>`;
}

function movementChartHtml(state, ctx, snap, week, ls) {
  const link = { href: withLeague("season.html"), label: T.season };
  if (state === "preseason") {
    const rows = preseasonTeams(ctx).map((p) => ({ user: p.user, before: p.playoffs, after: null }));
    return movementChart(rows, ctx, { id: "home-move-title", title: T.movePreseason, link });
  }
  if (week && week.playoffs) {
    const rows = ctx.teams.map((t) => {
      const ch = t.change && t.change.title;
      const before = ch == null ? t.title : t.title - ch;
      return { user: String(t.user_id), before, after: t.title, team: t };
    }).filter((r) => (r.before || 0) > 0 || r.after > 0);
    return movementChart(rows, ctx, { id: "home-move-title", title: T.moveTitle, link, cut: false,
      extra: [{ label: T.moveFinal, valueOf: (r) => r.team.final }, { label: T.moveSemis, valueOf: (r) => r.team.semifinal }] });
  }
  const rows = ctx.teams.map((t) => {
    const ch = t.change && t.change.playoffs;
    return { user: String(t.user_id), before: ch == null ? null : t.playoffs - ch, after: t.playoffs };
  });
  const title = state === "board" ? (ls.live ? T.moveLive : T.moveWeek) : T.moveLast(snap.leagueData.as_of_week);
  return movementChart(rows, ctx, { id: "home-move-title", title, link });
}

/* -- the record watch (2.14.4) ----------------------------------------------------------------------- */

function watchHtml(bands, ctx) {
  return bands.map((b) => {
    const t = watchText(b, ctx);
    const gold = b.tag === "league_record";
    const width = b.record ? Math.min(100, (b.points / b.record.value) * 100) : 100;
    const meter = b.record ? `<div class="watch-meter">
        <div class="watch-meter-top"><span>${escapeHtml(t.rank)}</span><span>${escapeHtml(t.recordLine)}</span></div>
        <div class="watch-bar" role="img" aria-label="${escapeHtml([t.rank, t.recordLine].filter(Boolean).join(", "))}"><i style="width:${width.toFixed(1)}%"></i><b></b></div>
        ${t.short ? `<span class="watch-short">${escapeHtml(t.short)}</span>` : ""}
      </div>` : "";
    const also = t.also ? `<p class="watch-also"><span class="award-tag tag-silver">${TAG_TEXT.season_best}</span>${escapeHtml(t.also)}</p>` : "";
    return `<article class="watch-band ${gold ? "is-gold" : "is-silver"}" data-scope="${escapeHtml(b.scope)}" data-tag="${b.tag}">
      <span class="award-tag tag-${gold ? "gold" : "silver"}">${WATCH_TAG[b.tag]}</span>
      <p class="watch-head">${escapeHtml(t.head)}</p>${meter}${also}
    </article>`;
  }).join("");
}

/* -- storylines (2.14.5, 2.14.5.1) ------------------------------------------------------------------- */

function gameOf(week, rid) {
  for (const g of (week && week.games) || []) {
    const i = g.teams.findIndex((t) => t.roster_id === rid);
    if (i >= 0) return { g, me: g.teams[i], opp: g.teams[1 - i], p: i === 0 ? g.teams[0].win_prob : 1 - g.teams[0].win_prob };
  }
  return null;
}

function story(kind, title, rows) {
  return `<article class="home-story" data-story="${kind}"><h3 class="story-h">${escapeHtml(title)}</h3>${rows}</article>`;
}

function bubbleRows(ctx, week, start) {
  return ctx.teams
    .map((t) => ({ t, at: start ? t.playoffs - ((t.change && t.change.playoffs) || 0) : t.playoffs }))
    .filter((x) => x.at >= BUBBLE[0] && x.at <= BUBBLE[1])
    .sort((a, b) => b.at - a.at)
    .slice(0, STORY_ROWS);
}

function bubbleStory(ctx, week) {
  const rows = bubbleRows(ctx, week, true);
  if (!rows.length) return "";
  const html = rows.map(({ t }) => {
    const m = gameOf(week, t.roster_id);
    let state = "", tone = "", line = "";
    if (m) {
      const kind = week.kind;
      const mine = scoreOf(m.me, m.g, kind), theirs = scoreOf(m.opp, m.g, kind);
      if (m.g.winner != null) { state = m.g.winner === t.roster_id ? STORY.won : STORY.lost; tone = m.g.winner === t.roster_id ? "is-better" : "is-worse"; }
      else if (!isPreKickoff(m.g)) { state = mine > theirs ? STORY.leading : mine < theirs ? STORY.trailing : STORY.level; tone = mine > theirs ? "is-better" : mine < theirs ? "is-worse" : ""; }
      line = isPreKickoff(m.g) ? STORY.beforeLine(m.opp.display_name, m.p) : STORY.scoreLine(mine, theirs, m.opp.display_name, m.p);
    }
    return `<div class="story-row" data-roster="${t.roster_id}"><span class="story-who"><span class="who-dot" style="background:${ctx.colourOf(t.user_id)}"></span>${managerHtml(t.display_name, t.user_id)}, ${pct(t.playoffs)}</span>
      <span class="story-state ${tone}">${escapeHtml(state)}</span><span class="story-line">${escapeHtml(line)}</span></div>`;
  }).join("");
  return story("bubble", bubbleTitle(rows.length), html);
}

function swingsStory(ctx, week) {
  const rows = [];
  for (const g of week.games || []) for (const t of g.teams) for (const r of t.lineup || []) {
    if (r.wpa != null && r.player_id && r.points != null) rows.push({ r, t });
  }
  rows.sort((a, b) => Math.abs(b.r.wpa) - Math.abs(a.r.wpa));
  const top = rows.slice(0, STORY_ROWS);
  if (!top.length) return "";
  const max = Math.abs(top[0].r.wpa) || 1;
  const html = top.map(({ r, t }) => `<div class="swing-row ${r.wpa >= 0 ? "is-up" : "is-down"}"><span class="swing-who">${nameHtml(r.name, r.position, "nm swing-name", r.player_id)}<span class="swing-sub">${escapeHtml(STORY.swingSub(t.display_name, r.points))}</span></span>
      <span class="swing-bar" aria-hidden="true"><i style="width:${((Math.abs(r.wpa) / max) * 100).toFixed(0)}%"></i></span>
      <strong class="swing-val">${r.wpa >= 0 ? "+" : "−"}${Math.round(Math.abs(r.wpa) * 100)}%</strong></div>`).join("");
  return story("swings", STORY.swingsTitle, html);
}

function stakesStory(ctx, week) {
  const n = week.week;
  const games = (week.games || []).map((g) => {
    const sides = g.teams.map((t) => ({ t, s: ctx.teamOf(t.roster_id) && ctx.teamOf(t.roster_id).stakes }))
      .filter((x) => x.s && x.s.week === n && x.s.win != null && x.s.loss != null)
      .map((x) => ({ ...x, gap: x.s.win - x.s.loss }));
    const best = sides.sort((a, b) => b.gap - a.gap)[0];
    return best && best.gap > 0.005 ? { g, best } : null;
  }).filter(Boolean).sort((a, b) => b.best.gap - a.best.gap).slice(0, STAKE_GAMES);
  if (!games.length) return "";
  const html = games.map(({ g, best }) => `<a class="stake-row" href="${gameHref(n, g.key)}"><span class="story-who">${escapeHtml(STORY.stakesGame(g.teams[0].display_name, g.teams[1].display_name))}</span>
      <span class="story-line"><span class="who-dot" style="background:${teamColour(ctx.teamOf, best.t.roster_id)}"></span>${escapeHtml(STORY.stakesSub(best.t.display_name, best.s.win, best.s.loss))}</span></a>`).join("");
  return story("stakes", STORY.stakesTitle, html);
}

function nextGamesStory(ctx, week) {
  const rows = bubbleRows(ctx, week, false);
  if (!rows.length) return "";
  const html = rows.map(({ t }) => {
    const m = gameOf(week, t.roster_id);
    return `<div class="story-row" data-roster="${t.roster_id}"><span class="story-who"><span class="who-dot" style="background:${ctx.colourOf(t.user_id)}"></span>${managerHtml(t.display_name, t.user_id)}, ${pct(t.playoffs)}</span>
      <span class="story-state"></span><span class="story-line">${m ? escapeHtml(STORY.beforeLine(m.opp.display_name, m.p)) : ""}</span></div>`;
  }).join("");
  return story("next", STORY.nextTitle, html);
}

/* -- the last recap card (2.14.6) -------------------------------------------------------------------- */

function recapCard(ctx, wide) {
  const r = page.recap;
  if (!r) {
    return page.recapLatest ? `<p class="recap-card is-pending">${escapeHtml(RECAP.pending(page.recapLatest))}</p>` : "";
  }
  const t = r.lead ? storyText(r.lead, ctx.names, { season: r.season, week: r.week }) : null;
  return `<a class="recap-card${wide ? " is-wide" : ""}" href="${withLeague(`week.html?week=${r.week}`)}">
    <span class="rc-label">${escapeHtml(RECAP.label(r.week))}</span>
    ${t ? `<h3 class="rc-head">${escapeHtml(t.headline)}</h3>` : ""}
    <span class="rc-plus">${escapeHtml(plusLine(r))}</span>
    <span class="rc-link">${escapeHtml(RECAP.read(r.week))}</span>
  </a>`;
}

/* -- preseason and off-season (2.14.7, 2.14.9) ------------------------------------------------------- */

function preseasonTeams(ctx) {
  const pre = page.preseason;
  const season = pre && pre.seasons && pre.seasons[pre.latest];
  return ((season && season.teams) || []).map((p) => {
    const t = ctx.teamOf(p.roster_id);
    return { ...p, user: t ? String(t.user_id) : String(p.roster_id), name: t ? t.display_name : String(p.roster_id) };
  }).sort((a, b) => (b.playoffs || 0) - (a.playoffs || 0));
}

function gradesHtml(ctx) {
  const cards = preseasonTeams(ctx).map((p) => `<div class="grade-card"><span class="hc-name is-lead"><span class="tick" style="background:${ctx.colourOf(p.user)}"></span>${escapeHtml(p.name)}</span>
    <strong class="grade">${escapeHtml(p.grade || "")}</strong><span class="grade-sub">${escapeHtml(SEASON.gradePlayoffs(p.playoffs || 0))}</span></div>`).join("");
  return `<div class="home-h-row"><h2 class="home-h">${SEASON.gradesTitle}</h2></div><div class="grade-cards">${cards}</div>`;
}

function draftCard() {
  return `<a class="recap-card" href="${withLeague("season.html")}"><span class="rc-label">${SEASON.draftTitle}</span><span class="rc-link">${SEASON.draftLink}</span></a>`;
}

function championCard(ctx) {
  const champ = ((page.records && page.records.champions) || []).find((c) => String(c.season) === String(ctx.season));
  if (!champ) return "";
  const rec = champ.record || {};
  return `<article class="champion-card"><span class="award-tag tag-gold">${escapeHtml(SEASON.champion(ctx.season))}</span>
    <h2 class="champion-name"><span class="who-dot" style="background:${ctx.colourOf(champ.champion)}"></span>${escapeHtml(ctx.userName(champ.champion))}</h2>
    <p class="champion-line">${escapeHtml(champ.team_name || "")}</p>
    <p class="champion-line">${escapeHtml(SEASON.championLine(rec.wins ?? 0, rec.losses ?? 0, champ.points ?? 0))}</p></article>`;
}

function seasonRecordsHtml(ctx) {
  const held = (page.recap && page.recap.records_held) || [];
  if (!held.length) return "";
  const rows = held.map((h) => `<div class="story-row"><span class="award-tag tag-gold">${TAG_TEXT.league_record}</span>
    <span class="story-line">${escapeHtml(SEASON.recordRow(h.kind, h.value, ctx.userName(h.user), h.week))}</span></div>`).join("");
  return story("records", SEASON.recordsTitle(ctx.season), rows);
}

/* -- drawing ----------------------------------------------------------------------------------------- */

function fill(id, html) {
  const el = document.getElementById(id);
  el.innerHTML = html || "";
  el.hidden = !html;
}

function draw() {
  const { snap, week } = page;
  if (!snap) return;
  const keepY = window.scrollY;
  const ctx = people(snap);
  const state = stateOf(snap, week);
  const ls = liveState(week && week.kind === "current" ? week : null);
  document.body.dataset.home = state;
  document.body.dataset.playoffs = week && week.playoffs ? "1" : "";

  const title = state === "preseason" ? TITLE.preseason(ctx.season) : state === "offseason" ? TITLE.offseason(ctx.season)
    : week ? (week.label || `Week ${week.week}`) : "";
  document.getElementById("home-title").textContent = title;
  const live = document.getElementById("home-live");
  live.hidden = !ls.live;
  live.innerHTML = ls.live ? `<span class="live-dot" aria-hidden="true"></span>${T.live}` : "";
  const dataAt = ls.stale ? ls.at : (week && week.generated_at) || ls.at;
  document.getElementById("home-status").textContent = dataAt ? T.updated(kickoffText(dataAt)) : "";

  if (state === "offseason") {
    fill("home-lead", championCard(ctx));
    fill("home-games", "");
    fill("home-movement", "");
    fill("home-watch", "");
    fill("home-stories", seasonRecordsHtml(ctx));
    fill("home-recap", recapCard(ctx, false));
  } else if (state === "preseason") {
    fill("home-lead", "");
    fill("home-games", gradesHtml(ctx));
    fill("home-movement", movementHtml(state, ctx, snap, week, ls));
    fill("home-watch", "");
    fill("home-stories", "");
    fill("home-recap", draftCard());
  } else if (state === "board") {
    fill("home-lead", "");
    fill("home-games", week ? gamesHtml(week, ctx, false) : "");
    fill("home-movement", movementHtml(state, ctx, snap, week, ls));
    const bands = week ? recordWatch(week, page.recap, page.records) : [];
    fill("home-watch", bands.length ? `<h2 class="visually-hidden">${TITLE.watch}</h2>${watchHtml(bands, ctx)}` : "");
    const stories = week ? [bubbleStory(ctx, week), swingsStory(ctx, week)].filter(Boolean).join("") : "";
    fill("home-stories", stories ? `<h2 class="home-h">${T.storiesTitle}</h2><div class="home-story-grid">${stories}</div>` : "");
    fill("home-recap", recapCard(ctx, false));
  } else {
    fill("home-lead", recapCard(ctx, true));
    fill("home-games", week ? gamesHtml(week, ctx, true) : `<p class="home-empty">${T.noGames}</p>`);
    fill("home-movement", movementHtml(state, ctx, snap, week, ls));
    fill("home-watch", "");
    const stories = week && !week.playoffs ? [stakesStory(ctx, week), nextGamesStory(ctx, week)].filter(Boolean).join("") : "";
    fill("home-stories", stories ? `<h2 class="home-h">${T.aheadTitle}</h2><div class="home-story-grid">${stories}</div>` : "");
    fill("home-recap", "");
  }
  if (page.drawn) window.scrollTo(0, keepY);
  page.drawn = true;
  document.body.dataset.homeReady = "1";
}

async function load(snap) {
  page.snap = snap;
  const key = snap.league.key;
  const entry = leagueEntry(snap);
  const gi = snap.gamesIndex;
  const current = gi && (gi.weeks || []).find((w) => w.week === gi.current);
  page.recapLatest = entry.recaps ? entry.recaps.latest : null;
  const [week, recap, records] = await Promise.all([
    current ? fetchData(`data/${key}/games/${current.file}`).catch(() => null) : null,
    page.recapLatest ? fetchData(`data/${key}/recaps/week_${pad(page.recapLatest)}.json`).catch(() => null) : null,
    entry.records ? fetchData(`data/${entry.records.file}`).catch(() => null) : null,
  ]);
  page.week = week;
  page.recap = recap;
  page.records = records;
  page.preseason = null;
  if (stateOf(snap, week) === "preseason" && entry.preseason) page.preseason = await fetchData(`data/${entry.preseason.file}`).catch(() => null);
  draw();
}

onShell((snap) => { load(snap); });

/* The club page's Head to Head tab (manager-club-page 4.16.5 to 4.16.5.4.1; boards R7-H2H and R16-ManagerTabs).

   One row for every Manager ever met, ordered by points difference; cards for the rival, the favourite
   and toughest opponents and the most played. A pairing with fewer than MIN_GAMES games is marked a small
   sample (4.16.5.1) and cannot be the favourite or the toughest (4.16.5.3); the rival is the Manager
   file's, whose nemesis rule needs the same number of games (manager-history 4.5.7.1).

   At 700 px and wider the rows are a table. Below it each row shows the opponent, the record and the
   difference, and opens to the playoff record and the last meeting (4.16.6).

   Under the table, Scored Most Against (4.16.5.4): the Manager file's ten Players with the most points in
   starts against this Manager (manager-history 4.5.16), a table when wide and rows of two lines on a phone.
   Points per game is the points over the starts; every other figure is the file's. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { managerHtml, nameHtml } from "./names.js?v=__BUILD__";
import { helpHtml } from "./help.js?v=__BUILD__";
import { pillHtml } from "./players-awards.js?v=__BUILD__";
import { T, DASH } from "./managers-text.js?v=__BUILD__";
import { signed } from "./managers-overview.js?v=__BUILD__";

export const MIN_GAMES = 5;                                 /* owner decision 2026-12-08 */
const f1 = (n) => Number(n).toFixed(1);
const rec = (r) => `${r.wins}–${r.losses}${r.ties ? `–${r.ties}` : ""}`;
const rate = (r) => (r.wins + 0.5 * (r.ties || 0)) / r.games;
const diffOf = (r) => r.pf - r.pa;
const tone = (r) => (r.wins > r.losses ? "is-up" : r.wins < r.losses ? "is-down" : "");

export function rowsOf(me) {
  return [...(me.head_to_head || [])].sort((a, b) => diffOf(b) - diffOf(a) || String(a.name).localeCompare(String(b.name)));
}

/* Favourite: the best win rate; toughest: the worst; both among opponents met MIN_GAMES times or more,
   ties by points difference. Most played: the most games, every tied opponent. */
export function titlesOf(me) {
  const all = me.head_to_head || [];
  const ok = all.filter((r) => r.games >= MIN_GAMES);
  let favourite = ok.length ? ok.reduce((best, r) => (rate(r) > rate(best) || (rate(r) === rate(best) && diffOf(r) > diffOf(best)) ? r : best)) : null;
  let toughest = ok.length ? ok.reduce((worst, r) => (rate(r) < rate(worst) || (rate(r) === rate(worst) && diffOf(r) < diffOf(worst)) ? r : worst)) : null;
  if (ok.length === 1) { if (rate(ok[0]) >= 0.5) toughest = null; else favourite = null; }   /* one opponent cannot be both */
  const top = all.length ? Math.max(...all.map((r) => r.games)) : 0;
  return { favourite, toughest, most: all.filter((r) => r.games === top), games: top };
}

const who = (ctx, r, cls = "") => `<span class="mh-who ${cls}"><span class="px-tick" style="background:${ctx.colourOf(r.user_id)}" aria-hidden="true"></span>${managerHtml(ctx.nameOf(r.user_id), r.user_id, "mh-name")}</span>`;
const recordHtml = (r) => `<strong class="mh-rec ${r.games < MIN_GAMES ? "is-small" : tone(r)}" data-hrec>${rec(r)}</strong>${r.games < MIN_GAMES ? `<span class="mh-small" data-small>${escapeHtml(T.small)}</span>` : ""}`;
const playoffsText = (r) => (r.playoff_wins + r.playoff_losses ? `${r.playoff_wins}–${r.playoff_losses}` : DASH);
const lastText = (r) => (r.last ? T.lastOf(T.resultWords[r.last.result] || r.last.result, f1(r.last.points), f1(r.last.opp_points), r.last.week, r.last.season) : DASH);
const isRival = (ctx, r) => Boolean(ctx.me.current && ctx.me.rival && String(ctx.me.rival.user_id) === String(r.user_id));

function barHtml(d, top) {
  const share = top ? Math.min(1, Math.abs(d) / top) * 100 : 0;
  return `<span class="mh-div" aria-hidden="true"><span class="mh-neg">${d < 0 ? `<i style="width:${share.toFixed(1)}%"></i>` : ""}</span><span class="mh-pos">${d > 0 ? `<i style="width:${share.toFixed(1)}%"></i>` : ""}</span></span>`;
}

function tableHtml(ctx, rows, top) {
  const body = rows.map((r) => {
    const d = diffOf(r);
    return `<tr class="mh-tr${isRival(ctx, r) ? " is-rival" : ""}" data-opp="${escapeHtml(r.user_id)}">
        <th scope="row" class="mh-l">${who(ctx, r)}${isRival(ctx, r) ? `<span class="mh-tag">${escapeHtml(T.rivalTag)}</span>` : ""}</th>
        <td class="mh-recc">${recordHtml(r)}</td><td class="mh-po">${escapeHtml(playoffsText(r))}</td>
        <td class="mh-barc">${barHtml(d, top)}</td><td class="mh-d ${d >= 0 ? "is-up" : "is-down"}" data-hdiff>${escapeHtml(signed(d, 1))}</td>
        <td class="mh-last">${escapeHtml(lastText(r))}</td></tr>`;
  }).join("");
  return `<table class="mh-table"><thead><tr><th scope="col" class="mh-l">${escapeHtml(T.h.opponent)}</th><th scope="col">${escapeHtml(T.h.record)}</th><th scope="col">${escapeHtml(T.h.playoffs)}</th>
      <th scope="col" class="mh-barc">${escapeHtml(T.h.diff)}</th><th scope="col" class="mh-d">${escapeHtml(T.h.points)}</th><th scope="col">${escapeHtml(T.h.last)}</th></tr></thead><tbody>${body}</tbody></table>`;
}

function listHtml(ctx, rows, top) {
  const head = `<div class="mh-phead" aria-hidden="true"><span>${escapeHtml(T.h.opponent)}</span><span>${escapeHtml(T.h.record)}</span><span class="mh-d">${escapeHtml(T.h.points)}</span></div>`;
  return head + rows.map((r) => {
    const d = diffOf(r);
    return `<details class="mh-row${isRival(ctx, r) ? " is-rival" : ""}" data-hrow="${escapeHtml(r.user_id)}" data-opp="${escapeHtml(r.user_id)}"><summary class="mh-sum" data-hrow="${escapeHtml(r.user_id)}">
        <span class="mh-l"><span class="mh-chev" aria-hidden="true"></span>${who(ctx, r)}</span><span class="mh-recc">${recordHtml(r)}</span>
        <span class="mh-dc"><strong class="mh-d ${d >= 0 ? "is-up" : "is-down"}" data-hdiff>${escapeHtml(signed(d, 1))}</strong>${barHtml(d, top)}</span></summary>
        <dl class="mh-more"><div><dt>${escapeHtml(T.h.playoffs)}</dt><dd>${escapeHtml(playoffsText(r))}</dd></div><div><dt>${escapeHtml(T.h.last)}</dt><dd>${escapeHtml(lastText(r))}</dd></div></dl></details>`;
  }).join("");
}

/* The first week still to play in which the two meet (4.16.5.2), from the schedule file. */
export function nextMeeting(ctx, rival) {
  const season = ((ctx.schedule || {}).seasons || {})[ctx.season];
  const mine = ((season || {}).ranks || []).find((r) => String(r.user) === String(ctx.me.user_id));
  const cell = ((mine || {}).cells || []).find((c) => c.upcoming && String(c.opp) === String(rival));
  return cell ? cell.week : null;
}

function rivalHtml(ctx) {
  const m = ctx.me;
  if (!m.current || !m.rival) return "";
  const r = (m.head_to_head || []).find((x) => String(x.user_id) === String(m.rival.user_id));
  const week = nextMeeting(ctx, m.rival.user_id);
  const note = !r ? "" : r.playoff_losses ? T.playoffLosses(r.playoff_losses, r.losses) : r.playoff_wins ? T.playoffWins(r.playoff_wins, r.wins) : T.meetings(r.games);
  return `<section class="mg-card mv-card" data-card="rival" style="--rc:${ctx.colourOf(m.rival.user_id)}"><span class="mv-band" aria-hidden="true"></span>
      <h2 class="mv-k">${escapeHtml(T.rival)}</h2><p class="mv-name">${managerHtml(ctx.nameOf(m.rival.user_id), m.rival.user_id)}</p>
      ${r ? `<p class="mv-rec ${tone(r)}" data-rivalrec>${rec(r)}</p><p class="mv-note">${escapeHtml(note)}</p>` : ""}
      ${week ? `<p class="mv-next"><a class="px-link" href="${escapeHtml(ctx.weekHref(week))}" data-nextmeeting="${week}">${escapeHtml(T.nextMeeting(week))}</a></p>` : ""}</section>`;
}

function titlesHtml(ctx) {
  const t = titlesOf(ctx.me);
  const row = (key, label, name, value, cls = "") => `<div class="mo-row" data-title="${key}"><dt>${escapeHtml(label)}</dt><dd><span class="mo-name">${name}</span>${value ? `<strong class="mo-v ${cls}">${escapeHtml(value)}</strong>` : ""}</dd></div>`;
  const one = (r) => (r ? managerHtml(ctx.nameOf(r.user_id), r.user_id) : DASH);
  return `<section class="mg-card mo-card" data-card="titles"><h2 class="mg-h">${escapeHtml(T.titles)}</h2><dl class="mo-rows">
      ${row("favourite", T.favourite, one(t.favourite), t.favourite ? rec(t.favourite) : "", "is-up")}
      ${row("toughest", T.toughest, one(t.toughest), t.toughest ? rec(t.toughest) : "", "is-down")}
      ${row("most", T.mostPlayed, t.most.length ? t.most.map((r) => managerHtml(ctx.nameOf(r.user_id), r.user_id)).join(", ") : DASH, t.games ? T.games(t.games) : "")}
    </dl><p class="mg-note">${escapeHtml(T.need(MIN_GAMES))}</p></section>`;
}

/* -- Scored Most Against (4.16.5.4, 4.16.5.4.1) ------------------------------------------------------------------ */

const againstRec = (r) => `${r.won}–${r.lost}${r.tied ? `–${r.tied}` : ""}`;

export function againstHtml(ctx) {
  const rows = ctx.me.against || [];
  const top = Math.max(...rows.map((r) => r.points), 0);
  const title = `<div class="px-top"><h2 class="mg-h">${escapeHtml(T.against2)}</h2><span class="mg-note">${escapeHtml(T.againstNote)}</span></div>`;
  if (!rows.length) return `<section class="mg-card ma-card" data-card="against">${title}<p class="px-none">${escapeHtml(T.againstNone)}</p></section>`;
  const ppg = (r) => f1(r.points / r.starts);
  /* above his usual game hurt this Manager: the worse colour (design.md, risk "Against Usual colour") */
  const usual = (r) => (r.usual == null ? DASH : signed(r.usual, 1));
  const hurt = (r) => (r.usual == null || Math.abs(r.usual) < 0.05 ? "" : r.usual > 0 ? "is-down" : "is-up");
  if (ctx.phone) {
    const items = rows.map((r) => `<li class="ma-item" data-aplayer="${escapeHtml(r.player_id)}">${pillHtml(r.position)}<span class="ma-who">${nameHtml(r.name, r.position, "nm ma-name", r.player_id)}
        <span class="ma-sub">${escapeHtml(T.agLine(r.starts, ppg(r), ctx.me.name, againstRec(r)))}</span></span><strong class="ma-pts" data-apoints>${f1(r.points)}</strong></li>`).join("");
    return `<section class="mg-card ma-card" data-card="against">${title}<ol class="ma-list">${items}</ol></section>`;
  }
  const body = rows.map((r) => `<tr class="ma-row" data-aplayer="${escapeHtml(r.player_id)}"><td class="ma-c-pos">${pillHtml(r.position)}</td><th scope="row" class="ma-c-name">${nameHtml(r.name, r.position, "nm ma-name", r.player_id)}</th>
      <td class="ma-c-n" data-astarts>${r.starts}</td><td class="ma-c-bar"><span class="ma-pt"><span class="ma-bar" aria-hidden="true"><i style="width:${(top ? (r.points / top) * 100 : 0).toFixed(1)}%"></i></span><strong class="ma-pts" data-apoints>${f1(r.points)}</strong></span></td><td class="ma-c-n" data-appg>${ppg(r)}</td><td class="ma-c-n ma-c-usual ${hurt(r)}" data-ausual>${escapeHtml(usual(r))}</td>
      <td class="ma-c-n ma-c-rec" data-arec>${againstRec(r)}</td><td class="ma-c-top" data-atop>${escapeHtml(T.agTop(f1(r.top.points), r.top.week, r.top.season))}</td></tr>`).join("");
  return `<section class="mg-card ma-card" data-card="against">${title}<table class="ma-table"><thead><tr><th scope="col" class="ma-c-pos"><span class="visually-hidden">${escapeHtml(T.ag.pos)}</span></th>
      <th scope="col" class="ma-c-name">${escapeHtml(T.ag.player)}</th><th scope="col" class="ma-c-n">${escapeHtml(T.ag.starts)}</th><th scope="col" class="ma-c-bar">${escapeHtml(T.ag.points)}</th>
      <th scope="col" class="ma-c-n">${escapeHtml(T.ag.ppg)}</th><th scope="col" class="ma-c-n ma-c-usual">${helpHtml("ma-help-usual", T.ag.usual, T.ag.usual, T.agUsualHelp)}</th>
      <th scope="col" class="ma-c-n ma-c-rec">${escapeHtml(T.ag.record(ctx.me.name))}</th><th scope="col" class="ma-c-top">${escapeHtml(T.ag.top)}</th></tr></thead><tbody>${body}</tbody></table></section>`;
}

export function h2hHtml(ctx) {
  const rows = rowsOf(ctx.me);
  const top = rows.length ? Math.max(...rows.map((r) => Math.abs(diffOf(r)))) : 0;
  const table = !rows.length ? `<p class="px-none">${escapeHtml(T.noGames)}</p>` : ctx.phone ? listHtml(ctx, rows, top) : tableHtml(ctx, rows, top);
  return `<div class="mh-side">${rivalHtml(ctx)}${titlesHtml(ctx)}</div><section class="mg-card mh-card" data-card="h2h">${table}</section>${againstHtml(ctx)}`;
}

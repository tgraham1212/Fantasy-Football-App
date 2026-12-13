/* The recap of a finished week on the Week tab (week-page 2.12.7, docs/next-site.md and docs/recap.md),
   laid out as canvas board R4-WeekFinal: the lead story and the six award cards beside how the Playoff
   Forecast moved, the two stories, the record line, and the season table with the week's top Players
   beside it (2.12.7.6, from site/data/<league>/leaders.json). The data is
   site/data/<league>/recaps/week_NN.json; the words come from recap-text.js; colours only from tokens.css. */

import { storyText, awardText, RECORD_TEXT } from "./recap-text.js?v=__BUILD__";
import { escapeHtml, fmt } from "./week-util.js?v=__BUILD__";
import { managerHtml, nameHtml } from "./names.js?v=__BUILD__";
import { movementChart } from "./movement.js?v=__BUILD__";
import { withLeague } from "./shell.js?v=__BUILD__";

export const BEING_WRITTEN = /*copy:NX-166*/"The recap for this week is being written. The results are below.";
const RESULT_TEXT = { W: /*copy:NX-170*/"won", L: /*copy:NX-171*/"lost", T: /*copy:NX-172*/"tied" };
const NUMBER_WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight"];
const pct = (p) => `${Math.round(p * 100)}%`;

function who(user, ctx) {
  return `<span class="who"><span class="who-dot" style="background:${ctx.colourOf(user)}"></span>${managerHtml(ctx.nameOf(user), user)}</span>`;
}

function storyHtml(story, ctx, cls, tag) {
  if (!story) return "";
  const t = storyText(story, ctx.names, ctx.textCtx);
  if (!t) return "";
  return `<article class="${cls}"><${tag} class="story-head">${escapeHtml(t.headline)}</${tag}><p class="story-line">${escapeHtml(t.line)}</p></article>`;
}

/* An award card: its name, a League record or Season best tag, the value (with the Player's name for
   Best Player and Costliest Player) and the Manager (2.12.7.2). */
function awardsHtml(awards, ctx) {
  return `<div class="awards">${awards.map((a) => {
    const t = awardText(a, ctx.names);
    if (!t) return "";
    const value = a.player ? `${a.player.name} ${t.value}` : t.value;
    const tone = a.kind === "costliest_player" ? " is-worse" : a.kind === "best_lineup" && a.value > 0 ? " is-better" : "";
    const tag = t.tag ? `<span class="award-tag tag-${a.tag === "league_record" ? "gold" : "silver"}">${escapeHtml(t.tag)}</span>` : "";
    return `<div class="award${a.tag === "league_record" ? " is-record" : ""}" data-award="${escapeHtml(a.kind)}" title="${escapeHtml(t.line)}">
      <span class="award-top"><span class="award-title">${escapeHtml(t.title)}</span>${tag}</span>
      <strong class="award-value${tone}${a.player ? " has-player" : ""}">${escapeHtml(value)}</strong>
      ${who(a.user, ctx)}
    </div>`;
  }).join("")}</div>`;
}

/* The movement chart is shared with Home (movement.js): this week's before and after, as in the recap file. */
function movementHtml(moves, ctx) {
  if (!moves || !moves.length) return "";
  return movementChart(moves.map((m) => ({ user: m.user, before: m.before, after: m.after })), ctx, {
    id: "movement-title", title: /*copy:NX-161*/"How the Playoff Forecast moved",
  });
}

/* One gold line, only in a week that set a league record: the record and how many of the league's
   weekly records the season now holds (2.12.7.4), linking to its Record Book category (2.12.7.4.1). */
function recordLineHtml(recap, ctx) {
  const held = recap.records_held || [];
  const fresh = held.find((h) => h.new);
  if (!fresh) return "";
  const n = NUMBER_WORDS[held.length] || String(held.length);
  const text = /*copy:NX-194*/`${ctx.nameOf(fresh.user)}'s ${fmt(fresh.value)} is the ${(RECORD_TEXT[fresh.kind] || "").toLowerCase()} in league history.`
    + " " + /*copy:NX-192*/`This season now holds ${n} of the league's weekly records.`;
  return `<section class="record-line">
    <span class="award-tag tag-gold">${/*copy:NX-195*/"League record"}</span>
    <p class="record-text">${escapeHtml(text)}</p>
    <a class="record-link" href="${withLeague(`history.html?tab=records&cat=${encodeURIComponent(fresh.kind)}`)}">${/*copy:NX-481*/"Open the Record Book"}</a>
  </section>`;
}

/* Points by week shaded by that week's rank, most to fewest: blue for the most, red for the fewest,
   no shade in the middle (2.12.7.5), with a won or lost mark in the corner. Each regular-season week after
   the recap's week is a dashed cell naming the opponent, read from the season's entry in schedule.json
   (ctx.schedule), as on the Season page (1.6.6); without that file the table holds the played weeks only. */
export function heatStep(rank, teams) {
  if (teams < 2) return 0;
  const step = Math.round(((rank - 1) / (teams - 1)) * 6);   // 0 (most) .. 6 (fewest)
  return 3 - step;                                            // +3 most blue .. -3 most red
}

function tableHtml(recap, ctx) {
  const rows = recap.season_table || [];
  if (!rows.length) return "";
  const weeks = rows[0].weeks.map((w) => w.week);
  const teams = rows.length;
  const entry = ctx.schedule || {};
  const regular = entry.weeks || [];
  const later = regular.includes(recap.week) ? regular.filter((w) => w > recap.week) : [];   // none in the playoffs
  const oppOf = new Map();
  for (const r of entry.ranks || []) for (const c of r.cells || []) oppOf.set(`${r.user}|${c.week}`, c.opp);
  const head = `<tr><th scope="col" class="st-name"><span class="visually-hidden">${/*copy:NX-167*/"Manager"}</span></th>
    ${[...weeks, ...later].map((w) => `<th scope="col"${w === recap.week ? ' class="is-now"' : ""}>${/*copy:NX-196*/`W${w}`}</th>`).join("")}
    <th scope="col" class="st-rec">${/*copy:NX-168*/"Record"}</th><th scope="col" class="st-pf">${/*copy:NX-169*/"Points"}</th></tr>`;
  const body = rows.map((r) => {
    const byWeek = new Map(r.weeks.map((w) => [w.week, w]));
    const cells = weeks.map((wk) => {
      const w = byWeek.get(wk);
      if (!w) return "<td></td>";
      const step = heatStep(w.rank, teams);
      const shade = step > 0 ? `heat-b${step}` : step < 0 ? `heat-w${-step}` : "heat-0";
      return `<td class="st-cell ${shade}${wk === recap.week ? " is-now" : ""}" data-rank="${w.rank}" data-result="${w.result}">${Math.round(w.points)}<span class="st-mark mark-${w.result}" aria-hidden="true"></span><span class="visually-hidden">, ${RESULT_TEXT[w.result]}</span></td>`;
    }).join("");
    const ahead = later.map((wk) => {
      const opp = oppOf.get(`${r.user}|${wk}`);
      return opp == null ? "<td></td>" : `<td class="st-up" data-week="${wk}"><span class="st-opp" title="${escapeHtml(ctx.nameOf(opp))}"><span class="visually-hidden">${/*copy:NX-1633*/"plays"} </span>${escapeHtml(ctx.nameOf(opp))}</span></td>`;
    }).join("");
    const rec = `${r.record.w}–${r.record.l}${r.record.t ? `–${r.record.t}` : ""}`;
    return `<tr data-user="${escapeHtml(r.user)}"><th scope="row" class="st-name"><span class="who"><span class="tick" style="background:${ctx.colourOf(r.user)}"></span>${managerHtml(ctx.nameOf(r.user), r.user)}</span></th>${cells}${ahead}<td class="st-rec">${rec}</td><td class="st-pf">${Math.round(r.points_for)}</td></tr>`;
  }).join("");
  const key = `<div class="st-key" aria-hidden="true"><span>${/*copy:NX-197*/"Shade: rank that week in points, most to fewest"}</span>
    <span class="st-ramp">${["b3", "b2", "b1", "0", "w1", "w2", "w3"].map((s) => `<i class="heat-${s}"></i>`).join("")}</span>
    <span><span class="st-mark mark-W"></span> ${/*copy:NX-198*/"Won"}</span><span><span class="st-mark mark-L"></span> ${/*copy:NX-199*/"Lost"}</span></div>`;
  return `<section class="season-table" aria-labelledby="season-title">
    <div class="st-headrow"><h3 id="season-title" class="recap-h">${/*copy:NX-162*/`The season through week ${recap.week}`}</h3>${key}</div>
    <div class="st-scroll" tabindex="0" role="region" aria-labelledby="season-title"><table class="st">${head}${body}</table></div>
  </section>`;
}

/* The week's top 3 Players at each position of the league's leaders file (2.12.7.6), each with his points and
   his Manager, tagged Bench when not started, or Free agent. Beside the table at 1000 px and wider, under it
   below (2.12.7.6.1). Nothing is drawn without the leaders file or the week's lists. */
function topsHtml(recap, ctx) {
  const file = ctx.leaders;
  const rows = file && String(file.season) === String(recap.season) ? (file.weeks || {})[String(recap.week)] : null;
  if (!rows) return "";
  const cards = (file.positions || []).filter((p) => (rows[p] || []).length).map((pos) => {
    const list = rows[pos].slice(0, 3).map((r, i) => {
      const [kind, uid] = r.where || ["fa", null];
      const by = kind === "fa" || !uid
        ? `<span class="tp-tag is-fa">${/*copy:NX-1645*/"Free agent"}</span>`
        : `<span class="who"><span class="tick" style="background:${ctx.colourOf(uid)}"></span>${managerHtml(ctx.nameOf(uid), uid)}</span>${kind === "bench" ? `<span class="tp-tag">${/*copy:NX-1646*/"Bench"}</span>` : ""}`;
      return `<li class="tp-row" data-pid="${escapeHtml(r.pid)}" data-where="${escapeHtml(kind)}"><span class="tp-rk">${i + 1}</span>${nameHtml(r.name, pos, "nm tp-nm", r.pid)}<span class="tp-pt">${fmt(r.pts)}</span><span class="tp-by">${by}</span></li>`;
    }).join("");
    return `<div class="tp-card" data-pos="${escapeHtml(pos)}"><span class="pill pos-${escapeHtml(pos.toLowerCase())}">${escapeHtml(pos)}</span><ol class="tp-list">${list}</ol></div>`;
  }).join("");
  return `<section class="top-players" aria-labelledby="tops-title">
    <h3 id="tops-title" class="recap-h">${/*copy:NX-1644*/`Top Players of week ${recap.week}`}</h3>
    <div class="tp-cards">${cards}</div>
  </section>`;
}

/* The Record and Points columns hold to the right while the weeks scroll (2.12.7.5.1): Record sits as far
   from the right edge as the Points column is wide. */
function pinTotals(container) {
  const table = container.querySelector(".st");
  const pf = table && table.querySelector("td.st-pf");
  if (pf) table.style.setProperty("--pf-w", `${pf.getBoundingClientRect().width + 3}px`);
}

/* ctx: { names: {user: name}, colourOf(user), nameOf(user), playoffTeams, schedule, leaders } */
export function renderRecap(container, recap, ctx) {
  if (!recap) {
    container.innerHTML = `<p class="recap-pending">${BEING_WRITTEN}</p>`;
    return;
  }
  const c = { ...ctx, textCtx: { season: recap.season, week: recap.week } };
  container.innerHTML = `
    <div class="recap-top">
      <div class="recap-lead">${storyHtml(recap.lead, c, "lead-story", "h2")}${awardsHtml(recap.awards || [], c)}</div>
      ${recap.movement ? movementHtml(recap.movement, c) : ""}
    </div>
    <div class="recap-stories">${(recap.stories || []).map((s) => storyHtml(s, c, "story", "h3")).join("")}</div>
    ${recordLineHtml(recap, c)}
    <div class="recap-table-row">${tableHtml(recap, c)}${topsHtml(recap, c)}</div>`;
  pinTotals(container);
  if (document.fonts) document.fonts.ready.then(() => pinTotals(container));
}

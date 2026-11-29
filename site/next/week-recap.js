/* The recap of a finished week on the Week tab (week-page 2.12.7, docs/next-site.md and docs/recap.md),
   laid out as canvas board R4-WeekFinal: the lead story and the six award cards beside how the Playoff
   Forecast moved, the two stories, the record line, and the season table. The data is
   site/data/<league>/recaps/week_NN.json; the words come from recap-text.js; colours only from tokens.css. */

import { storyText, awardText, RECORD_TEXT } from "./recap-text.js?v=__BUILD__";
import { escapeHtml, fmt } from "./week-util.js?v=__BUILD__";

export const BEING_WRITTEN = /*copy:NX-166*/"The recap for this week is being written. The results are below.";
const RESULT_TEXT = { W: /*copy:NX-170*/"won", L: /*copy:NX-171*/"lost", T: /*copy:NX-172*/"tied" };
const NUMBER_WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight"];
const pct = (p) => `${Math.round(p * 100)}%`;
const MOVE_EPS = 0.005;   // under half a point counts as no move

function who(user, ctx) {
  return `<span class="who"><span class="who-dot" style="background:${ctx.colourOf(user)}"></span>${escapeHtml(ctx.nameOf(user))}</span>`;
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

/* One row per Manager: a grey dot before the week and a white dot after, joined by a blue (rise) or
   red (fall) line on a fixed 0-100% track (positioned in %, so the dots stay round at any width);
   rows by the after value, with a dashed line below the last playoff place (2.12.7.3). */
function movementHtml(moves, ctx) {
  if (!moves || !moves.length) return "";
  const rows = moves.map((m, i) => {
    const before = m.before == null ? m.after : m.before;
    const change = m.after - before;
    const dir = change > MOVE_EPS ? "up" : change < -MOVE_EPS ? "down" : "flat";
    const at = (p) => `${(p * 100).toFixed(1)}%`;
    const cut = i === ctx.playoffTeams - 1 ? " is-cut" : "";
    const delta = Math.round(change * 100);
    return `<div class="move-row${cut}" data-user="${escapeHtml(m.user)}" data-dir="${dir}">
      ${who(m.user, ctx)}
      <span class="move-track" aria-hidden="true">
        <span class="move-line" style="left:${at(Math.min(before, m.after))};width:${at(Math.abs(change))}"></span>
        <span class="move-before" style="left:${at(before)}"></span>
        <span class="move-after" style="left:${at(m.after)}"></span>
      </span>
      <strong class="move-after-text">${pct(m.after)}</strong>
      <span class="move-delta">${delta === 0 ? "0" : `${delta > 0 ? "+" : "−"}${Math.abs(delta)}`}</span>
    </div>`;
  }).join("");
  const label = moves.map((m) => /*copy:NX-173*/`${ctx.nameOf(m.user)} ${pct(m.before == null ? m.after : m.before)} to ${pct(m.after)}`).join(", ");
  return `<section class="movement" aria-labelledby="movement-title">
    <h3 id="movement-title" class="recap-h">${/*copy:NX-161*/"How the Playoff Forecast moved"}</h3>
    <div class="move-rows" role="img" aria-label="${escapeHtml(label)}">${rows}</div>
  </section>`;
}

/* One gold line, only in a week that set a league record: the record and how many of the league's
   weekly records the season now holds (2.12.7.4). */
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
  </section>`;
}

/* Points by week shaded by that week's rank, most to fewest: blue for the most, red for the fewest,
   no shade in the middle (2.12.7.5), with a won or lost mark in the corner. */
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
  const head = `<tr><th scope="col" class="st-name"><span class="visually-hidden">${/*copy:NX-167*/"Manager"}</span></th>
    ${weeks.map((w) => `<th scope="col"${w === recap.week ? ' class="is-now"' : ""}>${/*copy:NX-196*/`W${w}`}</th>`).join("")}
    <th scope="col">${/*copy:NX-168*/"Record"}</th><th scope="col">${/*copy:NX-169*/"Points"}</th></tr>`;
  const body = rows.map((r) => {
    const byWeek = new Map(r.weeks.map((w) => [w.week, w]));
    const cells = weeks.map((wk) => {
      const w = byWeek.get(wk);
      if (!w) return "<td></td>";
      const step = heatStep(w.rank, teams);
      const shade = step > 0 ? `heat-b${step}` : step < 0 ? `heat-w${-step}` : "heat-0";
      return `<td class="st-cell ${shade}${wk === recap.week ? " is-now" : ""}" data-rank="${w.rank}" data-result="${w.result}">${Math.round(w.points)}<span class="st-mark mark-${w.result}" aria-hidden="true"></span><span class="visually-hidden">, ${RESULT_TEXT[w.result]}</span></td>`;
    }).join("");
    const rec = `${r.record.w}–${r.record.l}${r.record.t ? `–${r.record.t}` : ""}`;
    return `<tr data-user="${escapeHtml(r.user)}"><th scope="row" class="st-name"><span class="who"><span class="tick" style="background:${ctx.colourOf(r.user)}"></span>${escapeHtml(ctx.nameOf(r.user))}</span></th>${cells}<td class="st-rec">${rec}</td><td class="st-pf">${Math.round(r.points_for)}</td></tr>`;
  }).join("");
  const key = `<div class="st-key" aria-hidden="true"><span>${/*copy:NX-197*/"Shade: rank that week in points, most to fewest"}</span>
    <span class="st-ramp">${["b3", "b2", "b1", "0", "w1", "w2", "w3"].map((s) => `<i class="heat-${s}"></i>`).join("")}</span>
    <span><span class="st-mark mark-W"></span> ${/*copy:NX-198*/"Won"}</span><span><span class="st-mark mark-L"></span> ${/*copy:NX-199*/"Lost"}</span></div>`;
  return `<section class="season-table" aria-labelledby="season-title">
    <div class="st-headrow"><h3 id="season-title" class="recap-h">${/*copy:NX-162*/`The season through week ${recap.week}`}</h3>${key}</div>
    <div class="st-scroll" tabindex="0" role="region" aria-labelledby="season-title"><table class="st">${head}${body}</table></div>
  </section>`;
}

/* ctx: { names: {user: name}, colourOf(user), nameOf(user), playoffTeams } */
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
    ${tableHtml(recap, c)}`;
}

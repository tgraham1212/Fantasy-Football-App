/* One game in full for the Week tab at /next/ (week-page 2.12.2, docs/next-site.md): the scoreboard,
   both lineups side by side slot by slot (2.12.2.1) with win probability added bars (2.12.2.1.1),
   both benches side by side (2.12.2.2), each team's lineup choices and the range of likely final
   scores (Observable Plot, the shared chart style 9.9.8). Every Player row, starter or bench, carries a
   tag while he plays and once he has finished (2.12.2.4, 2.12.2.5), a score shaded by that status
   (2.12.2.6), his Projection under it (2.12.2.7: the live Projection with its change for a starter who is
   playing, 2.12.2.7.1) and his stat line under his name (2.12.2.9). Elements whose numbers a live update can
   change carry data-flash keys, which week.js highlights (2.12.4.3). */

import { gridMark, plotDefaults, token } from "./charts.js?v=__BUILD__";
import { managerHtml, nameHtml } from "./names.js?v=__BUILD__";
import { chipsHtml, escapeHtml, fmt, isPreKickoff, kickoffText, scoreOf, statLineItems, teamColour, teamUser, winBarHtml, wpaText } from "./week-util.js?v=__BUILD__";

const SLOT_LABEL = { FLEX: "FLX", SUPER_FLEX: "SF", REC_FLEX: "RWT", WRRB_FLEX: "W/R", IDP_FLEX: "IDP" };
const WPA_FULL = 0.15; // a bar reaches full length at 15 points of win probability either way (2.12.2.1.1)
const STARTERS_DONE = new Set(["starters_done", "starters_done_bench_playing", "all_done"]); // card states O1, O2, O3
const GROUPS = [
  ["bench", /*copy:NX-58*/"Bench"],
  ["ir", /*copy:NX-59*/"IR"],
  ["taxi", /*copy:NX-60*/"Taxi"],
];

const TOTAL = /*copy:NX-69*/"Total";
const tick = (colour) => `<span class="tick" style="background:${colour}"></span>`;
const posClass = (pos) => `pos-${escapeHtml(String(pos || "").toLowerCase())}`;

/* -- scoreboard --------------------------------------------------------------------------------------- */

function scoreboard(game, ctx) {
  const { kind, teamOf } = ctx;
  const pre = isPreKickoff(game);
  const final = kind === "final" || game.state === "final";
  const [a, b] = game.teams;
  const side = (t, align) => {
    const rec = teamOf(t.roster_id) || {};
    const record = rec.wins != null ? `${rec.wins}&#8211;${rec.losses}` : "";
    const playoffs = rec.playoffs != null ? /*copy:NX-61*/`Playoffs ${Math.round(rec.playoffs * 100)}%` : "";
    const sub = final ? /*copy:NX-62*/`Forecast ${fmt(t.mean)} at kickoff`
      : pre ? /*copy:NX-63*/`Forecast ${fmt(t.mean)}`
        : /*copy:NX-64*/`Forecast ${fmt(t.mean)}, ${t.to_play ?? 0} to play`;
    return `<div class="sb-side is-${align}">
      <span class="sb-name">${tick(teamColour(teamOf, t.roster_id))}${managerHtml(t.display_name, teamUser(teamOf, t.roster_id))}</span>
      <span class="sb-team">${escapeHtml(t.team_name || "")}</span>
      <span class="sb-record">${[record, playoffs].filter(Boolean).join(", ")}</span>
      <strong class="sb-score" data-flash="t:${escapeHtml(game.key)}:${t.roster_id}">${fmt(scoreOf(t, game, kind))}</strong>
      <span class="sb-sub">${sub}</span>
    </div>`;
  };
  const pa = Math.round(a.win_prob * 100);
  const note = final ? /*copy:NX-65*/"at kickoff" : pre ? /*copy:NX-66*/"Forecast" : /*copy:NX-67*/"to win";
  // Live while the page is Live (9.9.9) and a starter of either team is playing (2.12.2.10)
  const playing = ctx.live && !final && game.teams.some((t) => (t.lineup || []).some((r) => r.status === "in_progress"));
  const pill = playing ? `<span class="sb-live"><span class="playing" aria-hidden="true"></span>${/*copy:NX-1627*/"Live"}</span>` : "";
  return `<div class="scoreboard">
    ${side(a, "left")}
    <div class="sb-mid">${pill}<strong class="sb-pct">${pa}%</strong><span class="sb-note">${note}</span></div>
    ${side(b, "right")}
    ${winBarHtml(game, teamOf, "sb-bar")}
  </div>`;
}

/* -- starters side by side ---------------------------------------------------------------------------- */

/* The bar runs from the centre line toward the side he moved the game; the number sits against the
   centre line on the other side (2.12.2.1.1). */
export function wpaBar(wpa) {
  if (wpa == null) return `<span class="wpa is-none"><span class="wpa-track"><i class="wpa-axis"></i></span></span>`;
  const half = Math.min(Math.abs(wpa) / WPA_FULL, 1) * 50;
  const dir = wpa >= 0 ? "up" : "down";
  return `<span class="wpa"><span class="wpa-track"><i class="wpa-axis"></i><i class="wpa-fill is-${dir}" style="width:${half.toFixed(1)}%"></i><span class="wpa-val is-${dir}">${wpaText(wpa)}</span></span></span>`;
}

const OUT = /*copy:NX-1573*/"Out";
const isOut = (r) => Boolean(r && r.out) && !r.status && r.points == null;

/* -- one Player's status, tag, score and Projection (starters, bench and taxi alike) ------------------- */

const statusOf = (r) => (r.status === "in_progress" ? "playing" : r.status === "final" ? "final" : "ahead");

/* Playing: a pulsing dot with the quarter and clock (2.12.2.4). Finished: "Final", in a live week only,
   since in a finished week every Player is final (2.12.2.5). */
function tagHtml(r, ctx) {
  const st = statusOf(r);
  if (st === "playing" && !ctx.done) {
    return `<span class="ptag is-live"><span class="playing" role="img" aria-label="${/*copy:NX-68*/"Playing now"}"></span>${escapeHtml(r.clock || /*copy:NX-1576*/"Live")}</span>`;
  }
  if (st === "final" && !ctx.done) return `<span class="ptag is-final">${/*copy:NX-1577*/"Final"}</span>`;
  return "";
}

/* The change of a live Projection from the pregame one, to one decimal, with an up or down mark (2.12.2.7.1);
   nothing when the two show the same number. */
function deltaHtml(live, pregame) {
  const d = Number(fmt(live)) - Number(fmt(pregame));
  if (!d) return "";
  const up = d > 0;
  return `<span class="lu-delta is-${up ? "up" : "down"}"><span aria-hidden="true">${up ? "&#9650;" : "&#9660;"}</span><span class="visually-hidden">${up ? /*copy:NX-1628*/"up" : /*copy:NX-1629*/"down"}</span>${fmt(Math.abs(d))}</span>`;
}

/* The score, shaded green while he plays and neutral once he has finished, a dash before (2.12.2.6), with
   his Projection under it in every state (2.12.2.7): the live Projection and its change for a starter who is
   playing, the pregame Projection otherwise, or "Out" for a Player ruled out (2.12.2.3). ``fk`` is the row's
   key for the change highlight. */
function scoreHtml(r, align, fk, cls = "") {
  if (!r) return "<span></span>";
  const st = r.points == null ? "ahead" : statusOf(r);
  const pts = r.points == null ? "&#8211;" : fmt(r.points);
  const live = st === "playing" && r.live_projected != null;
  const under = isOut(r) ? `<span class="lu-proj is-out">${OUT}</span>`
    : live ? `<span class="lu-proj is-live">${/*copy:NX-1630*/`Proj ${fmt(r.live_projected)}`}</span>${r.projected == null ? "" : deltaHtml(r.live_projected, r.projected)}`
      : r.projected == null ? "" : `<span class="lu-proj">${/*copy:NX-1578*/`Proj ${fmt(r.projected)}`}</span>`;
  const flash = r.player_id ? ` data-flash="p:${escapeHtml(fk)}:${escapeHtml(r.player_id)}"` : "";
  return `<span class="lu-score is-${align}"><strong class="lu-pts${cls ? ` ${cls}` : ` is-${align}`} st-${st}"${flash}>${pts}</strong>${under}</span>`;
}

/* The stat line under a Player's name: the stats that scored, as the week file lists them (2.12.2.9). */
function statsHtml(r, fk) {
  const items = statLineItems(r.stats);   // each item stays whole, so the line breaks after a comma
  if (!items.length) return "";
  const spans = items.map((item, i) => `<span class="stat-item">${escapeHtml(item)}${i < items.length - 1 ? "," : ""}</span>`).join(" ");
  return `<span class="cell-stats" data-flash="s:${escapeHtml(fk)}:${escapeHtml(r.player_id)}">${spans}</span>`;
}

function starterCell(r, align, ctx, fk) {
  const name = r.player_id ? nameHtml(r.name, r.position, "nm", r.player_id) : `<span class="nm is-empty">${escapeHtml(r.name)}</span>`;
  const line = tagHtml(r, ctx) || (!r.status && r.kickoff && !isOut(r) ? `<span class="cell-meta">${escapeHtml(kickoffText(r.kickoff))}</span>` : "");
  return `<span class="cell is-${align}">
    <span class="cell-name">${name}</span>
    ${line}
    ${r.player_id ? statsHtml(r, fk) : ""}
    ${wpaBar(r.wpa)}
  </span>`;
}

function starters(game, ctx) {
  const [a, b] = game.teams;
  const ka = `${game.key}:${a.roster_id}`, kb = `${game.key}:${b.roster_id}`;
  const rows = (a.lineup || []).map((ra, i) => {
    const rb = (b.lineup || [])[i] || {};
    const slot = SLOT_LABEL[ra.slot] || ra.slot || ra.position || "";
    return `<div class="lu-row">
      ${starterCell(ra, "left", ctx, ka)}
      <span class="lu-wpa is-left">${wpaBar(ra.wpa)}</span>
      ${scoreHtml(ra, "left", ka)}
      <span class="slot ${posClass(ra.slot === "FLEX" ? "flex" : ra.position)}">${escapeHtml(slot)}</span>
      ${rb.slot ? scoreHtml(rb, "right", kb) : "<span></span>"}
      <span class="lu-wpa is-right">${rb.slot ? wpaBar(rb.wpa) : ""}</span>
      ${rb.slot ? starterCell(rb, "right", ctx, kb) : "<span></span>"}
    </div>`;
  }).join("");
  const pre = isPreKickoff(game);
  const total = pre ? "" : `<div class="lu-row lu-total">
      <span class="cell is-left">${TOTAL}</span><span class="lu-wpa"></span><span class="lu-score is-left"><strong class="lu-pts" data-flash="t:${escapeHtml(ka)}">${fmt(scoreOf(a, game, ctx.kind))}</strong></span>
      <span></span><span class="lu-score is-right"><strong class="lu-pts" data-flash="t:${escapeHtml(kb)}">${fmt(scoreOf(b, game, ctx.kind))}</strong></span><span class="lu-wpa"></span><span class="cell is-right">${TOTAL}</span>
    </div>`;
  const key = `<span class="wpa-key">${/*copy:NX-70*/"Win probability added"}<svg width="44" height="10" viewBox="0 0 44 10" aria-hidden="true"><rect x="2" y="2" width="18" height="6" rx="2" class="k-down"></rect><rect x="24" y="2" width="18" height="6" rx="2" class="k-up"></rect></svg></span>`;
  return `<section class="panel lineups" aria-labelledby="h-starters">
    <div class="panel-head"><h3 id="h-starters" class="panel-title">${/*copy:NX-71*/"Starters"}</h3>${key}</div>
    <div class="lu-row lu-heads"><span class="cell is-left">${tick(teamColour(ctx.teamOf, a.roster_id))}${managerHtml(a.display_name, teamUser(ctx.teamOf, a.roster_id))}</span><span class="lu-wpa"></span><span></span><span></span><span></span><span class="lu-wpa"></span>
      <span class="cell is-right">${managerHtml(b.display_name, teamUser(ctx.teamOf, b.roster_id))}${tick(teamColour(ctx.teamOf, b.roster_id))}</span></div>
    ${rows}${total}
  </section>`;
}

/* -- benches side by side ----------------------------------------------------------------------------- */

function benchCell(r, align, ctx, fk) {
  if (!r) return "<span></span><span></span>";
  const nm = `<span class="b-name is-${align}"><span class="pill ${posClass(r.position)}">${escapeHtml(r.position || "")}</span><span class="b-who">${nameHtml(r.name, r.position, "nm", r.player_id)}${tagHtml(r, ctx)}${statsHtml(r, fk)}</span></span>`;
  const val = scoreHtml(r, align, fk, "b-pts");
  return align === "left" ? nm + val : val + nm;
}

function benches(game, ctx) {
  const [a, b] = game.teams;
  const final = ctx.kind === "final";
  const sections = GROUPS.map(([key, label]) => {
    const la = (a.bench || []).filter((r) => r.group === key);
    const lb = (b.bench || []).filter((r) => r.group === key);
    const unknown = key === "ir" ? [a, b].filter((t) => t.ir_known === false) : [];
    if (!la.length && !lb.length && !unknown.length) return "";
    const id = `${game.key}:${key}`;
    const open = ctx.openGroups.has(id) || (key === "bench" && !ctx.openGroups.has(`${id}:closed`));
    const rows = [];
    for (let i = 0; i < Math.max(la.length, lb.length); i += 1) {
      rows.push(`<div class="b-row">${benchCell(la[i], "left", ctx, `${game.key}:${a.roster_id}`)}<span></span>${benchCell(lb[i], "right", ctx, `${game.key}:${b.roster_id}`)}</div>`);
    }
    const notes = unknown.map((t) => `<p class="b-note">${/*copy:NX-72*/`IR was not recorded for ${escapeHtml(t.display_name)} in week ${escapeHtml(ctx.week)}.`}</p>`).join("");
    const sum = (list) => list.reduce((s, r) => s + (r.points || 0), 0);
    const totals = final ? `<span class="b-totals">${fmt(sum(la))} and ${fmt(sum(lb))}</span>` : "";
    return `<details class="b-group" data-group="${escapeHtml(id)}"${open ? " open" : ""}>
      <summary data-focus-key="group:${escapeHtml(id)}"><span class="b-label">${escapeHtml(label)}</span><span class="b-count">${la.length} and ${lb.length}</span>${totals}</summary>
      ${rows.join("")}${notes}
    </details>`;
  }).join("");
  return `<section class="panel benches" aria-labelledby="h-benches">
    <div class="panel-head"><h3 id="h-benches" class="panel-title">${/*copy:NX-73*/"Benches"}</h3></div>${sections}
  </section>`;
}

function lineupChoices(game, ctx) {
  const items = game.teams.filter((t) => t.lineup_choices != null).map((t) => {
    const v = Number(t.lineup_choices);
    const cls = v > 0 ? "is-better" : v < 0 ? "is-worse" : "";
    return `<li><span class="lc-name">${tick(teamColour(ctx.teamOf, t.roster_id))}${managerHtml(t.display_name, teamUser(ctx.teamOf, t.roster_id))}</span><strong class="lc-val ${cls}">${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(1)}</strong></li>`;
  });
  if (!items.length) return "";
  return `<section class="panel choices" aria-labelledby="h-choices">
    <div class="panel-head"><h3 id="h-choices" class="panel-title">${/*copy:NX-74*/"Lineup choices"}</h3>
      <span class="panel-note">${/*copy:NX-75*/"Points against starting the highest Sleeper Projections on the roster"}</span></div>
    <ul class="lc-list">${items.join("")}</ul>
  </section>`;
}

/* -- score ranges -------------------------------------------------------------------------------------- */

/* The mean of one team's score range, for the kickoff Forecast of a live game whose starters are done. */
function rangeMean(hist, i) {
  const shares = hist.shares[i] || [];
  const total = shares.reduce((a, v) => a + v, 0);
  return total ? shares.reduce((a, v, j) => a + v * (hist.start + hist.width * (j + 0.5)), 0) / total : null;
}

/* Labels of one row: centred on their lines, turned away from each other when they would collide, and
   kept inside the frame. */
function labelMarks(items, dy, toPx, width) {
  const sorted = [...items].sort((a, b) => a.v - b.v);
  const close = sorted.length === 2 && Math.abs(toPx(sorted[1].v) - toPx(sorted[0].v)) < LABEL_GAP;
  return sorted.map((d, i) => {
    const px = toPx(d.v);
    const anchor = close ? (i === 0 ? "end" : "start") : px < LABEL_GAP / 2 ? "start" : px > width - LABEL_GAP / 2 ? "end" : "middle";
    return Plot.text([d], { x: "v", text: "label", fill: "t", frameAnchor: "top", textAnchor: anchor, dx: anchor === "end" ? -5 : anchor === "start" ? 5 : 0, dy, fontWeight: 700 });
  });
}

const LABEL_GAP = 104; // px: two labels of a row nearer than this turn away from each other
const DASH = "5 4";    // a Forecast line (2.12.2.8.1)

/* The ranges of likely final scores, or, once both starting lineups are finished and in a finished week,
   the kickoff ranges (2.12.2.8). Each Forecast is a dashed line and each settled or final score a solid
   line, in the Manager's colour with his name and the value on it (2.12.2.8.1). */
function drawRanges(box, game, ctx) {
  if (!box || !game.hist || !game.hist.shares || typeof Plot === "undefined") return false;
  const final = ctx.kind === "final" || game.state === "final";
  const settled = final || STARTERS_DONE.has(game.state);
  const atKickoff = final || (settled && Boolean(game.kickoff_hist));   // the chart shows the kickoff ranges
  const hist = settled && !final && game.kickoff_hist ? game.kickoff_hist : game.hist;
  const rows = [];
  game.teams.forEach((t, i) => (hist.shares[i] || []).forEach((s, j) => rows.push({ x: hist.start + hist.width * (j + 0.5), y: s, t: t.display_name })));
  const colours = game.teams.map((t) => {
    const rec = ctx.teamOf(t.roster_id);
    return token(rec && rec.colour ? `mgr-${rec.colour}` : "mgr-former");
  });
  const names = game.teams.map((t) => t.display_name);
  const line = (v, i) => ({ v, t: names[i], label: `${names[i]} ${fmt(v)}` });
  // a live game whose starters are done but whose file has no kickoff ranges (an older bundle) shows its scores only
  const forecasts = settled && !atKickoff ? [] : game.teams.map((t, i) => line(final || !atKickoff ? t.mean : rangeMean(hist, i), i)).filter((d) => d.v != null);
  const scores = settled ? game.teams.map((t, i) => line(scoreOf(t, game, ctx.kind), i)).filter((d) => d.v != null) : [];
  const width = Math.max(box.clientWidth, 280);
  const lo = Math.min(hist.start, ...forecasts.map((d) => d.v), ...scores.map((d) => d.v));
  const hi = Math.max(hist.start + hist.width * (hist.shares[0] || []).length, ...forecasts.map((d) => d.v), ...scores.map((d) => d.v));
  const toPx = (v) => 8 + ((v - lo) / (hi - lo || 1)) * (width - 16);
  const twoRows = scores.length && forecasts.length;
  const chart = Plot.plot(plotDefaults({
    width, height: twoRows ? 206 : 190, marginLeft: 8, marginRight: 8, marginTop: twoRows ? 40 : 24,
    x: { label: null, domain: [lo, hi], tickFormat: (d) => String(d) },
    y: { axis: null },
    color: { domain: names, range: colours },
    marks: [
      gridMark("x"),
      Plot.areaY(rows, { x: "x", y1: 0, y2: "y", fill: "t", fillOpacity: 0.28, curve: "basis" }),
      Plot.lineY(rows, { x: "x", y: "y", stroke: "t", strokeWidth: 1.5, curve: "basis" }),
      Plot.ruleX(forecasts, { x: "v", stroke: "t", strokeWidth: 2, strokeDasharray: DASH }),
      Plot.ruleX(scores, { x: "v", stroke: "t", strokeWidth: 3 }),
      ...labelMarks(forecasts, -10, toPx, width),
      ...labelMarks(scores, twoRows ? -26 : -10, toPx, width),
    ],
  }));
  // Plot labels its inner groups ("x-axis tick", ...); a plain <g> may not carry aria-label (axe
  // aria-prohibited-attr), and the chart is one image with one label below
  for (const el of chart.querySelectorAll("[aria-label], [aria-description]")) {
    el.removeAttribute("aria-label");
    el.removeAttribute("aria-description");
  }
  chart.setAttribute("role", "img");
  const marks = (scores.length ? scores : forecasts).map((d) => d.v);
  chart.setAttribute("aria-label", atKickoff ? /*copy:NX-76*/`Score ranges at kickoff, with the final scores ${fmt(marks[0])} and ${fmt(marks[1])} marked`
    : /*copy:NX-77*/`Likely final scores, ${names[0]} near ${fmt(marks[0])} and ${names[1]} near ${fmt(marks[1])}`);
  const sample = (dash, w) => `<svg width="26" height="8" viewBox="0 0 26 8" aria-hidden="true"><line x1="0" x2="26" y1="4" y2="4" stroke-width="${w}"${dash ? ` stroke-dasharray="${DASH}"` : ""}></line></svg>`;
  const key = document.createElement("div");
  key.className = "ranges-key";
  key.innerHTML = (forecasts.length ? `<span>${sample(true, 2)}${atKickoff ? /*copy:NX-1579*/"Forecast at kickoff" : /*copy:NX-1580*/"Forecast"}</span>` : "")
    + (scores.length ? `<span>${sample(false, 3)}${final ? /*copy:NX-1581*/"Final score" : /*copy:NX-1582*/"Score, unofficial"}</span>` : "");
  box.replaceChildren(chart, key);
  return true;
}

/* -- the view ------------------------------------------------------------------------------------------ */

export function renderGame(container, game, ctx) {
  const final = ctx.kind === "final" || game.state === "final";
  const step = (href, dir, label) => (href
    ? `<a class="game-step" href="${href}" aria-label="${escapeHtml(label)}" data-focus-key="step:${dir}"><span aria-hidden="true">${dir === "prev" ? "&lsaquo;" : "&rsaquo;"}</span></a>`
    : `<span class="game-step is-off" aria-hidden="true">${dir === "prev" ? "&lsaquo;" : "&rsaquo;"}</span>`);
  const nav = `<div class="game-nav">
    <a class="all-games" href="${ctx.listHref}" data-focus-key="all-games"><span aria-hidden="true">&lsaquo;</span> ${/*copy:NX-78*/"All games"}</a>
    <span class="game-pos">${step(ctx.prevHref, "prev", /*copy:NX-79*/"Previous game")}<span>${/*copy:NX-80*/`Game ${ctx.index + 1} of ${ctx.total}`}</span>${step(ctx.nextHref, "next", /*copy:NX-81*/"Next game")}</span>
  </div>`;
  const chips = chipsHtml(game, ctx.kind);
  const settled = final || (STARTERS_DONE.has(game.state) && Boolean(game.kickoff_hist));   // the chart shows the kickoff ranges (2.12.2.8)
  const title = settled ? /*copy:NX-82*/"How the result compares with what was expected" : /*copy:NX-83*/"Where the final scores could land";
  const rowCtx = { ...ctx, done: final };   // a finished week carries no tags (2.12.2.5)
  container.innerHTML = `${nav}
    <div class="game-head" tabindex="-1">${scoreboard(game, ctx)}${chips ? `<div class="game-chips">${chips}</div>` : ""}</div>
    ${starters(game, rowCtx)}
    ${benches(game, rowCtx)}
    ${lineupChoices(game, ctx)}
    <section class="panel ranges" aria-labelledby="h-ranges"><div class="panel-head"><h3 id="h-ranges" class="panel-title">${title}</h3></div><div class="ranges-chart"></div></section>`;
  const box = container.querySelector(".ranges-chart");
  if (!drawRanges(box, game, ctx)) container.querySelector(".ranges").remove();
  for (const d of container.querySelectorAll("details.b-group")) {
    d.addEventListener("toggle", () => {
      const id = d.dataset.group;
      if (d.open) { ctx.openGroups.add(id); ctx.openGroups.delete(`${id}:closed`); } else { ctx.openGroups.delete(id); ctx.openGroups.add(`${id}:closed`); }
    });
  }
}

/* One game in full for the Week tab at /next/ (week-page 2.12.2, docs/next-site.md): the scoreboard,
   both lineups side by side slot by slot (2.12.2.1) with win probability added bars (2.12.2.1.1),
   both benches side by side (2.12.2.2), each team's lineup choices and the range of likely final
   scores (Observable Plot, the shared chart style 9.9.8). */

import { gridMark, plotDefaults, token } from "./charts.js?v=__BUILD__";
import { managerHtml, nameHtml } from "./names.js?v=__BUILD__";
import { chipsHtml, escapeHtml, fmt, isPreKickoff, kickoffText, scoreOf, teamColour, teamUser, wpaText } from "./week-util.js?v=__BUILD__";

const SLOT_LABEL = { FLEX: "FLX", SUPER_FLEX: "SF", REC_FLEX: "RWT", WRRB_FLEX: "W/R", IDP_FLEX: "IDP" };
const WPA_FULL = 0.4; // a bar reaches full length at 40 points of win probability either way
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
      <strong class="sb-score">${fmt(scoreOf(t, game, kind))}</strong>
      <span class="sb-sub">${sub}</span>
    </div>`;
  };
  const pa = Math.round(a.win_prob * 100);
  const note = final ? /*copy:NX-65*/"at kickoff" : pre ? /*copy:NX-66*/"Forecast" : /*copy:NX-67*/"to win";
  return `<div class="scoreboard">
    ${side(a, "left")}
    <div class="sb-mid"><strong class="sb-pct">${pa}%</strong><span class="sb-note">${note}</span></div>
    ${side(b, "right")}
    <span class="winbar sb-bar" style="--a:${pa}%"></span>
  </div>`;
}

/* -- starters side by side ---------------------------------------------------------------------------- */

export function wpaBar(wpa) {
  if (wpa == null) return `<span class="wpa"><span class="wpa-track"><i class="wpa-axis"></i></span></span>`;
  const half = Math.min(Math.abs(wpa) / WPA_FULL, 1) * 50;
  const dir = wpa >= 0 ? "up" : "down";
  return `<span class="wpa"><span class="wpa-track"><i class="wpa-axis"></i><i class="wpa-fill is-${dir}" style="width:${half.toFixed(1)}%"></i></span><span class="wpa-val">${wpaText(wpa)}</span></span>`;
}

const OUT = /*copy:NX-1573*/"Out";
const isOut = (r) => Boolean(r && r.out) && !r.status && r.points == null;

function starterCell(r, align, ctx) {
  const final = ctx.kind === "final";
  const playing = !final && r.status === "in_progress";
  // a Player ruled out (his Projection withdrawn) reads "Out" in place of a Projection until his kickoff (2.12.2.3)
  const meta = [isOut(r) ? `<span class="is-out">${OUT}</span>` : `Proj ${fmt(r.projected)}`];
  if (!r.status && r.kickoff) meta.push(escapeHtml(kickoffText(r.kickoff)));
  const name = r.player_id ? nameHtml(r.name, r.position, "nm", r.player_id) : `<span class="nm is-empty">${escapeHtml(r.name)}</span>`;
  const dot = playing ? `<span class="playing" role="img" aria-label="${/*copy:NX-68*/"Playing now"}"></span>` : "";
  return `<span class="cell is-${align}">
    <span class="cell-name">${name}${dot}</span>
    <span class="cell-meta">${meta.join(" &#183; ")}</span>
    ${wpaBar(r.wpa)}
  </span>`;
}

function starters(game, ctx) {
  const [a, b] = game.teams;
  const rows = (a.lineup || []).map((ra, i) => {
    const rb = (b.lineup || [])[i] || {};
    const slot = SLOT_LABEL[ra.slot] || ra.slot || ra.position || "";
    const pts = (r) => (r.points == null ? "&#8211;" : fmt(r.points));
    return `<div class="lu-row">
      ${starterCell(ra, "left", ctx)}
      <span class="lu-wpa is-left">${wpaBar(ra.wpa)}</span>
      <strong class="lu-pts is-left">${pts(ra)}</strong>
      <span class="slot ${posClass(ra.slot === "FLEX" ? "flex" : ra.position)}">${escapeHtml(slot)}</span>
      <strong class="lu-pts is-right">${pts(rb)}</strong>
      <span class="lu-wpa is-right">${rb.slot ? wpaBar(rb.wpa) : ""}</span>
      ${rb.slot ? starterCell(rb, "right", ctx) : "<span></span>"}
    </div>`;
  }).join("");
  const pre = isPreKickoff(game);
  const total = pre ? "" : `<div class="lu-row lu-total">
      <span class="cell is-left">${TOTAL}</span><span class="lu-wpa"></span><strong class="lu-pts is-left">${fmt(scoreOf(a, game, ctx.kind))}</strong>
      <span></span><strong class="lu-pts is-right">${fmt(scoreOf(b, game, ctx.kind))}</strong><span class="lu-wpa"></span><span class="cell is-right">${TOTAL}</span>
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

function benchCell(r, align, ctx) {
  if (!r) return "<span></span><span></span>";
  let value = "";
  if (r.points != null) value = fmt(r.points);
  else if (isOut(r)) value = OUT;
  else if (r.projected != null) value = fmt(r.projected);
  const nm = `<span class="b-name is-${align}"><span class="pill ${posClass(r.position)}">${escapeHtml(r.position || "")}</span>${nameHtml(r.name, r.position, "nm", r.player_id)}</span>`;
  const val = `<span class="b-val is-${align}${r.points == null ? " is-proj" : ""}">${value}</span>`;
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
      rows.push(`<div class="b-row">${benchCell(la[i], "left", ctx)}<span></span>${benchCell(lb[i], "right", ctx)}</div>`);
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

function drawRanges(box, game, ctx) {
  const hist = game.hist;
  if (!box || !hist || !hist.shares || typeof Plot === "undefined") return false;
  const final = ctx.kind === "final" || game.state === "final";
  const rows = [];
  game.teams.forEach((t, i) => (hist.shares[i] || []).forEach((s, j) => rows.push({ x: hist.start + hist.width * (j + 0.5), y: s, t: t.display_name })));
  const colours = game.teams.map((t) => {
    const rec = ctx.teamOf(t.roster_id);
    return token(rec && rec.colour ? `mgr-${rec.colour}` : "mgr-former");
  });
  const names = game.teams.map((t) => t.display_name);
  const marks = game.teams.map((t) => (final ? t.actual : t.mean));
  const width = Math.max(box.clientWidth, 280);
  const chart = Plot.plot(plotDefaults({
    width, height: 170, marginLeft: 8, marginRight: 8,
    x: { label: null, tickFormat: (d) => String(d) },
    y: { axis: null },
    color: { domain: names, range: colours },
    marks: [
      gridMark("x"),
      Plot.areaY(rows, { x: "x", y1: 0, y2: "y", fill: "t", fillOpacity: 0.28, curve: "basis" }),
      Plot.lineY(rows, { x: "x", y: "y", stroke: "t", strokeWidth: 1.5, curve: "basis", strokeDasharray: (d) => (d.t === names[1] ? "4 3" : null) }),
      Plot.ruleX(marks.map((v, i) => ({ v, t: names[i] })), { x: "v", stroke: token("ink-2"), strokeWidth: 1.5, strokeDasharray: (d) => (d.t === names[1] ? "3 3" : null) }),
    ],
  }));
  // Plot labels its inner groups ("x-axis tick", ...); a plain <g> may not carry aria-label (axe
  // aria-prohibited-attr), and the chart is one image with one label below
  for (const el of chart.querySelectorAll("[aria-label], [aria-description]")) {
    el.removeAttribute("aria-label");
    el.removeAttribute("aria-description");
  }
  chart.setAttribute("role", "img");
  chart.setAttribute("aria-label", final ? /*copy:NX-76*/`Score ranges at kickoff, with the final scores ${fmt(marks[0])} and ${fmt(marks[1])} marked`
    : /*copy:NX-77*/`Likely final scores, ${names[0]} near ${fmt(marks[0])} and ${names[1]} near ${fmt(marks[1])}`);
  box.replaceChildren(chart);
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
  const title = final ? /*copy:NX-82*/"How the result compares with what was expected" : /*copy:NX-83*/"Where the final scores could land";
  container.innerHTML = `${nav}
    <div class="game-head" tabindex="-1">${scoreboard(game, ctx)}${chips ? `<div class="game-chips">${chips}</div>` : ""}</div>
    ${starters(game, ctx)}
    ${benches(game, ctx)}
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

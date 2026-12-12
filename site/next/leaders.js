/* The leaders strip on every page at /next/ (next-site 9.9.12 to 9.9.12.6, docs/leaders.md).

   At 1000 px and wider a strip under the header lists the shown league's 5 leaders at each position it
   can start (site/data/<league>/leaders.json, league-leaders 6.4.3.1). The week's list scrolls through
   once, the label turns over to the season's list, which scrolls through once, and it turns back
   (9.9.12.1); before the week's first kickoff and in the off-season only the season's list shows
   (9.9.12.1.1). The pass is one Web Animations API animation at 80 px a second with a 1.8 s hold at
   each end. It stops under the pointer and keyboard focus, and a pause button holds it still on every
   page until the tab closes (9.9.12.2, sessionStorage). The label is a button that turns to the other
   list at once (9.9.12.3). Under reduced motion nothing moves and the list scrolls by hand (9.9.12.4).
   Each leader's dot is the Manager's colour, a hollow gold dot for a free agent, with a tooltip
   (9.9.12.5). A live update redraws the lists without restarting the pass (9.9.12.6). */

import { fetchData } from "../data.js?v=__BUILD__";
import { onShell } from "./shell.js?v=__BUILD__";

export const SPEED = 80;          // px a second (9.9.12.1)
export const HOLD = 1800;         // ms still at each end of a pass
const PAUSE_KEY = "ff-next-leaders-paused";
const WIDE = matchMedia("(min-width: 1000px)");
const STILL = matchMedia("(prefers-reduced-motion: reduce)");

const T = {
  region: /*copy:NX-1634*/"Points leaders",
  week: (n) => /*copy:NX-1635*/`Week ${n} leaders`,
  season: /*copy:NX-1636*/"Season leaders",
  toSeason: /*copy:NX-1637*/"Show the season's leaders",
  toWeek: /*copy:NX-1638*/"Show the week's leaders",
  pause: /*copy:NX-1639*/"Pause the leaders strip",
  play: /*copy:NX-1640*/"Play the leaders strip",
  freeAgent: /*copy:NX-1641*/"Free agent",
  bench: (name) => /*copy:NX-1642*/`${name}, on the bench`,
  pts: /*copy:NX-1643*/"points",
};

const escapeHtml = (s) => String(s).replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);

const st = {
  box: null, file: null, data: null, teams: new Map(),
  list: "week", anim: null, built: false, loadKey: null,
};

const paused = () => sessionStorage.getItem(PAUSE_KEY) === "1";
const weekRows = () => (st.data && st.data.started && st.data.weeks ? st.data.weeks[String(st.data.current_week)] : null);
const turns = () => Boolean(weekRows());    // both lists exist: the strip turns over (9.9.12.1.1)
const shownRows = () => (st.list === "week" && turns() ? weekRows() : (st.data && st.data.season_top) || {});
const labelText = () => (st.list === "week" && turns() ? T.week(st.data.current_week) : T.season);

function box() {
  let el = document.getElementById("leaders");
  if (!el) {   // a page without the reserved box gets one after its header
    el = document.createElement("div");
    el.id = "leaders"; el.className = "leaders";
    document.getElementById("site-header")?.after(el);
  }
  return el;
}

/* Who holds a leader: the Manager's colour dot, or a hollow gold dot for a free agent (9.9.12.5). */
function leadHtml(row, i) {
  const [kind, uid] = row.where || ["fa", null];
  const team = uid ? st.teams.get(String(uid)) : null;
  const tip = kind === "fa" || !team ? T.freeAgent : kind === "bench" ? T.bench(team.display_name) : team.display_name;
  const colour = team && team.colour ? `var(--mgr-${team.colour})` : "var(--mgr-former)";
  const dot = kind === "fa" || !team ? '<span class="ld-dot is-fa" aria-hidden="true"></span>'
    : `<span class="ld-dot" style="--c:${colour}" aria-hidden="true"></span>`;
  return `<span class="ld-lead" title="${escapeHtml(tip)}" data-pid="${escapeHtml(row.pid)}" data-where="${escapeHtml(kind)}">`
    + `<span class="ld-rk">${i + 1}</span>${dot}<span class="ld-name">${escapeHtml(row.name)}</span>`
    + `<span class="visually-hidden">, ${escapeHtml(tip)}, </span><span class="ld-pts">${Number(row.pts).toFixed(1)}</span>`
    + `<span class="visually-hidden"> ${T.pts}</span></span>`;
}

function runHtml() {
  const rows = shownRows();
  return (st.data.positions || []).map((pos) => {
    const list = rows[pos] || [];
    if (!list.length) return "";
    return `<span class="ld-grp" data-pos="${escapeHtml(pos)}"><span class="pill pos-${escapeHtml(pos.toLowerCase())}">${escapeHtml(pos)}</span>${list.slice(0, 5).map(leadHtml).join("")}</span>`;
  }).join("");
}

function labelHtml() {
  const text = `<span class="ld-label-text">${escapeHtml(labelText())}</span>`;
  if (!turns()) return `<span class="ld-label is-still">${text}</span>`;
  const to = st.list === "week" ? T.toSeason : T.toWeek;
  return `<button type="button" class="ld-label" data-act="turn" aria-label="${escapeHtml(`${labelText()}. ${to}`)}">${text}</button>`;
}

function pauseHtml() {
  const p = paused();
  return `<button type="button" class="ld-pause" data-act="pause" aria-pressed="${p}" aria-label="${escapeHtml(p ? T.play : T.pause)}">`
    + `<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">${p ? '<path d="M4 2.5v11l9-5.5z" fill="currentColor"/>' : '<path d="M4 2.5h2.6v11H4zM9.4 2.5H12v11H9.4z" fill="currentColor"/>'}</svg></button>`;
}

function build() {
  const el = st.box;
  el.hidden = false;
  el.innerHTML = `<div class="ld-strip">
      <div class="ld-label-box">${labelHtml()}</div>
      <div class="ld-win" tabindex="0" role="region" aria-label="${escapeHtml(T.region)}"><div class="ld-run">${runHtml()}</div></div>
      ${STILL.matches ? "" : pauseHtml()}
    </div>`;
  st.built = true;
  const strip = el.querySelector(".ld-strip");
  strip.addEventListener("click", onClick);
  strip.addEventListener("mouseenter", hold);
  strip.addEventListener("mouseleave", go);
  strip.addEventListener("focusin", () => { if (held()) hold(); });
  strip.addEventListener("focusout", () => setTimeout(go, 0));
}

function stopAnim() {
  if (st.anim) { st.anim.onfinish = null; st.anim.cancel(); st.anim = null; }
}

const overflow = (win, run) => Math.max(0, run.scrollWidth - win.clientWidth + 12);

/* One pass of the shown list (9.9.12.1); when it ends the label turns over and the other list starts. */
function startPass() {
  stopAnim();
  if (STILL.matches || !st.built) return;
  const win = st.box.querySelector(".ld-win"), run = st.box.querySelector(".ld-run");
  const dist = overflow(win, run);
  st.anim = run.animate([{ transform: "translateX(0)" }, { transform: `translateX(${-dist}px)` }],
    { duration: Math.max(1, (dist / SPEED) * 1000), delay: HOLD, endDelay: HOLD, easing: "linear", fill: "forwards" });
  if (paused() || held()) st.anim.pause();
  st.anim.onfinish = () => { if (turns()) turn(); else startPass(); };
}

/* Turn to the other list (the label's 0.5 s turn, then a new pass from the start). */
function turn() {
  st.list = st.list === "week" ? "season" : "week";
  st.box.querySelector(".ld-label-box").innerHTML = labelHtml();
  const run = st.box.querySelector(".ld-run");
  run.innerHTML = runHtml();
  run.style.transform = "";
  st.box.querySelector(".ld-win").scrollLeft = 0;
  const label = st.box.querySelector(".ld-label");
  if (label) label.classList.add("is-in");
  st.box.dataset.list = st.list;
  startPass();
}

/* Held still while the pointer is over the strip or keyboard focus is in it (9.9.12.2); focus on the pause
   button itself does not hold it, so pressing Play plays. */
function held() {
  const strip = st.box && st.box.querySelector(".ld-strip");
  if (!strip) return false;
  const f = document.activeElement;
  return strip.matches(":hover") || Boolean(f && strip.contains(f) && !f.classList.contains("ld-pause"));
}
function hold() { if (st.anim) st.anim.pause(); }
function go() { if (st.anim && !paused() && !held()) st.anim.play(); }

function onClick(e) {
  const b = e.target.closest("button[data-act]");
  if (!b) return;
  if (b.dataset.act === "turn") {
    turn();
    st.box.querySelector(".ld-label")?.focus();
  } else if (b.dataset.act === "pause") {
    sessionStorage.setItem(PAUSE_KEY, paused() ? "0" : "1");
    b.outerHTML = pauseHtml();
    st.box.querySelector(".ld-pause").focus();
    if (paused()) hold(); else go();
  }
}

/* New data (a live update): the lists redraw in place and the running pass carries on from where it is
   (9.9.12.6). Only the timing's length changes, so the position at the current time stays put. */
function redraw() {
  if (!turns()) st.list = "season";
  st.box.querySelector(".ld-label-box").innerHTML = labelHtml();
  st.box.dataset.list = st.list;
  st.box.querySelector(".ld-run").innerHTML = runHtml();
  if (!st.anim) { startPass(); return; }
  const win = st.box.querySelector(".ld-win"), run = st.box.querySelector(".ld-run");
  const dist = overflow(win, run);
  st.anim.effect.setKeyframes([{ transform: "translateX(0)" }, { transform: `translateX(${-dist}px)` }]);
  st.anim.effect.updateTiming({ duration: Math.max(1, (dist / SPEED) * 1000) });
}

function show() {
  if (!st.data || !WIDE.matches) {
    stopAnim();
    if (st.box) { st.box.hidden = true; st.box.innerHTML = ""; }
    st.built = false;
    return;
  }
  if (st.built) { redraw(); return; }
  st.list = turns() ? "week" : "season";
  build();
  st.box.dataset.list = st.list;
  startPass();
}

onShell(async ({ league, leagueData }) => {
  st.box = st.box || box();
  st.teams = new Map((leagueData.teams || []).filter((t) => t.user_id != null).map((t) => [String(t.user_id), t]));
  const file = league.leaders && league.leaders.file;
  if (!file) { st.data = null; show(); return; }
  const key = `${league.key}|${file}`;
  if (st.loadKey !== key) { st.built = false; stopAnim(); st.loadKey = key; }
  st.data = await fetchData(`data/${file}`).catch(() => null);
  show();
});

WIDE.addEventListener("change", show);
STILL.addEventListener("change", () => { st.built = false; stopAnim(); show(); });

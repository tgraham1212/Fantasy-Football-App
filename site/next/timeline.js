/* The season timeline for the redesign at /next/ (next-site 9.9.7, docs/next-site.md).

   At 700 px and wider: one chip each for the Draft, the Preseason, every regular-season week and
   every playoff week, marking past, current and future weeks (the current week says Live by the
   scoreboard rule below, 9.9.9). Below 700 px: a stepper naming the shown week, with previous and next
   buttons, whose label opens a sheet listing every chip (9.9.7.2). CSS shows one or the other. */

export const LIVE_STATES = new Set(["scoring", "bench_only"]); // games/card states with Players playing

/* Live from the NFL scoreboard (next-site 9.9.9). The current week file carries the scoreboard the last
   refresh read (`nfl`: games with their state, and `fetched_at`). Live while a game is in progress and
   the read is at most 10 minutes old; older than that the refresh has stalled (9.9.9.1, the hot run
   stores a bundle at least every 5 minutes), so pages show the time of the last update instead.
   underWay: a game of the week has kicked off (Home's layout, home-page 2.14.1). */
export const STALE_MS = 10 * 60 * 1000;

export function liveState(weekFile, now = Date.now()) {
  if (!weekFile) return { underWay: false, live: false, stale: false, at: null };
  const nfl = weekFile.nfl || null;
  const games = (nfl && nfl.games) || [];
  const at = (nfl && nfl.fetched_at) || weekFile.generated_at || null;
  const playing = games.some((g) => g.state === "in_progress");
  const age = at ? now - Date.parse(at) : Infinity;
  const underWay = nfl
    ? games.some((g) => g.state && g.state !== "scheduled")
    : (weekFile.games || []).some((g) => (g.teams || []).some((t) => (t.lineup || []).some((r) => r.status === "in_progress" || r.status === "final")));
  return { underWay, live: playing && age <= STALE_MS, stale: playing && age > STALE_MS, at };
}

/* Playoff chips are named by rounds left: the last is the Final, the one before it the Semis,
   earlier ones Quarters. */
function playoffName(i, count) {
  const left = count - i;
  if (left === 1) return /*copy:NX-19*/"Final";
  if (left === 2) return /*copy:NX-20*/"Semis";
  return /*copy:NX-21*/"Quarters";
}

/* The chips, in order, from the league's export, its games index and the current week's file. */
export function timelineChips(leagueData, gamesIndex, currentWeekFile) {
  const kinds = new Map((gamesIndex && gamesIndex.weeks || []).map((w) => [w.week, w.kind]));
  const current = gamesIndex ? gamesIndex.current : null;
  const live = liveState(currentWeekFile).live;
  const started = current != null && current >= 1;
  const when = (week) => {
    const kind = kinds.get(week);
    if (kind === "final" || (current != null && week < current)) return "past";
    if (week === current) return "current";
    return "future";
  };
  const chips = [
    { key: "draft", label: /*copy:NX-22*/"Draft", short: "Draft", href: "season.html", state: started ? "past" : "current" },
    { key: "preseason", label: /*copy:NX-23*/"Preseason", short: "Pre", href: "season.html", state: started ? "past" : "future" },
  ];
  const regular = leagueData.regular_season_weeks || 0;
  for (let w = 1; w <= regular; w += 1) {
    chips.push({ key: `w${w}`, week: w, label: `Week ${w}`, short: String(w), href: `week.html?week=${w}`, state: when(w) });
  }
  const playoffs = leagueData.playoff_weeks || [];
  playoffs.forEach((w, i) => {
    const name = playoffName(i, playoffs.length);
    chips.push({ key: `w${w}`, week: w, label: name, short: name, note: `W${w}`, href: `week.html?week=${w}`, state: when(w), playoff: true });
  });
  for (const c of chips) c.live = live && c.state === "current" && c.week != null;
  return chips;
}

const escapeHtml = (s) => String(s).replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);

function chipHtml(c, shownKey, withLeague) {
  const cls = ["chip", `is-${c.state}`, c.playoff ? "is-playoff" : "", c.week == null ? "is-wide" : "", c.key === shownKey ? "is-shown" : ""].filter(Boolean).join(" ");
  const sub = c.live ? `<span class="chip-sub">${/*copy:NX-24*/"Live"}</span>` : c.note ? `<span class="chip-sub">${escapeHtml(c.note)}</span>` : "";
  const current = c.key === shownKey ? ' aria-current="page"' : "";
  return `<a class="${cls}" href="${withLeague(c.href)}"${current} aria-label="${escapeHtml(c.label)}${c.live ? ", live" : ""}">${escapeHtml(c.week != null && !c.playoff ? c.short : c.label)}${sub}</a>`;
}

/* Draws the chip row, the stepper and the season sheet into `box`.
   `shownWeek` is the week the page shows (null on Home: the current week);
   `withLeague(href)` adds the league to a link. */
export function renderTimeline(box, { chips, shownWeek, withLeague }) {
  if (!box) return;
  const weekChips = chips.filter((c) => c.week != null);
  const shown = weekChips.find((c) => c.week === shownWeek) || chips.find((c) => c.state === "current") || weekChips[0];
  const shownKey = shown ? shown.key : null;
  const i = weekChips.indexOf(shown);
  const prev = i > 0 ? weekChips[i - 1] : null;
  const next = i >= 0 && i < weekChips.length - 1 ? weekChips[i + 1] : null;
  const row = chips.map((c) => chipHtml(c, shownKey, withLeague)).join("");
  const step = (c, dir, label) => c
    ? `<a class="step-btn" id="step-${dir}" href="${withLeague(c.href)}" aria-label="${escapeHtml(label)}: ${escapeHtml(c.label)}"><span aria-hidden="true">${dir === "prev" ? "&lsaquo;" : "&rsaquo;"}</span></a>`
    : `<span class="step-btn is-off" aria-hidden="true">${dir === "prev" ? "&lsaquo;" : "&rsaquo;"}</span>`;
  const regular = chips.filter((c) => c.week != null && !c.playoff).length;
  const shownLabel = shown ? shown.label : "";
  // the row always fits its width: wide chips for the Draft, Preseason and playoff rounds
  const columns = chips.map((c) => (c.week == null ? "1.7fr" : c.playoff ? "1.4fr" : "minmax(0, 1fr)")).join(" ");
  box.innerHTML = `
    <nav class="timeline-row" aria-label="${/*copy:NX-25*/"Season weeks"}" style="grid-template-columns: ${columns}">${row}</nav>
    <div class="stepper">
      ${step(prev, "prev", /*copy:NX-26*/"Previous week")}
      <button type="button" class="step-label" id="step-open" aria-haspopup="dialog" aria-controls="season-sheet">
        <span class="step-week">${escapeHtml(shownLabel)}${shown && shown.live ? ` <span class="live-mark">${/*copy:NX-27*/"Live"}</span>` : ""}</span>
        <span class="step-note">${shown && shown.playoff ? /*copy:NX-28*/"Playoffs" : /*copy:NX-32*/`of ${regular}, then playoffs`}</span>
      </button>
      ${step(next, "next", /*copy:NX-29*/"Next week")}
    </div>
    <dialog class="season-sheet" id="season-sheet" aria-labelledby="sheet-title">
      <div class="sheet-head">
        <h2 id="sheet-title" class="sheet-title">${/*copy:NX-30*/"Season weeks"}</h2>
        <button type="button" class="sheet-close" id="sheet-close" aria-label="${/*copy:NX-31*/"Close"}"><span aria-hidden="true">&times;</span></button>
      </div>
      <div class="sheet-grid">${row}</div>
    </dialog>`;
  const sheet = box.querySelector("#season-sheet");
  box.querySelector("#step-open").addEventListener("click", () => sheet.showModal());
  box.querySelector("#sheet-close").addEventListener("click", () => sheet.close());
  sheet.addEventListener("click", (e) => { if (e.target === sheet) sheet.close(); }); // a tap outside the sheet
}

/* Shared helpers for the Week tab at /next/ (week-page 2.12): reading a game from the week file,
   formatting, and the state chips (2.12.5, the same rules as CARD_LOOK in site/games.js). */

const PRE_KICKOFF = new Set(["projected", "scheduled", "not_started"]);

/* Chips by card state (week-page 2.12.5; the same rules as CARD_LOOK in site/games.js). */
const CHIPS = {
  bench_only: ["bench"],
  paused: ["next"],
  paused_no_points: ["next"],
  starters_done: ["unofficial", "bench_left"],
  starters_done_bench_playing: ["unofficial", "bench"],
  all_done: ["unofficial"],
};
const CHIP_TEXT = {
  bench: /*copy:NX-45*/"Bench playing",
  bench_left: /*copy:NX-46*/"Bench to play",
  unofficial: /*copy:NX-47*/"Unofficial",
  upset: /*copy:NX-48*/"Upset",
};

/* Playoff weeks: games under Playoffs, Consolation and Toilet bowl (2.12.6). */
export const GROUP = { playoffs: /*copy:NX-51*/"Playoffs", consolation: /*copy:NX-50*/"Consolation", toilet: /*copy:NX-52*/"Toilet bowl" };

export function groupName(game, payload) {
  if (game.bracket === "winners") return game.place && game.place > 1 ? GROUP.consolation : GROUP.playoffs;
  if (game.bracket === "losers") return payload.toilet_bowl ? GROUP.toilet : GROUP.consolation;
  return "";
}

export const escapeHtml = (s) => String(s ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);
/* The red cross that marks an injured Player (drafts' Unlucky pill, the Positions dots). */
export const crossHtml = (cls, size = 9) => `<svg class="${cls}" width="${size}" height="${size}" viewBox="0 0 10 10" aria-hidden="true"><path d="M3.5 0.5h3v3h3v3h-3v3h-3v-3h-3v-3h3z" fill="currentColor"/></svg>`;
export const fmt = (v) => (v == null ? "" : Number(v).toFixed(1));

const TIME = new Intl.DateTimeFormat(undefined, { weekday: "short", hour: "numeric", minute: "2-digit" });
export function kickoffText(iso) {
  return iso ? TIME.format(new Date(iso)) : "";
}

/* -- reading a game ---------------------------------------------------------------------------------- */

export function isPreKickoff(game) {
  return PRE_KICKOFF.has(game.state);
}

/* A team's score as the card shows it: final points, points so far, or the projection before kickoff. */
export function scoreOf(team, game, kind) {
  if (kind === "final" || game.state === "final") return team.actual;
  if (isPreKickoff(game)) return team.mean;
  return team.points_so_far ?? team.actual ?? 0;
}

/* The starter with the largest win probability added so far, across both lineups. */
export function biggestSwing(game) {
  let best = null;
  for (const t of game.teams) {
    for (const r of t.lineup || []) {
      if (r.wpa == null || !r.player_id) continue;
      if (!best || Math.abs(r.wpa) > Math.abs(best.wpa)) best = r;
    }
  }
  return best;
}

export function wpaText(wpa) {
  const n = Math.round(Math.abs(wpa) * 100);
  return `${wpa >= 0 ? "+" : "−"}${n}`;
}

/* The earliest kickoff among starters still to play, for paused games. */
function nextKickoff(game) {
  const times = game.teams.flatMap((t) => (t.lineup || []).filter((r) => !r.status && r.kickoff).map((r) => r.kickoff)).sort();
  return times[0] || null;
}

export function chipsHtml(game, kind) {
  const keys = [...(CHIPS[game.state] || [])];
  const out = [];
  for (const k of keys) {
    if (k === "next") {
      const at = nextKickoff(game);
      if (at) out.push(`<span class="state-chip">${/*copy:NX-49*/`Next kickoff ${escapeHtml(kickoffText(at))}`}</span>`);
    } else {
      out.push(`<span class="state-chip${k === "bench" ? " has-dot" : ""}">${escapeHtml(CHIP_TEXT[k])}</span>`);
    }
  }
  if ((kind === "final" || game.state === "final") && game.winner != null) {
    const winner = game.teams.find((t) => t.roster_id === game.winner);
    if (winner && winner.win_prob < 0.5) out.push(`<span class="state-chip is-upset">${escapeHtml(CHIP_TEXT.upset)}</span>`);
  }
  return out.join("");
}

/* The tug of war win bar (2.12.8): the two Managers' colours meeting at the first team's win probability,
   a knot where they meet, a mark at 50%, and each Manager's name and percentage at its end. Two Managers
   can hold alike colours (9.9.5), so the names at the ends carry who is who. */
export function winBarHtml(game, teamOf, cls = "") {
  const [a, b] = game.teams;
  const pa = Math.round(a.win_prob * 100);
  return `<span class="tug${cls ? ` ${cls}` : ""}" style="--a:${pa}%" data-pct="${pa}">
    <span class="tug-bar"><i class="tug-a" style="background:${teamColour(teamOf, a.roster_id)}"></i><i class="tug-b" style="background:${teamColour(teamOf, b.roster_id)}"></i><i class="tug-mid"></i><i class="tug-knot"></i></span>
    <span class="tug-ends"><span class="tug-end">${/*copy:NX-1574*/`${escapeHtml(a.display_name)} ${pa}%`}</span><span class="tug-end">${/*copy:NX-1575*/`${100 - pa}% ${escapeHtml(b.display_name)}`}</span></span>
  </span>`;
}

/* The Sleeper user id of the Manager holding a roster, or null. */
export function teamUser(teamOf, rid) {
  const rec = teamOf(rid);
  return rec && rec.user_id != null ? String(rec.user_id) : null;
}

export function teamColour(teamOf, rid) {
  const rec = teamOf(rid);
  return rec && rec.colour ? `var(--mgr-${rec.colour})` : "var(--mgr-former)";
}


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
  return `<span class="tug${cls ? ` ${cls}` : ""}" style="--a:${pa}%" data-pct="${pa}" data-bar="${escapeHtml(game.key)}">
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

/* A Manager's colour for writing their name (next-site 9.9.5.3): a deep colour's text tone, a light colour as it
   is, grey for a former Manager. `slot` is the exported colour slot ("h2-deep", "h4-light") or empty. */
export function textTone(slot) {
  if (!slot) return "var(--mgr-former)";
  return slot.endsWith("-deep") ? `var(--mgr-${slot.slice(0, -5)}-text)` : `var(--mgr-${slot})`;
}


/* -- stat lines (week-page 2.12.2.9) ------------------------------------------------------------------- */

/* A short label for each stat a league can score: [one, many] where the word changes with the amount. A key
   without a label here shows by its own name, so a new scoring setting never hides a stat. */
const STAT_LABELS = {
  pass_yd: [/*copy:NX-1583*/"pass yd"], pass_td: [/*copy:NX-1584*/"pass TD"], pass_int: [/*copy:NX-1585*/"INT"], pass_2pt: [/*copy:NX-1586*/"2-pt pass"],
  rush_yd: [/*copy:NX-1587*/"rush yd"], rush_td: [/*copy:NX-1588*/"rush TD"], rush_2pt: [/*copy:NX-1589*/"2-pt rush"],
  rec: [/*copy:NX-1590*/"rec"], rec_yd: [/*copy:NX-1591*/"rec yd"], rec_td: [/*copy:NX-1592*/"rec TD"], rec_2pt: [/*copy:NX-1593*/"2-pt rec"],
  fum_lost: [/*copy:NX-1594*/"fumble lost", /*copy:NX-1595*/"fumbles lost"], fum_rec_td: [/*copy:NX-1596*/"fumble TD"],
  fgm_0_19: [/*copy:NX-1597*/"FG under 20"], fgm_20_29: [/*copy:NX-1598*/"FG 20 to 29"], fgm_30_39: [/*copy:NX-1599*/"FG 30 to 39"],
  fgm_40_49: [/*copy:NX-1600*/"FG 40 to 49"], fgm_50p: [/*copy:NX-1601*/"FG 50 or more"], fgm_yds: [/*copy:NX-1602*/"FG yd"],
  fgmiss: [/*copy:NX-1603*/"FG missed"], xpm: [/*copy:NX-1604*/"XP"], xpmiss: [/*copy:NX-1605*/"XP missed"],
  sack: [/*copy:NX-1606*/"sack", /*copy:NX-1607*/"sacks"], int: [/*copy:NX-1608*/"INT"],
  fum_rec: [/*copy:NX-1609*/"fumble rec"], ff: [/*copy:NX-1610*/"forced fumble", /*copy:NX-1611*/"forced fumbles"],
  def_td: [/*copy:NX-1612*/"def TD"], def_st_td: [/*copy:NX-1613*/"return TD"], st_td: [/*copy:NX-1614*/"return TD"],
  safe: [/*copy:NX-1615*/"safety", /*copy:NX-1616*/"safeties"], blk_kick: [/*copy:NX-1617*/"blocked kick", /*copy:NX-1618*/"blocked kicks"],
  def_st_ff: [/*copy:NX-1619*/"ST forced fumble", /*copy:NX-1620*/"ST forced fumbles"], def_st_fum_rec: [/*copy:NX-1621*/"ST fumble rec"],
  st_ff: [/*copy:NX-1622*/"ST forced fumble", /*copy:NX-1623*/"ST forced fumbles"], st_fum_rec: [/*copy:NX-1624*/"ST fumble rec"],
  pts_allow: [/*copy:NX-1625*/"pt allowed", /*copy:NX-1626*/"pts allowed"],
};

/* An amount as the stat line shows it: whole, or one decimal for a fraction (half a sack), a true minus sign. */
const statAmount = (v) => {
  const n = Number(v);
  const text = Number.isInteger(n) ? String(Math.abs(n)) : Math.abs(n).toFixed(1);
  return `${n < 0 ? "−" : ""}${text}`;
};

/* The items of a stat line, "52 rush yd" and so on, from a row's [key, amount] pairs in the row's order. */
export function statLineItems(stats) {
  return (stats || []).map(([key, amount]) => {
    const words = STAT_LABELS[key] || [key];
    return `${statAmount(amount)} ${Number(amount) === 1 ? words[0] : words[words.length - 1]}`;
  });
}

/* "52 rush yd, 2 rec, 21 rec yd, 1 rec TD"; "" without any. */
export const statLineText = (stats) => statLineItems(stats).join(", ");

/* -- change highlight (week-page 2.12.4.3) ------------------------------------------------------------- */

/* The numbers a week shows, by key: each Player's points (p:), his stat line (s:), each team's score (t:) and
   each game's win probability (b:). The page compares two of these to see what a live update changed. */
export function shownNumbers(payload) {
  const out = new Map();
  for (const game of payload.games || []) {
    out.set(`b:${game.key}`, Math.round(game.teams[0].win_prob * 100));
    for (const t of game.teams) {
      const score = isPreKickoff(game) ? null : scoreOf(t, game, payload.kind);   // before kickoff the number is a Forecast, not a score
      if (score != null) out.set(`t:${game.key}:${t.roster_id}`, Number(fmt(score)));
      for (const r of [...(t.lineup || []), ...(t.bench || [])]) {
        if (!r.player_id) continue;
        if (r.points != null) out.set(`p:${game.key}:${t.roster_id}:${r.player_id}`, Number(fmt(r.points)));
        out.set(`s:${game.key}:${t.roster_id}:${r.player_id}`, statLineText(r.stats));
      }
    }
  }
  return out;
}

/* What changed between two of those: key to "up" or "down" for points and scores; a stat line takes its
   Player's direction when both moved (2.12.4.3.1); "b:" keys carry the win probability to move from (2.12.8.1). */
export function changesBetween(before, after) {
  const out = new Map();
  for (const [key, now] of after) {
    const was = before.get(key);
    if (was === undefined || was === now) continue;
    if (key.startsWith("p:") || key.startsWith("t:")) out.set(key, now > was ? "up" : "down");
    else if (key.startsWith("b:")) out.set(key, was);
  }
  for (const [key, now] of after) {
    if (!key.startsWith("s:") || before.get(key) === undefined || before.get(key) === now) continue;
    const dir = out.get(`p:${key.slice(2)}`);
    if (dir) out.set(key, dir);
  }
  return out;
}

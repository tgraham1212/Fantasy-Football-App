// Recap text (weekly-recap 2.13.6): turns the findings and awards in site/data/<league>/recaps/week_NN.json
// into words. Every template carries a copy ID so the wording can be changed in site-copy.txt; each
// uses only the values in the recap file. Shared by the Week page and Home. See docs/recap.md.

const pct = (p) => `${Math.round(p * 100)}%`;
const pts = (x) => Number(x).toFixed(1);
const signed = (x) => `${x >= 0 ? "+" : "−"}${Math.abs(x).toFixed(1)}`;
const NUMBER_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"];
const count = (n) => NUMBER_WORDS[n] || String(n);

// a repeatable pick among wordings, so text varies week to week but a rebuild says the same
function pick(options, key) {
  let h = 0;
  for (const ch of key) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return options[h % options.length];
}

// headline: the story's top finding; detail: its own second sentence; support: a sentence when it
// is the story's second finding
const KINDS = {
  upset: {
    headline: (f, n) => [/*copy:NX-85*/`${n[0]} beat ${n[1]} at ${pct(f.values.win_prob)}`,
                         /*copy:NX-86*/`${n[0]} won as a ${pct(f.values.win_prob)} underdog against ${n[1]}`],
    detail: (f) => /*copy:NX-87*/`${pts(f.values.points)} to ${pts(f.values.opp_points)}, the upset of the week.`,
    support: (f, n) => /*copy:NX-88*/`${n[0]} went in with a ${pct(f.values.win_prob)} win probability against ${n[1]}.`,
  },
  forecast_move: {
    headline: (f, n) => f.values.change > 0
      ? [/*copy:NX-89*/`${n[0]} climbed from ${pct(f.values.before)} to ${pct(f.values.after)}`,
         /*copy:NX-90*/`${n[0]}'s Playoff Forecast jumped to ${pct(f.values.after)}`]
      : [/*copy:NX-91*/`${n[0]} fell from ${pct(f.values.before)} to ${pct(f.values.after)}`,
         /*copy:NX-92*/`${n[0]}'s Playoff Forecast dropped to ${pct(f.values.after)}`],
    detail: (f) => f.values.extreme == null
      ? /*copy:NX-93*/`The Playoff Forecast moved ${Math.round(Math.abs(f.values.change) * 100)} points in one week.`
      : f.values.change > 0
        ? /*copy:NX-94*/`It had been as low as ${pct(f.values.extreme)} after week ${f.values.extreme_week}.`
        : /*copy:NX-95*/`It had been as high as ${pct(f.values.extreme)} after week ${f.values.extreme_week}.`,
    support: (f, n) => f.values.change > 0
      ? /*copy:NX-96*/`${n[0]}'s Playoff Forecast went from ${pct(f.values.before)} to ${pct(f.values.after)}.`
      : /*copy:NX-97*/`${n[0]}'s Playoff Forecast fell from ${pct(f.values.before)} to ${pct(f.values.after)}.`,
  },
  clinched: {
    headline: (f, n) => [/*copy:NX-98*/`${n[0]} makes the playoffs in every simulation`,
                         /*copy:NX-99*/`${n[0]} has a playoff place in every simulation`],
    detail: (f) => /*copy:NX-100*/`The Playoff Forecast was ${pct(f.values.before)} before the week.`,
    support: (f, n) => /*copy:NX-101*/`${n[0]} now makes the playoffs in every simulation.`,
  },
  out: {
    headline: (f, n) => [/*copy:NX-102*/`${n[0]} misses the playoffs in every simulation`,
                         /*copy:NX-103*/`No simulation has ${n[0]} in the playoffs`],
    detail: (f) => /*copy:NX-104*/`The Playoff Forecast was ${pct(f.values.before)} before the week.`,
    support: (f, n) => /*copy:NX-105*/`${n[0]} now misses the playoffs in every simulation.`,
  },
  streak: {
    headline: (f, n) => f.values.result === "W"
      ? [/*copy:NX-106*/`${n[0]} has won ${count(f.values.length)} in a row`,
         /*copy:NX-107*/`${count(f.values.length)} straight wins for ${n[0]}`]
      : [/*copy:NX-108*/`${n[0]} has lost ${count(f.values.length)} in a row`,
         /*copy:NX-109*/`${count(f.values.length)} straight losses for ${n[0]}`],
    detail: (f) => f.values.result === "W"
      ? /*copy:NX-110*/`The run reached ${count(f.values.length)} wins this week.`
      : /*copy:NX-111*/`The run reached ${count(f.values.length)} losses this week.`,
    support: (f, n) => f.values.result === "W"
      ? /*copy:NX-112*/`That makes ${count(f.values.length)} wins in a row for ${n[0]}.`
      : /*copy:NX-113*/`That makes ${count(f.values.length)} losses in a row for ${n[0]}.`,
  },
  lineup_choices: {
    headline: (f, n) => f.values.points < 0
      ? [/*copy:NX-114*/`${n[0]}'s lineup choices cost ${pts(-f.values.points)} points`,
         /*copy:NX-115*/`${n[0]} left ${pts(-f.values.points)} points out of the lineup`]
      : [/*copy:NX-116*/`${n[0]}'s lineup choices gained ${pts(f.values.points)} points`,
         /*copy:NX-117*/`${n[0]} beat Sleeper's top Projections by ${pts(f.values.points)} points`],
    detail: (f) => f.values.result === "W"
      ? /*copy:NX-118*/`Measured against starting Sleeper's top Projections. ${pts(f.values.score)} was enough to win.`
      : /*copy:NX-119*/`Measured against starting Sleeper's top Projections, with ${pts(f.values.score)} points and no win.`,
    support: (f, n) => f.values.points < 0
      ? /*copy:NX-120*/`${n[0]}'s lineup choices cost ${pts(-f.values.points)} points against starting Sleeper's top Projections.`
      : /*copy:NX-121*/`${n[0]}'s lineup choices gained ${pts(f.values.points)} points against starting Sleeper's top Projections.`,
  },
  close_game: {
    headline: (f, n) => f.values.tie
      ? [/*copy:NX-122*/`${n[0]} and ${n[1]} tied at ${pts(f.values.points)}`]
      : [/*copy:NX-123*/`${n[0]} beat ${n[1]} by ${pts(f.values.margin)}`,
         /*copy:NX-124*/`${pts(f.values.margin)} points decided ${n[0]} against ${n[1]}`],
    detail: (f) => /*copy:NX-125*/`It finished ${pts(f.values.points)} to ${pts(f.values.opp_points)}.`,
    support: (f, n) => /*copy:NX-126*/`The margin was ${pts(f.values.margin)} points, ${pts(f.values.points)} to ${pts(f.values.opp_points)}.`,
  },
  champion: {
    headline: (f, n) => [/*copy:NX-127*/`${n[0]} is the champion`, /*copy:NX-128*/`${n[0]} wins the title`],
    detail: (f, n) => /*copy:NX-129*/`${n[0]} beat ${n[1]} ${pts(f.values.points)} to ${pts(f.values.opp_points)} in the final.`,
    support: (f, n) => /*copy:NX-130*/`${n[0]} is the champion.`,
  },
};

export const FINDING_KINDS = Object.keys(KINDS);

const who = (f, names) => f.users.map((u) => names[u] || u);

// {headline, line} for one finding on its own
export function findingText(f, names, ctx = {}) {
  const k = KINDS[f.kind];
  if (!k) return null;
  const n = who(f, names);
  return { headline: pick(k.headline(f, n), `${ctx.season}-${ctx.week}-${f.kind}`), line: k.detail(f, n) };
}

// {headline, line} for a story: its top finding's headline, then its second finding as support,
// or the top finding's own detail when it has none
export function storyText(story, names, ctx = {}) {
  const [top, second] = story.findings;
  const head = findingText(top, names, ctx);
  if (!head) return null;
  if (second && KINDS[second.kind]) head.line = KINDS[second.kind].support(second, who(second, names));
  return head;
}

export const POSITION_TEXT = {
  QB: /*copy:NX-206*/"quarterback", RB: /*copy:NX-207*/"running back", WR: /*copy:NX-208*/"receiver",
  TE: /*copy:NX-209*/"tight end", K: /*copy:NX-210*/"kicker", DEF: /*copy:NX-211*/"defence",
};

const AWARDS = {
  top_score: { title: /*copy:NX-131*/"Top score", value: (a) => pts(a.value),
    line: (a) => a.margin == null ? "" : /*copy:NX-132*/`The most of the week, by ${pts(a.margin)} points.` },
  low_score: { title: /*copy:NX-133*/"Lowest score", value: (a) => pts(a.value),
    line: (a) => a.margin == null ? "" : /*copy:NX-134*/`The fewest of the week, ${pts(a.margin)} under the next.` },
  best_player: { title: /*copy:NX-135*/"Best Player", value: (a) => pts(a.value),
    line: (a) => a.projected == null
      ? /*copy:NX-136*/`${a.player.name}, the top Player of the week.`
      : /*copy:NX-137*/`${a.player.name}, with a Sleeper Projection of ${pts(a.projected)}.` + (a.margin ? " " + /*copy:NX-160*/`The top Player of the week by ${pts(a.margin)}.` : "") },
  best_lineup: { title: /*copy:NX-138*/"Best lineup choices", value: (a) => signed(a.value),
    line: (a) => a.result === "W"
      ? /*copy:NX-139*/"Against starting Sleeper's top Projections, in a win."
      : /*copy:NX-140*/"Against starting Sleeper's top Projections, and still not a win." },
  costliest_player: { title: /*copy:NX-141*/"Costliest Player", value: (a) => pts(a.points),
    line: (a) => /*copy:NX-142*/`${a.player.name} cost ${Math.round(-a.value * 100)}% of win probability.` },
  closest_game: { title: /*copy:NX-143*/"Closest game", value: (a) => pts(a.value),
    line: (a, names) => /*copy:NX-144*/`Over ${names[a.opp] || a.opp}, ${pts(a.points)} to ${pts(a.opp_points)}.` },
  // a starter's record at his lineup position, only in the week he set it (weekly-recap 2.13.3.4)
  player_record: {
    title: (a) => (a.tag === "league_record"
      ? /*copy:NX-203*/`Best ${POSITION_TEXT[a.position] || a.position} game in league history`
      : /*copy:NX-204*/`Best ${POSITION_TEXT[a.position] || a.position} game this season`),
    value: (a) => pts(a.value),
    line: (a) => /*copy:NX-205*/`${a.player.name} scored ${pts(a.value)} as a starter.` },
};

export const AWARD_KINDS = Object.keys(AWARDS);

export const TAG_TEXT = { league_record: /*copy:NX-145*/"League record", season_best: /*copy:NX-146*/"Season best" };

// {title, value, who, line, tag} for one award
export function awardText(a, names) {
  const k = AWARDS[a.kind];
  if (!k) return null;
  const title = typeof k.title === "function" ? k.title(a) : k.title;
  return { title, value: k.value(a), who: names[a.user] || a.user, line: k.line(a, names), tag: a.tag ? TAG_TEXT[a.tag] : null };
}

export const RECORD_TEXT = {
  high_team: /*copy:NX-147*/"Highest score", low_team: /*copy:NX-148*/"Lowest score",
  low_win: /*copy:NX-149*/"Lowest winning score", high_loss: /*copy:NX-150*/"Highest losing score",
  high_matchup: /*copy:NX-151*/"Most points in one game", low_matchup: /*copy:NX-152*/"Fewest points in one game",
  closest: /*copy:NX-153*/"Closest game", blowout: /*copy:NX-154*/"Biggest win",
};

export const BEST_PLAYER_TEXT = {
  ALL: /*copy:NX-155*/"Best Player game", QB: /*copy:NX-156*/"Best quarterback game", RB: /*copy:NX-157*/"Best running back game",
  WR: /*copy:NX-158*/"Best receiver game", TE: /*copy:NX-159*/"Best tight end game",
};

/* The record watch on Home (home-page 2.14.4, 2.14.4.1, 2.14.4.2; docs/next-site.md): which records this
   week's points have set so far, by the recap awards' rules (weekly-recap 2.13.3 to 2.13.3.4). Pure
   functions, no page code, so the rules can be read and tested apart from the drawing.

   Inputs:
     week     the current week file (site/data/<league>/games/week_NN.json): lineups with points so far
     recap    the latest recap file, or null: season bests through last week (season_best_players, per
              position as the league's lineup slots allow, ALL included; season_table for team scores)
     records  records.json: the all-time top 25 lists (players.best_games, weekly.high_team)
   Output: up to 3 bands, league records first, then by how far past the mark:
     { scope: "ALL" | position | "team", tag: "league_record" | "season_best", points, rosterId,
       player: {name, position} | null, passed: {value, name | null, user | null, season | null},
       record: {value, name | null, user | null, season | null} | null, rank (1-25) | null,
       also: position | null (the same Player also tops his position) } */

export const SEASON_BEST_FROM = 4;   // as in the recap: a week-2 high beating one week is not a season best
export const MAX_BANDS = 3;
const TOP = 25;                      // records.json keeps the top 25 of each list

function holderOf(entry) {
  if (!entry) return null;
  return { value: entry.value, name: entry.name || (entry.player && entry.player.name) || null, user: entry.user || null, season: entry.season || null };
}

/* 1 + the entries above the points, or null outside the kept top 25. */
export function rankIn(list, points) {
  const rank = 1 + (list || []).filter((e) => e.value > points).length;
  return rank <= TOP ? rank : null;
}

/* The highest weekly team score of the season so far, from the recap's season table. */
function seasonHighTeam(recap) {
  let best = null;
  for (const row of (recap && recap.season_table) || []) {
    for (const w of row.weeks || []) {
      if (w.points != null && (!best || w.points > best.value)) best = { value: w.points, user: row.user, name: null, season: recap.season };
    }
  }
  return best;
}

function judge(points, list, seasonBest, week) {
  const record = holderOf((list || [])[0]);
  if (record && points > record.value) return { tag: "league_record", passed: record, record };
  if (week >= SEASON_BEST_FROM && seasonBest && points > seasonBest.value) return { tag: "season_best", passed: seasonBest, record };
  return null;
}

export function recordWatch(week, recap, records) {
  if (!week || !records) return [];
  const n = week.week;
  const bests = new Map(((recap && recap.season_best_players) || []).map((b) => [b.position, { ...holderOf(b), season: recap.season }]));
  const positions = [...bests.keys()].filter((p) => p !== "ALL");
  const lists = (records.players && records.players.best_games) || {};
  const bands = [];
  for (const g of week.games || []) {
    for (const t of g.teams || []) {
      for (const r of t.lineup || []) {
        if (r.points == null || !r.player_id) continue;
        const player = { name: r.name, position: r.position };
        const all = judge(r.points, lists.ALL, bests.get("ALL"), n);
        const pos = positions.includes(r.position) ? judge(r.points, lists[r.position], bests.get(r.position), n) : null;
        if (all) {
          bands.push({ scope: "ALL", ...all, points: r.points, rosterId: t.roster_id, player, rank: rankIn(lists.ALL, r.points),
            also: pos ? r.position : null });
        } else if (pos) {
          bands.push({ scope: r.position, ...pos, points: r.points, rosterId: t.roster_id, player, rank: rankIn(lists[r.position], r.points), also: null });
        }
      }
      const score = t.points_so_far ?? t.actual;
      const high = (records.weekly && records.weekly.high_team) || [];
      const team = score == null ? null : judge(score, high, seasonHighTeam(recap), n);
      if (team) bands.push({ scope: "team", ...team, points: score, rosterId: t.roster_id, player: null, rank: rankIn(high, score), also: null });
    }
  }
  bands.sort((a, b) => (a.tag === b.tag ? (b.points - b.passed.value) - (a.points - a.passed.value) : a.tag === "league_record" ? -1 : 1));
  return bands.slice(0, MAX_BANDS);
}

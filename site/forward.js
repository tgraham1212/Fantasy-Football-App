/* Old addresses of the classic site, opened as the page that now shows the same thing (next-site 9.9.13,
   9.9.13.1; the table is in docs/next-site.md, "Old Addresses").

   The classic site was one page with the view in the hash: #<league>/<page>/<extra>. Home loads this
   module first; when the hash names a configured league it replaces the address with the new page, so
   the old address does not stay in the history. A Managers address carries the Manager's name, which is
   looked up in the league's managers file (directory name, then Sleeper name, ignoring case). */

import { fetchData } from "./data.js?v=__BUILD__";

/* The new address for a classic hash, given the league keys; `managerId(league, name)` resolves a
   Manager's name (or returns null). Returns null when the hash is not a classic address. */
export async function forwardFor(hash, leagueKeys, managerId) {
  const parts = String(hash || "").replace(/^#/, "").split("/").map((p) => decodeURIComponent(p));
  const [league, page, ...rest] = parts;
  if (!league || !leagueKeys.includes(league)) return null;
  const q = new URLSearchParams({ league });
  const to = (file, extra = {}) => {
    for (const [k, v] of Object.entries(extra)) if (v != null && v !== "") q.set(k, v);
    return `${file}?${q.toString()}`;
  };
  const year = (list) => list.find((p) => /^\d{4}$/.test(p));
  if (page === "games") {
    const n = Number(rest[0]);
    return to("week.html", { week: Number.isInteger(n) && n > 0 ? n : null });
  }
  if (page === "war") return to("players.html", { tab: "standings" });
  if (page === "positions") return to("players.html", { tab: "positions" });
  if (page === "managers") {
    const id = rest[0] ? await managerId(league, rest[0]) : null;
    return to("managers.html", { manager: id });
  }
  if (page === "league") {
    const [sub, ...more] = rest;
    if (sub === "schedule") return to("schedule.html", { view: more.includes("swap") ? "swap" : null, season: year(more) });
    if (sub === "draft") return to("history.html", { tab: "drafts", dview: more.includes("table") ? "table" : null, draft: year(more) });
    if (sub === "preseason") return to("preseason.html", { season: year(more) });
    if (sub === "trades") {
      const path = more[0] === "history" || more[0] === "rankings" ? more.slice(1) : more;
      const tx = /^\d+$/.test(path[0] || "") ? path[0] : null;
      const tree = tx && path[1] === "tree" && path[2];
      return to("history.html", { tab: "trades", trade: tx, view: tree ? "tree" : null, side: tree ? path[2] : null });
    }
    return to("history.html", { tab: "records", kind: more[0] === "players" ? "players" : null });
  }
  return to("index.html");   // the classic default (the Forecasts table) and any unknown page open Home
}

async function managerId(league, name) {
  try {
    const index = await fetchData("data/index.json");
    const entry = (index.leagues || []).find((l) => l.key === league);
    if (!entry || !entry.managers) return null;
    const data = await fetchData(`data/${entry.managers.file}`);
    const text = String(name).toLowerCase();
    const hit = (data.managers || []).find((m) => m.user_id === name || String(m.name || "").toLowerCase() === text
      || String(m.sleeper_name || "").toLowerCase() === text);
    return hit ? hit.user_id : null;
  } catch (e) {
    return null;
  }
}

async function forward() {
  if (!location.hash || location.hash.length < 2) return;
  try {
    const index = await fetchData("data/index.json");
    const target = await forwardFor(location.hash, (index.leagues || []).map((l) => l.key), managerId);
    if (target) location.replace(target);
  } catch (e) {
    /* no data: stay on Home */
  }
}

forward();

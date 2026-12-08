/* The Player profile's League Journey tab (player-profile 3.9.14 to 3.9.14.5; board R13-ProfileTabs): every
   event of the Player in the shown league from his file's `journey`, oldest first, under a heading for each
   season. A trade, a draft pick and a title link to the page that holds the detail; a waiver claim shows
   its bid; an honour carries its medal; a change the stored records do not explain says so in words.

   ctx: { me, nameOf, colourOf, phone, links: { trade(tx), draft(season), season(season) } }

   The build writes the events (src/ffapp/player_journey.py); nothing is worked out here. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";
import { T } from "./player-text.js?v=__BUILD__";
import { medalSvg } from "./medals.js?v=__BUILD__";
import { mgrHtml } from "./player-cards.js?v=__BUILD__";

const TAG = { pick: "pick", draft: "draft", keeper: "keeper", claim: "claim", pickup: "pickup", drop: "drop", trade: "trade", award: "award", title: "title",
  opening: "roster", takeover: "roster", joined: "roster", left: "roster" };
const TONE = { pick: "gold", draft: "gold", keeper: "gold", trade: "blue", drop: "red", award: "gold", title: "gold", roster: "muted" };
const monthOf = (ts) => new Date(ts).toLocaleDateString("en-US", { month: "short", year: "numeric", timeZone: "UTC" });

function whenText(e) {
  if (e.k === "draft" || e.k === "keeper") return T.jDraft(e.s);
  if (e.k === "award" || e.k === "title") return e.s;
  if (e.k === "takeover" || e.k === "opening" || (e.k === "left" && e.between)) return T.jStart(e.s);
  if (!e.ts) return e.w ? T.week(e.w) : e.s;                       /* an unrecorded change: the week it shows in the rosters */
  return e.w ? T.jWhen(monthOf(e.ts), e.w) : monthOf(e.ts);
}

const aside = (text) => ` <span class="pj-aside">· ${escapeHtml(text)}</span>`;

/* [text as HTML, link or null, medal kind or null] */
function tell(ctx, e, n) {
  const M = (u) => (u ? mgrHtml(ctx, u) : mgrHtml(ctx, null));
  const link = (href, text) => ({ href, text });
  switch (e.k) {
    case "pick": return [e.of && e.of !== e.m ? T.j.pickOf(M(e.m), e.round, e.pick_season, M(e.of)) : T.j.pick(M(e.m), e.round, e.pick_season), link(ctx.links.trade(e.tx), T.openTrade)];
    case "draft": {
      const extra = [e.adp != null ? T.j.adp(e.adp) : null, e.grade && T.grades[e.grade] ? T.j.grade(T.grades[e.grade]) : null].filter(Boolean).join(", ");
      return [T.j.draft(escapeHtml(e.label || ""), M(e.m)) + (extra ? aside(extra) : ""), link(ctx.links.draft(e.s), T.openDraft)];
    }
    case "keeper": return [T.j.keeper(M(e.m)), null];
    case "claim": return [T.j.claim(M(e.m), e.bid ?? 0) + aside(T.j.others(e.others || 0)), null];
    case "pickup": return [T.j.pickup(M(e.m)), null];
    case "drop": return [T.j.drop(M(e.m)), null];
    case "trade": return [e.from ? T.j.trade(M(e.from), M(e.m)) : T.j.tradeTo(M(e.m)), link(ctx.links.trade(e.tx), T.openTrade)];
    case "award": return [escapeHtml(T.honours[e.h] || e.h), null, e.h];
    case "title": return [e.m ? T.j.title(M(e.m)) : escapeHtml(T.j.titleBare), link(ctx.links.season(e.s), T.openSeason), "champion"];
    case "opening": return [T.j.opening(M(e.m)) + aside(T.j.noRecord), null];
    case "takeover": return [T.j.takeover(M(e.m), M(e.from)), null];
    case "joined": return [T.j.joined(M(e.m)) + aside(T.j.noRecord), null];
    case "left": return [(e.between ? T.j.leftBefore(M(e.m), e.s) : T.j.left(M(e.m))) + aside(T.j.noRecord), null];
    default: return [escapeHtml(e.k), null];
  }
}

function eventHtml(ctx, e, n) {
  const [text, link, medal] = tell(ctx, e, n);
  const tag = TAG[e.k] || "roster";
  const pic = medal ? `<span class="pj-medal" aria-hidden="true">${medalSvg(medal, 28, 100 + n)}</span>` : "";
  const out = link ? `<a class="px-link pj-link" href="${escapeHtml(link.href)}" data-jlink="${e.k}">${escapeHtml(link.text)}<span aria-hidden="true">&nbsp;›</span></a>` : "";
  return `<li class="pj-row" data-jevent="${e.k}"><span class="pj-when">${escapeHtml(whenText(e))}</span><span class="pj-tag is-${TONE[tag] || TONE[e.k] || "ink"}">${escapeHtml(T.jk[tag])}</span>
    <span class="pj-text">${pic}<span class="pj-words">${text}</span></span>${out}</li>`;
}

export function journeyHtml(ctx) {
  const events = ctx.me.journey || [];
  if (!events.length) return `<article class="pf-card pf-c-journey" data-card="journey"><h2 class="pf-h">${escapeHtml(T.journey)}</h2><p class="pf-note" data-journey-none>${escapeHtml(T.journeyNone)}</p></article>`;
  const seasons = [];
  events.forEach((e, n) => {
    if (!seasons.length || seasons[seasons.length - 1][0] !== e.s) seasons.push([e.s, []]);
    seasons[seasons.length - 1][1].push(eventHtml(ctx, e, n));
  });
  return `<article class="pf-card pf-c-journey" data-card="journey"><h2 class="pf-h">${escapeHtml(T.journey)}</h2><p class="pf-note pj-lead">${escapeHtml(T.journeyLead)}</p>
    ${seasons.map(([s, rows]) => `<section class="pj-season" data-jseason="${escapeHtml(s)}"><h3 class="pj-year">${escapeHtml(s)}</h3><ol class="pj-list">${rows.join("")}</ol></section>`).join("")}</article>`;
}

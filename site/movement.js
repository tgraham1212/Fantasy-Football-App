/* The movement chart, the redesign's signature chart (next-site 9.9.8; week-page 2.12.7.3; home-page 2.14.3,
   docs/next-site.md): one row per Manager, a grey dot before and a white dot after, joined by a blue
   (rise) or red (fall) line on a fixed 0-100% track (positioned in %, so the dots stay round at any
   width), rows by the after value, with a dashed line below the last playoff place. Used by the Week
   recap and by Home; colours only from tokens.css (styles in movement.css).

   rows: [{ user, before, after }] (shares 0-1; before null = no before dot; after null = dots only,
         the preseason form)
   ctx:  { colourOf(user), nameOf(user), playoffTeams }
   opts: { id, title, link: { href, label }, extra: [{ label, valueOf(row) }] (small columns after the
         value, e.g. Final and Semis in the playoffs), cut: false to leave out the playoff line,
         lead: { label, htmlOf(row) } (a narrow column after the name, e.g. the Preseason Grade on Season),
         order: "given" to keep the rows in the order passed (Season: standings order, 1.6.3) } */

import { escapeHtml } from "./week-util.js?v=__BUILD__";

const MOVE_EPS = 0.005;   // under half a point counts as no move
const pct = (p) => `${Math.round(p * 100)}%`;
const at = (p) => `${(p * 100).toFixed(1)}%`;

function who(user, ctx) {
  return `<span class="who"><span class="who-dot" style="background:${ctx.colourOf(user)}"></span>${escapeHtml(ctx.nameOf(user))}</span>`;   /* plain: the rows are one picture (role="img"), which cannot hold a link */
}

export function movementChart(rows, ctx, opts = {}) {
  if (!rows || !rows.length) return "";
  const dotsOnly = rows.every((r) => r.after == null);
  const sorted = opts.order === "given" ? [...rows]
    : [...rows].sort((a, b) => (dotsOnly ? (b.before ?? 0) - (a.before ?? 0) : (b.after ?? 0) - (a.after ?? 0)));
  const extra = opts.extra || [];
  const lead = opts.lead || null;
  const vars = [extra.length ? `--tail:${" 44px".repeat(extra.length)}` : "", lead ? "--lead:36px" : ""].filter(Boolean).join(";");
  const tail = vars ? ` style="${vars}"` : "";
  const html = sorted.map((m, i) => {
    const after = m.after == null ? m.before : m.after;
    const before = m.before == null ? after : m.before;
    const change = m.after == null ? 0 : after - before;
    const dir = change > MOVE_EPS ? "up" : change < -MOVE_EPS ? "down" : "flat";
    const cut = opts.cut !== false && ctx.playoffTeams && i === ctx.playoffTeams - 1 ? " is-cut" : "";
    const delta = Math.round(change * 100);
    const deltaText = dotsOnly ? "" : delta === 0 ? "0" : `${delta > 0 ? "+" : "−"}${Math.abs(delta)}`;
    const extras = extra.map((x) => { const v = x.valueOf(m); return `<span class="move-extra">${v == null ? "" : pct(v)}</span>`; }).join("");
    return `<div class="move-row${cut}${dotsOnly ? " is-dots" : ""}" data-user="${escapeHtml(m.user)}" data-dir="${dir}" ${tail}>
      ${who(m.user, ctx)}${lead ? `<span class="move-lead">${lead.htmlOf(m)}</span>` : ""}
      <span class="move-track" aria-hidden="true">
        ${dotsOnly ? "" : `<span class="move-line" style="left:${at(Math.min(before, after))};width:${at(Math.abs(change))}"></span>`}
        <span class="move-before" style="left:${at(before)}"></span>
        ${dotsOnly ? "" : `<span class="move-after" style="left:${at(after)}"></span>`}
      </span>
      <strong class="move-after-text">${pct(after)}</strong>
      <span class="move-delta">${deltaText}</span>${extras}
    </div>`;
  }).join("");
  const label = sorted.map((m) => {
    const after = m.after == null ? m.before : m.after;
    return dotsOnly ? /*copy:NX-212*/`${ctx.nameOf(m.user)} ${pct(after)}`
      : /*copy:NX-173*/`${ctx.nameOf(m.user)} ${pct(m.before == null ? after : m.before)} to ${pct(after)}`;
  }).join(", ");
  const id = opts.id || "movement-title";
  const link = opts.link ? `<a class="move-link" href="${escapeHtml(opts.link.href)}">${escapeHtml(opts.link.label)}</a>` : "";
  const head = extra.length || lead
    ? `<div class="move-row move-head" aria-hidden="true" ${tail}><span></span>${lead ? `<span class="move-lead">${escapeHtml(lead.label)}</span>` : ""}<span></span><span></span><span></span>${extra.map((x) => `<span class="move-extra">${escapeHtml(x.label)}</span>`).join("")}</div>`
    : "";
  return `<section class="movement" aria-labelledby="${id}">
    <div class="move-top"><h3 id="${id}" class="recap-h">${escapeHtml(opts.title || "")}</h3>${link}</div>
    ${head}<div class="move-rows" role="img" aria-label="${escapeHtml(label)}">${html}</div>
  </section>`;
}

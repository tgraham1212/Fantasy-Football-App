/* Shared pieces of the two method pages at /next/ (calibration.html, odds-calibration 7.9.3; pick-values.html,
   pick-values-page 8.3.6; docs/next-site.md): a figure with its legend, a hand-drawn SVG chart whose marks show
   their value on hover, tap and keyboard focus, and the chart's numbers as a table under it (7.9.3.2, 8.3.6.1).

   A chart is one tab stop: focus shows the first mark's value, and the arrow keys step through the marks. Each
   mark carries its text in data-tip; the same text is read out through the figure's live region. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";

const M = {
  numbers: /*copy:NX-1720*/"Show the numbers",
  keys: /*copy:NX-1721*/"Use the arrow keys to step through the chart.",
};

/* A linear scale from a domain to a range. */
export const scale = ([d0, d1], [r0, r1]) => (v) => r0 + ((v - d0) / (d1 - d0 || 1)) * (r1 - r0);
export const f1 = (v) => (Math.round(v * 10) / 10).toString();

/* A table in a box that scrolls sideways on narrow screens; the box is a labelled tab stop so the keyboard can
   scroll it too. The label defaults to the column headings. */
export function tableHtml(head, rows, label = "") {
  const th = head.map((h) => `<th scope="col">${h}</th>`).join("");
  const body = rows.map((r) => `<tr>${r.map((c, i) => (i ? `<td>${c}</td>` : `<th scope="row">${c}</th>`)).join("")}</tr>`).join("");
  const name = escapeHtml(label || head.filter(Boolean).map((h) => String(h).replace(/<[^>]*>/g, "")).join(", "));
  return `<div class="mt-scroll" tabindex="0" role="region" aria-label="${name}"><table class="mt-table"><thead><tr>${th}</tr></thead><tbody>${body}</tbody></table></div>`;
}

/* A figure: title, legend ([{ label, colour, kind: "dot" | "bar" | "line" | "dash" }]), the chart, its table. */
export function figureHtml({ id, title, legend = [], svg, table }) {
  const keys = legend.map((k) => `<li><span class="mt-key${k.kind && k.kind !== "dot" ? ` is-${k.kind}` : ""}" style="${k.kind === "line" || k.kind === "dash" ? `border-top-color:${k.colour}` : `background:${k.colour}`}" aria-hidden="true"></span>${escapeHtml(k.label)}</li>`).join("");
  return `<figure class="mt-fig" id="${id}">
    <figcaption class="mt-figtitle" id="${id}-title">${escapeHtml(title)}</figcaption>
    ${keys ? `<ul class="mt-legend" aria-label="${escapeHtml(title)}">${keys}</ul>` : ""}
    <div class="mt-plot">${svg}<div class="mt-tip" hidden></div><p class="visually-hidden" aria-live="polite" data-said></p></div>
    <details class="mt-numbers" data-numbers="${id}"><summary>${escapeHtml(M.numbers)}</summary>${table}</details>
  </figure>`;
}

/* The svg element of a chart: one tab stop, labelled by its figure. */
export function svgOpen(id, w, h, label) {
  return `<svg class="mt-svg" viewBox="0 0 ${w} ${h}" style="max-width:${w}px" tabindex="0" role="group" aria-roledescription="chart" aria-labelledby="${id}-title" aria-describedby="${id}-keys" data-chart="${id}"><desc id="${id}-keys">${escapeHtml(`${label} ${M.keys}`)}</desc>`;
}

function marksOf(svg) {
  return [...svg.querySelectorAll("[data-tip]")];
}

function show(svg, mark, speak) {
  const plot = svg.closest(".mt-plot");
  const tip = plot.querySelector(".mt-tip");
  for (const m of marksOf(svg)) m.classList.toggle("is-on", m === mark);
  if (!mark) { tip.hidden = true; return; }
  const box = mark.getBoundingClientRect();
  const base = plot.getBoundingClientRect();
  tip.textContent = mark.dataset.tip;
  tip.hidden = false;
  const half = Math.min(130, tip.offsetWidth / 2);
  const x = Math.max(half, Math.min(base.width - half, box.left + box.width / 2 - base.left));
  tip.style.left = `${x}px`;
  tip.style.top = `${box.top - base.top}px`;
  if (speak) plot.querySelector("[data-said]").textContent = mark.dataset.tip;
}

/* Hover, tap and the keyboard for every chart on the page; call once. */
export function wireCharts() {
  const active = new WeakMap();
  document.addEventListener("pointerover", (e) => {
    const mark = e.target.closest && e.target.closest(".mt-svg [data-tip]");
    if (mark) show(mark.closest(".mt-svg"), mark, false);
  });
  document.addEventListener("pointerout", (e) => {
    const mark = e.target.closest && e.target.closest(".mt-svg [data-tip]");
    if (mark && !mark.closest(".mt-svg").matches(":focus")) show(mark.closest(".mt-svg"), null, false);
  });
  document.addEventListener("focusin", (e) => {
    const svg = e.target.closest && e.target.closest(".mt-svg");
    if (!svg) return;
    const marks = marksOf(svg);
    const i = active.get(svg) ?? 0;
    if (marks[i]) show(svg, marks[i], true);
  });
  document.addEventListener("focusout", (e) => {
    const svg = e.target.closest && e.target.closest(".mt-svg");
    if (svg) show(svg, null, false);
  });
  document.addEventListener("keydown", (e) => {
    const svg = e.target.closest && e.target.closest(".mt-svg");
    if (!svg) return;
    const marks = marksOf(svg);
    if (!marks.length) return;
    const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
    if (e.key === "Home" || e.key === "End" || step) {
      e.preventDefault();
      const cur = active.get(svg) ?? 0;
      const i = e.key === "Home" ? 0 : e.key === "End" ? marks.length - 1 : (cur + step + marks.length) % marks.length;
      active.set(svg, i);
      show(svg, marks[i], true);
    } else if (e.key === "Escape") show(svg, null, false);
  });
}

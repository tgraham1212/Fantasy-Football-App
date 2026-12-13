/* The filter-and-sort list's controls, shared by the History and Players pages (owner decision
   2026-11-30): a labelled picker, segmented buttons and "show more". Each returns HTML; the page
   listens for `change` on `select[data-filter]` and `click` on the buttons' data attributes. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";

export const optionHtml = (value, text, on) => `<option value="${escapeHtml(value)}"${on ? " selected" : ""}>${escapeHtml(text)}</option>`;

/* options: [[value, text], ...]; `filter` is the select's data-filter key. */
export function selectHtml(label, filter, options, value, cls = "") {
  return `<label class="rb-select${cls ? ` ${cls}` : ""}"><span class="rb-select-k">${escapeHtml(label)}</span><select data-filter="${filter}">${options.map(([v, text]) => optionHtml(v, text, String(v) === String(value ?? ""))).join("")}</select></label>`;
}

/* items: [[attribute, value, text, pressed], ...] */
export function segHtml(label, items, cls = "") {
  return `<div class="rb-seg${cls ? ` ${cls}` : ""}" role="group" aria-label="${escapeHtml(label)}">${items.map(([attr, value, text, on]) =>
    `<button type="button" ${attr}="${escapeHtml(value)}" aria-pressed="${on}">${escapeHtml(text)}</button>`).join("")}</div>`;
}

export function showMoreHtml(text, attr, cls = "") {
  return `<button type="button" class="rb-showall${cls ? ` ${cls}` : ""}" ${attr}>${escapeHtml(text)}</button>`;
}

/* The "?" explanation (history-page 4.14.9.7; players-page 3.8.5.4): a control beside a label that shows
   what a measure means on hover, focus and tap. Shared by the History and Players pages. */

import { escapeHtml } from "./week-util.js?v=__BUILD__";

/* `short` replaces `label` on a phone (shell.css); pass the same text for both when there is one form.
   `name` is the control's spoken name when it shows no label of its own (a bare "?"). */
export function helpHtml(id, label, short, text, name = "") {
  return `<span class="tx-helpwrap"><button type="button" class="tx-help" data-help aria-describedby="${id}"${name ? ` aria-label="${escapeHtml(name)}"` : ""}><span class="tx-long">${escapeHtml(label)}</span><span class="tx-short">${escapeHtml(short)}</span><span class="tx-q" aria-hidden="true">?</span></button><span class="tx-tip" id="${id}" role="tooltip">${escapeHtml(text)}</span></span>`;
}

export function closeHelp(keep) {
  for (const h of document.querySelectorAll("[data-help].is-open")) if (h !== keep) h.classList.remove("is-open");
}

/* Hover, focus and Escape. A page with its own click handling calls this and opens on tap itself. */
export function wireHelpHover() {
  for (const [on, off] of [["mouseover", "mouseout"], ["focusin", "focusout"]]) {
    document.addEventListener(on, (e) => { const h = e.target.closest && e.target.closest("[data-help]"); if (h) h.classList.add("is-open"); });
    document.addEventListener(off, (e) => { const h = e.target.closest && e.target.closest("[data-help]"); if (h) h.classList.remove("is-open"); });
  }
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeHelp(null); });
}

/* Hover, focus, Escape and tap: a tap opens the explanation, a tap elsewhere closes it. */
export function wireHelp() {
  wireHelpHover();
  document.addEventListener("click", (e) => {
    const help = e.target.closest && e.target.closest("[data-help]");
    closeHelp(help);
    if (help) help.classList.add("is-open");
  });
}

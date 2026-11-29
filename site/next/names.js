/* Player names for the redesign at /next/ (project-standards 9.8; week-page 2.12.2.1.2).

   A Player's full name, switched to first initial and last name ("A. St. Brown"; a defence by its
   team nickname) only when the full name does not fit its box; the full name stays in the tooltip
   and a name is never cut off. Ported from site/games.js (shortPlayerName, nameAttrs, fitNames),
   whose copy goes at cutover. */

const escapeHtml = (s) => String(s).replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);

export function shortPlayerName(name, position) {
  const parts = String(name || "").trim().split(/\s+/);
  if (position === "DEF") return parts[parts.length - 1];
  return parts.length > 1 ? `${parts[0][0]}. ${parts.slice(1).join(" ")}` : String(name || "");
}

/* A name element: full text, with the short form and tooltip ready for fitNames(). */
export function nameHtml(name, position, cls = "nm") {
  const short = shortPlayerName(name, position);
  const extra = short && short !== name ? ` title="${escapeHtml(name)}" data-full="${escapeHtml(name)}" data-short="${escapeHtml(short)}"` : "";
  return `<span class="${cls}"${extra}>${escapeHtml(name)}</span>`;
}

/* Text wider than its box, to the fraction of a pixel. */
function overflows(el) {
  const box = el.getBoundingClientRect().width;
  if (!box) return false;
  const r = document.createRange();
  r.selectNodeContents(el);
  return r.getBoundingClientRect().width > box + 0.01;
}

/* After drawing and on resize: shorten only the names that overflow; a short name still too wide
   wraps. Hidden names measure 0 wide and stay full until fitted again when shown. */
export function fitNames(root) {
  for (const el of (root || document).querySelectorAll(".nm")) {
    el.classList.remove("is-wrap");
    if (el.dataset.short) {
      el.textContent = el.dataset.full;
      if (overflows(el)) el.textContent = el.dataset.short;
    }
    if (overflows(el)) el.classList.add("is-wrap"); // still too wide: wrap rather than cut (9.8)
  }
}

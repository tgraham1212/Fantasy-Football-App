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

/* A name element: full text, with the short form and tooltip ready for fitNames(). With the Player's
   `id` it is marked to become a link to his profile (next-site 9.9.10; see linkNames below). */
export function nameHtml(name, position, cls = "nm", id = null) {
  const short = shortPlayerName(name, position);
  const extra = short && short !== name ? ` title="${escapeHtml(name)}" data-full="${escapeHtml(name)}" data-short="${escapeHtml(short)}"` : "";
  const who = id != null && id !== "" ? ` data-player="${escapeHtml(id)}"` : "";
  return `<span class="${cls}"${extra}${who}>${escapeHtml(name)}</span>`;
}

/* A Manager's name, marked with the Manager's Sleeper user id so it becomes a link to the club page
   (next-site 9.9.11; see linkNames below). Without an id it is plain text. */
export function managerHtml(name, id = null, cls = "") {
  const who = id != null && id !== "" ? ` data-manager="${escapeHtml(id)}"` : "";
  return `<span class="mgn${cls ? ` ${cls}` : ""}"${who}>${escapeHtml(name)}</span>`;
}

/* -- names link to the Player profile (next-site 9.9.10 to 9.9.10.2) and the club page (9.9.11, 9.9.11.1) --

   Pages write a name as a <span data-player="id">; at 700 px and wider this module turns it into a link
   once it is in the page, so no page needs to know where the profile lives:
   - a name outside any link becomes an <a> with the same classes and attributes (9.9.10);
   - a name inside a card that is itself a link stays a <span>, because a link cannot hold a link. A
     click or tap on it opens the profile and the rest of the card opens the card's own view (9.9.10.1).
   - a name inside a button (a trade tree node that opens on a tap) stays plain text: the tap is the button's.
   The text and its fitting are untouched (9.9.10.2).

   A Manager's name written as <span data-manager="user id"> follows the same three rules and opens
   the Manager's club page (9.9.11, 9.9.11.1). */

export function profileHref(id) {
  const league = new URLSearchParams(location.search).get("league") || document.body.dataset.league || "";
  const q = new URLSearchParams();
  if (league) q.set("league", league);
  q.set("id", id);
  return `player.html?${q}`;
}

export function clubHref(id) {
  const league = new URLSearchParams(location.search).get("league") || document.body.dataset.league || "";
  const q = new URLSearchParams();
  if (league) q.set("league", league);
  q.set("manager", id);
  return `managers.html?${q}`;
}

const hrefOf = (el) => (el.dataset.player != null ? profileHref(el.dataset.player) : clubHref(el.dataset.manager));
const MARKED = "span.nm[data-player]:not(.nm-go):not(.nm-plain), span[data-manager]:not(.nm-go):not(.nm-plain)";

/* Names are links at 700 px and wider. On a phone they stay plain text, so list rows keep their height:
   a link there would need a 48 px tap area of its own in every row (owner decision 2026-12-07). */
const WIDE = typeof window !== "undefined" && window.matchMedia ? window.matchMedia("(min-width: 700px)") : { matches: true };
export const namesLink = () => WIDE.matches;

export function linkNames(root) {
  if (!WIDE.matches) return unlinkNames(root);
  for (const el of (root || document).querySelectorAll(MARKED)) {
    if (el.closest("button, summary, [role='button']")) { el.classList.add("nm-plain"); continue; }   /* the control keeps its own tap */
    if (el.closest("a[href]")) { el.classList.add("nm-go"); continue; }
    const a = document.createElement("a");
    for (const at of el.attributes) a.setAttribute(at.name, at.value);
    a.href = hrefOf(el);
    a.classList.add("nm-link");
    if (el.dataset.manager != null) a.classList.add("mg-link");
    while (el.firstChild) a.appendChild(el.firstChild);
    el.replaceWith(a);
  }
}

/* Back to plain text when the page narrows to a phone's width. */
function unlinkNames(root) {
  for (const a of (root || document).querySelectorAll("a.nm.nm-link[data-player], a.nm-link[data-manager]")) {
    const span = document.createElement("span");
    for (const at of a.attributes) if (at.name !== "href") span.setAttribute(at.name, at.value);
    span.classList.remove("nm-link", "mg-link");
    while (a.firstChild) span.appendChild(a.firstChild);
    a.replaceWith(span);
  }
  for (const el of (root || document).querySelectorAll("span.nm-go, span.nm-plain")) el.classList.remove("nm-go", "nm-plain");
}

if (typeof document !== "undefined" && typeof MutationObserver !== "undefined") {
  const start = () => {
    linkNames(document);
    new MutationObserver(() => linkNames(document)).observe(document.body, { childList: true, subtree: true });
    if (WIDE.addEventListener) WIDE.addEventListener("change", () => linkNames(document));
    document.addEventListener("click", (e) => {
      const go = e.target.closest && e.target.closest("span.nm-go[data-player], span.nm-go[data-manager]");
      if (!go || e.defaultPrevented) return;
      e.preventDefault();
      e.stopPropagation();
      location.href = hrefOf(go);
    }, true);
  };
  if (document.body) start(); else document.addEventListener("DOMContentLoaded", start);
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

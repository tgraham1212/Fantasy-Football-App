/* The honour medals above a Player's name (player-profile 3.9.2.2; canvas board R12-HonourIcons-2, the
   owner's picks of 2026-12-07): original drawings on a 48 px grid, built from shared parts.

   Three tiers, told apart by metal: Major awards (Champion, MVP, Championship MVP, First Team, Rookie of
   the Year) are gold crests; Secondary awards (Second Team, Semi-Finals MVP) are silver coins; each
   Tertiary award (All-Rookie Team, Comeback Player, Most Improved, 12th Man) is a coin in a metal of its
   own colour. Inside the metal each honour has its own enamel field and motif, so a medal is never told
   apart by colour alone; its name is the element's accessible name, set by the caller.

   The Toilet Bowl (manager-club-page 4.16.3.3; board R15-ClubPage, drawing A, the owner's pick of
   2026-12-08) is a Manager's medal, not a Player's: a bowl on a porcelain coin, so it is never taken for
   a title.

   The colours are drawn from the site's hues (gold 85, silver 250, the position and better/worse hues)
   and are part of the artwork: they are not text and carry no meaning that the motif does not. */

/* Four tones of one metal: highlight, body, shade, rim. */
const metal = (hue, chroma) => [`oklch(.95 ${(chroma * 0.45).toFixed(3)} ${hue})`, `oklch(.82 ${chroma.toFixed(3)} ${hue})`, `oklch(.60 ${(chroma * 0.95).toFixed(3)} ${hue})`, `oklch(.40 ${(chroma * 0.7).toFixed(3)} ${hue})`];
/* Three tones of an enamel field: lit, body, edge. */
const deep = (hue, c = 0.1, l = 0.36) => [`oklch(${(l + 0.12).toFixed(2)} ${c.toFixed(2)} ${hue})`, `oklch(${l.toFixed(2)} ${c.toFixed(2)} ${hue})`, `oklch(${(l - 0.12).toFixed(2)} ${(c * 0.8).toFixed(2)} ${hue})`];
const GOLD = metal(85, 0.14), SILVER = metal(250, 0.02);

/* Motifs on a 24 grid, in currentColor; var(--cut) is the colour behind the motif. */
const S = 'fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"';
const STAR = "M12 2.6l2.75 5.9 6.45.75-4.75 4.45 1.25 6.4L12 16.9l-5.7 3.2 1.25-6.4L2.8 9.25l6.45-.75z";
const star = (cx, cy, k, fill = "currentColor") => `<path d="${STAR}" fill="${fill}" transform="translate(${(cx - 12 * k).toFixed(2)} ${(cy - 12 * k).toFixed(2)}) scale(${k})"/>`;
const glyph = (t, size = 17, y = 18) => `<text x="12" y="${y}" text-anchor="middle" font-size="${size}" font-weight="700" font-family="Atkinson Hyperlegible, Arial, sans-serif">${t}</text>`;
/* A football on a tapered stand: the championship trophy. */
const TROPHY = `<g transform="rotate(16 12 7.4)"><ellipse cx="12" cy="7.4" rx="3.5" ry="5.6"/><path d="M12 4.4v6M10.9 5.6h2.2M10.9 7.4h2.2M10.9 9.2h2.2" fill="none" stroke="var(--cut)" stroke-width=".7" stroke-linecap="round"/></g>`
  + `<path d="M10.5 12.4c-.2 3.6-1.5 5.8-3.9 7.4h10.8c-2.4-1.6-3.7-3.8-3.9-7.4z"/><rect x="5.8" y="20" width="12.4" height="2.2" rx=".6"/>`;
const MOTIF = {
  champion: TROPHY,
  mvp: `<path d="${STAR}"/>`,
  /* a football with a star cut into it: the game's star */
  championship_mvp: `<g transform="rotate(-28 12 12)"><path d="M1.6 12C4.4 7 8 4.8 12 4.8S19.6 7 22.4 12C19.6 17 16 19.2 12 19.2S4.4 17 1.6 12z"/></g>${star(12, 12, 0.46, "var(--cut)")}`,
  first_team: glyph("1"),
  rookie: `<path d="M12 21.5v-9" ${S} stroke-width="2.2"/><path d="M12.4 12.6c0-4.2 3-6.6 7.6-6.6 0 4.4-3 6.6-7.6 6.6z"/><path d="M11.6 15.6c0-3.4-2.6-5.4-6.6-5.4 0 3.6 2.6 5.4 6.6 5.4z"/>`,
  second_team: glyph("2"),
  semi_final_mvp: `<path d="M3.2 6h5.6v12H3.2M8.8 12h4.6" ${S} stroke-width="2.2"/>${star(17.6, 12, 0.42)}`,
  all_rookie: glyph("R"),
  comeback: `<path d="M12.4 2c.8 4 5.8 6 5.8 11.2a6.2 6.2 0 0 1-12.4 0c0-2.2 1-3.8 2.2-4.8 0 2.2.9 3.2 2 3.2 0-3.2 1.2-6 2.4-9.6z"/><path d="M12 13.4c1.6 1.4 2.4 2.6 2.4 4a2.4 2.4 0 0 1-4.8 0c0-1.4.8-2.6 2.4-4z" fill="var(--cut)"/>`,
  improved: `<path d="M3 17.5l6-6 4 4 6.4-7.4" ${S} stroke-width="2.6"/><path d="M14.4 5.2h6.8V12z"/>`,
  /* a cistern and a bowl, side on */
  toilet_bowl: `<rect x="4.6" y="3" width="5.2" height="9.4" rx="1.2"/><path d="M8.6 11h11c0 4.4-2.8 7-6.6 7.6V21H7.6v-3.6c-.8-1.8-.2-4.4 1-6.4z"/>`,
  twelfth_man: `<path d="M8.4 2.8L3 5.8l2 4.4 2.2-1V21h9.6V9.2l2.2 1 2-4.4-5.4-3a3.6 3.6 0 0 1-7.2 0z"/><text x="12" y="17" text-anchor="middle" font-size="8.4" font-weight="700" font-family="Atkinson Hyperlegible, Arial, sans-serif" fill="var(--cut)">12</text>`,
};

/* kind -> [tier, shape, rim metal, enamel field, motif colour] */
export const MEDALS = {
  champion: ["major", "crest", GOLD, deep(155), GOLD[0]],
  mvp: ["major", "crest", GOLD, deep(260, 0.12), GOLD[0]],
  championship_mvp: ["major", "crest", GOLD, deep(25, 0.14, 0.4), GOLD[0]],
  first_team: ["major", "crest", GOLD, deep(285, 0.1, 0.32), GOLD[0]],
  rookie: ["major", "crest", GOLD, deep(185, 0.08, 0.38), GOLD[0]],
  second_team: ["secondary", "coin", SILVER, deep(285, 0.08, 0.32), SILVER[0]],
  semi_final_mvp: ["secondary", "coin", SILVER, deep(25, 0.11, 0.38), SILVER[0]],
  all_rookie: ["tertiary", "coin", metal(165, 0.11), deep(185, 0.07, 0.3), "oklch(.96 .03 165)"],
  comeback: ["tertiary", "coin", metal(50, 0.14), deep(30, 0.1, 0.3), "oklch(.90 .12 75)"],
  improved: ["tertiary", "coin", metal(245, 0.12), deep(255, 0.1, 0.3), "oklch(.95 .04 245)"],
  twelfth_man: ["tertiary", "coin", metal(305, 0.11), deep(300, 0.1, 0.3), "oklch(.95 .03 305)"],
  toilet_bowl: ["tertiary", "coin", metal(70, 0.045), deep(55, 0.07, 0.3), "oklch(.95 .02 80)"],
};

const SHIELD = "M24 2.5l18 6.2v13.6c0 11-7.6 18.6-18 23.2C13.6 40.9 6 33.3 6 22.3V8.7z";
const SHIELD_IN = "M24 7.2l13.6 4.7v10.4c0 8.6-5.7 14.6-13.6 18.4-7.9-3.8-13.6-9.8-13.6-18.4V11.9z";

const defs = (u, m, f) => `<defs><linearGradient id="mm${u}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${m[0]}"/><stop offset=".45" stop-color="${m[1]}"/><stop offset="1" stop-color="${m[2]}"/></linearGradient>`
  + `<radialGradient id="mf${u}" cx=".4" cy=".3" r=".85"><stop offset="0" stop-color="${f[0]}"/><stop offset=".6" stop-color="${f[1]}"/><stop offset="1" stop-color="${f[2]}"/></radialGradient>`
  + `<linearGradient id="mg${u}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="white" stop-opacity=".5"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient></defs>`;
const motif = (kind, colour, cut, x, y, k) => `<g transform="translate(${x} ${y}) scale(${k})" style="color:${colour};--cut:${cut}" fill="currentColor">${MOTIF[kind]}</g>`;

/* A metal rim, an enamel field in the honour's colour, the motif in bright metal, a glossy top. */
function coin(kind, u, m, f, mc) {
  return `${defs(u, m, f)}<circle cx="24" cy="24" r="22.5" fill="${m[3]}"/><circle cx="24" cy="24" r="21.4" fill="url(#mm${u})"/><circle cx="24" cy="24" r="17.2" fill="${m[3]}"/>`
    + `<circle cx="24" cy="24" r="16.4" fill="url(#mf${u})"/>${motif(kind, mc, f[1], 9.6, 9.6, 1.2)}<path d="M9 21a15.4 15.4 0 0 1 30 0c-4-5-9-7.4-15-7.4S13 16 9 21z" fill="url(#mg${u})"/>`;
}

/* The same as a shield. */
function crest(kind, u, m, f, mc) {
  return `${defs(u, m, f)}<path d="${SHIELD}" fill="${m[3]}"/><path d="${SHIELD}" fill="url(#mm${u})" transform="translate(1.1 1.1) scale(.954)"/><path d="${SHIELD_IN}" fill="${m[3]}"/>`
    + `<path d="${SHIELD_IN}" fill="url(#mf${u})" transform="translate(.9 .9) scale(.962)"/>${motif(kind, mc, f[1], 10.6, 9.4, 1.12)}`
    + `<path d="M11.8 13.2L24 9l12.2 4.2v6.2C32 16.6 28.4 15.4 24 15.4s-8 1.2-12.2 4z" fill="url(#mg${u})"/>`;
}

/* The medal's SVG for one honour kind, or "" for a kind with no drawing. Decorative: the caller names it. */
export function medalSvg(kind, size = 32, n = 0) {
  const spec = MEDALS[kind];
  if (!spec) return "";
  const [, shape, m, f, mc] = spec;
  const u = `-${kind}-${n}`;                 /* the gradients' ids: `n` tells two medals of one kind apart on a page */
  return `<svg class="medal" data-medal="${kind}" data-shape="${shape}" viewBox="0 0 48 48" width="${size}" height="${size}" aria-hidden="true" focusable="false">${(shape === "crest" ? crest : coin)(kind, u, m, f, mc)}</svg>`;
}

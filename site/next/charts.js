/* Chart helpers for the redesign at /next/ (next-site 9.9.8, docs/next-site.md).

   Charts use Observable Plot on D3 (site/vendor/plot.umd.min.js and d3.min.js, loaded as classic
   scripts by the pages that draw charts, so `Plot` and `d3` are globals). Every colour, font and
   gridline comes from next/tokens.css through token(), so a chart never carries a hex value. */

/* The value of a CSS custom property on :root, e.g. token("muted"). */
export function token(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(`--${name}`).trim();
}

/* Options every Plot chart starts from: the text font, muted axes, token gridlines, no background. */
export function plotDefaults(extra = {}) {
  return {
    style: {
      fontFamily: token("font-text"),
      fontSize: "13px",
      color: token("muted"),
      background: "transparent",
      overflow: "visible",
    },
    grid: false,
    marginLeft: 44,
    ...extra,
  };
}

/* Light gridlines along one axis, as a mark: Plot.gridY({ stroke: grid }) with the token colour. */
export function gridMark(axis = "y", options = {}) {
  const mark = axis === "x" ? Plot.gridX : Plot.gridY;
  return mark({ stroke: token("grid"), strokeOpacity: 1, ...options });
}

/* Better is blue, worse is red, grey at the reference (9.9.4). `domain` is [worst, reference, best]. */
export function divergingScale(domain = [-1, 0, 1]) {
  return {
    type: "linear",
    domain,
    range: [token("worse-2"), token("neutral"), token("better-2")],
    interpolate: "hcl",
  };
}

/* A single value's colour by its sign: better-2 above the reference, worse-2 below, neutral at it. */
export function betterWorse(value, reference = 0) {
  if (value > reference) return token("better-2");
  if (value < reference) return token("worse-2");
  return token("neutral");
}

/* A Manager's fixed colour (9.9.5) from a team or Manager record's exported "colour" slot;
   former Managers (no slot) are grey. */
export function managerColour(record) {
  const slot = record && record.colour;
  return token(slot ? `mgr-${slot}` : "mgr-former");
}

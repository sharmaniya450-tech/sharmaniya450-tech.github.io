// @ts-check
/**
 * Clean architectural line-art placeholders, shown only when an illustration file is
 * missing from /public/images. Drawn on the same 110 × 360 frame proportion.
 */

const INK = "#1b1b1b";

/** @type {Record<"gate" | "library" | "tower", string>} */
const DRAWINGS = {
  // India Gate — triumphal arch with cornice and shallow dome
  gate: `
    <path d="M14 344V120h82v224" />
    <path d="M34 344V196a21 21 0 0 1 42 0v148" />
    <path d="M8 120h94M10 112h90M16 104h78" />
    <path d="M30 104V88h50v16M40 88V76h30v12M48 76q7-12 14 0" />
    <path d="M14 160h82M14 300h20M76 300h20" />
    <path d="M22 132h66" stroke-dasharray="2 3" />`,
  // PK Kelkar Library — brutalist slab with deep grid of windows
  library: `
    <path d="M12 344V40h86v304" />
    <path d="M12 60h86M12 96h86M12 132h86M12 168h86M12 204h86M12 240h86M12 276h86M12 312h86" />
    <path d="M33 40v304M55 40v304M77 40v304" />
    <path d="M6 40h98M6 34h98" />
    <path d="M18 66h10v24H18zM40 102h10v24H40zM62 138h10v24H62zM84 174h8v24h-8z" />`,
  // Mathildenhöhe Wedding Tower — the five rounded "fingers" over a brick shaft
  tower: `
    <path d="M14 344V128h82v216" />
    <path d="M14 128V86a8 8 0 0 1 16 0v42M30 128V62a8 8 0 0 1 16 0v66M46 128V40a9 9 0 0 1 18 0v88M64 128V62a8 8 0 0 1 16 0v66M80 128V86a8 8 0 0 1 16 0v42" />
    <path d="M24 168h24v40H24zM62 168h24v40H62zM24 236h24v40H24zM62 236h24v40H62z" />
    <path d="M14 150h82M14 222h82M14 292h82" />
    <path d="M42 344v-34a13 13 0 0 1 26 0v34" />`,
};

/**
 * @param {"gate" | "library" | "tower"} kind
 * @param {string} label
 * @returns {SVGSVGElement}
 */
export function placeholderSVG(kind, label) {
  const ns = "http://www.w3.org/2000/svg";
  const svg = /** @type {SVGSVGElement} */ (document.createElementNS(ns, "svg"));
  svg.setAttribute("class", "hnm__art hnm__art--placeholder");
  svg.setAttribute("viewBox", "0 0 110 360");
  svg.setAttribute("preserveAspectRatio", "xMidYMid slice");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", `${label} (placeholder drawing)`);
  svg.innerHTML = `<rect width="110" height="360" fill="#fff"/>
    <g fill="none" stroke="${INK}" stroke-width="1.2" stroke-linecap="square" stroke-linejoin="miter">${DRAWINGS[kind]}</g>
    <path d="M6 350h98" stroke="${INK}" stroke-width="1.6"/>`;
  return svg;
}

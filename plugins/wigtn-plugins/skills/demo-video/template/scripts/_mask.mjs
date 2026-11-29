// Used by record.mjs: the script that masks elements inside the recorded page.
// Kept apart from the recorder so it can be checked without a browser.

/** What a masked element is forced to: a flat grey block that paints none of its content. */
export const MASK_STYLE = [
  ["color", "transparent"],
  ["-webkit-text-fill-color", "transparent"],
  ["text-shadow", "none"],
  ["caret-color", "transparent"],
  ["background", "#8a8f98"],
  ["border-color", "#8a8f98"],
  ["filter", "contrast(0)"],
];
/** Everything inside a masked element. */
export const MASK_INNER_STYLE = [["visibility", "hidden"]];

/**
 * Opaque masking, installed before any page script runs and re-installed on every
 * navigation and in every frame (context.addInitScript). The matched element becomes
 * a flat grey block: its text, children and background are not rendered at all, so
 * nothing can be recovered from the recording (unlike a blur).
 *
 * Two layers, because a style sheet alone loses to the page's own inline styles
 * (`style="-webkit-text-fill-color: red !important"` beats any injected rule):
 * 1. a style sheet, which applies from the first paint;
 * 2. the same declarations written into each matched element's inline style as
 *    !important, replacing whatever the page put there, and written again whenever
 *    the page changes the DOM or a style. A MutationObserver runs before the next
 *    paint, so a frame with the page's own style is never recorded.
 */
export function maskScript(selectors) {
  const list = selectors.join(", ");
  const inner = selectors.map((s) => `${s} *`).join(", ");
  const decl = (style) => style.map(([k, v]) => `${k}: ${v} !important;`).join(" ");
  const css = `${list} { ${decl(MASK_STYLE)} } ${inner} { ${decl(MASK_INNER_STYLE)} }`;
  return `(() => {
    const sheet = new CSSStyleSheet();
    sheet.replaceSync(${JSON.stringify(css)});
    document.adoptedStyleSheets = [...document.adoptedStyleSheets, sheet];

    const LIST = ${JSON.stringify(list)};
    const OUTER = ${JSON.stringify(MASK_STYLE)};
    const INNER = ${JSON.stringify(MASK_INNER_STYLE)};
    const written = new WeakMap(); // element -> the style attribute as we last left it
    const force = (el, style) => {
      if (!el.style || written.get(el) === el.getAttribute("style")) return;
      for (const [k, v] of style) el.style.setProperty(k, v, "important");
      written.set(el, el.getAttribute("style"));
    };
    const apply = () => {
      for (const el of document.querySelectorAll(LIST)) {
        force(el, OUTER);
        for (const child of el.querySelectorAll("*")) force(child, INNER);
      }
    };
    apply();
    new MutationObserver(apply).observe(document, { subtree: true, childList: true, attributes: true });
  })();`;
}

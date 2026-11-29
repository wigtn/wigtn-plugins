import assert from "node:assert/strict";
import test from "node:test";
import vm from "node:vm";
import { MASK_STYLE, maskScript } from "../template/scripts/_mask.mjs";

// A stand-in DOM, enough to run the injected script without a browser. It models the one
// thing the fix depends on: an element's inline style and its !important flags. It does
// not model the cascade; that the result hides the paint is checked by watching the clip.
class El {
  constructor(inline = {}, children = []) {
    this.props = new Map(Object.entries(inline).map(([k, v]) => [k, { value: v, priority: "important" }]));
    this.children = children;
    this.style = { setProperty: (k, value, priority) => this.props.set(k, { value, priority }) };
  }
  getAttribute() {
    return [...this.props].map(([k, p]) => `${k}: ${p.value}${p.priority ? " !important" : ""};`).join(" ");
  }
  querySelectorAll() {
    return this.children.flatMap((c) => [c, ...c.querySelectorAll()]);
  }
}

function page(targets) {
  const observers = [];
  const sheets = [];
  const document = { adoptedStyleSheets: [], querySelectorAll: (sel) => (sel === ".secret, #token" ? targets : []) };
  const sandbox = {
    document,
    WeakMap,
    CSSStyleSheet: class {
      replaceSync(css) {
        sheets.push(css);
      }
    },
    MutationObserver: class {
      constructor(cb) {
        this.cb = cb;
      }
      observe(node, opts) {
        observers.push({ cb: this.cb, node, opts });
      }
    },
  };
  vm.runInNewContext(maskScript([".secret", "#token"]), sandbox);
  return { document, sheets, mutate: () => observers.forEach((o) => o.cb()), observers };
}

const masked = (el) => MASK_STYLE.every(([k, v]) => el.props.get(k)?.value === v && el.props.get(k)?.priority === "important");
const hidden = (el) => el.props.get("visibility")?.value === "hidden" && el.props.get("visibility")?.priority === "important";

test("mask: the page's own inline !important styles on the target are replaced", () => {
  // The review's case: the target has text of its own and sets its fill color and filter inline.
  const child = new El({ visibility: "visible" }, [new El()]);
  const target = new El({ "-webkit-text-fill-color": "red", filter: "none", color: "black" }, [child]);
  const p = page([target]);
  assert.ok(masked(target));
  assert.ok(hidden(child) && hidden(child.children[0]), "descendants are hidden inline too");
  assert.equal(p.document.adoptedStyleSheets.length, 1, "the style sheet is still installed for the first paint");
  assert.match(p.sheets[0], /^\.secret, #token \{ .*filter: contrast\(0\) !important; \} \.secret \*, #token \* \{ visibility: hidden !important; \}$/);
  assert.deepEqual({ ...p.observers[0].opts }, { subtree: true, childList: true, attributes: true });
});

test("mask: a style the page writes later, and an element it adds later, are covered on the next mutation", () => {
  const target = new El();
  const targets = [target];
  const p = page(targets);
  target.style.setProperty("filter", "none", "important");
  target.style.setProperty("-webkit-text-fill-color", "red", "important");
  assert.ok(!masked(target));
  p.mutate();
  assert.ok(masked(target));

  const late = new El({ color: "black" }, [new El()]);
  targets.push(late);
  target.children.push(new El({ visibility: "visible" }));
  p.mutate();
  assert.ok(masked(late) && hidden(late.children[0]) && hidden(target.children[0]));
});

test("mask: an element already in the forced state is not written again (no observer loop)", () => {
  const target = new El({}, [new El()]);
  const p = page([target]);
  let writes = 0;
  for (const el of [target, target.children[0]]) {
    const set = el.style.setProperty;
    el.style.setProperty = (...a) => (writes++, set(...a));
  }
  p.mutate();
  p.mutate();
  assert.equal(writes, 0);
});

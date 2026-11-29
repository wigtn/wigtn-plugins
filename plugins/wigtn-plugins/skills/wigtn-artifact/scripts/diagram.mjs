#!/usr/bin/env node
/* 노드·선 목록(JSON)을 받아 ELK로 배치를 계산하고 WIGTN 토큰을 쓰는 인라인 SVG를 낸다.

    node scripts/diagram.mjs <spec.json> [--out figure.html] [--preview preview.html] [--max-nodes 16]

  --out      <figure class="diagram"> 조각을 쓴다. 작업 파일에 붙여 넣는다. 없으면 stdout.
  --preview  assets/base.html의 토큰을 붙인 미리보기 파일을 쓴다. 브라우저로 열어 눈으로 확인한다.

  좌표는 사람이 찍지 않는다. 배치는 ELK(elkjs)가 계산하고 이 스크립트는 그 결과를 그리기만 한다.
  그린 뒤 겹침을 검사한다. 검사에 걸리면 exit 1이고 아무것도 쓰지 않는다.
  elkjs는 처음 한 번 ~/.cache/wigtn-artifact/ 에 받는다. 입력 형식은 references/diagrams.md에 있다. */
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ELK_VERSION = "0.9.3";
const SKILL = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const CACHE = join(homedir(), ".cache", "wigtn-artifact");

const F_NODE = 15, F_SUB = 13, F_EDGE = 13, F_GROUP = 13;   // 13px 아래로 내리지 않는다
const PAD_X = 20, NODE_H = 48, NODE_H_SUB = 68, MIN_W = 112;
const KINDS = new Set(["default", "store", "external"]);

function die(lines) {
  for (const l of [].concat(lines)) console.error("FAIL  " + l);
  process.exit(1);
}
const warn = (m) => console.error("WARN  " + m);

function args() {
  const a = process.argv.slice(2), o = { maxNodes: 16 };
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--out") o.out = a[++i];
    else if (a[i] === "--preview") o.preview = a[++i];
    else if (a[i] === "--max-nodes") o.maxNodes = Number(a[++i]);
    else if (!o.spec) o.spec = a[i];
    else die("알 수 없는 인자: " + a[i]);
  }
  if (!o.spec) die("사용법: node scripts/diagram.mjs <spec.json> [--out figure.html] [--preview preview.html]");
  return o;
}

async function loadElk() {
  const entry = join(CACHE, "node_modules", "elkjs", "lib", "elk.bundled.js");
  if (!existsSync(entry)) {
    mkdirSync(CACHE, { recursive: true });
    console.error(`elkjs@${ELK_VERSION}을 ${CACHE} 에 받는다 (처음 한 번)`);
    try {
      execFileSync("npm", ["install", "--prefix", CACHE, "--no-audit", "--no-fund", "--silent", `elkjs@${ELK_VERSION}`], { stdio: ["ignore", "ignore", "inherit"] });
    } catch (e) {
      die("elkjs를 받지 못했다. 네트워크와 npm을 확인한다. 받지 못하면 도식을 손으로 그리지 말고 사용자에게 알린다.");
    }
  }
  const ELK = createRequire(join(CACHE, "package.json"))(entry);
  return new ELK();
}

// 글자 폭 추정: 한글·한자·전각은 1em, 그 밖은 0.58em(고정폭 0.6em). 넉넉하게 잡는다
const isWide = (ch) => /[ᄀ-ᇿ⺀-꓏가-힣豈-﫿︰-﹏＀-｠￠-￦]/.test(ch);
function textWidth(s, size, mono = false) {
  let w = 0;
  for (const ch of String(s)) w += isWide(ch) ? size : size * (mono ? 0.6 : 0.58);
  return w;
}
const hasWide = (s) => [...String(s)].some(isWide);
const up4 = (n) => Math.ceil(n / 4) * 4;
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const r1 = (n) => Math.round(n * 10) / 10;

function validate(spec, maxNodes) {
  const errs = [];
  const need = (k, why) => { if (!spec[k] || !String(spec[k]).trim()) errs.push(`"${k}"가 비어 있다. ${why}`); };
  need("id", "한 페이지에 도식이 여러 개일 때 서로 구분하는 영문 이름이다 (예: flow-1).");
  need("title", "화면 낭독기가 읽는 그림 이름이다.");
  need("question", "이 그림이 답하는 질문 하나를 한 문장으로 적는다. 적지 못하면 그릴 때가 아니다.");
  need("read", "그림 아래에 붙는 읽는 순서 한 줄이다.");
  if (spec.id && !/^[a-z][a-z0-9-]*$/.test(spec.id)) errs.push(`"id"는 영문 소문자, 숫자, 하이픈만 쓴다: ${spec.id}`);
  const nodes = spec.nodes || [], edges = spec.edges || [], groups = spec.groups || [];
  if (nodes.length < 2) errs.push("노드가 둘 미만이다. 도식 대신 문장으로 쓴다.");
  if (nodes.length > maxNodes) errs.push(`노드가 ${nodes.length}개다 (상한 ${maxNodes}). 그림을 둘로 나누거나 단계 탐색기로 바꾼다.`);
  const ids = new Set(), gids = new Set(groups.map((g) => g.id));
  for (const n of nodes) {
    if (!n.id || !n.label) errs.push(`노드에 id와 label이 있어야 한다: ${JSON.stringify(n)}`);
    if (ids.has(n.id)) errs.push(`노드 id가 겹친다: ${n.id}`);
    ids.add(n.id);
    if (n.group && !gids.has(n.group)) errs.push(`노드 ${n.id}의 group "${n.group}"이 groups에 없다.`);
    if (n.kind && !KINDS.has(n.kind)) errs.push(`노드 ${n.id}의 kind는 default, store, external 가운데 하나다.`);
  }
  for (const g of groups) if (!nodes.some((n) => n.group === g.id)) errs.push(`묶음 ${g.id}에 노드가 없다.`);
  const focus = nodes.filter((n) => n.focus).length;
  if (focus > 2) errs.push(`focus가 ${focus}곳이다. 강조는 한 곳, 많아도 둘이다.`);
  if (focus === 0) warn("focus가 없다. 읽는 사람이 먼저 볼 노드 하나에 focus: true를 준다.");
  const linked = new Set();
  edges.forEach((e, i) => {
    if (!ids.has(e.from) || !ids.has(e.to)) errs.push(`선 ${i + 1}의 from/to가 nodes에 없다: ${e.from} → ${e.to}`);
    if (e.from === e.to) errs.push(`선 ${i + 1}이 자기 자신으로 돌아온다: ${e.from}`);
    linked.add(e.from); linked.add(e.to);
    if (!e.label) warn(`선 ${e.from} → ${e.to}에 이름이 없다. 이름을 붙일 수 없는 선은 지운다.`);
  });
  for (const n of nodes) if (n.id && !linked.has(n.id)) errs.push(`노드 ${n.id}에 이어진 선이 없다. 빼거나 선을 잇는다.`);
  // 되돌아오는 선을 표시하지 않으면 배치 엔진이 어느 선을 뒤집을지 스스로 고르고, 순서가 뒤집혀 보인다
  const next = new Map();
  for (const e of edges) if (!e.back) next.set(e.from, [...(next.get(e.from) || []), e.to]);
  const state = new Map();
  const loop = (function visit(n, trail) {
    if (state.get(n) === 1) return trail.slice(trail.indexOf(n)).concat(n);
    if (state.get(n) === 2) return null;
    state.set(n, 1);
    for (const m of next.get(n) || []) { const r = visit(m, trail.concat(n)); if (r) return r; }
    state.set(n, 2);
    return null;
  });
  for (const n of nodes) { const r = loop(n.id, []); if (r) { errs.push(`선이 한 바퀴 돈다: ${r.join(" → ")}. 되돌아오는 선에 "back": true를 준다.`); break; } }
  if (edges.length > nodes.length * 2) warn(`선이 ${edges.length}개로 노드의 두 배를 넘는다. 얽혀 보이면 그림을 나눈다.`);
  if (errs.length) die(errs);
}

function toElk(spec, direction) {
  const down = direction === "DOWN";
  const leaf = (n) => {
    const w = Math.max(textWidth(n.label, F_NODE), n.sub ? textWidth(n.sub, F_SUB, !hasWide(n.sub)) : 0) + PAD_X * 2 + (n.focus ? 16 : 0);
    return { id: n.id, width: up4(Math.max(MIN_W, w)), height: n.sub ? NODE_H_SUB : NODE_H };
  };
  const children = [];
  for (const g of spec.groups || []) {
    children.push({
      id: "group:" + g.id,
      layoutOptions: { "elk.padding": "[top=44,left=20,bottom=20,right=20]" },
      children: spec.nodes.filter((n) => n.group === g.id).map(leaf),
    });
  }
  for (const n of spec.nodes) if (!n.group) children.push(leaf(n));
  const edges = (spec.edges || []).map((e, i) => ({
    id: "e" + i, sources: [e.back ? e.to : e.from], targets: [e.back ? e.from : e.to],
    labels: e.label ? [{ text: e.label, width: up4(textWidth(e.label, F_EDGE) + 12), height: 20, layoutOptions: { "elk.edgeLabels.inline": "true" } }] : [],
  }));
  return {
    id: "root",
    layoutOptions: {
      "elk.algorithm": "layered",
      "elk.direction": down ? "DOWN" : "RIGHT",
      "elk.hierarchyHandling": "INCLUDE_CHILDREN",
      "elk.edgeRouting": "ORTHOGONAL",
      "elk.padding": "[top=24,left=24,bottom=24,right=24]",
      "elk.spacing.nodeNode": "32",
      "elk.spacing.edgeNode": "24",
      "elk.spacing.edgeEdge": "16",
      "elk.spacing.edgeLabel": "6",
      "elk.layered.spacing.nodeNodeBetweenLayers": "40",
      "elk.layered.spacing.edgeNodeBetweenLayers": "24",
      "elk.layered.spacing.edgeEdgeBetweenLayers": "16",
      "elk.layered.nodePlacement.strategy": "NETWORK_SIMPLEX",
      "elk.layered.crossingMinimization.strategy": "LAYER_SWEEP",
      "elk.layered.mergeEdges": "false",
      // 입력에 적은 순서가 읽는 순서다. 되돌아오는 선은 나중에 적힌 노드에서 먼저 적힌 노드로 가는 선이다
      "elk.layered.cycleBreaking.strategy": "MODEL_ORDER",
      "elk.layered.considerModelOrder.strategy": "NODES_AND_EDGES",
    },
    children, edges,
  };
}

// ELK 결과를 절대 좌표로 편다. 선 좌표는 선이 속한 container 기준으로 나온다
function flatten(layout) {
  const abs = new Map();
  (function walk(node, ox, oy) {
    for (const c of node.children || []) {
      const x = ox + c.x, y = oy + c.y;
      abs.set(c.id, { x, y, w: c.width, h: c.height, group: c.id.startsWith("group:") });
      walk(c, x, y);
    }
  })(layout, 0, 0);
  abs.set("root", { x: 0, y: 0 });
  const edges = [];
  (function walk(node) {
    for (const e of node.edges || []) {
      const o = abs.get(e.container || node.id) || { x: 0, y: 0 };
      const pts = [];
      for (const s of e.sections || []) {
        pts.push(s.startPoint, ...(s.bendPoints || []), s.endPoint);
      }
      const label = (e.labels || [])[0];
      edges.push({
        id: e.id,
        pts: pts.map((p) => ({ x: p.x + o.x, y: p.y + o.y })),
        label: label ? { text: label.text, x: label.x + o.x, y: label.y + o.y, w: label.width, h: label.height } : null,
      });
    }
    for (const c of node.children || []) walk(c);
  })(layout);
  return { abs, edges, width: layout.width, height: layout.height };
}

const hit = (a, b, m = 0) => a.x + m < b.x + b.w && b.x + m < a.x + a.w && a.y + m < b.y + b.h && b.y + m < a.y + a.h;
function segRect(p, q, r) {   // 가로·세로 선분이 사각형 안쪽을 지나는가
  const s = { x: Math.min(p.x, q.x), y: Math.min(p.y, q.y), w: Math.abs(p.x - q.x), h: Math.abs(p.y - q.y) };
  const inner = { x: r.x + 2, y: r.y + 2, w: r.w - 4, h: r.h - 4 };
  return s.x <= inner.x + inner.w && inner.x <= s.x + s.w && s.y <= inner.y + inner.h && inner.y <= s.y + s.h;
}

function check(spec, flat) {
  const errs = [], leaves = spec.nodes.map((n) => ({ id: n.id, ...flat.abs.get(n.id) }));
  for (let i = 0; i < leaves.length; i++)
    for (let j = i + 1; j < leaves.length; j++)
      if (hit(leaves[i], leaves[j])) errs.push(`노드가 겹친다: ${leaves[i].id}, ${leaves[j].id}`);
  spec.edges.forEach((e, i) => {
    const f = flat.edges.find((x) => x.id === "e" + i);
    if (!f || f.pts.length < 2) { errs.push(`선 ${e.from} → ${e.to}의 경로를 받지 못했다.`); return; }
    for (let k = 0; k + 1 < f.pts.length; k++)
      for (const n of leaves)
        if (n.id !== e.from && n.id !== e.to && segRect(f.pts[k], f.pts[k + 1], n))
          errs.push(`선 ${e.from} → ${e.to}가 노드 ${n.id}를 지난다.`);
    if (f.label) {
      for (const n of leaves) if (hit(f.label, n, 1)) errs.push(`선 이름 "${f.label.text}"가 노드 ${n.id}와 겹친다.`);
      for (const g of flat.edges) if (g !== f && g.label && hit(f.label, g.label, 1) && f.id < g.id) errs.push(`선 이름이 서로 겹친다: "${f.label.text}", "${g.label.text}"`);
    }
  });
  // 돌아가는 선과 엇갈림: 겹치지는 않아도 읽기 어렵게 만드는 것들
  const len = (pts) => pts.slice(1).reduce((a, p, k) => a + Math.abs(p.x - pts[k].x) + Math.abs(p.y - pts[k].y), 0);
  spec.edges.forEach((e, i) => {
    const f = flat.edges.find((x) => x.id === "e" + i);
    if (!f || f.pts.length < 2) return;
    const a = f.pts[0], z = f.pts[f.pts.length - 1], direct = Math.abs(a.x - z.x) + Math.abs(a.y - z.y), l = len(f.pts);
    const ratio = l / Math.max(direct, 80);
    if (ratio > 3 && l > 800) errs.push(`선 ${e.from} → ${e.to}가 그림을 크게 돌아간다 (길이 ${Math.round(l)}px, 곧은 거리의 ${ratio.toFixed(1)}배).`);
    else if (ratio > 2 && l > 400) warn(`선 ${e.from} → ${e.to}가 돌아간다 (길이 ${Math.round(l)}px, 곧은 거리의 ${ratio.toFixed(1)}배). 노드 순서나 묶음을 바꿔 본다.`);
  });
  let cross = 0;
  const segs = flat.edges.flatMap((f) => f.pts.slice(1).map((p, k) => ({ id: f.id, a: f.pts[k], b: p })));
  for (let i = 0; i < segs.length; i++)
    for (let j = i + 1; j < segs.length; j++) {
      const s = segs[i], t = segs[j];
      if (s.id === t.id) continue;
      const sh = Math.abs(s.a.y - s.b.y) < 0.5, th = Math.abs(t.a.y - t.b.y) < 0.5;
      if (sh === th) continue;
      const h = sh ? s : t, v = sh ? t : s;
      const x = v.a.x, y = h.a.y;
      if (x > Math.min(h.a.x, h.b.x) + 1 && x < Math.max(h.a.x, h.b.x) - 1 && y > Math.min(v.a.y, v.b.y) + 1 && y < Math.max(v.a.y, v.b.y) - 1) cross++;
    }
  flat.crossings = cross;
  if (cross > spec.edges.length / 2) warn(`선이 ${cross}번 엇갈린다. 그림을 둘로 나누는 쪽이 낫다.`);
  if (errs.length) die([...new Set(errs)].concat("배치 검사에 걸렸다. 좌표를 손으로 고치지 않는다. 노드를 줄이거나, 묶음을 바꾸거나, direction을 바꿔 다시 돌린다."));
}

function roundedPath(pts, r = 6) {
  let d = `M${r1(pts[0].x)} ${r1(pts[0].y)}`;
  for (let i = 1; i < pts.length - 1; i++) {
    const a = pts[i - 1], b = pts[i], c = pts[i + 1];
    const la = Math.hypot(b.x - a.x, b.y - a.y), lc = Math.hypot(c.x - b.x, c.y - b.y);
    const k = Math.min(r, la / 2, lc / 2);
    if (k < 0.5) { d += ` L${r1(b.x)} ${r1(b.y)}`; continue; }
    const p = { x: b.x - ((b.x - a.x) / la) * k, y: b.y - ((b.y - a.y) / la) * k };
    const q = { x: b.x + ((c.x - b.x) / lc) * k, y: b.y + ((c.y - b.y) / lc) * k };
    d += ` L${r1(p.x)} ${r1(p.y)} Q${r1(b.x)} ${r1(b.y)} ${r1(q.x)} ${r1(q.y)}`;
  }
  const z = pts[pts.length - 1];
  return d + ` L${r1(z.x)} ${r1(z.y)}`;
}

function render(spec, flat) {
  const id = spec.id, W = Math.ceil(flat.width), H = Math.ceil(flat.height), o = [];
  o.push(`<figure class="diagram" id="${id}">`);
  o.push(`  <p class="dg-question">${esc(spec.question)}</p>`);
  o.push(`  <div class="dg-canvas">`);
  o.push(`  <svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" style="max-width:${W}px;min-width:${Math.round(W * 0.85)}px" role="img" aria-labelledby="${id}-t ${id}-d">`);
  o.push(`    <title id="${id}-t">${esc(spec.title)}</title>`);
  o.push(`    <desc id="${id}-d">${esc(spec.desc || spec.read)}</desc>`);
  o.push(`    <defs><marker id="${id}-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="dg-arrow" d="M0 1 L9 5 L0 9 Z"/></marker></defs>`);
  for (const g of spec.groups || []) {
    const b = flat.abs.get("group:" + g.id);
    o.push(`    <rect class="dg-group" x="${r1(b.x)}" y="${r1(b.y)}" width="${r1(b.w)}" height="${r1(b.h)}" rx="8"/>`);
  }
  spec.edges.forEach((e, i) => {
    const f = flat.edges.find((x) => x.id === "e" + i);
    const pts = e.back ? [...f.pts].reverse() : f.pts;   // back 선은 배치할 때 뒤집었으니 그릴 때 되돌린다
    o.push(`    <path class="dg-edge${e.dashed ? " dg-dashed" : ""}" data-from="${e.from}" data-to="${e.to}" d="${roundedPath(pts)}" marker-end="url(#${id}-arrow)"/>`);
  });
  for (const n of spec.nodes) {
    const b = flat.abs.get(n.id), cx = b.x + b.w / 2;
    const cls = ["dg-node", n.kind && n.kind !== "default" ? "dg-" + n.kind : "", n.focus ? "dg-focus" : ""].filter(Boolean).join(" ");
    o.push(`    <g data-node="${n.id}">`);
    o.push(`      <rect class="${cls}" x="${r1(b.x)}" y="${r1(b.y)}" width="${b.w}" height="${b.h}" rx="8"/>`);
    if (n.focus) o.push(`      <circle class="dg-dot" cx="${r1(b.x + 16)}" cy="${r1(b.y + 16)}" r="4"/>`);
    if (n.sub) {
      o.push(`      <text class="dg-name" x="${r1(cx)}" y="${r1(b.y + 30)}">${esc(n.label)}</text>`);
      o.push(`      <text class="${hasWide(n.sub) ? "dg-sub" : "dg-sub dg-mono"}" x="${r1(cx)}" y="${r1(b.y + 51)}">${esc(n.sub)}</text>`);
    } else {
      o.push(`      <text class="dg-name" x="${r1(cx)}" y="${r1(b.y + b.h / 2 + 5.5)}">${esc(n.label)}</text>`);
    }
    o.push(`    </g>`);
  }
  for (const g of spec.groups || []) {   // 묶음 이름은 선 위에 그린다. 묶음으로 들어오는 선이 이름을 지나가도 읽힌다
    const b = flat.abs.get("group:" + g.id), w = up4(textWidth(g.label, F_GROUP) + 16);
    o.push(`    <rect class="dg-group-label-bg" x="${r1(b.x + 12)}" y="${r1(b.y + 12)}" width="${w}" height="24" rx="4"/>`);
    o.push(`    <text class="dg-group-label" x="${r1(b.x + 20)}" y="${r1(b.y + 28.5)}">${esc(g.label)}</text>`);
  }
  for (const f of flat.edges) {   // 선 이름은 맨 위에 그린다. 바탕색 칸을 깔아 선과 겹쳐도 읽힌다
    if (f.label) o.push(`    <rect class="dg-label-bg" x="${r1(f.label.x)}" y="${r1(f.label.y)}" width="${f.label.w}" height="${f.label.h}" rx="4"/>`);
    if (f.label) o.push(`    <text class="dg-edge-label" x="${r1(f.label.x + f.label.w / 2)}" y="${r1(f.label.y + f.label.h / 2 + 4.5)}">${esc(f.label.text)}</text>`);
  }
  o.push(`  </svg>`);
  o.push(`  </div>`);
  o.push(`  <figcaption>${esc(spec.read)}</figcaption>`);
  o.push(`</figure>`);
  return o.join("\n") + "\n";
}

const a = args();
let spec;
try { spec = JSON.parse(readFileSync(a.spec, "utf8")); } catch (e) { die(`입력을 읽지 못했다: ${e.message}`); }
validate(spec, a.maxNodes);
const elk = await loadElk();
// 방향을 정하지 않았으면 가로와 세로를 둘 다 계산해 넓은 단(1040px)에 들어가는 쪽을 고른다
const FIT = 1000;
const want = (spec.direction || "AUTO").toUpperCase();
if (!["AUTO", "RIGHT", "DOWN"].includes(want)) die(`"direction"은 RIGHT, DOWN 가운데 하나다. 비워 두면 알아서 고른다.`);
const lay = async (d) => flatten(await elk.layout(toElk(spec, d)));
let flat, direction = want;
if (want === "AUTO") {
  const right = await lay("RIGHT");
  if (right.width <= FIT) { flat = right; direction = "RIGHT"; }
  else {
    const down = await lay("DOWN");
    if (down.width <= FIT || down.width < right.width) { flat = down; direction = "DOWN"; }
    else { flat = right; direction = "RIGHT"; }
  }
} else flat = await lay(want);
check(spec, flat);
if (direction === "DOWN" && /왼쪽|오른쪽/.test(spec.read)) warn(`그림은 위에서 아래로 그려졌는데 "read"가 왼쪽·오른쪽을 말한다. 읽는 순서 문장을 고친다.`);
if (direction === "RIGHT" && /위에서|아래로/.test(spec.read)) warn(`그림은 왼쪽에서 오른쪽으로 그려졌는데 "read"가 위·아래를 말한다. 읽는 순서 문장을 고친다.`);
if (flat.width > FIT) warn(`그림 폭이 ${Math.ceil(flat.width)}px다. 넓은 단(1040px)을 넘어 틀 안에서 가로로 스크롤된다. 노드나 선 이름을 줄이거나 그림을 나눈다.`);
const html = render(spec, flat);
if (a.out) writeFileSync(a.out, html); else if (!a.preview) process.stdout.write(html);
if (a.preview) {
  const head = readFileSync(join(SKILL, "assets", "base.html"), "utf8").replace(/url\("fonts\//g, `url("file://${join(CACHE, "")}`);
  writeFileSync(a.preview, `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>body{margin:0}</style>\n${head}\n<main class="page"><section>\n${html}</section></main>\n`);
}
console.error(`PASS  노드 ${spec.nodes.length}개, 선 ${spec.edges.length}개, 방향 ${direction}, 엇갈림 ${flat.crossings}, ${Math.ceil(flat.width)}×${Math.ceil(flat.height)}px`);

import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { listOption, parseSegments } from "../template/scripts/_segments.mjs";
import { TEMPLATE } from "./helpers.mjs";

const wrap = (body) => `export const NARRATION = {\n  a: [\n${body}\n  ],\n};\n`;

test("the template narration parses", () => {
  const segs = parseSegments(fs.readFileSync(path.join(TEMPLATE, "src", "narration.ts"), "utf8"));
  assert.deepEqual(segs.map((s) => s.id), ["title", "footage-1", "points", "outro"]);
});

test("commented-out segments are not sent", () => {
  const segs = parseSegments(
    wrap(`    // { id: "old", text: "Old line that must not be spoken." },
    /* { id: "older", off: 3, text: "Neither this one." }, */
    { id: "live", off: 12, text: "The live line." },`),
  );
  assert.deepEqual(segs, [{ id: "live", text: "The live line." }]);
});

test("comment markers and braces inside the text are kept as text", () => {
  const segs = parseSegments(wrap(`    { id: "url", text: "See https://example.org/a /* not a comment */ and {braces}." },`));
  assert.equal(segs[0].text, "See https://example.org/a /* not a comment */ and {braces}.");
});

test("a segment-looking string inside a text is not a segment", () => {
  const segs = parseSegments(wrap(`    { id: "outer", text: "He typed { id: \\"inner\\", text: \\"x\\" } here." },`));
  assert.deepEqual(segs, [{ id: "outer", text: 'He typed { id: "inner", text: "x" } here.' }]);
});

test("escaped quotes and backslashes are read the way TypeScript reads them", () => {
  const segs = parseSegments(wrap(`    { id: "q", text: "She said \\"go\\" and typed C:\\\\tmp." },`));
  assert.equal(segs[0].text, 'She said "go" and typed C:\\tmp.');
});

for (const [name, body] of [
  ["other escapes", `    { id: "n", text: "line one\\nline two" },`],
  ["unicode escapes", `    { id: "u", text: "caf\\u00e9" },`],
  ["single-quoted text", `    { id: "s", text: 'single quoted' },`],
  ["template-literal text", "    { id: \"t\", text: `template` },"],
  ["concatenated text", `    { id: "c", text: "part one " + "part two" },`],
  ["a variable as text, next to a readable line", `    { id: "ok", text: "A readable line." },\n    { id: "v", text: LINE },`],
  ["a function call as text", `    { id: "ok", text: "A readable line." },\n    { id: "f", text: line("x") },`],
  ["shorthand text", `    { id: "ok", text: "A readable line." },\n    { id: "s", off: 3, text },`],
  ["a variable as id", `    { id: "ok", text: "A readable line." },\n    { id: NAME, text: "Second line." },`],
  ["quoted keys", `    { id: "ok", text: "A readable line." },\n    { "id": "q", "text": "Second line." },`],
  ["text before id", `    { text: "wrong order", id: "o" },`],
  ["duplicate ids", `    { id: "d", text: "one" },\n    { id: "d", text: "two" },`],
  ["ids that are not file-name safe", `    { id: "../x", text: "one" },`],
]) {
  test(`${name} are refused instead of guessed`, () => {
    assert.throws(() => parseSegments(wrap(body)));
  });
}

test("type declarations and quoted scene keys around NARRATION do not count as fields", () => {
  const src = `export type NarSeg = { id: string; text: string; off?: number };
export const estimateFrames = (text: string) => text.length;
export const NARRATION: Record<string, NarSeg[]> = {
  "scene-1": [
    { id: "a", off: 12, text: "First." },
    { id: "b", text: "Second." },
  ],
};
`;
  assert.deepEqual(parseSegments(src).map((s) => s.id), ["a", "b"]);
});

test("--only: absent is null, a list is a list, a missing value is an error", () => {
  assert.equal(listOption("--only", ["node", "x", "--confirm"]), null);
  assert.deepEqual(listOption("--only", ["node", "x", "--only", "a, b"]), ["a", "b"]);
  for (const argv of [["--only"], ["--only", ""], ["--only", "--force"], ["--only", "a,"], ["--only", ","], ["--only", " "]]) {
    assert.throws(() => listOption("--only", ["node", "x", "--confirm", ...argv]), /--only needs a value/);
  }
});

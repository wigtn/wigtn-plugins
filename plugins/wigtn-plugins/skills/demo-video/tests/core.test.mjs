import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import {
  assertCanvas, assertWithinLimit, audioState, captionSlices, emptyManifest, own, planNarration, resolveAudio, segmentFrames,
  TAIL_SECONDS, validateManifest,
} from "../template/src/core.mjs";
import { TEMPLATE } from "./helpers.mjs";

const entry = (over = {}) => ({ text: "Hello there.", voice: "v1", model: "m1", file: "a.0123456789ab.mp3", seconds: 2, timing: "measured", ...over });
const manifest = (segments) => ({ version: 1, segments });
const want = { voice: "v1", model: "m1" };

test("manifest: the empty manifest is valid, a damaged one is not", () => {
  assert.deepEqual(validateManifest(emptyManifest()), {});
  for (const bad of [null, [], {}, { version: 2, segments: {} }, { version: 1 }, manifest({ a: entry({ file: "../a.mp3" }) }),
    manifest({ a: entry({ file: "dir/a.mp3" }) }), manifest({ a: entry({ seconds: Infinity }) }), manifest({ a: entry({ timing: "real" }) }),
    manifest({ a: { dur: 68, hash: "old-format" } })]) {
    assert.throws(() => validateManifest(bad), /not valid/);
  }
});

test("audioState: text, voice and model each make audio stale", () => {
  assert.equal(audioState(undefined, { text: "x", ...want }).state, "missing");
  assert.equal(audioState(entry(), { text: "Hello there.", ...want }).state, "fresh");
  assert.deepEqual(audioState(entry(), { text: "Hello there!", ...want }), { state: "stale", changed: ["text"] });
  assert.deepEqual(audioState(entry(), { text: "Hello there.", voice: "v2", model: "m1" }).changed, ["voice"]);
  assert.deepEqual(audioState(entry(), { text: "Hello there.", voice: "v1", model: "m2" }).changed, ["model"]);
});

test("resolveAudio: captions-only ignores the manifest completely", () => {
  assert.deepEqual(resolveAudio({ enabled: false, manifest: { garbage: true }, segments: [{ id: "a", text: "x" }], ...want }), {});
});

test("resolveAudio: with audio on, an edited line fails the build and names the segment", () => {
  const m = manifest({ a: entry(), b: entry({ text: "Second." }) });
  const segs = [{ id: "a", text: "Hello there." }, { id: "b", text: "Second, edited." }];
  assert.throws(() => resolveAudio({ enabled: true, manifest: m, segments: segs, ...want }), /b \(text changed\)/);
  assert.throws(() => resolveAudio({ enabled: true, manifest: m, segments: [...segs.slice(0, 1), { id: "c", text: "New." }], ...want }), /c \(no audio\)/);
  assert.throws(() => resolveAudio({ enabled: true, manifest: m, segments: segs.slice(0, 1), voice: "v2", model: "m1" }), /a \(voice changed\)/);
  assert.throws(() => resolveAudio({ enabled: true, manifest: m, segments: segs.slice(0, 1), voice: "v1", model: "m9" }), /a \(model changed\)/);
  assert.throws(() => resolveAudio({ enabled: true, manifest: {}, segments: segs, ...want }), /not valid/);
});

test("resolveAudio: fresh audio is returned, and its length does not depend on FPS", () => {
  const a = resolveAudio({ enabled: true, manifest: manifest({ a: entry() }), segments: [{ id: "a", text: "Hello there." }], ...want }).a;
  assert.equal(a.file, "a.0123456789ab.mp3");
  const frames = (fps) => Math.ceil((a.seconds + TAIL_SECONDS) * fps);
  assert.equal(frames(30), 69);
  assert.equal(frames(60), 137); // same seconds, more frames: changing FPS cannot reuse a stale frame count
});

const plan = (scenes, narration, frames) =>
  planNarration({ scenes, tr: 16, narration, framesOf: (s) => frames[s.id], gap: 9, fps: 30 });

test("planNarration: starts and total account for the transition overlap", () => {
  const p = plan([{ id: "title", dur: 120 }, { id: "next", dur: 120 }], { title: [{ id: "t", off: 12, text: "x" }] }, { t: 60 });
  assert.deepEqual(p.starts, { title: 0, next: 104 });
  assert.equal(p.total, 224);
  assert.deepEqual(p.items, [{ id: "t", scene: "title", text: "x", from: 12, frames: 60 }]);
});

test("planNarration: lines that overlap across a transition are an error", () => {
  // The review's case: 120-frame title, off 12 + 108 frames fits the scene (ends at 120),
  // but the next scene starts at 104 and its line at 116: 4 frames of overlap.
  const scenes = [{ id: "title", dur: 120 }, { id: "next", dur: 120 }];
  const narration = { title: [{ id: "t", off: 12, text: "x" }], next: [{ id: "n", off: 12, text: "y" }] };
  assert.throws(() => plan(scenes, narration, { t: 108, n: 30 }), /overlap by 4 frames/);
  assert.doesNotThrow(() => plan(scenes, narration, { t: 104, n: 30 }));
});

test("planNarration: unknown scene keys, overlong scenes and duplicate ids are errors", () => {
  const scenes = [{ id: "title", dur: 120 }];
  assert.throws(() => plan(scenes, { tilte: [{ id: "t", off: 0, text: "x" }] }, { t: 10 }), /no scene with that id/);
  assert.throws(() => plan(scenes, { title: [{ id: "t", off: 12, text: "x" }] }, { t: 109 }), /its narration needs/);
  assert.throws(() => plan(scenes, { title: [{ id: "t", text: "x" }, { id: "t", text: "y" }] }, { t: 10 }), /used twice/);
  assert.throws(() => plan([...scenes, ...scenes], {}, {}), /used twice in SCENES/);
});

test("planNarration: an off before the scene start, or one that is not a number, is an error", () => {
  const scenes = [{ id: "title", dur: 120 }];
  for (const off of [-1, -30, NaN, Infinity, "12"]) {
    assert.throws(() => plan(scenes, { title: [{ id: "t", off, text: "x" }] }, { t: 10 }), /off is a number of frames/, String(off));
  }
  assert.doesNotThrow(() => plan(scenes, { title: [{ id: "t", off: 0, text: "x" }] }, { t: 10 }));
  assert.doesNotThrow(() => plan(scenes, { title: [{ id: "t", text: "x" }] }, { t: 10 }));
});

test("ids named like Object.prototype members are ordinary ids", () => {
  assert.equal(own({}, "constructor"), undefined);
  assert.equal(own({ a: 1 }, "a"), 1);
  // captions-only: AUDIO is {}; the length must be the estimate, not NaN from an inherited function
  assert.equal(segmentFrames({}, { id: "constructor", text: "x", est: 20 }, 30, () => 99), 20);
  assert.equal(segmentFrames({}, { id: "toString", text: "x" }, 30, () => 99), 99);
  assert.equal(segmentFrames({ a: { seconds: 2 } }, { id: "a", text: "x", est: 20 }, 30, () => 99), 69);
  assert.throws(
    () => resolveAudio({ enabled: true, manifest: manifest({}), segments: [{ id: "constructor", text: "x" }], ...want }),
    /constructor \(no audio\)/,
  );
  const p = plan([{ id: "constructor", dur: 120 }], { constructor: [{ id: "valueOf", off: 12, text: "x" }] }, { valueOf: 30 });
  assert.deepEqual(p.items, [{ id: "valueOf", scene: "constructor", text: "x", from: 12, frames: 30 }]);
  assert.throws(() => plan([{ id: "title", dur: 120 }], { toString: [{ id: "t", text: "x" }] }, { t: 10 }), /no scene with that id/);
});

test("captionSlices: every caption gets its time inside the segment", () => {
  // The review's case: two sentences in a 16-frame segment. The old layout gave the first
  // all 16 frames and started the second where the segment ends.
  assert.deepEqual(captionSlices(["One.", "Two."], 16), [{ text: "One. Two.", from: 0, frames: 16 }]);
  assert.deepEqual(captionSlices(["One.", "Two."], 32), [{ text: "One.", from: 0, frames: 16 }, { text: "Two.", from: 16, frames: 16 }]);
  assert.deepEqual(captionSlices(["One.", "Two."], 31), [{ text: "One. Two.", from: 0, frames: 31 }]);
  assert.deepEqual(captionSlices(["Only one."], 5), [{ text: "Only one.", from: 0, frames: 5 }]);
  assert.deepEqual(captionSlices([], 40), []);
  for (const [chunks, frames] of [
    [["Hi.", "A much longer sentence that takes most of the time."], 90],
    [["A much longer sentence that takes most of the time.", "Hi."], 90],
    [["a.", "b.", "A long one in the middle of the others.", "c.", "d."], 81],
    [["aa.", "bbbb.", "cc."], 50],
    [["Same length one.", "Same length two.", "Same length 3.."], 100],
  ]) {
    const out = captionSlices(chunks, frames);
    assert.equal(out[0].from, 0);
    out.forEach((c, i) => {
      assert.ok(c.frames >= 16, `${JSON.stringify(out)}: a caption is shorter than 16 frames`);
      assert.equal(c.from + c.frames, i === out.length - 1 ? frames : out[i + 1].from, "slices are back to back and end with the segment");
    });
    assert.equal(out.map((c) => c.text).join(" "), chunks.join(" "), "no text is dropped");
  }
  // with room to spare, the share follows the character count
  assert.deepEqual(captionSlices(["1234567890", "1234567890123456789012345678901234567890"], 100).map((c) => c.frames), [20, 80]);
});

test("assertWithinLimit compares seconds, the unit the final check measures", () => {
  // 30 fps, limit 10.02 s: 301 frames is 10.033 s. Rounding the limit to frames (301) let it pass.
  assert.throws(() => assertWithinLimit(301, 30, 10.02), /Timeline is 10\.03s but LIMIT_SECONDS is 10\.02s/);
  assert.doesNotThrow(() => assertWithinLimit(300, 30, 10.02));
  assert.doesNotThrow(() => assertWithinLimit(4500, 30, 150));
  assert.throws(() => assertWithinLimit(4501, 30, 150));
});

test("assertCanvas: only the canvas the scenes are laid out for", () => {
  assert.doesNotThrow(() => assertCanvas(1920, 1080));
  for (const [w, h] of [[1280, 720], [3840, 2160], [1080, 1920], [1920, 1200]]) {
    assert.throws(() => assertCanvas(w, h), /laid out for 1920x1080 only/);
  }
});

test("the template ships the manifest the recovery note names, and the renderer calls the shared checks", () => {
  assert.deepEqual(JSON.parse(fs.readFileSync(path.join(TEMPLATE, "narration-manifest.json"), "utf8")), emptyManifest());
  const src = (f) => fs.readFileSync(path.join(TEMPLATE, "src", f), "utf8");
  assert.match(src("Root.tsx"), /^assertCanvas\(WIDTH, HEIGHT\);$/m);
  assert.match(src("Demo.tsx"), /^assertWithinLimit\(TOTAL, FPS, LIMIT_SECONDS\);$/m);
  assert.match(src("Caption.tsx"), /segmentFrames\(AUDIO, s, FPS, estimateFrames\)/);
  assert.match(src("Caption.tsx"), /captionSlices\(chunkText\(s\.text\), s\.frames\)/);
});

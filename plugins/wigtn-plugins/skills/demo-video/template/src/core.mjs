// Pure rules shared by the renderer (src/*.tsx) and the scripts (scripts/*.mjs).
// No Node or browser APIs here: the same file runs in both, so the decision
// "is this audio still valid for this line" cannot differ between them.

export const MANIFEST_VERSION = 1;
/** Breathing room added after each audio clip, in seconds. */
export const TAIL_SECONDS = 0.28;
export const TIMINGS = ["measured", "aligned", "estimated"];

/** The canvas every scene is laid out for (window geometry, type scale, caption band). */
export const CANVAS = { width: 1920, height: 1080 };
/** Shortest time a caption stays up, in frames: its fade in and out need this much. */
export const MIN_CAPTION_FRAMES = 16;

const isObject = (v) => v !== null && typeof v === "object" && !Array.isArray(v);

/**
 * `map[key]` for keys the map itself holds. A segment or scene id such as "constructor"
 * must not find a function inherited from Object.prototype.
 */
export function own(map, key) {
  return Object.prototype.hasOwnProperty.call(map, key) ? map[key] : undefined;
}

/** Estimated speaking time of a line, in seconds. */
export function estimateSeconds(text, wordsPerSecond) {
  return text.trim().split(/\s+/).length / wordsPerSecond + 0.3;
}

export function emptyManifest() {
  return { version: MANIFEST_VERSION, segments: {} };
}

/**
 * Throws when narration-manifest.json is not a manifest this version wrote.
 * A damaged manifest is never treated as empty: that would regenerate (and bill) everything.
 * @returns {Record<string, {text: string, voice: string, model: string, file: string, seconds: number, timing: string}>}
 */
export function validateManifest(m) {
  const bad = (why) => new Error(`narration-manifest.json is not valid (${why}).`);
  if (!isObject(m)) throw bad("not an object");
  if (m.version !== MANIFEST_VERSION) throw bad(`version must be ${MANIFEST_VERSION}`);
  if (!isObject(m.segments)) throw bad("segments must be an object");
  for (const [id, e] of Object.entries(m.segments)) {
    if (!isObject(e)) throw bad(`segment ${id} is not an object`);
    for (const k of ["text", "voice", "model", "file", "timing"]) {
      if (typeof e[k] !== "string" || !e[k]) throw bad(`segment ${id}: ${k} must be a non-empty string`);
    }
    if (!/^[A-Za-z0-9][A-Za-z0-9._-]*\.mp3$/.test(e.file)) throw bad(`segment ${id}: file must be a plain .mp3 name`);
    if (!TIMINGS.includes(e.timing)) throw bad(`segment ${id}: timing must be one of ${TIMINGS.join(", ")}`);
    if (!(Number.isFinite(e.seconds) && e.seconds > 0)) throw bad(`segment ${id}: seconds must be a positive number`);
  }
  return m.segments;
}

/**
 * Is the recorded audio for a segment generated from exactly this text, voice and model?
 * @returns {{state: "fresh" | "missing" | "stale", changed: string[]}}
 */
export function audioState(entry, want) {
  if (!entry) return { state: "missing", changed: [] };
  const changed = ["text", "voice", "model"].filter((k) => entry[k] !== want[k]);
  return { state: changed.length ? "stale" : "fresh", changed };
}

/**
 * Audio to play per segment id.
 * - enabled = false: captions only. The manifest is ignored, whatever it contains.
 * - enabled = true: every segment must have fresh audio. Anything else is an error,
 *   so a film never plays an old sentence under a new caption and never ships half voiced.
 * @returns {Record<string, {file: string, seconds: number, timing: string}>}
 */
export function resolveAudio({ enabled, manifest, segments, voice, model }) {
  if (!enabled) return {};
  const entries = validateManifest(manifest);
  const out = {};
  const problems = [];
  for (const s of segments) {
    const entry = own(entries, s.id);
    const { state, changed } = audioState(entry, { text: s.text, voice, model });
    if (state === "fresh") out[s.id] = entry;
    else problems.push(state === "missing" ? `${s.id} (no audio)` : `${s.id} (${changed.join(", ")} changed)`);
  }
  if (problems.length) {
    throw new Error(
      `NARRATION_AUDIO is true but the audio does not match the script: ${problems.join("; ")}. ` +
        `Either set NARRATION_AUDIO = false in src/config.ts (captions only), or regenerate those segments ` +
        `with scripts/gen-tts.mjs (a paid call that needs approval). Nothing is regenerated automatically.`,
    );
  }
  return out;
}

/**
 * Length of a segment in frames: its audio (plus a short tail) when it has one, else
 * `est`, else an estimate from the text.
 * @param {Record<string, {seconds: number}>} audio result of resolveAudio
 * @param {{id: string, text: string, est?: number}} segment
 * @param {number} fps
 * @param {(text: string) => number} estimateFrames
 */
export function segmentFrames(audio, segment, fps, estimateFrames) {
  const a = own(audio, segment.id);
  return a ? Math.ceil((a.seconds + TAIL_SECONDS) * fps) : (segment.est ?? estimateFrames(segment.text));
}

/**
 * Give every caption chunk of a segment its time inside the segment's `frames`.
 * Shares follow the character count, no chunk gets less than `min` frames, and the
 * slices add up to exactly `frames`, so the last one never starts where the segment
 * ends. When the segment is too short to give each chunk `min` frames, neighbouring
 * chunks are joined into one caption (shortest pair first).
 * @param {string[]} chunks
 * @param {number} frames
 * @returns {{text: string, from: number, frames: number}[]}
 */
export function captionSlices(chunks, frames, min = MIN_CAPTION_FRAMES) {
  const parts = chunks.filter((c) => c.length > 0);
  if (!parts.length) return [];
  const room = Math.max(1, Math.floor(frames / min));
  while (parts.length > room) {
    let at = 0;
    for (let i = 1; i < parts.length - 1; i++) {
      if (parts[i].length + parts[i + 1].length < parts[at].length + parts[at + 1].length) at = i;
    }
    parts.splice(at, 2, `${parts[at]} ${parts[at + 1]}`);
  }
  // Chunks whose proportional share would be under `min` get exactly `min`; the rest
  // share what is left by character count.
  const floored = new Set();
  let share = () => 0;
  for (;;) {
    const free = frames - floored.size * min;
    const chars = parts.reduce((a, c, i) => (floored.has(i) ? a : a + c.length), 0);
    share = (i) => (floored.has(i) ? min : (free * parts[i].length) / chars);
    const short = parts.findIndex((_, i) => !floored.has(i) && share(i) < min);
    if (short < 0 || floored.size === parts.length - 1) break;
    floored.add(short);
  }
  const out = [];
  let edge = 0;
  let from = 0;
  parts.forEach((text, i) => {
    edge += share(i);
    const end = i === parts.length - 1 ? frames : Math.round(edge);
    out.push({ text, from, frames: end - from });
    from = end;
  });
  return out;
}

/** Throws unless the composition is the canvas the scenes are laid out for. */
export function assertCanvas(width, height) {
  if (width !== CANVAS.width || height !== CANVAS.height) {
    throw new Error(
      `WIDTH x HEIGHT is ${width}x${height}, but the scenes are laid out for ${CANVAS.width}x${CANVAS.height} only: ` +
        `another canvas crops the footage window and lets captions cover it. Keep ${CANVAS.width}x${CANVAS.height} in ` +
        `src/config.ts, render, then convert the file to the size you need (for example ` +
        `\`npx remotion ffmpeg -i out/demo.mp4 -vf scale=1280:720 -c:a copy out/demo-720p.mp4\`).`,
    );
  }
}

/**
 * Throws when the timeline is longer than the limit. The comparison is in seconds,
 * the unit the final check (check-video.mjs --max-seconds) measures: rounding the
 * limit to frames first would let a film through that the final check then fails.
 */
export function assertWithinLimit(totalFrames, fps, limitSeconds) {
  if (totalFrames / fps > limitSeconds) {
    throw new Error(
      `Timeline is ${(totalFrames / fps).toFixed(2)}s but LIMIT_SECONDS is ${limitSeconds}s (src/config.ts). Shorten scenes in src/Demo.tsx.`,
    );
  }
}

/**
 * Lay the narration out on the global timeline and reject anything that would
 * collide or start before its scene. `scenes` are in film order; adjacent scenes overlap by `tr` frames.
 * `framesOf(segment)` gives a segment's length in frames.
 * @returns {{starts: Record<string, number>, total: number, items: {id: string, scene: string, text: string, from: number, frames: number}[]}}
 */
export function planNarration({ scenes, tr, narration, framesOf, gap, fps }) {
  const sec = (f) => `${(f / fps).toFixed(1)}s`;
  const starts = {};
  let acc = 0;
  for (const s of scenes) {
    if (own(starts, s.id) !== undefined) throw new Error(`Scene id "${s.id}" is used twice in SCENES.`);
    starts[s.id] = acc;
    acc += s.dur - tr;
  }
  const total = scenes.length ? acc + tr : 0;
  const durOf = Object.fromEntries(scenes.map((s) => [s.id, s.dur]));

  const items = [];
  const seen = new Set();
  for (const [scene, segs] of Object.entries(narration)) {
    if (own(starts, scene) === undefined) {
      throw new Error(`narration.ts has lines for scene "${scene}", but SCENES in Demo.tsx has no scene with that id.`);
    }
    for (const s of segs) {
      if (s.off !== undefined && !(Number.isFinite(s.off) && s.off >= 0)) {
        throw new Error(
          `Narration "${s.id}" (scene "${scene}") has off ${s.off}. off is a number of frames after the scene starts: 0 or more.`,
        );
      }
    }
    let cursor = starts[scene] + (segs[0]?.off ?? 0);
    for (const s of segs) {
      if (seen.has(s.id)) throw new Error(`Narration segment id "${s.id}" is used twice.`);
      seen.add(s.id);
      const frames = framesOf(s);
      items.push({ id: s.id, scene, text: s.text, from: cursor, frames });
      cursor += frames + gap;
    }
    const end = cursor - gap;
    if (segs.length && end > starts[scene] + durOf[scene]) {
      throw new Error(
        `Scene "${scene}" is ${sec(durOf[scene])} but its narration needs ${sec(end - starts[scene])}. ` +
          `Lengthen the scene in src/Demo.tsx or trim its text in src/narration.ts.`,
      );
    }
  }
  items.sort((a, b) => a.from - b.from);
  for (let i = 1; i < items.length; i++) {
    const a = items[i - 1];
    const b = items[i];
    if (a.from + a.frames > b.from) {
      throw new Error(
        `Narration "${a.id}" (scene "${a.scene}") is still running when "${b.id}" (scene "${b.scene}") starts: ` +
          `they overlap by ${a.from + a.frames - b.from} frames across the transition. ` +
          `Shorten "${a.id}", lengthen scene "${a.scene}", or raise the off of "${b.id}".`,
      );
    }
  }
  return { starts, total, items };
}

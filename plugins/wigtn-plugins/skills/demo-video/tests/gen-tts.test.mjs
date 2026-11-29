import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { FAKE_KEY, fakeProbe, MARKER, MOCK, project, run } from "./helpers.mjs";

// Every run preloads the mock: fetch never reaches the network, and calls are logged.
function tts(dir, args, env = {}) {
  const log = path.join(dir, "fetch.log");
  const base = { ELEVENLABS_API_KEY: "", FFPROBE: fakeProbe(dir, "", 1), MOCK_LOG: log };
  const r = run(process.execPath, ["--import", MOCK, "scripts/gen-tts.mjs", ...args], { cwd: dir, env: { ...base, ...env } });
  return { ...r, calls: fs.existsSync(log) ? fs.readFileSync(log, "utf8").trim().split("\n").length : 0 };
}
const manifestOf = (dir) => fs.readFileSync(path.join(dir, "narration-manifest.json"), "utf8");
const audioDir = (dir) => path.join(dir, "public", "audio", "narration");
const audioFiles = (dir) => (fs.existsSync(audioDir(dir)) ? fs.readdirSync(audioDir(dir)).sort() : []);
const KEY = { ELEVENLABS_API_KEY: FAKE_KEY };
const clean = (r) => {
  assert.ok(!r.out.includes(MARKER), "provider response or exception text leaked");
  assert.ok(!r.out.includes(FAKE_KEY), "API key leaked");
};

test("--plan needs no key and sends nothing", (t) => {
  const r = tts(project(t), ["--plan"]);
  assert.equal(r.code, 0);
  assert.equal(r.calls, 0);
  assert.match(r.out, /4 of 4 segments, 185 characters/);
});

test("no key, or no --confirm: exit 1 and nothing is sent", (t) => {
  const dir = project(t);
  let r = tts(dir, ["--confirm"]);
  assert.equal(r.code, 1);
  assert.match(r.out, /ELEVENLABS_API_KEY is not set/);
  r = tts(dir, [], KEY);
  assert.equal(r.code, 1);
  assert.match(r.out, /paid API call/);
  assert.equal(r.calls, 0);
  clean(r);
});

test("HTTP error: only a status code and a fixed label are printed", (t) => {
  const r = tts(project(t), ["--confirm"], { ...KEY, MOCK_MODE: "401" });
  assert.equal(r.code, 1);
  assert.match(r.out, /FAILED title: http_401_unauthorized/);
  clean(r);
});

test("network error, non-JSON body, body without audio: fixed codes, no raw text", (t) => {
  for (const [mode, code] of [["throw", "network_error"], ["bad-json", "bad_response_not_json"], ["no-audio", "bad_response_no_audio"]]) {
    const r = tts(project(t), ["--confirm"], { ...KEY, MOCK_MODE: mode });
    assert.equal(r.code, 1);
    assert.match(r.out, new RegExp(`FAILED title: ${code}`));
    clean(r);
  }
});

test("success: content-named audio, a valid manifest, and a second run costs nothing", (t) => {
  const dir = project(t);
  let r = tts(dir, ["--confirm"], KEY);
  assert.equal(r.code, 0, r.out);
  assert.equal(r.calls, 4);
  clean(r);
  const m = JSON.parse(manifestOf(dir));
  assert.equal(m.version, 1);
  assert.deepEqual(Object.keys(m.segments), ["title", "footage-1", "points", "outro"]);
  const e = m.segments.title;
  assert.equal(e.text, "Open with what the system is.");
  assert.equal(e.timing, "aligned"); // the fake ffprobe fails, so the provider's last timestamp is used and labelled
  assert.equal(e.seconds, 2);
  assert.match(e.file, /^title\.[0-9a-f]{12}\.mp3$/);
  assert.deepEqual(audioFiles(dir), Object.values(m.segments).map((s) => s.file).sort());
  assert.ok(!manifestOf(dir).includes(FAKE_KEY));

  r = tts(dir, ["--confirm"], KEY);
  assert.equal(r.code, 0);
  assert.match(r.out, /Nothing to generate/);
  assert.equal(r.calls, 4); // no new calls
});

test("a working ffprobe makes the length 'measured'", (t) => {
  const dir = project(t);
  const r = tts(dir, ["--confirm", "--only", "title"], { ...KEY, FFPROBE: fakeProbe(dir, "3.25\n") });
  assert.equal(r.code, 0, r.out);
  const e = JSON.parse(manifestOf(dir)).segments.title;
  assert.deepEqual([e.seconds, e.timing], [3.25, "measured"]);
  assert.match(r.out, /Still without current audio: footage-1, points, outro/);
});

test("an edited line is reported stale, and only that line is sent again", (t) => {
  const dir = project(t);
  tts(dir, ["--confirm"], KEY);
  const file = path.join(dir, "src", "narration.ts");
  fs.writeFileSync(file, fs.readFileSync(file, "utf8").replace("Open with what the system is.", "Open with one sentence."));
  let r = tts(dir, ["--plan"]);
  assert.match(r.out, /send {2}title .* stale \(text changed\)/);
  assert.match(r.out, /1 of 4 segments/);
  const before = JSON.parse(manifestOf(dir)).segments.title.file;
  r = tts(dir, ["--confirm"], KEY);
  assert.equal(r.code, 0, r.out);
  assert.equal(r.calls, 5);
  const after = JSON.parse(manifestOf(dir)).segments.title;
  assert.equal(after.text, "Open with one sentence.");
  assert.notEqual(after.file, before);
  assert.ok(!audioFiles(dir).includes(before), "audio nothing points at is removed after the manifest is replaced");
});

test("changing the voice or model makes every line stale", (t) => {
  const dir = project(t);
  tts(dir, ["--confirm"], KEY);
  const cfg = path.join(dir, "src", "config.ts");
  fs.writeFileSync(cfg, fs.readFileSync(cfg, "utf8").replace("eleven_multilingual_v2", "another_model"));
  assert.match(tts(dir, ["--plan"]).out, /4 of 4 segments/);
});

test("manifest write failure: the old manifest and the audio it points at are untouched", (t) => {
  const dir = project(t);
  tts(dir, ["--confirm"], KEY);
  const manifestBefore = manifestOf(dir);
  const old = JSON.parse(manifestBefore).segments.title.file;
  const oldBytes = fs.readFileSync(path.join(audioDir(dir), old));
  const file = path.join(dir, "src", "narration.ts");
  fs.writeFileSync(file, fs.readFileSync(file, "utf8").replace("Open with what the system is.", "A new opening line."));

  const r = tts(dir, ["--confirm"], { ...KEY, MOCK_FAIL_MANIFEST: "1" });
  assert.equal(r.code, 1);
  assert.match(r.out, /FAILED title: manifest_write_failed_ENOSPC/);
  clean(r);
  assert.equal(manifestOf(dir), manifestBefore);
  assert.deepEqual(fs.readFileSync(path.join(audioDir(dir), old)), oldBytes);
  assert.deepEqual(fs.readdirSync(dir).filter((f) => f.includes(".tmp-")), [], "no temp manifest left behind");
});

test("a later segment failing keeps the earlier ones", (t) => {
  const dir = project(t);
  const r = tts(dir, ["--confirm"], { ...KEY, MOCK_MODE: "second-500" });
  assert.equal(r.code, 1);
  assert.match(r.out, /FAILED footage-1: http_500_provider_error/);
  clean(r);
  assert.deepEqual(Object.keys(JSON.parse(manifestOf(dir)).segments), ["title"]);
});

test("a damaged manifest stops the run instead of regenerating everything", (t) => {
  for (const content of ['{"version": 1, "segments": {"title": {"text": "Open', "{}", '{"title":{"dur":68,"hash":"x"}}']) {
    const dir = project(t);
    fs.writeFileSync(path.join(dir, "narration-manifest.json"), content);
    for (const args of [["--plan"], ["--confirm"]]) {
      const r = tts(dir, args, KEY);
      assert.equal(r.code, 2, r.out);
      assert.match(r.out, /cannot be used/);
      assert.equal(r.calls, 0);
    }
    assert.equal(manifestOf(dir), content);
  }
});

test("unsafe narration text stops the run before anything is sent", (t) => {
  const dir = project(t);
  const file = path.join(dir, "src", "narration.ts");
  fs.writeFileSync(file, fs.readFileSync(file, "utf8").replace('"Open with what the system is."', '"Open " + "with"'));
  const r = tts(dir, ["--confirm"], KEY);
  assert.equal(r.code, 2);
  assert.equal(r.calls, 0);
});

test("--only without a value is refused before anything is sent, never widened to every line", (t) => {
  const dir = project(t);
  for (const args of [["--confirm", "--only"], ["--only", "--confirm"], ["--confirm", "--only", ""], ["--confirm", "--only", "title,"], ["--confirm", "--force", "--only"]]) {
    const r = tts(dir, args, KEY);
    assert.equal(r.code, 2, `${args.join(" ")}: ${r.out}`);
    assert.match(r.out, /--only needs a value/);
    assert.match(r.out, /Nothing was sent/);
    assert.equal(r.calls, 0);
  }
  assert.equal(tts(dir, ["--plan", "--only"]).code, 2);
  assert.deepEqual(JSON.parse(manifestOf(dir)).segments, {});
  assert.deepEqual(audioFiles(dir), []);
});

test("a line whose text is not written out stops plan, budget and the paid run", (t) => {
  const dir = project(t);
  const file = path.join(dir, "src", "narration.ts");
  fs.writeFileSync(file, fs.readFileSync(file, "utf8").replace('"State each result once, with its source."', "RESULT_LINE"));
  for (const args of [["--plan"], ["--confirm"]]) {
    const r = tts(dir, args, KEY);
    assert.equal(r.code, 2, r.out);
    assert.match(r.out, /4 id fields found but 3 segments could be read/);
    assert.equal(r.calls, 0);
  }
  assert.equal(run(process.execPath, ["scripts/budget.mjs"], { cwd: dir }).code, 2);
});

const LOCK = "narration-manifest.json.lock";

test("a second run while one is sending stops with nothing sent, and no entry or audio is lost", async (t) => {
  const dir = project(t);
  const logA = path.join(dir, "fetch-a.log");
  const hold = path.join(dir, "release-a"); // A stays inside its request until this file exists
  const env = { ...process.env, ...KEY, FFPROBE: fakeProbe(dir, "", 1), MOCK_LOG: logA, MOCK_HOLD_FILE: hold };
  const a = spawn(process.execPath, ["--import", MOCK, "scripts/gen-tts.mjs", "--confirm", "--only", "title"], { cwd: dir, env, stdio: "ignore" });
  const done = new Promise((resolve) => a.on("exit", resolve));
  while (!fs.existsSync(logA)) await new Promise((r) => setTimeout(r, 20)); // A is inside its request
  assert.ok(fs.existsSync(path.join(dir, LOCK)));

  const b = tts(dir, ["--confirm", "--only", "points"], KEY);
  assert.equal(b.code, 1, b.out);
  assert.match(b.out, /Another gen-tts run is using this project/);
  assert.equal(b.calls, 0);
  assert.equal(tts(dir, ["--plan"]).code, 0, "--plan does not need the lock");

  fs.writeFileSync(hold, "");
  assert.equal(await done, 0);
  assert.ok(!fs.existsSync(path.join(dir, LOCK)), "the lock is released when the run ends");
  const again = tts(dir, ["--confirm", "--only", "points"], KEY);
  assert.equal(again.code, 0, again.out);
  const m = JSON.parse(manifestOf(dir)).segments;
  assert.deepEqual(Object.keys(m), ["title", "points"]);
  assert.deepEqual(audioFiles(dir), [m.title.file, m.points.file].sort());
});

test("the lock: a live owner blocks, a crashed owner does not, and a failed run releases it", (t) => {
  const dir = project(t);
  const lock = path.join(dir, LOCK);
  fs.writeFileSync(lock, `${process.pid}\n`); // this test process is alive
  let r = tts(dir, ["--confirm", "--only", "title"], KEY);
  assert.equal(r.code, 1);
  assert.equal(r.calls, 0);
  assert.ok(fs.existsSync(lock), "another run's lock is left alone");

  const dead = run(process.execPath, ["-e", "console.log(process.pid)"]).stdout.trim(); // a pid that has exited
  fs.writeFileSync(lock, `${dead}\n`);
  r = tts(dir, ["--confirm", "--only", "title"], { ...KEY, MOCK_MODE: "401" });
  assert.equal(r.code, 1);
  assert.match(r.out, /FAILED title: http_401_unauthorized/); // it got past the stale lock, then failed
  assert.ok(!fs.existsSync(lock), "released after a failure");

  r = tts(dir, ["--confirm"]); // no key: stops early, still releases
  assert.equal(r.code, 1);
  assert.ok(!fs.existsSync(lock));
});

test("a segment id that is also an Object.prototype name has no audio until it is generated", (t) => {
  const dir = project(t);
  const file = path.join(dir, "src", "narration.ts");
  fs.writeFileSync(file, fs.readFileSync(file, "utf8").replace('id: "title"', 'id: "constructor"'));
  const r = tts(dir, ["--plan"]);
  assert.equal(r.code, 0, r.out);
  assert.match(r.out, /send {2}constructor .* no audio/);
});

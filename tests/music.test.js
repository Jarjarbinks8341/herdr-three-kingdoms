import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, statSync } from "node:fs";
import { musicFor, ownTrack, Player, TRACKS, VOLUMES } from "../mods/sanguo-status/music.js";
import { CAMPS } from "../mods/sanguo-agents/casting.js";

const root = new URL("../", import.meta.url);
const settle = () => new Promise((resolve) => setImmediate(resolve));

// afplay calls stay open until finish(); everything else answers at once.
function fake(ownFiles = "") {
  const calls = [], open = [];
  let clock = 0;
  const exec = (command, args) => {
    calls.push([command, ...args]);
    if (command === "ls") return Promise.resolve({ code: ownFiles ? 0 : 1, stdout: ownFiles });
    if (command !== "afplay") return Promise.resolve({ code: 0 });
    return new Promise((resolve) => open.push(resolve));
  };
  const finish = async (ms, code = 0) => { clock += ms; open.shift()({ code, stderr: "" }); await settle(); };
  const player = new Player({ exec, home: "/h/.config", now: () => clock });
  return { player, finish, played: () => calls.filter(([c]) => c === "afplay").map((c) => c[3].split("/").pop()), kills: () => calls.filter(([c]) => c === "pkill") };
}

test("music is off unless chosen, and only on macOS", () => {
  assert.equal(musicFor({ lord: "liubei" }), null);
  assert.equal(musicFor({ lord: "liubei", music: "off" }), null);
  assert.equal(musicFor({ lord: "liubei", music: "soft" }, { paused: true }), null);
  assert.equal(musicFor({ lord: "liubei", music: "soft" }, { platform: "linux" }), null);
  assert.deepEqual(musicFor({ lord: "caocao", music: "soft" }), { track: "caocao", volume: VOLUMES.soft });
  assert.equal(musicFor({ lord: "nobody", music: "normal" }).track, "liubei");
});

test("every lord has a track, and the option offers every volume", () => {
  assert.deepEqual(Object.keys(TRACKS), Object.keys(CAMPS));
  for (const name of Object.values(TRACKS).flat()) assert.ok(statSync(new URL(`mods/sanguo-status/music/${name}.m4a`, root)).size > 100000, name);
  const { music } = JSON.parse(readFileSync(new URL("layouts/three-kingdoms.json", root), "utf8")).options;
  assert.equal(music.default, "off");
  assert.deepEqual(music.choices.map((c) => c.value), ["off", ...Object.keys(VOLUMES)]);
});

test("a lord's tunes take turns, and a pause goes on with the next", async () => {
  const { player, finish, played } = fake();
  player.want({ track: "liubei", volume: 0.4 }); await settle();
  await finish(90000);
  await finish(90000);
  assert.deepEqual(played(), ["liubei.m4a", "longzhong.m4a", "liubei.m4a"]);
  player.want(null); await settle();
  await finish(9000, 15);
  player.want({ track: "liubei", volume: 0.4 }); await settle();
  assert.equal(played().at(-1), "longzhong.m4a");
});

test("Cao Cao's three tunes go round in order", async () => {
  const { player, finish, played } = fake();
  player.want({ track: "caocao", volume: 0.4 }); await settle();
  for (let i = 0; i < 3; i++) await finish(90000);
  assert.deepEqual(played(), ["caocao.m4a", "guanhai.m4a", "duange.m4a", "caocao.m4a"]);
});

test("a lone track loops, and asking again for the same one changes nothing", async () => {
  const { player, finish, played } = fake();
  const want = { track: "sunquan", volume: 0.4 };
  player.want(want); await settle();
  player.want({ ...want }); await settle();
  assert.deepEqual(played(), ["sunquan.m4a"]);
  await finish(60000);
  assert.deepEqual(played(), ["sunquan.m4a", "sunquan.m4a"]);
});

test("a new lord ends the old track, and silence starts nothing", async () => {
  const { player, finish, played, kills } = fake();
  player.want({ track: "liubei", volume: 0.4 }); await settle();
  player.want({ track: "caocao", volume: 0.4 }); await settle();
  await finish(9000, 15);
  assert.deepEqual(played(), ["liubei.m4a", "caocao.m4a"]);
  player.want(null); await settle();
  await finish(9000, 15);
  assert.equal(played().length, 2);
  assert.equal(kills().length, 3);
  assert.equal(kills()[0][2], "afplay -v [0-9.]+ (/h/\\.config/mods/sanguo-status/music|/h/\\.config/music/three-kingdoms)/");
});

test("the person's own files win: the lord's first, then the one for all", async () => {
  assert.equal(ownTrack(["all.mp3", "CaoCao.FLAC", "notes.txt"], "caocao"), "CaoCao.FLAC");
  assert.equal(ownTrack(["all.mp3", "caocao.mp3"], "liubei"), "all.mp3");
  assert.equal(ownTrack(["all.txt", ""], "liubei"), null);
  const { player, played } = fake("all.mp3\n");
  player.want({ track: "sunquan", volume: 0.4 }); await settle();
  assert.deepEqual(played(), ["all.mp3"]);
});

test("a track that won't play is given up on", async (t) => {
  t.mock.method(console, "error", () => {});
  const { player, finish, played } = fake();
  player.want({ track: "liubei", volume: 0.4 }); await settle();
  for (let i = 0; i < 3; i++) await finish(10, 1);
  assert.equal(played().length, 3);
  assert.equal(console.error.mock.callCount(), 1);
});

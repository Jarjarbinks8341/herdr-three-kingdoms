// Run with: node --test tests/*.test.js
import { test } from "node:test";
import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { pickHero, drawEdition, castPlayers, CAMPS, HEROES, OUTSIDERS, BENCH } from "../mods/sanguo-agents/casting.js";

const OFFICERS = CAMPS.liubei;
const byDay = (lord) => [...CAMPS[lord], "menghuo", "zhurong"];
const NEVER = () => 0.999; // no edition, last of the pool
const player = (address, extra = {}) => ({ address, parent: null, claude: false, role: null, ...extra });
const cast = (players, stored = {}, options = {}) => castPlayers(players, stored, {}, { random: NEVER, ...options });

test("never repeats an officer while one is free", () => {
  assert.equal(pickHero(OFFICERS, OFFICERS.slice(1)), OFFICERS[0]);
  assert.equal(pickHero(OFFICERS, [...OFFICERS, "guanyu"], () => 0), "zhangfei");
});

test("editions", () => {
  const rolls = (...v) => () => v.shift();
  assert.equal(drawEdition("guanyu", rolls(0.099)), "rare");
  assert.equal(drawEdition("zhangfei", rolls(0.1)), null);
});

test("Claude leads and the workers it starts are officers", () => {
  const { cast: c } = cast([player("t3", { claude: true }), player("mini/t14", { parent: "t3" }), player("t5", { parent: "t3", claude: true })]);
  assert.equal(c.t3, "liubei");
  assert.ok(byDay("liubei").includes(c["mini/t14"]) && byDay("liubei").includes(c.t5));
  assert.notEqual(c["mini/t14"], c.t5);
});

test("there is one manager: a second Claude is an officer", () => {
  const { cast: c } = cast([player("t1", { claude: true }), player("t2", { claude: true })]);
  assert.deepEqual(Object.values(c).filter((h) => h === "liubei").length, 1);
});

test("a lone worker is never the manager", () => {
  assert.notEqual(cast([player("t1")]).cast.t1, "liubei");
});

test("whoever has helpers is preferred, and promoted when there is no manager", () => {
  const players = [player("t1", { claude: true }), player("t2"), player("t3", { parent: "t2" })];
  assert.equal(cast(players).cast.t2, "liubei");
  assert.equal(cast(players.slice(1), { t2: "zhangfei", t3: "guanyu" }).cast.t2, "liubei");
});

test("everyone keeps their character, the closed ones give theirs back", () => {
  const stored = { t1: "liubei", t2: "machao", t9: "guanyu" };
  const r = cast([player("t1", { claude: true }), player("t2", { parent: "t1" })], stored, { alive: new Set(["t1", "t2"]) });
  assert.deepEqual(r.cast, { t1: "liubei", t2: "machao" });
  assert.equal(cast([player("t1", { claude: true }), player("t2", { parent: "t1" })], r.cast, {sources:r.origins}).changed, false);
});

test("a label picks the character", () => {
  assert.equal(cast([player("t1", { role: "zhangfei" })], { t1: "machao" }).cast.t1, "zhangfei");
  assert.ok(HEROES.includes(cast([player("t1", { role: "nobody" })]).cast.t1));
});

test("the Lu Bu only comes at night", () => {
  const all = Array.from({ length: 12 }, (_, i) => player(`t${i}`));
  assert.ok(!Object.values(cast(all).cast).includes("lubu"));
  assert.ok(Object.values(cast(all, {}, { dark: true }).cast).includes("lubu"));
});

test("the outsiders may join any lord, by day too, and stay after a restart", () => {
  for (const lord of Object.keys(CAMPS)) {
    const players = byDay(lord).map((_, i) => player(`t${i}`));
    const first = cast(players, {}, { lord });
    assert.deepEqual(Object.values(first.cast).sort(), byDay(lord).sort());
    assert.equal(cast(players, first.cast, { lord }).changed, false);
  }
  assert.ok(OUTSIDERS.every((hero) => !Object.values(CAMPS).flat().includes(hero)));
});

test("the benched are never drawn but answer to a label", () => {
  for (const lord of Object.keys(CAMPS)) {
    const players = Array.from({ length: 60 }, (_, i) => player(`t${i}`));
    const drawn = Object.values(cast(players, {}, { lord, dark: true }).cast);
    assert.ok(BENCH.every((hero) => !drawn.includes(hero)), lord);
  }
  for (const hero of BENCH) assert.equal(cast([player("t1", { role: hero })]).cast.t1, hero);
});

test("every character and edition has its art in every state", () => {
  const bases = [...HEROES, ...HEROES.map((h) => `${h}-rare`)];
  for (const b of bases) {
    for (const pose of ["", "-work", "-2", "-idle", "-idle-2", "-blocked", "-done"]) {
      assert.ok(existsSync(new URL(`../mods/sanguo-agents/sprites/${b}${pose}.svg`, import.meta.url)), b + pose);
    }
    for (const pose of ["-blocked", "-done"]) assert.ok(existsSync(new URL(`../mods/sanguo-agents/banners/${b}${pose}.png`, import.meta.url)), b + pose);
  }
});

for (const lord of Object.keys(CAMPS)) test(lord + " casts its full camp and keeps pinned roles", () => {
  const players = [player("lead", {claude:true}), player("pin", {role:"lubu"}),
    ...CAMPS[lord].map((_, i) => player("worker"+i, {parent:"lead"}))];
  const first = cast(players, {}, {lord, random:()=>0});
  assert.equal(first.cast.lead, lord);
  assert.deepEqual(Object.values(first.cast).filter(h=>h!==lord && h!=="lubu").sort(), [...CAMPS[lord]].sort());
  const resume = next => castPlayers(players, first.cast, first.rare, {lord:next, sources:first.origins, random:NEVER});
  assert.equal(resume(lord).changed, false);
  const next = lord==="caocao" ? "sunquan" : "caocao";
  const result = resume(next);
  assert.equal(result.cast.lead,next);
  assert.equal(result.cast.pin,"lubu");
  assert.deepEqual(result.rare, {pin:{sprite:"lubu-rare"}});
  for (const p of players.slice(2)) assert.ok(byDay(next).includes(result.cast[p.address]));
});

test("a labeled lord leaves one automatic command slot, even after a switch", () => {
  const players = [player("fixed", {role:"caocao"}), player("lead", {claude:true}), player("other", {claude:true})];
  const first = cast(players);
  const next = cast(players, first.cast, {sources:first.origins, lord:"caocao"});
  assert.equal(next.cast.fixed, "caocao");
  assert.equal(next.cast.lead, "caocao");
  assert.ok(byDay("caocao").includes(next.cast.other));
  assert.equal(Object.values(next.origins).filter(s => s === "manager").length, 1);
});

test("a night draw survives daylight and restart without another roll", () => {
  const players = [player("night")];
  const first = cast(players, {}, {dark:true});
  assert.equal(first.cast.night, "lubu");
  const next = cast(players, first.cast, {sources:first.origins, random:() => assert.fail("reroll")});
  assert.equal(next.changed, false);
  assert.deepEqual(next.cast, first.cast);
});

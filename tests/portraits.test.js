import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { HEROES } from "../mods/sanguo-agents/casting.js";

const dir = new URL("../mods/sanguo-agents/", import.meta.url);
const read = path => readFileSync(new URL(path, dir));
const poses = ["", "-work", "-2", "-idle", "-idle-2", "-blocked", "-done"];

// Decode the compact SVG rectangle paths. Every pixel must be covered once.
function pixels(name) {
  const svg = read("sprites/" + name + ".svg").toString();
  assert.match(svg, /width="36" height="36" viewBox="0 0 48 48"/);
  const grid = Array(48 * 48).fill(null);
  const fills = new Set();
  for (const [, color, path] of svg.matchAll(/<path fill="(#[a-f0-9]{6})" d="([^"]+)"/gi)) {
    assert.ok(!fills.has(color), name);
    fills.add(color);
    for (const match of path.matchAll(/M(\d+) (\d+)h(\d+)v(\d+)h-(\d+)z/g)) {
      const [x,y,w,h,back] = match.slice(1).map(Number);
      assert.equal(w, back);
      assert.ok(x+w <= 48 && y+h <= 48, name);
      for (let row=y; row<y+h; row++) {
        for (let col=x; col<x+w; col++) {
          const at = row*48+col;
          assert.equal(grid[at], null, name);
          grid[at] = color;
        }
      }
    }
  }
  assert.ok(!grid.includes(null), name);
  return grid;
}

test("both portrait editions cover the full grid and keep readable status marks", () => {
  assert.equal(HEROES.length, 29);
  assert.equal(readdirSync(new URL("sprites/", dir)).length, 406);
  assert.equal(readdirSync(new URL("banners/", dir)).length, 116);
  const seen = new Set();
  for (const hero of HEROES) for (const rare of ["","-rare"]) {
    for (const pose of poses) {
      const name = hero + rare + pose;
      const grid = pixels(name);
      const key = grid.join("");
      assert.ok(!seen.has(key), name);
      seen.add(key);
      const state = {"-work":"#efaf45", "-2":"#efaf45", "-done":"#63dca4", "-blocked":"#ff6553"}[pose];
      assert.equal(grid[0], rare ? "#ffdc67" : state ?? "#897052", name);
      if (state) {
        assert.equal(grid[49], state, name);
        assert.equal(grid[32*48+32], state, name);
      }
      if (pose === "-done" || pose === "-blocked") {
        const png = read("banners/" + name + ".png");
        assert.equal(png.toString("ascii", 1, 4), "PNG");
        assert.deepEqual([png.readUInt32BE(16), png.readUInt32BE(20)], [192,192]);
      }
    }
  }
});

test("the expanded sidebar and toast use the native portrait size", () => {
  const agents = read("main.js").toString();
  assert.match(agents, /const SPRITE_SIZE = 36;/);
  assert.match(agents, /const HELPER_SPRITE_SIZE = 36;/);
  assert.match(read("../sanguo-toast/main.js").toString(), /const HERO_ICON_SIZE = 36;/);
});

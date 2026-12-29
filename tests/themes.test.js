// Run with: node --test tests/themes.test.js
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { backdropFor } from "../mods/sanguo-spaces/backdrop.js";
import { inflateSync } from "node:zlib";

const ROOT = new URL("../", import.meta.url);
const json = (path) => JSON.parse(readFileSync(new URL(path, ROOT), "utf8"));
const THEMES = { light: json("themes/sanguo-day.json"), dark: json("themes/sanguo-night.json") };
const LAYOUT = json("layouts/three-kingdoms.json");
const SURFACES = ["chrome", "canvas", "popover", "selected"];
const TEXT = 4.5; // WCAG AA, body text
const SECONDARY = 3; // WCAG AA, large text and non-text UI: dim labels, accents
// The backdrop's brightest dots may pass under a word; the glow itself may not.
const SPECKS = 0.01;
const BACKDROP_SIZE = [2400, 1400];

const rgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16));

function luminance(color) {
  const [r, g, b] = color.map((c) => c / 255).map((c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(a, b) {
  const [low, high] = [luminance(a), luminance(b)].sort((x, y) => x - y);
  return (high + 0.05) / (low + 0.05);
}

// The pixels of an 8-bit RGB PNG, as tools/halftone.py writes them.
function pixels(path) {
  const png = readFileSync(new URL(path, ROOT));
  const [width, height, depth, type] = [png.readUInt32BE(16), png.readUInt32BE(20), png[24], png[25]];
  assert.deepEqual([depth, type], [8, 2], `${path}: expected 8-bit RGB`);
  const data = [];
  for (let at = 8; at < png.length; at += 12 + png.readUInt32BE(at)) {
    if (png.toString("ascii", at + 4, at + 8) === "IDAT") data.push(png.subarray(at + 8, at + 8 + png.readUInt32BE(at)));
  }
  const raw = inflateSync(Buffer.concat(data));
  const stride = width * 3;
  const out = Buffer.alloc(height * stride);
  for (let y = 0; y < height; y++) {
    const filter = raw[y * (stride + 1)];
    for (let x = 0; x < stride; x++) {
      const a = x >= 3 ? out[y * stride + x - 3] : 0;
      const b = y ? out[(y - 1) * stride + x] : 0;
      const c = x >= 3 && y ? out[(y - 1) * stride + x - 3] : 0;
      const p = a + b - c;
      const paeth = Math.abs(p - a) <= Math.abs(p - b) && Math.abs(p - a) <= Math.abs(p - c) ? a : Math.abs(p - b) <= Math.abs(p - c) ? b : c;
      const predictor = [0, a, b, (a + b) >> 1, paeth][filter];
      out[y * stride + x] = (raw[y * (stride + 1) + 1 + x] + predictor) & 255;
    }
  }
  return { width, height, out };
}

const LORDS = ["liubei", "caocao", "sunquan"];
const BACKDROPS = ["scene", "glow", "map", "oath", "sea", "river"];

test("the map, the oath, the sea and the river are optional backdrops", () => {
  const { backdrop } = LAYOUT.options;
  assert.equal(backdrop.default, "scene");
  assert.deepEqual(backdrop.choices.map(choice => choice.value), BACKDROPS);
  assert.equal(backdrop.choices[2].label, "Map · 天下地图");
  assert.equal(backdrop.choices[3].label, "Peach garden oath · 桃园结义");
  assert.equal(backdrop.choices[4].label, "Viewing the sea · 观沧海");
  assert.equal(backdrop.choices[5].label, "Beigu Tower · 北固望江");
  assert.deepEqual(backdropFor({}, false), LAYOUT.background);
  assert.deepEqual(backdropFor({lord:"unknown", backdrop:"map"}, true),
    {image:"backgrounds/three-kingdoms/map-liubei-dark.png", fit:"cover"});
});

test("every choice has two to six values, or Herdr refuses the whole layout", () => {
  for (const [name, { kind, choices }] of Object.entries(LAYOUT.options)) {
    if (kind === "choice") assert.ok(choices.length >= 2 && choices.length <= 6, `${name}: ${choices.length}`);
  }
});

test("the lord's own backdrop is a switch that follows the lord", () => {
  assert.equal(LAYOUT.options.own_backdrop.kind, "switch");
  assert.equal(LAYOUT.options.own_backdrop.default, false);
  assert.deepEqual(backdropFor({ lord: "sunquan", backdrop: "map", own_backdrop: false }, true), backdropFor({ lord: "sunquan", backdrop: "map" }, true));
  for (const [lord, picture] of [["liubei", "oath"], ["caocao", "sea"], ["sunquan", "river"], ["unknown", "oath"], [undefined, "oath"]]) {
    for (const dark of [true, false]) {
      assert.deepEqual(backdropFor({ lord, backdrop: "map", own_backdrop: true }, dark), backdropFor({ lord, backdrop: picture }, dark), `${lord}`);
    }
  }
});

for (const [appearance, t] of Object.entries(THEMES)) {
  for (const lord of LORDS) for (const backdrop of BACKDROPS) {
    test(`${lord} / ${appearance} / ${backdrop} resolves to the right file`, () => {
      const prefix = { glow: "", oath: "oath-", sea: "sea-", river: "river-" }[backdrop] ?? `${backdrop}-${lord}-`;
      assert.deepEqual(backdropFor({lord, backdrop}, appearance === "dark"), {
        image: `backgrounds/three-kingdoms/${prefix}${appearance}.png`,
        fit: "cover",
      });
    });
  }

  test(`${appearance}: text reads on every panel`, () => {
    for (const surface of SURFACES) {
      const on = rgb(t.colors[surface]);
      for (const role of ["foreground", "muted"]) {
        const ratio = contrast(rgb(t[role] ?? t.colors[role]), on);
        assert.ok(ratio >= TEXT, `${role} on ${surface}: ${ratio.toFixed(2)}:1`);
      }
      for (const role of ["dim", "accent"]) {
        const ratio = contrast(rgb(t.colors[role]), on);
        assert.ok(ratio >= SECONDARY, `${role} on ${surface}: ${ratio.toFixed(2)}:1`);
      }
    }
  });

  for (const kind of ["", "oath-", "sea-", "river-", ...LORDS.flatMap(lord => [`scene-${lord}-`, `map-${lord}-`])]) test(`${appearance}: terminal text reads over ${kind || "glow-"}backdrop`, () => {
    const opacity = LAYOUT.terminal_opacity;
    const bg = rgb(t.background);
    const fg = rgb(t.foreground);
    const path = `backgrounds/three-kingdoms/${kind}${appearance}.png`;
    const { width, height, out } = pixels(path);
    assert.deepEqual([width, height], BACKDROP_SIZE, path);
    // Count pixels per color to avoid allocating millions of RGB arrays per scene.
    const counts = new Map();
    for (let i = 0; i < out.length; i += 3) {
      const color = out.readUIntBE(i, 3);
      counts.set(color, (counts.get(color) ?? 0) + 1);
    }
    let below = 0;
    for (const [color, count] of counts) {
      const px = [color >> 16, color >> 8 & 255, color & 255];
      const ratio = contrast(fg, bg.map((c, i) => opacity * c + (1 - opacity) * px[i]));
      if (ratio < TEXT) below += count;
    }
    assert.ok(below <= width * height * SPECKS, `${path}: ${below} low contrast pixels`);
  });
}

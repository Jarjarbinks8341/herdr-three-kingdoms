import { test } from "node:test";
import assert from "node:assert/strict";
import { readdirSync, readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { join } from "node:path";
import { CAMPS } from "../mods/sanguo-agents/casting.js";

const root = fileURLToPath(new URL("../", import.meta.url));
const read = path => readFileSync(join(root,path), "utf8");

test("the package has its own namespace", () => {
  const old = ["pil"+"grims", "jour"+"ney", "we"+"st-", "we"+"st.", "wu"+"kong",
    "tang"+"seng", "ma"+"caque", "niu"+"mowang", "ba"+"jie", "wu"+"jing",
    "bai"+"longma", "ne"+"zha", "er"+"lang"];
  function check(path) {
    for (const key of old) assert.ok(!path.toLowerCase().includes(key), path);
    if (/\.(js|json|py|sh)$/.test(path)) {
      const contents = read(path).toLowerCase();
      for (const key of old) assert.ok(!contents.includes(key), path+" contains "+key);
    }
  }
  function walk(dir) {
    for (const file of readdirSync(join(root,dir), {withFileTypes:true})) {
      const path = join(dir,file.name);
      check(path);
      if (file.isDirectory()) walk(path);
    }
  }
  for (const dir of ["mods","layouts","themes","tools","tests","backgrounds","docs"]) walk(dir);
  check("install.sh");
});

test("the layout, installer and art agree", () => {
  const layout = JSON.parse(read("layouts/three-kingdoms.json"));
  assert.deepEqual(layout.options.lord.choices.map(c=>c.value), Object.keys(CAMPS));
  assert.equal(layout.options.lord.default,"liubei");
  assert.equal(layout.background.image,"backgrounds/three-kingdoms/scene-liubei-light.png");
  for (const file of [layout.preview, layout.background.image, ...Object.values(layout.theme).map(t=>"themes/"+t+".json")])
    assert.ok(existsSync(join(root,file)),file);
  for (const mod of ["agents","spaces","status","toast"]) {
    assert.ok(read("install.sh").includes("sanguo-"+mod));
    assert.ok(JSON.stringify(layout).includes("sanguo-"+mod));
  }
  for (const emblem of ["taoyuan","hulaoguan","wolonggang","chibi","changbanpo","tongquetai","wuzhangyuan"]) {
    assert.ok(read("mods/sanguo-spaces/main.js").includes(emblem));
    assert.match(read("mods/sanguo-spaces/emblems/"+emblem+".svg"), /viewBox="0 0 16 16"/);
  }
});

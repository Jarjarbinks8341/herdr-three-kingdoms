export const CAMPS = {
  liubei: ["guanyu", "zhangfei", "zhugeliang", "zhaoyun", "machao", "weiyan", "huangzhong"],
  caocao: ["guojia", "simayi", "zhangliao", "yujin", "zhanghe", "yuejin", "xuhuang"],
  sunquan: ["zhouyu", "luxun", "lumeng", "taishici",
    "huanggai", "ganning", "chengpu", "zhoutai", "lingtong", "dingfeng"],
};
// They serve no lord and may turn up under any of them. Lü Bu only comes at night.
export const OUTSIDERS = ["menghuo", "zhurong", "lubu"];
// Resting for now: never drawn, but a label still calls them. To bring one back, move the
// name into a camp above.
export const BENCH = ["xuchu", "dianwei", "xiahoudun"];
export const HEROES = [...Object.keys(CAMPS), ...Object.values(CAMPS).flat(), ...OUTSIDERS, ...BENCH];
export const ROLE_LABEL = "sanguo.role";
export const RARE_CHANCE = 0.1;

// A random pick among the least-cast characters: everyone gets a turn before anyone repeats.
export function pickHero(pool, heroes, random = Math.random) {
  const uses = (hero) => heroes.filter((h) => h === hero).length;
  const fewest = Math.min(...pool.map(uses));
  const choices = pool.filter((hero) => uses(hero) === fewest);
  return choices[Math.floor(random() * choices.length)];
}

export function drawEdition(hero, random = Math.random) {
  return random() < RARE_CHANCE ? "rare" : null;
}

// Record the source per address so a late-returning terminal also changes camps.
// A pinned lord never occupies the automatic manager slot.
export function castPlayers(players, stored, storedRare, {
  alive = null, dark = false, random = Math.random, lord = "liubei", sources = null,
} = {}) {
  if (!Object.keys(CAMPS).includes(lord)) lord = "liubei";
  const cast = { ...stored };
  const rare = { ...storedRare };
  const origins = { ...sources };
  // A caller restoring a plain cast may lack provenance.
  if (!sources) for (const [address, hero] of Object.entries(cast)) {
    if (hero === lord) origins[address] = "manager";
    else if (CAMPS[lord].includes(hero) || OUTSIDERS.includes(hero)) origins[address] = lord;
  }
  let changed = false;
  const assign = (address, hero, source) => {
    cast[address] = hero;
    origins[address] = source;
    delete rare[address];
    const edition = drawEdition(hero, random);
    if (edition) rare[address] = { sprite: `${hero}-${edition}` };
    changed = true;
  };
  if (alive) {
    for (const book of [cast, rare, origins]) {
      for (const address of Object.keys(book)) if (!alive.has(address)) { delete book[address]; changed = true; }
    }
  }
  const free = [];
  for (const p of players) {
    if (!HEROES.includes(p.role)) free.push(p);
    else if (cast[p.address] !== p.role || origins[p.address] !== "label") assign(p.address, p.role, "label");
  }
  const leads = (p) => players.some((k) => k.parent === p.address);
  const manager = free.find(p => origins[p.address] === "manager")
    ?? free.find(p => !p.parent && leads(p))
    ?? free.find(p => !p.parent && p.claude && (!cast[p.address] || origins[p.address] === "label"));
  if (manager && (cast[manager.address] !== lord || origins[manager.address] !== "manager")) {
    for (const address of Object.keys(origins)) {
      if (origins[address] === "manager") delete origins[address];
    }
    assign(manager.address, lord, "manager");
  }
  const pool = [...CAMPS[lord], ...OUTSIDERS.filter(hero => dark || hero !== "lubu")];
  const redraw = free.filter(p => p !== manager && origins[p.address] !== lord);
  for (const p of redraw) delete cast[p.address];
  for (const p of redraw) assign(p.address, pickHero(pool, Object.values(cast), random), lord);
  return { cast, rare, origins, changed };
}

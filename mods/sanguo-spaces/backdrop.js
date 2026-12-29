// Pictures that stay the same whoever leads, and the one that belongs to each lord.
const SINGLE = ["oath", "sea", "river"];
const OWN = { liubei: "oath", caocao: "sea", sunquan: "river" };

// Resolve the current options on every render, including while a layout reloads.
export function backdropFor({ lord, backdrop, own_backdrop: own }, dark) {
  const camp = Object.hasOwn(OWN, lord ?? "") ? lord : "liubei";
  const kind = own === true ? OWN[camp] : backdrop;
  let prefix = `${kind === "map" ? "map" : "scene"}-${camp}-`;
  if (kind === "glow") prefix = "";
  if (SINGLE.includes(kind)) prefix = `${kind}-`;
  const appearance = dark ? "dark" : "light";
  return { image: `backgrounds/three-kingdoms/${prefix}${appearance}.png`, fit: "cover" };
}

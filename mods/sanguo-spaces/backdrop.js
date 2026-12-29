// Resolve the current options on every render, including while a layout reloads.
export function backdropFor({ lord, backdrop }, dark) {
  const camp = ["caocao", "sunquan"].includes(lord) ? lord : "liubei";
  const kind = backdrop === "map" ? "map" : "scene";
  // The oath is one scene whoever leads.
  const prefix = { glow: "", oath: "oath-" }[backdrop] ?? `${kind}-${camp}-`;
  const appearance = dark ? "dark" : "light";
  return { image: `backgrounds/three-kingdoms/${prefix}${appearance}.png`, fit: "cover" };
}

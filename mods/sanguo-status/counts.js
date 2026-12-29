// How many agents are in each status, helpers included. A helper without a pane isn't in
// agents(), so its status is read off terminals(), as the sidebar's tree does: an error counts
// as blocked, and done as idle because it reports to its parent.
const HELPER_STATUS = { error: "blocked", done: "idle" };

export function countStatuses(agents, terminals) {
  const counts = {};
  const add = (status) => { if (status) counts[status] = (counts[status] ?? 0) + 1; };
  const seen = new Set();
  for (const a of agents) {
    seen.add(a.address);
    add(a.status);
  }
  const children = new Map();
  for (const t of terminals) {
    if (t.state !== "live" || !t.parent) continue;
    children.set(t.parent, [...(children.get(t.parent) ?? []), t]);
  }
  // Only descendants of a listed agent: other apps' terminals are in terminals() too.
  const queue = [...seen];
  while (queue.length) {
    for (const t of children.get(queue.shift()) ?? []) {
      if (seen.has(t.address)) continue;
      seen.add(t.address);
      add(HELPER_STATUS[t.status] ?? t.status);
      queue.push(t.address);
    }
  }
  return counts;
}

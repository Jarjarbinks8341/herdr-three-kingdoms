import { test } from "node:test";
import assert from "node:assert/strict";
import { countStatuses } from "../mods/sanguo-status/counts.js";

const live = (address, parent, status) => ({ address, parent, status, state: "live" });

test("a blocked helper without a pane is counted", () => {
  const agents = [{ address: "t1", status: "working" }];
  const terminals = [live("t1", null, "working"), live("t2", "t1", "blocked"), live("t3", "t2", "working")];
  assert.deepEqual(countStatuses(agents, terminals), { working: 2, blocked: 1 });
});

test("a helper with a pane is counted once, in its pane's status", () => {
  const agents = [{ address: "t1", status: "idle" }, { address: "t2", status: "done" }];
  assert.deepEqual(countStatuses(agents, [live("t1", null, "idle"), live("t2", "t1", "idle")]), { idle: 1, done: 1 });
});

test("a helper's error is blocked and its done is idle", () => {
  const agents = [{ address: "t1", status: "working" }];
  const terminals = [live("t2", "t1", "error"), live("t3", "t1", "done")];
  assert.deepEqual(countStatuses(agents, terminals), { working: 1, blocked: 1, idle: 1 });
});

test("finished helpers, plain commands and other apps' terminals don't count", () => {
  const agents = [{ address: "t1", status: "working" }];
  const terminals = [{ ...live("t2", "t1", "blocked"), state: "finished" }, live("t3", "t1", null), live("t8", null, "blocked"), live("t9", "t8", "blocked")];
  assert.deepEqual(countStatuses(agents, terminals), { working: 1 });
});

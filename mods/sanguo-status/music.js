// Background music through macOS's afplay. Herdr's own playSound can't be stopped, so it won't do.
// Elsewhere there is no player to count on, and the music stays silent.

const FOLDER = "mods/sanguo-status/music";
// The person's own files, outside the mod so an update never touches them: liubei.mp3 for one
// lord, all.mp3 for every lord. They win over the tracks that come with the theme.
const OWN_FOLDER = "music/three-kingdoms";
const OWN_FILE = /\.(mp3|m4a|aac|wav|aiff?|flac)$/i;
// Each lord's tunes, played in turn.
export const TRACKS = {
  liubei: ["liubei", "longzhong"],
  caocao: ["caocao", "guanhai", "duange"],
  sunquan: ["sunquan"],
};
export const VOLUMES = { soft: 0.15, normal: 0.4 };
// A track lasts a minute or more. One that ends sooner than this was killed or couldn't play.
const TOO_SHORT = 5000;
const MAX_FAILURES = 3;
const EXEC_TIMEOUT = 600000;

// What should be playing for these layout options: { track, volume }, or null for silence.
export function musicFor({ music, lord }, { paused = false, platform = "macos" } = {}) {
  if (paused || platform !== "macos" || !Object.hasOwn(VOLUMES, music ?? "")) return null;
  return { track: Object.hasOwn(TRACKS, lord ?? "") ? lord : "liubei", volume: VOLUMES[music] };
}

// `names`: what's in the person's folder. Null when nothing there fits this lord.
export function ownTrack(names, track) {
  const files = names.filter((name) => OWN_FILE.test(name));
  const called = (wanted) => files.find((name) => name.replace(OWN_FILE, "").toLowerCase() === wanted);
  return called(track) ?? called("all") ?? null;
}

export class Player {
  constructor({ exec, home, now = Date.now }) {
    this.exec = exec;
    this.folder = `${home}/${FOLDER}`;
    this.ownFolder = `${home}/${OWN_FOLDER}`;
    this.now = now;
    this.key = null;
    this.turn = 0;
    this.rounds = {}; // kept over a pause, so it goes on with the next tune
  }

  // Safe to call on every render: only a change does anything.
  async want(next) {
    const key = next && `${next.track} ${next.volume}`;
    if (key === this.key) return;
    this.key = key;
    const turn = ++this.turn;
    await this.kill();
    let failures = 0;
    while (next && turn === this.turn) {
      const file = await this.fileFor(next.track);
      if (turn !== this.turn) return;
      const started = this.now();
      let problem;
      try {
        const { code, stderr } = await this.exec("afplay", ["-v", String(next.volume), file], { timeout: EXEC_TIMEOUT });
        problem = `afplay exited with ${code} ${stderr ?? ""}`.trim();
      } catch (e) {
        // Out of time on a very long file: end it, or the next round would play over it.
        problem = String(e?.message ?? e);
        await this.kill();
      }
      failures = this.now() - started < TOO_SHORT ? failures + 1 : 0;
      if (failures < MAX_FAILURES || turn !== this.turn) continue;
      console.error(`Background music stopped: ${problem}`);
      return;
    }
  }

  // Looked up before every round, so a file dropped in is picked up at the next one.
  async fileFor(track) {
    let own = null;
    try {
      const { code, stdout } = await this.exec("ls", [this.ownFolder]);
      if (code === 0) own = ownTrack(stdout.split("\n"), track);
    } catch (e) {
      console.warn(`Background music: can't list ${this.ownFolder}: ${e?.message ?? e}`);
    }
    if (own) return `${this.ownFolder}/${own}`;
    const round = this.rounds[track] ?? 0;
    this.rounds[track] = round + 1;
    return `${this.folder}/${TRACKS[track][round % TRACKS[track].length]}.m4a`;
  }

  stop() {
    this.key = null;
    this.turn++;
    return this.kill();
  }

  // By path, not by process id: it also ends a track left over from a crash or a mod reload.
  async kill() {
    const [ours, own] = [this.folder, this.ownFolder].map((path) => path.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    try {
      await this.exec("pkill", ["-f", `afplay -v [0-9.]+ (${ours}|${own})/`]);
    } catch (e) {
      console.warn(`Background music: pkill failed: ${e?.message ?? e}`);
    }
  }
}

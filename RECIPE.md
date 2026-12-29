# Building Three Kingdoms · 三国演义

The layout is a clone of Herdr main 0.1.16. Its 268px sidebar stacks workspace-chrome, sanguo-spaces, sanguo-agents and the stock footer. The work column holds tabs, transparent panes, a hidden Files/Changes stack and sanguo-status. The toast override is sanguo-toast. Day uses warm silk and vermilion, night uses ink and ember.

## Casting and language

1. The agents mod combines agents() with live helper terminals. Only children with an agent program or a reported status qualify. The local manager selection prefers a root with helpers, then a newly seen root Claude. A surviving manager keeps command.
2. casting.js records three maps by terminal address. `sanguo.cast` stores IDs, `sanguo.rare` stores edition sprite names and `sanguo.origins` records manager, label or the assigning camp. The last map distinguishes an explicitly labeled lord from the automatic manager and lets a late terminal recognize a camp change. Never prune when terminals() is empty during startup.
3. A valid `sanguo.role` overrides the draw. On a lord change, remove outgoing officers before counting uses. Each draw chooses randomly among the least-used eligible IDs. Meng Huo, Lady Zhurong and Diaochan enter every draw, Lü Bu dark draws only. The rare roll is independent at 10%.
4. words.js contains the Chinese and English names, titles, toast lines, stages and counts. The lines are original dramatizations. The [novel’s chapter index](https://zh.wikisource.org/wiki/三國演義) is useful for checking episodes. Language follows the layout override, then `sanguo.system_language` from AppleLanguages or POSIX locale, then Chinese.
5. Herdr isolates mod imports. After editing words.js refresh the three copies.

```sh
cp mods/sanguo-agents/words.js mods/sanguo-status/words.js
cp mods/sanguo-agents/words.js mods/sanguo-toast/words.js
cp mods/sanguo-agents/words.js mods/sanguo-spaces/words.js
```

Working frames swap every 800 ms and sleeping frames every 1800 ms. The two images overlap and their opacity clamps for a crisp swap. Helpers show completed work as idle. The toast mod uses the done or blocked image and substitutes the localized display name in the line. Inactive windows use terminal-notifier or osascript on macOS and notify-send on Linux. Windows has no native banner integration.

The status mod counts agents and their helpers (counts.js) and updates the Dock badge. When enabled and visible it checks Claude, Codex and Gemini usage every five minutes. Failed providers are hidden. It also plays the music: music.js loops afplay and ends it with pkill, because Herdr's playSound can't be stopped. `uv run --no-project --with numpy --with scipy python tools/music.py` composes and renders the tracks (needs ffmpeg), `tools/longzhong.py` run the same way renders The Longzhong Plan. `TRACKS` in music.js lists each lord's tunes. The agents mod uses hc read for Claude model and context details.

## Regenerate the art

Python 3 and Pillow are needed for drawing. Run from the repository root. The optional sheet path is supplied by the caller. Omit it to generate only packaged assets.

```sh
python3 tools/portraits.py /tmp/sanguo-portraits.png
python3 tools/sprites.py
python3 tools/scenes.py
python3 tools/halftone.py
python3 tools/map.py
python3 tools/sea.py
python3 tools/river.py
node --test tests/*.test.js
for mod in mods/sanguo-*; do herdr-app check "$mod"; done
```

The optional sheet uses a Chinese system font. Inspect the paired normal and rare portraits at 36px on both sidebar colors. The two 144px rows below each pair show the pixel work. Without a sheet argument the generator needs no fonts.

- `tools/portraits.py` draws 34 busts on 48×48 grids. Each has a neutral pose, two working frames, two resting frames, blocked and done. The second animation frame shifts the portrait one pixel inside a stationary frame. Gold editions keep skin tones and add a gilt edge around the state color.
- The exporter joins horizontal runs and vertically matching spans, then combines same-color rectangles into one SVG path. The 476 SVGs declare 36×36 for Herdr. The same generator writes 136 native notification PNGs at 192×192, the two galleries and the layout preview.
- Cards and helpers display 36px portraits. The collapsed rail stays at 28px. At the default 268px width the card controls share the detail row, English status sits below the name and helper tasks have their own line.
- `tools/sprites.py` holds the fixed 24px riverbank figures and writes only the seven 16×16 emblems displayed at 20px. Their IDs persist in `sanguo.emblems`. Run only the generator for the backdrop you intend to rebuild.

The third Backdrop choice, **Map · 天下地图**, shows an original map of China around 219 CE. Borders and city ownership are approximate. The longitude, latitude and camp table in `tools/map.py` places 42 cities over shaded relief. Wei is blue, Shu green and Wu red. The selected camp gets brighter walls and gates. The date seal uses a local Chinese font. Rebuilding writes six maps and the small preview below.

![Map preview](docs/map.png)

`tools/sea.py` and `tools/river.py` paint on a finer 600×350 grid, scaled 4×, and need a Chinese font for the inscriptions. Each 300×175 scene scales 8× with nearest-neighbor sampling. Keep the party low and right and important features inside the central crop. The spaces mod resolves `scene-<lord>-<appearance>.png`, `map-<lord>-<appearance>.png`, `oath-<appearance>.png`, `sea-<appearance>.png`, `river-<appearance>.png` or the shared glow in `backdrop.js`. It checks the active layout before updating it. All twenty images must keep terminal text at 4.5:1 after blending at 0.5 opacity, allowing at most 1% outliers. Panel foreground and muted text require 4.5:1, dim and accent 3:1.

## Packaging and manual checks

Ship the JSON and preview from layouts/, both theme files, backgrounds/three-kingdoms/ and all four mods. The installer backs up replacements outside the active folders. It adds an optional skillshare panel to the installed copy. On upgrades the layout must land before the mods. Allow two seconds for reload because layout.set can write back the whole in-memory layout.

In a desktop review, change Lord twice with helpers open and one pinned role. Verify the chip, automatic roster and backdrop together. Restart, toggle light and dark, select Glow and Map, verify that changing lords moves the map highlights, switch languages and check both notification states. The first frames can briefly be blank while images load. Long titles can truncate at narrow widths. The automated checks do not exercise an installed desktop or native notifications.

## Credits

Based on [Journey to the West](https://github.com/Jarjarbinks8341/herdr-journey-west) by Jarjarbinks8341 and [Middle-earth](https://github.com/joaovitorwoliveira/herdr-middle-earth) by joaovitorwoliveira. See [LICENSE](LICENSE).

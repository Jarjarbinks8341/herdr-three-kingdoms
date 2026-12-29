# Three Kingdoms for Herdr · 三国演义

English | [中文](README.zh.md)

You are the Emperor. Pick **Liu Bei**, **Cao Cao** or **Sun Quan** under **Settings → Look → Lord**. Your lead agent becomes that lord. Its helpers appear beneath it as officers of the same camp, with their task and remote machine when applicable.

![Liu Bei leading three officers, one of them awaiting the Emperor](docs/window-en.png)

![The three camps and the outsiders, in roster order](docs/cast.png)

| Lord | Officers in portrait order |
| --- | --- |
| Liu Bei · liubei | Guan Yu, Zhang Fei, Zhuge Liang, Zhao Yun, Ma Chao, Wei Yan, Huang Zhong |
| Cao Cao · caocao | Guo Jia, Sima Yi, Xu Chu, Dian Wei, Xiahou Dun, and the Five Elite Generals: Zhang Liao, Yu Jin, Zhang He, Yue Jin, Xu Huang |
| Sun Quan · sunquan | Zhou Yu, Lu Xun, Lü Meng, Taishi Ci, and six tiger officers: Huang Gai, Gan Ning, Cheng Pu, Zhou Tai, Ling Tong, Ding Feng |

The default lord is Liu Bei. A top-level agent with helpers gets first claim on command, followed by a newly seen top-level Claude Code agent. Officers draw from the least-used names. **Meng Huo**, **Lady Zhurong** and **Diaochan** serve no lord and may turn up under any of them. **Lü Bu** joins the draw in dark mode. Returning to daylight keeps him. Assignments survive restarts. Changing lords immediately recasts the automatic roles.

To keep a particular character across camp changes, label the terminal. Any camp is fair game. Use the English name in lowercase without spaces or accents, including `lumeng`, `menghuo`, `zhurong`, `diaochan` and `lubu`.

```sh
hc run --bg --label sanguo.role=zhugeliang agy
hc label t7 sanguo.role=guanyu
```

## Reading the camp

| State | Officer | Lord |
| --- | --- | --- |
| Working | Marching out → Making camp (10 min) → In battle (30 min) → Sixth expedition (60 min) | Planning |
| Idle | Resting | Observing |
| Done | Victorious | Triumphant |
| Blocked | Awaits the Emperor | Petitioning the Emperor |

Cards and helpers show 36px bust portraits. A gold arrow marks work in progress, a red exclamation asks for a decision and a green check marks victory. Resting officers lower their eyes. Working and resting portraits move gently between two frames.

Every fresh assignment has a 10% chance of a special title and a gold-framed portrait with gilded trim. Each character has original victory and appeal lines inspired by the novel. Blocked agents, helpers included, count toward the Dock badge.

![Gold editions](docs/rare.png)

**Settings → Look** also controls language (system, Chinese or English), model usage in the status bar, and the backdrop. Each lord brings three officers to the peach garden by day and the burning fleet at Red Cliffs by night. Choose Glow for a plain background.

![Peach garden](backgrounds/three-kingdoms/scene-liubei-light.png)
![Red Cliffs](backgrounds/three-kingdoms/scene-sunquan-dark.png)

Choose **Settings → Look → Backdrop → Map** for an original pixel map of China around 219 CE. Borders are approximate. Blue cities belong to Wei, green to Shu and red to Wu. Your lord’s cities shine a little brighter, and the map follows light and dark mode.

![Map with Liu Bei selected](docs/map.png)

Choose **Peach garden oath** for Liu Bei, Guan Yu and Zhang Fei at the incense table. It has a day and a night version and stays the same whoever leads.

![Peach garden oath at night](backgrounds/three-kingdoms/oath-dark.png)

Choose **Viewing the sea** for an ink landscape after Cao Cao's poem: he stands on the cliff at Jieshi, facing a red sun by day and the moon and the Milky Way by night.

![Cao Cao viewing the sea](backgrounds/three-kingdoms/sea-light.png)

Choose **Beigu Tower** for Sun Quan above the Yangtze, watching his tower ships. The inscription is from Xin Qiji's later poem about him.

![Sun Quan at Beigu Tower](backgrounds/three-kingdoms/river-light.png)

Turn on **Lord's own backdrop** and the picture follows the lord: the oath for Liu Bei, the sea for Cao Cao, Beigu Tower for Sun Quan.

**Music** (macOS) is off until you choose Soft or Normal. Each lord has original pentatonic music of about a minute and a half, looped. Liu Bei has two tunes that take turns. The first runs from the peach garden oath through Zhuge Liang's cottage to the autumn wind at Wuzhang Plains. The second, *The Longzhong Plan*, is for guzheng: Zhuge Liang dozes in his cottage on a long spring day, lays out his plan for the realm, and waits for a knock at the gate. Cao Cao has three. The first follows two of his poems: he views the sea, marches, loses at Red Cliffs and rises again, the old steed that still dreams of a thousand miles. *Viewing the Sea* is a slow air for uilleann pipes, and *Short Song* sets his drinking song for guqin, xiao, sheng and bronze bells. Sun Quan's spans three generations: Sun Ce's charge, cut short; Zhou Yu in his prime at Red Cliffs; and the old emperor going in circles. Click ♪ in the status bar to pause it.

To play your own files instead, put them in `~/.config/herdr-app/music/three-kingdoms/`: `liubei`, `caocao` or `sunquan` for one lord, `all` for every lord, as mp3, m4a, aac, wav, aiff or flac. Updates never touch that folder.

Spaces get seven emblems in order — Peach Garden, Hulao Pass, Sleeping Dragon Ridge, Red Cliffs, Changban Bridge, Bronze Sparrow Terrace and Wuzhang Plains.

## Install

Open [Herdr](https://herdr.dev) once. On macOS or Linux, with Git, Bash and Python 3:

```sh
git clone https://github.com/Jarjarbinks8341/herdr-three-kingdoms
cd herdr-three-kingdoms
./install.sh
```

The installer backs up replaced files under `~/.config/herdr-app/backups/three-kingdoms-<timestamp>/`, preserves the optional skillshare panel and switches layouts when Herdr is running and its CLI is available. Otherwise pick `three-kingdoms` with Ctrl-Shift-L. Set `HERDR_APP_HOME` for a custom home.

See [RECIPE.md](RECIPE.md) for artwork, translations, tests and platform notes.

## Credits

Adapted from [Journey to the West](https://github.com/Jarjarbinks8341/herdr-journey-west) by Jarjarbinks8341 and [Middle-earth](https://github.com/joaovitorwoliveira/herdr-middle-earth) by joaovitorwoliveira. [MIT](LICENSE).

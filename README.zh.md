# Herdr 三国演义

[English](README.md) | 中文

你是天子。在 **设置 → 外观 → 主公** 选择刘备、曹操或孙权。领队的智能体担任主公，手下的助手化身本阵营的将士。展开队伍可以看到助手的任务和远程机器名。

![曹操与麾下三将，其中一位候旨](docs/window-zh.png)

![三方阵营与群雄，按下表顺序排列](docs/cast.png)

| 主公 | 麾下将士与角色 ID |
| --- | --- |
| 刘备 liubei | 关羽 guanyu、张飞 zhangfei、诸葛亮 zhugeliang、赵云 zhaoyun、马超 machao、魏延 weiyan、黄忠 huangzhong |
| 曹操 caocao | 郭嘉 guojia、司马懿 simayi、许褚 xuchu、典韦 dianwei、夏侯惇 xiahoudun，以及五子良将：张辽 zhangliao、于禁 yujin、张郃 zhanghe、乐进 yuejin、徐晃 xuhuang |
| 孙权 sunquan | 周瑜 zhouyu、陆逊 luxun、吕蒙 lumeng、太史慈 taishici，以及六位虎臣：黄盖 huanggai、甘宁 ganning、程普 chengpu、周泰 zhoutai、凌统 lingtong、丁奉 dingfeng |

主公默认刘备。系统优先挑选带助手的顶层智能体，其次是新出现的顶层 Claude Code。将士随机分配，阵营里还有空闲角色就不会重复。**孟获 menghuo**、**祝融夫人 zhurong** 和 **貂蝉 diaochan** 不属于任何阵营，跟哪位主公都可能抽到。**吕布 lubu** 只在深色模式下参与抽选，切回浅色后仍会留任。重启保留角色，换主公会立即重新分配自动角色。

想让某位将士一直跟着你，可以跨阵营指定角色。下列命令分别在启动时和启动后指定，换主公也保留。

```sh
hc run --bg --label sanguo.role=zhugeliang agy
hc label t7 sanguo.role=guanyu
```

## 营中动态

| 状态 | 将士 | 主公 |
| --- | --- | --- |
| 工作中 | 领兵出征 → 安营扎寨（10 分钟）→ 两军鏖战（30 分钟）→ 六出祁山（60 分钟） | 运筹 |
| 空闲 | 养精蓄锐 | 观望 |
| 完成 | 得胜回营 | 功成 |
| 受阻 | 请天子圣裁 | 候旨 |

主卡片和助手行都使用 36px 半身像。右下角的金色箭头表示出征，红色感叹号表示请旨，绿色对勾表示得胜。休整时人物垂眼，出征和休整各有两帧轻微动作。

每次新分配有 10% 概率获得金框、金饰和专属称号，如武圣关公、忠武侯。每人都有取材于小说情节的原创报捷和请示台词。程序坞角标显示等候裁决的人数。

![金色稀有形象](docs/rare.png)

在**设置 → 外观**还可以设置语言（跟随系统、中文或英文）、状态栏模型用量和背景。白天桃园军旗映山，夜里赤壁火船照江。画面中每位主公身边有三名将士。喜欢简洁的话，也可以选择光点背景。

![桃园](backgrounds/three-kingdoms/scene-liubei-light.png)
![赤壁](backgrounds/three-kingdoms/scene-sunquan-dark.png)

在**设置 → 外观 → 背景**选择**天下地图**，即可查看原创像素地图。地图描绘约公元 219 年的局势，势力边界为近似示意。魏城为蓝色，蜀城为绿色，吴城为红色。所选主公的城池略亮，地图随系统外观切换昼夜。

![刘备视角的天下地图](docs/map.png)

选择**桃园结义**，可以看到刘备、关羽、张飞在桃树下设案焚香。分白天和夜晚两版，换主公时画面不变。

![夜晚的桃园结义](backgrounds/three-kingdoms/oath-dark.png)

选择**观沧海**，可以看到一幅取自曹操诗意的水墨山水：曹操立于碣石之上，白天红日出海，夜晚明月与星汉相映。

![曹操观沧海](backgrounds/three-kingdoms/sea-light.png)

选择**北固望江**，可以看到一幅青绿山水：孙权立于北固楼前，望着江上的东吴楼船。题字取自南宋辛弃疾怀孙权的词。

![孙权北固望江](backgrounds/three-kingdoms/river-light.png)

打开**主公专属背景**开关，画面会随主公切换：刘备是桃园结义，曹操是观沧海，孙权是北固望江。

**背景音乐**（仅限 macOS）默认关闭，可选**轻柔**或**适中**。每位主公都有原创五声音阶小曲，每首一分半左右，循环播放。刘备有两首，轮流播放：第一首分三段，桃园结义、隆中草庐、秋风五丈原；第二首《隆中对》以古筝为主，写诸葛亮草堂春睡的悠闲、胸怀天下的对策，和静候叩门的等待。曹操有三首，轮流播放：第一首取意《观沧海》和《龟虽寿》，观海、出征、兵败赤壁，再从头来过，老骥伏枥，志在千里；第二首《观沧海》是风笛慢板；第三首《短歌行》用古琴、洞箫、笙和编钟，写对酒当歌。孙权那首写江东三代：小霸王孙策的果决，周瑜赤壁的意气风发，晚年孙权的守残与折腾。点状态栏的 ♪ 可以暂停。

想听自己的音乐，把文件放进 `~/.config/herdr-app/music/three-kingdoms/`：`liubei`、`caocao`、`sunquan` 对应各位主公，`all` 对所有主公生效，支持 mp3、m4a、aac、wav、aiff 和 flac。更新主题不会动这个文件夹。

空间徽章依次为桃园、虎牢关、卧龙岗、赤壁、长坂坡、铜雀台、五丈原。

## 安装

先打开一次 [Herdr](https://herdr.dev)。在装有 Git、Bash 和 Python 3 的 macOS 或 Linux 上执行：

```sh
git clone https://github.com/Jarjarbinks8341/herdr-three-kingdoms
cd herdr-three-kingdoms
./install.sh
```

被替换的文件会备份到 `~/.config/herdr-app/backups/three-kingdoms-<时间戳>/`，已有的 skillshare 面板会保留。可用 `HERDR_APP_HOME` 指定其他配置目录。

Herdr 正在运行且命令行工具可用时会自动切换布局。也可以按 Ctrl-Shift-L 选择 `three-kingdoms`。绘图、翻译、测试与平台说明见 [RECIPE.md](RECIPE.md)。

## 致谢

改编自 Jarjarbinks8341 的 [Journey to the West](https://github.com/Jarjarbinks8341/herdr-journey-west) 和 joaovitorwoliveira 的 [Middle-earth](https://github.com/joaovitorwoliveira/herdr-middle-earth)。采用 [MIT 许可](LICENSE)。

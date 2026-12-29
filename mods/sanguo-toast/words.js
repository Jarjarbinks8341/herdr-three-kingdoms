// Every word this layout shows, in Chinese and English. A mod can't import another's
// files, so sanguo-toast, sanguo-status and sanguo-spaces hold copies: edit this one, then copy it over them.

// The layout option: "auto", "zh" or "en".
export const LANGUAGE_OPTION = "language";
// Shared key: "zh" or "en", as the sanguo-agents mod read it off the system.
export const SYSTEM_LANGUAGE_KEY = "sanguo.system_language";

const zh = {
  names: {
    "liubei": "刘备",
    "guanyu": "关羽",
    "zhangfei": "张飞",
    "zhugeliang": "诸葛亮",
    "zhaoyun": "赵云",
    "machao": "马超",
    "weiyan": "魏延",
    "huangzhong": "黄忠",
    "caocao": "曹操",
    "guojia": "郭嘉",
    "xuchu": "许褚",
    "dianwei": "典韦",
    "zhangliao": "张辽",
    "yujin": "于禁",
    "zhanghe": "张郃",
    "yuejin": "乐进",
    "xuhuang": "徐晃",
    "xiahoudun": "夏侯惇",
    "simayi": "司马懿",
    "sunquan": "孙权",
    "zhouyu": "周瑜",
    "luxun": "陆逊",
    "lumeng": "吕蒙",
    "ganning": "甘宁",
    "taishici": "太史慈",
    "huanggai": "黄盖",
    "chengpu": "程普",
    "zhoutai": "周泰",
    "lingtong": "凌统",
    "dingfeng": "丁奉",
    "menghuo": "孟获",
    "zhurong": "祝融夫人",
    "diaochan": "貂蝉",
    "lubu": "吕布"
  },
  editions: { rare: {
    "liubei": "汉昭烈帝",
    "guanyu": "武圣关公",
    "zhangfei": "燕人翼德",
    "zhugeliang": "忠武侯",
    "zhaoyun": "常胜将军",
    "machao": "锦马超",
    "weiyan": "汉中太守",
    "huangzhong": "老当益壮",
    "caocao": "魏武帝",
    "guojia": "郭奉孝",
    "xuchu": "虎痴",
    "dianwei": "古之恶来",
    "zhangliao": "威震逍遥津",
    "yujin": "毅重将军",
    "zhanghe": "巧变良将",
    "yuejin": "先登骁将",
    "xuhuang": "长驱直入",
    "xiahoudun": "独目将军",
    "simayi": "晋宣帝",
    "sunquan": "吴大帝",
    "zhouyu": "美周郎",
    "luxun": "白面书生",
    "lumeng": "白衣渡江",
    "ganning": "锦帆贼",
    "taishici": "神亭猛将",
    "huanggai": "苦肉老将",
    "chengpu": "江东元老",
    "zhoutai": "以身护主",
    "lingtong": "国士之风",
    "dingfeng": "雪中短兵",
    "menghuo": "南蛮王",
    "zhurong": "火神后裔",
    "diaochan": "闭月",
    "lubu": "飞将军"
  } },
  master: "主公",
  // The status word on a line of its own, for names too long to share theirs.
  moodBelow: false,
  mood: { working: "领兵出征", idle: "养精蓄锐", done: "得胜回营", blocked: "请天子圣裁" },
  masterMood: { working: "运筹", idle: "观望", done: "功成", blocked: "候旨" },
  // After 10, 30 and 60 minutes of work.
  road: ["安营扎寨", "两军鏖战", "六出祁山"],
  agents: "三军将士",
  noAgents: "尚无人出征。agent 报告状态后会出现在这里。",
  section: { blocked: "候旨", done: "已完成", working: "进行中", idle: "空闲" },
  sort: "排序",
  sortBy: (label) => `排序：${label}`,
  sorts: { priority: "按轻重缓急", grouped: "按空间分组" },
  pinned: "置顶", pin: "置顶", unpin: "取消置顶",
  count: {
    blocked: (n) => `${n} 位候旨`, done: (n) => `${n} 位已回营`,
    working: (n) => `${n} 位在出征`, idle: (n) => `${n} 位在休整`,
  },
  nobody: "营中无人",
  // Everything around the officers: spaces, machines, the status bar and login notices.
  ui: {
    spaces: "空间", thisComputer: "本机", commands: "命令", loading: "加载中…",
    copy: "复制", copied: "已复制",
    needsLogin: "需要登录，请运行",
    machineNeedsLogin: (machine) => `${machine} 需要登录，请运行`,
    loginTip: (machine, command) => `${machine} 需要登录：运行 ${command}。点击可复制。`,
    machineState: { connected: "已连接", connecting: "连接中", asleep: "休眠", unreachable: "无法连接", needs_login: "需要登录" },
    stopsOnLogout: "断开连接后 agent 会停止。点击查看解决办法。",
    rebuilt: "已重建 ·", rebuiltTip: "这台机器已重建或更换。点击连接新机器。",
    connect: "连接", connecting: "连接中…", connectFailed: "无法连接。",
    newSpaceOn: (machine) => `在${machine ?? "本机"}新建空间`, newSpaceThere: "在此新建空间",
    musicPause: "暂停音乐", musicPlay: "播放音乐",
    usageWeek: "每周",
    usage: (period, percent, resets) => `${period} 已用 ${percent}%${resets ? `，${resets} 重置` : ""}`,
  },
  // {name} is the display name, so an edition reuses its hero's lines.
  lines: {
    "liubei": {
      "done": "{name}：三顾茅庐，终于请得卧龙！",
      "blocked": "{name}：携民渡江，往何处去？"
    },
    "guanyu": {
      "done": "{name}：酒尚温，华雄已斩。",
      "blocked": "{name}：华容道上，可放曹操？"
    },
    "zhangfei": {
      "done": "{name}：俺一声吼，曹军退啦！",
      "blocked": "{name}：长坂桥拆不拆？"
    },
    "zhugeliang": {
      "done": "{name}：十万支箭，已如数借齐。",
      "blocked": "{name}：城门大开，可容亮抚琴？"
    },
    "zhaoyun": {
      "done": "{name}：少主安然，云来复命！",
      "blocked": "{name}：少主失散，容云杀回去？"
    },
    "machao": {
      "done": "{name}：曹贼割须弃袍而逃！",
      "blocked": "{name}：许褚卸了甲，再战几合？"
    },
    "weiyan": {
      "done": "{name}：汉中门户，延守住了！",
      "blocked": "{name}：愿出子午谷，陛下准否？"
    },
    "huangzhong": {
      "done": "{name}：定军山上，夏侯渊已伏诛！",
      "blocked": "{name}：关将军有恩，只射盔缨可好？"
    },
    "caocao": {
      "done": "{name}：乌巢粮尽，袁军已溃。",
      "blocked": "{name}：青梅煮酒，谁堪称英雄？"
    },
    "guojia": {
      "done": "{name}：辽东之局，已在锦囊中。",
      "blocked": "{name}：兵贵神速，可轻骑北上？"
    },
    "xuchu": {
      "done": "{name}：虎痴挡住马超了！",
      "blocked": "{name}：这身甲碍事，脱了再打？"
    },
    "dianwei": {
      "done": "{name}：寨门守住，主公脱险了！",
      "blocked": "{name}：双戟不见了，徒手迎敌可好？"
    },
    "zhangliao": {
      "done": "{name}：逍遥津上，吴军已退！",
      "blocked": "{name}：合肥兵少，可开门突击？"
    },
    "yujin": {
      "done": "{name}：营寨先立，追兵已破！",
      "blocked": "{name}：秋雨连旬，可要移营高处？"
    },
    "zhanghe": {
      "done": "{name}：街亭已破，马谡弃山而走！",
      "blocked": "{name}：木门道窄，恐有伏兵，还追么？"
    },
    "yuejin": {
      "done": "{name}：城头先登，大旗已插上！",
      "blocked": "{name}：云梯已架好，可许我先登？"
    },
    "xuhuang": {
      "done": "{name}：长驱直入，樊城之围已解！",
      "blocked": "{name}：云长是我故交，此战打不打？"
    },
    "xiahoudun": {
      "done": "{name}：一目足矣，曹性已斩！",
      "blocked": "{name}：左目中箭，还追不追？"
    },
    "simayi": {
      "done": "{name}：五丈原前，蜀军已退。",
      "blocked": "{name}：城头琴声有诈，可要退兵？"
    },
    "sunquan": {
      "done": "{name}：案角已斩，江东决战！",
      "blocked": "{name}：满座言降，可召公瑾来议？"
    },
    "zhouyu": {
      "done": "{name}：东风已至，曹船尽燃！",
      "blocked": "{name}：万事俱备，何时起东风？"
    },
    "luxun": {
      "done": "{name}：夷陵连营，一火尽破。",
      "blocked": "{name}：蜀营依林，可纵火了么？"
    },
    "lumeng": {
      "done": "{name}：白衣渡江，荆州已取！",
      "blocked": "{name}：商船已备，可换白衣？"
    },
    "ganning": {
      "done": "{name}：百骑劫营，一个没少！",
      "blocked": "{name}：夜袭魏营，借我百骑如何？"
    },
    "taishici": {
      "done": "{name}：北海重围已破，援兵请到了！",
      "blocked": "{name}：神亭岭上，可与孙策再斗？"
    },
    "huanggai": {
      "done": "{name}：火船已撞入曹营！",
      "blocked": "{name}：苦肉计要紧，这顿打挨不挨？"
    },
    "chengpu": {
      "done": "{name}：老将出马，敌锋已挫！",
      "blocked": "{name}：公瑾年少，老夫真要听他的？"
    },
    "zhoutai": {
      "done": "{name}：主公已脱险，这点伤不算什么！",
      "blocked": "{name}：身上十二处伤，再添一处可好？"
    },
    "lingtong": {
      "done": "{name}：断后已毕，主公过桥了！",
      "blocked": "{name}：甘宁就在眼前，先报仇还是先破敌？"
    },
    "dingfeng": {
      "done": "{name}：雪中奋短兵，魏营已破！",
      "blocked": "{name}：天寒地冻，可许卸甲持短刀？"
    },
    "menghuo": {
      "done": "{name}：这一仗我赢了，不用再擒！",
      "blocked": "{name}：我还不服！再放我一回如何？"
    },
    "zhurong": {
      "done": "{name}：飞刀出手，连擒二将！",
      "blocked": "{name}：夫君又被擒了，换我出战？"
    },
    "diaochan": {
      "done": "{name}：一曲舞罢，连环计成！",
      "blocked": "{name}：凤仪亭外有人来了，还等不等？"
    },
    "lubu": {
      "done": "{name}：辕门一箭，正中戟枝！",
      "blocked": "{name}：赤兔已备，今日替谁出战？"
    }
  },
};

const en = {
  names: {
    "liubei": "Liu Bei",
    "guanyu": "Guan Yu",
    "zhangfei": "Zhang Fei",
    "zhugeliang": "Zhuge Liang",
    "zhaoyun": "Zhao Yun",
    "machao": "Ma Chao",
    "weiyan": "Wei Yan",
    "huangzhong": "Huang Zhong",
    "caocao": "Cao Cao",
    "guojia": "Guo Jia",
    "xuchu": "Xu Chu",
    "dianwei": "Dian Wei",
    "zhangliao": "Zhang Liao",
    "yujin": "Yu Jin",
    "zhanghe": "Zhang He",
    "yuejin": "Yue Jin",
    "xuhuang": "Xu Huang",
    "xiahoudun": "Xiahou Dun",
    "simayi": "Sima Yi",
    "sunquan": "Sun Quan",
    "zhouyu": "Zhou Yu",
    "luxun": "Lu Xun",
    "lumeng": "Lü Meng",
    "ganning": "Gan Ning",
    "taishici": "Taishi Ci",
    "huanggai": "Huang Gai",
    "chengpu": "Cheng Pu",
    "zhoutai": "Zhou Tai",
    "lingtong": "Ling Tong",
    "dingfeng": "Ding Feng",
    "menghuo": "Meng Huo",
    "zhurong": "Lady Zhurong",
    "diaochan": "Diaochan",
    "lubu": "Lü Bu"
  },
  editions: { rare: {
    "liubei": "Emperor Zhaolie",
    "guanyu": "Saint of War",
    "zhangfei": "Thunder of Yan",
    "zhugeliang": "Marquis Zhongwu",
    "zhaoyun": "Ever Victorious",
    "machao": "Ma the Splendid",
    "weiyan": "Warden of Hanzhong",
    "huangzhong": "Veteran Archer",
    "caocao": "Emperor Wu of Wei",
    "guojia": "Fengxiao",
    "xuchu": "Tiger Fool",
    "dianwei": "E Lai Reborn",
    "zhangliao": "Scourge of Xiaoyao Ford",
    "yujin": "The Unbending",
    "zhanghe": "Master of Change",
    "yuejin": "First over the Wall",
    "xuhuang": "Breaker of Sieges",
    "xiahoudun": "One-Eyed General",
    "simayi": "Emperor Xuan of Jin",
    "sunquan": "Emperor Da of Wu",
    "zhouyu": "Young Lord Zhou",
    "luxun": "Scholar Commander",
    "lumeng": "White-Clad Commander",
    "ganning": "Brocade Pirate",
    "taishici": "Hero of Shenting",
    "huanggai": "Scarred Veteran",
    "chengpu": "Elder of the East",
    "zhoutai": "Shield of Sun Quan",
    "lingtong": "Gallant of Wu",
    "dingfeng": "Blades in the Snow",
    "menghuo": "King of the South",
    "zhurong": "Heir of the Fire God",
    "diaochan": "Moon in Hiding",
    "lubu": "Flying General"
  } },
  master: "Lord",
  moodBelow: true,
  mood: { working: "Marching out", idle: "Resting", done: "Victorious", blocked: "Awaits the Emperor" },
  masterMood: { working: "Planning", idle: "Observing", done: "Triumphant", blocked: "Petitioning the Emperor" },
  road: ["Making camp", "In battle", "Sixth expedition"],
  agents: "Officers",
  noAgents: "The camp is empty. Agents show up here when they report their status.",
  section: { blocked: "Needs you", done: "Done", working: "Working", idle: "Idle" },
  sort: "Sort agents",
  sortBy: (label) => `Sort agents: ${label}`,
  sorts: { priority: "Priority", grouped: "Grouped by space" },
  pinned: "Pinned", pin: "Pin to the top", unpin: "Unpin",
  count: {
    blocked: (n) => `${n} awaiting the Emperor`, done: (n) => `${n} victorious`,
    working: (n) => `${n} on campaign`, idle: (n) => `${n} resting`,
  },
  nobody: "Camp is quiet",
  ui: {
    spaces: "Spaces", thisComputer: "This computer", commands: "commands", loading: "Loading…",
    copy: "Copy", copied: "Copied",
    needsLogin: "needs a login: run",
    machineNeedsLogin: (machine) => `${machine} needs a login: run`,
    loginTip: (machine, command) => `${machine} needs a login: run ${command}. Click for Copy.`,
    machineState: { connected: "connected", connecting: "connecting", asleep: "asleep", unreachable: "unreachable", needs_login: "needs login" },
    stopsOnLogout: "Agents stop when you disconnect. Click for the fix.",
    rebuilt: "rebuilt ·", rebuiltTip: "This machine was rebuilt or replaced. Click to connect to the new one.",
    connect: "Connect", connecting: "Connecting…", connectFailed: "Couldn't connect.",
    newSpaceOn: (machine) => `New space on ${machine ?? "this computer"}`, newSpaceThere: "New space there",
    musicPause: "Pause the music", musicPlay: "Play the music",
    usageWeek: "week",
    usage: (period, percent, resets) => `${period} ${percent}% used${resets ? `, resets ${resets}` : ""}`,
  },
  lines: {
    "liubei": {
      "done": "{name}: Three visits and the Sleeping Dragon joins us!",
      "blocked": "{name}: Where shall I lead the refugees?"
    },
    "guanyu": {
      "done": "{name}: Hua Xiong has fallen. The wine is still warm.",
      "blocked": "{name}: May I spare Cao Cao at Huarong?"
    },
    "zhangfei": {
      "done": "{name}: One roar and Cao’s men fled!",
      "blocked": "{name}: Shall I tear down the bridge at Changban?"
    },
    "zhugeliang": {
      "done": "{name}: All hundred thousand arrows borrowed.",
      "blocked": "{name}: May I play my zither above the open gates?"
    },
    "zhaoyun": {
      "done": "{name}: The young lord is safe in my arms!",
      "blocked": "{name}: May I ride back to find the child?"
    },
    "machao": {
      "done": "{name}: Cao fled without cloak or beard!",
      "blocked": "{name}: Xu Chu has shed his armor. Another round?"
    },
    "weiyan": {
      "done": "{name}: The gates of Hanzhong hold!",
      "blocked": "{name}: May I strike through Ziwu Valley?"
    },
    "huangzhong": {
      "done": "{name}: Xiahou Yuan fell at Dingjun!",
      "blocked": "{name}: Guan spared me. May I aim for his helmet tassel?"
    },
    "caocao": {
      "done": "{name}: Wuchao burns and Yuan’s ranks have broken.",
      "blocked": "{name}: Over plum wine, whom would you call a hero?"
    },
    "guojia": {
      "done": "{name}: My plan for Liaodong is sealed.",
      "blocked": "{name}: Speed wins wars. Shall we ride north unencumbered?"
    },
    "xuchu": {
      "done": "{name}: I held Ma Chao at bay!",
      "blocked": "{name}: This armor slows me down. Off with it?"
    },
    "dianwei": {
      "done": "{name}: I held the gate. My lord escaped!",
      "blocked": "{name}: My halberds are gone. Fight barehanded?"
    },
    "zhangliao": {
      "done": "{name}: Wu has retreated from Xiaoyao Ford!",
      "blocked": "{name}: Hefei has few defenders. Shall we sally?"
    },
    "yujin": {
      "done": "{name}: Camp first, then the pursuers. Both done!",
      "blocked": "{name}: The autumn rain won’t stop. Move camp uphill?"
    },
    "zhanghe": {
      "done": "{name}: Jieting is ours. Ma Su fled the hill!",
      "blocked": "{name}: Mumen Trail is narrow. Risk an ambush?"
    },
    "yuejin": {
      "done": "{name}: First over the wall. Our banner is up!",
      "blocked": "{name}: The ladders are ready. May I go first?"
    },
    "xuhuang": {
      "done": "{name}: Straight through! The siege of Fancheng is broken!",
      "blocked": "{name}: Guan Yu is an old friend. Do I fight him?"
    },
    "xiahoudun": {
      "done": "{name}: One eye was enough to slay Cao Xing!",
      "blocked": "{name}: An arrow in my left eye. Shall I pursue?"
    },
    "simayi": {
      "done": "{name}: Shu has withdrawn from Wuzhang Plains.",
      "blocked": "{name}: That zither sounds like a trap. Withdraw?"
    },
    "sunquan": {
      "done": "{name}: My sword split the desk. Wu will fight!",
      "blocked": "{name}: They urge surrender. Shall I summon Zhou Yu?"
    },
    "zhouyu": {
      "done": "{name}: The east wind came. Cao’s fleet is ablaze!",
      "blocked": "{name}: All is ready. When will the east wind rise?"
    },
    "luxun": {
      "done": "{name}: One fire broke the camps at Yiling.",
      "blocked": "{name}: Shu camps among trees. Light the fires?"
    },
    "lumeng": {
      "done": "{name}: We crossed in white and took Jingzhou!",
      "blocked": "{name}: Merchant boats await. Change into white?"
    },
    "ganning": {
      "done": "{name}: All hundred riders back from the raid!",
      "blocked": "{name}: Lend me a hundred horsemen for a night raid?"
    },
    "taishici": {
      "done": "{name}: I broke through the siege and found aid for Beihai!",
      "blocked": "{name}: May I duel Sun Ce again at Shenting?"
    },
    "huanggai": {
      "done": "{name}: My fireships struck Cao’s fleet!",
      "blocked": "{name}: Shall I take the beating to sell our ruse?"
    },
    "chengpu": {
      "done": "{name}: The old general rode out. Their vanguard broke!",
      "blocked": "{name}: Zhou Yu is so young. Must I take his orders?"
    },
    "zhoutai": {
      "done": "{name}: My lord is safe. These cuts are nothing!",
      "blocked": "{name}: Twelve wounds already. Shall I take one more?"
    },
    "lingtong": {
      "done": "{name}: I held the rear. My lord is over the bridge!",
      "blocked": "{name}: Gan Ning is right there. Revenge first, or the enemy?"
    },
    "dingfeng": {
      "done": "{name}: Short blades in the snow. Wei’s camp has fallen!",
      "blocked": "{name}: It is freezing. May we drop armor and fight light?"
    },
    "menghuo": {
      "done": "{name}: I won this one. No need to catch me again!",
      "blocked": "{name}: I still won’t yield! Let me go once more?"
    },
    "zhurong": {
      "done": "{name}: My knives flew. Two generals taken!",
      "blocked": "{name}: They caught my husband again. Shall I ride out?"
    },
    "diaochan": {
      "done": "{name}: The dance is over, and the chain has closed!",
      "blocked": "{name}: Someone is coming to Fengyi Pavilion. Do I wait?"
    },
    "lubu": {
      "done": "{name}: My arrow struck the halberd at the gate!",
      "blocked": "{name}: Red Hare is saddled. Whose side today?"
    }
  },
};

export const WORDS = { zh, en };

// The person's choice, else the system's language, else Chinese.
export const wordsFor = (choice, system) => WORDS[choice] ?? WORDS[system] ?? zh;

// `defaults read -g AppleLanguages` or a POSIX locale to "zh", "en", or null when it says nothing.
// Only the first language counts; any that isn't Chinese reads English.
export function parseLanguage(text) {
  const first = /[A-Za-z]+/.exec(text ?? "")?.[0].toLowerCase();
  if (!first) return null;
  return first === "zh" ? "zh" : "en";
}

// `edition` is { sprite: "guanyu-rare" }, or nothing.
export function displayName(words, hero, edition) {
  const kind = edition?.sprite?.split("-")[1];
  return words.editions[kind]?.[hero] ?? words.names[hero] ?? hero ?? "";
}

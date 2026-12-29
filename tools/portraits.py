"""Render the sidebar, notifications and gallery from 48-pixel officer portraits."""
from pathlib import Path
import sys
from collections import defaultdict

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GROUPS = {
    "蜀": "liubei guanyu zhangfei zhugeliang zhaoyun machao weiyan huangzhong",
    "魏": "caocao guojia xuchu dianwei zhangliao xiahoudun simayi",
    "吴": "sunquan zhouyu luxun lumeng ganning taishici huanggai",
    "无双": "lubu",
}
NAMES = dict(zip(" ".join(GROUPS.values()).split(),
    "刘备 关羽 张飞 诸葛亮 赵云 马超 魏延 黄忠 曹操 郭嘉 许褚 典韦 张辽 夏侯惇 司马懿 孙权 周瑜 陆逊 吕蒙 甘宁 太史慈 黄盖 吕布".split()))

# Ink, hair, hair light, deep skin to highlight, lip, robe shadow to light, trim, gold.
KEYS = "ihHdsmlrabcetg"
PALETTES = {
    "liubei": "141416 35282a 624638 864832 bc7551 e9ab78 ffda9f a6352e 373e29 6d752e ada345 e6bf55 b67c36 ffdd7c",
    "guanyu": "090e12 242b32 475055 652119 983728 d35731 ff9959 752020 0b2925 146445 35915c 62a46c b4803a f4c666",
    "caocao": "0b0c14 313448 65667b 743f32 ac6448 d99363 f5ba81 90392d 17213a 263d61 46618a 7793aa a6723d eac074",
}


class Portrait:
    def __init__(self, name):
        self.colors = dict(zip(KEYS, ("#"+v for v in PALETTES[name].split())))
        self.image = Image.new("RGB", (48,48), "#242328")
        self.draw = ImageDraw.Draw(self.image)

    def p(self, key, *points):
        self.draw.polygon(points, self.colors.get(key,key))

    def l(self, key, *points, width=1):
        self.draw.line(points, self.colors.get(key,key), width=width)

    def frame(self, state):
        color = {"working":"#efaf45", "blocked":"#ff6553", "done":"#63dca4"}.get(state,"#897052")
        self.draw.rectangle((0,0,47,47), outline=color, width=3 if state else 1)
        if state:
            self.draw.rectangle((31,31,47,47), fill=color)
            if state == "working":
                self.p("i",35,34,40,34,45,39,40,44,35,44,40,39)
            elif state == "blocked":
                self.draw.rectangle((38,33,41,39),fill=self.colors["i"])
                self.draw.rectangle((38,42,41,45),fill=self.colors["i"])
            else:
                self.l("i",34,39,38,43,45,34,width=4)
        return self.image


def liubei(q):
    p,l = q.p,q.l
    # Silk lapels around an upright neck.
    p("a",0,47,3,40,15,34,17,28,31,28,34,35,44,39,48,46,48,48)
    p("d",16,28,31,28,30,36,24,42,16,36)
    p("s",16,29,24,36,26,41,16,36)
    p("c",0,43,12,36,19,47,0,47)
    p("e",0,44,11,37,3,45)
    p("b",33,36,45,41,47,47,28,47)
    p("c",34,37,43,40,32,42)
    p("e",12,36,15,32,26,43,22,47)
    p("a",15,34,24,40,23,43)
    p("t",20,47,32,33,36,36,27,47)
    l("g",22,47,33,34,width=2)
    # High court crown, jade inlay, temple hair.
    p("i",11,22,10,14,14,9,22,7,32,9,36,15,34,26,30,29,14,27)
    p("H",11,16,14,10,20,10,13,15)
    p("t",16,10,17,3,30,3,32,10)
    p("g",18,4,25,4,24,9,18,9)
    p("i",20,5,27,5,27,9,20,9)
    p("b",22,5,25,5,25,8,22,8)
    l("g",12,3,34,3,width=2)
    l("t",12,10,34,10,width=2)
    l("g",14,9,28,9)
    for x in (9,32):
        p("s",x,19,x+4,20,x+4,31,x+2,34,x,30)
        l("l",x,20,x,26,x+2,32)
        l("d",x+2,22,x+2,28)
    p("d",13,14,20,11,30,12,33,17,32,28,28,34,24,36,18,34,14,29)
    p("s",14,14,21,12,29,13,31,18,30,28,26,34,21,34,15,29)
    p("m",15,14,21,12,28,13,28,19,24,22,29,23,28,28,25,32,20,31,15,26)
    p("l",16,15,21,13,26,14,24,17,16,17)
    p("l",15,22,20,23,17,26)
    p("s",22,20,25,19,25,24,27,26,23,27)
    l("l",22,21,22,25,24,25)
    l("d",21,26,24,27,26,26)
    l("h",14,18,17,17,21,18)
    l("h",25,18,28,17,31,18)
    for x in (15,25):
        l("l",x,21,x+4,21)
        l("h",x-1,21,x+1,20,x+4,20,x+5,21)
        l("i",x+2,20,x+2,21,width=2)
    p("h",16,30,20,27,23,27,21,28)
    p("h",24,27,27,27,30,30,26,29)
    l("r",19,28,21,29,25,29,27,28)
    l("r",22,30,24,30)
    l("l",22,31,25,31)
    p("h",18,32,23,33,28,32,26,37,23,39,20,36)
    l("H",21,34,23,37)
    l("s",19,25,17,27)
    l("d",19,28,21,29,25,29,27,28)


def guanyu(q, state):
    p,l = q.p,q.l
    # Turned to the left, head held high.
    p("a",0,42,14,33,27,29,36,29,48,40,48,48,0,48)
    p("b",1,42,11,35,14,47,0,47)
    p("c",0,43,11,36,4,44)
    p("b",25,47,36,31,47,38,48,48)
    p("c",32,44,37,33,46,38,37,39)
    l("e",33,37,39,33,45,38)
    p("t",24,47,34,29,37,31,28,47)
    l("g",26,46,35,31)
    p("i",10,13,30,8,37,14,35,30,29,38,20,48,9,47,13,35,9,28)
    p("d",10,14,26,10,32,15,30,24,25,29,17,32,10,25)
    p("s",10,15,23,11,29,14,27,23,21,28,13,27,10,23)
    p("m",11,15,21,12,27,14,23,17,17,19,17,23,12,22)
    p("m",18,20,26,19,23,24,18,23)
    p("l",19,20,24,20,20,22)
    p("s",30,19,34,17,34,22,31,25,30,24)
    l("m",32,19,33,19,32,22)
    # Folded cap and trailing cloth
    p("a",8,14,10,8,18,3,29,2,37,6,39,14,36,19,29,13,18,14)
    p("b",9,12,13,6,20,3,29,3,36,7,32,10)
    p("c",12,10,17,5,26,4,22,7)
    p("c",8,12,25,9,34,11,29,14,22,12,9,15)
    l("e",9,12,24,10,30,11)
    p("b",35,12,40,14,39,20,43,31,37,28,34,22)
    l("c",38,15,37,22,40,28)
    p("t",16,11,18,9,20,11,18,13)
    # Expression changes at the inner ends of the brows and lower lids.
    tilt = {"working":2,"blocked":-2,"done":0}.get(state,1)
    p("i",9,14,12,14,15,14+tilt,14,16+tilt,10,16)
    p("i",17,15+tilt,24,13,29,13,25,15,18,16+tilt)
    for x,w in [(10,4),(18,8)]:
        y = 20
        l("m",x,y-2,x+w-2,y-3,width=2)
        l("l",x,y,x+w-2,y-1)
        if state in ("working","blocked"):
            p("l",x,y,x+w-1,y-2,x+w-2,y+1)
            l("i",x+1,y-1,x+1,y+1,width=2)
        l("i",x,y,x+w-1,y-2)
        l("i",x+1,y,x+2,y)
        if state=="done":
            l("i",x,y,x+2,y-1,x+w-1,y)
    p("m",15,18,17,20,18,24,13,24)
    l("l",15,20,13,23,15,23)
    l("d",13,24,16,25,18,24)
    p("i",10,25,15,25,20,26,28,22,32,25,27,38,16,47,6,47,11,38)
    p("h",11,28,16,31,24,28,19,40,10,47,13,38)
    p("h",23,36,30,27,27,36,20,44)
    l("H",14,32,14,38,11,44)
    l("H",22,30,20,36,17,40)
    p("h",10,27,14,25,18,26,24,25,20,28,15,27)
    l("m",13,28,17,28,20,26 if state=="done" else 28)
    if state=="done":
        l("l",12,27,15,29,20,27)
        l("i",17,20,21,18,25,18,width=2)
    elif state=="working":
        l("l",18,20,24,19,width=2)
        l("i",20,19,20,21,width=2)
        l("i",18,19,25,17)
        l("d",12,28,19,28)
    if state=="blocked":
        p("r",12,30,15,27,18,27,20,30)
        l("l",13,29,16,28,19,30)
        l("l",18,20,24,19,width=3)
        l("i",21,18,21,21,width=2)
        l("i",18,18,22,17,26,18)


def caocao(q):
    p,l = q.p,q.l
    # Right-facing wedge, high cheekbones and a sloping black gauze hat.
    p("a",0,48,0,41,11,34,17,30,34,33,47,42,48,48)
    p("b",0,47,0,41,13,34,20,47)
    p("c",0,43,10,36,15,37,6,41)
    p("b",35,36,47,43,47,47,34,47)
    p("t",11,35,14,31,29,45,28,47,22,47)
    p("e",13,34,15,33,26,44)
    p("c",31,47,37,36,39,38,34,47)
    p("i",10,14,19,8,34,9,38,17,36,27,32,33,34,44,24,39,15,32,10,24)
    p("h",11,18,15,16,15,28,12,25)
    p("d",16,15,32,11,36,16,35,20,38,25,35,26,34,31,29,35,21,30,17,26)
    p("s",19,16,32,13,35,17,33,20,35,27,32,31,27,30,20,25)
    p("m",22,16,32,14,33,18,29,21,31,25,25,28,21,25)
    p("l",25,16,31,15,32,17,28,18)
    l("s",24,16,28,16)
    p("l",22,23,28,23,25,25)
    p("s",14,20,17,21,18,27,15,27,13,23)
    l("m",14,21,16,22,16,25)
    # Cap wings
    p("i",2,11,13,13,14,9,13,4,30,2,34,10,45,7,44,11,34,14,12,18,3,15)
    p("h",15,5,29,3,31,8,15,10)
    l("H",16,6,24,5)
    p("h",11,12,34,9,36,12,11,16)
    l("t",13,16,34,12)
    p("g",26,10,29,10,29,13,26,13)
    l("H",3,12,10,14,width=2)
    l("H",37,11,44,9,width=2)
    p("i",18,18,23,17,29,20,23,19)
    p("i",31,19,34,16,36,16,34,18)
    l("#ffd799",21,21,28,21)
    l("i",20,20,27,21)
    l("i",23,20,23,21,width=2)
    l("l",32,21,35,20)
    l("i",32,20,35,19)
    l("i",32,20,32,21)
    p("s",30,19,33,23,36,25,30,26)
    l("l",31,21,34,24,32,24)
    l("d",29,25,31,26,35,25)
    p("i",18,24,23,29,30,32,35,29,33,34,36,43,28,42,22,36)
    p("h",21,29,27,33,32,35,34,43,26,38)
    l("H",25,33,28,37,32,40)
    p("i",22,28,29,26,32,27,27,28,24,29)
    l("i",33,27,35,28)
    l("i",24,27,27,29,33,29)
    l("r",25,28,28,30,33,29)
    l("m",28,30,31,30)
    l("s",25,27,28,29,33,29)
    l("i",24,27,27,28,33,28)


def font(size):
    for path in ["/System/Library/Fonts/STHeiti Medium.ttc",
                 "/System/Library/Fonts/Hiragino Sans GB.ttc",
                 "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]:
        if Path(path).exists():
            return ImageFont.truetype(path,size)
    raise RuntimeError("A Chinese font is needed for the comparison labels")


# Each row supplies a hair highlight, four flesh tones and four silk/metal tones.
TONES = {
    "zhangfei": "765344 673426 a25334 d47b46 ffb677 302331 5a3635 934328 dd7334",
    "zhugeliang": "574943 804732 b87352 e4aa78 ffdaa4 404f63 819ab1 c6d6dc fff7dd",
    "zhaoyun": "414354 76402d ae6948 df9866 ffc395 384a68 6e8ca7 b4d7e3 f1ffff",
    "machao": "534141 894d39 c9825d edb382 ffe6b5 413848 887164 d0a34a ffe092",
    "weiyan": "48333a 5a1617 952626 c54429 f7874b 402534 713139 a3392c e87b37",
    "huangzhong": "fff1d0 673521 a85a37 d88651 f4b879 533321 91462b c57836 ecc067",
    "guojia": "524352 9d5b4b c48867 e7b68d ffe2b9 243a49 3a6a72 6ea599 b5d3bd",
    "xuchu": "524341 692d22 9e5030 d78049 fcb872 462134 792e25 af4326 d88541",
    "dianwei": "473237 56251c 984c30 cd7347 f2ae70 292335 513e49 92503b dd9357",
    "zhangliao": "44404c 733123 ab5739 db8854 fbc488 102445 254b89 457db3 98d6f4",
    "xiahoudun": "55404b 6c3629 a55c38 dd8b52 ffb575 241d36 472e54 744b74 a98baa",
    "simayi": "b1b2aa 74432f a36e51 cb9265 edc497 222531 434553 707787 a0adba",
    "sunquan": "965170 763829 ac5837 db834d f6ba7b 521829 9c292a ca4630 f38446",
    "zhouyu": "4c3840 804334 b96849 e8a079 ffd4a2 5a1828 9e2331 e34631 ffad74",
    "luxun": "563d38 6c3429 984630 df7a3d ffd179 48243a 753331 b44523 f77b25",
    "lumeng": "454041 71332a a5573a cf8255 f5b67b 12313b 20525a 318384 91c4b2",
    "ganning": "4b3940 76331d a64d29 d27b41 f5ae65 18303a 116663 18a885 75dca5",
    "taishici": "533e36 6a342a a55938 d1814c f6b770 482c24 854126 c3723b efa951",
    "huanggai": "d7cdc1 6a3024 994532 c4744a e4a26a 3b2633 5c3434 89422c c68856",
    "lubu": "59323c 772d22 ad5131 de8654 ffc07a 48162c 8b1930 bc2b2b fa6b43",
}
for hero, tones in TONES.items():
    hair, *colors = tones.split()
    PALETTES[hero] = " ".join(["101017","282028",hair,*colors[:4],"922f2a",
                                *colors[4:],"b57a34","ffdc83"])


def shoulders(q, n):
    p,l = q.p,q.l
    p("a",0,47,2,41,15,33,18,28,31,28,35,34,46,40,47,48)
    p("d",16,29,32,28,32,37,24,43,15,34)
    p("s",17,30,21,35,27,38,23,41,16,35)
    p("b",0,47,1,41,13,34,23,47)
    p("c",0,44,4,39,13,35,9,40)
    p("b",26,47,35,34,47,41,47,47)
    p("c",33,42,37,35,45,40,39,39)
    p("e",11,35,15,32,27,42,23,46)
    p("c",20,47,32,32,36,35,28,47)
    l("g",22,47,33,34,width=2)
    if n in ("zhaoyun","machao","weiyan","dianwei","zhangliao","xiahoudun","lumeng","lubu"):
        for x,d in [(0,1),(47,-1)]:
            p("a",x,47,x,39,x+d*10,35,x+d*16,47)
            p("c",x,40,x+d*9,36,x+d*13,41,x,44)
            l("e",x,39,x+d*9,36,x+d*12,40,width=2)
            l("t",x,46,x+d*13,43)
    if n=="xuchu":
        p("s",0,47,0,36,11,31,13,23,34,21,38,31,47,36,47,47)
        p("m",0,46,0,38,10,32,18,38,27,42,11,40)
        p("m",33,39,37,32,47,37,47,42,42,39)
        p("d",12,31,21,36,32,31,28,40,24,43)
        l("l",1,38,9,34,13,35,width=2)
        l("d",8,41,19,43,24,47,30,43,40,41,width=2)
    if n=="simayi":
        p("a",0,47,9,39,35,27,42,35,48,40,48,48)
        p("c",6,47,36,30,40,34,25,39)
        p("b",18,47,40,35,47,40,47,48)
        l("e",10,44,35,31,width=2)


# Face landmarks relative to the bridge of the nose. The near cheek is wider
# on a turned face. Jaw width and chin height distinguish the younger men.
# bridge x, eye y, left extent, right extent, chin y, jaw width, gaze
FACES = {
    "zhangfei": (24,19,15,15,36,10,0), "zhugeliang": (27,20,14,8,35,5,1),
    "zhaoyun": (22,20,10,15,36,8,-1), "machao": (27,21,15,9,35,5,1),
    "weiyan": (26,20,15,11,35,8,0), "huangzhong": (20,19,9,15,34,6,-1),
    "guojia": (19,21,7,16,36,4,-1), "xuchu": (23,18,15,16,36,10,0),
    "dianwei": (18,20,9,18,36,8,-1), "zhangliao": (27,20,15,10,35,6,1),
    "xiahoudun": (24,19,14,14,36,8,0), "simayi": (15,20,6,18,34,5,-2),
    "sunquan": (23,19,12,14,35,7,0), "zhouyu": (29,19,15,7,35,4,1),
    "luxun": (22,22,10,12,37,4,-1), "lumeng": (20,20,9,15,36,7,-1),
    "ganning": (27,19,16,10,36,7,1), "taishici": (25,18,14,11,34,6,0),
    "huanggai": (27,21,16,9,35,7,1), "lubu": (24,23,13,13,37,6,0),
}


def face(q,n):
    p,l = q.p,q.l
    x,y,left,right,chin,jaw,gaze = FACES[n]
    a,b=x-left,x+right
    p("i",a-3,y+7,a-3,y-7,x-3,y-15,b+2,y-10,b+3,y+8,b-3,chin,x,chin+2,a+2,chin-2)
    p("d",a,y-7,x,y-12,b,y-8,b,y+6,x+jaw,chin-2,x+2,chin+1,
      x-3,chin+1,x-jaw,chin-2,a,y+6)
    p("s",a+1,y-6,x,y-10,b-2,y-6,b-2,y+5,x+jaw-1,chin-3,
      x+1,chin,x-4,chin-1,a+1,y+4)
    p("m",a+2,y-7,x,y-9,b-4,y-7,b-4,y-3,x+1,y-1,x+4,y+4,
      x+3,chin-3,x-2,chin-1,x-jaw+1,chin-5,a+2,y+4)
    p("l",a+4,y-6,x,y-8,x+3,y-5,x-2,y-3,a+4,y-3)
    p("m",x+2,y+2,b-3,y+1,b-4,y+5,x+4,y+6)
    p("l",a+2,y+2,x-4,y+2,a+5,y+5)
    for ear in ([a-2] if gaze>0 else [b] if gaze<0 else [a-2,b]):
        p("s",ear,y,ear+2,y+1,ear+2,y+7,ear,y+8,ear-1,y+4)
        l("d",ear,y+2,ear+1,y+4,ear,y+5)
    nose=x+(1 if gaze>0 else -1 if gaze<0 else 0)
    p("s",x,y-1,nose+3,y+5,nose,y+7,nose-2,y+5)
    l("l",x-1,y+1,nose-2,y+5,nose,y+5)
    l("d",nose-2,y+6,nose+1,y+6,nose+2,y+5)
    if n=="luxun":
        p("d",x+3,16,b,14,b,27,x+3,35,x+5,28)
        l("l",a+1,16,a+1,26,x-5,33,width=2)
        l("l",x-2,31,x+1,31)
    if n=="zhaoyun":
        l("l",18,33,24,33)
        l("d",20,35,25,35)
    if n=="guojia":
        l("m",24,29,28,26)
        l("l",20,34,23,33)
        l("s",25,30,27,28)
        l("l",15,25,19,25)
    if n=="zhouyu":
        l("l",19,22,24,23,21,24)
        l("l",26,30,30,30)
        l("r",22,22,23,22)
    if n=="simayi":
        p("h",26,14,33,12,34,27,31,31,27,24)
        p("H",28,15,33,13,31,20,33,26,29,23)
        l("d",20,23,25,21)
        l("s",19,24,25,22)
        l("H",32,25,31,29)
    if n in ("huangzhong","huanggai"):
        l("d",a+3,y-6,x+3,y-7)
        l("d",a+5,y+3,x-4,y+4)
        l("d",x-4,y+6,x-7,y+10)
    if n=="huanggai":
        l("d",14,13,20,22,23,27,width=2)
        l("l",15,14,20,21,24,27)
    if n=="xuchu":
        p("s",7,18,8,10,13,5,20,3,28,3,36,6,40,13,39,23,33,15,11,17)
        p("m",9,16,10,10,16,5,26,4,34,7,35,12,29,15,20,13)
        p("l",11,12,15,7,24,5,28,7,19,8)
        l("d",15,13,21,12,29,13)
        p("d",9,20,14,25,12,31,9,27)
        l("d",13,28,18,32,26,33,33,29,width=2)
        l("s",16,35,27,36,32,34,width=2)


def features(q,n,state):
    p,l=q.p,q.l
    x,y,left,right,chin,jaw,gaze=FACES[n]
    wide=n in ("zhangfei","weiyan","xuchu")
    soft=n in ("zhugeliang","guojia","luxun","zhouyu")
    for side,w in [(-1,left),(1,right)]:
        if side==1 and n=="xiahoudun":
            continue
        inner=x+side*2
        outer=x+side*(w-2)
        mid=(inner+outer)//2
        slant=0 if soft else 2
        if n in ("machao","simayi","lubu","dianwei"):
            slant=3
        rise={"blocked":-2,"work":1,"2":1,"done":-1}.get(state,0)
        weight=3 if n in ("zhangfei","dianwei","xuchu","weiyan") else (1 if soft else 2)
        l("h" if n in ("huangzhong","huanggai") else "i",
          outer,y-2-slant,mid,y-3,inner,y-2+rise,width=weight)
        if state.startswith("idle"):
            l("h",outer,y,mid,y+1,inner,y,width=2)
            continue
        if state=="done" and n!="zhangfei":
            l("i",inner,y+1,mid,y-1,outer,y,width=2)
            continue
        radius=2 if wide or state=="blocked" else 1
        pupil=max(min(inner,outer)+1,min(max(inner,outer)-1,mid+gaze))
        if wide:
            q.draw.ellipse((mid-3,y-2,mid+3,y+2),fill="#ffe7bf",outline=q.colors["i"])
        else:
            p("#ffe4b2",inner,y,mid,y-radius,outer,y-1,mid,y+radius)
        if not wide:
            l("#ffe4bc",inner,y+1,outer-side,y)
        l("i",inner,y,mid,y-radius,outer,y-1)
        l("#207755" if n=="sunquan" else "i",pupil,y-1,pupil,y+radius,width=3 if wide or n=="sunquan" else 2)
        if wide:
            l("#fff1be",pupil,y-1,pupil,y-1)
            l("#ffe7b9",mid-2,y,mid-2,y+1)
            l("#ffe7b9",mid+2,y,mid+2,y+1)
        if n=="sunquan":
            l("#42b88b",mid-1,y,mid+1,y,width=2)
            l("i",mid,y,mid,y+1)
        if state in ("work","2"):
            l("h",inner,y,outer,y-1)
    if n=="xiahoudun":
        l("i",10,12,32,19,40,18,width=2)
        l("H",11,11,31,17)
        if state in ("", "work", "2"):
            l("l",15,20,21,20)
            l("i",18,18,18,20,width=2)
        p("i",26,17,36,16,35,22,32,24,27,22)
        l("H",28,18,34,17)
        l("#97878c",28,21,31,23,35,21)
        l("d",32,24,35,29)
    lip=y+9
    smile=2 if n in ("ganning","guojia","lubu") else 1 if soft else 0
    smile={"blocked":-2,"done":2,"work":-1,"2":-1}.get(state,smile)
    l("r",x-4,lip,x+1,lip+1,x+4,lip-smile)
    l("d",x-4,lip,x,lip,x+4,lip-smile)
    if n=="ganning" or state=="done":
        p("#ffe4bd",x-4,lip-1,x+4,lip-smile,x+2,lip+1,x-2,lip+1)
    if state=="blocked":
        l("i",x-2,lip+1,x,lip,x+2,lip+1,width=2)


def whiskers(q,n):
    p,l=q.p,q.l
    x,y,left,right,chin,jaw,gaze=FACES[n]
    if n in ("zhouyu","guojia","luxun","zhaoyun","machao","ganning","lubu"):
        return
    color={"huangzhong":"#ded3af","huanggai":"#9b9694","sunquan":"#542844"}.get(n,"i")
    if n=="zhangfei":
        for i in range(7,42,4):
            p("i",i,25,i-4,34,i,32,i+2,40,i+6,29)
        p("i",9,23,16,29,23,31,33,28,38,22,35,35,30,43,27,40,24,46,14,39)
        for i in (13,19,25,31):
            l("H",i,32,i+2,37,width=2)
        l("H",9,26,14,32)
        l("H",38,26,34,32)
        l("#986447",5,32,9,30,11,36,14,34,15,39,22,43,24,45)
        l("#80503e",24,45,27,40,30,42,35,35,36,32,39,35,40,29)
        l("#b67746",10,33,13,37)
        l("#906349",34,36,31,39)
    elif n=="zhangliao":
        p("h",24,32,31,32,28,37)
    elif n=="xuchu":
        l("h",15,31,21,33,26,33,31,31,width=2)
        return
    elif n=="zhugeliang":
        p("h",21,32,26,33,31,31,27,44,23,47,25,41)
        l("H",26,35,26,40)
    elif n=="simayi":
        p("i",12,31,18,32,25,26,20,34,10,41)
        l("H",18,33,13,38)
    else:
        end={"taishici":47,"huangzhong":47,"huanggai":42,"sunquan":43,
             "dianwei":37,"weiyan":37,"lumeng":38,"xiahoudun":40}[n]
        p(color,x-left+1,y+4,x-6,y+10,x,y+12,x+6,y+10,x+right-2,y+3,
          x+right-4,chin,x+3,end-2,x-1,end,x-jaw,chin+1)
        l("H",x-5,chin-2,x-2,end-3,width=2)
        l("H",x+6,chin-3,x+3,end-5)
        if n=="taishici":
            p("h",15,31,24,34,31,31,27,43,21,47,23,40)
            l("H",18,33,22,40)
        if n=="huangzhong":
            p("H",12,28,17,32,21,43,16,46)
            l("H",29,27,26,37,21,45,width=2)
    for sign in (-1,1):
        l(color,x+sign,y+7,x+sign*4,y+7,x+sign*8,y+9,
          width=1 if n in ("zhugeliang","simayi") else 2)

def headgear(q,n):
    p,l=q.p,q.l
    if n=="zhangfei":
        p("i",5,20,8,12,4,13,12,8,7,6,17,6,19,1,29,1,32,6,40,4,37,9,44,9,39,14,43,17,36,16,30,12,15,12)
        l("t",17,5,31,5,width=2)
        l("b",8,12,23,9,39,12,width=3)
        l("e",10,11,23,8,36,10)
        l("#ae7450",6,10,11,8,8,6,17,6,20,2,28,2)
        l("#865642",31,6,39,4,37,9,43,9,39,14,42,16)
        l("H",6,13,12,10,width=2)
    elif n=="zhugeliang":
        p("a",8,18,8,7,15,2,30,4,37,10,36,15,28,13,13,17,10,26)
        p("c",9,11,15,3,29,5,35,10,24,9,12,14)
        for x in (14,20,26):
            l("b",x,5,x+4,10,width=2)
        p("e",9,14,27,9,36,11,35,13,27,12,10,17)
        l("c",11,15,8,20,7,32,3,37,width=3)
    elif n=="zhaoyun":
        p("b",6,27,6,15,12,8,23,5,34,8,40,15,39,32,33,29,34,16,21,13,10,17,10,24)
        p("c",7,15,12,8,22,6,31,9,36,15,23,11)
        p("e",12,11,17,7,22,7,18,11)
        p("#f4ffff",18,8,21,4,28,1,42,2,37,4,46,9,36,7,39,11,28,6,24,9)
        l("#aed9ec",22,7,28,4,35,4,41,7,width=2)
        l("#ffffff",24,6,31,3,39,4)
        l("e",7,16,21,12,36,16,36,26,width=2)
        p("a",17,11,22,7,26,11,21,16)
        p("e",20,10,23,10,21,14)
    elif n=="machao":
        p("a",8,32,8,10,5,3,15,6,23,2,33,5,42,3,39,12,41,27,36,26,34,15,22,14,15,21,14,29)
        p("c",9,5,16,8,23,3,34,7,40,4,36,13,31,14,27,18,23,14,13,19)
        for x in (18,32):
            p("a",x-4,8,x+3,10,x+1,12,x-2,12)
            l("e",x-2,10,x,11,width=2)
        p("i",23,11,29,11,27,14,25,14)
        p("e",12,5,16,4,22,8,19,9)
        p("e",29,8,33,4,37,5,32,9)
        for x in (19,32):
            l("i",x,9,x,11,width=2)
        l("e",22,12,24,13,26,15,29,12,width=2)
        l("e",24,5,26,9,width=2)
        for x,d in [(15,-1),(35,1)]:
            p("#975123",x,8,x+7*d,2,x+6*d,9,x+3*d,13)
            l("#ffedac",x,7,x+6*d,2,x+5*d,7,width=2)
            l("#b54c1e",x,11,x+3*d,15,x+4*d,21,width=2)
        p("#d27627",22,7,25,5,29,8,27,11,24,11)
        l("#fff0cb",22,12,25,14,28,13,30,11)
        for x in (20,31):
            p("#fff5d1",x-1,14,x+1,14,x,18)
        l("e",14,10,23,5,29,6,width=2)
        p("t",10,11,16,15,10,29,9,23,6,25)
    elif n=="weiyan":
        p("a",6,26,6,12,14,6,28,4,37,9,40,19,37,24,34,14,12,16,11,23)
        p("c",7,13,13,7,25,5,36,10,24,9)
        p("e",20,10,18,3,25,1,34,3,31,5,39,7,26,6,24,11)
        l("g",8,15,25,11,37,14,width=2)
        p("t",21,12,26,8,30,12,26,16)
        l("e",8,16,8,25,width=2)
        l("g",22,5,28,2,width=2)
    elif n=="huangzhong":
        p("H",6,29,7,14,12,7,22,4,31,7,38,15,37,34,32,29,31,16,25,10,14,12,9,20)
        p("#bcb399",12,9,22,5,33,10,37,21,30,13,21,9)
        q.draw.ellipse((18,1,31,8),fill=q.colors["H"])
        l("t",13,7,35,5,width=2)
        l("b",9,13,23,9,36,13,width=3)
    elif n=="guojia":
        p("a",9,19,9,7,17,2,31,5,42,11,39,15,36,28,32,16,20,13)
        p("b",10,12,13,6,18,3,32,7,38,11,21,8)
        l("c",11,11,17,5,26,6,width=2)
        p("h",9,14,18,10,35,14,34,18,18,14,9,17)
        p("c",32,14,40,12,38,17,43,28,38,25)
        l("i",14,13,10,20,12,27)
        l("e",33,16,37,18,39,26,width=2)
        l("i",29,15,31,24,30,30,width=2)
    elif n=="dianwei":
        p("i",6,19,7,8,14,5,17,2,27,5,37,5,36,8,41,11,38,26,34,17,22,10,12,13)
        p("H",9,10,20,5,34,9,19,7)
        l("t",7,12,18,9,37,14,width=4)
        l("a",7,12,18,9,37,14)
    elif n=="zhangliao":
        p("b",9,30,8,13,15,6,27,3,37,10,39,25,35,18,26,12,14,16,13,29)
        p("c",11,13,20,5,26,5,35,11,25,9)
        for x,d in [(11,-1),(37,1)]:
            p("e",x,18,x+7*d,12,x+9*d,2,x+3*d,8,x,8)
            l("b",x,14,x+6*d,9,width=2)
        l("g",10,15,27,11,38,15,width=2)
        p("t",22,11,27,5,31,11,27,15)
    elif n=="xiahoudun":
        p("i",7,29,5,11,14,6,17,2,30,2,32,6,40,11,39,25,36,17,22,9,12,16)
        l("H",10,11,20,5,29,5)
        p("b",4,8,25,10,40,8,38,14,24,12,8,15)
        l("c",7,10,23,11,39,9,width=2)
        p("c",38,9,46,6,41,11,46,16,38,14)
    elif n=="simayi":
        p("i",6,16,8,4,29,1,34,10,39,11,35,16,17,12)
        p("b",10,5,27,3,30,11,12,10)
        l("c",13,5,15,10,width=2)
        l("t",7,14,16,11,35,14)
        l("H",32,15,35,20,34,26,width=2)
    elif n=="sunquan":
        p("i",8,19,9,10,21,6,37,9,39,23,34,15,24,11,13,14)
        p("t",12,5,33,5,31,11,15,13)
        p("g",8,3,36,2,40,5,10,7)
        p("b",19,6,26,6,26,11,19,11)
        l("g",10,13,23,10,37,12,width=2)
        for x in (6,39):
            l("t",x,5,x,18)
            for y in (7,12,17):
                l("g",x,y,x,y+1,width=2)
    elif n=="zhouyu":
        p("i",2,44,7,25,9,10,17,6,19,1,29,2,32,6,38,11,39,29,43,38,36,34,34,15,26,10,17,16,16,32,11,43,10,35)
        l("H",14,12,11,22,11,31,7,39,width=2)
        l("H",21,4,27,4)
        p("c",2,9,12,12,32,8,39,11,38,14,29,12,13,17,4,22,8,15)
        l("e",11,13,30,9)
        l("i",20,14,17,21,18,29,width=2)
        l("e",5,12,13,14,31,11)
        l("H",9,24,7,31,4,37)
    elif n=="luxun":
        p("a",8,20,9,11,14,9,16,2,29,2,31,10,38,13,35,19,22,15)
        p("#74251c",17,3,28,3,30,10,16,9)
        p("#b34220",18,4,26,4,28,10,16,9)
        l("e",17,5,16,10,11,13,width=2)
        l("t",10,16,21,13,35,16,width=2)
        p("#fb4b19",1,44,1,24,4,29,6,17,11,32,8,42)
        l("#ff8323",7,27,10,34,7,39,width=2)
        l("e",12,17,17,15,22,16,width=2)
        p("#ffe47e",2,41,4,30,6,36,7,33,6,42)
        l("#ff6f21",12,18,12,27,17,34,width=2)
    elif n=="lumeng":
        p("a",6,27,6,12,14,6,27,5,37,10,40,30,33,37,31,16,17,12,10,16,10,24)
        p("b",7,14,11,8,21,5,32,8,37,13,20,11)
        p("c",8,13,13,7,20,6,22,10)
        l("e",6,15,19,12,34,16,35,28,width=2)
        l("c",37,16,38,29,width=2)
        p("t",14,12,19,8,23,12,19,16)
        l("c",16,6,16,3,25,3,25,6,width=2)
        l("e",17,4,23,4)
    elif n=="ganning":
        p("i",8,29,6,12,13,7,23,5,36,8,40,18,33,13,19,11,14,18,14,29)
        for x,y,c in [(1,6,"c"),(7,1,"#c74b31"),(17,1,"g")]:
            p(c,16,15,x,y+4,x,y,x+6,y+2)
        l("c",10,15,27,9,38,12,width=3)
        l("g",12,14,27,8,36,10)
        for x,y in [(8,23),(11,30),(39,25)]:
            l("t",x,y-6,x,y)
            q.draw.ellipse((x-2,y,x+2,y+5),fill=q.colors["g"])
            l("t",x-2,y+3,x+2,y+3)
    elif n=="taishici":
        p("a",8,24,8,10,14,5,25,2,36,7,39,15,25,10,15,13,13,23)
        p("b",10,11,15,6,25,3,34,8,22,7)
        l("e",9,13,24,8,37,12,width=2)
        p("t",20,9,24,5,28,9,24,13)
        l("g",11,15,10,28,width=2)
    elif n=="huanggai":
        p("H",7,29,8,12,17,6,30,6,38,13,36,19,32,13,24,10,15,16,15,26)
        p("h",12,12,21,6,30,7,37,13,23,10)
        l("c",9,14,24,9,37,13,width=3)
        p("H",13,9,12,3,20,2,24,7)
        l("t",10,8,23,7,width=2)
    elif n=="lubu":
        p("t",10,19,12,10,19,14,24,7,29,14,36,10,38,19,24,16)
        l("g",11,18,24,14,37,18,width=2)
        p("b",21,14,24,10,27,14,24,18)
        for x,d in [(19,-1),(29,1)]:
            for dy in (0,1,2):
                l("c",x,13,x+4*d,5+dy,x+9*d,2+dy,x+14*d,3+dy,x+17*d,9+dy,x+16*d,19+dy,width=2)
            l("g",x,12,x+5*d,6,x+10*d,4,x+14*d,6,x+16*d,12)
            l("b",x+16*d,17,x+14*d,24,width=2)


def props(q,n):
    p,l=q.p,q.l
    if n in ("taishici","huangzhong"):
        x,d=(3,1) if n=="taishici" else (44,-1)
        l("t",x+5*d,7,x,15,x,30,x+7*d,40,width=3)
        l("g",x+5*d,7,x,15,x,30,x+7*d,40)
        l("e",x+5*d,7,x+7*d,40)
    if n in ("taishici","dianwei"):
        for x in ([43] if n=="taishici" else [4,43]):
            l("t",x,14,x,38,width=2)
            p("#b9c6c7",x,5,x-2,14,x+2,14)
            l("#8994a3",x-3,11,x-3,17,x+3,17,x+3,11,width=2)
            l("#f5c577",x-2,19,x+2,19,width=2)
    if n=="huanggai":
        l("a",43,9,40,44,width=5)
        l("#9698a2",42,10,39,44,width=2)
        for i in range(7):
            l("#545664",40-i//2,12+i*4,45-i//2,12+i*4,width=2)
    if n=="zhugeliang":
        for x,y in [(3,27),(7,23),(12,24),(17,27),(21,32)]:
            p("e",15,46,x-2,y+6,x,y,x+3,y+4,18,44)
            l("b",16,45,x,y+5)
        l("t",15,43,19,47,width=3)
    if n=="lumeng":
        p("#25385a",31,48,31,35,45,30,47,47)
        p("#f3d299",32,36,45,32,45,35,32,39)
        l("g",34,39,34,46,width=2)
        l("e",39,39,43,38)


def expression(q,n,state):
    # Preserve the approved neutral portraits and Guan Yu's three expressions.
    if not state or (n=="guanyu" and not state.startswith("idle")):
        return
    p,l=q.p,q.l
    eyes={"liubei":[(14,20,20),(25,20,30)],"caocao":[(20,20,28),(32,19,35)],
          "guanyu":[(10,19,14),(18,19,25)]}[n]
    for x,y,end in eyes:
        mid=(x+end)//2
        p("m",x,y-1,end,y-1,end,y+2,x,y+2)
        if state.startswith("idle"):
            l("h",x,y,mid,y+1,end,y,width=2)
        elif state=="done":
            l("i",x,y+1,mid,y-1,end,y,width=2)
        elif state=="blocked":
            l("l",x,y,end,y,width=2)
            l("i",mid,y-1,mid,y+1,width=2)
            l("h",x,y-1,mid,y-2,end,y-1)
        else:
            l("i",x,y-1,mid,y,end,y-1,width=2)
    if state=="done":
        x=23 if n=="liubei" else 29
        l("l",x-4,28,x,30,x+4,28)


def paint(n,state,rare):
    q=Portrait(n)
    if n=="liubei":
        liubei(q)
    elif n=="caocao":
        caocao(q)
    elif n=="guanyu":
        guanyu(q,"working" if state in ("work","2") else state)
    else:
        shoulders(q,n)
        face(q,n)
        headgear(q,n)
        features(q,n,state)
        whiskers(q,n)
        props(q,n)
    if n in ("liubei","caocao","guanyu"):
        expression(q,n,state)
    if rare:
        # Recolor fabric, leaving skin, hair and facial features untouched.
        gold=dict(zip("abcetg",["#55331b","#93521b","#d58d27","#ffe183","#f7bb36","#fff5bd"]))
        lookup={tuple(bytes.fromhex(q.colors[k][1:])):tuple(bytes.fromhex(v[1:])) for k,v in gold.items()}
        for y in range(48):
            for x in range(48):
                pixel=q.image.getpixel((x,y))
                if pixel in lookup:
                    q.image.putpixel((x,y),lookup[pixel])
        # Uncovered heads, dark caps and white hair keep their silhouette.
        if n in ("caocao","xiahoudun","zhangfei","simayi","dianwei","huangzhong","huanggai","xuchu"):
            if n=="xuchu":
                q.l("#ffdc73",3,37,12,45,22,47,width=2)
                q.l("#ffdc73",44,37,35,45,26,47,width=2)
            else:
                q.l("#ffdf77",11,12,23,9,34,11,width=2)
                q.l("#d98b20",5,40,10,37,17,44,width=2)
    if state in ("2","idle-2"):
        # A one-pixel lift or nod. The frame stays stationary.
        dy=-1 if state=="2" else 1
        q.image.paste(q.image.copy(),(0,dy))
    q.frame("working" if state in ("work","2") else "" if state.startswith("idle") else state)
    if state=="2":
        q.l("#ffedb1",35,34,40,39,35,44,width=2)
    if rare:
        q.draw.rectangle((0,0,47,47),outline="#ffdc67",width=1 if state in ("work","2","done","blocked") else 2)
    return q.image

POSES = ["","work","2","idle","idle-2","blocked","done"]
PAPERS = ["#171e25","#f4e3bd"]


def svg(im):
    """Coalesce identical runs vertically and batch rectangles by fill."""
    paths=defaultdict(list)
    active={}
    for y in range(49):
        runs={}
        x=0
        while y<48 and x<48:
            start=x
            color=im.getpixel((x,y))
            while x<48 and im.getpixel((x,y))==color:
                x+=1
            key=(color,start,x-start)
            runs[key]=active.pop(key,y)
        for (color,left,width),top in active.items():
            paths[color].append(f"M{left} {top}h{width}v{y-top}h-{width}z")
        active=runs
    chunks=['<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 48 48" shape-rendering="crispEdges">']
    for color,commands in paths.items():
        chunks.append('<path fill="#%02x%02x%02x" d="'%color+"".join(commands)+'"/>')
    return "".join(chunks)+"</svg>\n"


def gallery(art,rare,working=False):
    canvas=Image.new("RGB",(1320,672),PAPERS[0 if rare or working else 1])
    for row,group in enumerate(GROUPS.values()):
        names=group.split()
        for j,n in enumerate(names):
            x=660-len(names)*82+164*j+10
            canvas.paste(art[n,rare,"work" if working else ""].resize((144,144),Image.NEAREST),(x,row*168+12))
    return canvas


def sheet(art,path):
    # A pair of 36px portraits per pose above two rows of 144px portraits.
    width=1200
    result=Image.new("RGB",(2*width,23*400+4*64))
    draw=ImageDraw.Draw(result)
    for column,paper in enumerate(PAPERS):
        x=width*column
        fg="#ffebcc" if not column else "#392519"
        draw.rectangle((x,0,x+width-1,result.height),fill=paper)
        y=0
        for camp,group in GROUPS.items():
            draw.text((x+12,y+11),camp,font=font(30),fill=fg)
            draw.text((x+80,y+20),"夜" if column==0 else "日",font=font(20),fill=fg)
            for i,title in enumerate(["常态","出征","出征二","休息","休息二","请旨","得胜"]):
                draw.text((x+218+i*150,y+28),title,font=font(22),fill=fg,anchor="mm")
            y+=64
            for n in group.split():
                draw.text((x+12,y+14),NAMES[n],font=font(25),fill=fg)
                draw.text((x+12,y+46),"36  常 / 金",font=font(17),fill=fg)
                draw.text((x+12,y+80),"144 px",font=font(17),fill=fg)
                for rare in (False,True):
                    label="金" if rare else "常"
                    draw.text((x+42,y+152+rare*150),label,font=font(26),fill=fg)
                    for i,state in enumerate(POSES):
                        im=art[n,rare,state]
                        result.paste(im.resize((36,36),Image.NEAREST),(x+168+i*150+rare*52,y+7))
                        result.paste(im.resize((144,144),Image.NEAREST),(x+146+i*150,y+54+rare*150))
                y+=400
    result.save(path)


def main():
    mod=ROOT/"mods/sanguo-agents"
    art={}
    for n in NAMES:
        for rare in (False,True):
            for state in POSES:
                key=n+("-rare" if rare else "")+("-"+state if state else "")
                im=art[n,rare,state]=paint(n,state,rare)
                (mod/"sprites"/(key+".svg")).write_text(svg(im))
                if state in ("blocked","done"):
                    im.resize((192,192),Image.NEAREST).save(mod/"banners"/(key+".png"))
    normal=gallery(art,False)
    normal.save(ROOT/"docs/cast.png")
    gallery(art,True).save(ROOT/"docs/rare.png")
    preview=Image.new("RGB",(normal.width,normal.height*2))
    preview.paste(normal)
    preview.paste(gallery(art,False,True),(0,normal.height))
    preview.save(ROOT/"layouts/three-kingdoms.png")
    if len(sys.argv)>1:
        sheet(art,sys.argv[1])


if __name__=="__main__":
    main()

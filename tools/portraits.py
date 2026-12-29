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
    "liubei": "141416 2b2729 5d5350 864832 bc7551 e2a677 f6cf9b a6352e 3b4430 6b7450 969b6c c0c08c 8d7a4c ddd0a0",
    "guanyu": "0b0d10 26292d 55585a 5e211b a5442f cd6b48 ec9c70 7c2622 0c2627 1a4a48 2d6d64 5a9a8a 8a6a3c d9b86a",
    "zhugeliang": "131417 2a282b 5a5452 7d4a33 b9784f e3ab7c f8d2a4 9b3a33 6e8290 a9bcc6 d3dfe2 fbfaf0 7d5836 d9b86a",
    "zhaoyun": "10131a 272a33 505664 80462f b56f4b e0a175 f6cba1 a5453c 39414e 6b7785 a3b0bc e8eef0 a98645 ecd07e",
    "zhangfei": "0f0e12 29262b 57504f 662a1f a4492f cf7a52 efa87c 9c2b2b 24272c 4a4c42 7c8488 b9c2c4 5a4632 b89a62",
    "sunquan": "14100f 5a2a20 96503a 803f30 b86a4a df9e70 f6c795 9c3a34 3a1230 6a1c4e 97306c c98aa8 b5822f f2cf7c",
    "caocao": "0b0c14 2c2a30 57525a 743f32 b56f4a dc9a68 f5c08c 90392d 5a141b a81f24 d93a30 f0704a 9c6a35 eac074",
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
    # In plain clothes, as in the classic television dramas: hair under a plum cloth wrap,
    # raised worried brows, a thin moustache, a chin beard and a sage brocade robe.
    p("a",0,48,0,43,10,36,16,29,33,28,39,34,47,40,48,48)
    p("b",0,48,1,43,11,37,20,48)
    p("b",27,48,36,33,46,41,48,48)
    p("c",1,46,3,42,10,38,8,43)
    p("c",38,36,46,41,47,45,42,41)
    for x,y in [(5,45),(10,41),(12,45),(38,41),(43,43),(39,45),(35,45)]:  # brocade scrolls
        l("e",x,y,x+1,y-1,x+3,y-1,x+3,y+1)
        l("a",x+1,y+1,x+2,y+1)
    p("s",16,29,32,28,31,34,24,42,17,35)
    p("d",18,33,31,30,30,35,24,42)
    # Crossed collars
    p("e",13,33,17,30,29,48,20,48)
    p("c",14,35,17,33,26,48,21,48)
    l("a",17,31,28,48)
    p("e",36,32,32,29,23,41,27,46)
    p("c",35,33,32,31,25,41,27,45)
    l("a",32,30,23,41)
    # Hair combed back, a loose strand at the nape
    p("i",10,23,9,15,12,9,18,5,31,5,37,9,39,15,38,25,36,30,33,28,12,27)
    p("h",12,14,15,10,20,7,30,7,35,10,36,14,30,10,19,10)
    for x0,x1 in [(14,20),(18,22),(24,25),(29,27),(34,29)]:
        l("H",x0,10,x1,7)
    # The near ear
    p("s",35,19,38,18,39,20,38,26,36,28,35,26)
    l("l",37,20,37,24)
    l("d",36,21,36,25)
    # A long, open face turned a little to the left
    p("d",12,14,16,11,30,10,34,14,35,24,33,30,28,36,24,38,19,36,14,30,11,24)
    p("s",12,15,16,12,29,11,33,15,33,24,31,29,27,34,23,36,19,34,15,29,12,24)
    p("m",13,15,17,12,28,12,31,16,30,24,27,30,20,32,15,28,13,23)
    p("l",15,14,19,12,25,12,24,15,17,17)
    p("l",13,24,18,25,17,28,15,27)
    p("l",26,25,31,24,29,28)
    # Nose, a furrow between the brows
    p("s",23,18,24,24,25,26,22,28,19,26)
    l("l",21,18,20,25,width=2)
    l("d",19,27,21,28,24,27)
    l("d",20,15,20,17)
    l("d",23,15,23,17)
    l("s",17,14,26,14)
    # Brows rising to the middle
    p("i",12,19,15,17,20,16,20,17,16,18,13,20)
    p("i",24,16,29,16,33,18,34,20,31,18,24,17)
    for x,end,gaze in [(13,19,15),(25,31,27)]:
        l("#ffe9c4",x+1,22,end-1,22)
        l("i",x,22,x+2,21,end-1,21,end,22)
        l("i",gaze,21,gaze,22,width=2)
        l("s",x+1,23,end-1,23)
    # Thin moustache with lifted tips, a tuft under the lip, the chin beard
    l("i",21,29,18,30,15,31,13,30)
    l("i",23,29,26,30,29,31,31,30)
    l("h",18,29,26,29)
    l("r",19,31,25,31)
    l("d",20,33,24,33)
    p("i",20,34,24,34,27,33,27,37,24,42,22,43,19,39,18,34)
    l("H",21,36,22,40)
    l("H",24,36,24,39)
    # Plum cloth wrapped over the topknot
    p("i",17,7,17,2,20,0,29,0,32,2,32,7)
    p("#5a1f35",18,6,18,2,20,1,29,1,31,2,31,6)
    p("#83304c",19,5,19,2,21,1,27,1,28,3,27,6)
    l("#a94d68",20,3,21,1,24,1)
    l("#5a1f35",23,2,22,6)
    l("#3c1424",18,7,31,7)


def zhugeliang(q):
    p,l = q.p,q.l
    # The Sleeping Dragon: ribbed silk headscarf, long loose hair, white robe with a violet
    # collar, and the crane-feather fan held up before him.
    p("a",0,48,0,43,10,36,17,30,32,30,40,34,48,41,48,48)
    p("b",1,48,2,43,11,37,20,48)
    p("b",28,48,36,33,46,41,48,48)
    p("e",36,35,45,41,47,46,41,42,36,40)
    p("e",3,45,10,38,13,42,9,47)
    p("i",9,14,38,14,40,26,42,37,38,42,35,30,13,30,11,39,7,36,8,26)
    p("h",38,20,40,30,40,37,38,34,36,26)
    p("h",9,20,11,20,11,32,9,35)
    l("H",39,24,40,33)
    # Violet collar crossed over white
    p("d",18,29,31,29,30,36,24,42,18,36)
    p("#493070",14,33,18,30,31,48,20,48)
    p("#6b4c9c",15,34,18,32,29,48,24,48)
    p("#493070",36,33,32,30,21,42,25,47)
    p("#6b4c9c",35,34,32,32,23,42,25,45)
    l("#a78bc9",17,31,30,47)
    l("#a78bc9",32,31,22,41)
    # A lean face turned a little to the left
    p("s",34,19,37,18,38,20,37,26,35,27,33,25)
    l("d",35,21,35,24)
    p("d",13,14,34,14,34,24,31,30,26,36,20,36,14,29,12,23)
    p("s",13,14,33,14,33,24,30,29,25,35,20,35,15,28,13,23)
    p("m",13,14,31,14,30,24,26,29,20,32,15,27,13,22)
    p("l",15,14,25,14,23,17,17,18)
    p("l",14,23,18,24,17,27,15,26)
    p("l",26,24,30,23,28,27)
    p("s",23,18,24,24,25,26,22,27,19,25)
    l("l",21,17,20,24,width=2)
    l("d",19,26,21,27,24,26)
    # Calm level brows, clear eyes
    p("i",12,18,16,16,20,17,20,18,16,17)
    p("i",24,17,29,15,33,17,33,18,29,16,24,18)
    for x,end,gaze in [(14,19,15),(25,31,27)]:
        l("#fff0d6",x+1,21,end-1,21)
        l("i",x,21,x+2,20,end,20)
        l("i",gaze,20,gaze,21,width=2)
        l("s",x+1,22,end-1,22)
    # Fine moustache and a slim beard
    l("i",21,28,18,29,15,32)
    l("i",23,28,26,29,29,32)
    l("r",19,30,25,30)
    l("s",20,32,24,32)
    p("i",20,33,24,33,26,36,24,42,22,45,20,41,19,36)
    l("H",22,35,22,42)
    # Headscarf: folds sweeping back from a plain band
    p("i",10,14,8,6,13,1,22,0,34,0,41,4,41,10,37,16,24,13,12,16)
    p("#1f5a5e",11,12,9,6,14,2,22,1,34,1,40,5,40,9,36,13,24,10)
    p("#3b8a8b",11,10,10,6,14,3,19,2,16,9)
    p("#3b8a8b",20,9,22,2,27,2,25,9)
    p("#3b8a8b",29,10,31,2,35,3,33,11)
    for x0,x1 in [(13,15),(21,23),(30,32)]:
        l("#79bdb5",x0,8,x1,3)
    p("#e6e0cc",11,12,24,9,37,13,36,15,24,12,12,15)
    l("#b9ad8c",12,15,24,12,36,15)
    p("#1f5a5e",38,12,43,16,45,25,42,28,40,20)
    l("#79bdb5",41,16,43,24)
    # Crane-feather fan
    for x,y in [(1,28),(5,24),(10,23),(15,26),(18,31)]:
        p("#b9c6c8",12,46,x-2,y+6,x,y,x+3,y+4,16,44)
        p("#f7f4e6",12,45,x-1,y+6,x,y+1,x+2,y+5,14,44)
        l("#8fa0a6",13,44,x,y+4)
    p("t",10,41,14,40,17,43,15,48,11,48)
    l("g",11,42,15,42)


def zhaoyun(q):
    p,l = q.p,q.l
    # Changban's white rider: silver helmet and scale, a horsehair plume, a red-tasselled spear.
    p("a",0,48,0,40,9,34,17,30,33,30,40,34,48,40,48,48)
    p("b",1,48,1,41,10,35,17,33,24,41,32,33,39,35,47,41,47,48)
    for y in (37,41,45):
        for x in range(3+(y//4)%2*2,46,4):
            if abs(x-24)>(48-y)//2-1:
                l("e",x,y,x+1,y)
                l("a",x,y+2,x+2,y+2)
    p("c",0,46,0,38,8,33,15,35,13,40,5,42)
    l("e",1,38,8,34,14,35)
    l("i",1,43,6,43,14,40)
    p("c",47,45,47,38,40,33,34,35,36,40,43,42)
    l("e",46,38,40,34,35,35)
    p("#2d4f8c",17,31,24,38,32,31,31,36,24,43,18,36)
    l("#6f93cf",18,33,24,40,31,33)
    # Plume streaming behind
    p("#9fb0ba",22,3,14,0,6,2,2,9,4,15,0,22,3,30,1,37,8,34,10,25,14,14)
    p("#f3f5f0",21,3,14,1,8,4,4,10,6,16,3,23,5,30,9,24,12,13)
    for pts in [(17,3,9,7,7,15),(13,8,9,15,7,24),(5,12,7,18,5,25)]:
        l("#9fb0ba",*pts)
    # A young face, turned a little to the right
    p("d",13,15,35,15,35,25,32,31,28,36,23,36,16,31,13,25)
    p("s",14,15,34,15,34,24,31,30,27,35,23,35,17,30,14,24)
    p("m",16,15,34,15,33,24,30,29,26,33,20,29,16,24)
    p("l",20,15,31,15,29,17,22,17)
    p("l",17,23,21,24,20,27,18,26)
    p("l",29,24,33,23,31,27)
    p("s",25,18,24,24,23,26,26,27,29,25)
    l("l",27,17,28,24,width=2)
    l("d",24,26,26,27,29,26)
    p("i",15,18,19,16,23,18,23,19,19,17,15,19)
    p("i",28,18,31,16,34,16,34,17,31,17,28,19)
    for x,end,gaze in [(17,22,20),(28,33,31)]:
        l("#f4f1e4",x+1,21,end-1,21)
        l("i",x,21,x+1,20,end,20)
        l("i",gaze,20,gaze,21,width=2)
        l("s",x+1,22,end-1,22)
    l("r",23,30,29,30)
    l("s",24,32,28,32)
    l("l",25,33,27,33)
    # Helmet with cheek guards
    p("i",10,17,11,9,17,4,24,2,31,4,37,9,38,17,37,28,33,33,34,18,24,14,15,18,16,32,11,27)
    p("b",11,16,12,9,18,5,24,3,30,5,36,9,37,16,24,12)
    p("c",13,12,14,9,19,5,23,4,21,11)
    p("e",15,9,19,6,21,5,18,10)
    p("c",27,11,27,5,31,6,35,10,35,13)
    l("a",24,3,24,11)
    p("c",12,18,14,18,15,29,12,26)
    p("c",35,18,37,18,36,26,34,30)
    l("e",12,18,12,25)
    p("a",11,15,24,11,37,15,37,18,24,14,11,18)
    l("e",12,15,24,12,36,15)
    p("t",22,13,24,9,26,13,24,16)
    p("#3f6fb5",23,13,24,11,25,13,24,14)
    p("g",23,2,25,2,25,4,23,4)
    # Spear
    l("#5b3424",42,16,42,48,width=2)
    p("i",42,0,46,8,43,14,41,14,39,8)
    p("e",42,1,42,13,40,8)
    p("c",43,2,45,8,43,13)
    p("#8f1f22",39,14,46,14,47,22,44,20,42,24,40,20,38,22)
    l("#d8433a",41,15,40,20)
    l("#d8433a",44,15,45,20)


def guanyu(q):
    p,l = q.p,q.l
    # As in the classic television dramas: a teal cloth bound low over the brow with its
    # tail behind the neck, a ruddy face held high, phoenix eyes and a long greying beard.
    p("a",0,48,0,43,12,36,18,31,34,30,41,34,48,40,48,48)
    p("b",0,48,2,43,13,37,19,48)
    p("b",29,48,36,34,46,40,48,48)
    p("c",37,36,46,41,47,45,41,41)
    p("c",10,42,13,38,16,48,12,48)
    p("e",37,33,33,32,29,48,33,48)
    l("a",35,34,30,48)
    # The Green Dragon blade beside him
    p("i",0,0,11,0,10,12,8,22,7,31,0,31)
    p("#4d5763",1,0,9,0,8,13,6,24,5,31,1,31)
    l("#a3b0b8",9,1,8,12,6,23)
    for y in (4,10,16,22):
        l("t",4,y,2,y+2,4,y+4)
        l("g",4,y+1,3,y+2)
    p("t",0,30,7,30,9,33,7,37,3,40,0,40)
    p("g",1,31,6,31,7,33,4,35,1,35)
    l("i",2,37,5,37)
    p("#6b3a26",1,40,5,40,5,48,1,48)
    # Tail of the headcloth
    p("a",35,14,40,17,42,28,46,37,40,38,36,30)
    p("b",37,18,39,19,41,29,44,36,40,35,37,28)
    l("c",39,22,41,31)
    # The near ear
    p("i",32,14,37,16,37,28,33,32)
    p("s",35,18,38,17,39,20,38,25,36,27,34,25)
    l("l",37,19,37,23)
    l("d",36,21,36,24)
    # A long face, chin raised, turned to the left
    p("d",13,14,17,11,31,10,35,15,35,24,32,30,27,35,18,35,13,29,12,22)
    p("s",13,15,17,12,30,11,33,15,33,24,30,29,26,34,18,34,14,28,13,22)
    p("m",14,15,18,12,28,12,31,16,30,23,26,29,18,30,15,26,14,22)
    p("l",16,14,20,12,25,13,23,16,17,17)
    p("l",14,23,18,24,17,27,15,26)
    p("l",26,23,30,22,28,26,25,26)
    p("s",23,17,24,23,25,25,22,27,19,25)
    l("l",21,17,20,24,width=2)
    l("d",19,26,21,27,24,26)
    l("d",21,14,21,16)
    l("d",26,26,28,29)
    # Long silkworm brows, lifted at the tips, over narrow eyes
    p("i",12,14,15,14,20,17,20,18,15,17,12,16)
    p("i",23,17,28,14,33,12,34,13,29,16,24,18)
    for x,end,gaze in [(14,19,16),(25,31,27)]:
        l("#f7d9b4",x+1,21,end-1,20)
        l("i",x,20,end-1,20,end,19)
        l("i",gaze,20,gaze,21,width=2)
        l("s",x+1,22,end-1,22)
    # Moustache and the beautiful beard
    p("i",20,28,23,28,28,30,32,26,34,24,35,26,33,33,30,40,25,48,13,48,14,40,14,34,13,29,15,28,16,31)
    p("h",17,34,22,35,28,33,32,29,30,36,26,43,23,48,15,48,16,40)
    for x0,x1 in [(17,16),(21,19),(25,22),(29,25)]:
        l("H",x0,36,x1,47)
    l("#8d8b84",19,35,18,42)
    l("#8d8b84",24,37,22,44)
    p("i",20,28,17,28,14,31,15,34,18,31,24,30,28,33,28,30,23,28)
    l("h",18,29,21,29)
    l("r",19,31,24,31)
    l("m",20,32,23,32)
    # Headcloth, bound tight
    p("i",11,16,11,9,15,4,22,1,30,1,36,5,38,11,38,17,34,14,28,11,19,12)
    p("b",12,14,12,9,16,5,22,2,30,2,35,6,37,11,37,15,33,12,28,10,19,11)
    p("c",14,9,18,5,24,3,29,3,25,6,18,8)
    l("e",17,6,22,4,27,3)
    l("a",13,12,19,9,28,8,36,12)
    l("a",24,2,30,5,35,10)
    l("c",13,13,19,11,28,10,34,12)
    p("a",34,12,38,13,38,17,35,17)
    l("e",35,14,37,14)


def zhangfei(q,state):
    p,l = q.p,q.l
    # The same wardrobe: a slate cloth over the topknot, round eyes, a roar in the middle
    # of a wild black beard, and grey scale armor.
    p("a",0,48,0,37,10,33,17,29,33,28,40,32,48,36,48,48)
    p("b",0,48,0,38,10,34,15,48)
    p("b",34,48,38,33,47,37,48,48)
    for row,(y,x0,x1) in enumerate([(35,6,13),(39,1,15),(43,0,16)]):
        for x in range(x0,x1,5):
            for left in (x,45-x):
                q.draw.ellipse((left,y,left+4,y+4),fill=q.colors["c"],outline=q.colors["a"])
                l("e",left+1,y+1,left+2,y+1)
    l("t",3,37,13,32)
    l("t",44,36,36,31)
    # Loose hair around a broad face
    p("i",8,26,7,17,10,10,16,6,33,6,39,10,41,18,40,27,43,33,38,33,8,33,5,34)
    p("h",10,15,14,9,20,7,30,7,35,9,38,15,30,11,18,11)
    for x0,x1 in [(13,19),(18,22),(29,27),(35,29)]:
        l("H",x0,11,x1,8)
    l("h",8,22,6,29)
    l("h",40,22,42,30)
    p("d",10,15,15,11,33,11,38,15,39,24,36,32,30,37,18,37,12,32,9,24)
    p("s",11,16,16,12,32,12,37,16,37,24,34,31,29,35,19,35,13,30,11,24)
    p("m",12,16,17,12,31,12,35,16,35,24,31,28,17,28,13,24)
    p("l",17,14,30,13,27,16,20,16)
    p("l",12,23,18,25,15,27)
    p("l",30,25,36,23,33,27)
    # Broad nose, anger folded above it
    p("s",22,18,27,18,29,25,27,27,21,27,19,25)
    p("l",23,17,25,17,26,24,23,24)
    l("d",20,26,22,27,26,27,28,26)
    l("d",22,14,22,17)
    l("d",26,14,26,17)
    # Brows
    p("i",10,14,15,13,21,16,22,18,16,16,10,16)
    p("i",27,18,28,16,33,13,38,13,38,15,33,16)
    # Beard
    p("i",9,23,12,26,17,28,24,27,31,28,36,26,39,22,41,28,40,34,42,37,37,39,36,43,31,43,28,48,24,45,20,48,17,43,12,43,11,39,6,38,8,33,7,28)
    p("h",12,31,17,30,31,30,36,31,35,37,30,41,24,43,18,41,13,37)
    for x0,y0,x1,y1 in [(11,29,10,34),(14,33,13,38),(18,38,17,42),(24,39,24,44),(30,38,31,42),(35,33,36,38),(38,28,39,33)]:
        l("H",x0,y0,x1,y1)
    # Eyes
    for x in (16,32):
        if state.startswith("idle"):
            l("d",x-3,20,x+3,20)
            l("i",x-3,21,x,22,x+3,21)
        elif state=="done":
            l("i",x-3,22,x,20,x+3,22,width=2)
        else:
            tall=1 if state in ("work","2") else 2
            q.draw.ellipse((x-3,21-tall,x+3,21+tall),fill="#fff0d2",outline=q.colors["i"])
            inward=x if x<24 else x-1  # small pupils in wide whites: a glare
            q.draw.rectangle((inward,20 if tall==2 else 21,inward+1,21),fill=q.colors["i"])
            l("d",x-2,24,x+2,24)
    # Mouth: a roar, a grin or a snore
    if state.startswith("idle"):
        p("i",17,30,24,28,31,30,28,32,20,32)
        l("r",21,32,27,32)
    elif state=="done":
        p("i",17,29,31,29,29,35,19,35)
        p("#fff0d2",18,30,30,30,29,32,19,32)
        p("r",20,33,28,33,27,34,21,34)
    else:
        q.draw.ellipse((18,29,30,38),fill=q.colors["r"],outline=q.colors["i"])
        p("#4a1214",20,32,28,32,27,35,21,35)
        p("#fff0d2",20,30,28,30,27,31,21,31)
        l("#d0675a",21,36,27,36,width=2)
    # Slate cloth over the topknot
    p("i",15,8,16,1,19,0,29,0,32,1,33,8)
    p("#3f435f",16,7,17,2,20,1,28,1,31,2,32,7)
    p("#5a5f80",17,6,18,2,21,1,25,1,24,6)
    l("#7f86a6",19,2,18,5)
    l("#2c2f45",26,1,27,7)
    l("#2c2f45",16,7,32,7)


def caocao(q):
    p,l = q.p,q.l
    # Dressed for war as in the classic television dramas: hair bound up in a small red crown
    # with an amber stone, heavy brows, a full short beard and a scarlet cloak over bronze.
    p("a",0,48,0,41,11,33,17,29,32,28,38,32,47,38,48,48)
    p("b",0,48,1,42,12,34,19,48)
    p("b",29,48,34,33,38,33,47,39,48,48)
    p("c",1,45,3,41,11,35,8,41)
    p("c",36,35,46,40,47,45,40,40)
    p("e",37,36,44,39,41,39)
    # Bronze scales between two twisted cords
    p("#4a3226",14,37,34,36,32,48,16,48)
    for y in (42,45):
        for x in range(16,33,4):
            l("t",x,y,x+2,y)
            l("#2c1d1a",x,y+1,x+2,y+1)
    for x0,x1 in [(12,18),(37,31)]:
        l("t",x0,35,x1,47,width=2)
        for k in range(0,12,3):
            x=x0+(x1-x0)*k//12
            l("g",x,35+k,x+1,35+k)
    # Hair drawn back from a high forehead
    p("i",10,22,9,14,12,8,18,4,31,4,37,8,39,14,38,24,35,28,12,28)
    p("h",12,14,15,9,20,6,30,6,35,9,36,13,30,9,19,9)
    for x0,x1 in [(14,20),(19,22),(29,27),(34,29)]:
        l("H",x0,10,x1,6)
    # The far ear
    p("s",36,19,39,19,39,25,37,28,36,27)
    l("m",38,20,38,24)
    l("d",37,22,37,25)
    # A long, strong face turned a little to the left
    p("d",12,14,16,10,31,9,35,13,36,24,34,31,28,37,19,37,14,31,11,24)
    p("s",12,15,16,11,30,10,34,14,34,24,32,30,27,35,19,35,15,30,12,24)
    p("m",13,15,17,11,28,11,31,15,30,23,27,30,19,32,15,28,13,23)
    p("l",16,13,20,11,26,11,25,15,18,16)
    p("l",13,23,18,24,17,27,15,26)
    p("l",26,24,31,23,29,27)
    # Straight nose and the hard folds beside it
    p("s",24,18,25,24,26,26,22,28,20,26)
    l("l",22,18,21,25,width=2)
    l("d",20,27,22,28,25,27)
    l("s",18,26,16,29)
    l("d",27,26,29,29)
    l("d",23,16,23,18)
    # Heavy brows, narrow eyes
    p("i",12,18,15,16,20,17,22,19,21,20,16,18,12,20)
    p("i",25,18,29,15,34,14,35,15,31,17,26,20)
    for x,end,gaze in [(14,20,17),(26,32,29)]:
        l("#ffe4b8",x+1,22,end-1,22)
        l("i",x,22,x+2,21,end,21)
        l("i",gaze,21,gaze,22,width=2)
        l("s",x+1,23,end-1,23)
    # A beard that runs up to the temples, cropped below the chin
    p("i",35,22,36,22,36,30,32,37,27,41,22,42,17,39,14,34,12,28,12,25,14,29,17,33,21,34,28,33,32,29)
    p("h",16,34,21,36,28,35,33,31,30,37,23,40)
    for x,y in [(17,35),(21,37),(25,37),(29,35),(33,31)]:
        l("H",x,y,x,y+2)
    p("i",16,31,18,29,22,29,26,29,30,31,31,34,28,32,23,30,19,31,17,34)
    l("r",20,32,26,32)
    l("m",21,33,25,33)
    # Red crown around the topknot, amber in front, a gold pin through it
    p("i",17,7,18,0,30,0,31,7)
    p("#8f1d22",18,7,19,1,29,1,30,7)
    p("#d8342f",19,6,20,2,28,2,29,6)
    l("g",18,7,30,7)
    l("g",3,3,17,4,width=2)
    l("t",3,5,16,5)
    p("g",2,1,4,1,5,5,2,4)
    l("g",31,3,41,2,width=2)
    p("g",21,2,27,2,28,4,27,6,21,6,20,4)
    p("#f08a24",22,3,26,3,26,5,22,5)
    l("#ffd98a",23,3,24,3)


def sunquan(q):
    p,l = q.p,q.l
    # Court dress as in the classic television dramas: a tall black crown, auburn hair and
    # full beard, knitted brows, and a plum silk robe with an embroidered collar.
    p("a",0,48,0,42,10,35,16,29,33,28,39,34,47,41,48,48)
    p("b",0,48,1,42,11,36,19,48)
    p("b",29,48,36,33,46,41,48,48)
    p("c",1,46,3,41,11,36,8,42)
    p("c",37,35,46,41,47,46,41,41)
    # A white crane on one shoulder, a red one on the other
    l("#efe6da",3,46,4,43,7,41,10,42,11,45)
    l("#efe6da",6,44,8,45)
    p("#c8322f",38,38,43,39,45,43,40,43)
    l("#efe6da",40,42,41,40,43,41)
    # Neck and the black collar with gilt clouds
    p("d",17,29,32,28,31,36,24,42,18,36)
    p("i",12,33,17,30,28,48,17,48)
    p("i",37,32,32,29,22,46,24,48,32,48)
    l("t",12,34,18,48)
    l("t",37,33,31,48)
    for x,y in [(15,36),(17,40),(20,44),(33,35),(31,39),(28,43)]:
        l("g",x,y,x+1,y-1,x+2,y,x+1,y+1)
        l("e",x+1,y,x+1,y)
    l("e",17,31,23,43)
    l("e",32,30,25,43)
    # Hair drawn up under the crown
    p("i",11,24,10,15,13,10,18,7,31,7,36,10,38,15,37,25,34,28,14,28)
    p("h",12,23,11,15,14,11,18,8,31,8,35,11,37,15,36,22,33,14,28,11,20,11,15,14,14,24)
    for x0,x1 in [(14,19),(18,21),(24,24),(30,28),(34,30)]:
        l("H",x0,11,x1,8)
    # The near ear
    p("s",12,19,10,18,9,20,10,26,12,28,14,26)
    l("l",10,20,11,24)
    l("d",12,21,12,25)
    # A broad face turned a little to the right
    p("d",14,15,18,12,31,12,35,16,36,24,33,31,28,37,20,37,15,31,13,24)
    p("s",14,16,18,13,31,13,34,17,35,24,32,30,27,35,20,35,16,30,14,24)
    p("m",16,16,20,13,31,13,33,17,33,23,31,28,26,33,20,30,16,26)
    p("l",20,15,24,13,30,13,30,15,25,17)
    p("l",16,24,21,24,20,27,17,27)
    p("l",29,24,33,23,32,26,30,27)
    # Nose, and the frown that pulls everything together
    p("s",25,19,24,25,23,27,27,28,29,26,27,24)
    l("l",27,19,28,25,width=2)
    l("d",23,27,26,28,29,27)
    l("d",24,16,24,19)
    l("d",27,16,27,19)
    l("s",20,16,23,17)
    l("s",28,17,31,16)
    l("i",15,18,18,16,21,17,23,19)
    l("i",16,18,18,17,21,18)
    l("i",28,19,30,17,33,15,35,16)
    l("i",29,18,31,17,34,16)
    for x,end,gaze in [(16,22,20),(28,34,32)]:
        l("#ffe9cc",x+1,22,end-1,22)
        l("i",x,21,x+2,21,end,21)
        l("#1d6b52",gaze,22,gaze,22,width=2)
        l("i",gaze,21,gaze,21,width=2)
        l("s",x+1,23,end-1,23)
    # An auburn beard from ear to ear
    p("i",13,24,14,24,17,30,21,33,29,33,33,29,35,24,36,25,35,33,31,39,25,43,19,40,15,34)
    p("h",14,25,17,31,21,34,29,34,33,30,35,26,34,33,30,38,25,42,20,39,16,33)
    for x0,y0,x1,y1 in [(16,32,19,37),(19,35,22,40),(24,35,24,41),(28,35,27,40),(31,33,29,37),(33,30,32,34)]:
        l("H",x0,y0,x1,y1)
    p("h",18,31,20,29,25,28,27,28,31,29,33,31,30,31,26,30,21,31)
    l("H",20,30,24,29)
    l("H",28,29,31,30)
    l("r",22,32,29,32)
    l("m",23,33,28,33)
    # Tall black crown, stepping up at the back
    p("i",15,10,15,6,17,5,16,0,33,0,33,5,35,6,34,10)
    p("#2d2a33",18,5,18,1,31,1,31,5)
    p("#2d2a33",17,7,33,7,32,9,17,9)
    l("#55505f",20,1,20,4)
    l("#55505f",28,1,28,4)
    p("t",22,9,22,4,24,2,26,2,28,4,28,9)
    l("g",24,3,24,8,width=2)
    l("#7ab59a",25,5,25,6)
    l("g",16,10,33,10)


def font(size):
    for path in ["/System/Library/Fonts/STHeiti Medium.ttc",
                 "/System/Library/Fonts/Hiragino Sans GB.ttc",
                 "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]:
        if Path(path).exists():
            return ImageFont.truetype(path,size)
    raise RuntimeError("A Chinese font is needed for the comparison labels")


# Each row supplies a hair highlight, four flesh tones and four silk/metal tones.
TONES = {
    "machao": "534141 894d39 c9825d edb382 ffe6b5 413848 887164 d0a34a ffe092",
    "weiyan": "48333a 5a1617 952626 c54429 f7874b 402534 713139 a3392c e87b37",
    "huangzhong": "fff1d0 673521 a85a37 d88651 f4b879 533321 91462b c57836 ecc067",
    "guojia": "524352 9d5b4b c48867 e7b68d ffe2b9 243a49 3a6a72 6ea599 b5d3bd",
    "xuchu": "524341 692d22 9e5030 d78049 fcb872 462134 792e25 af4326 d88541",
    "dianwei": "473237 56251c 984c30 cd7347 f2ae70 292335 513e49 92503b dd9357",
    "zhangliao": "44404c 733123 ab5739 db8854 fbc488 102445 254b89 457db3 98d6f4",
    "xiahoudun": "55404b 6c3629 a55c38 dd8b52 ffb575 241d36 472e54 744b74 a98baa",
    "simayi": "b1b2aa 74432f a36e51 cb9265 edc497 222531 434553 707787 a0adba",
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
    if n in ("machao","weiyan","dianwei","zhangliao","xiahoudun","lumeng","lubu"):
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
    "machao": (27,21,15,9,35,5,1),
    "weiyan": (26,20,15,11,35,8,0), "huangzhong": (20,19,9,15,34,6,-1),
    "guojia": (19,21,7,16,36,4,-1), "xuchu": (23,18,15,16,36,10,0),
    "dianwei": (18,20,9,18,36,8,-1), "zhangliao": (27,20,15,10,35,6,1),
    "xiahoudun": (24,19,14,14,36,8,0), "simayi": (15,20,6,18,34,5,-2),
    "zhouyu": (29,19,15,7,35,4,1),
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
    wide=n in ("weiyan","xuchu")
    soft=n in ("guojia","luxun","zhouyu")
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
        weight=3 if n in ("dianwei","xuchu","weiyan") else (1 if soft else 2)
        l("h" if n in ("huangzhong","huanggai") else "i",
          outer,y-2-slant,mid,y-3,inner,y-2+rise,width=weight)
        if state.startswith("idle"):
            l("h",outer,y,mid,y+1,inner,y,width=2)
            continue
        if state=="done":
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
        l("i",pupil,y-1,pupil,y+radius,width=3 if wide else 2)
        if wide:
            l("#fff1be",pupil,y-1,pupil,y-1)
            l("#ffe7b9",mid-2,y,mid-2,y+1)
            l("#ffe7b9",mid+2,y,mid+2,y+1)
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
    if n in ("zhouyu","guojia","luxun","machao","ganning","lubu"):
        return
    color={"huangzhong":"#ded3af","huanggai":"#9b9694"}.get(n,"i")
    if n=="zhangliao":
        p("h",24,32,31,32,28,37)
    elif n=="xuchu":
        l("h",15,31,21,33,26,33,31,31,width=2)
        return
    elif n=="simayi":
        p("i",12,31,18,32,25,26,20,34,10,41)
        l("H",18,33,13,38)
    else:
        end={"taishici":47,"huangzhong":47,"huanggai":42,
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
          width=1 if n=="simayi" else 2)

def headgear(q,n):
    p,l=q.p,q.l
    if n=="machao":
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
    if n=="lumeng":
        p("#25385a",31,48,31,35,45,30,47,47)
        p("#f3d299",32,36,45,32,45,35,32,39)
        l("g",34,39,34,46,width=2)
        l("e",39,39,43,38)


def expression(q,n,state):
    if not state:
        return
    p,l=q.p,q.l
    eyes={"liubei":[(13,21,19),(25,21,31)],"caocao":[(14,21,20),(26,21,32)],"sunquan":[(16,21,22),(28,21,34)],
          "guanyu":[(14,20,19),(25,20,31)],
          "zhugeliang":[(14,20,19),(25,20,31)],"zhaoyun":[(17,20,22),(28,20,33)]}[n]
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
        if n=="caocao":
            l("i",18,30,16,28)
            l("i",28,30,30,28)
            l("#ffe4bd",20,32,26,32)
        elif n=="guanyu":
            l("i",16,30,15,28)
            l("i",27,30,29,28)
            l("#f7d9b4",19,31,24,31)
        elif n=="zhugeliang":
            l("#fff0d6",20,30,24,30)
            l("r",19,29,20,31,24,31,25,29)
        elif n=="zhaoyun":
            l("#f4f1e4",24,30,28,30)
            l("r",23,29,24,31,28,31,29,29)
        elif n=="sunquan":
            l("h",18,30,17,28)
            l("h",32,30,33,28)
            l("#ffe9cc",22,32,29,32)
        else:
            l("d",16,29,18,31)
            l("d",28,29,26,31)
            l("#ffe9c4",20,32,24,32)


def paint(n,state,rare):
    q=Portrait(n)
    if n=="liubei":
        liubei(q)
    elif n=="caocao":
        caocao(q)
    elif n=="sunquan":
        sunquan(q)
    elif n=="guanyu":
        guanyu(q)
    elif n=="zhugeliang":
        zhugeliang(q)
    elif n=="zhaoyun":
        zhaoyun(q)
    elif n=="zhangfei":
        zhangfei(q,state)
    else:
        shoulders(q,n)
        face(q,n)
        headgear(q,n)
        features(q,n,state)
        whiskers(q,n)
        props(q,n)
    if n in ("liubei","caocao","sunquan","guanyu","zhugeliang","zhaoyun"):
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
        if n in ("xiahoudun","simayi","dianwei","huangzhong","huanggai","xuchu"):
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

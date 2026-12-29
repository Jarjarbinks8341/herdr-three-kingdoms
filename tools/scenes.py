"""Peach garden, Red Cliffs and the peach garden oath, drawn on a 300 by 175 grid."""
from PIL import ImageDraw
import math, os, random
from PIL import Image
import sprites

W, H, SCALE = 300, 175, 8
OUT = os.path.join(sprites.ROOT, "backgrounds", "three-kingdoms")
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def ridge(base, waves):
    """A skyline: the y of its top at each x."""
    return [base - sum(h * math.sin(x / w + p) for h, w, p in waves) for x in range(W)]


def peaks(base, tops, slope, seed):
    """A skyline of rough triangular mountains, tops being (x, height)."""
    rnd, rough = random.Random(seed), []
    step = 0
    for x in range(W):
        if x % 3 == 0:
            step = rnd.choice((-1, 0, 0, 1))
        rough.append(step)
    return [base - max(0, max(h - abs(x - c) * slope for c, h in tops)) + rough[x] for x in range(W)]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W, H))
        self.px = self.img.load()

    def dot(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            self.px[int(x), int(y)] = c

    def sky(self, stops, bottom):
        """A dithered gradient through the stops, so it reads as pixel art and never bands."""
        colors = [rgb(c) for c in stops]
        for y in range(H):
            v = min(y / bottom, 1) * (len(colors) - 1)
            for x in range(W):
                i = int(v)
                up = (v - i) * 16 > BAYER[y % 4][x % 4] + 0.5
                self.px[x, y] = colors[min(i + up, len(colors) - 1)]

    def disc(self, cx, cy, r, color):
        for y in range(-r, r + 1):
            for x in range(-r, r + 1):
                if x * x + y * y <= r * r + r * 0.6:
                    self.dot(cx + x, cy + y, color)

    def land(self, top, color, lit=None, depth=0):
        """Fills below a skyline. `lit` shades the first `depth` rows on slopes facing the light."""
        for x in range(W):
            y0 = round(top[x])
            facing = top[min(x + 2, W - 1)] > top[max(x - 2, 0)]
            for y in range(max(y0, 0), H):
                near = lit and facing and (y - y0) < depth and (depth - (y - y0)) * 16 / depth > BAYER[y % 4][x % 4]
                self.px[x, y] = lit if near else color

    def cloud(self, x, y, color, size=1):
        for dx, dy, n in ((0, 0, 26), (4, -2, 14), (8, -4, 6), (-6, 2, 20), (12, 2, 22)):
            for i in range(int(n * size)):
                for k in range(2):
                    self.dot(x + dx * size + i, y + dy + k, color)

    def sprite(self, rows, pal, x, y, shade, amount):
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c != ".":
                    self.dot(x + dx, y + dy, mix(rgb(pal[c]), shade, amount))


PARTIES = {
    "liubei": ("#49806a", "zhangfei guanyu liubei zhugeliang"),
    "caocao": ("#455f8c", "dianwei guojia caocao xiahoudun"),
    "sunquan": ("#aa4536", "ganning zhouyu sunquan huanggai"),
}


def tree(c, draw, rng, x, y, direction, wood, petals):
    draw.line([(x,y),(x-6*direction,y-30),(x+6*direction,y-55)],wood,6)
    for k in range(10):
        tx=x+rng.randrange(-34,44)
        ty=y-rng.randrange(54,86)
        draw.line([(x,y-45),(tx,y-54),(tx,ty)],wood,2)
        for _ in range(21):
            c.disc(tx+rng.randrange(-12,12),ty+rng.randrange(-8,8),rng.randrange(1,5),rgb(rng.choice(petals)))


def garden(c, draw, rng, color):
    c.sky(["#f9e3c3","#fff0d8","#ffedcf","#f9d1aa"],100)
    c.disc(218,44,16,rgb("#f8bc83"))
    for x,y in [(30,45),(111,36),(190,55),(256,29)]:
        c.cloud(x,y,rgb("#fff4dc"))
    c.land(peaks(106,[(35,39),(113,42),(134,33),(178,26),(252,45)],.8,4),
           rgb("#bdc6af"),rgb("#e5d9b6"),16)
    c.land(ridge(91,[(9,26,1),(6,13,1)]),rgb("#90afa0"),rgb("#c3cfac"),11)
    c.land([103]*W,rgb("#b3cbb7"))
    c.land(ridge(126,[(5,48,0),(3,15,2)]),rgb("#e9ca96"),rgb("#fbe2ae"),8)
    for x,y in [(94,123),(111,127),(132,126),(266,119)]:
        draw.line((x,y,x,y-42),"#85543c",2)
        draw.polygon([(x,y-40),(x-21,y-35),(x-16,y-29),(x-22,y-24),(x,y-27)],color)
        draw.line((x-14,y-31,x-4,y-33),"#f5cf80",2)
    for x,y,direction in [(48,139,1),(290,132,-1),(12,154,1)]:
        tree(c,draw,rng,x,y,direction,"#93624c",["#cf7572","#ee9990","#ffb6a1","#ffdcc3"])
    for _ in range(330):
        x,y=rng.randrange(W),rng.randrange(125,H)
        draw.line((x,y,x+2,y),rng.choice(["#e19b86","#fff1c6","#dbb67f"]))


def fleet(c, draw, rng):
    c.sky(["#101828","#20293b","#493040","#9b4434"],100)
    for _ in range(90):
        c.dot(rng.randrange(W),rng.randrange(63),rgb("#79778a"))
    c.disc(226,40,14,rgb("#c8a77e"))
    c.cloud(204,48,rgb("#665366"))
    c.land(peaks(99,[(20,50),(100,20),(178,28),(275,45)],.68,8),rgb("#292336"))
    c.land([97]*W,rgb("#1c2737"))
    for _ in range(420):
        x,y=rng.randrange(W),rng.randrange(98,149)
        draw.line((x,y,x+rng.randrange(2,11),y),"#ab7957" if abs(x-225)<rng.randrange(15) else "#344055")
    for x,y in [(14,101),(52,102),(97,100),(145,103),(181,101),(269,105),(71,115),(125,116)]:
        draw.polygon([(x-22,y-9),(x+21,y-9),(x+13,y),(x-16,y)],"#180f1d")
        draw.line((x,y-8,x,y-36),"#120f1b",2)
        draw.polygon([(x-1,y-33),(x-14,y-30),(x-16,y-13),(x-1,y-13)],"#863128")
        for i in range(15):
            a=x+rng.randrange(-16,17)
            h=rng.randrange(4,25)
            draw.polygon([(a-4,y-9),(a+4,y-9),(a+2,y-13),(a+6,y-h-8)],"#ce4024")
            draw.polygon([(a-2,y-9),(a+2,y-9),(a+2,y-h//2-9)],rng.choice(["#d66025","#db8033"]))
            draw.point((a+8,y-h-14),"#ff9430")
            b=y+rng.randrange(1,15)
            draw.line((a,b,a+5,b),"#884134")
    c.land(ridge(132,[(7,49,3),(4,24,1)]),rgb("#141823"),rgb("#6f3933"),5)


OATH = {
    False: dict(sky=["#f9e3c3","#fff0d8","#ffedcf","#f9d1aa"], orb="#f8bc83", cloud="#fff4dc",
                far=("#bdc6af","#e5d9b6"), near=("#90afa0","#c3cfac"), ground=("#e9ca96","#fbe2ae"),
                wood="#93624c", petals=["#cf7572","#ee9990","#ffb6a1","#ffdcc3"],
                fallen=["#e19b86","#fff1c6","#dbb67f"], shadow="#c39168", cloth=("#b8483c","#8f3530","#f2c063"),
                bronze="#7a6248", smoke="#fffaf0", ember="#e8662f", tint=("#ffdbac",.12)),
    True: dict(sky=["#0e1526","#1a2138","#322a46","#573a4c"], orb="#d8c49a", cloud="#3b3a55",
               far=("#262b44","#3a3a56"), near=("#1b2a35","#2b3c44"), ground=("#2a2630","#453641"),
               wood="#2c1c22", petals=["#6d3047","#8c4259","#a95a6c","#c17c85"],
               fallen=["#8c4a5c","#5d4450","#3b323d"], shadow="#151219", cloth=("#7c2c2c","#561f25","#b98a45"),
               bronze="#6b5138", smoke="#6d6b80", ember="#ff9440", tint=("#271821",.3)),
}


def oath(dark):
    """The peach garden oath: Zhang Fei, Liu Bei and Guan Yu behind an incense table."""
    c=Canvas()
    draw=ImageDraw.Draw(c.img)
    rng=random.Random(184)
    p=OATH[dark]
    c.sky(p["sky"],108)
    if dark:
        for _ in range(70):
            c.dot(rng.randrange(W),rng.randrange(66),rgb("#79778a"))
    c.disc(171,50,13,rgb(p["orb"]))
    for x,y in [(98,42),(158,55),(136,32)]:
        c.cloud(x,y,rgb(p["cloud"]))
    c.land(peaks(108,[(60,36),(128,44),(158,30),(196,26),(250,42)],.8,4),*map(rgb,p["far"]),16)
    c.land(ridge(100,[(6,26,1),(4,13,1)]),*map(rgb,p["near"]),11)
    c.land(ridge(118,[(3,48,0),(2,15,2)]),*map(rgb,p["ground"]),8)
    for x,y,direction in [(66,128,1),(236,127,-1),(28,142,1),(278,143,-1)]:
        tree(c,draw,rng,x,y,direction,p["wood"],p["petals"])
    for _ in range(330):
        x,y=rng.randrange(W),rng.randrange(122,H)
        draw.line((x,y,x+2,y),rng.choice(p["fallen"]))
    # The brothers stand twice as large as the riverbank party: here they are the subject.
    for name,x,y in [("zhangfei",76,89),("guanyu",176,89),("liubei",126,85)]:
        rows,pal=sprites.figure(name)
        big=["".join(ch*2 for ch in row) for row in rows for _ in range(2)]
        draw.ellipse((x+2,y+43,x+46,y+50),p["shadow"])
        c.sprite(big,pal,x,y,rgb(p["tint"][0]),p["tint"][1])
    cloth,fold,trim=p["cloth"]
    draw.ellipse((124,144,177,150),p["shadow"])
    draw.rectangle((126,131,175,146),cloth)
    for x in range(131,175,8):
        draw.line((x,135,x,146),fold)
    draw.rectangle((124,129,177,131),trim)
    draw.line((126,146,175,146),trim)
    draw.rectangle((145,124,156,128),p["bronze"])
    draw.line((143,123,158,123),p["bronze"])
    for x in (147,150,154):
        draw.line((x,118,x,122),trim)
        c.dot(x,117,rgb(p["ember"]))
    for x in (131,137,165,171):
        draw.rectangle((x,126,x+2,128),p["smoke"])
    for _ in range(63):  # loose petals on the wind
        x,y=rng.randrange(40,262),rng.randrange(62,124)
        draw.line((x,y,x+1,y),rng.choice(p["petals"]))
    return c.img


def scene(lord, dark):
    c=Canvas()
    draw=ImageDraw.Draw(c.img)
    rng=random.Random(208)
    color,party=PARTIES[lord]
    if dark:
        fleet(c,draw,rng)
    else:
        garden(c,draw,rng,color)
    for i,name in enumerate(party.split()):
        x,y=147+i*29,116+(i%2)*3
        draw.ellipse((x,y+22,x+24,y+25), "#080d17" if dark else "#c39168")
        rows,pal=sprites.figure(name)
        c.sprite(rows,pal,x,y,rgb("#271821" if dark else "#ffdbac"),.38)
    return c.img


if __name__=="__main__":
    os.makedirs(OUT, exist_ok=True)
    for lord in PARTIES:
        for mode in ["light","dark"]:
            img=scene(lord,mode=="dark")
            img.resize((W*SCALE,H*SCALE),Image.NEAREST).save(os.path.join(OUT,f"scene-{lord}-{mode}.png"))
    for mode in ["light","dark"]:
        img=oath(mode=="dark")
        img.resize((W*SCALE,H*SCALE),Image.NEAREST).save(os.path.join(OUT,f"oath-{mode}.png"))

"""Cao Cao at Jieshi, looking at the sea: an ink landscape after his poem, on a 600 by 350 grid."""
import math, os, random
from PIL import Image, ImageDraw, ImageFont
import scenes

W, H, SCALE = 600, 350, 4
HORIZON = 178
# Only the inscription needs a font, and only when the pictures are rebuilt.
FONTS = ["/System/Library/Fonts/Supplemental/Kaiti.ttc", "/System/Library/Fonts/Supplemental/Songti.ttc",
         "/System/Library/Fonts/STHeiti Medium.ttc", "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"]
rgb, mix = scenes.rgb, scenes.mix
LOOKS = {
    False: dict(sky=("#e9dcc0", "#f5ead2"), sea=("#dfe0cb", "#9fb9b0"), ink="#4d5a5c", foam="#fbf5e4", orb="#d4583f",
                glow="#f0b48c", rock=("#c9c0a4", "#5d6460"), far="#8fa3a0", leaf=["#c9573c", "#dc8148", "#b5473a"],
                pine="#4f6b5c", robe="#5a4a52", cloak="#b8402f", gold="#d9a441", skin="#e8bd95", text="#57504a", seal="#bf4431"),
    True: dict(sky=("#0b1122", "#1d2a42"), sea=("#22334a", "#101c2c"), ink="#5a7488", foam="#8199a8", orb="#b3a785",
               glow="#4a5264", rock=("#3a4552", "#12171f"), far="#2c3c52", leaf=["#7e3a34", "#93503a", "#642f33"],
               pine="#20352f", robe="#1c1a26", cloak="#8e3029", gold="#a8803a", skin="#a5825f", text="#93917f", seal="#8e362c"),
}


class Noise:
    def __init__(self, seed):
        rnd = random.Random(seed)
        self.v = [rnd.random() for _ in range(4096)]

    def at(self, x, y=0.0):
        i, j = math.floor(x), math.floor(y)
        u, v = x - i, y - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        g = lambda a, b: self.v[(a * 57 + b * 1171) % 4096]
        return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v

    def fbm(self, x, y=0.0, octaves=4):
        return sum(self.at(x * 2 ** k, y * 2 ** k) / 2 ** (k + 1) for k in range(octaves))


class Scroll:
    """Colors stay exact while painting. `finish` dithers them down to pixel-art steps."""
    looks, milky_way = LOOKS, True

    def __init__(self, dark):
        self.dark, self.p, self.n = dark, self.looks[dark], Noise(207)
        self.img = Image.new("RGB", (W, H))
        self.px, self.draw = self.img.load(), ImageDraw.Draw(self.img)
        self.rnd = random.Random(207)

    def blend(self, x, y, color, amount):
        x, y = int(x), int(y)
        if 0 <= x < W and 0 <= y < H and amount > 0:
            self.px[x, y] = mix(self.px[x, y], color, min(amount, 1))

    def sky(self):
        top, low = map(rgb, self.p["sky"])
        for y in range(H):
            for x in range(W):
                self.px[x, y] = mix(top, low, min(y / HORIZON, 1) * .8 + .2 * self.n.fbm(x / 90, y / 40))
        if self.dark and self.milky_way:  # the river of stars pours into the sea
            for _ in range(2300):
                t = self.rnd.random()
                x = 40 + 250 * t + self.rnd.gauss(0, 24)
                y = HORIZON * t + self.rnd.gauss(0, 13)
                if y < HORIZON:
                    self.blend(x, y, rgb("#8c9cb8"), self.rnd.random() ** 3 * .9)
            for _ in range(130):
                self.blend(self.rnd.randrange(W), self.rnd.randrange(HORIZON), rgb("#a9b4c6"), self.rnd.random())

    def orb(self, cx, cy, r):
        color, glow = rgb(self.p["orb"]), rgb(self.p["glow"])
        for y in range(cy - 3 * r, HORIZON):
            for x in range(cx - 3 * r, cx + 3 * r):
                d = math.hypot(x - cx, y - cy)
                self.blend(x, y, color if d <= r else glow, 1 if d <= r else max(0, .55 - (d - r) / r * .3))

    def mountain(self, tops, base, color, strength, seed, fade, solid=False):
        """A wash: dark along the ridge, dissolving into mist towards the base."""
        n = Noise(seed)
        for x in range(W):
            height = max(h * math.exp(-((x - c) / w) ** 2) for c, h, w in tops)
            if height < 3:
                continue
            top = base - height * (.72 + .5 * n.fbm(x / 26)) - 5 * n.fbm(x / 7)
            for y in range(int(top), base):
                d = (y - top) / max(base - top, 1)
                folds = n.fbm(x / 11 + y / 30, y / 26)
                if solid:  # stands before the sea: mist, not water, shows through
                    self.px[x, y] = rgb(self.p["sky"][1])
                self.blend(x, y, color, strength * (1 - d * fade) * (.62 + .75 * folds) + (.25 if y - top < 2 else 0))

    def sea(self, orb_x):
        far, near = map(rgb, self.p["sea"])
        ink, foam, orb = rgb(self.p["ink"]), rgb(self.p["foam"]), rgb(self.p["orb"])
        for y in range(HORIZON, H):
            t = (y - HORIZON) / (H - HORIZON)
            for x in range(W):
                self.px[x, y] = mix(far, near, t * .75 + .35 * self.n.fbm(x / 70, y / 12))
        for _ in range(520):  # light on the water
            t = self.rnd.random() ** 1.5
            y = HORIZON + 1 + t * 120
            x = orb_x + self.rnd.gauss(0, 9 + 26 * t)
            for i in range(self.rnd.randrange(3, 10)):
                self.blend(x + i, y, orb, .55 * (1 - t * .6))
        if self.dark:
            for _ in range(420):
                self.blend(self.rnd.randrange(60, 420), self.rnd.randrange(HORIZON + 4, 300), rgb("#8c9cb8"), self.rnd.random() * .8)
        y, k = HORIZON + 5, 0
        while y < H + 14:  # rows of brushed waves, larger towards the viewer
            t = (y - HORIZON) / (H - HORIZON)
            size, length = 1 + 9 * t, 16 + 58 * t
            shift = self.rnd.random() * length
            for x in range(W):
                u = ((x + shift + 10 * self.n.fbm(x / 60, k)) / length) % 1
                press = self.n.fbm(x / 34, k * 3.1)
                if press < .4:
                    continue
                crest = y - size * (math.sin(math.pi * u) ** 1.7) * (.6 + press)
                self.blend(x, crest, ink, .35 + .5 * press)
                if t > .3:
                    self.blend(x, crest + 1, ink, .25 * press)
                for d in range(1, int(2 + 5 * t)):
                    self.blend(x, crest + 1 + d, foam, (.5 - d * .07) * (1 - abs(u - .5)))
            y += 4 + 10 * t
            k += 1

    def cliff(self, edge, top):
        """Jieshi: a broken face over the surf, cut with short axe strokes. Light falls from the sea."""
        lit, shade = map(rgb, self.p["rock"])
        n = Noise(31)
        for y in range(H):
            left = edge(y) + 14 * (n.fbm(y / 13) - .5) + 5 * (n.fbm(y / 4) - .5)
            for x in range(max(int(left), 0), W):
                over = y - top(x) - 5 * (n.fbm(x / 9) - .5)
                if over < 0:
                    continue
                slab = n.fbm(x / 15 + n.fbm(y / 40) * 2, y / 44)
                crack = abs(n.fbm(x / 9 + y / 60, y / 34 + 9) - .47)
                depth = .12 + min((x - left) / 170, .45) + (slab - .45) * 1.1 + (.32 if crack < .018 else 0)
                if over < 3 or x - left < 2:
                    depth = .85 if over < 1 or x - left < 1 else depth * .4
                self.px[x, y] = mix(lit, shade, max(0, min(depth, 1)))
        return n

    def surf(self, edge):
        """Breakers piled against the foot of the cliff, their crests inked and their feet lost in the water."""
        foam, ink, sea = rgb(self.p["foam"]), rgb(self.p["ink"]), rgb(self.p["sea"][1])
        waves = [(-6, 284, 13), (-30, 292, 15), (6, 298, 19), (-58, 304, 13), (-16, 308, 22), (-88, 316, 12),
                 (-44, 320, 21), (8, 326, 27), (-76, 334, 18), (-22, 342, 28), (-110, 344, 14)]
        for cx, cy, r in waves:
            cx += edge(cy)
            for y in range(-r - 3, r // 2):
                melt = min(1, max(0, (r * .4 - y) / (r * .75)))  # the foot of a breaker dissolves
                for x in range(-r - 6, r + 7):
                    scallop = 2.2 * abs(math.sin(math.atan2(y - r * .3, x) * 5 + cx))
                    d = math.hypot(x * .82, y) + 3 * self.n.fbm((x + cx) / 5, (y + cy) / 5) - scallop
                    if d > r:
                        continue
                    inner = d < r - 4 and abs(d - r * .62 - 2 * math.sin(x / 3)) < .8 and y < 0
                    color = ink if d > r - 1.2 else mix(foam, sea, .55 if inner else min((r - d) / r, 1) * .8)
                    self.blend(cx + x, cy + y, color, melt * (.7 if d > r - 1.2 else .95))
            for _ in range(26):
                a, d = self.rnd.uniform(-2.8, -.5), r + self.rnd.random() ** 2 * 26
                self.blend(cx + d * math.cos(a), cy + d * math.sin(a), foam, .85)

    def tree(self, x, y, size, leaf):
        """Bent inland by the sea wind: a pine with flat pads, or a maple in autumn."""
        trunk = mix(rgb(self.p["rock"][1]), (0, 0, 0), .3)
        spine = [(x + size * (.10 * math.sin(k * .9) + .035 * k), y - size * k / 8) for k in range(9)]
        for k in range(8):
            self.draw.line([spine[k], spine[k + 1]], trunk, max(1, round(size / 14 * (1 - k / 10))))
        for k in range(3, 9):
            bx, by = spine[k]
            for side in (-1, 1):
                reach = size * (.46 - (k - 3) * .055) * (1.15 if side > 0 else .8)
                ex, ey = bx + side * reach * self.rnd.uniform(.75, 1), by - size * self.rnd.uniform(.02, .1)
                self.draw.line([(bx, by), (ex, ey)], trunk, 1)
                if leaf:
                    colors = [rgb(c) for c in self.p["leaf"]]
                    for _ in range(int(size * 1.1)):
                        a, b = self.rnd.gauss(0, size * .1), self.rnd.gauss(0, size * .055)
                        px, py = ex - side * reach * .3 + a, ey + b
                        self.draw.rectangle((px, py, px + 1, py + self.rnd.randrange(2)), colors[1 if b < -size * .02 else 2 if b > size * .04 else 0])
                else:
                    green, light = rgb(self.p["pine"]), mix(rgb(self.p["pine"]), rgb(self.p["rock"][0]), .45)
                    w, mid = size * .2 + 2, ex - side * reach * .2
                    for i in range(int(-w), int(w) + 1):
                        h = (1 - (i / w) ** 2) * size * .075 + 1.5 * self.n.fbm((mid + i) / 3, k)
                        self.draw.line((mid + i, ey - h, mid + i, ey + 1), green)
                        if i % 3:
                            self.draw.point((mid + i, ey - h), light)

    def lord(self, x, y):
        """Cao Cao from the side, cloak in the sea wind. (x, y) is where he stands."""
        p, d = self.p, self.draw
        q = lambda pts: [(x + a, y + b) for a, b in pts]
        d.polygon(q([(-1, -33), (9, -31), (20, -25), (33, -24), (27, -18), (35, -12), (22, -9), (25, -3), (9, -2), (3, -12)]), p["cloak"])
        d.line(q([(6, -29), (17, -20), (27, -18)]), mix(rgb(p["cloak"]), (0, 0, 0), .35), 1)
        d.line(q([(5, -23), (14, -11), (22, -9)]), mix(rgb(p["cloak"]), (0, 0, 0), .35), 1)
        d.polygon(q([(-6, -31), (5, -32), (8, -14), (10, 0), (-8, 0), (-6, -14)]), p["robe"])
        d.line(q([(-6, -17), (8, -17)]), p["gold"], 2)
        d.line(q([(-3, -30), (-2, -18)]), p["gold"], 1)
        d.line(q([(-7, 0), (10, 0)]), p["gold"], 1)
        d.polygon(q([(-6, -29), (0, -28), (-7, -21), (-13, -19), (-13, -22)]), p["robe"])  # sleeve
        d.rectangle((x - 15, y - 22, x - 13, y - 20), p["skin"])
        d.line(q([(-14, -19), (15, -9)]), p["gold"], 1)  # sword at the waist
        d.rectangle((x - 6, y - 41, x + 3, y - 33), p["skin"])
        hair = "#2f2830" if not self.dark else "#0f0d15"
        d.polygon(q([(-7, -36), (0, -35), (2, -38), (3, -33), (-1, -30), (-6, -30)]), hair)  # full, short beard
        d.line(q([(-6, -39), (-4, -39)]), hair)
        d.point((x - 5, y - 38), hair)
        d.polygon(q([(-6, -42), (3, -43), (5, -40), (4, -33), (2, -33), (1, -40), (-6, -41)]), hair)
        d.rectangle((x - 3, y - 48, x + 2, y - 43), p["cloak"])  # small red crown, amber stone, gold pin
        d.line(q([(-3, -43), (2, -43)]), p["gold"])
        d.line(q([(-9, -46), (7, -46)]), p["gold"])
        d.point((x - 9, y - 47), p["gold"])
        d.rectangle((x - 2, y - 47, x - 1, y - 45), "#f0953a" if not self.dark else "#b8742e")

    def inscription(self, x, y, columns, name="操"):
        path = next((f for f in FONTS if os.path.exists(f)), None)
        if not path:
            raise SystemExit("A Chinese font is needed for the inscription; add its path to FONTS.")
        font = ImageFont.truetype(path, 17)
        for i, column in enumerate(columns):
            for j, ch in enumerate(column):
                self.draw.text((x - i * 21, y + j * 18), ch, self.p["text"], font=font)
        bx, by = x - (len(columns) - 1) * 21 + 1, y + len(columns[-1]) * 18 + 5
        self.draw.rectangle((bx, by, bx + 14, by + 14), self.p["seal"])
        self.draw.text((bx + 2, by + 1), name, self.p["sky"][1] if not self.dark else "#d0b79a", font=ImageFont.truetype(path, 11))

    def birds(self):
        for x, y, s in [(286, 98, 6), (304, 90, 5), (318, 103, 5), (268, 110, 4), (337, 94, 4)]:
            self.draw.line([(x - s, y - s // 2), (x, y), (x + s, y - s // 2 - 1)], self.p["ink"], 1)

    def finish(self):
        step = 9 if self.dark else 12
        for y in range(H):
            for x in range(W):
                nudge = (scenes.BAYER[y % 4][x % 4] + .5) / 16
                self.px[x, y] = tuple(min(255, int(c / step + nudge) * step) for c in self.px[x, y])
        return self.img.resize((W * SCALE, H * SCALE), Image.NEAREST)


def paint(dark):
    s = Scroll(dark)
    far = rgb(s.p["far"])
    edge = lambda y: 352 + 26 * math.sin(y / 37) - (y - 220) * .16
    top = lambda x: 226 - max(0, x - 440) * .34 - 9 * math.exp(-((x - 372) / 26) ** 2)
    s.sky()
    s.orb(214, 160, 30)
    s.mountain([(66, 34, 30), (118, 22, 34), (330, 20, 26)], HORIZON, far, .6, 5, .55)
    s.sea(214)
    s.mountain([(150, 30, 19), (176, 17, 22)], HORIZON + 22, rgb(s.p["ink"]), .75, 12, .55, True)
    s.mountain([(470, 118, 46), (556, 158, 52)], 262, far, .95, 21, .6, True)
    s.cliff(edge, top)
    s.surf(edge)
    for x, size, leaf in [(500, 74, True), (574, 80, True), (462, 60, False), (540, 66, False), (436, 34, True)]:
        s.tree(x, round(top(x)) + 5, size, leaf)
    s.birds()
    s.lord(376, round(top(376)) + 2)
    s.inscription(401, 62, ["东临碣石", "以观沧海"])
    return s.finish()


if __name__ == "__main__":
    os.makedirs(scenes.OUT, exist_ok=True)
    for mode in ["light", "dark"]:
        paint(mode == "dark").save(os.path.join(scenes.OUT, f"sea-{mode}.png"))

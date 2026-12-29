"""Sun Quan at Beigu Tower, watching his fleet on the Yangtze: a blue-green landscape on a 600 by 350 grid."""
import math, os
from PIL import ImageDraw, ImageOps
import scenes, sea

rgb, mix = scenes.rgb, scenes.mix
W, H, HORIZON = sea.W, sea.H, sea.HORIZON
LOOKS = {
    False: dict(sky=("#ecdcb8", "#f8ecd0"), sea=("#dfe6cf", "#8fbcae"), ink="#4b7472", foam="#fbf8e8", orb="#dd6a47",
                glow="#f3c297", rock=("#b9c39a", "#54786a"), far="#5f9c94", leaf=["#e58f8c", "#f3b5a8", "#cf6f74"],
                pine="#3f7560", text="#5a5146", seal="#bf4431", roof="#3f6f6c", tile="#8dbba8", wood="#b5493a", wall="#f0dcae",
                light="#f7e7b8", stone="#d3c9a8", hull="#7a5240", deck="#c98a55", sail="#c2503c", rib="#8f3a32", gold="#d9a441",
                robe="#7d2658", cloak="#a5447c", skin="#e8bd95", beard="#7a3b27", hair="#5c2c20", cap="#2a262f"),
    True: dict(sky=("#0a1420", "#1b3038"), sea=("#203a42", "#0f1f28"), ink="#4f7a7c", foam="#7f9c9c", orb="#b3a785",
               glow="#33484c", rock=("#33483f", "#101a1a"), far="#234247", leaf=["#7a3f4c", "#935260", "#5d3240"],
               pine="#1c3a32", text="#93917f", seal="#8e362c", roof="#1b3034", tile="#3c5a58", wood="#6e2d28", wall="#7d5a30",
               light="#c98f45", stone="#3b443f", hull="#2b1f1e", deck="#4d3526", sail="#7c302a", rib="#4f2222", gold="#a8803a",
               robe="#5a1d42", cloak="#74305a", skin="#a5825f", beard="#5a2c1e", hair="#3a1c15", cap="#15121a"),
}


class River(sea.Scroll):
    looks, milky_way = LOOKS, False

    def mirror(self):
        self.img = ImageOps.mirror(self.img)
        self.px, self.draw = self.img.load(), ImageDraw.Draw(self.img)

    def stars(self):
        for _ in range(170):
            self.blend(self.rnd.randrange(W), self.rnd.random() ** 1.4 * 150, rgb("#a9b8bd"), self.rnd.random())

    def tower(self, cx, base):
        """Three storeys under upturned eaves, on a stone terrace."""
        p, d = self.p, self.draw
        dark = mix(rgb(p["wood"]), (0, 0, 0), .4)
        d.rectangle((cx - 50, base - 9, cx + 50, base + 8), p["stone"])
        for x in range(cx - 50, cx + 51, 10):
            d.line((x, base - 5, x, base + 8), mix(rgb(p["stone"]), (0, 0, 0), .16))
        d.line((cx - 50, base - 9, cx + 50, base - 9), mix(rgb(p["stone"]), (255, 255, 255), .2 if not self.dark else .05))
        y = base - 10
        for half, tall in [(35, 25), (27, 22), (19, 20)]:
            d.rectangle((cx - half, y - tall, cx + half, y), p["wall"])
            step = half * 2 // 5
            for i in range(6):
                x = cx - half + i * half * 2 // 5
                d.rectangle((x - 1, y - tall, x + 1, y), p["wood"])
                if i < 5:  # paper windows, lit from inside
                    d.rectangle((x + 3, y - tall + 6, x + step - 3, y - 7), p["light"])
                    d.line((x + step // 2, y - tall + 6, x + step // 2, y - 7), dark)
            d.line((cx - half - 5, y - 5, cx + half + 5, y - 5), p["wood"])  # balustrade
            for x in range(cx - half - 5, cx + half + 6, 4):
                d.line((x, y - 5, x, y), p["wood"])
            eave = y - tall
            reach = half + 16
            for x in range(-reach, reach + 1):  # a sagging roof with lifted corners
                t = abs(x) / reach
                low = eave + 2 - round(9 * t ** 4)
                high = eave - round(12 * (1 - t) ** 1.7) - round(7 * t ** 4) - 1
                d.line((cx + x, high, cx + x, low), p["roof"] if x % 4 else p["tile"])
                d.point((cx + x, high), p["tile"])
                d.point((cx + x, low), p["gold"])
            for side in (-1, 1):  # lanterns
                lx = cx + side * (reach - 5)
                d.rectangle((lx - 1, eave, lx + 1, eave + 4), "#e0653a" if not self.dark else "#d9803c")
            y = eave - 10
        d.polygon([(cx - 14, y + 1), (cx + 14, y + 1), (cx + 3, y - 9), (cx - 3, y - 9)], p["roof"])
        d.line((cx, y - 18, cx, y - 9), p["gold"], 2)
        d.ellipse((cx - 2, y - 15, cx + 3, y - 11), p["gold"])

    def lord(self, x, y):
        """Sun Quan from the side: tall black crown, auburn beard, plum robe, a bow on his back."""
        p, d = self.p, self.draw
        q = lambda pts: [(x + a, y + b) for a, b in pts]
        d.polygon(q([(0, -33), (9, -31), (17, -22), (25, -14), (21, -9), (26, -3), (12, -1), (4, -12)]), p["cloak"])
        d.line(q([(6, -28), (13, -16), (19, -9)]), mix(rgb(p["cloak"]), (0, 0, 0), .35))
        d.arc((x + 2, y - 38, x + 18, y - 6), -80, 95, p["gold"])  # bow
        d.line(q([(11, -38), (9, -6)]), p["stone"])
        d.polygon(q([(-6, -31), (5, -32), (8, -14), (10, 0), (-8, 0), (-6, -14)]), p["robe"])
        d.line(q([(-6, -17), (8, -17)]), p["gold"], 2)
        d.line(q([(-3, -30), (-2, -18)]), p["gold"])
        d.line(q([(-7, 0), (10, 0)]), p["gold"])
        d.polygon(q([(-5, -29), (1, -28), (-6, -23), (-15, -24), (-15, -27)]), p["robe"])  # arm raised to the fleet
        d.rectangle((x - 18, y - 27, x - 16, y - 25), p["skin"])
        d.rectangle((x - 6, y - 41, x + 3, y - 33), p["skin"])
        d.polygon(q([(-7, -36), (0, -35), (2, -38), (3, -33), (0, -28), (-5, -26), (-7, -29)]), p["beard"])
        d.line(q([(-6, -39), (-4, -39)]), p["hair"])
        d.point((x - 5, y - 38), "#2f7a68" if not self.dark else "#3f8a78")
        d.polygon(q([(-6, -42), (3, -43), (5, -40), (4, -33), (2, -33), (1, -40), (-6, -41)]), p["hair"])
        d.polygon(q([(-4, -43), (3, -43), (4, -47), (2, -48), (2, -52), (-4, -52)]), p["cap"])
        d.line(q([(-4, -43), (3, -43)]), p["gold"])
        d.line(q([(-3, -49), (-3, -44)]), p["gold"])

    def ship(self, x, y, s, way=1):
        """A towered warship: walled decks, a battened red sail and a pennant. (x, y) is its waterline."""
        p, d = self.p, self.draw
        q = lambda pts: [(x + way * a * s, y + b * s) for a, b in pts]
        box = lambda a, b, c, e: (*[min(x + way * a * s, x + way * c * s), y + b * s], *[max(x + way * a * s, x + way * c * s), y + e * s])
        for i in range(int(13 * s)):  # reflection
            reach = (30 - i / s) * s
            for k in range(int(-reach), int(reach)):
                if self.n.fbm(k / 7, i * 1.7) > .42:
                    self.blend(x + k, y + i, rgb(p["hull"]), .42 * (1 - i / (13 * s)))
        d.line(q([(4, -8), (4, -64)]), p["hull"], max(1, round(1.6 * s)))
        d.polygon(q([(-1, -58), (24, -53), (28, -38), (26, -19), (-1, -20)]), p["sail"])
        for b in range(-52, -20, 6):
            d.line(q([(-1, b), (26, b + 2)]), p["rib"])
        d.polygon(q([(4, -66), (-13, -64), (-8, -61), (-13, -59), (4, -60)]), p["gold"])
        d.rectangle(box(-22, -17, 14, -8), p["deck"])
        d.rectangle(box(-18, -25, -2, -17), p["deck"])
        d.polygon(q([(-23, -25), (-10, -31), (3, -25)]), p["roof"])
        for a in range(-20, 14, 6):
            d.rectangle(box(a, -14, a + 2, -11), p["light"])
            d.rectangle(box(a, -20 if a > -2 else -17, a + 3, -17), p["deck"])
        for a in (-15, -8):
            d.rectangle(box(a, -23, a + 3, -20), p["light"])
        d.polygon(q([(-33, -13), (-26, -9), (24, -9), (35, -16), (29, -3), (22, 0), (-24, 0), (-30, -5)]), p["hull"])
        d.line(q([(-31, -10), (-26, -7), (25, -7), (32, -12)]), p["gold"])
        for a in range(-20, 20, 5):
            d.line(q([(a, -3), (a - 5, 4)]), p["deck"])
        for k in range(-30, 33, 2):  # foam along the hull
            self.blend(x + k * s, y + (1 if k % 4 else 0), rgb(p["foam"]), .7)
        if self.dark:
            for a in (-19, -7, 5):
                for i in range(int(22 * s)):
                    if self.rnd.random() < .55:
                        for k in range(2):
                            self.blend(x + way * a * s + self.rnd.randrange(-2, 3) + k, y + 2 + i, rgb(p["light"]), .75 * (1 - i / (22 * s)))


def paint(dark):
    s = River(dark)
    far = rgb(s.p["far"])
    # The bluff is painted on the right, like the one in sea.py, then the sheet is turned over.
    edge = lambda y: 366 + 20 * math.sin(y / 33 + 1) - (y - 220) * .2
    top = lambda x: 228 - max(0, x - 525) * .5 - 5 * math.exp(-((x - 388) / 22) ** 2)
    s.sky()
    if dark:
        s.stars()
    s.orb(150, 100, 21)
    if dark:  # a crescent
        for y in range(76, 124):
            for x in range(126, 176):
                if math.hypot(x - 158, y - 95) < 19:
                    s.px[x, y] = mix(mix(*map(rgb, s.p["sky"]), .5), rgb(s.p["glow"]), max(0, .55 - max(math.hypot(x - 150, y - 100) - 21, 0) / 21 * .3))
    s.mountain([(30, 74, 34), (92, 54, 30), (250, 48, 36), (322, 66, 40)], HORIZON, far, .5, 5, .8, True)
    s.mountain([(-6, 50, 40), (58, 36, 26), (206, 26, 30), (290, 38, 26), (150, 15, 24)], HORIZON, far, .95, 9, .7, True)
    s.sea(150)
    s.cliff(edge, top)
    s.surf(edge)
    for x, size, leaf in [(560, 74, False), (588, 64, True), (530, 46, True)]:
        s.tree(x, round(top(x)) + 5, size, leaf)
    s.tower(462, 226)
    s.tree(414, 230, 34, True)
    s.lord(388, round(top(388)) + 2)
    s.mirror()
    for x, y, size, way in [(312, 191, .32, 1), (398, 188, .28, 1), (516, 190, .34, 1), (428, 206, .55, 1), (552, 232, .8, 1), (350, 232, .95, 1), (474, 272, 1.25, 1)]:
        s.ship(x, y, size, way)
    s.draw.line([(330, 118), (335, 121), (341, 117)], s.p["ink"])
    for x, y, r in [(352, 110, 5), (366, 122, 4), (380, 113, 5), (318, 130, 4)]:
        s.draw.line([(x - r, y - r // 2), (x, y), (x + r, y - r // 2 - 1)], s.p["ink"])
    s.inscription(268, 62, ["不尽长江", "滚滚流"], "权")
    return s.finish()


if __name__ == "__main__":
    os.makedirs(scenes.OUT, exist_ok=True)
    for mode in ["light", "dark"]:
        paint(mode == "dark").save(os.path.join(scenes.OUT, f"river-{mode}.png"))

"""The Han realm, 219, after the fall of Shangyong. Run with Python 3 and Pillow, no downloads."""
from pathlib import Path
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageColor, ImageFilter
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "backgrounds" / "three-kingdoms"
CAMPS = {"liubei": "蜀", "caocao": "魏", "sunquan": "吴"}
W,H,SCALE = 300,175,8
# Approximate seats, longitude east, latitude north, political alignment.
# After Liu Bei takes Hanzhong, before the autumn fighting around Fan and
# Lü Meng's seizure of Jiangling. The three names denote camps, not state titles.
# Where a commandery is divided we plot a specific seat, not the whole region.
CITIES = {
    "洛阳": (112.62,34.73,"魏"), "长安": (108.89,34.34,"魏"),
    "许昌": (113.87,34.03,"魏"), "邺": (114.62,36.28,"魏"),
    "陈留": (114.53,34.68,"魏"), "濮阳": (115.02,35.71,"魏"),
    "蓟": (116.35,39.90,"魏"), "晋阳": (112.48,37.74,"魏"),
    "平原": (116.45,37.17,"魏"), "北海": (118.49,36.70,"魏"),
    "下邳": (117.97,34.10,"魏"), "小沛": (116.94,34.73,"魏"),
    "寿春": (116.78,32.58,"魏"), "汝南": (114.36,33.00,"魏"),
    "宛": (112.53,33.00,"魏"),
    "襄阳": (112.14,32.01,"魏"), "天水": (105.34,34.75,"魏"),
    "武威": (102.64,37.93,"魏"), "金城": (103.34,36.11,"魏"),
    "合肥": (117.27,31.87,"魏"),
    "汉中": (106.94,33.07,"蜀"), "成都": (104.06,30.67,"蜀"),
    "梓潼": (105.16,31.64,"蜀"), "江州": (106.57,29.56,"蜀"),
    "鱼复": (109.55,31.02,"蜀"), "江陵": (112.19,30.35,"蜀"),
    "武陵": (111.69,29.04,"蜀"), "零陵": (111.61,26.43,"蜀"),
    "滇池": (102.75,24.67,"蜀"), "上庸": (110.23,32.23,"蜀"),
    "长沙": (112.98,28.20,"吴"), "桂阳": (113.02,25.80,"吴"),
    "江夏": (114.89,30.39,"吴"),  # E county, in Sun’s southern Jiangxia.
    "建业": (118.78,32.06,"吴"), "吴": (120.62,31.30,"吴"),
    "会稽": (120.58,30.00,"吴"), "柴桑": (115.87,29.67,"吴"),
    "庐江": (116.58,30.63,"吴"),  # Wan, not Cao's northern Lujiang.
    "豫章": (115.89,28.68,"吴"), "番禺": (113.27,23.13,"吴"),
    "苍梧": (111.31,23.47,"吴"),
    "交趾": (105.96,21.05,"吴"),  # Shi Xie's allegiance, local autonomy.
}
# Keep the order of each congested line of forts.
NUDGE = {"宛":(0,-1),"襄阳":(0,1),"濮阳":(4,0),
         "陈留":(3,0),"上庸":(-2,-1),"长沙":(1,1),"寿春":(-2,-1),"合肥":(1,1),"汝南":(1,2),"吴":(1,-1),"豫章":(-1,2),"庐江":(2,0)}
ROADS = [
    "武威 金城 天水 长安 洛阳 陈留 濮阳 邺 晋阳", "晋阳 蓟 平原 北海",
    "邺 平原 濮阳 小沛 下邳 寿春 合肥 建业 吴 会稽", "邺 洛阳 许昌 陈留",
    "许昌 汝南 寿春","洛阳 宛 襄阳 江陵 武陵 长沙 桂阳 番禺",
    "长安 宛 汝南","天水 汉中 梓潼 成都 江州 鱼复 江陵 江夏 柴桑 建业",
    "长安 汉中 上庸 襄阳 江夏 庐江 合肥","梓潼 江州","长沙 柴桑 豫章",
    "武陵 零陵 桂阳","成都 滇池","零陵 苍梧 番禺","苍梧 交趾","江陵 长沙",
]
# Schematic pre-modern coastline. The Huai still has its own sea outlet.
COAST = [(121.9,44),(121.9,40.9),(122.2,40.4),(121.4,39.6),
 (121.1,38.8),(121.7,38.9),(123.2,39.6),(124.3,39.9),(125.8,40),(125.1,38.95),(125.8,38.1),(126.6,37.6),(126.5,36.8),(126.9,35.1),(127.1,34.6),(130,35),(130,44)]
MAIN = [(89,45),(121.9,45),(121.9,40.9),(120.7,40.7),(119.6,39.96),
 (118.9,39.2),(117.8,39.1),(117.55,38.6),(118,38.0),(118.8,37.5),
 (119.2,37.15),(120,37.15),(120.35,37.7),(121.5,37.5),(122.6,37.45),
 (122.45,36.85),(121.1,36.65),(120.65,36.1),(119.8,35.8),(119.16,34.7),
 (119.35,33.8),(119.95,32.95),(120.75,32.4),(121.52,31.55),
 (121.42,30.87),(120.3,30.39),(121.85,30.02),(121.55,29.45),(121.93,29.2),
 (121.45,28.8),(121.63,28.4),(120.72,27.83),(120.28,27.0),(119.6,26.7),
 (119.78,26.1),(119.25,25.85),(119.52,25.45),(118.59,24.91),(118.1,24.42),
 (117.47,23.84),(116.6,23.35),(115.5,22.82),(114.6,22.71),(114.2,22.32),
 (113.75,22.58),(113.5,22.18),(112.55,21.87),(110.55,21.36),(110.38,20.3),
 (109.88,20.29),(109.83,21.37),(108.65,21.6),(107.65,21.4),(106.8,20.9),
 (106.0,19.92),(105.64,18.83),(106.9,17),(89,17)]
ISLANDS = [
 [(110.6,20.05),(111,19.65),(110.51,18.72),(109.51,18.23),(108.7,18.63),(108.8,19.49),(109.7,19.98)],
 [(121.6,25.25),(122,25),(121.56,23.62),(120.84,21.96),(120.18,22.85),(120.12,23.7),(120.61,24.47)],
 [(122.1,30.36),(122.35,30.22),(122.12,30.02)],
]
YELLOW = [(93.5,34.3),(94.6,34.7),(95.4,34.4),(96,35),(99,34.8),(101.5,33.65),(102.5,34.1),(100.7,35.75),
 (102.1,36.1),(103.1,35.8),(103.8,36.1),(103.4,36.9),(104.9,37.45),
 (106,37.8),(106.65,39.2),(106.75,40.4),(107.7,40.96),(109.9,40.6),
 (111.3,40.28),(111.1,39.5),(110.7,38.7),(110.85,37.7),(110.42,36.5),
 (110.58,35.7),(110.25,34.62),(111.15,34.86),(112.6,34.94),(113.7,34.92),
 (114.5,35.2),(115.1,35.55),(115.9,36.14),(116.6,36.82),(117.62,37.18),(118.6,37.64)]
YANGTZE = [(91.3,33.4),(93.1,34.05),(94.8,33.6),(96,33),(98.6,30.1),(99.5,27.8),(100,26.92),(100.45,27.7),
 (101.5,26.6),(102.24,26.68),(102.96,26.25),(103.6,28.15),(104.6,28.76),
 (105.45,28.86),(106.57,29.56),(107.4,29.7),(108.4,30.8),(109.6,31.02),
 (110.5,31.02),(111.3,30.7),(111.65,30.4),(112.55,30.2),(112.8,29.7),
 (113.15,29.48),(113.55,30.1),(114.3,30.57),(114.95,30.38),(115.42,29.85),
 (116.16,29.74),(117,30.4),(117.8,30.9),(118.4,31.38),(118.8,32.04),
 (119.38,32.25),(120.3,31.95),(121.61,31.62)]
HAN = [(106.25,33.17),(107.2,33.07),(108.95,32.7),(110.2,32.98),
       (111.5,32.55),(112.15,32.08),(112.7,31.18),(113.2,30.53),(114.35,30.6)]
TRIBUTARIES = [
 [(103.5,31.83),(103.7,30.9),(103.8,29.56),(104.6,28.76)],
 [(106.1,33.8),(105.8,32.4),(106.1,31.35),(106.57,29.56)],
 [(104.2,34.9),(105.72,34.6),(107.2,34.37),(109.2,34.4),(110.25,34.62)],
 [(112.48,37.74),(111.6,36.3),(111.4,35.52),(110.5,35.3)],
 [(113.4,32.43),(114.8,32.3),(116.3,32.8),(117.4,32.92),(118.75,33.5),(119.6,33.72)],
 [(111.5,25.6),(112.62,26.9),(112.97,28.16),(112.7,29.04)],
 [(115,25.84),(115.88,27.4),(115.89,28.66),(116.2,29.72)],
 [(106.3,24),(108.55,23.3),(110,23.58),(111.3,23.5),(112.4,23.13),(113.5,22.5)],
 [(118.4,29.7),(119.4,29.51),(120.45,30.35)],
]
LAKES = [
 [(112.0,29.62),(112.63,29.45),(113.2,29.58),(113,28.9),(112.53,28.64),(112.4,29.13),(111.85,29.19)],
 [(116.15,29.8),(116.5,29.19),(116.8,28.9),(116.15,28.65),(115.92,29.1)],
 [(120,31.5),(120.44,31.32),(120.32,30.98),(119.91,31.13)],
]
RIDGES = [
 [(96,37.8),(99,38.3),(102,37.3),(104,36.8)], # Qilian
 [(96,34),(99,32),(100,29),(99,25),(98,22)], # Hengduan
 [(99,35),(101,32),(102,29),(101,27)],[(101,34),(103.5,31.5),(103,29)],
 [(104,33.7),(106.5,33.9),(108,33.7),(110.4,33.55),(111.7,33.4)], # Qinling
 [(106.7,32.32),(108.7,31.96),(110.2,31.4)],
 [(112.8,40),(113.6,38.6),(113.9,37.2),(113.43,36.1),(112.46,35.45)], # Taihang
 [(110,40.95),(113.4,41.15),(116.2,40.55),(119.2,40.58)],
 [(103,26.5),(106,27),(108,26.25),(110,27.93)],
 [(110.5,24.9),(112.42,25.15),(115.82,24.8)],
 [(118.16,29.6),(117.25,27.4),(116.1,25.6)],[(119.85,28.3),(118.75,26.2)],
 [(107.15,28.52),(109.15,29.57),(110.2,30.44)],[(116.75,36),(118.2,36.1)],
]


def point(lon,lat):
    return round(53+(lon-100)*8.95),round(7+(42-lat)*7.15)


def project(line):
    return [point(*v) for v in line]


def city(name):
    x,y=point(*CITIES[name][:2])
    dx,dy=NUDGE.get(name,(0,0))
    return x+dx,y+dy


def blend(a,b,t):
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))


def rgb(c):
    return ImageColor.getrgb(c)


def seal_font():
    for path in ["/System/Library/Fonts/STHeiti Medium.ttc",
                 "/System/Library/Fonts/Hiragino Sans GB.ttc",
                 "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]:
        if Path(path).exists():
            return ImageFont.truetype(path,12)
    raise RuntimeError("A Chinese font is needed for the date seal")


def curve(points):
    """Curve road segments around a valley midpoint, continuous at passes."""
    controls=[points[0]]
    for (x,y),(u,v) in zip(points,points[1:]):
        bend=.12*math.sin(.29*x+.18*y)
        controls.extend([((x+u)/2-(v-y)*bend,(y+v)/2+(u-x)*bend),(u,v)])
    result=[points[0]]
    for i in range(1,len(controls)-1):
        a,b,c=controls[i-1:i+2]
        start=a if i==1 else tuple((m+n)/2 for m,n in zip(a,b))
        end=c if i==len(controls)-2 else tuple((m+n)/2 for m,n in zip(b,c))
        for step in range(1,13):
            t=step/12
            result.append(tuple(round((1-t)**2*m+2*t*(1-t)*n+t*t*o)
                                for m,n,o in zip(start,b,end)))
    return result


@lru_cache(maxsize=1)
def heights():
    """Schematic elevation field constrained by ranges, basins and valleys."""
    def field():
        return Image.new("L",(W,H))
    mass=field()
    d=ImageDraw.Draw(mass)
    d.polygon(project([(90,39),(98,38),(103,36),(104,31),(102,27),
                       (101,22),(94,21),(90,26)]),222)
    d.polygon(project([(97,29),(105,29),(109,30),(112,26),(111,23),
                       (105,21),(102,18),(97,19)]),158)
    d.polygon(project([(108,26),(113,27),(120,31),(120,26),(116,23),(110,23)]),106)
    d.polygon(project([(103,36),(108,39),(112,40),(113,36),(108,35)]),88)
    mass=mass.filter(ImageFilter.GaussianBlur(6))
    ranges=field()
    d=ImageDraw.Draw(ranges)
    for chain in RIDGES:
        d.line(project(chain),235,width=5,joint="curve")
    for chain in [[(103.5,31),(104.6,32.4),(106,32.9),(107.8,32.1)],
                  [(103,29.3),(105.2,28.1),(107,28.5),(109,30)],
                  [(98,36),(101,34),(101.8,32),(102.4,28.2)],
                  [(104,35.2),(106.8,36.3),(109.2,36.5)],
                  [(110,31),(111.5,31.7),(112,32.5)],
                  [(112.4,26.2),(114,27.5),(114.4,29.5)],
                  [(104,25),(107,26.3),(109,27.4)]]:
        d.line(project(chain),190,width=4,joint="curve")
    spine=ranges.filter(ImageFilter.GaussianBlur(1.7))
    skirt=ranges.filter(ImageFilter.GaussianBlur(5))
    low=field()
    d=ImageDraw.Draw(low)
    for lon,lat,rx,ry in [(105.45,30.54,15,10),(114.7,30.24,21,7),(116.65,35.2,20,13),
                          (117.55,38.35,19,10),(119.5,31.85,16,8),(112.7,29.22,8,6)]:
        x,y=point(lon,lat)
        d.ellipse((x-rx,y-ry,x+rx,y+ry),245)
    low=low.filter(ImageFilter.GaussianBlur(3))
    gorge=field()
    d=ImageDraw.Draw(gorge)
    for chain in [YELLOW,YANGTZE,HAN,*TRIBUTARIES]:
        d.line(project(chain),215,width=2)
    gorge=gorge.filter(ImageFilter.GaussianBlur(1.35))
    rng=random.Random(1919)
    def noise(scale):
        w,h=W//scale+2,H//scale+2
        tile=Image.frombytes("L",(w,h),bytes(rng.randrange(256) for _ in range(w*h)))
        return tile.resize((W,H),Image.BICUBIC)
    broad,medium,fine=noise(10),noise(5),noise(3)
    height=field()
    for y in range(H):
        for x in range(W):
            pos=x,y
            a,b,c=[layer.getpixel(pos)/255 for layer in (broad,medium,fine)]
            u=max(0,min(W-1,round(x+4*(a-.5)+1.7*(c-.5))))
            v=max(0,min(H-1,round(y+4*(b-.5)+1.5*(a-.5))))
            bed=mass.getpixel(pos)*.62+skirt.getpixel((u,v))*.76+spine.getpixel((u,v))*.42
            rugged=.42+.33*(1-abs(2*a-1))+.24*(1-abs(2*b-1))+.18*(1-abs(2*c-1))
            flat=(1-low.getpixel(pos)/265)*(1-gorge.getpixel(pos)/284)
            height.putpixel(pos,round(min(250,bed*rugged*flat)))
    return height


def relief(img,mask,land,night):
    """Shade the northwest slopes and progressively darken the high country."""
    h=heights()
    high=rgb("#17232f" if night else "#a9af8c")
    shadow=rgb("#08121e" if night else "#677d68")
    sun=rgb("#446279" if night else "#f9eac6")
    for y in range(1,H-1):
        for x in range(1,W-1):
            if not mask.getpixel((x,y)) or img.getpixel((x,y))!=land:
                continue
            z=h.getpixel((x,y))
            slope=h.getpixel((x+1,y+1))-h.getpixel((x-1,y-1))
            base=blend(land,high,min(1,z/156))
            light=round(10*math.tanh(slope/61))/10
            pigment=blend(base,sun if light>0 else shadow,abs(light)*.77)
            img.putpixel((x,y),pigment)


def draw_map(night, lord):
    rng=random.Random(219)
    def tone(day,dark):
        return rgb("#"+(dark if night else day))
    land=tone("e8d7b1","1b2a38")
    sea=tone("98b7b1","081424")
    coast=tone("668d89","3b5e71")
    river=tone("56848b","618da4")
    light=tone("f3e4ba","314a5c")
    road=tone("fff4d5","6f766c")
    img=Image.new("RGB",(W,H),sea)
    mask=Image.new("1",(W,H))
    d=ImageDraw.Draw(img)
    m=ImageDraw.Draw(mask)
    for shape in [MAIN,COAST,*ISLANDS]:
        pts=project(shape)
        d.line(pts+[pts[0]],fill=blend(sea,light,.38),width=5)
        m.polygon(pts,1)
    img.paste(land,mask=mask)
    for shape in [MAIN,COAST,*ISLANDS]:
        pts=project(shape)
        d.line(pts[1:-1] if shape is COAST else pts[2:] if shape is MAIN else pts+[pts[0]],fill=coast)
    relief(img,mask,land,night)
    for _ in range(230):
        x,y=rng.randrange(W),rng.randrange(H)
        if not mask.getpixel((x,y)):
            for j in range(rng.randint(2,8)):
                if x+j<W and not mask.getpixel((x+j,y)):
                    img.putpixel((x+j,y),blend(sea,coast,.34))
    # Roads bend around the upper Han valley and the southern mountains.
    passes = {
        ("成都","滇池"):[(103.5,29.6),(102.3,28.1),(102.7,26.6)],
        ("苍梧","交趾"):[(109.2,23.2),(108.3,22.8),(106.8,22.3)],
        ("长安","汉中"):[(107.6,34.25),(107.4,33.6)],
        ("长安","宛"):[(110.1,33.85),(111.3,33.4)],
        ("蓟","平原"):[(116.7,38.6)],
        ("桂阳","番禺"):[(113.6,24.8),(113.4,24.1)],
    }
    for chain in ROADS:
        places=chain.split()
        for start,end in zip(places,places[1:]):
            via=project(passes.get((start,end),[]))
            points=[city(start),*via,city(end)]
            path=curve(points)
            d.line(path,road)
    for pts in TRIBUTARIES:
        d.line(project(pts),blend(river,land,.34))
    for pts in [YELLOW,YANGTZE,HAN]:
        path=project(pts)
        # Let the upper Yellow River disappear into the high country before
        # the hairpin near the eastern edge of the plateau.
        fade_start,fade_end=(72,100) if pts is YELLOW else (44,92)
        for a,b in zip(path,path[1:]):
            if min(a[0],b[0])>=fade_end:
                d.line([a,b],blend(land,river,.56),width=2)
                d.line([a,b],river)
                continue
            length=max(abs(a[0]-b[0]),abs(a[1]-b[1]),1)
            for k in range(length):
                pos=blend(a,b,k/length)
                strength=max(0,min(1,(pos[0]-fade_start)/(fade_end-fade_start)))
                if strength:
                    img.putpixel(pos,blend(img.getpixel(pos),river,strength))
    for lake in LAKES:
        d.polygon(project(lake),river)
    # A shared five-pixel wall and a single gate. Hue carries allegiance.
    inks={"魏":tone("4a6c96","537ba9"),"蜀":tone("236744","38855f"),"吴":tone("ae5244","b6584b")}
    selected=CAMPS[lord]
    inks[selected]={
        "魏":tone("458bc8","70aaf0"),
        "蜀":tone("218255","50bc85"),
        "吴":tone("de684b","f47b59"),
    }[selected]
    for name,(_,_,owner) in CITIES.items():
        x,y=city(name)
        ink=inks[owner]
        d.rectangle((x-2,y-2,x+2,y+2),ink)
        d.line((x-1,y-2,x+1,y-2),blend(ink,light,.32))
        d.line((x,y+1,x,y+2),tone("fff4c8","e7ad61") if owner==selected else tone("e6d6af","c98751"))
    # A dated vermilion seal in the open water, away from the coast.
    seal=tone("c1967c","513738")
    d.rectangle((264,131,291,158),outline=seal)
    font=seal_font()
    for i,ch in enumerate("建安廿四"):
        d.text((278-(i//2)*12,133+i%2*12),ch,font=font,anchor="lt",fill=seal)
    return img.resize((W*SCALE,H*SCALE),Image.NEAREST)


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    for lord in CAMPS:
        for mode in ("light","dark"):
            image=draw_map(mode=="dark",lord)
            image.save(OUT/f"map-{lord}-{mode}.png")
            if lord=="liubei" and mode=="light":
                image.resize((600,350),Image.NEAREST).save(ROOT/"docs/map.png")

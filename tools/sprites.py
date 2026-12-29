"""Fixed 24px figures for the six backdrops, and 16px space emblems."""
import os
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
O = "#2a1e18"

# Store only the figures present on the riverbank. Keep their pixel grids
# independent of portraits so a sidebar redraw cannot change a backdrop.
FIGURES = {
    "zhangfei": ([
        ".........ooooo.....ooo..",
        "........oPPPPPo...ooaoo.",
        "........oPPPPPo...oowaoo",
        "......oooPPPPPooo..ooaoo",
        ".....ohhhhhhhhhhho.oowao",
        "....ohhhhhhhhhhhhhoowaoo",
        "....ohhssssssssshhoowaoo",
        "....ohsskksskkssshowaoo.",
        "....ohsweesssweeshowaoo.",
        "...osssweesssweesssowaoo",
        "...ossswwhhhhwwwsssowaoo",
        "...ohhhhhshmhhhhhhhotoo.",
        "..oohhhhhhhhhhhhhoootoo.",
        ".oThThhhhhhhhhhhhhTotoo.",
        ".oThTThhhhhhhhhhhhTotoo.",
        ".oCssCohhhhhhhhhoCsotoo.",
        ".oCssCoCCChhhCCCoCsotoo.",
        "..ooCokkkkyyykkkkoCotoo.",
        "...oCokkkkyyykkkkoCotoo.",
        "...oCoCCCCTCTCCCCoCotoo.",
        "...oCCCCCTCCCTCCCCCotoo.",
        "....oooaaakooaaakoootoo.",
        "......okkkkookkkkoootoo.",
        ".......oooo..oooo..ooo..",
    ], {
        "C": "#5f6a70",
        "T": "#97a3a8",
        "a": "#a4bed0",
        "e": "#191520",
        "h": "#21202c",
        "k": "#1b1b1b",
        "m": "#b4574a",
        "o": "#2a1e18",
        "s": "#b56a4e",
        "t": "#91502b",
        "w": "#fff9e7",
        "y": "#ffc740",
        "P": "#565b7c",
    }),
    "guanyu": ([
        ".....................ooo",
        "........ooooooo.....ooao",
        "......ooCCCCCCCoo..ooawo",
        ".....oCCCCCCCCCCCoooaawo",
        "...ooCCCCCCCCCTTTooaaawo",
        "..oCCCCCTTTTTTCCCoaaaawo",
        ".oCCCCCTsssssskksoagaawo",
        "..ooCCCskksskksssoagaawo",
        "...oChsseesssseeshoagawo",
        "..oCsssseesssseessoagwoo",
        "...ossssshhhhsssssoawaoo",
        "....ohshhsmmmhhhsoyyyyoo",
        "....ooohhhhhhhhhooootoo.",
        "...oTTThhhhhhhhhTTootoo.",
        "...oTTThhhzhhhhhTTootoo.",
        "...oCssChhzhhhhCssootoo.",
        "...oCssChhzhhhhCssootoo.",
        "...oCokkhhzhhhhkkoCotoo.",
        "...oCokkhhzhhhhkkoCotoo.",
        "...oCoCChChhhhhCCoCotoo.",
        "...oCCCCCThhhThCCCCotoo.",
        "....oooaaakohaaakoootoo.",
        "......okkkkookkkkoootoo.",
        ".......oooo..oooo..ooo..",
    ], {
        "C": "#1f625c",
        "T": "#46988a",
        "a": "#a4bed0",
        "e": "#191520",
        "g": "#489456",
        "h": "#21202c",
        "k": "#1b1b1b",
        "m": "#b4574a",
        "o": "#2a1e18",
        "s": "#d0603f",
        "t": "#91502b",
        "w": "#fff9e7",
        "y": "#ffc740",
        "z": "#77756e",
    }),
    "liubei": ([
        "........ooooooo.........",
        "........oPPQPPo.........",
        ".o......oPPQPPo......o..",
        "ooo...oohPPPPPhoo...ooo.",
        "oaoo.ohhhhhhhhhhho.ooaoo",
        "oawoohhhhhhhhhhhhhoowaoo",
        "oawoohhssssssssshhoowaoo",
        "oawoohsskksskkssshoowaoo",
        "oawoohsseesssseeshoowaoo",
        "oawosssseesssseesssowaoo",
        "oawossssshhhhssssssowaoo",
        "oawossshhsmmmhhhsssowaoo",
        "oawoosoohhhhhhhoosoowaoo",
        "yyyyyoTTThhhhhTTToyyyyyo",
        "ootooTTTTThhhTTTTTootooo",
        "ootoCssCCTCCCTCCssootoo.",
        "ootoCssCCCTCTCCCssootoo.",
        "ootoCokkkkyyykkkkoCotoo.",
        "ootoCokkkkyyykkkkoCotoo.",
        ".oooCoCCCCTCTCCCCoCooo..",
        "..ooCCCCCTCCCTCCCCCoo...",
        "....oooaaakooaaakoo.....",
        "......okkkkookkkko......",
        ".......oooo..oooo.......",
    ], {
        "C": "#8f9a62",
        "T": "#5d6b43",
        "a": "#a4bed0",
        "e": "#191520",
        "h": "#21202c",
        "k": "#1b1b1b",
        "m": "#b4574a",
        "o": "#2a1e18",
        "r": "#e53d29",
        "s": "#f4cfa6",
        "t": "#91502b",
        "w": "#fff9e7",
        "y": "#ffc740",
        "P": "#83304c",
        "Q": "#a94d68",
    }),
    "zhugeliang": ([
        ".......ooooooooo........",
        "......oQQQQQQQQQo.......",
        "......oQQQQQQQQQo.......",
        ".....oPPPPQPPQPPPo......",
        ".....oPPPPQPQPQQQoo..o.o",
        "....oPPPwwwwwwPoPhoooooo",
        "...oPwwwssssssowoowoowow",
        "..oPohsskksskkowoowoowow",
        "..oPohsseesssowwwwwwwwww",
        "..oPsssseesssoawwawwawaw",
        ".oPossssshhhhsoawawwaaww",
        ".oPoohshhsmmmhhoaawaawwo",
        ".oPoooohhhhhhhhhoaaawwoo",
        ".oCoTTTThhhhhhhTowawwoo.",
        "..ooTTTThhhhhhhTTowwoo..",
        "...oCssChhhhhhhCsotoo...",
        "...oCssCCChhhCCCotoo....",
        "...oCokkkkyyykkkotoo....",
        "...oCokkkkyyykkkkoCo....",
        "...oCoCCCCTCTCCCCoCo....",
        "...oCCCCCTCCCTCCCCCo....",
        "....oooaaakooaaakoo.....",
        "......okkkkookkkko......",
        ".......oooo..oooo.......",
    ], {
        "C": "#fff9df",
        "T": "#6b4c9c",
        "a": "#a4bed0",
        "e": "#191520",
        "h": "#21202c",
        "k": "#1b1b1b",
        "m": "#b4574a",
        "o": "#2a1e18",
        "s": "#f4cfa6",
        "t": "#91502b",
        "w": "#fff9e7",
        "y": "#ffc740",
        "P": "#2f7f80",
        "Q": "#1f5a5e",
    }),
    "dianwei": ([
        ".ooo...............ooo..",
        "oowoo.............oowoo.",
        "oowoo...ooooooo...oowooo",
        "aowoo.oosssssssoo.oowoao",
        "aaawoossSSsssssssoowaaao",
        "aaawohsSssssssssshowaaao",
        "aayyyoskkssssskksoyyyaao",
        "aatoohssskkskkssshootaao",
        "aatoohsseesssseeshootaao",
        "ootosssseesssseesssotooo",
        "ootossssshhhhssssssotoo.",
        "ootoohshhsmmmhhhshootoo.",
        "ootooooohhhhhhhoooootoo.",
        "ootoTTTTThhhhhTTTTTotoo.",
        "ootoTTTTThhhhhTTTTTotoo.",
        "ootossossshhhsssossotoo.",
        "ootossosssssssssossotoo.",
        "ootoCokkkkyyykkkkoCotoo.",
        "ootoCokkkkyyykkkkoCotoo.",
        "ootoCoCCCCTCTCCCCoCotoo.",
        "ootoCCCCCTCCCTCCCCCotoo.",
        "ootooooaaakooaaakoootoo.",
        "ootoo.okkkkookkkkoootoo.",
        ".ooo...oooo..oooo..ooo..",
    ], {
        "C": "#7c2420",
        "S": "#efbe90",
        "T": "#5c6472",
        "a": "#a4bed0",
        "e": "#191520",
        "h": "#21202c",
        "k": "#1b1b1b",
        "m": "#b4574a",
        "o": "#2a1e18",
        "s": "#c98a5e",
        "t": "#91502b",
        "w": "#fff9e7",
        "y": "#ffc740",
    }),
    "zhangliao": ([
        "..ooo...ooooo...........",
        ".oVVVooCrrrCoo..........",
        "oVVVoooCCrrrCCoo.....o..",
        "oVVo.oCCCrrrCCCo....ooo.",
        "oVo.oCCCCyyyCCCCo..ooaoo",
        "oo..oaaaaayyyaaaaoowaooo",
        "....oaassssssssaaoowaoo.",
        "....ohssssssssssshoowaoo",
        "....ohsseesssseeshoowaoo",
        "...osssseesssseesssowaoo",
        "...ossssshhhhhssssowaoo.",
        "....ohhhhhmmmhhhhoowaoo.",
        "....ooohhhhhhhhooooowaoo",
        "...oTTTTTTTTTTTTToyyyyyo",
        "...oTTTTTTTTTTTTTTootooo",
        "...oCssCCTCCCTCCssootoo.",
        "...oCssCCCTCTCCCssootoo.",
        "...oCyykyyyyykyykyyotoo.",
        "...oCookooyyykookoootoo.",
        "...oCyyCyyTCTCyyCyyooo..",
        "...oCCCCCTCCCTCCCCCoo...",
        "....oooaaakooaaakoo.....",
        "......okkkkookkkko......",
        ".......oooo..oooo.......",
    ], {
        "C": "#3c5c8c",
        "T": "#6b479c",
        "V": "#6b479c",
        "a": "#a4bed0",
        "e": "#191520",
        "h": "#21202c",
        "k": "#1b1b1b",
        "m": "#b4574a",
        "o": "#2a1e18",
        "r": "#c24a36",
        "s": "#e2b48c",
        "t": "#91502b",
        "w": "#fff9e7",
        "y": "#ffc740",
    }),
    "simayi": ([
        "......okokokokoko.......",
        "......okkkkkkkkko.......",
        ".......okkyyykko........",
        "......oohhyyyhhoo.......",
        ".....ohhhhhhhhhhho......",
        "....ohhhhhhhhhhhhho.....",
        "....ohhsssssssshhho.....",
        "....ohskksssskkssho.....",
        "....ohswweessswweeo.....",
        "...osssweesssswessso....",
        "...ossssshhhhhsssso.....",
        "....ossshsmmmshssso.....",
        "....ooosssssssssooo.....",
        "...oTTTTCCCsCCCTTTTo....",
        "...oTTTTCCCCCCCTTTTo....",
        "...oTssTCCCCCCCTssTo....",
        "...oTssTCCCCCCCTssTo....",
        "...oCokkkkyyykkkkooo....",
        "...oCokkkkyyykkkkoCo....",
        "...oCoCCCCTCTCCCCoCo....",
        "...oCCCCCTCCCTCCCCCo....",
        "....oooaaakooaaakoo.....",
        "......okkkkookkkko......",
        ".......oooo..oooo.......",
    ], {
        "C": "#40527f",
        "T": "#2c3a5e",
        "a": "#a4bed0",
        "e": "#191520",
        "h": "#24222c",
        "k": "#3c3a48",
        "m": "#b4574a",
        "o": "#2a1e18",
        "s": "#e2b48c",
        "w": "#fff9e7",
        "y": "#ffc740",
    }),
    "guojia": ([
        "........ooooooo...oo....",
        ".......oTTCCCCCooyyo....",
        ".......oTCCCCCCoyooyo...",
        "......ookkkkkkkooo.oyo..",
        ".....okkkkkkkkkkko..oo..",
        "....okkkkkkkkkkkkko.....",
        "....okkkssssssskkho.....",
        "....ohsssssssssssho.....",
        "....ohsseesssseesho.....",
        "...osssseesssseesssoooo.",
        "...osssssssssssssooooooo",
        "....ohssssmmmsssoyyrryyo",
        "....oooosssssssoooyyyyoo",
        "...oTTTTTTTTTTTTToyyyyoo",
        "...oTTTTTTTTTTTTTToyooo.",
        "...oCssCCTCCCTCCssoyooo.",
        "...oCssCCCTCTCCCsoyyyyoo",
        "...oCokkkkyyykkkkoooooo.",
        "...oCokkkkyyykkkkoCooo..",
        "...oCoCCCCTCTCCCCoCo....",
        "...oCCCCCTCCCTCCCCCo....",
        "....oooaaakooaaakoo.....",
        "......okkkkookkkko......",
        ".......oooo..oooo.......",
    ], {
        "C": "#3a6aa6",
        "T": "#6b9bd0",
        "a": "#a4bed0",
        "e": "#191520",
        "h": "#21202c",
        "k": "#1b1b1b",
        "m": "#b4574a",
        "o": "#2a1e18",
        "r": "#e53d29",
        "s": "#f4cfa6",
        "y": "#ffc740",
    }),
    "caocao": ([
        "........ooooooo.........",
        "....y...orryrro.........",
        "....yyyyorryrroyyyy.....",
        "......ooyyyyyyyoo....oo.",
        "....ohhhhhhhhhhhhho.oaoo",
        "....ohhhhhhhhhhhhhoowaoo",
        "....ohhssssssssshhoowaoo",
        "....ohsskksskkssshoowaoo",
        "....ohsseesssseeshoowaoo",
        "...osssseesssseesssowaoo",
        "...oshhhshhhhhshhhsowaoo",
        "....ohhhhhmmmhhhhhoowaoo",
        "....oooohhhhhhhooooowaoo",
        "...oTTTTThhhhhTTToyyyyyo",
        "...oTTTTTThhhTTTTTootooo",
        "...oCssCCTCCCTCCssootoo.",
        "...oCssCCCTCTCCCssootoo.",
        "...oCokkkkyyykkkkoCotoo.",
        "...oCokkkkyyykkkkoCotoo.",
        "...oCoCCCCTCTCCCCoCooo..",
        "...oCCCCCTCCCTCCCCCoo...",
        "....oooaaakooaaakoo.....",
        "......okkkkookkkko......",
        ".......oooo..oooo.......",
    ], {
        "C": "#a5262a",
        "T": "#7a4a2a",
        "a": "#a4bed0",
        "e": "#191520",
        "h": "#21202c",
        "k": "#1b1b1b",
        "m": "#b4574a",
        "o": "#2a1e18",
        "s": "#f4cfa6",
        "t": "#91502b",
        "w": "#fff9e7",
        "y": "#ffc740",
        "r": "#d8342f",
    }),
    "xiahoudun": ([
        "...PPo...ooooo..........",
        "..PPPPoohhhhhoo.........",
        "..PPPooyhhrhhyoo.....o..",
        "..PPoohhyyryyhhoo...ooo.",
        "..PPohhhhyyyhhhhho.ooaoo",
        "...Poyyyyyyyyyyyyyoowaoo",
        "....oyysssssssssyyoowaoo",
        "....oysskkoooksssyoowaoo",
        "....oysseesskaaakyoowaoo",
        "...osssseesskkkkkssowaoo",
        "...ossssshhhhkkkkssowaoo",
        "....oyshhsmmmhhhsyoowaoo",
        "....oooohhhhhhhooooowaoo",
        "...oTTTTThhhhhTTToyyyyyo",
        "...oTTTTTThhhTTTTTootooo",
        "...oCssCCTCCCTCCssootoo.",
        "...oCssCCCTCTCCCssootoo.",
        "...oCokkkkyyykkkkoCotoo.",
        "...oCokkkkyyykkkkoCotoo.",
        "...oCoCCCCTCTCCCCoCooo..",
        "...oCCCCCTCCCTCCCCCoo...",
        "....oooaaakooaaakoo.....",
        "......okkkkookkkko......",
        ".......oooo..oooo.......",
    ], {
        "C": "#30333f",
        "T": "#2f6f9e",
        "a": "#a4bed0",
        "e": "#191520",
        "h": "#21202c",
        "k": "#1b1b1b",
        "m": "#b4574a",
        "o": "#2a1e18",
        "s": "#e8b68a",
        "t": "#91502b",
        "w": "#fff9e7",
        "y": "#ffc740",
        "P": "#b98a5c",
        "r": "#a3231f",
    }),
    "ganning": ([
        ".....oooo.ooooo.........",
        "....obbbboyryyo.........",
        ".....obbbooyryoo.....o..",
        "......ooohhhhhhoo...ooo.",
        ".....ohhhhhhhhhhho.ooaoo",
        "....ohhhhhhhhhhhhhoowaoo",
        "....ohhhhhsshhhhhhoowaoo",
        "....ohssssssssssshoowaoo",
        "....ohsseesssseeshoowaoo",
        "...osssseesssseesssowaoo",
        "...osssssssssssssssowaoo",
        "....ohssssmmmsssshoowaoo",
        "....oooosssssssooooowaoo",
        "...oTTTTTTTTTTTTToyyyyyo",
        "...oTTTTTTTTTTTTTTootooo",
        "...oCssCCTCCCTCCssootoo.",
        "...oCssCCCTCTCCCssootoo.",
        "...oCyykyyyyykyykyyotoo.",
        "...oCookooyyykookoootoo.",
        "...oCyyCyyTCTCyyCyyooo..",
        "...oCCCCCTCCCTCCCCCoo...",
        "....oooaaakooaaakoo.....",
        "......okkkkookkkko......",
        ".......oooo..oooo.......",
    ], {
        "C": "#b02a2c",
        "T": "#e9b43c",
        "a": "#a4bed0",
        "b": "#2e9c98",
        "e": "#191520",
        "g": "#489456",
        "h": "#21202c",
        "k": "#1b1b1b",
        "m": "#b4574a",
        "o": "#2a1e18",
        "r": "#e53d29",
        "s": "#ecba90",
        "t": "#91502b",
        "w": "#fff9e7",
        "y": "#ffc740",
    }),
    "zhouyu": ([
        ".........ooooo..........",
        "...otttttkkkkkttttto....",
        "....oooookkkkkooooo..o..",
        "......ooohhhhhooo...ooo.",
        ".....ohhhhhhhhhhho.ooaoo",
        "....ohhhhhhhhhhhhhoowaoo",
        "....ohhsssssssshhhoowaoo",
        "....ohssssssssssshoowaoo",
        "...ohhsseesssseeshoowaoo",
        "...ohhsseesssseesssowaoo",
        "..ohhssssssssssssssowaoo",
        "..ohhsssssmmmsssshoowaoo",
        "..ohhooosssssssooooowaoo",
        "..ohhoTTTTTTTTTTToyyyyyo",
        "..ohhoTTTTTTTTTTTTootooo",
        ".ohhosCCCTTTTCCCssootoo.",
        ".ohhosCCCCCCCCCCssootoo.",
        "..ooCokkkkyyykkkkoCotoo.",
        "...oCokkkkyyykkkkoCotoo.",
        "...oCoCCCCCCCCCCCoCooo..",
        "...oCCCCCCCCCCCCCCCoo...",
        "....oooaaakooaaakoo.....",
        "......okkkkookkkko......",
        ".......oooo..oooo.......",
    ], {
        "C": "#2b545c",
        "T": "#86303a",
        "a": "#a4bed0",
        "e": "#191520",
        "h": "#21202c",
        "k": "#34323f",
        "m": "#b4574a",
        "o": "#2a1e18",
        "s": "#f4cfa6",
        "t": "#91502b",
        "w": "#fff9e7",
        "y": "#ffc740",
    }),
    "sunquan": ([
        "........ooooooo.........",
        "........okTTTko.........",
        ".......ookTTTkoo.....o..",
        "......okkkTTTkkko...ooo.",
        ".....ohyyyyyyyyyho.ooaoo",
        "....ohhhhhhhhhhhhhoowaoo",
        "....ohhssssssssshhoowaoo",
        "....ohsskksskkssshoowaoo",
        "....ohsseesssseeshoowaoo",
        "...osssseesssseesssowaoo",
        "...oshhhshhhhshhhssowaoo",
        "....ohshhsmmmhhhshoowaoo",
        "....ooohhhhhhhhhoooowaoo",
        "...oTTTThhhhhhhTToyyyyyo",
        "...oTTTThhhhhhhTTTootooo",
        "...oCssChhhhhhhCssootoo.",
        "...oCssCCChhhCCCssootoo.",
        "...oCokkkkyyykkkkoCotoo.",
        "...oCokkkkyyykkkkoCotoo.",
        "...oCoCCCCTCTCCCCoCooo..",
        "...oCCCCCTCCCTCCCCCoo...",
        "....oooaaakooaaakoo.....",
        "......okkkkookkkko......",
        ".......oooo..oooo.......",
    ], {
        "C": "#8a2a62",
        "T": "#c9973c",
        "a": "#a4bed0",
        "e": "#00914d",
        "h": "#6e3424",
        "k": "#1b1b1b",
        "m": "#b4574a",
        "o": "#2a1e18",
        "r": "#e53d29",
        "s": "#f4cfa6",
        "t": "#91502b",
        "w": "#fff9e7",
        "y": "#ffc740",
    }),
    "huanggai": ([
        "........................",
        "........ooooooo.........",
        "......ooNNNNNNNoo..oo...",
        ".....oNNNNNNNNNNNoooooo.",
        "....oNNNNNNNNNNNNNoaaoo.",
        "....oTTTTTTTTTTTTTokkkoo",
        "....oTTTTTTTTTTTTToaaoo.",
        "....ohsskksskkssshokkkoo",
        "....ohsseesssseeshoaaoo.",
        "...osssseesssseessokkkoo",
        "...ossssshhhhsssssoaaoo.",
        "....ohshhsmmmhhhshokkkoo",
        "....ooohhhhhhhhhoooaaoo.",
        "...oTTTThhhhhhhTTTokkkoo",
        "...oTTTThhhhhhhTTToaaoo.",
        "...oCssChhhhhhhCssootoo.",
        "...oCssCCChhhCCCssootoo.",
        "...oCokkkkyyykkkkoCotoo.",
        "...oCokkkkyyykkkkoCotoo.",
        "...oCoCCCCTCTCCCCoCooo..",
        "...oCCCCCTCCCTCCCCCoo...",
        "....oooaaakooaaakoo.....",
        "......okkkkookkkko......",
        ".......oooo..oooo.......",
    ], {
        "C": "#4a658f",
        "T": "#22395c",
        "a": "#a4bed0",
        "e": "#191520",
        "h": "#bcbaba",
        "k": "#1b1b1b",
        "m": "#b4574a",
        "o": "#2a1e18",
        "s": "#d9a077",
        "t": "#91502b",
        "y": "#ffc740",
        "N": "#2f4d78",
    }),
}


def figure(name):
    return FIGURES[name]


BASE = {"o": O, "k": "#1b1b1b", "w": "#fff9e7", "a": "#a4bed0",
        "r": "#e53d29", "y": "#ffc740", "g": "#489456", "b": "#4288ac",
        "t": "#91502b", "p": "#f49197"}


class Grid:
    def __init__(self, size=24):
        self.im = Image.new("L",(size,size),ord("."))
        self.d = ImageDraw.Draw(self.im)

    def box(self,c,*xy):
        self.d.rectangle(xy,ord(c))

    def line(self,c,*xy):
        self.d.line(xy,ord(c))

    def poly(self,c,*xy):
        self.d.polygon(xy,ord(c))

    def rows(self):
        n = self.im.width
        data = self.im.tobytes().decode("ascii")
        return [data[i:i+n] for i in range(0,len(data),n)]


def outlined(rows):
    n = len(rows)
    return ["".join("o" if c == "." and any(
        0 <= i < n and 0 <= j < n and rows[j][i] != "."
        for i,j in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]) else c
        for x,c in enumerate(row)) for y,row in enumerate(rows)]


def emblem(name):
    grid=Grid(16)
    b,l,p=grid.box,grid.line,grid.poly
    if name=="taoyuan":
        l("t",6,14,8,6,12,4)
        l("t",7,11,3,6)
        for x,y in [(3,6),(7,3),(12,5),(10,9)]:
            b("p",x-2,y-1,x+2,y+1)
            b("p",x-1,y-2,x+1,y+2)
            b("w",x,y,x,y)
    elif name in ("hulaoguan","tongquetai"):
        for y in ([5,9,13] if name=="tongquetai" else [10]):
            b("r",4,y-2,11,y)
            p("y",2,y-2,7,y-5,13,y-2)
            l("o",2,y-2,13,y-2)
        if name=="hulaoguan":
            b("a",1,9,14,13)
            for x in range(1,15,3): b("a",x,8,x+1,9)
            b("k",6,10,9,13)
    elif name=="chibi":
        b("b",1,12,14,14)
        p("t",1,9,14,9,11,12,4,12)
        p("r",3,9,2,4,6,6,8,1,10,6,13,4,11,9)
        p("y",5,9,8,5,10,9)
    elif name=="changbanpo":
        b("b",1,12,14,14)
        for x in [2,12]: b("t",x,6,x+1,13)
        b("y",1,8,14,9)
        l("t",2,6,8,4,13,6)
    else:
        p("g",1,13,5,7,8,10,11,6,14,13)
        if name=="wolonggang":
            b("w",4,9,10,13)
            p("y",2,9,7,5,12,9)
            b("t",6,11,7,13)
        else:
            for x,y in [(2,2),(5,3),(7,2),(9,4),(8,7),(5,6),(13,5)]:
                b("y",x,y,x+1,y+1)
    return outlined(grid.rows()),BASE


EMBLEMS={n:emblem(n) for n in "taoyuan hulaoguan wolonggang chibi changbanpo tongquetai wuzhangyuan".split()}

def check(name, rows, pal, size):
    assert len(rows) == size, f"{name}: {len(rows)} rows"
    for y, r in enumerate(rows):
        assert len(r) == size, f"{name} row {y}: {len(r)} wide"
        for c in r:
            assert c == "." or c in pal, f"{name} row {y}: no color for {c!r}"


def svg(rows, pal, size, display):
    rects = []
    for y, row in enumerate(rows):
        x = 0
        while x < size:
            c, start = row[x], x
            while x < size and row[x] == c:
                x += 1
            if c != ".":
                rects.append(f'<rect x="{start}" y="{y}" width="{x - start}" height="1" fill="{pal[c]}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{display}" height="{display}" viewBox="0 0 {size} {size}" '
            f'shape-rendering="crispEdges">{"".join(rects)}</svg>\n')


if __name__ == "__main__":
    output = os.path.join(ROOT, "mods", "sanguo-spaces", "emblems")
    os.makedirs(output, exist_ok=True)
    for name, (rows, palette) in EMBLEMS.items():
        check(name, rows, palette, 16)
        with open(os.path.join(output, name + ".svg"), "w") as file:
            file.write(svg(rows, palette, 16, 20))

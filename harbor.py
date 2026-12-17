"""Draw a cargo ship with two tiers of language containers in a pixel harbour."""
from math import isqrt
from random import Random

INK = "#0a142c"
CREAM = "#fff2ce"
GOLD = "#ffbf64"
TEAL = "#51ebff"
ORANGE = "#ff884b"

FONT = {  # 5x7 glyphs
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    " ": ["....."] * 7,
}

STYLE = """
@media (prefers-reduced-motion: no-preference) {
  .ship { animation: drift 12s ease-in-out alternate infinite }
  .water { animation: ripple 4s ease-in-out alternate infinite }
  .lamp { animation: beam 5s ease-in-out infinite }
  .star { animation: twinkle 3s steps(3) infinite alternate }
  .smoke { animation: puff 4s linear infinite }
}
@keyframes drift {
  0% {transform:translate(-5px,0)}
  25% {transform:translate(-2px,1px)}
  50% {transform:translate(1px,0)}
  75% {transform:translate(4px,1px)}
  100% {transform:translate(7px,0)}
}
@keyframes ripple {to {transform:translateX(5px)}}
@keyframes beam {0%,45%,100% {opacity:.12} 63% {opacity:.85}}
@keyframes twinkle {to {opacity:.32}}
@keyframes puff {from {opacity:.65} to {opacity:0; transform:translate(-22px,-10px)}}
"""

def rect(x, y, w, h, color):
    return f'<path fill="{color}" d="M{x} {y}h{w}v{h}h-{w}z"/>'


def path(color, d):
    return f'<path fill="{color}" d="{d}"/>'


def group(name, parts):
    return f'<g class="{name}">' + "".join(parts) + '</g>'


def letters(word, x, y, scale, color):
    d = []
    for i, char in enumerate(word):
        for j, row in enumerate(FONT[char]):
            for k, bit in enumerate(row):
                if bit == "#":
                    d.append(f"M{i*6+k} {j}h1v1h-1z")
    return f'<g transform="translate({x} {y}) scale({scale})">' + path(color, "".join(d)) + '</g>'


def sky(rng):
    yield """<defs>
<linearGradient id="sky" x2="0" y2="1">
  <stop stop-color="#09132f"/><stop offset=".34" stop-color="#193561"/>
  <stop offset=".65" stop-color="#986085"/><stop offset=".84" stop-color="#ff8862"/>
  <stop offset="1" stop-color="#ffbb64"/>
</linearGradient>
<linearGradient id="sea" x2="0" y2="1">
  <stop stop-color="#377c94"/><stop offset=".52" stop-color="#15476a"/>
  <stop offset="1" stop-color="#0a203e"/>
</linearGradient>
<radialGradient id="halo">
  <stop stop-color="#ffba50" stop-opacity=".78"/><stop offset="1" stop-color="#ff8c49" stop-opacity="0"/>
</radialGradient></defs>"""
    yield rect(0, 0, 480, 108, "url(#sky)")
    for _ in range(102):
        x, y = rng.randrange(480), rng.randrange(58)
        if not (15 < x < 228 and 11 < y < 60):
            yield rect(x, y, 1, 1, rng.choice(["#779cc1", "#617fa9", CREAM]))
    for x, y in [(13, 12), (242, 27), (279, 12), (388, 34), (461, 17), (356, 21)]:
        yield group("star", [rect(x-2, y, 5, 1, CREAM), rect(x, y-2, 1, 5, CREAM)])
    yield rect(232, 0, 172, 162, "url(#halo)")
    for j in range(-30, 31):
        r = isqrt(30**2-j*j)
        if j not in (5, 12, 13, 21, 22):
            yield rect(318-r, 79+j, 2*r+1, 1, "#fff4ad" if j < 5 else "#ffdf8a")
    for x, y, w in [(0,64,80),(155,73,100),(217,55,56),(252,67,45),
                    (357,50,72),(339,78,101),(449,61,48),(81,80,75)]:
        yield rect(x, y, w, 2, "#e78076")
        yield rect(x+9, y-2, w//2, 2, "#db787e")
        yield rect(x+15, y-4, w//4, 2, "#ca7384")
        yield rect(x+14, y+3, w-21, 1, "#ffb274")
    for x, y in [(258, 43), (273, 38), (280, 46), (365, 64), (376, 60)]:
        yield path(INK, f"M{x} {y}h3v1h2v1h1v-1h2v-1h3v1h-2v1h-2v1h-3v-1h-2v-1h-2z")


def shoreline(rng):
    for x in range(0, 480, 3):
        h = max(0, min(20, (abs(x-318)-22)//4 + rng.randint(-2, 2)))
        if h:
            yield rect(x, 108-h, 3, h, "#6b527b")
    for x in range(0, 480, 7):
        if 283 < x < 350:
            continue
        h = rng.randint(5, 19)
        yield rect(x, 108-h, 7, h, "#273962")
        if rng.random() < .5:
            yield rect(x+1, 104-h, 1, 5, "#273962")
        for y in range(110-h, 106, 4):
            yield rect(x+2, y, 2, 1, rng.choice([GOLD, "#497294", "#273962"]))
    for x, y in [(232, 69), (255, 79), (381, 82)]:
        yield f'<g transform="translate({x} {y})">'
        yield path("#27325a", "M0 37V0H2V37ZM-6 8H29V10H-6ZM-5 11H6V14H-5ZM21 10h1v10h-1z")
        yield '<path d="M-6 8L1 1L27 8M-7 39L1 20L9 39" stroke="#27325a" fill="none"/>'
        yield rect(0, -1, 2, 1, ORANGE)
        yield '</g>'


def water(rng):
    yield rect(0, 108, 480, 44, "url(#sea)")
    for _ in range(175):
        x, y = rng.randrange(-8, 480), rng.randrange(108, 152)
        yield rect(x, y, rng.randrange(2, 19), 1, rng.choice(
            ["#48a0ab","#86c7c3","#3b798f"] if y < 120 else ["#23567c","#387692","#133252"]))
    for y in range(108, 152):
        d = (y-108)//2
        if y % 3 != 2:
            yield rect(299-d+rng.randrange(14), y, 27+d+rng.randrange(12), 1, "#dc6c59")
            yield rect(303+rng.randrange(12), y, rng.randint(10, 24), 1, GOLD if y > 122 else CREAM)
    yield group("water", [rect(rng.randint(264, 354), rng.randrange(109, 152),
                               rng.randrange(2, 13), 1, rng.choice([GOLD, CREAM, ORANGE]))
                          for _ in range(47)])
    for x, color in [(109, "#1992b0"), (171, "#ae5f4e"), (428, GOLD)]:
        for _ in range(18):
            yield rect(x+rng.randint(-17, 12), rng.randrange(124, 149), rng.randrange(2, 13), 1, color)


def lighthouse():
    yield path(INK, "M357 116h12v-3h10v-4h12v-5h21v-5h25v-4h19v-3h24v34h-26v-3h-40v-4h-57z")
    yield path("#263057", "M379 111h12v-4h28v3h-17v2h-23zM433 105h13v-4h34v5h-47z")
    yield path(INK, "M410 103V89h2V72h2V56h-4v-4h4V41h-3v-2h3v-2h3v-3h4v-2h2v-9h2v9h2v2h4v3h3v2h3v2h-3v11h4v4h-4v16h2v17h2v14z")
    yield rect(423, 22, 2, 2, ORANGE)
    yield rect(416, 42, 16, 9, GOLD)
    yield rect(419, 42, 7, 9, CREAM)
    yield rect(428, 42, 2, 9, "#793e49")
    for y, w, h, col, shade in [(56, 8, 11, CREAM, "#737691"),(67, 8, 5, ORANGE, "#963950"),
                              (72, 10, 7, ORANGE, "#963950"), (79, 10, 10, CREAM, "#737691"),
                              (89, 12, 12, ORANGE, "#963950")]:
        yield rect(424-w, y, w*2, h, col)
        yield rect(424, y, w, h, shade)
    for y in [60, 81, 95]:
        yield rect(419, y, 3, 5, INK)
    yield group("lamp", ['<path fill="#ffe690" opacity=".32" d="M418 44L268 16V63L418 49Z"/>',
                         rect(393, 17, 60, 60, "url(#halo)")])
    yield path(INK, "M440 103V85h-3v-2h4v-3h4v-3h4v-3h4v-3h3v3h5v3h4v3h4v3h4v2h-3v18z")
    for x in (444, 451, 462):
        yield rect(x, 88, 4, 6, GOLD)
        yield rect(x, 88, 4, 2, ORANGE)


def container(x, y, word, base, light, dark, ink=CREAM):
    yield f'<g transform="translate({x} {y})">'
    yield rect(0, 0, 68, 27, INK)
    yield rect(2, 2, 64, 24, base)
    yield rect(2, 2, 64, 2, light)
    yield rect(2, 23, 64, 3, dark)
    ribs = (4, 8, 57, 61) if len(word) < 4 else (4, 61)
    if word == "PYTHON":
        ribs = (3, 62)
    for j in ribs:
        yield rect(j, 5, 2, 17, dark)
        yield rect(j+2, 5, 1, 17, light)
    scale = 2
    left = 34 - (6 * len(word) - 1)
    if word == "GO":
        for j, w in enumerate([8, 10, 6]):
            yield rect(24-w, 8+j*3, w, 1, ink)
        left = 26
    elif word == "PYTHON":
        left, scale = 8, "1.5 2"
    yield letters(word, left, 7, scale, dark)
    yield letters(word, left, 6, scale, ink)
    yield '</g>'


def ship():
    yield path(INK, "M28 107h11V92h5V79h-4v-5h15V60h2v14h6V64h2v10h9v5h-3v28h146v-6h23v4h-4v4h-4v4h-4v4h-4v4h-7v3H41v-3h-5v-4h-4v-5h-4z")
    yield rect(52, 63, 9, 1, INK)
    yield rect(55, 59, 2, 2, GOLD)
    yield rect(41, 75, 32, 2, "#5b7c94")
    yield rect(46, 79, 23, 27, "#9fbacf")
    yield rect(62, 79, 7, 27, CREAM)
    yield rect(46, 88, 23, 2, "#485c78")
    for x in (48, 54, 60, 66):
        yield rect(x, 81, 3, 5, INK)
        yield rect(x, 82, 3, 3, GOLD)
    for x in (49, 55, 61):
        yield rect(x, 93, 3, 4, "#182b49")
    yield rect(30, 86, 10, 21, INK)
    yield rect(31, 89, 8, 5, ORANGE)
    yield rect(32, 84, 6, 2, "#446080")
    for i in range(3):
        yield (f'<g class="smoke" style="animation-delay:-{i*1.3}s">'
               + rect(31, 78, 6, 3, "#dfb9aa") + rect(28, 76, 6, 3, "#dfb9aa") + '</g>')
    yield from container(76, 53, "C++", "#3153a7", "#85bbff", "#183675")
    yield from container(145, 53, "PYTHON", "#ffcd4a", "#ffed9d", "#d88d29", "#13315a")
    yield from container(76, 80, "GO", "#007fa9", TEAL, "#00557c")
    yield from container(145, 80, "RUST", "#c64421", ORANGE, "#923229")
    yield rect(219, 91, 1, 12, INK)
    yield rect(218, 90, 3, 2, CREAM)
    yield rect(30, 108, 197, 2, "#476681")
    yield rect(215, 103, 21, 2, GOLD)
    yield rect(37, 117, 185, 2, "#df5732")
    yield rect(42, 119, 175, 2, "#943345")
    for x in (44, 50, 56, 201, 207, 213):
        yield rect(x, 112, 3, 2, GOLD)
    for x, y, w in [(12, 122, 32), (28, 124, 50), (59, 125, 21), (196, 124, 29),
                    (218, 121, 14), (226, 119, 4), (232, 117, 2)]:
        yield rect(x, y, w, 1, "#b3e9e2")


def banner():
    rng = Random(42)
    yield ('<svg xmlns="http://www.w3.org/2000/svg" width="960" height="304" '
           'viewBox="0 0 480 152" role="img" aria-labelledby="title">'
           '<title id="title">Lixus Thinh — C++ and Python stacked above Go and Rust at sunset</title>')
    yield f"<style>{STYLE}</style>"
    yield '<g shape-rendering="crispEdges">'
    yield from sky(rng)
    yield from shoreline(rng)
    yield from water(rng)
    yield from lighthouse()
    yield group("ship", ship())
    yield letters("LIXUS THINH", 21, 14, 3, INK)
    yield letters("LIXUS THINH", 20, 12, 3, CREAM)
    yield rect(221, 30, 10, 3, TEAL)
    yield '</g>'
    yield ('<text x="20" y="46" font-family="Consolas,monospace" font-size="9.5" '
           'fill="#fff7ed" textLength="195" lengthAdjust="spacingAndGlyphs">'
           'Machine Learning &amp; Applications</text>')
    yield '</svg>'

"""Render a 960x340 2.5D vector harbor diorama at sunset for a GitHub profile."""
from html import escape

# Public palette constants (TEAL and CREAM are also imported by stats.py).
INDIGO = "#302959"
WATER = "#102944"
TEAL = "#66e5dc"
CORAL = "#ff896b"
CREAM = "#fff1cf"

# Shared oblique projection (front faces parallel to viewport, depth recedes up-right).
DX = 0.48
DY = -0.30

FONT_STACK = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"

STYLE = """
@media (prefers-reduced-motion: no-preference) {
  /* Start mid-crossing. Both endpoints clear the frame, including the wake. */
  .crossing { animation: sailWest 36s linear -14s infinite; }
  .swell { animation: heave 6s ease-in-out infinite; }
  .buoy-a { animation: buoyBobA 5.2s ease-in-out infinite; }
  .buoy-b { animation: buoyBobB 6.4s ease-in-out infinite; }
  .glint-a { animation: glintPulse 4.6s ease-in-out infinite alternate; }
  .glint-b { animation: glintPulse 5.8s ease-in-out -2.4s infinite alternate; }
  .glint-c { animation: glintDrift 7.5s ease-in-out infinite alternate; }
  .beam-glow { animation: beamPulse 6.8s ease-in-out infinite; }
  .beacon-dot { animation: beaconBlink 3.6s ease-in-out infinite; }
}
@keyframes sailWest {
  from { transform: translateX(534px); }
  to { transform: translateX(-896px); }
}
@keyframes heave {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-2px); }
}
@keyframes buoyBobA {
  0%, 100% { transform: translate(0px, 0px) rotate(-1.4deg); }
  50% { transform: translate(0.6px, -2.6px) rotate(1.6deg); }
}
@keyframes buoyBobB {
  0%, 100% { transform: translate(0px, 0px) rotate(1.1deg); }
  50% { transform: translate(-0.4px, -1.7px) rotate(-1.2deg); }
}
@keyframes glintPulse {
  0% { opacity: 0.52; }
  100% { opacity: 0.98; }
}
@keyframes glintDrift {
  0% { transform: translateX(-3px); opacity: 0.56; }
  100% { transform: translateX(4px); opacity: 0.94; }
}
@keyframes beamPulse {
  0%, 100% { opacity: 0.36; }
  50% { opacity: 0.58; }
}
@keyframes beaconBlink {
  0%, 100% { opacity: 0.68; }
  45% { opacity: 1.0; }
}
""".strip()


def rect(x, y, w, h, color):
    """Return an SVG path for an axis-aligned rectangle (shared with stats.py)."""
    return f'<path fill="{color}" d="M{x} {y}h{w}v{h}h-{w}z"/>'


def _f(v):
    """Format a coordinate compactly and deterministically."""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def _pt(ox, oy, u, v, z=0.0):
    """Project local 3D (u=right, v=depth into scene, z=up) to 2D SVG coordinates."""
    return (ox + u + v * DX, oy + v * DY - z)


def _pts(coords):
    return " ".join(f"{_f(x)},{_f(y)}" for x, y in coords)


def _poly(coords, fill, opacity=None, stroke=None, stroke_width=None):
    parts = [f'<polygon points="{_pts(coords)}" fill="{fill}"']
    if opacity is not None:
        parts.append(f' opacity="{_f(opacity)}"')
    if stroke is not None:
        parts.append(f' stroke="{stroke}"')
    if stroke_width is not None:
        parts.append(f' stroke-width="{_f(stroke_width)}" stroke-linejoin="round"')
    parts.append("/>")
    return "".join(parts)


def _line(p1, p2, stroke, width=1.0, opacity=None, cap="round"):
    op = f' opacity="{_f(opacity)}"' if opacity is not None else ""
    return (
        f'<line x1="{_f(p1[0])}" y1="{_f(p1[1])}" x2="{_f(p2[0])}" y2="{_f(p2[1])}" '
        f'stroke="{stroke}" stroke-width="{_f(width)}" stroke-linecap="{cap}"{op}/>'
    )


def _box_faces(ox, oy, u0, v0, z0, du, dv, dz, top, front, right, rim=None):
    """Yield the three visible oblique faces (right, front, top) of a 3D prism."""
    p = lambda u, v, z: _pt(ox, oy, u, v, z)
    u1, v1, z1 = u0 + du, v0 + dv, z0 + dz
    yield _poly([p(u1, v0, z0), p(u1, v1, z0), p(u1, v1, z1), p(u1, v0, z1)], right)
    yield _poly([p(u0, v0, z0), p(u1, v0, z0), p(u1, v0, z1), p(u0, v0, z1)], front)
    yield _poly([p(u0, v0, z1), p(u1, v0, z1), p(u1, v1, z1), p(u0, v1, z1)], top)
    if rim:
        yield _line(p(u0, v0, z1), p(u0, v1, z1), rim, 1.15, 0.78)
        yield _line(p(u0, v0, z1), p(u1, v0, z1), rim, 1.0, 0.62)
        yield _line(p(u0, v0, z0), p(u0, v0, z1), rim, 1.0, 0.48)


def _defs():
    return """<defs>
  <clipPath id="frame"><rect width="960" height="340"/></clipPath>

  <!-- Sky and directional sunset from upper left cooling into indigo on the right -->
  <linearGradient id="sky-grad" x1="0.34" y1="0" x2="0.48" y2="1">
    <stop offset="0%" stop-color="#19163b"/>
    <stop offset="28%" stop-color="#302959"/>
    <stop offset="56%" stop-color="#5a3b6e"/>
    <stop offset="80%" stop-color="#b65d72"/>
    <stop offset="94%" stop-color="#ff896b"/>
    <stop offset="100%" stop-color="#ffd3a0"/>
  </linearGradient>
  <radialGradient id="sunset-left-glow" cx="0.27" cy="0.72" r="0.58">
    <stop offset="0%" stop-color="#fff1cf" stop-opacity="0.54"/>
    <stop offset="24%" stop-color="#ff896b" stop-opacity="0.42"/>
    <stop offset="58%" stop-color="#a85171" stop-opacity="0.16"/>
    <stop offset="100%" stop-color="#302959" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="right-dusk-cool" x1="0.38" y1="0.4" x2="1" y2="0.15">
    <stop offset="0%" stop-color="#302959" stop-opacity="0"/>
    <stop offset="55%" stop-color="#272252" stop-opacity="0.42"/>
    <stop offset="100%" stop-color="#18163a" stop-opacity="0.72"/>
  </linearGradient>
  <linearGradient id="upper-left-sunwash" x1="0" y1="0" x2="0.78" y2="0.88">
    <stop offset="0%" stop-color="#ff9d7e" stop-opacity="0.12"/>
    <stop offset="46%" stop-color="#ff896b" stop-opacity="0.06"/>
    <stop offset="100%" stop-color="#302959" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="title-scrim" cx="0.22" cy="0.32" r="0.34">
    <stop offset="0%" stop-color="#181538" stop-opacity="0.46"/>
    <stop offset="56%" stop-color="#221c47" stop-opacity="0.20"/>
    <stop offset="100%" stop-color="#302959" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="sun-halo" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0%" stop-color="#fff4d6" stop-opacity="0.94"/>
    <stop offset="22%" stop-color="#ffc38a" stop-opacity="0.58"/>
    <stop offset="54%" stop-color="#ff896b" stop-opacity="0.24"/>
    <stop offset="100%" stop-color="#ff896b" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="sun-disc" x1="0.18" y1="0" x2="0.82" y2="1">
    <stop offset="0%" stop-color="#fff8e3"/>
    <stop offset="58%" stop-color="#fff1cf"/>
    <stop offset="100%" stop-color="#ffaa7a"/>
  </linearGradient>

  <!-- Clouds -->
  <linearGradient id="cloud-warm" x1="0" y1="0" x2="0.15" y2="1">
    <stop offset="0%" stop-color="#604173" stop-opacity="0.80"/>
    <stop offset="65%" stop-color="#cc6c74" stop-opacity="0.88"/>
    <stop offset="100%" stop-color="#ffbe92" stop-opacity="0.94"/>
  </linearGradient>
  <linearGradient id="cloud-high" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0%" stop-color="#3e3161" stop-opacity="0.72"/>
    <stop offset="72%" stop-color="#874f70" stop-opacity="0.76"/>
    <stop offset="100%" stop-color="#f2927a" stop-opacity="0.80"/>
  </linearGradient>

  <!-- Distant hills -->
  <linearGradient id="hill-far" x1="0.15" y1="0" x2="0.7" y2="1">
    <stop offset="0%" stop-color="#8b5879"/>
    <stop offset="100%" stop-color="#4e396a"/>
  </linearGradient>
  <linearGradient id="hill-mid" x1="0.1" y1="0" x2="0.6" y2="1">
    <stop offset="0%" stop-color="#533a6d"/>
    <stop offset="100%" stop-color="#2c2754"/>
  </linearGradient>
  <linearGradient id="hill-near" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#2d2956"/>
    <stop offset="100%" stop-color="#192347"/>
  </linearGradient>

  <!-- Harbor water (seamless vertical blend with zero hard band edge) -->
  <linearGradient id="water-grad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#264968"/>
    <stop offset="18%" stop-color="#173857"/>
    <stop offset="50%" stop-color="#102944"/>
    <stop offset="100%" stop-color="#071629"/>
  </linearGradient>
  <linearGradient id="water-horizon-fade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#ff9d7d" stop-opacity="0.28"/>
    <stop offset="32%" stop-color="#d47274" stop-opacity="0.11"/>
    <stop offset="100%" stop-color="#102944" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="water-sun-pool" cx="0.30" cy="0.02" r="0.34">
    <stop offset="0%" stop-color="#ffd59e" stop-opacity="0.40"/>
    <stop offset="40%" stop-color="#ff896b" stop-opacity="0.18"/>
    <stop offset="100%" stop-color="#102944" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="water-shadow" x1="0" y1="0" x2="1" y2="0.45">
    <stop offset="0%" stop-color="#061122" stop-opacity="0.74"/>
    <stop offset="68%" stop-color="#08172c" stop-opacity="0.44"/>
    <stop offset="100%" stop-color="#0a1c34" stop-opacity="0"/>
  </linearGradient>

  <!-- Lighthouse lighting -->
  <linearGradient id="lh-shade" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#fff1cf" stop-opacity="0.38"/>
    <stop offset="22%" stop-color="#ff896b" stop-opacity="0.08"/>
    <stop offset="52%" stop-color="#302959" stop-opacity="0.18"/>
    <stop offset="85%" stop-color="#161538" stop-opacity="0.70"/>
    <stop offset="96%" stop-color="#66e5dc" stop-opacity="0.26"/>
    <stop offset="100%" stop-color="#66e5dc" stop-opacity="0.38"/>
  </linearGradient>
  <linearGradient id="lh-beam" x1="0" y1="0.5" x2="1" y2="0.5">
    <stop offset="0%" stop-color="#fff7df" stop-opacity="0.88"/>
    <stop offset="22%" stop-color="#ffe0a6" stop-opacity="0.50"/>
    <stop offset="62%" stop-color="#ff9f7f" stop-opacity="0.18"/>
    <stop offset="100%" stop-color="#ff896b" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="lantern-halo" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0%" stop-color="#fff8e3" stop-opacity="0.96"/>
    <stop offset="34%" stop-color="#ffd588" stop-opacity="0.52"/>
    <stop offset="100%" stop-color="#ff896b" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="teal-halo" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0%" stop-color="#d8fffc" stop-opacity="0.96"/>
    <stop offset="36%" stop-color="#66e5dc" stop-opacity="0.54"/>
    <stop offset="100%" stop-color="#66e5dc" stop-opacity="0"/>
  </radialGradient>

  <!-- Ship hull & deck gradients -->
  <linearGradient id="hull-side" x1="0" y1="0" x2="0.95" y2="0.9">
    <stop offset="0%" stop-color="#33436e"/>
    <stop offset="34%" stop-color="#202e54"/>
    <stop offset="100%" stop-color="#121d3a"/>
  </linearGradient>
  <linearGradient id="hull-coral" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="#ff896b"/>
    <stop offset="46%" stop-color="#de6452"/>
    <stop offset="100%" stop-color="#9a3c42"/>
  </linearGradient>
  <linearGradient id="hull-teal-bounce" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0%" stop-color="#66e5dc" stop-opacity="0.46"/>
    <stop offset="52%" stop-color="#66e5dc" stop-opacity="0.15"/>
    <stop offset="100%" stop-color="#66e5dc" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="deck-top" x1="0" y1="0" x2="1" y2="0.6">
    <stop offset="0%" stop-color="#8b7492"/>
    <stop offset="34%" stop-color="#5d6185"/>
    <stop offset="100%" stop-color="#3b4369"/>
  </linearGradient>
  <linearGradient id="deck-shadow" x1="0" y1="0" x2="1" y2="0.4">
    <stop offset="0%" stop-color="#131433" stop-opacity="0.68"/>
    <stop offset="68%" stop-color="#16173a" stop-opacity="0.38"/>
    <stop offset="100%" stop-color="#16173a" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="bridge-front" x1="0" y1="0" x2="0.9" y2="1">
    <stop offset="0%" stop-color="#fff2d4"/>
    <stop offset="44%" stop-color="#e4d6c9"/>
    <stop offset="100%" stop-color="#b2b0c8"/>
  </linearGradient>
  <linearGradient id="bridge-right" x1="0" y1="0" x2="0.2" y2="1">
    <stop offset="0%" stop-color="#484575"/>
    <stop offset="70%" stop-color="#2a2f59"/>
    <stop offset="100%" stop-color="#2a526e"/>
  </linearGradient>
  <linearGradient id="bridge-top" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#fff5dc"/>
    <stop offset="52%" stop-color="#ffd7b2"/>
    <stop offset="100%" stop-color="#dda79a"/>
  </linearGradient>
  <linearGradient id="teal-side-bounce" x1="0" y1="1" x2="0.5" y2="0">
    <stop offset="0%" stop-color="#66e5dc" stop-opacity="0.40"/>
    <stop offset="48%" stop-color="#66e5dc" stop-opacity="0.10"/>
    <stop offset="100%" stop-color="#66e5dc" stop-opacity="0"/>
  </linearGradient>

  <!-- Container gradients (C++, Python, Go, Rust) -->
  <linearGradient id="c-cpp-top" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#a2d5ff"/>
    <stop offset="52%" stop-color="#66a1e3"/>
    <stop offset="100%" stop-color="#4578bc"/>
  </linearGradient>
  <linearGradient id="c-cpp-front" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#3a6ab5"/>
    <stop offset="56%" stop-color="#295296"/>
    <stop offset="100%" stop-color="#1d3c74"/>
  </linearGradient>
  <linearGradient id="c-cpp-right" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0%" stop-color="#1c3568"/>
    <stop offset="76%" stop-color="#13254d"/>
    <stop offset="100%" stop-color="#1a4260"/>
  </linearGradient>

  <linearGradient id="c-py-top" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#fff5c9"/>
    <stop offset="50%" stop-color="#ffdc80"/>
    <stop offset="100%" stop-color="#eab24f"/>
  </linearGradient>
  <linearGradient id="c-py-front" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#f3bc4f"/>
    <stop offset="58%" stop-color="#dc9c34"/>
    <stop offset="100%" stop-color="#bd7a25"/>
  </linearGradient>
  <linearGradient id="c-py-right" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0%" stop-color="#955828"/>
    <stop offset="75%" stop-color="#6b3d28"/>
    <stop offset="100%" stop-color="#4a4a52"/>
  </linearGradient>

  <linearGradient id="c-go-top" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#bafbf5"/>
    <stop offset="50%" stop-color="#66e5dc"/>
    <stop offset="100%" stop-color="#35b7b4"/>
  </linearGradient>
  <linearGradient id="c-go-front" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#28a0af"/>
    <stop offset="58%" stop-color="#1a7d90"/>
    <stop offset="100%" stop-color="#115c72"/>
  </linearGradient>
  <linearGradient id="c-go-right" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0%" stop-color="#125166"/>
    <stop offset="75%" stop-color="#0d3b50"/>
    <stop offset="100%" stop-color="#185d6c"/>
  </linearGradient>

  <linearGradient id="c-rust-top" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#ffc5ac"/>
    <stop offset="48%" stop-color="#ff896b"/>
    <stop offset="100%" stop-color="#dd624b"/>
  </linearGradient>
  <linearGradient id="c-rust-front" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#de5e46"/>
    <stop offset="58%" stop-color="#bf4736"/>
    <stop offset="100%" stop-color="#94322b"/>
  </linearGradient>
  <linearGradient id="c-rust-right" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0%" stop-color="#7c2b30"/>
    <stop offset="75%" stop-color="#561f2e"/>
    <stop offset="100%" stop-color="#40374f"/>
  </linearGradient>

  <!-- Jetty & rock gradients -->
  <linearGradient id="pier-top" x1="0" y1="0" x2="1" y2="0.5">
    <stop offset="0%" stop-color="#be888a"/>
    <stop offset="55%" stop-color="#7d5d7a"/>
    <stop offset="100%" stop-color="#56456d"/>
  </linearGradient>
  <linearGradient id="pier-front" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#38345e"/>
    <stop offset="70%" stop-color="#222549"/>
    <stop offset="100%" stop-color="#1a3b56"/>
  </linearGradient>
</defs>"""


def _sky():
    yield '<g id="sky">'
    yield '<rect width="960" height="206" fill="url(#sky-grad)"/>'
    yield '<rect width="960" height="206" fill="url(#sunset-left-glow)"/>'
    yield '<rect width="960" height="206" fill="url(#right-dusk-cool)"/>'
    yield '<rect width="960" height="206" fill="url(#upper-left-sunwash)"/>'
    # Seamless radial twilight scrim behind upper-left typography (no hard oval edge)
    yield '<rect width="960" height="206" fill="url(#title-scrim)"/>'

    # Delicate twilight stars in the deeper indigo upper-right zenith
    stars = [
        (486, 22, 1.2, 0.72), (552, 34, 1.0, 0.56), (626, 18, 1.5, 0.82),
        (696, 40, 1.1, 0.60), (754, 20, 1.3, 0.78), (826, 28, 1.0, 0.64),
        (888, 16, 1.4, 0.80), (928, 42, 1.1, 0.56), (434, 38, 0.9, 0.44),
        (590, 52, 0.9, 0.44), (796, 52, 1.0, 0.50), (912, 76, 0.9, 0.40),
    ]
    for sx, sy, sr, sop in stars:
        yield f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{CREAM}" opacity="{sop}"/>'
    for sx, sy in [(626, 18), (888, 16)]:
        yield (
            f'<path d="M{sx-4.5} {sy}L{sx} {sy-1}L{sx+4.5} {sy}L{sx} {sy+1}Z'
            f'M{sx} {sy-4.5}L{sx+1} {sy}L{sx} {sy+4.5}L{sx-1} {sy}Z" '
            f'fill="{CREAM}" opacity="0.68"/>'
        )

    # Warm sunset orb framed cleanly in the sky gap between lighthouse and ship bow
    yield '<circle cx="292" cy="162" r="134" fill="url(#sun-halo)"/>'
    yield '<circle cx="292" cy="165" r="32" fill="url(#sun-disc)"/>'
    yield '<circle cx="292" cy="165" r="32" fill="none" stroke="#fff8e3" stroke-width="1.2" opacity="0.58"/>'

    # Sculpted twilight clouds (warm coral undersides, cool indigo tops, clear of typography)
    yield (
        '<path d="M460 62 C474 50 498 50 512 58 C526 46 556 46 572 58 '
        'C588 53 608 56 618 64 L634 66 C638 68 636 72 628 72 L450 72 '
        'C444 72 444 66 452 64 Z" fill="url(#cloud-high)" opacity="0.72"/>'
    )
    yield '<path d="M454 71 Q542 74 628 71" fill="none" stroke="#ffb38a" stroke-width="1.3" opacity="0.62"/>'

    yield (
        '<path d="M698 50 C712 38 740 37 756 47 C772 35 808 35 826 48 '
        'C842 43 866 46 876 54 L896 56 C902 58 900 62 892 62 L686 62 '
        'C680 62 680 56 688 54 Z" fill="url(#cloud-high)" opacity="0.60"/>'
    )
    yield '<path d="M690 61 Q790 64 890 61" fill="none" stroke="#f0927c" stroke-width="1.1" opacity="0.50"/>'

    yield (
        '<path d="M190 135 C204 125 226 124 240 131 C254 121 280 123 294 133 '
        'L314 136 C320 138 318 142 310 142 L180 142 C174 142 174 137 182 136 Z" '
        'fill="url(#cloud-warm)" opacity="0.80"/>'
    )
    yield '<path d="M184 141 Q247 144 310 141" fill="none" stroke="#fff1cf" stroke-width="1.5" opacity="0.78"/>'

    yield (
        '<path d="M356 106 C370 94 396 93 412 102 C428 89 464 89 482 102 '
        'C498 96 520 98 530 107 L550 110 C556 112 554 116 544 116 L344 116 '
        'C338 116 338 110 346 108 Z" fill="url(#cloud-warm)" opacity="0.72"/>'
    )
    yield '<path d="M348 115 Q444 118 542 115" fill="none" stroke="#ffcca0" stroke-width="1.3" opacity="0.64"/>'

    # Distant seabirds in clean silhouettes near sunset
    for bx, by, sc in [(364, 134, 1.0), (380, 127, 0.82), (392, 139, 0.72), (226, 152, 0.84), (240, 147, 0.68)]:
        w, h = 7.4 * sc, 2.9 * sc
        yield (
            f'<path d="M{_f(bx-w)} {_f(by)} Q{_f(bx-w*0.45)} {_f(by-h)} {_f(bx)} {_f(by+0.6)} '
            f'Q{_f(bx+w*0.45)} {_f(by-h)} {_f(bx+w)} {_f(by)}" '
            f'fill="none" stroke="#3c2b59" stroke-width="{_f(1.3*sc)}" stroke-linecap="round" opacity="0.72"/>'
        )
    yield '</g>'


def _distant_hills():
    yield '<g id="distant-hills">'
    # Layer 1: Farthest atmospheric coastal range (kept lower behind lighthouse lantern for pure silhouette)
    yield (
        '<path d="M0 182 C44 174 88 172 138 178 C184 184 224 190 268 190 '
        'C318 190 356 172 412 166 C466 160 518 178 574 182 '
        'C634 186 692 169 758 166 C824 163 896 176 960 171 L960 206 L0 206 Z" '
        'fill="url(#hill-far)"/>'
    )
    # Warm sunset rim on left-facing distant slopes
    yield (
        '<path d="M0 182 C44 174 88 172 138 178 '
        'M336 182 C364 174 388 169 412 166 C430 164 446 166 462 169 '
        'M696 173 C720 168 740 166 758 166" '
        'fill="none" stroke="#ffba94" stroke-width="1.2" opacity="0.54"/>'
    )

    # Layer 2: Mid-distance indigo coastal hills
    yield (
        '<path d="M0 190 C44 184 92 184 142 190 C184 195 218 198 258 197 '
        'C298 196 334 186 378 185 C424 184 466 194 522 197 '
        'C610 201 742 192 850 186 C896 183 932 186 960 189 L960 206 L0 206 Z" '
        'fill="url(#hill-mid)"/>'
    )
    yield (
        '<path d="M328 191 C346 187 362 185 378 185" '
        'fill="none" stroke="#d97d7e" stroke-width="1.1" opacity="0.44"/>'
    )

    # Layer 3: Far harbor spit & subtle distant gantry cranes fading into evening haze
    yield (
        '<path d="M0 198 C64 194 140 196 218 199 C272 201 326 197 382 197 '
        'C426 197 456 201 504 202 L960 202 L960 206 L0 206 Z" fill="url(#hill-near)"/>'
    )
    for cx, sc in [(340, 0.90), (366, 0.76)]:
        y0 = 198.5
        h = 19.0 * sc
        boom_l = 15.0 * sc
        yield (
            f'<g opacity="0.48" stroke="#302959" fill="none" stroke-linecap="round">'
            f'<path d="M{_f(cx)} {_f(y0)} L{_f(cx+2*sc)} {_f(y0-h)} L{_f(cx+5*sc)} {_f(y0)} '
            f'M{_f(cx-6*sc)} {_f(y0-h*0.72)} L{_f(cx+boom_l)} {_f(y0-h*0.84)} '
            f'M{_f(cx+2*sc)} {_f(y0-h)} L{_f(cx+boom_l-1*sc)} {_f(y0-h*0.84)} '
            f'M{_f(cx+2*sc)} {_f(y0-h)} L{_f(cx-5*sc)} {_f(y0-h*0.72)}" stroke-width="{_f(1.2*sc)}"/>'
            f'<circle cx="{_f(cx+2*sc)}" cy="{_f(y0-h-1)}" r="{_f(1.0*sc)}" fill="{CORAL}" stroke="none"/>'
            f'</g>'
        )
    yield '</g>'


def _water_base():
    yield '<g id="water">'
    yield '<rect x="0" y="202" width="960" height="138" fill="url(#water-grad)"/>'
    # Seamless vertical sunset sheen fade (no hard lower edge)
    yield '<rect x="0" y="202" width="960" height="58" fill="url(#water-horizon-fade)"/>'
    yield '<rect x="0" y="202" width="960" height="110" fill="url(#water-sun-pool)"/>'

    # Crisp horizon waterline highlight
    yield '<line x1="0" y1="202.5" x2="960" y2="202.5" stroke="#ffc4a2" stroke-width="1" opacity="0.42"/>'

    # Sun reflection shimmer column across the harbor channel
    sun_ripples_a = [
        (272, 205, 42, 2.0, CREAM, 0.80),
        (262, 211, 58, 2.3, "#ffd59e", 0.72),
        (270, 218, 46, 2.2, CREAM, 0.76),
        (256, 226, 68, 2.6, CORAL, 0.62),
        (274, 234, 38, 2.3, CREAM, 0.74),
        (250, 244, 78, 2.8, "#ffaa82", 0.56),
        (266, 255, 52, 2.6, CREAM, 0.66),
        (244, 268, 86, 3.0, CORAL, 0.46),
        (264, 282, 54, 2.8, "#ffd099", 0.50),
        (246, 300, 74, 3.0, CORAL, 0.34),
        (260, 316, 48, 2.6, "#ffba8c", 0.30),
        (268, 329, 34, 2.2, CREAM, 0.24),
    ]
    yield '<g class="glint-a">'
    for rx, ry, rw, rh, col, op in sun_ripples_a:
        yield f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="{_f(rh/2)}" fill="{col}" opacity="{op}"/>'
    yield '</g>'

    sun_ripples_b = [
        (280, 208, 26, 1.8, CREAM, 0.86),
        (252, 214, 20, 1.8, CORAL, 0.54),
        (310, 221, 24, 2.0, "#ffbe8c", 0.58),
        (282, 230, 30, 2.2, CREAM, 0.78),
        (242, 239, 26, 2.2, CORAL, 0.46),
        (312, 249, 28, 2.3, "#ff9e7d", 0.48),
        (276, 261, 34, 2.5, CREAM, 0.62),
        (236, 275, 24, 2.3, CORAL, 0.40),
        (316, 290, 30, 2.3, "#ffaa80", 0.36),
        (252, 308, 42, 2.5, "#ff9a78", 0.28),
        (284, 322, 26, 2.2, CREAM, 0.26),
    ]
    yield '<g class="glint-b">'
    for rx, ry, rw, rh, col, op in sun_ripples_b:
        yield f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="{_f(rh/2)}" fill="{col}" opacity="{op}"/>'
    yield '</g>'

    # Subtle ambient teal & indigo water wave lines across harbor depth
    static_waves = [
        (198, 214, 34, 1.5, "#4d7c94", 0.34), (364, 216, 46, 1.5, "#4d7c94", 0.30),
        (174, 228, 42, 1.7, "#315f7c", 0.36), (348, 240, 52, 1.8, "#2f5f7d", 0.38),
        (194, 254, 38, 1.8, "#2a5675", 0.40), (332, 266, 42, 1.8, TEAL, 0.26),
        (180, 312, 60, 2.0, "#1c4566", 0.48), (342, 316, 72, 2.2, "#1e4a6b", 0.46),
        (456, 320, 92, 2.2, "#1a4263", 0.46), (616, 327, 110, 2.4, "#1a4263", 0.44),
        (786, 318, 96, 2.2, "#1d486a", 0.44), (518, 307, 76, 1.9, TEAL, 0.22),
        (706, 309, 84, 2.0, TEAL, 0.20), (842, 302, 68, 1.9, "#285878", 0.36),
        (904, 244, 40, 1.7, "#33617e", 0.30), (912, 268, 36, 1.9, "#255070", 0.34),
    ]
    for wx, wy, ww, wh, col, op in static_waves:
        yield f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="{_f(wh/2)}" fill="{col}" opacity="{op}"/>'

    # Gently drifting teal & warm lighthouse/sunset water glints
    drift_glints = [
        (218, 242, 22, 1.6, TEAL, 0.44),
        (340, 254, 26, 1.8, TEAL, 0.46),
        (212, 298, 30, 1.9, TEAL, 0.38),
        (356, 304, 34, 1.9, TEAL, 0.34),
        (482, 313, 42, 1.9, TEAL, 0.30),
        (658, 315, 38, 1.9, TEAL, 0.28),
        (798, 310, 32, 1.9, TEAL, 0.30),
        (98, 318, 30, 2.0, "#ffbc8c", 0.36),
        (116, 327, 24, 1.8, CREAM, 0.30),
        (104, 334, 18, 1.6, CORAL, 0.24),
    ]
    yield '<g class="glint-c">'
    for gx, gy, gw, gh, col, op in drift_glints:
        yield f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="{_f(gh/2)}" fill="{col}" opacity="{op}"/>'
    yield '</g>'

    yield '</g>'


def _reflections():
    yield '<g id="cargo-reflections">'
    # Soft broken reflections of container & bridge colors on foreground harbor water
    reflections = [
        (456, 296, 94, 3.6, "#2c6d96", 0.26),
        (470, 304, 72, 2.8, TEAL, 0.22),
        (594, 296, 98, 3.6, CORAL, 0.24),
        (610, 305, 76, 2.8, "#e2a44c", 0.20),
        (768, 294, 68, 3.2, CREAM, 0.18),
        (782, 302, 50, 2.5, "#ffd49e", 0.14),
    ]
    for rx, ry, rw, rh, col, op in reflections:
        yield f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="{_f(rh/2)}" fill="{col}" opacity="{op}"/>'
    yield '</g>'


def _lighthouse_headland():
    yield '<g id="lighthouse-headland">'

    # Long soft shadow cast by headland & stone jetty down-right across the water
    yield (
        '<path d="M10 318 L244 286 L286 295 L252 316 L198 335 L10 340 Z" '
        'fill="url(#water-shadow)" opacity="0.82"/>'
    )

    # 2.5D Stone Jetty / Breakwater extending into harbor channel (shared DX, DY)
    jx, jy = 128.0, 286.0
    p = lambda u, v, z: _pt(jx, jy, u, v, z)

    for pu in (18, 42, 66, 90):
        px, py = p(pu, 0, 0)
        yield f'<rect x="{_f(px-2.5)}" y="{_f(py-1)}" width="5" height="11" rx="1" fill="#131936"/>'
        yield f'<rect x="{_f(px-2.5)}" y="{_f(py-1)}" width="1.8" height="10" fill="#464b75" opacity="0.65"/>'
        yield f'<rect x="{_f(px-2)}" y="{_f(py+10)}" width="4" height="8" rx="1" fill="#081427" opacity="0.55"/>'

    yield from _box_faces(
        jx, jy, 0, 0, 0, 102, 28, 15,
        top="url(#pier-top)",
        front="url(#pier-front)",
        right="#171d3d",
        rim=CREAM,
    )
    yield _poly([p(102, 0, 0), p(102, 28, 0), p(102, 28, 15), p(102, 0, 15)], "url(#teal-side-bounce)")

    for su in (22, 46, 70, 90):
        yield _line(p(su, 0, 15), p(su, 28, 15), "#3b2f58", 0.9, 0.45)
        yield _line(p(su, 0, 0), p(su, 0, 15), "#151936", 0.9, 0.5)
    yield _line(p(0, 0, 8), p(102, 0, 8), "#141835", 0.9, 0.42)
    yield _line(p(0, 0, 14.5), p(102, 0, 14.5), "#ffa888", 1.1, 0.48)

    # Jetty waterline foam trim
    yield (
        f'<path d="M{_f(jx-6)} {_f(jy+1.5)} Q{_f(jx+50)} {_f(jy+4.5)} {_f(jx+106)} {_f(jy+1)} '
        f'L{_f(jx+119)} {_f(jy-7)}" fill="none" stroke="{TEAL}" stroke-width="1.6" '
        f'stroke-linecap="round" opacity="0.52"/>'
    )

    # 2.5D Wooden Crate & Mooring Bollards on jetty with directional cast shadows
    yield _poly([p(56, 9, 15), p(76, 9, 15), p(83, 14, 15), p(63, 14, 15)], "#191536", 0.50)
    yield from _box_faces(
        jx, jy, 54, 10, 15, 13, 10, 9,
        top="#f2b98a", front="#b7685a", right="#5d3247", rim=CREAM,
    )
    yield _line(p(54, 10, 15), p(67, 10, 24), "#783f44", 0.9, 0.55)

    for bu in (30, 80):
        bx, by = p(bu, 4, 15)
        yield f'<ellipse cx="{_f(bx+3.8)}" cy="{_f(by+0.8)}" rx="5.4" ry="1.8" fill="#181536" opacity="0.54"/>'
        yield f'<rect x="{_f(bx-2.2)}" y="{_f(by-6)}" width="4.4" height="6" rx="1" fill="#2c3059"/>'
        yield f'<ellipse cx="{_f(bx)}" cy="{_f(by-6)}" rx="2.8" ry="1.3" fill="#ffbe96"/>'

    # Slender teal harbor end-beacon post
    tx, ty = p(96, 14, 15)
    yield _poly([(tx, ty), (tx+15, ty+3.5), (tx+17, ty+1.5), (tx+2, ty-1)], "#171434", 0.48)
    yield f'<rect x="{_f(tx-1.6)}" y="{_f(ty-26)}" width="3.2" height="26" fill="#2b325c"/>'
    yield f'<rect x="{_f(tx-1.6)}" y="{_f(ty-26)}" width="1.1" height="26" fill="{CREAM}" opacity="0.58"/>'
    yield f'<circle cx="{_f(tx)}" cy="{_f(ty-27)}" r="11" fill="url(#teal-halo)" class="beacon-dot"/>'
    yield f'<circle cx="{_f(tx)}" cy="{_f(ty-27)}" r="2.6" fill="#e6fffd"/>'

    # Faceted 2.5D Rocky Headland / Cliff
    yield (
        '<path d="M-4 304 C28 312 72 318 118 314 C150 311 176 300 192 292 '
        'L198 296 C178 308 148 320 112 323 C66 326 24 320 -4 313 Z" '
        'fill="#081427" opacity="0.68"/>'
    )
    yield _poly([(-4, 260), (42, 246), (118, 244), (168, 258), (186, 291), (126, 308), (44, 312), (-4, 304)], "#26254e")
    yield _poly([(-4, 260), (26, 247), (76, 242), (132, 244), (156, 253), (122, 263), (58, 264), (-4, 266)], "#6b4c73")
    yield _poly([(16, 249), (74, 243), (128, 245), (144, 251), (104, 256), (48, 256)], "#95647a")
    yield (
        '<path d="M-2 260 L26 247 L76 242 L132 244 L156 253" '
        'fill="none" stroke="#ffba96" stroke-width="1.5" opacity="0.76"/>'
    )
    yield _poly([(-4, 266), (58, 264), (48, 311), (-4, 304)], "#302959")
    yield _poly([(58, 264), (122, 263), (126, 308), (48, 311)], "#25244c")
    yield _poly([(122, 263), (156, 253), (170, 271), (146, 299), (126, 308)], "#171a3a")
    yield _poly([(156, 253), (174, 264), (186, 291), (146, 299), (170, 271)], "#121633")
    # Teal reflected water bounce on wet lower-right cliff face
    yield _poly([(136, 295), (186, 287), (188, 292), (144, 305)], TEAL, 0.26)
    yield _poly([(10, 268), (38, 267), (26, 290), (4, 288)], "#483a6e", 0.65)
    yield _poly([(64, 267), (98, 266), (86, 292), (58, 290)], "#383163", 0.58)

    # Crisp shoreline foam hugging the headland base
    yield (
        '<path d="M-4 305 C26 312 68 316 116 311 C146 308 172 299 189 291" '
        'fill="none" stroke="#fff1cf" stroke-width="2.1" stroke-linecap="round" opacity="0.60"/>'
    )
    yield (
        '<path d="M6 311 C38 317 78 320 122 315 C150 312 174 304 192 295" '
        'fill="none" stroke="#66e5dc" stroke-width="1.5" stroke-linecap="round" opacity="0.48"/>'
    )

    # Long soft directional cast shadows from cottage & lighthouse down-right across headland and pier
    yield _poly([(48, 254), (74, 245), (112, 256), (88, 264)], "#151334", 0.50)
    yield _poly([(114, 256), (132, 249), (224, 274), (196, 282)], "#141333", 0.48)

    # 2.5D Keeper's Cottage (shared oblique projection DX, DY)
    cx, cy = 24.0, 256.0
    cp = lambda u, v, z: _pt(cx, cy, u, v, z)
    yield _poly([cp(-2, -1, 0), cp(46, -1, 0), cp(52, 26, 0), cp(2, 26, 0)], "#151231", 0.58)
    yield _poly([cp(42, 0, 0), cp(42, 24, 0), cp(42, 24, 21), cp(42, 12, 33), cp(42, 0, 21)], "#2c2b56")
    yield _poly([cp(42, 0, 0), cp(42, 24, 0), cp(42, 24, 21), cp(42, 0, 21)], "url(#teal-side-bounce)", 0.52)
    yield _poly([cp(0, 0, 0), cp(42, 0, 0), cp(42, 0, 21), cp(0, 0, 21)], "#e3d6cb")
    yield _poly([cp(0, 0, 18), cp(42, 0, 18), cp(42, 0, 21), cp(0, 0, 21)], "#29224a", 0.38)
    yield _poly([cp(-3, -2, 20), cp(45, -2, 20), cp(44, 12, 34), cp(-2, 12, 34)], "#e06b58")
    yield _poly([cp(-2, 12, 34), cp(44, 12, 34), cp(45, 26, 20), cp(-1, 26, 20)], "#8d3f4d")
    yield _line(cp(-2, 12, 34), cp(44, 12, 34), CREAM, 1.4, 0.82)
    yield _line(cp(-3, -2, 20), cp(-2, 12, 34), "#ffc5a0", 1.3, 0.74)
    yield from _box_faces(cx, cy, 8, 12, 29, 6, 5, 11, top=CREAM, front="#c46b60", right="#4a2e4d")
    for wx in (7, 29):
        p1, p2 = cp(wx, 0, 13), cp(wx + 7, 0, 6)
        yield f'<rect x="{_f(p1[0])}" y="{_f(p1[1])}" width="{_f(p2[0]-p1[0])}" height="{_f(p2[1]-p1[1])}" rx="0.8" fill="#1d1c3f"/>'
        yield f'<rect x="{_f(p1[0]+1)}" y="{_f(p1[1]+1)}" width="{_f(p2[0]-p1[0]-2)}" height="{_f(p2[1]-p1[1]-2)}" fill="#ffd686"/>'
    d1, d2 = cp(18, 0, 11), cp(25, 0, 0)
    yield f'<rect x="{_f(d1[0])}" y="{_f(d1[1])}" width="{_f(d2[0]-d1[0])}" height="{_f(d2[1]-d1[1])}" rx="1" fill="#3a2f59"/>'

    # Iconic Tapered 2.5D Lighthouse Tower (center x=112, base y=256, gallery y=169)
    lx = 112.0
    base_y = 256.0
    top_y = 169.0
    r_bot = 16.5
    r_top = 10.2

    # Stone plinth & ambient occlusion at tower base
    yield f'<ellipse cx="{lx}" cy="{base_y+2}" rx="23" ry="6.5" fill="#141230" opacity="0.68"/>'
    yield (
        f'<path d="M{lx-20} {base_y} L{lx-18.5} {base_y-8} Q{lx} {base_y-11.5} {lx+18.5} {base_y-8} '
        f'L{lx+20} {base_y} Q{lx} {base_y+4.5} {lx-20} {base_y} Z" fill="#353161"/>'
    )
    yield (
        f'<path d="M{lx-18.5} {base_y-8} Q{lx} {base_y-11.5} {lx+18.5} {base_y-8}" '
        f'fill="none" stroke="#ffbc98" stroke-width="1.2" opacity="0.68"/>'
    )

    # Sweeping translucent lantern beam radiating cleanly into open dusk channel
    yield (
        '<g class="beam-glow" opacity="0.42">'
        f'<polygon points="{lx+6},151 428,112 428,180 {lx+6},162" fill="url(#lh-beam)"/>'
        '</g>'
    )

    def _lh_r(y):
        t = (base_y - y) / (base_y - top_y)
        return r_bot + (r_top - r_bot) * t

    bands = [
        (249, 232, CREAM),
        (232, 215, CORAL),
        (215, 198, CREAM),
        (198, 182, CORAL),
        (182, 169, CREAM),
    ]
    for y0, y1, col in bands:
        rb = _lh_r(y0)
        rt = _lh_r(y1)
        yield (
            f'<path d="M{_f(lx-rb)} {_f(y0)} L{_f(lx-rt)} {_f(y1)} '
            f'Q{_f(lx)} {_f(y1+2.6)} {_f(lx+rt)} {_f(y1)} '
            f'L{_f(lx+rb)} {_f(y0)} Q{_f(lx)} {_f(y0+3.2)} {_f(lx-rb)} {_f(y0)} Z" fill="{col}"/>'
        )

    yield (
        f'<path d="M{_f(lx-r_bot)} {_f(base_y-7)} L{_f(lx-r_top)} {_f(top_y)} '
        f'Q{_f(lx)} {_f(top_y+2.5)} {_f(lx+r_top)} {_f(top_y)} '
        f'L{_f(lx+r_bot)} {_f(base_y-7)} Q{_f(lx)} {_f(base_y-3.5)} {_f(lx-r_bot)} {_f(base_y-7)} Z" '
        f'fill="url(#lh-shade)"/>'
    )
    yield _line((lx - r_bot + 0.8, base_y - 7), (lx - r_top + 0.8, top_y), CREAM, 1.4, 0.86)

    for wy in (188, 210):
        yield f'<rect x="{_f(lx-4.2)}" y="{wy}" width="4.4" height="7.5" rx="2.1" fill="#18173c"/>'
        yield f'<rect x="{_f(lx-3.4)}" y="{wy+1.2}" width="2.4" height="4.8" rx="1.1" fill="#ffd88c" opacity="0.90"/>'
    yield f'<path d="M{_f(lx-5.5)} 248 V238 A4.2 4.2 0 0 1 {_f(lx+2.9)} 238 V248 Z" fill="#1c1b42"/>'

    # Gallery underside ambient occlusion
    yield (
        f'<path d="M{_f(lx-r_top-0.5)} {_f(top_y)} Q{_f(lx)} {_f(top_y+5.5)} {_f(lx+r_top+0.5)} {_f(top_y)} '
        f'L{_f(lx+r_top+1.3)} {_f(top_y+7)} Q{_f(lx)} {_f(top_y+10.5)} {_f(lx-r_top-1.3)} {_f(top_y+7)} Z" '
        f'fill="#141334" opacity="0.65"/>'
    )

    # Cantilevered Gallery Deck + Railing
    yield (
        f'<path d="M{_f(lx-14.5)} 164 L{_f(lx+14.5)} 164 L{_f(lx+13.5)} 170 '
        f'Q{_f(lx)} 173.5 {_f(lx-13.5)} 170 Z" fill="#302959"/>'
    )
    yield f'<ellipse cx="{lx}" cy="164" rx="14.6" ry="3.2" fill="#e89a84"/>'
    yield f'<ellipse cx="{lx}" cy="164" rx="13.2" ry="2.4" fill="#3b3464"/>'
    for rx_off in (-13.5, -8.5, -3.0, 3.0, 8.5, 13.5):
        yield _line((lx + rx_off, 164.5), (lx + rx_off, 159.0), "#d0bcc3" if rx_off < 0 else "#45416e", 0.9, 0.85)
    yield f'<path d="M{_f(lx-14)} 159 Q{lx} 162 {_f(lx+14)} 159" fill="none" stroke="{CREAM}" stroke-width="1.1" opacity="0.84"/>'

    # Lantern Room & Glow
    yield f'<circle cx="{lx}" cy="155" r="32" fill="url(#lantern-halo)"/>'
    yield f'<rect x="{_f(lx-8.2)}" y="147" width="16.4" height="16.5" rx="1.5" fill="#ffd98a"/>'
    yield f'<rect x="{_f(lx-6.2)}" y="148.5" width="9.2" height="13.5" rx="1" fill="#fff8e0"/>'
    for mx in (-8.2, -3.0, 2.8, 8.2):
        yield _line((lx + mx, 147), (lx + mx, 163.5), "#2c2654", 1.1, 0.85)

    # Cupola Dome & Finial
    yield (
        f'<path d="M{_f(lx-10.2)} 147.5 Q{lx} 135.5 {_f(lx+10.2)} 147.5 '
        f'Q{lx} 149.5 {_f(lx-10.2)} 147.5 Z" fill="#d85e50"/>'
    )
    yield (
        f'<path d="M{lx} 141.5 Q{_f(lx+7.5)} 143 {_f(lx+10.2)} 147.5 '
        f'Q{_f(lx+5)} 149 {lx} 148.6 Z" fill="#282352" opacity="0.72"/>'
    )
    yield f'<path d="M{_f(lx-9.5)} 147 Q{_f(lx-5)} 139.5 {lx} 139.5" fill="none" stroke="{CREAM}" stroke-width="1.2" opacity="0.80"/>'
    yield _line((lx, 139), (lx, 131), CREAM, 1.3, 0.90)
    yield f'<circle cx="{lx}" cy="136.5" r="2.1" fill="{CORAL}"/>'
    yield f'<circle cx="{lx}" cy="131" r="1.4" fill="{CREAM}"/>'
    yield '</g>'


def _buoy(bx, by, scale, cls):
    """Draw a 2.5D shaded maritime channel buoy with subtle bobbing motion."""
    yield f'<g transform="translate({_f(bx)} {_f(by)}) scale({_f(scale)})">'
    yield '<ellipse cx="0" cy="3" rx="18" ry="4.5" fill="#081427" opacity="0.48"/>'
    yield f'<ellipse cx="0" cy="2.8" rx="15" ry="3.4" fill="none" stroke="{TEAL}" stroke-width="1.1" opacity="0.48"/>'
    yield f'<ellipse cx="2" cy="4.2" rx="22" ry="5.0" fill="none" stroke="{TEAL}" stroke-width="0.8" opacity="0.24"/>'

    yield f'<g class="{cls}">'
    yield '<path d="M-11 0 C-11 4 11 4 11 0 Z" fill="#121e3c"/>'
    yield '<path d="M-11 0 L-9 -12 Q0 -14.5 9 -12 L11 0 Q0 3.2 -11 0 Z" fill="#e86e56"/>'
    yield '<path d="M-10 -4.5 L-9.3 -8.2 Q0 -10.2 9.3 -8.2 L10 -4.5 Q0 -2.2 -10 -4.5 Z" fill="#fff1cf"/>'
    yield '<path d="M1 -13.2 Q6.5 -12.8 9 -12 L11 0 Q5.5 1.8 1 1.6 Z" fill="#232250" opacity="0.62"/>'
    yield '<path d="M6 -3 L10.5 -1 L11 0 Q8 1.2 5.5 1 Z" fill="#66e5dc" opacity="0.36"/>'
    yield '<ellipse cx="0" cy="-12" rx="9.0" ry="2.4" fill="#ffb894"/>'
    yield '<line x1="-9.5" y1="-1" x2="-8.2" y2="-11.5" stroke="#fff1cf" stroke-width="1.2" opacity="0.76"/>'

    yield (
        '<path d="M-5.2 -12 L-1.8 -31 M5.2 -12 L1.8 -31 '
        'M-4.2 -18 L4.2 -18 M-3.0 -25 L3.0 -25 '
        'M-4.2 -18 L3.0 -25 M4.2 -18 L-3.0 -25" '
        'stroke="#2d345c" stroke-width="1.3" stroke-linecap="round" fill="none"/>'
    )
    yield '<line x1="-5.2" y1="-12" x2="-1.8" y2="-31" stroke="#ffd8b5" stroke-width="0.8" opacity="0.78"/>'
    yield '<rect x="-3.4" y="-33.5" width="6.8" height="3.2" rx="1" fill="#283159"/>'
    yield '<circle cx="0" cy="-35.5" r="12" fill="url(#teal-halo)" class="beacon-dot"/>'
    yield '<circle cx="0" cy="-35.5" r="2.7" fill="#eafffd"/>'
    yield '</g>'
    yield '</g>'


def _container(ox, oy, u0, v0, z0, label, prefix, text_fill, shadow_fill, top_ao=False):
    """Draw a beveled 2.5D shipping container in the shared oblique projection."""
    du, dv, dz = 128.0, 44.0, 53.0
    p = lambda u, v, z: _pt(ox, oy, u, v, z)
    u1, v1, z1 = u0 + du, v0 + dv, z0 + dz

    # Ambient occlusion contact shadow underneath container
    yield _poly(
        [p(u0 - 1, v0 - 1, z0), p(u1 + 2, v0 - 1, z0), p(u1 + 3, v1 + 2, z0), p(u0, v1 + 2, z0)],
        "#111230", 0.56,
    )

    # Main 3 oblique faces
    yield _poly([p(u1, v0, z0), p(u1, v1, z0), p(u1, v1, z1), p(u1, v0, z1)], f"url(#{prefix}-right)")
    yield _poly([p(u0, v0, z0), p(u1, v0, z0), p(u1, v0, z1), p(u0, v0, z1)], f"url(#{prefix}-front)")
    yield _poly([p(u0, v0, z1), p(u1, v0, z1), p(u1, v1, z1), p(u0, v1, z1)], f"url(#{prefix}-top)")

    # Reflected teal water light on shaded right side face
    yield _poly([p(u1, v0, z0), p(u1, v1, z0), p(u1, v1, z1), p(u1, v0, z1)], "url(#teal-side-bounce)", 0.70)

    # Top roof corrugation ribs
    for ru in range(14, int(du) - 10, 14):
        yield _line(p(u0 + ru, v0 + 4, z1), p(u0 + ru, v1 - 4, z1), "#141638", 1.0, 0.16)
        yield _line(p(u0 + ru + 1.4, v0 + 4, z1), p(u0 + ru + 1.4, v1 - 4, z1), CREAM, 0.85, 0.18)

    # Right end-face container double-door seam & vertical locking bars
    mid_v = v0 + dv * 0.5
    yield _line(p(u1, mid_v, z0 + 4), p(u1, mid_v, z1 - 4), "#0d122e", 1.2, 0.55)
    for lv in (v0 + dv * 0.34, v0 + dv * 0.66):
        yield _line(p(u1, lv, z0 + 5), p(u1, lv, z1 - 5), "#88c6d8", 0.9, 0.28)

    # Front face beveled recessed frame
    fx, fy_top = p(u0, v0, z1)
    fy_bot = p(u0, v0, z0)[1]
    fw = du
    fh = fy_bot - fy_top
    b = 4.2

    # Chamfered bevel border polygons
    yield _poly([(fx + b, fy_top + b), (fx + fw - b, fy_top + b), (fx + fw, fy_top), (fx, fy_top)], "#fff1cf", 0.24)
    yield _poly([(fx + b, fy_bot - b), (fx + fw - b, fy_bot - b), (fx + fw, fy_bot), (fx, fy_bot)], "#101433", 0.40)
    yield _poly([(fx, fy_top), (fx + b, fy_top + b), (fx + b, fy_bot - b), (fx, fy_bot)], "#fff1cf", 0.18)
    yield _poly([(fx + fw - b, fy_top + b), (fx + fw, fy_top), (fx + fw, fy_bot), (fx + fw - b, fy_bot - b)], "#0f1330", 0.30)

    # Inner recessed panel top shadow & lower bounce lip
    yield f'<rect x="{_f(fx+b)}" y="{_f(fy_top+b)}" width="{_f(fw-2*b)}" height="2.4" fill="#101330" opacity="0.30"/>'
    yield f'<rect x="{_f(fx+b)}" y="{_f(fy_bot-b-1.8)}" width="{_f(fw-2*b)}" height="1.8" fill="{CREAM}" opacity="0.18"/>'

    # Side corrugation ribs flanking the clean central typography panel
    for rx in (fx + 9.0, fx + 15.0, fx + fw - 17.0, fx + fw - 11.0):
        yield f'<rect x="{_f(rx)}" y="{_f(fy_top+b+3)}" width="2.1" height="{_f(fh-2*b-6)}" rx="0.6" fill="#0f1433" opacity="0.22"/>'
        yield f'<rect x="{_f(rx+2.1)}" y="{_f(fy_top+b+3)}" width="1.1" height="{_f(fh-2*b-6)}" rx="0.4" fill="{CREAM}" opacity="0.16"/>'

    # Corner twist-lock castings
    for cx_off in (1.2, fw - 6.4):
        for cy_off in (1.2, fh - 6.2):
            yield f'<rect x="{_f(fx+cx_off)}" y="{_f(fy_top+cy_off)}" width="5.2" height="5.0" rx="0.8" fill="#121636" opacity="0.36"/>'

    # Extra overhang AO band along upper front edge for lower-tier containers
    if top_ao:
        yield f'<rect x="{_f(fx)}" y="{_f(fy_top)}" width="{_f(fw)}" height="4.2" fill="#0e112e" opacity="0.34"/>'

    # Crisp specular sunset bevel rim highlights along top-left & left vertical edge
    yield _line(p(u0, v0, z1), p(u0, v1, z1), CREAM, 1.55, 0.88)
    yield _line(p(u0, v0, z1), p(u1, v0, z1), CREAM, 1.35, 0.74)
    yield _line(p(u0, v0, z0), p(u0, v0, z1), "#ffd8b0", 1.35, 0.62)
    yield _line(p(u1, v0, z0), p(u1, v0, z1), "#0d112d", 1.0, 0.44)

    # High-contrast bold language label centered cleanly on the front face
    tx = fx + fw * 0.5
    ty = fy_top + fh * 0.5 + 9.5
    fsize = 26 if len(label) >= 5 else 28
    yield (
        f'<text x="{_f(tx+1.2)}" y="{_f(ty+1.4)}" text-anchor="middle" '
        f'font-family="{FONT_STACK}" font-size="{fsize}" font-weight="800" '
        f'letter-spacing="0.4" fill="{shadow_fill}" opacity="0.48">{escape(label)}</text>'
    )
    yield (
        f'<text x="{_f(tx)}" y="{_f(ty)}" text-anchor="middle" '
        f'font-family="{FONT_STACK}" font-size="{fsize}" font-weight="800" '
        f'letter-spacing="0.4" fill="{text_fill}">{escape(label)}</text>'
    )


def _cargo_vessel():
    """Draw the hero 2.5D cargo vessel on the right side in exact oblique projection."""
    ox, oy = 382.0, 280.0
    p = lambda u, v, z=0.0: _pt(ox, oy, u, v, z)

    yield '<g id="cargo-vessel">'

    # 1. Soft long cast shadow of the hull on the harbor water (down-and-right)
    s_hull = [
        p(8, 28, 0), p(66, 0, 0), p(468, 0, 0), p(468, 78, 0),
        (p(468, 78, 0)[0] + 36, p(468, 78, 0)[1] + 16),
        (p(468, 0, 0)[0] + 38, p(468, 0, 0)[1] + 19),
        (p(62, 0, 0)[0] + 22, p(62, 0, 0)[1] + 17),
        (p(8, 28, 0)[0] + 16, p(8, 28, 0)[1] + 13),
    ]
    yield _poly(s_hull, "url(#water-shadow)")

    # Tight waterline ambient occlusion strip directly under the hull
    yield (
        f'<path d="M{_f(p(10, 38, 0)[0])} {_f(p(10, 38, 0)[1]+1)} '
        f'L{_f(p(68, 0, 0)[0])} {_f(p(68, 0, 0)[1]+2.5)} '
        f'L{_f(p(468, 0, 0)[0])} {_f(p(468, 0, 0)[1]+2.5)} '
        f'L{_f(p(468, 78, 0)[0])} {_f(p(468, 78, 0)[1]+2.5)} '
        f'L{_f(p(468, 0, 0)[0]+8)} {_f(p(468, 0, 0)[1]+7)} '
        f'L{_f(p(64, 0, 0)[0]+4)} {_f(p(64, 0, 0)[1]+7)} Z" '
        f'fill="#061122" opacity="0.74"/>'
    )

    # 2. Hull 2.5D Geometry (Shaded Stern Transom + Main Flank + Flared Bow)
    stern_face = [p(468, 0, 0), p(468, 78, 0), p(478, 78, 36), p(478, 0, 36)]
    yield _poly(stern_face, "#111b38")
    yield _poly(stern_face, "url(#hull-teal-bounce)", 0.80)
    yield _poly([p(468, 0, 0), p(468, 78, 0), p(470.5, 78, 8.5), p(470.5, 0, 8.5)], "#7d313d")

    bow_top = p(-14, 39, 46)
    bow_wl = p(8, 39, 0)
    sh_top = p(56, 0, 42)
    sh_mid = p(68, 0, 36)
    sh_wl = p(66, 0, 0)
    st_top = p(478, 0, 36)
    st_wl = p(468, 0, 0)

    hull_d = (
        f"M{_f(bow_top[0])} {_f(bow_top[1])} "
        f"Q{_f(p(-4, 20, 44)[0])} {_f(p(-4, 20, 44)[1])} {_f(sh_top[0])} {_f(sh_top[1])} "
        f"L{_f(sh_mid[0])} {_f(sh_mid[1])} "
        f"L{_f(st_top[0])} {_f(st_top[1])} "
        f"L{_f(st_wl[0])} {_f(st_wl[1])} "
        f"L{_f(sh_wl[0])} {_f(sh_wl[1])} "
        f"Q{_f(p(22, 16, 0)[0])} {_f(p(22, 16, 0)[1])} {_f(bow_wl[0])} {_f(bow_wl[1])} "
        f"Q{_f(p(-2, 39, 23)[0])} {_f(p(-2, 39, 23)[1])} {_f(bow_top[0])} {_f(bow_top[1])} Z"
    )
    yield f'<path d="{hull_d}" fill="url(#hull-side)"/>'

    # Sunlit bow-cheek flare catching upper-left sunset light
    bow_light_d = (
        f"M{_f(bow_top[0])} {_f(bow_top[1])} "
        f"Q{_f(p(-4, 20, 44)[0])} {_f(p(-4, 20, 44)[1])} {_f(sh_top[0])} {_f(sh_top[1])} "
        f"L{_f(p(46, 2, 15)[0])} {_f(p(46, 2, 15)[1])} "
        f"Q{_f(p(14, 22, 10)[0])} {_f(p(14, 22, 10)[1])} {_f(bow_wl[0])} {_f(bow_wl[1])} "
        f"Q{_f(p(-2, 39, 23)[0])} {_f(p(-2, 39, 23)[1])} {_f(bow_top[0])} {_f(bow_top[1])} Z"
    )
    yield f'<path d="{bow_light_d}" fill="#7c6382" opacity="0.30"/>'

    # Coral boot-topping waterline band along the hull flank
    boot_d = (
        f"M{_f(p(4, 39, 9.2)[0])} {_f(p(4, 39, 9.2)[1])} "
        f"Q{_f(p(22, 16, 9)[0])} {_f(p(22, 16, 9)[1])} {_f(p(67, 0, 9)[0])} {_f(p(67, 0, 9)[1])} "
        f"L{_f(p(470.5, 0, 9)[0])} {_f(p(470.5, 0, 9)[1])} "
        f"L{_f(st_wl[0])} {_f(st_wl[1])} "
        f"L{_f(sh_wl[0])} {_f(sh_wl[1])} "
        f"Q{_f(p(22, 16, 0)[0])} {_f(p(22, 16, 0)[1])} {_f(bow_wl[0])} {_f(bow_wl[1])} Z"
    )
    yield f'<path d="{boot_d}" fill="url(#hull-coral)"/>'

    # Reflected teal water bounce glowing gently along the lower hull chine
    bounce_d = (
        f"M{_f(p(20, 24, 14)[0])} {_f(p(20, 24, 14)[1])} "
        f"L{_f(p(68, 0, 15)[0])} {_f(p(68, 0, 15)[1])} "
        f"L{_f(p(471, 0, 15)[0])} {_f(p(471, 0, 15)[1])} "
        f"L{_f(st_wl[0])} {_f(st_wl[1])} "
        f"L{_f(sh_wl[0])} {_f(sh_wl[1])} "
        f"L{_f(bow_wl[0])} {_f(bow_wl[1])} Z"
    )
    yield f'<path d="{bounce_d}" fill="url(#hull-teal-bounce)" opacity="0.74"/>'

    # Subtle hull plating weld seams & gunwale shadow lip
    yield _line(p(68, 0, 33.8), p(477, 0, 33.8), "#0c132b", 1.8, 0.56)
    yield _line(p(67, 0, 21), p(473, 0, 21), "#3c527a", 0.9, 0.28)
    yield _line(p(67, 0, 9.2), p(470.5, 0, 9.2), CREAM, 0.9, 0.48)

    # Bow anchor hawsepipe & glowing aft hull portholes
    hx, hy = p(32, 14, 27)
    yield f'<ellipse cx="{_f(hx)}" cy="{_f(hy)}" rx="4.2" ry="2.8" fill="#0d152e"/>'
    yield f'<path d="M{_f(hx)} {_f(hy)} L{_f(hx-2)} {_f(hy+7)} M{_f(hx-5)} {_f(hy+5.5)} Q{_f(hx-2)} {_f(hy+9)} {_f(hx+1.5)} {_f(hy+6)}" stroke="#a4b6d0" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
    for pu in (392, 408, 424, 440, 456):
        px, py = p(pu, 0, 24)
        yield f'<circle cx="{_f(px)}" cy="{_f(py)}" r="2.7" fill="#0c152e"/>'
        yield f'<circle cx="{_f(px)}" cy="{_f(py)}" r="1.7" fill="#ffcf7d"/>'

    # 3. Wide Visible Main Deck & Raised Forecastle Deck (beam v=0..78)
    deck_d = (
        f"M{_f(bow_top[0])} {_f(bow_top[1])} "
        f"Q{_f(p(14, 70, 44)[0])} {_f(p(14, 70, 44)[1])} {_f(p(68, 78, 36)[0])} {_f(p(68, 78, 36)[1])} "
        f"L{_f(p(478, 78, 36)[0])} {_f(p(478, 78, 36)[1])} "
        f"L{_f(st_top[0])} {_f(st_top[1])} "
        f"L{_f(sh_mid[0])} {_f(sh_mid[1])} "
        f"L{_f(sh_top[0])} {_f(sh_top[1])} "
        f"Q{_f(p(-4, 20, 44)[0])} {_f(p(-4, 20, 44)[1])} {_f(bow_top[0])} {_f(bow_top[1])} Z"
    )
    yield f'<path d="{deck_d}" fill="url(#deck-top)"/>'

    # Sunlit near deck walkway safety trim & deck plate lines (clearly visible strip v=0..15)
    yield _line(p(70, 6, 36), p(474, 6, 36), "#ffb998", 1.1, 0.34)
    for du_line in (110, 165, 220, 275, 330, 358):
        yield _line(p(du_line, 1, 36), p(du_line, 14, 36), "#2d355a", 0.9, 0.35)

    # Raised forecastle deck + step wall casting directional shadow onto main deck
    yield (
        f'<path d="M{_f(bow_top[0])} {_f(bow_top[1])} '
        f'Q{_f(p(14, 70, 44)[0])} {_f(p(14, 70, 44)[1])} {_f(p(56, 75, 42)[0])} {_f(p(56, 75, 42)[1])} '
        f'L{_f(sh_top[0])} {_f(sh_top[1])} '
        f'Q{_f(p(-4, 20, 44)[0])} {_f(p(-4, 20, 44)[1])} {_f(bow_top[0])} {_f(bow_top[1])} Z" '
        f'fill="#907796" opacity="0.56"/>'
    )
    yield _poly([p(56, 0, 42), p(56, 75, 42), p(68, 78, 36), p(68, 0, 36)], "#22254c")
    # Forecastle shadow sweeping right onto forward deck
    yield _poly([p(68, 0, 36), p(84, 0, 36), p(84, 78, 36), p(68, 78, 36)], "#17183b", 0.38)

    # Crisp sunset specular highlights along bow prow and gunwale
    yield (
        f'<path d="M{_f(bow_wl[0])} {_f(bow_wl[1])} '
        f'Q{_f(p(-2, 39, 23)[0])} {_f(p(-2, 39, 23)[1])} {_f(bow_top[0])} {_f(bow_top[1])} '
        f'Q{_f(p(14, 70, 44)[0])} {_f(p(14, 70, 44)[1])} {_f(p(68, 78, 36)[0])} {_f(p(68, 78, 36)[1])}" '
        f'fill="none" stroke="{CREAM}" stroke-width="1.6" stroke-linecap="round" opacity="0.86"/>'
    )
    yield _line(sh_mid, st_top, "#ffc09e", 1.25, 0.62)

    # Forward bow jackstaff mast & windlass detail
    mx, my = p(14, 39, 44)
    yield _line((mx, my), (mx, my - 20), "#4a4b76", 1.5, 0.9)
    yield _line((mx - 0.5, my), (mx - 0.5, my - 20), CREAM, 0.7, 0.78)
    yield f'<circle cx="{_f(mx)}" cy="{_f(my-21)}" r="7" fill="url(#lantern-halo)" opacity="0.74"/>'
    yield f'<circle cx="{_f(mx)}" cy="{_f(my-21)}" r="1.8" fill="{CREAM}"/>'
    yield from _box_faces(ox, oy, 26, 28, 42, 13, 14, 6, top="#e4aa90", front="#4e4f78", right="#26284d", rim=CREAM)

    # Raised cargo hatch coaming supporting the containers (v=13..64, clearly inset on the visible deck!)
    yield _poly([p(62, 11, 36), p(342, 11, 36), p(350, 65, 36), p(68, 65, 36)], "#131534", 0.46)
    yield from _box_faces(ox, oy, 62, 13, 36, 276, 51, 5, top="#535d82", front="#273257", right="#171e3d", rim="#ffb898")

    # 4. Soft Long Cast Shadows on Deck (from upper-left sunset, falling down-right)
    # Long diagonal shadow from cargo stacks across exposed aft cargo deck up to bridge base!
    yield _poly([p(334, 16, 36), p(378, 4, 36), p(380, 74, 36), p(334, 60, 36)], "url(#deck-shadow)", 0.95)
    # Shadow strip cast forward-right onto near walkway
    yield _poly([p(66, 13, 36), p(338, 13, 36), p(346, 5, 36), p(74, 5, 36)], "#141634", 0.44)

    # 5. Two-Tier Beveled Cargo Containers (Left before Right, Lower before Upper)
    # Lower Tier: Go (left) and Rust (right)
    yield from _container(ox, oy, 66, 16, 41, "Go", "c-go", CREAM, "#092d3b", top_ao=True)
    yield from _container(ox, oy, 204, 16, 41, "Rust", "c-rust", CREAM, "#401218", top_ao=True)

    # Upper Tier: C++ (left) and Python (right)
    yield from _container(ox, oy, 66, 16, 95, "C++", "c-cpp", CREAM, "#0e1d42")
    yield from _container(ox, oy, 204, 16, 95, "Python", "c-py", "#1c2046", "#fff4c8")

    # 6. Stepped 2.5D Stern Bridge Superstructure & Exhaust Funnel (u=374..464, clean gap from Python!)
    yield _poly([p(458, 10, 36), p(478, 10, 36), p(478, 76, 36), p(458, 70, 36)], "url(#deck-shadow)", 0.92)

    # Tier 1: Main Accommodation Block (u=374..458, v=12..68, z=36..106)
    yield _poly([p(373, 11, 36), p(460, 11, 36), p(462, 69, 36), p(375, 69, 36)], "#131434", 0.48)
    yield from _box_faces(
        ox, oy, 374, 12, 36, 84, 56, 70,
        top="url(#bridge-top)",
        front="url(#bridge-front)",
        right="url(#bridge-right)",
        rim=CREAM,
    )
    # Cast shadow from Python/Rust stacks climbing onto the lower left corner of Bridge Tier 1!
    yield _poly([p(374, 12, 36), p(398, 12, 36), p(374, 12, 68)], "#23214a", 0.34)
    # Reflected teal water bounce on Tier 1 shaded right face
    yield _poly([p(458, 12, 36), p(458, 68, 36), p(458, 68, 106), p(458, 12, 106)], "url(#teal-side-bounce)", 0.58)
    yield _line(p(374, 12, 71), p(458, 12, 71), "#7a7e9e", 1.4, 0.65)
    yield _line(p(458, 12, 71), p(458, 68, 71), "#1e2148", 1.2, 0.55)
    for z_row in (83, 53):
        for wu in (386, 403, 420, 437):
            w1 = p(wu, 12, z_row + 9)
            yield f'<rect x="{_f(w1[0])}" y="{_f(w1[1])}" width="9.5" height="9" rx="1.2" fill="#232952"/>'
            yield f'<rect x="{_f(w1[0]+1.3)}" y="{_f(w1[1]+1.3)}" width="6.9" height="6.4" rx="0.6" fill="#ffd98c"/>'

    # Tier 2: Upper Officer Deck (u=380..442, v=15..64, z=106..138)
    yield _poly([p(380, 14, 106), p(456, 14, 106), p(458, 66, 106), p(384, 66, 106)], "#201e45", 0.40)
    yield from _box_faces(
        ox, oy, 380, 15, 106, 62, 49, 32,
        top="url(#bridge-top)",
        front="url(#bridge-front)",
        right="url(#bridge-right)",
        rim=CREAM,
    )
    for wu in (389, 404, 419):
        w1 = p(wu, 15, 127)
        yield f'<rect x="{_f(w1[0])}" y="{_f(w1[1])}" width="9.5" height="8" rx="1.2" fill="#1d264c"/>'
        yield f'<rect x="{_f(w1[0]+1.2)}" y="{_f(w1[1]+1.2)}" width="7.1" height="5.6" rx="0.5" fill="#7be8e0" opacity="0.84"/>'

    # Exhaust Funnel mounted cleanly aft of Tier 2 (u=438..458, v=28..52, z=106..158)
    for ex, ey, er, eop in [(472, 106, 7.2, 0.20), (487, 101, 9.2, 0.14), (504, 97, 10.8, 0.08)]:
        fx_s, _ = p(ex, 40, 158)
        yield f'<ellipse cx="{_f(fx_s)}" cy="{_f(ey)}" rx="{_f(er*1.5)}" ry="{_f(er*0.72)}" fill="{CREAM}" opacity="{eop}"/>'
    yield from _box_faces(
        ox, oy, 436, 28, 106, 21, 24, 52,
        top="#1f2347",
        front="#2b335c",
        right="#171c3c",
        rim="#ffbe9c",
    )
    yield _poly([p(436, 28, 130), p(457, 28, 130), p(457, 28, 146), p(436, 28, 146)], CORAL)
    yield _poly([p(457, 28, 130), p(457, 52, 130), p(457, 52, 146), p(457, 28, 146)], "#9e4042")
    yield _poly([p(436, 28, 125), p(457, 28, 125), p(457, 28, 129), p(436, 28, 129)], CREAM)
    yield _poly([p(457, 28, 125), p(457, 52, 125), p(457, 52, 129), p(457, 28, 129)], "#9c94a8")

    # Tier 3: Cantilevered Pilothouse / Navigation Bridge (u=370..430, v=7..70, z=138..166)
    yield _poly([p(380, 15, 134), p(442, 15, 134), p(442, 15, 138), p(380, 15, 138)], "#17183b", 0.56)
    yield from _box_faces(
        ox, oy, 370, 7, 138, 60, 63, 28,
        top="url(#bridge-top)",
        front="url(#bridge-front)",
        right="url(#bridge-right)",
        rim=CREAM,
    )
    wb = p(374, 7, 160)
    yield f'<rect x="{_f(wb[0])}" y="{_f(wb[1])}" width="51" height="12" rx="1.6" fill="#152142"/>'
    yield f'<rect x="{_f(wb[0]+2)}" y="{_f(wb[1]+5.5)}" width="47" height="5" rx="0.8" fill="#ffbe7d" opacity="0.46"/>'
    yield _poly([(wb[0]+8, wb[1]+1), (wb[0]+15, wb[1]+1), (wb[0]+11, wb[1]+11), (wb[0]+4, wb[1]+11)], TEAL, 0.38)
    yield _poly([(wb[0]+27, wb[1]+1), (wb[0]+32, wb[1]+1), (wb[0]+28, wb[1]+11), (wb[0]+23, wb[1]+11)], CREAM, 0.28)
    for mu in (389, 403, 416):
        m_top = p(mu, 7, 160)
        yield _line(m_top, (m_top[0], m_top[1] + 12), "#b8b4c8", 1.2, 0.72)
    yield _poly([p(430, 14, 149), p(430, 38, 149), p(430, 38, 159), p(430, 14, 159)], "#132242")
    yield _poly([p(430, 16, 150), p(430, 26, 150), p(430, 26, 157), p(430, 16, 157)], TEAL, 0.28)

    # Radar Mast, Satcom Dome & Navigation Beacons
    rm_base = p(401, 38, 166)
    sd = p(418, 48, 166)
    yield f'<ellipse cx="{_f(sd[0]+2.5)}" cy="{_f(sd[1]+0.6)}" rx="6.5" ry="2.2" fill="#282352" opacity="0.35"/>'
    yield f'<circle cx="{_f(sd[0])}" cy="{_f(sd[1]-4)}" r="5.2" fill="{CREAM}"/>'
    yield f'<path d="M{_f(sd[0])} {_f(sd[1]-9.2)} A5.2 5.2 0 0 1 {_f(sd[0]+5.2)} {_f(sd[1]-4)} A5.2 5.2 0 0 1 {_f(sd[0])} {_f(sd[1]+1.2)} Z" fill="#8b88ab" opacity="0.52"/>'
    yield _line(rm_base, (rm_base[0] + 4, rm_base[1] - 36), "#353966", 2.2, 0.95)
    yield _line((rm_base[0] - 0.8, rm_base[1]), (rm_base[0] + 3.2, rm_base[1] - 36), CREAM, 0.9, 0.78)
    yield _line((rm_base[0] - 9, rm_base[1] - 24), (rm_base[0] + 16, rm_base[1] - 24), "#464a78", 1.8, 0.95)
    yield _line((rm_base[0] - 9, rm_base[1] - 24.7), (rm_base[0] + 16, rm_base[1] - 24.7), CREAM, 0.8, 0.75)
    yield f'<circle cx="{_f(rm_base[0]+4)}" cy="{_f(rm_base[1]-37)}" r="8" fill="url(#lantern-halo)" opacity="0.76"/>'
    yield f'<circle cx="{_f(rm_base[0]+4)}" cy="{_f(rm_base[1]-37)}" r="2.0" fill="{CREAM}"/>'
    yield f'<circle cx="{_f(p(371, 7, 165)[0])}" cy="{_f(p(371, 7, 165)[1])}" r="2.1" fill="{CORAL}"/>'
    yield f'<circle cx="{_f(p(371, 67, 165)[0])}" cy="{_f(p(371, 67, 165)[1])}" r="2.0" fill="{TEAL}"/>'

    # 7. Crisp Bow Wave & Trailing Waterline Wake
    yield (
        f'<path d="M{_f(bow_wl[0]-12)} {_f(bow_wl[1]+2)} '
        f'Q{_f(bow_wl[0]-3)} {_f(bow_wl[1]-5)} {_f(bow_wl[0]+14)} {_f(bow_wl[1]+3)} '
        f'Q{_f(p(48, 8, 0)[0])} {_f(p(48, 8, 0)[1]+5)} {_f(sh_wl[0]+16)} {_f(sh_wl[1]+3)}" '
        f'fill="none" stroke="{CREAM}" stroke-width="2.4" stroke-linecap="round" opacity="0.84"/>'
    )
    yield (
        f'<path d="M{_f(bow_wl[0]-6)} {_f(bow_wl[1]+5)} '
        f'Q{_f(p(30, 14, 0)[0])} {_f(p(30, 14, 0)[1]+7)} {_f(sh_wl[0]+12)} {_f(sh_wl[1]+4)} '
        f'L{_f(st_wl[0]+22)} {_f(st_wl[1]+4)}" '
        f'fill="none" stroke="{TEAL}" stroke-width="2.0" stroke-linecap="round" opacity="0.64"/>'
    )
    yield (
        f'<path d="M{_f(p(106, 0, 0)[0])} {_f(p(106, 0, 0)[1]+8)} '
        f'L{_f(p(268, 0, 0)[0])} {_f(p(268, 0, 0)[1]+8)} '
        f'M{_f(p(314, 0, 0)[0])} {_f(p(314, 0, 0)[1]+8)} '
        f'L{_f(p(496, 0, 0)[0])} {_f(p(496, 0, 0)[1]+8)}" '
        f'fill="none" stroke="{TEAL}" stroke-width="1.3" stroke-linecap="round" opacity="0.34"/>'
    )
    yield (
        f'<path d="M{_f(st_wl[0]+10)} {_f(st_wl[1]+1)} '
        f'Q{_f(st_wl[0]+48)} {_f(st_wl[1]-2)} {_f(st_wl[0]+92)} {_f(st_wl[1]+2)}" '
        f'fill="none" stroke="{TEAL}" stroke-width="1.7" stroke-linecap="round" opacity="0.44"/>'
    )
    yield '</g>'


def _typography():
    """Upper-left high-contrast title block (crisp at 960px and 360px)."""
    yield '<g id="header-title">'
    # Primary Name: Lixus Thinh
    yield (
        f'<text x="42" y="68" font-family="{FONT_STACK}" font-size="46" '
        f'font-weight="800" letter-spacing="-0.6" fill="#12102b" opacity="0.72">Lixus Thinh</text>'
    )
    yield (
        f'<text x="40" y="66" font-family="{FONT_STACK}" font-size="46" '
        f'font-weight="800" letter-spacing="-0.6" fill="{CREAM}">Lixus Thinh</text>'
    )

    # Clean two-tone maritime accent rule (coral + teal)
    yield f'<rect x="41" y="77" width="52" height="3.2" rx="1.6" fill="{CORAL}"/>'
    yield f'<rect x="99" y="77" width="24" height="3.2" rx="1.6" fill="{TEAL}"/>'

    # Subtitle: Machine Learning & Applications
    yield (
        f'<text x="41.5" y="106.5" font-family="{FONT_STACK}" font-size="20.5" '
        f'font-weight="600" letter-spacing="0.25" fill="#12102b" opacity="0.72">'
        f'Machine Learning &amp; Applications</text>'
    )
    yield (
        f'<text x="40" y="105" font-family="{FONT_STACK}" font-size="20.5" '
        f'font-weight="600" letter-spacing="0.25" fill="{TEAL}">'
        f'Machine Learning &amp; Applications</text>'
    )
    yield '</g>'


def banner():
    """Yield SVG lines for the self-contained 960x340 2.5D harbor diorama banner."""
    yield (
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="340" '
        'viewBox="0 0 960 340" role="img" aria-labelledby="title">'
    )
    yield (
        '<title id="title">Lixus Thinh — Machine Learning &amp; Applications. '
        '2.5D sunset harbor diorama featuring a lighthouse, distant hills, '
        'channel buoys, and a cargo vessel carrying C++ and Python containers '
        'stacked above Go and Rust.</title>'
    )
    yield f"<style>{STYLE}</style>"
    yield _defs()
    yield '<g clip-path="url(#frame)">'
    yield from _sky()
    yield from _distant_hills()
    yield from _water_base()
    yield from _buoy(342, 232, 0.56, "buoy-b")
    # Leave room for the mast below the title and pass behind the breakwater.
    yield '<g class="crossing"><g transform="translate(110 68) scale(.83)">'
    yield from _reflections()
    yield '<g class="swell">'
    yield from _cargo_vessel()
    yield '</g></g></g>'
    yield from _lighthouse_headland()
    yield from _buoy(290, 294, 1.0, "buoy-a")
    yield from _typography()
    yield '</g>'
    yield '</svg>'

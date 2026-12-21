#!/usr/bin/env python3
"""Render the profile artwork and GitHub statistics using the standard library."""
import json
import os
import urllib.request
from html import escape
from pathlib import Path

import harbor

USER = "LixusThinh"
OUT = Path(__file__).resolve().parent / "generated"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

# Harbor sunset 2.5D palette (matching the accepted P0.2 banner).
INDIGO = "#302959"
WATER = "#102944"
TEAL = "#66e5dc"
CORAL = "#ff896b"
CREAM = "#fff1cf"
FONT_STACK = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"


def api(url, body=None):
    req = urllib.request.Request(
        url if url.startswith("http") else "https://api.github.com" + url,
        data=json.dumps(body).encode() if body else None,
        headers={"Accept": "application/vnd.github+json",
                 "User-Agent": "profile-stats-script",
                 **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch():
    user = api(f"/users/{USER}")
    repos, page = [], 1
    while True:
        batch = api(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    own = [r for r in repos if not r["fork"] and not r["private"]]
    langs = {}
    for r in own:
        for name, size in api(r["languages_url"]).items():
            langs[name] = langs.get(name, 0) + size
    contrib = None
    if TOKEN:
        q = ("query($u:String!){user(login:$u){contributionsCollection"
             "{contributionCalendar{totalContributions}}}}")
        try:
            data = api("https://api.github.com/graphql", {"query": q, "variables": {"u": USER}})
            contrib = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
        except Exception as e:  # keep drawing without it
            print("contributions:", e)
    return {
        "stars": sum(r["stargazers_count"] for r in own),
        "forks": sum(r["forks_count"] for r in own),
        "repos": user["public_repos"],
        "followers": user["followers"],
        "contrib": contrib,
        "langs": langs,
    }


def lang_classes(names):
    """Keep each language's colour stable between runs."""
    path = OUT / "languages.json"
    try:
        known = json.loads(path.read_text())
    except (OSError, ValueError):
        known = {}
    known = {k: v for k, v in known.items() if k in names}
    free = [key for key in PALETTE if key != "other" and key not in known.values()]
    for n in names:
        if n not in known:
            known[n] = free.pop(0)
    path.write_text(json.dumps(known, indent=1) + "\n")
    return known


PALETTE = {
    "s0": "#57dded", "s1": "#ff8c58", "s2": "#ffcf75", "s3": "#bda4ed",
    "s4": "#6ca9fc", "s5": "#e2728b", "s6": "#72d9b0", "other": "#93a5bc",
}


def _f(v):
    """Format SVG numbers compactly and deterministically."""
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def _hex_to_rgb(color):
    c = color.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _mix(c1, c2, t):
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    r = round(r1 + (r2 - r1) * t)
    g = round(g1 + (g2 - g1) * t)
    b = round(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def _poly(points, fill, opacity=None):
    pts = " ".join(f"{_f(x)},{_f(y)}" for x, y in points)
    op = f' opacity="{_f(opacity)}"' if opacity is not None else ""
    return f'<polygon points="{pts}" fill="{fill}"{op}/>'


def _line(x1, y1, x2, y2, stroke, width=1.0, opacity=None):
    op = f' opacity="{_f(opacity)}"' if opacity is not None else ""
    return (f'<line x1="{_f(x1)}" y1="{_f(y1)}" x2="{_f(x2)}" y2="{_f(y2)}" '
            f'stroke="{stroke}" stroke-width="{_f(width)}" stroke-linecap="round"{op}/>')


def _prism(x, y, w, h, dx, dy, color, show_right=True, shadow=False):
    """Draw a 2.5D oblique prism (sunset light from upper left, depth receding up-right)."""
    top = _mix(color, CREAM, 0.36)
    front = color
    front_bot = _mix(color, "#141a3d", 0.22)
    right = _mix(color, "#141838", 0.50)
    out = []
    if shadow:
        out.append(_poly(
            [(x + 1.5, y + h + 0.5), (x + w + 2.5, y + h + 0.5),
             (x + w + dx + 3.0, y + h + dy + 2.2), (x + dx + 1.5, y + h + dy + 2.2)],
            "#071122", 0.55,
        ))
    # Top sunlit face
    out.append(_poly([(x, y), (x + w, y), (x + w + dx, y + dy), (x + dx, y + dy)], top))
    # Shaded right side face
    if show_right:
        out.append(_poly(
            [(x + w, y), (x + w + dx, y + dy), (x + w + dx, y + h + dy), (x + w, y + h)],
            right,
        ))
        # Subtle teal water bounce along bottom of shaded right face
        out.append(_poly(
            [(x + w, y + h * 0.62), (x + w + dx, y + h * 0.62 + dy),
             (x + w + dx, y + h + dy), (x + w, y + h)],
            TEAL, 0.18,
        ))
    # Main front face + subtle lower bevel shade
    out.append(harbor.rect(_f(x), _f(y), _f(w), _f(h), front))
    if h >= 6:
        bh = max(1.8, h * 0.24)
        out.append(harbor.rect(_f(x), _f(y + h - bh), _f(w), _f(bh), front_bot))
    # Specular upper-left bevel highlight when wide enough to stay crisp
    if w >= 3.0:
        out.append(_line(x + 0.4, y + 0.4, x + w - 0.4, y + 0.4, CREAM, 0.9, 0.62))
    return out


def _bar_widths(langs, total_width, min_seg=1.5):
    """Compute exact proportional segment widths while keeping tiny positive slices visible."""
    raw_total = sum(max(0.0, pct) for _, pct, _ in langs)
    if raw_total <= 0:
        return [0.0] * len(langs)
    widths = [max(0.0, pct) * total_width / raw_total for _, pct, _ in langs]
    positive = [i for i, w in enumerate(widths) if w > 0]
    if not positive or len(positive) * min_seg >= total_width:
        return widths
    deficit = 0.0
    for i in positive:
        if widths[i] < min_seg:
            deficit += min_seg - widths[i]
            widths[i] = min_seg
    if deficit > 0:
        donors = [i for i in positive if widths[i] > min_seg + 1.0]
        spare = sum(widths[i] - min_seg for i in donors)
        if spare > deficit:
            for i in donors:
                widths[i] -= deficit * (widths[i] - min_seg) / spare
    return widths


def text(x, y, value, size=16, color="#f2f7ff", anchor="start", bold=False, weight=None):
    w = weight if weight is not None else (700 if bold else 400)
    return (f'<text x="{_f(x)}" y="{_f(y)}" text-anchor="{anchor}" font-size="{_f(size)}" '
            f'font-weight="{w}" fill="{color}">{escape(str(value))}</text>')


def summarize(data):
    rows = [("Public repos", data["repos"]), ("Stars", data["stars"]),
            ("Forks", data["forks"]), ("Followers", data["followers"])]
    if data["contrib"] is not None:
        rows.insert(0, ("Contributions (1y)", data["contrib"]))
    ranked = sorted(data["langs"].items(), key=lambda kv: -kv[1])
    top, rest = ranked[:7], sum(v for _, v in ranked[7:])
    classes = lang_classes([n for n, _ in top])
    if rest:
        top.append(("Other", rest))
    total = sum(data["langs"].values()) or 1
    langs = [(n, v * 100 / total, PALETTE[classes.get(n, "other")]) for n, v in top]
    return rows, langs


def _metric_font_size(formatted, mobile=False):
    n = len(formatted)
    if mobile:
        if n <= 8:
            return 19
        if n <= 11:
            return 16.5
        return 14.5
    if n <= 6:
        return 32
    if n <= 8:
        return 27
    if n <= 10:
        return 22.5
    return 18.5


def _panel_defs(prefix):
    return f"""<defs>
  <linearGradient id="{prefix}-bg" x1="0" y1="0" x2="0.4" y2="1">
    <stop offset="0%" stop-color="#0d1b33"/>
    <stop offset="100%" stop-color="#081427"/>
  </linearGradient>
  <linearGradient id="{prefix}-card" x1="0.06" y1="0" x2="0.94" y2="1">
    <stop offset="0%" stop-color="{INDIGO}"/>
    <stop offset="44%" stop-color="#1e2a50"/>
    <stop offset="100%" stop-color="{WATER}"/>
  </linearGradient>
  <radialGradient id="{prefix}-sunset" cx="0.06" cy="0.04" r="0.62">
    <stop offset="0%" stop-color="{CORAL}" stop-opacity="0.22"/>
    <stop offset="42%" stop-color="#a85472" stop-opacity="0.08"/>
    <stop offset="100%" stop-color="{INDIGO}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="{prefix}-teal-bounce" cx="0.94" cy="0.96" r="0.48">
    <stop offset="0%" stop-color="{TEAL}" stop-opacity="0.14"/>
    <stop offset="55%" stop-color="{TEAL}" stop-opacity="0.04"/>
    <stop offset="100%" stop-color="{WATER}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="{prefix}-rim" x1="0" y1="0" x2="1" y2="0.35">
    <stop offset="0%" stop-color="{CREAM}" stop-opacity="0.72"/>
    <stop offset="32%" stop-color="{CORAL}" stop-opacity="0.44"/>
    <stop offset="72%" stop-color="{TEAL}" stop-opacity="0.22"/>
    <stop offset="100%" stop-color="{TEAL}" stop-opacity="0.08"/>
  </linearGradient>
  <linearGradient id="{prefix}-tile" x1="0" y1="0" x2="0.85" y2="1">
    <stop offset="0%" stop-color="#272d58" stop-opacity="0.72"/>
    <stop offset="100%" stop-color="#0f233f" stop-opacity="0.76"/>
  </linearGradient>
  <linearGradient id="{prefix}-trough" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#081326" stop-opacity="0.75"/>
    <stop offset="100%" stop-color="#132946" stop-opacity="0.50"/>
  </linearGradient>
</defs>"""


def stats(rows, langs, mobile=False):
    label = ", ".join(f"{n} {v}" for n, v in rows)
    if langs:
        label += ". Languages by bytes of code: " + ", ".join(
            f"{n} {v:.1f}%" for n, v, _ in langs)

    prefix = "sm" if mobile else "sd"
    width, columns = (400, 2) if mobile else (960, 4)

    # Raised 2.5D card slab inset inside the harbor canvas.
    px, py = (8, 8) if mobile else (10, 10)
    extrude_x, extrude_y = (5, 5) if mobile else (6, 6)
    card_w = width - px * 2 - extrude_x
    pad_x = 18 if mobile else 26
    inner_x = px + pad_x
    inner_w = card_w - pad_x * 2

    if mobile:
        metrics_top = 68
        row_step = 30
        metrics_bottom = metrics_top + max(len(rows), 1) * row_step
        if langs:
            lang_rows = (len(langs) + columns - 1) // columns
            lang_head_y = metrics_bottom + 24
            bar_y = lang_head_y + 20
            legend_y = bar_y + 42
            card_h = (legend_y + (lang_rows - 1) * 30 + 18) - py
        else:
            card_h = (metrics_bottom + 14) - py
    else:
        tile_y = py + 18
        tile_h = 84
        metrics_bottom = tile_y + tile_h
        if langs:
            lang_rows = (len(langs) + columns - 1) // columns
            lang_head_y = metrics_bottom + 36
            bar_y = lang_head_y + 20
            legend_y = bar_y + 44
            card_h = (legend_y + (lang_rows - 1) * 30 + 20) - py
        else:
            card_h = (metrics_bottom + 22) - py

    height = round(py + card_h + extrude_y + py)
    muted = "#c8d8e9"

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">',
        f'<title id="title">{escape(label)}</title>',
        _panel_defs(prefix),
        f'<g font-family="{FONT_STACK}">',
        # Deep harbor water backing canvas matching the banner waterline.
        harbor.rect(0, 0, width, height, f"url(#{prefix}-bg)"),
        # Soft cast shadow falling down-and-right beneath the raised 2.5D card.
        f'<rect x="{px + extrude_x + 2}" y="{py + extrude_y + 2}" width="{card_w}" '
        f'height="{card_h}" rx="12" fill="#050d1c" opacity="0.72"/>',
        # Extruded 2.5D lower-right slab thickness (beveled rim depth).
        f'<rect x="{px + extrude_x}" y="{py + extrude_y}" width="{card_w}" '
        f'height="{card_h}" rx="12" fill="#131a3a"/>',
        f'<rect x="{px + extrude_x}" y="{py + extrude_y}" width="{card_w}" '
        f'height="{card_h}" rx="12" fill="url(#{prefix}-teal-bounce)"/>',
        # Main raised 2.5D dashboard surface (indigo #302959 -> deep water #102944).
        f'<rect x="{px}" y="{py}" width="{card_w}" height="{card_h}" rx="12" '
        f'fill="url(#{prefix}-card)"/>',
        f'<rect x="{px}" y="{py}" width="{card_w}" height="{card_h}" rx="12" '
        f'fill="url(#{prefix}-sunset)"/>',
        f'<rect x="{px}" y="{py}" width="{card_w}" height="{card_h}" rx="12" '
        f'fill="url(#{prefix}-teal-bounce)"/>',
        # Crisp sunset-lit beveled upper-left edge highlight + subtle lower-right step shadow.
        f'<rect x="{px}" y="{py}" width="{card_w}" height="{card_h}" rx="12" '
        f'fill="none" stroke="#081224" stroke-width="1.0" opacity="0.65"/>',
        f'<rect x="{px + 0.6}" y="{py + 0.6}" width="{card_w - 1.2}" '
        f'height="{card_h - 1.2}" rx="11.4" fill="none" stroke="url(#{prefix}-rim)" '
        f'stroke-width="1.35"/>',
    ]

    if mobile:
        out.append(text(inner_x, py + 28, "GitHub", 18, CREAM, bold=True))
        out.append(f'<rect x="{inner_x}" y="{py + 35}" width="32" height="2.6" rx="1.3" fill="{CORAL}"/>')
        out.append(f'<rect x="{inner_x + 36}" y="{py + 35}" width="16" height="2.6" rx="1.3" fill="{TEAL}"/>')
        for i, (name, value) in enumerate(rows):
            color = TEAL if i % 2 == 0 else CORAL
            ry = metrics_top + i * row_step
            # Subtle 2.5D row shelf behind alternating rows for easy scanning.
            if i % 2 == 0:
                out.append(
                    f'<rect x="{inner_x - 6}" y="{ry - 16}" width="{inner_w + 12}" '
                    f'height="26" rx="6" fill="#1b264a" opacity="0.52"/>'
                )
            formatted = f"{value:,}"
            vsize = _metric_font_size(formatted, mobile=True)
            out.append(text(inner_x, ry + 2, name, 16, muted, weight=500))
            out.append(text(inner_x + inner_w, ry + 2.5, formatted, vsize, color, "end", bold=True))
    else:
        count = max(len(rows), 1)
        gap = 12
        tile_w = (inner_w - gap * (count - 1)) / count
        for i, (name, value) in enumerate(rows):
            color = TEAL if i % 2 == 0 else CORAL
            tx = inner_x + i * (tile_w + gap)
            # Subtle 2.5D beveled metric bay (cast shadow + raised tile + top sunset lip).
            out.append(
                f'<rect x="{_f(tx + 2)}" y="{tile_y + 3}" width="{_f(tile_w)}" '
                f'height="{tile_h}" rx="8" fill="#071225" opacity="0.52"/>'
            )
            out.append(
                f'<rect x="{_f(tx)}" y="{tile_y}" width="{_f(tile_w)}" '
                f'height="{tile_h}" rx="8" fill="url(#{prefix}-tile)"/>'
            )
            out.append(
                f'<rect x="{_f(tx + 0.5)}" y="{tile_y + 0.5}" width="{_f(tile_w - 1)}" '
                f'height="{tile_h - 1}" rx="7.5" fill="none" stroke="{CREAM}" '
                f'stroke-width="0.8" opacity="0.16"/>'
            )
            # Subtle top accent bar matching the metric color.
            out.append(
                f'<rect x="{_f(tx + 12)}" y="{tile_y + 1.2}" width="{_f(min(34, tile_w * 0.26))}" '
                f'height="2.4" rx="1.2" fill="{color}" opacity="0.85"/>'
            )
            cx = tx + tile_w * 0.5
            formatted = f"{value:,}"
            vsize = _metric_font_size(formatted, mobile=False)
            out.append(text(cx, tile_y + 45, formatted, vsize, color, "middle", bold=True))
            out.append(text(cx, tile_y + 69, name, 15, muted, "middle", weight=500))

    if langs:
        # Subtle recessed divider rule separating metrics from languages section.
        div_y = lang_head_y - 22
        out.append(_line(inner_x, div_y, inner_x + inner_w, div_y, "#091326", 1.2, 0.72))
        out.append(_line(inner_x, div_y + 1.1, inner_x + inner_w, div_y + 1.1, CREAM, 0.7, 0.14))

        out.append(text(inner_x, lang_head_y, "Languages by code size", 16.5 if mobile else 17, CREAM, bold=True))

        # 2.5D Oblique Projected Segmented Language Bar.
        bar_dx, bar_dy, bar_h = (5.5, -3.5, 11.5) if mobile else (7.0, -4.5, 13.5)
        bar_w = inner_w - bar_dx
        bar_x = inner_x

        # Recessed oblique trough + cast shadow underneath the 3D segmented bar.
        out.append(_poly(
            [(bar_x - 1, bar_y + bar_h + 1), (bar_x + bar_w + 3, bar_y + bar_h + 1),
             (bar_x + bar_w + bar_dx + 4, bar_y + bar_h + bar_dy + 4),
             (bar_x + bar_dx + 1, bar_y + bar_h + bar_dy + 4)],
            "#061020", 0.68,
        ))
        out.append(_poly(
            [(bar_x, bar_y), (bar_x + bar_w, bar_y),
             (bar_x + bar_w + bar_dx, bar_y + bar_dy), (bar_x + bar_dx, bar_y + bar_dy)],
            f"url(#{prefix}-trough)",
        ))

        widths = _bar_widths(langs, bar_w, min_seg=1.4 if mobile else 1.8)
        cursor = bar_x
        last_pos = max((idx for idx, w in enumerate(widths) if w > 0), default=-1)
        for i, ((_, _, color), seg_w) in enumerate(zip(langs, widths)):
            if seg_w <= 0:
                continue
            is_last = i == last_pos
            out.extend(_prism(cursor, bar_y, seg_w, bar_h, bar_dx, bar_dy, color, show_right=is_last))
            if i > 0 and seg_w >= 2.2:
                # Crisp dark oblique seam separating adjacent 2.5D cargo bar blocks.
                out.append(_line(cursor, bar_y, cursor, bar_y + bar_h, "#0c1730", 0.85, 0.65))
                out.append(_line(cursor, bar_y, cursor + bar_dx, bar_y + bar_dy, "#0c1730", 0.85, 0.48))
            cursor += seg_w

        # Small dimensional 2.5D legend markers + flat scannable labels.
        col_gap = 12 if mobile else 18
        col_w = (inner_w - col_gap * (columns - 1)) / columns
        cube_w, cube_h, cube_dx, cube_dy = (9.5, 9.0, 3.2, -2.1) if mobile else (10.5, 9.5, 3.6, -2.3)

        for i, (name, pct, color) in enumerate(langs):
            col = i % columns
            row = i // columns
            lx = inner_x + col * (col_w + col_gap)
            ly = legend_y + row * 30

            # Dimensional 2.5D cube swatch matching the harbor container aesthetic.
            out.extend(_prism(lx, ly - cube_h + 0.7, cube_w, cube_h, cube_dx, cube_dy, color, show_right=True, shadow=True))

            # Preserve full untruncated language names in the accessible title.
            max_chars = 11 if mobile else 14
            short = name if len(name) <= max_chars else name[:max_chars - 1] + "…"
            if mobile:
                lsize = 13.0 if len(short) > 8 else 14.5
                psize = 13.5
            else:
                lsize = 13.5 if len(short) > 11 else 15.5
                psize = 14.5

            out.append(text(lx + cube_w + cube_dx + 6.5, ly, short, lsize, "#f3f7ff", weight=500))
            out.append(text(lx + col_w, ly, f"{pct:.1f}%", psize, muted, "end", weight=500))

    return "\n".join(out + ["</g></svg>\n"])


def render_banner():
    OUT.mkdir(exist_ok=True)
    banner = "\n".join(harbor.banner()) + "\n"
    (OUT / "harbor-voyage.svg").write_text(banner, encoding="utf-8")
    # An embedded SVG may not inherit the browser's motion preference.
    still = banner.replace(f"<style>{harbor.STYLE}</style>", "")
    (OUT / "banner-still.svg").write_text(still, encoding="utf-8")


def render(rows, langs):
    render_banner()
    (OUT / "stats.svg").write_text(stats(rows, langs), encoding="utf-8")
    (OUT / "stats-mobile.svg").write_text(stats(rows, langs, mobile=True), encoding="utf-8")


if __name__ == "__main__":
    render(*summarize(fetch()))

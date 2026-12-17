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


def text(x, y, value, size=16, color="#f2f7ff", anchor="start", bold=False):
    weight = 700 if bold else 400
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}">{escape(str(value))}</text>')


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


def stats(rows, langs, mobile=False):
    label = ", ".join(f"{n} {v}" for n, v in rows)
    if langs:
        label += ". Languages by bytes of code: " + ", ".join(
            f"{n} {v:.1f}%" for n, v, _ in langs)
    width, columns, margin = (400, 2, 18) if mobile else (960, 4, 32)
    inner = width - margin * 2
    bottom = 54 + len(rows)*27 if mobile else 105
    height = bottom + (76 + 30*((len(langs)+columns-1)//columns) if langs else 8)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">',
           f'<title id="title">{escape(label)}</title>',
           '<g font-family="Segoe UI,Helvetica,Arial,sans-serif">',
           harbor.rect(0, 0, width, height, "#101e35")]
    muted = "#c3d4e6"
    for i, (name, value) in enumerate(rows):
        color = harbor.TEAL if i % 2 == 0 else "#ffa06e"
        if mobile:
            y = 55 + i*27
            out += [text(margin, y, name, 17, muted),
                    text(width-margin, y, f"{value:,}", 19, color, "end", True)]
        else:
            w = inner / len(rows)
            x = round(margin + (i+.5)*w)
            if i:
                out.append(harbor.rect(round(margin+i*w), 26, 1, 54, "#31435b"))
            out += [text(x, 50, f"{value:,}", 33, color, "middle", True),
                    text(x, 78, name, 17, muted, "middle")]
    if mobile:
        out.append(text(margin, 28, "GitHub", 18, harbor.CREAM, bold=True))
    if langs:
        out.append(text(margin, bottom+12, "Languages by code size", 17, harbor.CREAM, bold=True))
        start = margin
        total = sum(pct for _, pct, _ in langs) or 1
        for i, (name, pct, color) in enumerate(langs):
            length = pct * inner / total
            out.append(harbor.rect(round(start, 3), bottom+26, round(length, 3), 10, color))
            start += length
            x = margin + (i % columns) * (inner + 20) // columns
            y = bottom + 65 + (i // columns)*30
            out.append(harbor.rect(x, y-11, 10, 10, color))
            # Preserve long language names in the accessible title.
            short = name if len(name) <= 13 else name[:12] + "…"
            size = 14 if len(short) > 10 else 16
            out += [text(x+18, y, short, size),
                    text(x+(inner+20)//columns-24, y, f"{pct:.1f}%", 15, muted, "end")]
    return "\n".join(out + ["</g></svg>\n"])


def render(rows, langs):
    OUT.mkdir(exist_ok=True)
    (OUT / "banner.svg").write_text("\n".join(harbor.banner()) + "\n", encoding="utf-8")
    (OUT / "stats.svg").write_text(stats(rows, langs), encoding="utf-8")
    (OUT / "stats-mobile.svg").write_text(stats(rows, langs, mobile=True), encoding="utf-8")


if __name__ == "__main__":
    render(*summarize(fetch()))

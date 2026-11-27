#!/usr/bin/env python3
"""Builds banner.svg, stats.svg and heatmap.svg from LIVE GitHub data.
  python scripts/build_profile.py Mithun017          -> real data (needs network; GH_TOKEN optional locally)
  python scripts/build_profile.py Mithun017 --demo   -> offline placeholder numbers (preview only)
If the live fetch fails the script exits with an error and changes nothing."""
import base64, datetime, html, math, os, random, re, sys, json, urllib.request

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
DEMO = "--demo" in sys.argv
LOGIN = ARGS[0] if ARGS else "Mithun017"
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AVATAR = os.path.join(ROOT, "assets", "avatar.jpg")


def get(url, raw=False):
    h = {"User-Agent": "Mozilla/5.0", "Accept": "application/vnd.github+json"}
    if TOKEN and "api.github.com" in url:
        h["Authorization"] = f"Bearer {TOKEN}"
    data = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30).read()
    return data if raw else json.loads(data)


def calendar(login):
    page = get(f"https://github.com/users/{login}/contributions", raw=True).decode("utf-8", "ignore")
    tips = {}
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*([^<]*)', page):
        n = re.match(r"(\d+) contribution", m.group(2).strip())
        tips[m.group(1)] = int(n.group(1)) if n else 0
    cells = []
    for m in re.finditer(r'<td[^>]*data-date="([\d-]+)"[^>]*id="([^"]+)"[^>]*data-level="(\d)"', page):
        date, cid, lvl = m.groups()
        wd, wk = map(int, cid.split("-")[-2:])
        cells.append((wk, wd, date, int(lvl), tips.get(cid, 0)))
    if not cells:
        raise RuntimeError("no contribution cells found")
    return sorted(cells)


def fetch():
    D = {"cells": calendar(LOGIN)}
    if DEMO:
        D.update(login=LOGIN, repos=80, stars=116, followers=5, langs=["Jupyter Notebook", "Java", "HTML"])
    else:
        user = get(f"https://api.github.com/users/{LOGIN}")
        repos, page = [], 1
        while True:
            chunk = get(f"https://api.github.com/users/{LOGIN}/repos?per_page=100&type=owner&page={page}")
            repos += chunk
            if len(chunk) < 100:
                break
            page += 1
        own = [r for r in repos if not r["fork"]]
        langs = {}
        for r in own:
            if r["language"]:
                langs[r["language"]] = langs.get(r["language"], 0) + 1
        D.update(login=user["login"], repos=user["public_repos"], followers=user["followers"],
                 stars=sum(r["stargazers_count"] for r in own),
                 langs=[k for k, _ in sorted(langs.items(), key=lambda kv: (-kv[1], kv[0]))[:3]])
        try:
            sep = "&" if "?" in user["avatar_url"] else "?"
            open(AVATAR, "wb").write(get(user["avatar_url"] + sep + "s=300", raw=True))
        except Exception as e:
            print("avatar download failed, keeping existing file:", e)
    cells = D["cells"]
    D["contribs"] = sum(c[4] for c in cells)
    D["active"] = sum(1 for c in cells if c[4] > 0)
    D["best"] = max(c[4] for c in cells)
    longest = cur = 0
    for c in cells:
        cur = cur + 1 if c[4] > 0 else 0
        longest = max(longest, cur)
    today, cur = datetime.date.today().isoformat(), 0
    for c in reversed([c for c in cells if c[2] <= today]):
        if c[4] > 0: cur += 1
        elif c[2] == today: continue
        else: break
    D["longest"], D["current"] = longest, cur
    return D


try:
    D = fetch()
except Exception as e:
    sys.exit(f"LIVE FETCH FAILED - nothing written: {e}")
print("data:", {k: v for k, v in D.items() if k != "cells"})

CY, BL, PU = "#22d3ee", "#3b82f6", "#a855f7"
MONO = 'font-family="ui-monospace,SFMono-Regular,Consolas,Menlo,monospace"'
SANS = 'font-family="Segoe UI,system-ui,-apple-system,Helvetica,Arial,sans-serif"'


def milestone(v):
    for m in (10,25,50,100,150,200,250,500,750,1000,1500,2000,5000,10000,50000):
        if m > v: return m
    return v * 2


# =============================================================== banner
def banner():
    random.seed(17)
    img_b64 = base64.b64encode(open(AVATAR, "rb").read()).decode()
    mime = "image/png" if open(AVATAR, "rb").read(4) == b"\x89PNG" else "image/jpeg"
    W, H, cx, cy, R = 1000, 520, 775, 215, 126
    G = {"M": ["10001","11011","10101","10101","10001","10001","10001"], "i": ["00100","00000","01100","00100","00100","00100","01110"],
         "t": ["01000","01000","11110","01000","01000","01001","00110"], "h": ["10000","10000","10110","11001","10001","10001","10001"],
         "u": ["00000","00000","10001","10001","10001","10011","01101"], "n": ["00000","00000","10110","11001","10001","10001","10001"]}

    def letters(txt, x, y, c, t0):
        out = []
        for i, ch in enumerate(txt):
            b = t0 + i * 0.16
            out.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{b:.2f}s" dur="0.35s" fill="freeze"/>'
                       f'<animateTransform attributeName="transform" type="translate" from="0 14" to="0 0" begin="{b:.2f}s" dur="0.45s" fill="freeze"/>')
            for r, row in enumerate(G[ch]):
                for k, bit in enumerate(row):
                    if bit == "1":
                        tw = ""
                        if random.random() < 0.2:
                            tw = (f'<animate attributeName="opacity" values="1;.35;1" dur="{random.uniform(2,4):.1f}s" '
                                  f'begin="{random.uniform(1.5,4):.1f}s" repeatCount="indefinite"/>')
                        out.append(f'<rect x="{x+(i*6+k)*c}" y="{y+r*c}" width="{c-1.5}" height="{c-1.5}">{tw}</rect>')
            out.append("</g>")
        return "".join(out)

    stats = [("REPOSITORIES", D["repos"], CY), ("STARS", D["stars"], PU), ("CONTRIBUTIONS", D["contribs"], BL), ("FOLLOWERS", D["followers"], CY)]
    s, a = [], None
    a = s.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(D["login"])} live GitHub identity banner">')
    a(f'''<defs>
<linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CY}"/><stop offset="1" stop-color="{PU}"/></linearGradient>
<linearGradient id="ng" gradientUnits="userSpaceOnUse" x1="0" y1="135" x2="0" y2="280"><stop offset="0" stop-color="#e6fbff"/><stop offset="1" stop-color="{CY}"/></linearGradient>
<radialGradient id="g1"><stop offset="0" stop-color="{CY}" stop-opacity=".32"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></radialGradient>
<radialGradient id="g2"><stop offset="0" stop-color="{PU}" stop-opacity=".28"/><stop offset="1" stop-color="{PU}" stop-opacity="0"/></radialGradient>
<clipPath id="ac"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>
<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#12203a" stroke-width="1"/></pattern>
<filter id="neon" x="-10%" y="-10%" width="130%" height="130%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<style>text{{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",Menlo,monospace}}.lab{{font-size:10px;letter-spacing:3px;fill:#6b86a6}}.big{{font-size:36px;font-weight:700}}</style>
</defs>''')
    a(f'<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="#060b16"/><rect width="{W}" height="{H}" fill="url(#grid)" opacity=".7"/>')
    a(f'<circle cx="760" cy="200" r="300" fill="url(#g1)"><animateTransform attributeName="transform" type="translate" values="0 0;-40 30;0 0" dur="12s" repeatCount="indefinite"/></circle>')
    a(f'<circle cx="180" cy="470" r="280" fill="url(#g2)"><animateTransform attributeName="transform" type="translate" values="0 0;50 -30;0 0" dur="15s" repeatCount="indefinite"/></circle>')
    a(f'<rect x="0" y="0" width="{W}" height="2" fill="{CY}" opacity=".10"><animate attributeName="y" from="-4" to="{H}" dur="7s" repeatCount="indefinite"/></rect>')
    a('<text x="34" y="42" class="lab">LIVING IDENTITY · LIVE FROM GITHUB</text>')
    a(f'<circle cx="{W-34-10*(len(D["login"])+1)-6}" cy="38" r="3.5" fill="#34d399"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>')
    a(f'<text x="{W-34}" y="42" text-anchor="end" class="lab">@{html.escape(D["login"].lower())}</text>')
    a(f'<text x="34" y="108" font-size="11" letter-spacing="5" fill="{PU}">HELLO, WORLD. I\'M<animate attributeName="opacity" from="0" to="1" dur="0.8s" fill="freeze"/></text>')
    a(f'<g fill="url(#ng)" filter="url(#neon)">{letters("Mithun",34,135,9,0.3)}{letters("M",34,215,9,1.3)}</g>')
    a(f'<rect x="{34+6*9+8}" y="215" width="9" height="63" fill="{CY}"><animate attributeName="opacity" values="1;0;1" dur="1s" begin="1.8s" repeatCount="indefinite"/></rect>')
    langs = " / ".join(html.escape(l) for l in D["langs"]) or "Python"
    a(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="1.6s" dur="0.8s" fill="freeze"/>'
      f'<text x="34" y="338" font-size="13" font-weight="700" fill="#e6f1ff">{langs}</text>'
      f'<text x="34" y="360" font-size="11" fill="#7d93b0">On the public internet</text></g>')
    a(f'<circle cx="{cx}" cy="{cy}" r="{R+48}" fill="url(#g1)"><animate attributeName="opacity" values=".5;1;.5" dur="4s" repeatCount="indefinite"/></circle>')
    a(f'<circle cx="{cx}" cy="{cy}" r="{R+46}" fill="none" stroke="{CY}" stroke-opacity=".12"/>')
    a(f'<circle cx="{cx}" cy="{cy}" r="{R+14}" fill="none" stroke="url(#rg)" stroke-width="2" stroke-dasharray="6 10"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="24s" repeatCount="indefinite"/></circle>')
    a(f'<circle cx="{cx}" cy="{cy}" r="{R+30}" fill="none" stroke="{PU}" stroke-opacity=".55" stroke-dasharray="2 14" stroke-linecap="round" stroke-width="2"><animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="36s" repeatCount="indefinite"/></circle>')
    a(f'<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="14s" repeatCount="indefinite"/><circle cx="{cx+R+30}" cy="{cy}" r="5" fill="{CY}" filter="url(#neon)"/></g>')
    a(f'<g><animateTransform attributeName="transform" type="rotate" from="180 {cx} {cy}" to="-180 {cx} {cy}" dur="22s" repeatCount="indefinite"/><circle cx="{cx+R+46}" cy="{cy}" r="4" fill="{PU}" filter="url(#neon)"/></g>')
    a(f'<g><animateTransform attributeName="transform" type="rotate" from="90 {cx} {cy}" to="450 {cx} {cy}" dur="30s" repeatCount="indefinite"/><circle cx="{cx+R+14}" cy="{cy}" r="3" fill="{BL}"/></g>')
    a(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="5s" calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/>'
      f'<circle cx="{cx}" cy="{cy}" r="{R+4}" fill="#060b16"/>'
      f'<image href="data:{mime};base64,{img_b64}" xlink:href="data:{mime};base64,{img_b64}" x="{cx-R}" y="{cy-R}" width="{2*R}" height="{2*R}" preserveAspectRatio="xMidYMid slice" clip-path="url(#ac)"/>'
      f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="url(#rg)" stroke-width="3"/></g>')
    for _ in range(16):
        px, py = random.uniform(560, 970), random.uniform(60, 390)
        if math.hypot(px - cx, py - cy) < R + 52: continue
        a(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{random.choice([1.2,1.6,2])}" fill="#bfeaff"><animate attributeName="opacity" values=".1;1;.1" dur="{random.uniform(2,5):.1f}s" begin="{random.uniform(0,3):.1f}s" repeatCount="indefinite"/></circle>')
    a(f'<line x1="34" y1="410" x2="{W-34}" y2="410" stroke="#173050"/>')
    for i, (lab, val, col) in enumerate(stats):
        x, t, m = 34 + i * 250, 1.2 + i * 0.18, milestone(val)
        bw = max(6, round(200 * val / m))
        a(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur="0.5s" fill="freeze"/>'
          f'<animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" begin="{t:.2f}s" dur="0.5s" fill="freeze"/>'
          f'<text x="{x}" y="438" class="lab">{lab}</text><text x="{x+200}" y="438" text-anchor="end" font-size="9" fill="#46607f">NEXT {m}</text>'
          f'<text x="{x}" y="476" class="big" fill="{col}">{val}</text>'
          f'<rect x="{x}" y="490" width="200" height="4" rx="2" fill="#13203a"/>'
          f'<rect x="{x}" y="490" width="0" height="4" rx="2" fill="{col}"><animate attributeName="width" from="0" to="{bw}" begin="{t+0.4:.2f}s" dur="1.2s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></rect></g>')
    a('</g>')
    a(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="#1b3556"/></svg>')
    return "".join(s)


# =============================================================== stats card
def stats_card():
    W, H = 1000, 270
    cards = [("Stars", D["stars"], CY), ("Contributions", D["contribs"], PU), ("Repos", D["repos"], BL), ("Followers", D["followers"], "#38bdf8")]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(D["login"])} live GitHub stats">',
         f'''<defs><linearGradient id="tg" x1="0" x2="1"><stop offset="0" stop-color="#38bdf8"/><stop offset="1" stop-color="{CY}"/></linearGradient>
<radialGradient id="a"><stop offset="0" stop-color="{CY}" stop-opacity=".30"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></radialGradient>
<radialGradient id="b"><stop offset="0" stop-color="{PU}" stop-opacity=".25"/><stop offset="1" stop-color="{PU}" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect width="{W}" height="{H}" rx="22"/></clipPath></defs>''',
         f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#070d1a"/>',
         f'<circle cx="170" cy="10" r="230" fill="url(#a)"><animateTransform attributeName="transform" type="translate" values="0 0;40 10;0 0" dur="10s" repeatCount="indefinite"/></circle>',
         f'<circle cx="900" cy="270" r="260" fill="url(#b)"><animateTransform attributeName="transform" type="translate" values="0 0;-40 -10;0 0" dur="13s" repeatCount="indefinite"/></circle></g>',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="22" fill="none" stroke="#1d5a86" stroke-opacity=".7"/>',
         f'<rect x="22" y="22" width="{W-44}" height="{H-44}" rx="18" fill="none" stroke="#1d5a86" stroke-opacity=".45"/>',
         f'<text x="46" y="70" {SANS} font-size="34" font-weight="800" fill="url(#tg)">Live GitHub Stats</text>',
         f'<text x="48" y="94" {SANS} font-size="13" font-weight="600" letter-spacing=".5" fill="#7dd3fc">@{html.escape(D["login"])} · pulled from the GitHub API</text>',
         f'<circle cx="{W-150}" cy="62" r="4" fill="#34d399"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>',
         f'<text x="{W-138}" y="66" {SANS} font-size="12" font-weight="700" letter-spacing="2" fill="#6b86a6">LIVE</text>']
    for i, (lab, val, col) in enumerate(cards):
        x, y, w, h = 46 + i * 232, 112, 214, 128
        t, m = 0.2 + i * 0.15, milestone(val)
        bw = max(8, round(170 * val / m))
        o.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur="0.5s" fill="freeze"/>'
                 f'<animateTransform attributeName="transform" type="translate" from="0 14" to="0 0" begin="{t:.2f}s" dur="0.5s" fill="freeze"/>'
                 f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="#050a14" fill-opacity=".85" stroke="{col}" stroke-opacity=".55"/>'
                 f'<text x="{x+22}" y="{y+36}" {SANS} font-size="14" font-weight="700" letter-spacing="1" fill="#7dd3fc">{lab}</text>'
                 f'<text x="{x+w-18}" y="{y+36}" text-anchor="end" {SANS} font-size="10" fill="#46607f">NEXT {m}</text>'
                 f'<text x="{x+22}" y="{y+84}" {SANS} font-size="46" font-weight="800" fill="{col}">{val}</text>'
                 f'<rect x="{x+22}" y="{y+100}" width="170" height="7" rx="3.5" fill="#1a2238"/>'
                 f'<rect x="{x+22}" y="{y+100}" width="0" height="7" rx="3.5" fill="{col}"><animate attributeName="width" from="0" to="{bw}" begin="{t+0.4:.2f}s" dur="1.2s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></rect></g>')
    o.append("</svg>")
    return "".join(o)


# =============================================================== heatmap
def heatmap():
    cells = D["cells"]
    weeks = max(c[0] for c in cells) + 1
    PAL = ["#101a2e", "#0e4a66", "#0e7490", "#22a6d8", "#22d3ee"]
    S, GAP, L, T = 12, 3, 46, 92
    W, H = L + weeks * (S + GAP) + 26, T + 7 * (S + GAP) + 54
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(D["login"])} contribution graph">',
         f'<defs><linearGradient id="tg" x1="0" x2="1"><stop offset="0" stop-color="#38bdf8"/><stop offset="1" stop-color="{PU}"/></linearGradient>'
         f'<radialGradient id="a"><stop offset="0" stop-color="{CY}" stop-opacity=".22"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></radialGradient>'
         f'<clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath></defs>',
         f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#070d1a"/><circle cx="{W*0.3:.0f}" cy="0" r="260" fill="url(#a)"/></g>',
         f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="20" fill="none" stroke="#1d5a86" stroke-opacity=".7"/>',
         f'<text x="{L-4}" y="40" {SANS} font-size="22" font-weight="800" fill="url(#tg)">Contribution Graph</text>',
         f'<text x="{L-4}" y="64" {SANS} font-size="12" font-weight="600" fill="#9fb4cc">{D["contribs"]} contributions in the last year · {D["active"]} active days · longest streak {D["longest"]}d · current streak {D["current"]}d · best day {D["best"]}</text>']
    last_m, last_wk = None, -9
    firsts = {}
    for wk, wd, date, *_ in cells:
        firsts.setdefault(wk, date)
    for wk in sorted(firsts):
        d = datetime.date.fromisoformat(firsts[wk])
        if d.month != last_m and wk - last_wk >= 3:
            o.append(f'<text x="{L + wk*(S+GAP)}" y="{T-8}" {SANS} font-size="10" fill="#6b86a6">{d.strftime("%b")}</text>')
            last_wk = wk
        last_m = d.month
    for i, nm in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        o.append(f'<text x="8" y="{T + i*(S+GAP) + 10}" {SANS} font-size="10" fill="#6b86a6">{nm}</text>')
    for wk, wd, date, lvl, n in cells:
        x, y = L + wk * (S + GAP), T + wd * (S + GAP)
        stroke = f' stroke="{PU}" stroke-width="1.5"' if n == D["best"] and n > 0 else ""
        o.append(f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="3" fill="{PAL[lvl]}"{stroke} opacity="0"><title>{n} contributions on {date}</title>'
                 f'<animate attributeName="opacity" from="0" to="1" begin="{wk*0.03:.2f}s" dur="0.4s" fill="freeze"/></rect>')
    ly = H - 30
    o.append(f'<text x="{W-232}" y="{ly+10}" {SANS} font-size="10" fill="#6b86a6">Less</text>')
    for i, c in enumerate(PAL):
        o.append(f'<rect x="{W-200+i*(S+4)}" y="{ly}" width="{S}" height="{S}" rx="3" fill="{c}"/>')
    o.append(f'<text x="{W-200+5*(S+4)+4}" y="{ly+10}" {SANS} font-size="10" fill="#6b86a6">More</text></svg>')
    return "".join(o)


for name, fn in (("banner.svg", banner), ("stats.svg", stats_card), ("heatmap.svg", heatmap)):
    open(os.path.join(ROOT, name), "w").write(fn())
    print("wrote", name)

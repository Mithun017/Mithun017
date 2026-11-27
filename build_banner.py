#!/usr/bin/env python3
"""Build banner.svg with LIVE data (stars, repos, followers, contributions, top
languages) and the real GitHub avatar embedded. Runs inside GitHub Actions.
Usage: GH_TOKEN=... python scripts/build_banner.py Mithun017"""
import base64, html, json, math, os, random, re, sys, urllib.request

LOGIN = sys.argv[1] if len(sys.argv) > 1 else "Mithun017"
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CACHE = os.path.join(ROOT, "assets", "stats.json")
AVATAR = os.path.join(ROOT, "assets", "avatar.jpg")


def get(url, raw=False):
    h = {"User-Agent": "Mozilla/5.0", "Accept": "application/vnd.github+json"}
    if TOKEN and "api.github.com" in url:
        h["Authorization"] = f"Bearer {TOKEN}"
    data = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30).read()
    return data if raw else json.loads(data)


def fetch():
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
    top = [k for k, _ in sorted(langs.items(), key=lambda kv: (-kv[1], kv[0]))[:3]]
    page_html = get(f"https://github.com/users/{LOGIN}/contributions", raw=True).decode("utf-8", "ignore")
    contribs = sum(int(m.group(1)) for m in re.finditer(r"(\d+) contributions? on", page_html))
    try:
        open(AVATAR, "wb").write(get(user["avatar_url"] + ("&" if "?" in user["avatar_url"] else "?") + "s=300", raw=True))
    except Exception as e:
        print("avatar download failed, using cached:", e)
    return {"login": user["login"], "repos": user["public_repos"],
            "stars": sum(r["stargazers_count"] for r in own),
            "contribs": contribs, "followers": user["followers"], "langs": top}


try:
    D = fetch()
    json.dump(D, open(CACHE, "w"))
    print("live data:", D)
except Exception as e:
    print("API failed, using cached stats:", e)
    D = json.load(open(CACHE))

img_b64 = base64.b64encode(open(AVATAR, "rb").read()).decode()
mime = "image/png" if open(AVATAR, "rb").read(4) == b"\x89PNG" else "image/jpeg"

# ------------------------------------------------------------------ design
random.seed(17)
W, H = 1000, 520
CY, BL, PU = "#22d3ee", "#3b82f6", "#a855f7"
cx, cy, R = 775, 215, 126

G = {
 "M": ["10001","11011","10101","10101","10001","10001","10001"],
 "i": ["00100","00000","01100","00100","00100","00100","01110"],
 "t": ["01000","01000","11110","01000","01000","01001","00110"],
 "h": ["10000","10000","10110","11001","10001","10001","10001"],
 "u": ["00000","00000","10001","10001","10001","10011","01101"],
 "n": ["00000","00000","10110","11001","10001","10001","10001"],
}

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

def milestone(v):
    for m in (10,25,50,100,150,200,250,500,750,1000,1500,2000,5000,10000,50000):
        if m > v: return m
    return v * 2

stats = [("REPOSITORIES", D["repos"], CY), ("STARS", D["stars"], PU),
         ("CONTRIBUTIONS", D["contribs"], BL), ("FOLLOWERS", D["followers"], CY)]

s = []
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
# drifting glows
a(f'<circle cx="760" cy="200" r="300" fill="url(#g1)"><animateTransform attributeName="transform" type="translate" values="0 0;-40 30;0 0" dur="12s" repeatCount="indefinite"/></circle>')
a(f'<circle cx="180" cy="470" r="280" fill="url(#g2)"><animateTransform attributeName="transform" type="translate" values="0 0;50 -30;0 0" dur="15s" repeatCount="indefinite"/></circle>')
# scan line
a(f'<rect x="0" y="0" width="{W}" height="2" fill="{CY}" opacity=".10"><animate attributeName="y" from="-4" to="{H}" dur="7s" repeatCount="indefinite"/></rect>')
# header
a(f'<text x="34" y="42" class="lab">LIVING IDENTITY · LIVE FROM GITHUB</text>')
a(f'<circle cx="{W-34-10*(len(D["login"])+1)-6}" cy="38" r="3.5" fill="#34d399"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>')
a(f'<text x="{W-34}" y="42" text-anchor="end" class="lab">@{html.escape(D["login"].lower())}</text>')
a(f'<text x="34" y="108" font-size="11" letter-spacing="5" fill="{PU}">HELLO, WORLD. I\'M<animate attributeName="opacity" from="0" to="1" dur="0.8s" fill="freeze"/></text>')
# name
a(f'<g fill="url(#ng)" filter="url(#neon)">{letters("Mithun",34,135,9,0.3)}{letters("M",34,215,9,1.3)}</g>')
a(f'<rect x="{34+6*9+8}" y="215" width="9" height="63" fill="{CY}"><animate attributeName="opacity" values="1;0;1" dur="1s" begin="1.8s" repeatCount="indefinite"/></rect>')
langs = " / ".join(html.escape(l) for l in D["langs"]) or "Python"
a(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="1.6s" dur="0.8s" fill="freeze"/>'
  f'<text x="34" y="338" font-size="13" font-weight="700" fill="#e6f1ff">{langs}</text>'
  f'<text x="34" y="360" font-size="11" fill="#7d93b0">On the public internet</text></g>')
# right: rings, orbiters, avatar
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
# twinkles
for _ in range(16):
    px, py = random.uniform(560, 970), random.uniform(60, 390)
    if math.hypot(px - cx, py - cy) < R + 52: continue
    a(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{random.choice([1.2,1.6,2])}" fill="#bfeaff"><animate attributeName="opacity" values=".1;1;.1" dur="{random.uniform(2,5):.1f}s" begin="{random.uniform(0,3):.1f}s" repeatCount="indefinite"/></circle>')
# stats
a(f'<line x1="34" y1="410" x2="{W-34}" y2="410" stroke="#173050"/>')
for i, (lab, val, col) in enumerate(stats):
    x = 34 + i * 250
    t = 1.2 + i * 0.18
    m = milestone(val)
    bw = max(6, round(200 * val / m))
    a(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur="0.5s" fill="freeze"/>'
      f'<animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" begin="{t:.2f}s" dur="0.5s" fill="freeze"/>'
      f'<text x="{x}" y="438" class="lab">{lab}</text><text x="{x+200}" y="438" text-anchor="end" font-size="9" fill="#46607f">NEXT {m}</text>'
      f'<text x="{x}" y="476" class="big" fill="{col}">{val}</text>'
      f'<rect x="{x}" y="490" width="200" height="4" rx="2" fill="#13203a"/>'
      f'<rect x="{x}" y="490" width="0" height="4" rx="2" fill="{col}"><animate attributeName="width" from="0" to="{bw}" begin="{t+0.4:.2f}s" dur="1.2s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></rect></g>')
a('</g>')
a(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="#1b3556"/></svg>')
open(os.path.join(ROOT, "banner.svg"), "w").write("".join(s))
print("banner.svg written", os.path.getsize(os.path.join(ROOT, "banner.svg")) // 1024, "KB")

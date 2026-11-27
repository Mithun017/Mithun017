#!/usr/bin/env python3
"""Generate assets/contrib-heatmap.svg from the public GitHub contribution calendar.
No token needed. Usage: python scripts/contrib_heatmap.py <username>"""
import re, sys, urllib.request, datetime, html

user = sys.argv[1] if len(sys.argv) > 1 else "Mithun017"
req = urllib.request.Request(f"https://github.com/users/{user}/contributions",
                             headers={"User-Agent": "Mozilla/5.0"})
page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")

tips = {}
for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*([^<]*)', page):
    t = m.group(2).strip()
    n = re.match(r"(\d+) contribution", t)
    tips[m.group(1)] = int(n.group(1)) if n else 0

cells = []
for m in re.finditer(r'<td[^>]*data-date="([\d-]+)"[^>]*id="([^"]+)"[^>]*data-level="(\d)"', page):
    date, cid, lvl = m.groups()
    wd, wk = map(int, cid.split("-")[-2:])
    cells.append((wk, wd, date, int(lvl), tips.get(cid, 0)))
if not cells:
    sys.exit("No contribution cells found")

weeks = max(c[0] for c in cells) + 1
total = sum(c[4] for c in cells)
active = sum(1 for c in cells if c[4] > 0)

# longest + current streak
by_date = sorted(cells, key=lambda c: c[2])
longest = cur = 0
for c in by_date:
    cur = cur + 1 if c[4] > 0 else 0
    longest = max(longest, cur)
today = datetime.date.today().isoformat()
cur = 0
for c in reversed([c for c in by_date if c[2] <= today]):
    if c[4] > 0: cur += 1
    elif c[2] == today: continue
    else: break

PAL = ["#16222e", "#0e4f66", "#0e7490", "#0891b2", "#22d3ee"]   # cyan theme
S, G, L, T = 12, 3, 40, 64
W = L + weeks * (S + G) + 20
H = T + 7 * (S + G) + 56

mon = []
last = -1
for wk, wd, date, *_ in sorted(cells):
    if wd == 0:
        d = datetime.date.fromisoformat(date)
        if d.month != last and d.day <= 7 or (last == -1):
            mon.append((wk, d.strftime("%b"))); 
        last = d.month

out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{user} contribution heatmap">',
 '<style>text{font-family:ui-monospace,SFMono-Regular,Consolas,Menlo,monospace;fill:#7f9aa6;font-size:10px}.h{fill:#e2f4f8;font-size:13px;font-weight:700}.k{letter-spacing:2px;font-size:9px}</style>',
 f'<rect width="{W}" height="{H}" rx="14" fill="#0b1220"/><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="#173042"/>',
 f'<text x="{L-6}" y="26" class="k">CONTRIBUTION ACTIVITY · @{html.escape(user)}</text>',
 f'<text x="{L-6}" y="48" class="h">{total} contributions · {active} active days · longest streak {longest}d · current {cur}d</text>']
for wk, name in mon:
    out.append(f'<text x="{L + wk*(S+G)}" y="{T-6}">{name}</text>')
for i, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
    out.append(f'<text x="6" y="{T + i*(S+G) + 10}">{name}</text>')
for wk, wd, date, lvl, n in cells:
    x, y = L + wk*(S+G), T + wd*(S+G)
    out.append(f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="3" fill="{PAL[lvl]}"><title>{n} on {date}</title></rect>')
ly = H - 22
out.append(f'<text x="{W-190}" y="{ly+9}">Less</text>')
for i, c in enumerate(PAL):
    out.append(f'<rect x="{W-160+i*(S+4)}" y="{ly}" width="{S}" height="{S}" rx="3" fill="{c}"/>')
out.append(f'<text x="{W-160+5*(S+4)+4}" y="{ly+9}">More</text></svg>')

import os
os.makedirs("assets", exist_ok=True)
open("assets/contrib-heatmap.svg", "w").write("\n".join(out))
print(f"ok: {total} contributions, {weeks} weeks, longest {longest}, current {cur}")

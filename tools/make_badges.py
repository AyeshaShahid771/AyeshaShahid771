"""Build the 3D colour badges in assets/badges and point README.md at them.
Run from the repo root:  python tools/make_badges.py
Logos come from the simple-icons package on jsDelivr (CC0)."""
import re, os, urllib.request, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "badges")
os.makedirs(OUT, exist_ok=True)

PALETTE = ["#2563EB", "#DB2777", "#EA580C", "#059669", "#7C3AED",
           "#DC2626", "#0891B2", "#C2410C", "#4F46E5", "#0D9488", "#BE185D", "#B45309"]

def shade(hexc, f):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    if f >= 0:
        r, g, b = (round(c + (255 - c) * f) for c in (r, g, b))
    else:
        r, g, b = (round(c * (1 + f)) for c in (r, g, b))
    return "#%02X%02X%02X" % (r, g, b)

def logo_path(slug):
    if not slug:
        return None
    for ver in ("latest", "13", "11", "9"):
        try:
            url = "https://cdn.jsdelivr.net/npm/simple-icons@%s/icons/%s.svg" % (ver, slug)
            req = urllib.request.Request(url, headers={"User-Agent": "badge-builder"})
            svg = urllib.request.urlopen(req, timeout=20).read().decode("utf-8")
            m = re.search(r'<path d="([^"]+)"', svg)
            if m:
                return m.group(1)
        except Exception:
            continue
    return None

def badge(label, colour, path, dark_text=False):
    text = label.upper()
    tw = round(sum(5.2 if c in "IL.,:/ 1" else 9.6 if c in "MW" else 8.2 for c in text) + 1.2 * len(text))
    pad, icon = 15, (22 if path else 0)
    w = pad + icon + tw + pad
    H, LIP = 32, 5
    ink = "#0E1B3D" if dark_text else "#FFFFFF"
    top, low, lip = shade(colour, 0.22), colour, shade(colour, -0.42)
    gid = "g" + re.sub(r"\W", "", label)[:12]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (w, H + LIP + 2, w, H + LIP + 2, html.escape(label)),
        '<defs><linearGradient id="%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>' % (gid, top, low),
        '<rect x="1" y="%d" width="%d" height="%d" rx="9" fill="#000" opacity=".16"/>' % (LIP + 2, w - 2, H),
        '<rect y="%d" width="%d" height="%d" rx="9" fill="%s"/>' % (LIP, w, H, lip),
        '<rect width="%d" height="%d" rx="9" fill="url(#%s)"/>' % (w, H, gid),
        '<rect x="3" y="2" width="%d" height="12" rx="7" fill="#FFF" opacity=".20"/>' % (w - 6),
    ]
    if path:
        parts.append('<g transform="translate(%d 8.5) scale(.625)" fill="%s"><path d="%s"/></g>' % (pad - 2, ink, path))
    parts.append('<text x="%d" y="21" font-family="Verdana,DejaVu Sans,Segoe UI,sans-serif" font-size="12" font-weight="700" fill="%s" textLength="%d" lengthAdjust="spacing">%s</text>'
                 % (pad + icon, ink, tw, html.escape(text)))
    parts.append("</svg>")
    return "".join(parts)

def fname(label):
    return re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-") + ".svg"

readme = os.path.join(ROOT, "README.md")
src = open(readme, encoding="utf-8").read()
pat = re.compile(r'<img src="(?:https://img\.shields\.io/badge/[^"]*|\./assets/badges/[^"]*)"((?: data-logo="[^"]*")?) alt="([^"]+)" height="\d+"/>')
count = [0]; missing = []

def repl(m):
    raw, label = m.group(0), m.group(2)
    lg = re.search(r'[?&]logo=([A-Za-z0-9.]+)', raw) or re.search(r'data-logo="([^"]*)"', raw)
    slug = lg.group(1).lower() if lg else ""
    special = {"View animated portfolio": ("#1F3FE6", False), "Email": ("#FFC53D", True)}
    if label in special:
        colour, dark = special[label]
    else:
        colour, dark = PALETTE[count[0] % len(PALETTE)], False
        count[0] += 1
    path = logo_path(slug)
    if slug and not path:
        missing.append(slug)
    text = "Email me" if label == "Email" else label
    open(os.path.join(OUT, fname(label)), "w", encoding="utf-8").write(badge(text, colour, path, dark))
    tag = ' data-logo="%s"' % slug if slug else ""
    return '<img src="./assets/badges/%s"%s alt="%s" height="36"/>' % (fname(label), tag, label)

new = pat.sub(repl, src)
open(readme, "w", encoding="utf-8").write(new)
print("badges:", len(os.listdir(OUT)), "logos missing:", missing)

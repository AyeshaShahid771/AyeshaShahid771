"""Build the animated 3D cards, timeline and divider in assets/.
Run from the repo root:  python tools/make_cards.py"""
import os, html, textwrap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "cards")
os.makedirs(OUT, exist_ok=True)
FONT = "Segoe UI,Helvetica,Arial,sans-serif"
E = html.escape

def shade(hexc, f):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    if f >= 0: r, g, b = (round(c + (255 - c) * f) for c in (r, g, b))
    else:      r, g, b = (round(c * (1 + f)) for c in (r, g, b))
    return "#%02X%02X%02X" % (r, g, b)

STYLE = """<style>
.bob{animation:bob 5s ease-in-out %(d)ss infinite}
@keyframes bob{0%%,100%%{transform:translateY(0)}50%%{transform:translateY(-6px)}}
.shine{animation:shine 6s ease-in-out %(d)ss infinite}
@keyframes shine{0%%,55%%{transform:translateX(-140%%)}85%%,100%%{transform:translateX(260%%)}}
.orb{animation:orb 7s ease-in-out %(d)ss infinite}
@keyframes orb{0%%,100%%{transform:translate(0,0)}50%%{transform:translate(-10px,12px)}}
.in{animation:in .9s cubic-bezier(.2,.8,.2,1) both}
@keyframes in{from{transform:translateY(10px)}to{transform:none}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>"""

def chip_rows(chips, cw):
    rows, row, x = [], [], 28
    for c in chips:
        cwid = round(len(c) * 8.1 + 26)
        if x + cwid > cw - 24 and row:
            rows.append(row); row, x = [], 28
        row.append((x, cwid, c)); x += cwid + 8
    if row: rows.append(row)
    return rows

def need_h(w, sub, body, chips, wrap):
    lines = len(textwrap.wrap(body, wrap))
    return 52 + (26 if sub else 0) + 36 + lines * 25 + 10 + 32 * len(chip_rows(chips, w - 20)) + 20 + 34

def card(name, w, h, colour, title, sub, body, chips, delay, wrap):
    lip, top, deep = shade(colour, -0.45), shade(colour, 0.18), shade(colour, -0.12)
    cw, ch = w - 20, h - 34
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (w, h, w, h, E(title + ". " + body)),
         STYLE % {"d": delay},
         '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (top, deep),
         '<linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="#FFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFF" stop-opacity=".22"/><stop offset="1" stop-color="#FFF" stop-opacity="0"/></linearGradient>',
         '<clipPath id="c"><rect width="%d" height="%d" rx="22"/></clipPath></defs>' % (cw, ch),
         '<g class="bob"><g transform="translate(10 10)">',
         '<rect x="4" y="16" width="%d" height="%d" rx="22" fill="#000" opacity=".14"/>' % (cw - 8, ch),
         '<rect y="10" width="%d" height="%d" rx="22" fill="%s"/>' % (cw, ch, lip),
         '<rect width="%d" height="%d" rx="22" fill="url(#g)"/>' % (cw, ch),
         '<g clip-path="url(#c)">',
         '<circle class="orb" cx="%d" cy="30" r="90" fill="#FFF" opacity=".10"/>' % (cw - 40),
         '<circle class="orb" cx="%d" cy="%d" r="46" fill="#FFF" opacity=".08"/>' % (cw - 150, ch - 10),
         '<rect class="shine" x="0" y="0" width="%d" height="%d" fill="url(#s)" transform="skewX(-18)"/>' % (cw * 0.4, ch),
         '</g>',
         '<rect x="1" y="1" width="%d" height="%d" rx="21" fill="none" stroke="#FFF" stroke-opacity=".28"/>' % (cw - 2, ch - 2),
         '<g class="in" font-family="%s" fill="#FFF">' % FONT]
    y = 52
    o.append('<text x="28" y="%d" font-size="27" font-weight="800">%s</text>' % (y, E(title)))
    if sub:
        y += 26
        o.append('<text x="28" y="%d" font-size="16.5" font-weight="600" opacity=".9">%s</text>' % (y, E(sub)))
    y += 36
    for line in textwrap.wrap(body, wrap):
        o.append('<text x="28" y="%d" font-size="17" opacity=".97">%s</text>' % (y, E(line)))
        y += 25
    rows = chip_rows(chips, cw)
    cy = ch - 20 - 32 * len(rows) + 6
    for r in rows:
        for (x, cwid, c) in r:
            o.append('<rect x="%d" y="%d" width="%d" height="26" rx="13" fill="#FFF" fill-opacity=".20" stroke="#FFF" stroke-opacity=".35"/>' % (x, cy, cwid))
            o.append('<text x="%d" y="%d" font-size="13.5" font-weight="700" text-anchor="middle">%s</text>' % (x + cwid / 2, cy + 18, E(c)))
        cy += 32
    o.append('</g></g></g></svg>')
    open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8").write("".join(o))

HI = [
 ("hi-finetune", "#2563EB", "Fine-tuning that beat", "a frontier model", "Fine-tuned Qwen2.5-7B and Gemma with Oumi, then benchmarked them against Claude on a blind exam. The fine-tuned models scored higher on the target domain.", ["Oumi", "Qwen2.5-7B", "Gemma"]),
 ("hi-eval", "#DB2777", "Evaluation before claims", "", "Held-out test sets and side-by-side scoring, so gains are measured on task performance and not on training loss.", ["Held-out sets", "Side-by-side scoring"]),
 ("hi-lead", "#EA580C", "Tech lead on", "production AI SaaS", "Led cross-functional teams delivering 5+ multi-tenant AI web and mobile applications, deployed on AWS and GCP with Docker and CI/CD at 99.9% uptime.", ["AWS", "GCP", "Docker", "CI/CD"]),
]
hh = max(need_h(400, True, b, ch, 40) for (n, c, t, s, b, ch) in HI)
for i, (n, c, t, s, b, ch) in enumerate(HI):
    card(n, 400, hh, c, t, s or " ", b, ch, i * 0.6, 40)

PR = [
 ("p-tiger", "#059669", "Tiger Leads", "Contractor and supplier lead marketplace", "FastAPI REST API with 15+ endpoints serving 1,000+ users at under 200 ms. JWT with refresh-token rotation and two-factor auth. Stripe credit system processing $50K+ monthly. Zero-downtime deploys on GCP.", ["Python", "FastAPI", "PostgreSQL", "GCP", "Docker", "Stripe"]),
 ("p-fitness", "#7C3AED", "FitnessFlex", "Voice AI personal trainer", "LangGraph agent pipeline with VAPI voice for real-time spoken coaching and personalised plans for 1,000+ users. 92% voice recognition accuracy at under 250 ms end to end.", ["LangGraph", "VAPI", "Next.js", "FastAPI", "Convex"]),
 ("p-manuai", "#DC2626", "ManuAI", "Manufacturing quality-control SaaS", "Multi-tenant platform for real-time production monitoring and Statistical Process Control, with a cross-platform mobile app, Stripe billing and LangGraph agents for quality workflows.", ["FastAPI", "PostgreSQL", "React Native (Expo)", "LangGraph"]),
 ("p-alliance", "#0891B2", "Alliance Permitting", "AI permitting workflow SaaS", "Permit management, lead pipeline and client messaging in one dashboard. Stateful multi-step review agents flag missing or incorrect documents. RBAC multi-tenant isolation.", ["React", "Electron", "FastAPI", "LangChain", "LangGraph"]),
 ("p-carbon", "#1F3FE6", "Carbon Savers", "AI CRM lead generator", "Multi-agent system with a supervisor and task routing, a RAG knowledge agent, a sales agent that runs SQL, and an issue resolver with human-in-the-loop escalation.", ["LangGraph", "LiveKit", "Deepgram", "Supabase", "MCP"]),
 ("p-medical", "#BE185D", "Medical Chatbot", "AI assistant", "LangChain assistant on a Pinecone vector store with long-term memory and real-time speech in and out over WebSockets.", ["LangChain", "Pinecone", "FastAPI", "WebSockets"]),
]
hh = max(need_h(600, True, b, ch, 64) for (n, c, t, s, b, ch) in PR)
for i, (n, c, t, s, b, ch) in enumerate(PR):
    card(n, 600, hh, c, t, s, b, ch, i * 0.5, 64)

# flowing colour divider
open(os.path.join(ROOT, "assets", "divider.svg"), "w", encoding="utf-8").write(
 '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="14" viewBox="0 0 1200 14" role="presentation">'
 '<style>.f{animation:f 6s linear infinite}@keyframes f{to{transform:translateX(-1200px)}}@media (prefers-reduced-motion:reduce){.f{animation:none}}</style>'
 '<defs><linearGradient id="r" x1="0" x2="1"><stop offset="0" stop-color="#2563EB"/><stop offset=".2" stop-color="#DB2777"/><stop offset=".4" stop-color="#EA580C"/><stop offset=".6" stop-color="#FFC53D"/><stop offset=".8" stop-color="#059669"/><stop offset="1" stop-color="#2563EB"/></linearGradient>'
 '<clipPath id="c"><rect y="2" width="1200" height="6" rx="3"/></clipPath></defs>'
 '<rect y="5" width="1200" height="6" rx="3" fill="#000" opacity=".12"/>'
 '<g clip-path="url(#c)"><g class="f"><rect y="2" width="1200" height="6" fill="url(#r)"/><rect x="1200" y="2" width="1200" height="6" fill="url(#r)"/></g></g></svg>')

# experience timeline
XP = [("Software Engineer", "Fiverr", "Jul 2024 – Jul 2025", "#059669"),
      ("Backend AI Engineer", "Appsians", "Sep 2025", "#EA580C"),
      ("Full Stack AI Engineer, Tech Lead", "Afryvo Analytics", "Sep 2025 – Present", "#DB2777"),
      ("Freelance AI/ML Engineer", "Upwork", "Sep 2026 – Present", "#2563EB")]
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="250" viewBox="0 0 1200 250" role="img" aria-label="Experience timeline">',
     '<style>.ln{stroke-dasharray:14 10;animation:d 1.2s linear infinite}@keyframes d{to{stroke-dashoffset:-24}}'
     '.p{animation:p 2.6s ease-out infinite;transform-box:fill-box;transform-origin:center}@keyframes p{0%{transform:scale(1);opacity:.55}100%{transform:scale(2.6);opacity:0}}'
     '.u{animation:u .8s cubic-bezier(.2,.8,.2,1) both}@keyframes u{from{transform:translateY(16px)}to{transform:none}}'
     '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>',
     '<line class="ln" x1="50" y1="52" x2="1150" y2="52" stroke="#94A3B8" stroke-width="4" stroke-linecap="round"/>']
for i, (role, where, when, c) in enumerate(XP):
    x = 16 + i * 296; cx = x + 140
    o.append('<circle class="p" cx="%d" cy="52" r="11" fill="%s" style="animation-delay:%.1fs"/>' % (cx, c, i * 0.5))
    o.append('<circle cx="%d" cy="52" r="11" fill="%s" stroke="#FFF" stroke-width="3"/>' % (cx, c))
    o.append('<g class="u" style="animation-delay:%.2fs" font-family="%s">' % (0.3 + i * 0.25, FONT))
    o.append('<rect x="%d" y="96" width="280" height="130" rx="18" fill="%s"/>' % (x, shade(c, -0.45)))
    o.append('<rect x="%d" y="88" width="280" height="130" rx="18" fill="%s"/>' % (x, c))
    o.append('<rect x="%d" y="91" width="272" height="40" rx="15" fill="#FFF" opacity=".14"/>' % (x + 4))
    o.append('<path d="M%d 76 l10 13 h-20z" fill="%s"/>' % (cx, shade(c, 0.1)))
    lines = textwrap.wrap(role, 26)
    yy = 124
    for ln in lines:
        o.append('<text x="%d" y="%d" font-size="19" font-weight="800" fill="#FFF">%s</text>' % (x + 20, yy, E(ln))); yy += 24
    o.append('<text x="%d" y="%d" font-size="15.5" font-weight="600" fill="#FFF" opacity=".92">%s</text>' % (x + 20, yy + 4, E(where)))
    o.append('<text x="%d" y="204" font-size="13.5" font-weight="700" fill="#FFF" opacity=".85">%s</text>' % (x + 20, E(when)))
    o.append('</g>')
o.append('</svg>')
open(os.path.join(ROOT, "assets", "timeline.svg"), "w", encoding="utf-8").write("".join(o))
print("cards:", sorted(os.listdir(OUT)))

# role buttons under the banner
ROLES = [("role-ai", "AI/ML Engineer", "#1F3FE6"), ("role-data", "Data Engineer", "#DB2777"), ("role-fullstack", "Full Stack Developer", "#EA580C")]
for i, (n, label, c) in enumerate(ROLES):
    tw = round(len(label) * 11.6); w = tw + 84; H = 54
    lip, top = shade(c, -0.45), shade(c, 0.22)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="76" viewBox="0 0 %d 76" role="img" aria-label="%s">' % (w, w, E(label))
      + '<style>.b{animation:b 4s ease-in-out %.1fs infinite}@keyframes b{0%%,100%%{transform:translateY(0)}50%%{transform:translateY(-4px)}}'
        '.s{animation:s 5s ease-in-out %.1fs infinite}@keyframes s{0%%,50%%{transform:translateX(-150%%)}80%%,100%%{transform:translateX(320%%)}}'
        '.d{animation:d 1.8s ease-in-out infinite}@keyframes d{0%%,100%%{opacity:1}50%%{opacity:.35}}'
        '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>' % (i * 0.5, i * 0.7)
      + '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (top, c)
      + '<linearGradient id="h" x1="0" x2="1"><stop offset="0" stop-color="#FFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFF" stop-opacity=".35"/><stop offset="1" stop-color="#FFF" stop-opacity="0"/></linearGradient>'
      + '<clipPath id="c"><rect width="%d" height="%d" rx="27"/></clipPath></defs>' % (w - 8, H)
      + '<g class="b"><g transform="translate(4 6)">'
      + '<rect x="3" y="12" width="%d" height="%d" rx="27" fill="#000" opacity=".16"/>' % (w - 14, H)
      + '<rect y="8" width="%d" height="%d" rx="27" fill="%s"/>' % (w - 8, H, lip)
      + '<rect width="%d" height="%d" rx="27" fill="url(#g)"/>' % (w - 8, H)
      + '<rect x="6" y="4" width="%d" height="20" rx="14" fill="#FFF" opacity=".22"/>' % (w - 20)
      + '<g clip-path="url(#c)"><rect class="s" width="%d" height="%d" fill="url(#h)" transform="skewX(-20)"/></g>' % ((w - 8) * 0.3, H)
      + '<circle class="d" cx="30" cy="27" r="6" fill="#FFC53D" stroke="#FFF" stroke-width="2"/>'
      + '<text x="48" y="34" font-family="%s" font-size="20" font-weight="800" fill="#FFF" textLength="%d" lengthAdjust="spacing">%s</text>' % (FONT, tw, E(label))
      + '</g></g></svg>')
    open(os.path.join(OUT, n + ".svg"), "w", encoding="utf-8").write(svg)
print("roles ok")

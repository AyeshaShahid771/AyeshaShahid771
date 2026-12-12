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

# role buttons under the banner: ink keys that press down one after another,
# each with a small moving icon in its own colour
ICON = {
 "ai": '<g stroke="#FFF" stroke-width="1.6" opacity=".7"><path d="M7 12 L17 6 M7 12 L17 18 M17 6 L17 18"/></g>'
       '<circle class="n" cx="7" cy="12" r="3" fill="#FFF"/><circle class="n n2" cx="17" cy="6" r="3" fill="#FFF"/><circle class="n n3" cx="17" cy="18" r="3" fill="#FFF"/>',
 "data": '<rect class="br" x="4" y="4" width="4" height="16" rx="1.5" fill="#FFF"/><rect class="br n2" x="10" y="4" width="4" height="16" rx="1.5" fill="#FFF"/><rect class="br n3" x="16" y="4" width="4" height="16" rx="1.5" fill="#FFF"/>',
 "fullstack": '<path class="ly" d="M12 3 L21 7.5 L12 12 L3 7.5Z" fill="#FFF"/><path d="M12 8.5 L21 13 L12 17.5 L3 13Z" fill="#FFF" opacity=".7" transform="translate(0 -1)"/><path class="ly lb" d="M12 12 L21 16.5 L12 21 L3 16.5Z" fill="#FFF" opacity=".45"/>',
}
ROLES = [("role-ai", "ai", "AI/ML Engineer", "#3B5BFF"), ("role-data", "data", "Data Engineer", "#EC4899"), ("role-fullstack", "fullstack", "Full Stack Developer", "#F97316")]
for i, (n, key, label, c) in enumerate(ROLES):
    tw = round(len(label) * 10.6); w = tw + 104; H = 56; bw = w - 8
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="78" viewBox="0 0 %d 78" role="img" aria-label="%s">' % (w, w, E(label))
      + '<style>'
        '.k{animation:k 9s cubic-bezier(.3,.7,.3,1) %ds infinite}@keyframes k{0%%,10%%,100%%{transform:translateY(0)}3%%,6%%{transform:translateY(6px)}}'
        '.gl{opacity:0;animation:gl 9s ease-out %ds infinite}@keyframes gl{0%%,3%%{opacity:0}7%%{opacity:1}34%%,100%%{opacity:0}}'
        '.n{animation:n 1.8s ease-in-out infinite;transform-box:fill-box;transform-origin:center}.n2{animation-delay:.6s}.n3{animation-delay:1.2s}@keyframes n{0%%,100%%{transform:scale(.6);opacity:.55}40%%{transform:scale(1);opacity:1}}'
        '.br{animation:br 1.8s ease-in-out infinite;transform-box:fill-box;transform-origin:bottom}@keyframes br{0%%,100%%{transform:scaleY(.35)}50%%{transform:scaleY(1)}}'
        '.ly{animation:ly 2.4s ease-in-out infinite}.lb{animation-name:lb}@keyframes ly{0%%,100%%{transform:translateY(0)}50%%{transform:translateY(-2.5px)}}@keyframes lb{0%%,100%%{transform:translateY(0)}50%%{transform:translateY(2.5px)}}'
        '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>' % (i * 3, i * 3)
      + '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B2C5E"/><stop offset="1" stop-color="#0E1B3D"/></linearGradient>'
      + '<linearGradient id="t" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>' % (shade(c, 0.2), shade(c, -0.15))
      + '<g transform="translate(4 4)">'
      + '<rect x="3" y="13" width="%d" height="%d" rx="18" fill="#0E1B3D" opacity=".18"/>' % (bw - 6, H)
      + '<rect y="8" width="%d" height="%d" rx="18" fill="%s"/>' % (bw, H, shade(c, -0.35))
      + '<g class="k">'
      + '<rect width="%d" height="%d" rx="18" fill="url(#g)"/>' % (bw, H)
      + '<rect x="1" y="1" width="%d" height="%d" rx="17" fill="none" stroke="#FFF" stroke-opacity=".16"/>' % (bw - 2, H - 2)
      + '<rect class="gl" x="1.5" y="1.5" width="%d" height="%d" rx="16.5" fill="none" stroke="%s" stroke-width="3"/>' % (bw - 3, H - 3, shade(c, 0.25))
      + '<rect x="9" y="9" width="38" height="38" rx="11" fill="url(#t)"/>'
      + '<rect x="11" y="10.5" width="34" height="14" rx="8" fill="#FFF" opacity=".22"/>'
      + '<g transform="translate(16 16)">%s</g>' % ICON[key]
      + '<text x="60" y="35" font-family="%s" font-size="20" font-weight="700" fill="#FFF" textLength="%d" lengthAdjust="spacingAndGlyphs">%s</text>' % (FONT, tw, E(label))
      + '</g></g></svg>')
    open(os.path.join(OUT, n + ".svg"), "w", encoding="utf-8").write(svg)
print("roles ok")

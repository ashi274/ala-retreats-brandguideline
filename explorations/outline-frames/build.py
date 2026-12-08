"""Builds the ALA line-work canvas (Design artifact) into ./project. Run: python3 -I build.py"""
import json, os, math, datetime, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lineart import ART, FRAME, P, bez, bez_d, norm, f

ROOT = HERE
os.makedirs(ROOT + "/project", exist_ok=True)

IMG = {
    "monstera": "/_blob/c7d978be7c0fccd651ca7d3a848f5acf",
    "vembanad": "/_blob/324bfebd79ee1a3ce0fb864589bd551d",
    "canal": "/_blob/b48081ace234d3fe569e240e14160dcf",
    "river": "/_blob/1767d2bbaa1e2ce6dddac2ebff04f4da",
    "coffee": "/_blob/b39618a15c0fbb6c4eb90a13819419e2",
    "logo_white": "/_blob/8955475a5137c7e4a852dde0881dab10",
    "logo_green": "/_blob/5a7fce1e668a2c8acc72a913090b4922",
}
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Arsenal:wght@400;700&amp;family=Lato:wght@300;400;700&amp;display=swap" rel="stylesheet">'
F_D = "font-family: Arsenal, Georgia, serif; font-weight: 400"
F_B = "font-family: Lato, Arial, sans-serif"
WHITE, FOREST, SAND = "#F3F3F3", "#1F3A2E", "#EDE4D6"

# ---------- extra strokes ----------
def waves(x0, x1, y, amp=2.2, period=9.0, phase=0.0):
    n = max(12, int((x1 - x0) / 6))
    return P([(x0 + (x1-x0)*i/n, y + amp*math.sin((x0 + (x1-x0)*i/n)/period + phase)) for i in range(n+1)])

def river(x0, x1, y0, rows, gap=18):
    out = []
    for i in range(rows):
        inset = (x1 - x0) * (0.08*i + (0.05 if i % 2 else 0))
        out.append(waves(x0 + inset, x1 - inset*0.6, y0 + i*gap, phase=i*1.3))
    return " ".join(out)

def sun(cx, cy, r, horizon=None):
    if horizon is None:
        return f"M{f(cx-r)} {f(cy)} A{f(r)} {f(r)} 0 1 1 {f(cx+r)} {f(cy)} A{f(r)} {f(r)} 0 1 1 {f(cx-r)} {f(cy)}"
    dy = horizon - cy
    dx = math.sqrt(max(r*r - dy*dy, 0))
    return f"M{f(cx-dx)} {f(horizon)} A{f(r)} {f(r)} 0 1 1 {f(cx+dx)} {f(horizon)}"

def sprig(p0, p1, p2, leaves=8, size=22):
    out = [P([bez(p0, p1, p2, i/20) for i in range(21)])]
    for i in range(1, leaves+1):
        t = i/(leaves+1)
        c = bez(p0, p1, p2, t); d = norm(bez_d(p0, p1, p2, t))
        for s in (1, -1):
            nx, ny = -d[1]*s, d[0]*s
            L = size*(1 - 0.35*t)
            tip = (c[0] + (nx*0.85 + d[0]*0.5)*L, c[1] + (ny*0.85 + d[1]*0.5)*L)
            m = ((c[0]+tip[0])/2, (c[1]+tip[1])/2)
            out.append(f"M{f(c[0])} {f(c[1])} Q{f(m[0]+d[0]*L*0.3)} {f(m[1]+d[1]*L*0.3)} {f(tip[0])} {f(tip[1])} "
                       f"Q{f(m[0]-d[0]*L*0.3)} {f(m[1]-d[1]*L*0.3)} {f(c[0])} {f(c[1])}")
    return " ".join(out)

def reeds(x0, x1, base, h, n=9):
    out = []
    for i in range(n):
        x = x0 + (x1-x0)*i/(n-1)
        hh = h*(0.6 + 0.4*math.sin(i*2.3)**2)
        lean = 18*math.sin(i*1.7)
        out.append(f"M{f(x)} {f(base)} Q{f(x+lean*0.3)} {f(base-hh*0.6)} {f(x+lean)} {f(base-hh)}")
    return " ".join(out)

def place(name, x, y, s=1.0, rot=0.0, frame=False):
    d = (FRAME + " " if frame else "") + (ART[name] if name else "")
    return f'<path transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({s})" d="{d.strip()}"></path>'

def raw(d):
    return f'<path d="{d}"></path>'

import re as _re
def weigh(inner, sw):
    def fix(m):
        sc = float(m.group(2))
        return f'{m.group(1)} stroke-width="{f(sw/sc)}"'
    return _re.sub(r'(<path transform="[^"]*scale\(([0-9.]+)\)")', fix, inner)

def layer(w, h, inner, stroke, sw=1.6, extra="", style=""):
    """Full-size SVG overlay; strokes keep their width at any zoom."""
    return (f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" fill="none" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" '
            f'style="position: absolute; inset: 0; width: 100%; height: 100%; {style}">'
            f'{extra}{weigh(inner, sw)}</svg>')

def trace(w, h, box, inner, uid, sw=1.6):
    """Same strokes in white over the photo box and in Forest on the paper around it."""
    x, y, bw, bh = box
    return (f'<svg viewBox="0 0 {w} {h}" fill="none" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true" style="position: absolute; inset: 0; width: 100%; height: 100%">'
                        f'<defs><clipPath id="{uid}-in"><rect x="{x}" y="{y}" width="{bw}" height="{bh}"></rect></clipPath>'
            f'<mask id="{uid}-out"><rect width="{w}" height="{h}" fill="#fff"></rect><rect x="{x}" y="{y}" width="{bw}" height="{bh}" fill="#000"></rect></mask></defs>'
            f'<g clip-path="url(#{uid}-in)" stroke="{WHITE}">{weigh(inner, sw)}</g>'
            f'<g mask="url(#{uid}-out)" stroke="{FOREST}">{weigh(inner, sw)}</g></svg>')

def photo(src, alt, style=""):
    return f'<img src="{src}" alt="{alt}" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; {style}">'

def shade(css):
    return f'<div style="position: absolute; inset: 0; background: {css}"></div>'

def page(title, w, h, body, line_default=None):
    props = {"$preview": {"width": w, "height": h}}
    rv = "return {};"
    if line_default:
        props["line"] = {"editor": "color", "default": line_default, "options": [WHITE, SAND, "#F2C57C"], "section": "Line work"}
        rv = f"return {{ line: this.props.line ?? '{line_default}' }};"
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONTS}
<style>
body{{margin:0}}
a{{color:#1F3A2E}}a:hover{{color:#4F6B56}}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{json.dumps(props)}'>
class Component extends DCLogic {{
renderVals() {{
{rv}
}}
}}
</script>
</body>
</html>
'''

# =============== Main: the system sheet ===============
TW, TH = 405, 300
def tile(bg, content, name, use):
    return f'''<figure style="margin: 0; display: flex; flex-direction: column; gap: 14px">
<div style="position: relative; height: {TH}px; overflow: hidden; border-radius: 4px; background: {bg}">{content}</div>
<figcaption style="{F_B}; font-size: 14px; line-height: 1.5; color: #4A5A4F"><b style="display: block; {F_D}; font-size: 20px; color: {FOREST}; margin-bottom: 2px">{name}</b>{use}</figcaption>
</figure>'''

tiles = [
    tile(FOREST, photo(IMG["canal"], "Backwater canal with palms", "filter: saturate(0.9)") + shade("rgba(20,36,28,0.25)")
         + layer(TW, TH, place("banana", 190, 30, 0.95, -6), WHITE),
         "Leaf, cropped", "One big leaf cut by the edge, drawn over a calm part of the photo. The everyday choice."),
    tile(FOREST, photo(IMG["vembanad"], "Houseboat at golden hour") + shade("rgba(20,36,28,0.15)")
         + layer(TW, TH, raw(river(20, 390, 222, 4, 15)), WHITE),
         "River lines", "A few long lines across the water. River, stay and evening posts."),
    tile(FOREST, layer(TW, TH, raw(sun(250, 190, 62, horizon=190) + " " + river(60, 400, 210, 4, 16)), SAND),
         "Sun on the horizon", "A half sun and its water lines. Works on flat Forest or Olive with no photo."),
    tile("#F6F1E9", f'<div style="position: absolute; left: 36px; top: 34px; width: 210px; height: 170px; overflow: hidden">{photo(IMG["river"], "Jungle river bank")}</div>'
         + trace(TW, TH, (36, 34, 210, 170), place("banana", 150, 60, 0.62, 4), "tt"),
         "Drawn past the photo", "The line starts on the photo and carries on over the paper. Editorial posts, print."),
    tile("#F6F1E9", f'<div style="position: absolute; left: 40px; top: 118px; {F_D}; font-size: 30px; line-height: 1.15; color: {FOREST}">Coffee by<br>the water.</div>'
         + layer(TW, TH, raw(sprig((240, 210), (290, 150), (372, 110), 7, 20)), FOREST, 1.6),
         "Sprig beside the type", "A small sprig or reed next to a headline. Menus, cards, captions on Sand."),
    tile(FOREST, photo(IMG["monstera"], "Monstera leaves", "filter: brightness(0.88)")
         + layer(TW, TH, place("banana", 132, 40, 0.53, 0, frame=True), WHITE),
         "The arch, now and then", "The framed drawing is one option, not the default. Keep it for special pieces."),
]

def rules(title, items, dont=False):
    lis = "".join(f'<li style="padding: 10px 0; border-top: 1px solid rgba(31,58,46,.16)">{i}</li>' for i in items)
    return f'''<div style="display: flex; flex-direction: column; gap: 10px">
<h2 style="margin: 0; {F_D}; font-size: 24px; color: {'#8A5A3B' if dont else FOREST}">{title}</h2>
<ul style="margin: 0; padding: 0; list-style: none; {F_B}; font-size: 15px; line-height: 1.5; color: #2E3A2F">{lis}</ul>
</div>'''

MAIN_H = 1760
main_body = f'''<div style="width: 1440px; height: {MAIN_H}px; box-sizing: border-box; padding: 80px; background: {SAND}; color: {FOREST}; display: flex; flex-direction: column; gap: 64px">
<div style="display: grid; grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr); gap: 64px; align-items: end">
<div style="display: flex; flex-direction: column; gap: 18px">
<h1 style="margin: 0; {F_D}; font-size: 52px; line-height: 1.08; letter-spacing: -0.01em">Line work: fine strokes drawn over real light.</h1>
<p style="margin: 0; {F_B}; font-size: 17px; line-height: 1.6; color: #4A5A4F; max-width: 58ch">A single fine line, like an ink-pen sketch laid over a print. It can be a cropped leaf, a few river lines, a sun on the horizon, a sprig by the type, or now and then a framed drawing. One gesture per piece, and not on every piece.</p>
</div>
<div style="{F_B}; font-size: 14px; line-height: 1.5; color: #4A5A4F; display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 8px 20px; border-top: 1px solid rgba(31,58,46,.25); padding-top: 18px">
<b style="color: {FOREST}">Stroke</b><span>One weight per piece: 3 px on a 1080 post, 2.5 px on a 1440 web hero, about 0.35 mm in print. Round ends.</span>
<b style="color: {FOREST}">Colour</b><span>Logo White on photos, Sand on Forest, Forest on Sand paper.</span>
<b style="color: {FOREST}">Drawings</b><span>Banana, monstera, coconut palm, lotus, café cup, curry sprig, reeds, river, sun.</span>
<b style="color: {FOREST}">How often</b><span>About one post in four on the grid.</span>
</div>
</div>
<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 40px 32px">
{"".join(tiles)}
</div>
<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 48px">
{rules("Choosing a gesture", ["Echo the photo: a leaf on greenery, lines on water, a sun at golden hour.", "Pick one gesture per piece and let it run off an edge.", "On flat colour or paper, the line can be the only picture."])}
{rules("Placing it", ["Over sky, water or deep shade, never across a busy middle.", "Keep it behind or beside the headline, never through it.", "The filled leaf set still leads surfaces without photos."])}
{rules("Don't", ["Fill shapes, add shading, or mix stroke weights.", "Draw over faces or the logo, or stack two gestures.", "Colour lines Terracotta or Gold on photos."], dont=True)}
</div>
</div>'''

# =============== Post 1080x1350: leaf cropped ===============
post_body = f'''<div style="width: 1080px; height: 1350px; position: relative; overflow: hidden; background: {FOREST}">
{photo(IMG["monstera"], "Monstera leaves in shade", "filter: saturate(0.92) brightness(0.88)")}
{shade("linear-gradient(180deg, rgba(20,36,28,0.1) 0%, rgba(20,36,28,0.2) 55%, rgba(20,36,28,0.74) 100%)")}
{layer(1080, 1350, place("banana", 560, -150, 2.8, -8), "{{line}}", 3)}
<div style="position: absolute; left: 80px; right: 80px; bottom: 84px; display: flex; justify-content: space-between; align-items: flex-end; gap: 40px">
<h1 style="margin: 0; {F_D}; font-size: 60px; line-height: 1.1; color: {WHITE}; letter-spacing: 0.01em; max-width: 12em">Work where the leaves are.</h1>
<img src="{IMG['logo_white']}" alt="ALA" style="width: 104px; height: auto; flex: none; opacity: 0.92">
</div>
</div>'''

# =============== Story 1080x1920: sun + river lines ===============
story_body = f'''<div style="width: 1080px; height: 1920px; position: relative; overflow: hidden; background: #2E3A2F">
{photo(IMG["vembanad"], "Houseboat on the backwater at golden hour", "object-position: 50% 50%; filter: saturate(0.95)")}
{shade("linear-gradient(180deg, rgba(20,36,28,0.2) 0%, rgba(20,36,28,0) 30%, rgba(20,36,28,0) 58%, rgba(20,36,28,0.72) 100%)")}
{layer(1080, 1920, raw(sun(540, 560, 120) + " " + river(120, 1000, 1110, 5, 26)), "{{line}}", 3)}
<div style="position: absolute; left: 0; right: 0; bottom: 200px; display: flex; flex-direction: column; align-items: center; gap: 36px">
<h1 style="margin: 0; {F_D}; font-size: 62px; line-height: 1.1; color: {WHITE}; text-align: center">Evenings on the backwater.</h1>
<img src="{IMG['logo_white']}" alt="ALA" style="width: 96px; height: auto; opacity: 0.9">
</div>
</div>'''

# =============== Web hero 1440x900: palm, unframed ===============
nav = "".join(f'<a href="#" style="color: {WHITE}; text-decoration: none">{n}</a>' for n in ["Stay", "Work", "The river", "Café"])
web_body = f'''<div style="width: 1440px; height: 900px; position: relative; overflow: hidden; background: {FOREST}; {F_B}">
{photo(IMG["canal"], "Palm-lined backwater canal with moored boats", "filter: saturate(0.92)")}
{shade("linear-gradient(90deg, rgba(20,36,28,0.8) 0%, rgba(20,36,28,0.45) 45%, rgba(20,36,28,0.12) 75%)")}
{layer(1440, 900, place("palm", 900, 110, 1.9), "{{line}}", 2.6)}
<div style="position: absolute; left: 80px; right: 80px; top: 40px; display: flex; align-items: center; justify-content: space-between; gap: 24px">
<img src="{IMG['logo_white']}" alt="ALA" style="width: 96px; height: auto">
<nav style="display: flex; gap: 36px; font-size: 14px; letter-spacing: 0.04em">{nav}</nav>
</div>
<div style="position: absolute; left: 80px; top: 300px; width: 560px; display: flex; flex-direction: column; gap: 22px; color: {WHITE}">
<h1 style="margin: 0; {F_D}; font-size: 56px; line-height: 1.08">A riverside place to work, slowly.</h1>
<p style="margin: 0; font-size: 17px; line-height: 1.65; opacity: 0.88; max-width: 42ch">Desks under the palms, a café on the water and quiet that lasts all day.</p>
<a href="#" style="align-self: flex-start; margin-top: 12px; background: #E6E2DE; color: {FOREST}; text-decoration: none; font-weight: 700; font-size: 14px; letter-spacing: 0.04em; padding: 15px 28px; border-radius: 999px">Plan a visit</a>
</div>
</div>'''

# =============== Editorial post 1080x1350: line drawn past the photo ===============
BOX = (120, 150, 840, 820)
trace_body = f'''<div style="width: 1080px; height: 1350px; position: relative; overflow: hidden; background: #F6F1E9">
<div style="position: absolute; left: {BOX[0]}px; top: {BOX[1]}px; width: {BOX[2]}px; height: {BOX[3]}px; overflow: hidden">{photo(IMG["river"], "Banana plants on a jungle river bank", "filter: saturate(0.92)")}</div>
{trace(1080, 1350, BOX, place("banana", 560, 520, 1.75, 8), "tr", 3)}
<div style="position: absolute; left: 120px; bottom: 110px; display: flex; flex-direction: column; gap: 28px">
<h1 style="margin: 0; {F_D}; font-size: 56px; line-height: 1.1; color: {FOREST}; max-width: 9em">Work a few steps from the water.</h1>
<img src="{IMG['logo_green']}" alt="ALA" style="width: 92px; height: auto">
</div>
</div>'''

# =============== Table card 840x1188: cup + reeds, no frame ===============
card_body = f'''<div style="width: 840px; height: 1188px; position: relative; overflow: hidden; box-sizing: border-box; padding: 110px 100px 90px; background: #F6F1E9; color: {FOREST}; display: flex; flex-direction: column; align-items: center; gap: 48px; {F_B}">
{layer(840, 1188, raw(reeds(-20, 300, 1210, 230, 8)), FOREST, 2, style="opacity: 0.55")}
<svg viewBox="40 80 220 320" fill="none" stroke="{FOREST}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="width: 240px; height: 349px; position: relative">{place("cup", 0, 0)}</svg>
<div style="position: relative; display: flex; flex-direction: column; align-items: center; gap: 14px; text-align: center">
<h1 style="margin: 0; {F_D}; font-size: 44px; line-height: 1.1">Make yourself at home.</h1>
<p style="margin: 0; font-size: 16px; line-height: 1.6; color: #4A5A4F; max-width: 34ch">Ask at the café for anything you need. Refills are a wave away.</p>
</div>
<div style="position: relative; width: 100%; max-width: 440px; font-size: 16px; display: flex; flex-direction: column">
<div style="display: flex; justify-content: space-between; gap: 20px; padding: 14px 0; border-top: 1px solid rgba(31,58,46,.2)"><span style="color: #4A5A4F">Wi-Fi</span><b>[NETWORK NAME]</b></div>
<div style="display: flex; justify-content: space-between; gap: 20px; padding: 14px 0; border-top: 1px solid rgba(31,58,46,.2); border-bottom: 1px solid rgba(31,58,46,.2)"><span style="color: #4A5A4F">Password</span><b>[PASSWORD]</b></div>
</div>
<img src="{IMG['logo_green']}" alt="ALA" style="position: relative; width: 88px; height: auto; margin-top: auto">
</div>'''

files = {
    "Main.dc.html": page("Line work system", 1440, MAIN_H, main_body),
    "Post.dc.html": page("Instagram post", 1080, 1350, post_body, WHITE),
    "Story.dc.html": page("Instagram story", 1080, 1920, story_body, WHITE),
    "WebHero.dc.html": page("Website hero", 1440, 900, web_body, WHITE),
    "Editorial.dc.html": page("Editorial post", 1080, 1350, trace_body),
    "TableCard.dc.html": page("Café table card", 840, 1188, card_body),
}
for k, v in files.items():
    open(f"{ROOT}/project/{k}", "w").write(v)

idx_path = f"{ROOT}/project/canvas.json"
c = json.load(open(idx_path))
c["title"] = c.get("title") or "ALA line work"
R = MAIN_H + 480
c["boards"] = {
    "Main.dc.html": {"x": 0, "y": 0, "w": 1440, "h": MAIN_H, "title": "Line work · system"},
    "Post.dc.html": {"x": 0, "y": R, "w": 1080, "h": 1350, "title": "Post 4:5 · leaf cropped"},
    "Story.dc.html": {"x": 1160, "y": R, "w": 1080, "h": 1920, "title": "Story 9:16 · sun and river lines"},
    "WebHero.dc.html": {"x": 2320, "y": R, "w": 1440, "h": 900, "title": "Website hero · palm, unframed"},
    "Editorial.dc.html": {"x": 0, "y": R + 1350 + 120, "w": 1080, "h": 1350, "title": "Post 4:5 · drawn past the photo"},
    "TableCard.dc.html": {"x": 2320, "y": R + 900 + 120, "w": 840, "h": 1188, "title": "Café table card · sprig and reeds"},
}
c["order"] = list(c["boards"])
c["notes"]["apps"].update({"y": R - 260, "text": "On real photos and paper"})
json.dump(c, open(idx_path, "w"), indent=1)
print({k: len(v) for k, v in files.items()})

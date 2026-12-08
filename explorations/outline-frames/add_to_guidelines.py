"""Adds the Line work guidance to ../../index.html and exports the line-art SVGs. Run once: python3 -I add_to_guidelines.py"""
import os, re, sys, math, zipfile
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from lineart import ART, FRAME, P, bez, bez_d, norm, f

# small strokes (same maths as build.py)
def waves(x0, x1, y, amp=2.2, period=9.0, phase=0.0):
    n = max(12, int((x1 - x0) / 6))
    return P([(x0 + (x1-x0)*i/n, y + amp*math.sin((x0 + (x1-x0)*i/n)/period + phase)) for i in range(n+1)])
def river(x0, x1, y0, rows, gap=18):
    return " ".join(waves(x0 + (x1-x0)*(0.08*i + (0.05 if i % 2 else 0)), x1 - (x1-x0)*(0.08*i + (0.05 if i % 2 else 0))*0.6, y0 + i*gap, phase=i*1.3) for i in range(rows))
def half_sun(cx, cy, r):
    return f"M{f(cx-r)} {f(cy)} A{f(r)} {f(r)} 0 1 1 {f(cx+r)} {f(cy)}"
def sprig(p0, p1, p2, leaves=8, size=22):
    out = [P([bez(p0, p1, p2, i/20) for i in range(21)])]
    for i in range(1, leaves+1):
        t = i/(leaves+1); c = bez(p0, p1, p2, t); d = norm(bez_d(p0, p1, p2, t))
        for s in (1, -1):
            nx, ny = -d[1]*s, d[0]*s; L = size*(1 - 0.35*t)
            tip = (c[0] + (nx*0.85 + d[0]*0.5)*L, c[1] + (ny*0.85 + d[1]*0.5)*L)
            m = ((c[0]+tip[0])/2, (c[1]+tip[1])/2)
            out.append(f"M{f(c[0])} {f(c[1])} Q{f(m[0]+d[0]*L*0.3)} {f(m[1]+d[1]*L*0.3)} {f(tip[0])} {f(tip[1])} Q{f(m[0]-d[0]*L*0.3)} {f(m[1]-d[1]*L*0.3)} {f(c[0])} {f(c[1])}")
    return " ".join(out)

NS = 'vector-effect="non-scaling-stroke"'
def pth(d): return f'<path {NS} d="{d}"/>'

LINES = {"banana": "Banana leaf", "monstera": "Monstera", "palm": "Coconut palm", "lotus": "Lotus", "cup": "Café cup"}

# ---------- 1. line-art SVG exports ----------
outdir = os.path.join(REPO, "line-art")
os.makedirs(outdir, exist_ok=True)
def export(name, d):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 420" width="300" height="420" fill="none" '
            f'stroke="#1F3A2E" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="{d}"/></svg>\n')
exports = {f"ala-line-{k}.svg": ART[k] for k in LINES}
exports["ala-line-arch.svg"] = FRAME
exports.update({f"ala-line-arch-{k}.svg": FRAME + " " + ART[k] for k in LINES})
for fn, d in exports.items():
    open(os.path.join(outdir, fn), "w").write(export(fn, d))
with zipfile.ZipFile(os.path.join(REPO, "line-art.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for fn in sorted(exports):
        z.write(os.path.join(outdir, fn), f"line-art/{fn}")

# ---------- 2. guidelines page ----------
path = os.path.join(REPO, "index.html")
s = open(path).read()
assert 'id="lw"' not in s, "line work already added"

def once(old, new):
    global s
    assert s.count(old) == 1, f"expected one match for: {old[:70]}"
    s = s.replace(old, new)

css = """
/* ==========================================================
   07 Graphic elements · Line work
   ========================================================== */
.lw{fill:none;stroke:currentColor;stroke-width:1.5px;stroke-linecap:round;stroke-linejoin:round}
.lw-intro{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px 56px;margin-bottom:40px}
.lw-intro p{font-size:16px;line-height:1.75;color:var(--fg-2);max-width:60ch}
.lw-intro p:first-child{color:var(--fg);font-size:18px}
.lwuse{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2px}
.lwuse figure{position:relative;overflow:hidden;min-height:400px;display:flex;align-items:flex-end;padding:24px;background-size:cover;background-position:center;color:#F3F3F3}
.lwuse figure > svg{position:absolute;inset:0;width:100%;height:100%}
.lwuse figure.paper{background:#F6F1E9;color:var(--forest)}
.lwuse figcaption{position:relative;font-size:12px;line-height:1.5;max-width:34ch}
.lwuse figcaption b{display:block;font-family:var(--font-display);font-weight:400;font-size:22px;margin-bottom:2px}
.lwuse .f1{background-image:linear-gradient(0deg,rgba(20,35,27,.75),rgba(20,35,27,.2) 55%),url(assets/photos/backwater-canal-palms.jpg)}
.lwuse .f2{background-image:linear-gradient(0deg,rgba(20,35,27,.75),rgba(20,35,27,.1) 55%),url(assets/photos/vembanad-golden-hour.jpg)}
.lwuse .f3{background:var(--forest);color:var(--sand)}
.lwuse .f6{background-image:linear-gradient(0deg,rgba(20,35,27,.8),rgba(20,35,27,.25) 55%),url(assets/photos/monstera.jpg)}
.lwuse .hl{position:absolute;left:24px;top:96px;font-family:var(--font-display);font-size:30px;line-height:1.15}
.lwset{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:2px}
.lwset .im{background:#F6F1E9;color:var(--forest);aspect-ratio:3/4;display:grid;place-items:center;padding:12% 16%}
.lwset .im svg{width:100%;height:100%}
.lwset figcaption{padding:14px 4px 0;font-size:13px;line-height:1.5;color:var(--fg-2)}
.lwset figcaption b{display:block;color:var(--fg);font-family:var(--font-display);font-weight:400;font-size:18px}
.lwspec{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0 32px;margin-top:48px}
.lwspec div{border-top:1px solid var(--rule-strong);padding:16px 0 4px}
.lwspec dt{font-size:11px;letter-spacing:.16em;text-transform:uppercase;font-weight:700;color:var(--fg-2);margin-bottom:8px}
.lwspec dd{margin:0;font-size:14px;line-height:1.7;color:var(--fg)}
.lwspec dd span{font-variant-numeric:tabular-nums;white-space:nowrap}
@media (max-width:960px){.lwuse{grid-template-columns:repeat(2,minmax(0,1fr))}.lwset{grid-template-columns:repeat(3,minmax(0,1fr))}.lwspec{grid-template-columns:repeat(2,minmax(0,1fr))}.lw-intro{grid-template-columns:minmax(0,1fr)}}
@media (max-width:600px){.lwuse{grid-template-columns:minmax(0,1fr);gap:8px}.lwuse figure{min-height:340px}.lwset{grid-template-columns:repeat(2,minmax(0,1fr))}.lwspec{grid-template-columns:minmax(0,1fr)}}
"""
# insert the CSS just before the first </style> (the main stylesheet)
i = s.index("</style>")
s = s[:i] + css + s[i:]

# symbols: one per drawing, stroke inherited from the <svg class="lw"> that uses it
symbols = "\n    <!-- Line work: single-weight outline drawings (stroke inherits; width stays constant at any size) -->\n"
for k in LINES:
    symbols += f'<symbol id="line-{k}" viewBox="0 0 300 420">{pth(ART[k])}</symbol>\n'
symbols += f'<symbol id="line-arch" viewBox="0 0 300 420">{pth(FRAME)}</symbol>\n'
once('<symbol id="leaf-banana"', symbols + '<symbol id="leaf-banana"')

# section 07: lead, don't rule, new Line work block
once("They always arrive oversized and cut by an edge, and stay one step from the background colour so the logo and headline still lead.</p>",
     "They always arrive oversized and cut by an edge, and stay one step from the background colour so the logo and headline still lead. Now and then the same plants appear as a fine line drawn over a photo: that is line work, further down.</p>")
once("<li>Use outlined, cartoon or clip-art leaves.</li>",
     "<li>Use cartoon or clip-art leaves, or mix filled leaves and line work in one piece.</li>")

lw = f'''
  <div class="sub" id="lw"><h3>Line work</h3><span class="eyebrow">A fine line over real light</span></div>
  <div class="lw-intro">
    <p>Line work is a single, even line drawn over our photography or onto paper, like an ink-pen sketch laid over a print. It is drawn from the same riverbank plants as the leaf set, so it always feels of the place, and it lets real photos stay the hero instead of covering them with flat shapes.</p>
    <p>It is a second layer, used now and then: about one post in four on the grid, one moment on a page, one gesture per piece. Filled leaves stay for brand surfaces without a photo; line work belongs on photos and printed paper. The two never appear together.</p>
  </div>
  <div class="lwuse">
    <figure class="f1">
      <svg class="lw" viewBox="0 0 400 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><use href="#line-banana" x="175" y="-110" width="300" height="420" transform="rotate(-8 325 100)"/></svg>
      <figcaption><b>Leaf, cropped</b>One large leaf cut by the edge, over a calm part of the photo. The everyday choice.</figcaption>
    </figure>
    <figure class="f2">
      <svg class="lw" viewBox="0 0 400 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{pth(river(30, 390, 236, 4, 15))}</svg>
      <figcaption><b>River lines</b>A few long lines across the water. River, stay and evening posts.</figcaption>
    </figure>
    <figure class="f3">
      <svg class="lw" viewBox="0 0 400 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{pth(half_sun(250, 170, 64) + " " + river(70, 400, 190, 4, 16))}</svg>
      <figcaption><b>Sun on the horizon</b>A half sun and its water lines. Works on flat Forest or Olive when there is no photo.</figcaption>
    </figure>
    <figure class="paper f4">
      <svg viewBox="0 0 400 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <defs><clipPath id="lwIn"><rect x="28" y="28" width="220" height="190"/></clipPath><mask id="lwOut"><rect width="400" height="400" fill="#fff"/><rect x="28" y="28" width="220" height="190" fill="#000"/></mask></defs>
        <image href="assets/photos/jungle-river.jpg" x="28" y="28" width="220" height="190" preserveAspectRatio="xMidYMid slice"/>
        <g class="lw" clip-path="url(#lwIn)" style="color:#F3F3F3"><use href="#line-banana" x="118" y="-58" width="250" height="350" transform="rotate(6 243 117)"/></g>
        <g class="lw" mask="url(#lwOut)" style="color:var(--forest)"><use href="#line-banana" x="118" y="-58" width="250" height="350" transform="rotate(6 243 117)"/></g>
      </svg>
      <figcaption><b>Drawn past the photo</b>The line starts on the photo in white and carries on over the paper in Forest Green. Editorial posts and print.</figcaption>
    </figure>
    <figure class="paper f5">
      <div class="hl">Coffee by<br>the water.</div>
      <svg class="lw" viewBox="0 0 400 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{pth(sprig((230, 196), (282, 136), (368, 96), 7, 20))}</svg>
      <figcaption><b>Sprig beside the type</b>A small curry sprig or reed next to a headline. Menus, table cards, invitations on Sand.</figcaption>
    </figure>
    <figure class="f6">
      <svg class="lw" viewBox="0 0 400 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><use href="#line-arch" x="125" y="24" width="150" height="210"/><use href="#line-banana" x="125" y="24" width="150" height="210"/></svg>
      <figcaption><b>The arch, now and then</b>A framed drawing is one option, never the default. Keep it for openings, invitations and special posts.</figcaption>
    </figure>
  </div>

  <div class="sub"><h3>The line set</h3><span class="eyebrow">Five drawings and the arch · SVG</span></div>
  <div class="lwset">
''' + "".join(f'''    <figure><div class="im"><svg class="lw" viewBox="0 0 300 420" aria-hidden="true"><use href="#line-{k}"/></svg></div><figcaption><b>{t}</b>{c}</figcaption></figure>
''' for k, t, c in [
    ("banana", "Banana leaf", "Torn edges. Covers, hero posts, the website."),
    ("monstera", "Monstera", "Split leaf. Over deep green photos."),
    ("palm", "Coconut palm", "Leaning over water. River and stay pages."),
    ("lotus", "Lotus", "Still water. Rest and quiet hours."),
    ("cup", "Café cup", "With a curry sprig. Café and menus."),
    ("arch", "The arch", "Holds any drawing, or frames the photo itself."),
]) + '''  </div>
  <p class="small" style="margin-top:20px;max-width:80ch">River lines, the half sun, curry sprigs and reeds are drawn freely in the same line. Draw new plants the same way: one even line, open ends, no fills, no shading and no cross-hatching.</p>

  <dl class="lwspec">
    <div><dt>Line weight</dt><dd>Instagram post or story, 1080 wide: <span>3 px</span><br>Website hero, 1440 wide: <span>2.5 px</span><br>Small screen use: <span>1.5 px</span><br>Print: <span>0.35 mm</span> (about 1 pt)</dd></div>
    <div><dt>Colour</dt><dd>Logo White on photos<br>Sand on Forest or Olive<br>Forest Green on Sand paper<br>Never Terracotta or Gold on photos</dd></div>
    <div><dt>Size &amp; crop</dt><dd>A third to two thirds of the piece<br>Let it run off at least one edge<br>The arch: 5 : 7, two lines 3% of its width apart</dd></div>
    <div><dt>How often</dt><dd>About one post in four<br>One gesture per piece<br>Keep one weight throughout a piece</dd></div>
  </dl>

  <div class="cols c2" style="margin-top:56px;gap:40px 56px">
    <div class="rules"><h5>Do</h5><ul><li>Echo the photo: a leaf over greenery, lines on water, a sun at golden hour.</li><li>Place it over sky, water or deep shade, where the photo is calm.</li><li>Keep it beside or behind the headline, with clear space around the logo.</li><li>Scale the weight to the format, using the table above.</li></ul></div>
    <div class="rules dont"><h5>Don't</h5><ul><li>Fill shapes, add shading or mix line weights.</li><li>Draw through faces, the headline or the logo.</li><li>Stack two gestures, or add line work to every post.</li><li>Use hairlines that vanish on a phone: under 2 px on a 1080 post.</li></ul></div>
  </div>
'''
once('\n  <div class="sub"><h3>The mark as texture</h3>', lw + '\n  <div class="sub"><h3>The mark as texture</h3>')

# imagery: leave room for it
once("<li>Text overlays only on calm areas, with a Forest Green overlay at 30–50%</li>",
     "<li>Text overlays only on calm areas, with a Forest Green overlay at 30–50%</li><li>Calm sky, water and shade also leave room for line work (section 07)</li>")

# applications: line work on the monstera feed post
once('<div class="social s4"><span class="eyebrow">Retreats</span>',
     '<div class="social s4"><svg class="leaf lw" viewBox="0 0 300 420" aria-hidden="true" style="color:#F3F3F3;width:95%;right:-30%;top:-56%;transform:rotate(-14deg)"><use href="#line-banana"/></svg><span class="eyebrow">Retreats</span>')

# downloads + tokens
once('<a class="dl-item" href="png.zip" download>',
     '<a class="dl-item" href="line-art.zip" download><div class="th" style="background:#F6F1E9"><svg class="lw" viewBox="0 0 300 420" style="color:var(--forest);height:80%;width:auto"><use href="#line-banana"/></svg></div><b>Line art · SVG</b><span class="fmt">11 drawings · zip</span><span class="go">Download</span></a>\n    <a class="dl-item" href="png.zip" download>')
once('<span class="c">/* Type */</span>',
     '<span class="c">/* Line work */</span>\n  <span class="k">--ala-line-post</span>:  3px;     <span class="c">/* 1080 wide social */</span>\n  <span class="k">--ala-line-web</span>:   2.5px;   <span class="c">/* 1440 wide hero */</span>\n  <span class="k">--ala-line-print</span>: 0.35mm;\n\n  <span class="c">/* Type */</span>')

# nav label
once('<a href="#elements">Leaves</a>', '<a href="#elements">Elements</a>')

open(path, "w").write(s)
print("ok", len(exports), "svgs")

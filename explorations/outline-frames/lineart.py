"""ALA outline line-art set. Each drawing returns SVG path data in a 300x420 arch box."""
import math, json, sys

def f(v): return f"{v:.1f}".rstrip('0').rstrip('.')
def P(pts): return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts)

def bez(p0, p1, p2, t):
    u = 1 - t
    return (u*u*p0[0] + 2*u*t*p1[0] + t*t*p2[0], u*u*p0[1] + 2*u*t*p1[1] + t*t*p2[1])

def bez_d(p0, p1, p2, t):
    return (2*(1-t)*(p1[0]-p0[0]) + 2*t*(p2[0]-p1[0]), 2*(1-t)*(p1[1]-p0[1]) + 2*t*(p2[1]-p1[1]))

def norm(v):
    l = math.hypot(*v) or 1
    return (v[0]/l, v[1]/l)

# ---------- arch frames ----------
def arch(x0, y0, x1, y1, inset=0):
    x0 += inset; x1 -= inset; y0 += inset; y1 -= inset
    r = (x1 - x0) / 2
    return f"M{f(x0)} {f(y1)} V{f(y0 + r)} A{f(r)} {f(r)} 0 0 1 {f(x1)} {f(y0 + r)} V{f(y1)} Z"

FRAME = arch(6, 6, 294, 414) + " " + arch(6, 6, 294, 414, 9)

# ---------- banana leaf (torn) ----------
def banana(base, ctrl, tip, width, tears, seed=0):
    """Outline with torn notches, midrib, and tear lines toward the midrib."""
    n = 60
    paths = []
    for side in (1, -1):
        pts = []
        tear_ts = [t for t, s in tears if s == side]
        for i in range(n + 1):
            t = i / n
            c = bez(base, ctrl, tip, t)
            d = norm(bez_d(base, ctrl, tip, t))
            nx, ny = -d[1]*side, d[0]*side
            w = width * (math.sin(math.pi * min(t*1.08, 1)) ** 0.6) * (0.25 + 0.75*min(1, t*4))
            pts.append((c[0] + nx*w, c[1] + ny*w))
        # split at tears: break the edge and pull a notch toward the rib
        out, seg = [], []
        for i, p in enumerate(pts):
            t = i / n
            seg.append(p)
            for tt in tear_ts:
                if abs(t - tt) < 0.5/n:
                    c = bez(base, ctrl, tip, t)
                    d = norm(bez_d(base, ctrl, tip, t))
                    depth = 0.55
                    q = (p[0] + (c[0]-p[0])*depth + d[0]*6, p[1] + (c[1]-p[1])*depth + d[1]*6)
                    seg.append(q)
                    out.append(P(seg))
                    seg = [ (p[0] + d[0]*7, p[1] + d[1]*7) ]
        out.append(P(seg))
        paths += out
    # midrib
    rib = [bez(base, ctrl, tip, i/30) for i in range(31)]
    paths.append(P(rib))
    return " ".join(paths)

def banana_art():
    a = banana((70, 410), (60, 210), (250, 70), 46, [(0.35, 1), (0.55, 1), (0.72, 1), (0.45, -1), (0.66, -1), (0.82, -1)])
    b = banana((80, 410), (170, 300), (265, 250), 34, [(0.4, 1), (0.62, 1), (0.5, -1), (0.75, -1)])
    c = banana((64, 410), (20, 300), (60, 140), 26, [(0.45, -1), (0.7, 1)])
    return a + " " + b + " " + c

# ---------- monstera ----------
def monstera(cx, cy, R, rot=0.0):
    def tr(x, y):
        c, s = math.cos(rot), math.sin(rot)
        return (cx + x*c - y*s, cy + x*s + y*c)
    def edge(a):
        r = R * (1 - 0.12*math.cos(2*a))
        return (r*math.sin(a)*1.0, -r*math.cos(a)*0.95 + R*0.05)
    AMAX = math.pi - 0.38
    bounds = [0, 0.62, 1.0, 1.36, 1.72, 2.08, 2.44, AMAX]
    gap = 0.022
    paths = []
    for side in (1, -1):
        def E(a): x, y = edge(a); return tr(x*side, y)
        def root(a):
            x, y = edge(a); k = 0.42 + 0.05*math.sin(a)
            return tr(x*side*k, y*k + R*0.06)
        for i in range(len(bounds)-1):
            a0, a1 = bounds[i], bounds[i+1]
            pts = []
            if i == 0:
                pts.append(E(0))
            else:
                pts += [root(a0), E(a0+gap)]
            n = 16
            s0 = a0 + (gap if i else 0); s1 = a1 - (gap if i < len(bounds)-2 else 0)
            pts += [E(s0 + (s1-s0)*k/n) for k in range(1, n+1)]
            if i < len(bounds)-2:
                pts.append(root(a1))
            else:
                bx, by = edge(AMAX)
                pts += [tr(side*bx*0.45, by+R*0.05), tr(side*3, R*0.42)]
            paths.append(P(pts))
        for ha in (1.18, 1.9):
            x, y = edge(ha); px, py = x*0.5*side, y*0.5 + R*0.04
            paths.append(P([tr(px + 6*math.cos(k*math.pi/8), py + 2.6*math.sin(k*math.pi/8)) for k in range(17)]))
    paths.append(P([tr(0, -R*0.86), tr(0, R*0.42)]))
    return paths

def monstera_art():
    p = monstera(150, 180, 118, rot=0.3)
    p.append("M135 290 Q118 350 112 414")
    return " ".join(p)

# ---------- coconut palm over water ----------
def palm_art():
    paths = []
    # trunk: leaning curve from bottom-left to crown
    base, ctrl, top = (95, 350), (110, 230), (175, 140)
    for off in (-5, 5):
        pts = []
        for i in range(31):
            t = i/30
            c = bez(base, ctrl, top, t); d = norm(bez_d(base, ctrl, top, t))
            w = off * (1.3 - 0.5*t)
            pts.append((c[0] - d[1]*w, c[1] + d[0]*w))
        paths.append(P(pts))
    for i in range(3, 28, 3):  # rings
        t = i/30
        c = bez(base, ctrl, top, t); d = norm(bez_d(base, ctrl, top, t))
        w = 5*(1.3-0.5*t)
        paths.append(P([(c[0]+d[1]*w*0.9, c[1]-d[0]*w*0.9), (c[0]-d[1]*w*0.9 + d[0]*2, c[1]+d[0]*w*0.9 + d[1]*2)]))
    # fronds
    crown = top
    fronds = [(-160, 0), (-120, 0), (-70, 0), (-20, 0), (25, 0), (70, 0)]
    for ang, length in [(a, 95 + (i % 3)*12) for i, (a, _) in enumerate(fronds)]:
        a = math.radians(ang)
        tip = (crown[0] + math.cos(a)*length, crown[1] + math.sin(a)*length*0.55 + length*0.35)
        mid = (crown[0] + math.cos(a)*length*0.55, crown[1] + math.sin(a)*length*0.5 - 18)
        rib = [bez(crown, mid, tip, i/24) for i in range(25)]
        paths.append(P(rib))
        for i in range(4, 23, 3):
            t = i/24
            c = bez(crown, mid, tip, t); d = norm(bez_d(crown, mid, tip, t))
            L = 15*(1-t*0.6)
            for s in (1, -1):
                nx, ny = -d[1]*s, d[0]*s
                vx, vy = norm((nx*0.5 + d[0]*0.6, ny*0.5 + d[1]*0.6 + 0.7))
                paths.append(P([c, (c[0] + vx*L, c[1] + vy*L)]))
    # water lines + small boat
    for y, x0, x1 in [(372, 40, 260), (388, 70, 230), (402, 110, 200)]:
        pts = [(x0 + (x1-x0)*i/40, y + 1.8*math.sin((x0 + (x1-x0)*i/40)/7)) for i in range(41)]
        paths.append(P(pts))
    paths.append("M180 360 Q215 368 252 358 Q216 376 180 360 Z")
    paths.append("M214 362 L232 322")
    return " ".join(paths)

# ---------- lotus ----------
def petal(cx, cy, ang, L, W):
    a = math.radians(ang)
    tip = (cx + math.sin(a)*L, cy - math.cos(a)*L)
    nx, ny = math.cos(a)*W, math.sin(a)*W
    m = (cx + math.sin(a)*L*0.5, cy - math.cos(a)*L*0.5)
    return (f"M{f(cx)} {f(cy)} Q{f(m[0]+nx)} {f(m[1]+ny)} {f(tip[0])} {f(tip[1])} "
            f"Q{f(m[0]-nx)} {f(m[1]-ny)} {f(cx)} {f(cy)}")

def lotus_art():
    cx, cy = 150, 285
    paths = [petal(cx, cy, a, L, W) for a, L, W in
             [(0, 120, 26), (-28, 110, 24), (28, 110, 24), (-58, 92, 22), (58, 92, 22), (-84, 70, 18), (84, 70, 18)]]
    # pad
    paths.append("M60 330 Q150 298 240 330 Q150 362 60 330 Z")
    paths.append("M150 330 L196 322")
    # stems/bud
    paths.append("M232 345 Q244 270 236 220")
    paths.append(petal(236, 222, 8, 38, 11))
    for y, x0, x1 in [(370, 34, 266), (388, 64, 236), (404, 100, 200)]:
        paths.append(P([(x0 + (x1-x0)*i/40, y + 1.8*math.sin((x0 + (x1-x0)*i/40)/7)) for i in range(41)]))
    return " ".join(paths)

# ---------- cup and curry sprig ----------
def cup_art():
    p = []
    p.append("M92 268 H208 V300 Q208 352 150 352 Q92 352 92 300 Z")
    p.append("M208 282 Q240 282 238 304 Q236 326 204 326")
    p.append("M62 362 Q150 388 238 362")
    p.append("M74 362 H226")
    for x in (126, 150, 174):
        p.append(f"M{x} 248 Q{x-12} 226 {x} 206 Q{x+12} 186 {x} 166")
    # curry sprig
    stem = [(70, 170), (110, 120), (170, 92)]
    p.append(P([bez(*stem, i/20) for i in range(21)]))
    for i in range(1, 9):
        t = i/9
        c = bez(*stem, t); d = norm(bez_d(*stem, t))
        for s in (1, -1):
            nx, ny = -d[1]*s, d[0]*s
            tip = (c[0] + (nx*0.85 + d[0]*0.5)*22, c[1] + (ny*0.85 + d[1]*0.5)*22)
            mid = ((c[0]+tip[0])/2, (c[1]+tip[1])/2)
            p.append(f"M{f(c[0])} {f(c[1])} Q{f(mid[0]+d[0]*7)} {f(mid[1]+d[1]*7)} {f(tip[0])} {f(tip[1])} "
                     f"Q{f(mid[0]-d[0]*7)} {f(mid[1]-d[1]*7)} {f(c[0])} {f(c[1])}")
    return " ".join(p)

ART = {
    "frame": FRAME,
    "banana": banana_art(),
    "monstera": monstera_art(),
    "palm": palm_art(),
    "lotus": lotus_art(),
    "cup": cup_art(),
}

def svg(name, stroke="#F3F3F3", sw=1.4, frame=True, extra=""):
    d = (FRAME + " " if frame else "") + ART[name]
    return (f'<svg viewBox="0 0 300 420" fill="none" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" {extra}>'
            f'<path d="{d}" vector-effect="non-scaling-stroke"></path></svg>')

if __name__ == "__main__":
    out = sys.argv[1]
    names = ["banana", "monstera", "palm", "lotus", "cup"]
    w = 320*len(names)
    body = "".join(f'<g transform="translate({10+i*320} 10)">' + svg(n, "#1F3A2E", 1.6).replace("<svg ", '<svg width="300" height="420" ') + "</g>" for i, n in enumerate(names))
    open(out, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="440"><rect width="100%" height="100%" fill="#EDE4D6"/>{body}</svg>')

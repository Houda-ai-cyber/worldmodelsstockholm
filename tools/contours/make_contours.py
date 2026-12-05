"""Draws the home page's world-model terrain as a sea-chart style contour map (assets/contours.svg).
Same height function as tools/3d/main.js, frozen at one moment, without the island's edge falloff."""
import numpy as np, os, math
W, H, NX, NY = 1600, 900, 220, 124
xs = np.linspace(-6.2, 6.2, NX); zs = np.linspace(-3.5, 3.5, NY)
X, Z = np.meshgrid(xs, zs); t = 2.0
F = (0.42*np.sin(X*1.15+t*.35)*np.cos(Z*.95-t*.28) + 0.16*np.sin(X*2.6-t*.55+Z*1.9) + 0.07*np.cos(Z*4.1+t*.8+X*.6))
F += 0.25*np.sin(X*0.4+0.7)*np.cos(Z*0.5)
levels = np.linspace(F.min()+0.06, F.max()-0.04, 16)
sx, sy = W/(NX-1), H/(NY-1)
def interp(p1, p2, v1, v2, lv):
    k = (lv-v1)/(v2-v1) if v2 != v1 else .5
    return (p1[0]+(p2[0]-p1[0])*k, p1[1]+(p2[1]-p1[1])*k)
paths = []
for li, lv in enumerate(levels):
    segs = []
    for j in range(NY-1):
        for i in range(NX-1):
            c = [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            v = [F[j,i],F[j,i+1],F[j+1,i+1],F[j+1,i]]
            pts = []
            for a in range(4):
                b = (a+1)%4
                if (v[a] < lv) != (v[b] < lv):
                    pts.append(interp(c[a], c[b], v[a], v[b], lv))
            if len(pts) == 2: segs.append(pts)
            elif len(pts) == 4: segs += [[pts[0],pts[1]],[pts[2],pts[3]]]
    # join segments into polylines
    key = lambda p: (round(p[0],4), round(p[1],4))
    ends = {}
    for s in segs:
        for e in (0,1): ends.setdefault(key(s[e]), []).append(s)
    used = set(); lines = []
    for s in segs:
        if id(s) in used: continue
        used.add(id(s)); line = [s[0], s[1]]
        for direction in (1, 0):
            while True:
                tip = line[-1] if direction else line[0]
                nxt = [q for q in ends.get(key(tip), []) if id(q) not in used]
                if not nxt: break
                q = nxt[0]; used.add(id(q))
                other = q[1] if key(q[0]) == key(tip) else q[0]
                if direction: line.append(other)
                else: line.insert(0, other)
        lines.append(line)
    d = "".join("M" + " ".join(f"{p[0]*sx:.0f} {p[1]*sy:.0f}" for p in ln) for ln in lines if len(ln) > 3)
    major = li % 4 == 3
    paths.append(f'<path d="{d}" stroke-width="{1.3 if major else .7}" opacity="{.9 if major else .55}"/>')
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice"><g fill="none" stroke="#2a5d86" stroke-linejoin="round" stroke-linecap="round">{"".join(paths)}</g></svg>'
out = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "contours.svg")
open(out, "w").write(svg); print(len(svg))

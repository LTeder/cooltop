"""Shaded PNG renders of Part shapes, for previews (no GUI needed).

    from tools.render import page
    html = page("Title", "subtitle", [(shape, (r, g, b)), ...], views=VIEWS)
"""
import base64
import io

import numpy as np
from PIL import Image, ImageDraw

# camera direction (camera -> scene); X depth, Y thickness (lid +Y), Z up
VIEWS = {
    "Lid side, from the front": (1, -1.25, -0.75),
    "Duct side, from the back": (-1.2, 1, -0.7),
    "End view, from the front edge": (1, 0, 0),
    "From below": (0.6, -0.8, 1.1),
}
ORANGE, BLUE, GREEN, GREY = (0.88, 0.48, 0.18), (0.25, 0.52, 0.85), (0.55, 0.62, 0.55), (0.80, 0.80, 0.82)


_CACHE = {}


def _tris(shape, tol=0.6, maxe=14.0):
    key = (id(shape), tol, maxe)
    if key in _CACHE:
        return _CACHE[key][1]
    out = []
    m2 = maxe * maxe
    for f in shape.Faces:
        pts, idx = f.tessellate(tol)
        P = [(p.x, p.y, p.z) for p in pts]
        stack = [(P[i], P[j], P[k]) for i, j, k in idx]
        while stack:  # split long triangles so the depth sort behaves
            t = stack.pop()
            e = [sum((t[i][a] - t[(i + 1) % 3][a]) ** 2 for a in range(3)) for i in range(3)]
            k = e.index(max(e))
            if e[k] > m2:
                a, b, c = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
                m = tuple((a[i] + b[i]) / 2 for i in range(3))
                stack += [(a, m, c), (m, b, c)]
            else:
                out.append(t)
    arr = np.array(out).reshape(-1, 3, 3)
    _CACHE[key] = (shape, arr)  # keep shape alive so id() stays unique
    return arr


def png(items, d, W=900, H=900, ss=2):
    """items: [(shape, rgb 0..1)]; d: camera direction. Returns PNG bytes."""
    d = np.array(d, float); d /= np.linalg.norm(d)
    ref = [0, 0, 1] if abs(d[2]) < 0.95 else [0, 1, 0]
    right = np.cross(d, ref); right /= np.linalg.norm(right)
    up = np.cross(right, d)
    L = np.array([-0.4, 0.5, 0.75]); L /= np.linalg.norm(L)
    polys = []
    for shape, col in items:
        T = _tris(shape)
        if not len(T):
            continue
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        nl = np.linalg.norm(n, axis=1)
        keep = nl > 1e-9
        T, n = T[keep], n[keep] / nl[keep, None]
        n[(n @ d) > 0] *= -1
        k = 0.38 + 0.62 * np.clip(n @ L, 0, None)
        cols = (np.clip(np.outer(k, col), 0, 1) * 255).astype(int)
        depth, sx, sy = (T @ d).mean(axis=1), T @ right, -(T @ up)
        polys += [(depth[i], sx[i], sy[i], tuple(cols[i])) for i in range(len(T))]
    xs = np.concatenate([p[1] for p in polys]); ys = np.concatenate([p[2] for p in polys])
    s = min((W - 40) / (np.ptp(xs) or 1), (H - 40) / (np.ptp(ys) or 1)) * ss
    img = Image.new("RGB", (W * ss, H * ss), (40, 40, 43))
    dr = ImageDraw.Draw(img)
    x0, y0, pad = xs.min(), ys.min(), 20 * ss
    for _, x, y, c in sorted(polys, key=lambda p: -p[0]):
        dr.polygon([((a - x0) * s + pad, (b - y0) * s + pad) for a, b in zip(x, y)], fill=c, outline=c)
    buf = io.BytesIO()
    img.resize((W, H), Image.LANCZOS).save(buf, "PNG")
    return buf.getvalue()


def page(title, subtitle, items, views=VIEWS, extra_html="", **kw):
    """HTML fragment for the brainstorm companion: one card per view."""
    out = [f"<h2>{title}</h2>", f'<p class="subtitle">{subtitle}</p>', '<div class="cards">']
    for name, d in views.items():
        b64 = base64.b64encode(png(items, d, **kw)).decode()
        out.append(f'<div class="card"><div class="card-image" style="aspect-ratio:auto">'
                   f'<img src="data:image/png;base64,{b64}" style="width:100%"></div>'
                   f'<div class="card-body"><h3>{name}</h3></div></div>')
    out.append("</div>")
    out.append(extra_html)
    return "\n".join(out)


def save_png(path, items, d, **kw):
    open(path, "wb").write(png(items, d, **kw))

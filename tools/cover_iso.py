"""Cover art in the look of the rendered covers (assets/covers/*.webp): a dark, lit stage, one object on a round pedestal,
and floating glass tiles linked to it. Drawn in code so every post gets its own picture.

art(ctx, scene, v, m) returns the <svg>. ctx is covers.Ctx (title, topic, numbers, acronyms, a seeded random).
The object comes from the post's scene (tools/cover-plan.json); the tiles carry icons for the topic, or a real term from the
title (an acronym, an event ID, a number), never invented figures.
"""
import hashlib, html, math, re

W, H = 480, 240
GX, GY = 240, 168            # centre of the pedestal top
EX, EY = (.94, .34), (-.94, .34)   # ground axes (a low, dimetric camera, like the renders)
e = lambda s: html.escape(str(s), quote=True)
f1 = lambda n: f'{n:.1f}'.rstrip('0').rstrip('.')

# three moods taken from the renders (violet, electric blue, indigo); threat posts add red
PAL = {
    'ai':     dict(bg='#0B0322', glow='#8A2BFF', acc='#E2B2FF', hi='#FF6AD5', top='#FFFFFF', top2='#E7D9FF', l='#DCC8FF', l2='#9466F2',
                   r='#7A45E6', r2='#33128F', ptop='#2A0F6B', pside='#14063A', pin='#4A1FB0', ln='#C99BFF'),
    'data':   dict(bg='#0A0326', glow='#7330FF', acc='#D2B4FF', hi='#4FD8FF', top='#FFFFFF', top2='#E2DCFF', l='#D3CCFF', l2='#8C78F2',
                   r='#6A52E6', r2='#2A1890', ptop='#241370', pside='#11073E', pin='#3E25B4', ln='#BBA4FF'),
    'ad':     dict(bg='#020826', glow='#1E5EFF', acc='#8CC0FF', hi='#45E0FF', top='#FFFFFF', top2='#DDE9FF', l='#C8DAFF', l2='#6F97F2',
                   r='#3E6BE6', r2='#122C94', ptop='#0C2370', pside='#06123F', pin='#1A42B8', ln='#82B6FF'),
    'audit':  dict(bg='#020A2A', glow='#1784FF', acc='#86D4FF', hi='#5CF0FF', top='#FFFFFF', top2='#DCF1FF', l='#C2E6FF', l2='#5FA8F0',
                   r='#2F7CDE', r2='#0E3590', ptop='#0A2A6E', pside='#05153F', pin='#134DB0', ln='#7CCBFF'),
    'comp':   dict(bg='#06062A', glow='#4F3BFF', acc='#AFA6FF', hi='#5CF2D6', top='#FFFFFF', top2='#E1E0FF', l='#CFCCFF', l2='#7F78F0',
                   r='#5650E0', r2='#1E1A8C', ptop='#1C1A70', pside='#0C0B3E', pin='#3330B0', ln='#A69CFF'),
    'threat': dict(bg='#070320', glow='#3A2BE8', acc='#A9B0FF', hi='#FF4D5E', top='#FFFFFF', top2='#E0E2FF', l='#CCD0FF', l2='#7A82EE',
                   r='#4F55DA', r2='#1A1C86', ptop='#17166A', pside='#0B0A3A', pin='#2C2AA8', ln='#9EA6FF'),
}
G = {}   # the current cover's plain face tones mapped to its gradients (set in art)
col = lambda c: G.get(c, c)
HOT = '#FF5A4E'
FAMILY = {'Copilot & AI': 'ai', 'Ransomware': 'threat', 'Threats': 'threat', 'Active Directory': 'ad', 'Microsoft 365': 'ad',
          'Permissions': 'ad', 'Compliance': 'comp', 'Auditing': 'audit', 'Data Security': 'data'}

def P(x, y, z=0, gx=GX, gy=GY):
    return gx + x * EX[0] + y * EY[0], gy + x * EX[1] + y * EY[1] - z

def pts(*p):
    return ' '.join(f'{f1(a)},{f1(b)}' for a, b in p)

def poly(fill, *p, extra=''):
    return f'<polygon points="{pts(*p)}" fill="{fill}"{extra}/>'

# ------------------------------------------------------------------ solids
def box(x, y, z, w, d, h, c, gx=GX, gy=GY):
    """An upright box; c = (top, left, right) tones. Returns svg."""
    Q = lambda a, b, cc: P(a, b, cc, gx, gy)
    top = poly(col(c[0]), Q(x, y, z + h), Q(x + w, y, z + h), Q(x + w, y + d, z + h), Q(x, y + d, z + h),
               extra=' stroke="#fff" stroke-opacity=".55" stroke-width=".8" stroke-linejoin="round"')
    left = poly(col(c[1]), Q(x, y + d, z), Q(x + w, y + d, z), Q(x + w, y + d, z + h), Q(x, y + d, z + h))
    right = poly(col(c[2]), Q(x + w, y, z), Q(x + w, y + d, z), Q(x + w, y + d, z + h), Q(x + w, y, z + h))
    (ax, ay), (bx, by) = Q(x + w, y + d, z), Q(x + w, y + d, z + h)   # the lit front edge
    edge = f'<path d="M{f1(ax)} {f1(ay)}L{f1(bx)} {f1(by)}" stroke="#fff" stroke-opacity=".7" stroke-width="1"/>'
    return left + right + top + edge

def face_left(x, y, z, gx=GX, gy=GY):
    """Matrix that maps flat 2D drawing (x right, y down) onto a face that looks to the lower left, from its top-left corner."""
    ox, oy = P(x, y, z, gx, gy)
    return f'matrix({EX[0]} {EX[1]} 0 1 {f1(ox)} {f1(oy)})'

def face_right(x, y, z, gx=GX, gy=GY):
    ox, oy = P(x, y, z, gx, gy)
    return f'matrix({-EY[0]} {-EY[1]} 0 1 {f1(ox)} {f1(oy)})'

def face_top(x, y, z, gx=GX, gy=GY):
    ox, oy = P(x, y, z, gx, gy)
    return f'matrix({EX[0]} {EX[1]} {EY[0]} {EY[1]} {f1(ox)} {f1(oy)})'

def cyl(cx, cy, rx, h, c, rim=None):
    """An upright cylinder seen from the stage camera; cy is the bottom centre on screen."""
    ry = rx * .36
    s = (f'<path d="M{f1(cx - rx)} {f1(cy - h)} V{f1(cy)} A{f1(rx)} {f1(ry)} 0 0 0 {f1(cx + rx)} {f1(cy)} V{f1(cy - h)} Z" fill="{col(c[1])}"/>'
         f'<path d="M{f1(cx)} {f1(cy - h + ry)} A{f1(rx)} {f1(ry)} 0 0 0 {f1(cx + rx)} {f1(cy - h)} V{f1(cy)} A{f1(rx)} {f1(ry)} 0 0 1 {f1(cx)} {f1(cy + ry)} Z" fill="{col(c[2])}"/>'
         f'<ellipse cx="{f1(cx)}" cy="{f1(cy - h)}" rx="{f1(rx)}" ry="{f1(ry)}" fill="{col(c[0])}" stroke="#fff" stroke-opacity=".6" stroke-width=".8"/>')
    if rim: s += f'<ellipse cx="{f1(cx)}" cy="{f1(cy - h)}" rx="{f1(rx)}" ry="{f1(ry)}" fill="none" stroke="{rim}" stroke-width="1.2"/>'
    return s

def extrude(shape, depth, side, front, rim=None, step=1.2):
    """A flat shape (svg markup without fill) facing the viewer, pushed back to the upper right."""
    n = max(2, int(depth / step)); s = ''
    for k in range(n, 0, -1):
        dx, dy = k * step * .72, -k * step * .5
        s += f'<g transform="translate({f1(dx)} {f1(dy)})" fill="{side}" stroke="{side}" stroke-width="{step + .6:.1f}">{shape}</g>'
    stroke = f' stroke="{rim}" stroke-width="1.2"' if rim else ''
    return s + f'<g fill="{col(front)}"{stroke}>{shape}</g>'

# ------------------------------------------------------------------ icons for tiles (24 x 24, stroke drawn)
ICON = {
    'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/>',
    'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6"/><path d="M15.5 4.8a3.4 3.4 0 0 1 0 6.4M18 14.4c2.2.8 3.5 2.8 3.5 5.6"/>',
    'admin': '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/><path d="M12 14l1.4 2.6-1.4 3.4-1.4-3.4z"/>',
    'laptop': '<rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 19h20"/>',
    'server': '<rect x="4" y="3.5" width="16" height="7" rx="1.5"/><rect x="4" y="13.5" width="16" height="7" rx="1.5"/><path d="M8 7h.01M8 17h.01"/>',
    'hierarchy': '<rect x="9" y="2.5" width="6" height="5" rx="1"/><rect x="2.5" y="16.5" width="6" height="5" rx="1"/><rect x="15.5" y="16.5" width="6" height="5" rx="1"/><path d="M12 7.5v4.5M5.5 16.5V12h13v4.5"/>',
    'cloud': '<path d="M7 18.5h10.5a4 4 0 0 0 .6-7.95A6 6 0 0 0 6.6 9.1 4.7 4.7 0 0 0 7 18.5z"/>',
    'mail': '<rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="M3.5 7l8.5 6 8.5-6"/>',
    'ai': '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M18.5 15.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z"/>',
    'file': '<path d="M6 2.5h8l4.5 4.5v14.5H6z"/><path d="M14 2.5V7h4.5M9 12h6M9 15.5h6"/>',
    'database': '<ellipse cx="12" cy="5.5" rx="7.5" ry="3"/><path d="M4.5 5.5v13c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3v-13M4.5 12c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3"/>',
    'report': '<rect x="4" y="2.5" width="16" height="19" rx="2"/><path d="M8 16v-3M12 16V9M16 16v-5"/>',
    'checklist': '<rect x="4" y="2.5" width="16" height="19" rx="2"/><path d="M7.5 8l1.5 1.5 2.5-3M7.5 15l1.5 1.5 2.5-3M14 8.5h3M14 15.5h3"/>',
    'key': '<circle cx="8" cy="12" r="4.5"/><path d="M12.5 12H21M18 12v3.5M21 12v2.5"/>',
    'folder': '<path d="M2.5 6.5a2 2 0 0 1 2-2h4.5l2 2.5h8.5a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-15a2 2 0 0 1-2-2z"/>',
    'lock': '<rect x="4.5" y="10.5" width="15" height="11" rx="2"/><path d="M8 10.5V7a4 4 0 0 1 8 0v3.5M12 15v2.5"/>',
    'alert': '<path d="M12 3.5l9.5 17h-19z"/><path d="M12 10v4.5M12 17.5h.01"/>',
    'shield': '<path d="M12 2.5l8 3v6c0 5-3.4 8.6-8 10-4.6-1.4-8-5-8-10v-6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    'eye': '<path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    'chart': '<path d="M3 20.5h18M6 17l4.5-5 3.5 3L20 7.5"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    'search': '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9s-1.2 6.4-3.8 9c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3z"/>',
    'gear': '<circle cx="12" cy="12" r="3.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>',
    'check': '<circle cx="12" cy="12" r="9"/><path d="M7.5 12.5l3 3 6-6.5"/>',
    'bolt': '<path d="M13 2.5L4.5 13.5H11l-1 8 8.5-11H12z"/>',
}

# ------------------------------------------------------------------ stage
def stage(p, fid, v, rnd):
    s = f'<rect x="-60" width="{W + 120}" height="{H}" fill="{p["bg"]}"/>'
    # a floor grid that fades out, light behind the object, then a vignette
    g = ''
    for k in range(-6, 7):
        a, b = P(k * 30, -220), P(k * 30, 220)
        c, d = P(-220, k * 30), P(220, k * 30)
        g += f'M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}M{f1(c[0])} {f1(c[1])}L{f1(d[0])} {f1(d[1])}'
    s += f'<path d="{g}" stroke="{p["ln"]}" stroke-opacity=".22" stroke-width="1" mask="url(#{fid}m)"/>'
    s += f'<ellipse cx="{GX}" cy="{GY - 50}" rx="170" ry="105" fill="{p["glow"]}" opacity=".75" filter="url(#{fid}b)"/>'
    s += f'<ellipse cx="{GX + 90}" cy="{GY - 110}" rx="70" ry="50" fill="{p["hi"]}" opacity=".22" filter="url(#{fid}b)"/>'
    s += f'<ellipse cx="{GX}" cy="{GY + 8}" rx="150" ry="40" fill="{p["glow"]}" opacity=".9" filter="url(#{fid}s)"/>'
    s += f'<rect x="-60" width="{W + 120}" height="{H}" fill="url(#{fid}v)"/>'
    for _ in range(16):   # specks of light
        x, y, r = rnd.uniform(-40, W + 40), rnd.uniform(6, GY - 20), rnd.choice((.7, .9, 1.2, 1.6))
        s += f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{r}" fill="{rnd.choice((p["acc"], "#fff", p["hi"]))}" opacity="{rnd.choice((.35, .55, .8))}"/>'
    return s

def pedestal(p, v, fid, rx=108):
    ry = rx * .36; s = ''
    if v != 1:   # a wider, lower step under the pedestal
        R, Ry = rx * 1.24, rx * 1.24 * .36
        s += (f'<path d="M{f1(GX - R)} {f1(GY + 14)} v9 A{f1(R)} {f1(Ry)} 0 0 0 {f1(GX + R)} {f1(GY + 23)} v-9 Z" fill="url(#{fid}ps)"/>'
              f'<ellipse cx="{GX}" cy="{GY + 14}" rx="{f1(R)}" ry="{f1(Ry)}" fill="{p["pside"]}"/>'
              f'<ellipse cx="{GX}" cy="{GY + 14}" rx="{f1(R)}" ry="{f1(Ry)}" fill="none" stroke="{p["acc"]}" stroke-width="1" opacity=".45"/>')
    s += (f'<path d="M{f1(GX - rx)} {GY} v15 A{f1(rx)} {f1(ry)} 0 0 0 {f1(GX + rx)} {GY + 15} v-15 Z" fill="url(#{fid}ps)"/>'
          f'<ellipse cx="{GX}" cy="{GY}" rx="{f1(rx)}" ry="{f1(ry)}" fill="url(#{fid}pt)"/>'
          f'<ellipse cx="{GX}" cy="{GY}" rx="{f1(rx * .7)}" ry="{f1(ry * .7)}" fill="none" stroke="{p["acc"]}" stroke-width="1" opacity=".5"/>'
          # a neon rim: a soft glow under a bright line
          f'<ellipse cx="{GX}" cy="{GY}" rx="{f1(rx)}" ry="{f1(ry)}" fill="none" stroke="{p["acc"]}" stroke-width="5" opacity=".8" filter="url(#{fid}g)"/>'
          f'<ellipse cx="{GX}" cy="{GY}" rx="{f1(rx)}" ry="{f1(ry)}" fill="none" stroke="#fff" stroke-width="1.6"/>'
          f'<path d="M{f1(GX - rx)} {GY + 15} A{f1(rx)} {f1(ry)} 0 0 0 {f1(GX + rx)} {GY + 15}" fill="none" stroke="{p["acc"]}" stroke-width="1.2" opacity=".55"/>')
    return s

def shadow(rx=48, dy=0):
    return f'<ellipse cx="{GX}" cy="{GY + dy}" rx="{rx}" ry="{f1(rx * .34)}" fill="#000" opacity=".35"/>'

def tile(x, y, p, icon=None, text=None, hot=False, size=40):
    c = HOT if hot else p['acc']
    s = (f'<g transform="translate({f1(x)} {f1(y)})">'
         f'<rect x="-2" y="-2" width="{size + 4}" height="{size + 4}" rx="13" fill="{c}" opacity=".45" filter="url(#{TILE_GLOW[0]})"/>'
         f'<rect width="{size}" height="{size}" rx="11" fill="url(#{TILE_GLOW[0][:-1]}{"h" if hot else "q"})" stroke="{c}" stroke-width="1.3"/>'
         f'<path d="M11 1.2H{size - 11}" stroke="#fff" stroke-opacity=".8" stroke-width="1.2" stroke-linecap="round"/>')
    if text:
        fs = 15 if len(text) <= 3 else 12 if len(text) <= 4 else 10
        s += (f'<text x="{size / 2}" y="{size / 2 + fs * .36:.1f}" text-anchor="middle" font-family="Archivo, Plus Jakarta Sans, sans-serif" '
              f'font-weight="800" font-size="{fs}" fill="#fff" letter-spacing=".02em">{e(text)}</text>')
    else:
        k = (size - 16) / 24
        s += (f'<g transform="translate(8 8) scale({k:.3f})" fill="none" stroke="#fff" stroke-width="{1.7 / k:.2f}" stroke-linecap="round" '
              f'stroke-linejoin="round">{ICON.get(icon, ICON["file"])}</g>')
    return s + '</g>'

def link(p, a, b, hot=False):
    """A thin elbow line from a tile to the object, with a node at each end."""
    c = HOT if hot else p['ln']
    (x1, y1), (x2, y2) = a, b
    mx = x2
    return (f'<path d="M{f1(x1)} {f1(y1)}H{f1(mx)}V{f1(y2)}" fill="none" stroke="{c}" stroke-opacity=".85" stroke-width="1.3"/>'
            f'<circle cx="{f1(x1)}" cy="{f1(y1)}" r="2.8" fill="#fff" stroke="{c}" stroke-width="1.4"/><circle cx="{f1(mx)}" cy="{f1(y2)}" r="3.2" fill="{p["bg"]}" stroke="{c}" stroke-width="1.4"/>')

# ------------------------------------------------------------------ objects (sit on the pedestal top at GX, GY)
TILE_GLOW = ['cg']
def tones(p): return (p['top'], p['l'], p['r'])

def o_cube(p, c, ctx):
    s = shadow(54) + box(-30, -30, 10, 60, 60, 60, tones(p))
    s += f'<g transform="{face_left(-30, 30, 70)}"><rect x="10" y="10" width="40" height="40" rx="6" fill="none" stroke="{p["r"]}" stroke-width="1.5" opacity=".7"/></g>'
    return s

def o_rack(p, c, ctx):
    s = shadow(62)
    for i in range(3):
        z = 4 + i * 26
        s += box(-38, -26, z, 76, 52, 22, tones(p))
        s += (f'<g transform="{face_left(-38, 26, z + 22)}">'
              f'<rect x="6" y="7" width="40" height="3" rx="1.5" fill="{p["r"]}"/><rect x="6" y="12.5" width="28" height="3" rx="1.5" fill="{p["r"]}" opacity=".6"/>'
              f'<circle cx="62" cy="11" r="2.6" fill="{HOT if (ctx.family == "threat" and i == 1) else "#34C38F"}"/><circle cx="69" cy="11" r="2.6" fill="{p["r"]}"/></g>')
    return s

def o_db(p, c, ctx):
    s = shadow(56)
    for i in range(3):
        s += cyl(GX, GY - 2 - i * 30, 50, 24, tones(p), rim=p['acc'] if i == 2 else None)
    return s

def o_doc(p, c, ctx):
    s = shadow(58)
    for k, (dx, op) in enumerate(((-26, .55), (0, 1))):
        x = -6 + dx * .2; y = -40 + dx
        s += box(x, y, 6, 6, 70, 92, (p['top'], p['r'], p['top'] if op == 1 else p['l']))
        if op == 1:
            s += (f'<g transform="{face_right(x + 6, y + 70, 98)}">'
                  f'<rect x="10" y="12" width="32" height="7" rx="3" fill="{p["acc"]}"/>'
                  + ''.join(f'<rect x="10" y="{28 + j * 10}" width="{50 - (j % 3) * 9}" height="3.5" rx="1.7" fill="{p["r"]}" opacity=".7"/>' for j in range(5))
                  + f'<rect x="10" y="80" width="22" height="5" rx="2.5" fill="{p["r"]}" opacity=".45"/></g>')
    return s

def o_folders(p, c, ctx):
    s = shadow(64)
    for k in range(3):
        y = -44 + k * 26; x = -4
        hot = ctx.family == 'threat' and k == 1
        top, sd = (p['top'], p['r'])
        s += box(x, y, 6, 5, 58, 62, (top, sd, '#FFD27A' if False else top))
        s += (f'<g transform="{face_right(x + 5, y + 58, 68)}"><path d="M0 0h20l5 6h33v56H0z" fill="{HOT if hot else p["l"]}" opacity="{.9 if hot else .55}"/>'
              f'<rect x="8" y="18" width="30" height="3.5" rx="1.7" fill="#fff" opacity=".8"/></g>')
    return s

def o_bars(p, c, ctx, rising=False):
    s = shadow(72); n = 5
    hs = [26 + i * 16 for i in range(n)] if rising else [ctx.rnd.randint(22, 86) for _ in range(n)]
    hi = hs.index(max(hs))
    for i in range(n):
        x = -60 + i * 26
        col = (p['acc'], p['l'], p['r']) if i == hi else tones(p)
        s += box(x, -12, 4, 16, 16, hs[i], col)
    # a trend line above the bars
    tl = [P(-52 + i * 26, -4, 4 + hs[i] + 14) for i in range(n)]
    s += f'<polyline points="{pts(*tl)}" fill="none" stroke="{p["acc"]}" stroke-width="2" stroke-linejoin="round"/>'
    s += ''.join(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="3" fill="{p["bg"]}" stroke="{p["acc"]}" stroke-width="1.6"/>' for x, y in tl)
    return s

def o_grid(p, c, ctx, hexes=False):
    s = shadow(76); hot = HOT if ctx.family == 'threat' else p['acc']
    cells = [(i, j) for i in range(4) for j in range(4)]
    picks = set(ctx.rnd.sample(range(16), 2))
    for n, (i, j) in enumerate(sorted(cells, key=lambda q: q[0] + q[1])):
        k = i * 4 + j
        h = 10 + ctx.rnd.randint(0, 3) * 9 + (30 if k in picks else 0)
        col = (hot, p['l'], p['r']) if k in picks else tones(p)
        s += box(-58 + i * 30, -58 + j * 30, 4, 22, 22, h, col)
    return s

def o_network(p, c, ctx, n=4):
    s = shadow(40)
    spots = [(-70, -10), (10, -70), (64, 10), (-6, 66), (-60, 54)][:n]
    hot_i = ctx.rnd.randrange(n) if ctx.family == 'threat' else -1
    for i, (x, y) in enumerate(spots):
        a, b = P(0, 0, 2), P(x, y, 2)
        s += f'<path d="M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}" stroke="{HOT if i == hot_i else p["acc"]}" stroke-width="1.6" stroke-dasharray="4 4"/>'
    order = sorted(range(n), key=lambda i: spots[i][0] + spots[i][1])
    big = box(-24, -24, 4, 48, 48, 48, tones(p))
    drawn = False
    for i in order:
        x, y = spots[i]
        if not drawn and x + y > 0: s += big; drawn = True
        col = (HOT, '#D9463C', '#A9332B') if i == hot_i else (p['l'], p['r'], p['pin'])
        s += box(x - 11, y - 11, 4, 22, 22, 22, col)
    if not drawn: s += big
    s += f'<g transform="{face_left(-24, 24, 52)}"><circle cx="24" cy="24" r="10" fill="none" stroke="{p["r"]}" stroke-width="2"/><circle cx="24" cy="24" r="3.5" fill="{p["r"]}"/></g>'
    return s

def o_terminal(p, c, ctx):
    s = shadow(70) + box(-10, -18, 4, 20, 36, 8, tones(p)) + box(-3, -4, 12, 6, 8, 20, tones(p))
    s += box(-8, -58, 32, 6, 116, 74, (p['top'], p['r'], '#0B1030'))
    label = ctx.term_title() if hasattr(ctx, 'term_title') else 'security.log'
    s += (f'<g transform="{face_right(-2, 58, 106)}">'
          f'<text x="8" y="14" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="8" fill="{p["acc"]}">{e(label)}</text>'
          + ''.join(f'<rect x="8" y="{22 + j * 9}" width="{30 + (j * 23) % 60}" height="3.5" rx="1.7" fill="{HOT if (ctx.family == "threat" and j == 3) else p["l"]}" opacity="{.9 if j == 3 else .55}"/>' for j in range(5))
          + f'<rect x="8" y="66" width="7" height="3" fill="{p["acc"]}"/></g>')
    return s

def o_lock(p, c, ctx):
    shape = ('<path d="M-22 -8 a22 22 0 0 1 44 0 v14 h-10 v-14 a12 12 0 0 0 -24 0 v14 h-10z"/>'
             '<rect x="-36" y="4" width="72" height="58" rx="10"/>')
    s = shadow(50) + f'<g transform="translate({GX} {GY - 82})">' + extrude(shape, 14, p['r'], p['top'], p['acc'])
    s += f'<circle cx="0" cy="27" r="7" fill="{HOT if ctx.family == "threat" else p["r"]}"/><rect x="-2.5" y="30" width="5" height="16" rx="2.5" fill="{HOT if ctx.family == "threat" else p["r"]}"/></g>'
    return s

def o_shield(p, c, ctx):
    shape = '<path d="M0 -48 L40 -34 V-2 C40 26 22 44 0 54 C-22 44 -40 26 -40 -2 V-34 Z"/>'
    s = shadow(46) + f'<g transform="translate({GX} {GY - 64})">' + extrude(shape, 14, p['r'], p['top'], p['acc'])
    s += f'<path d="M-15 2 l11 11 l21 -23" fill="none" stroke="{p["r"]}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g>'
    return s

def o_cloud(p, c, ctx):
    shape = '<path d="M-44 24 H40 A26 26 0 0 0 36 -27 A36 36 0 0 0 -30 -16 A22 22 0 0 0 -44 24 Z"/>'
    s = shadow(56) + f'<g transform="translate({GX - 4} {GY - 62})">' + extrude(shape, 16, p['r'], p['top'], p['acc'])
    s += f'<path d="M-14 4 l10 -10 l10 10 M-4 -6 v24" fill="none" stroke="{p["r"]}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>'
    return s

def o_globe(p, c, ctx):
    cx, cy, r = GX, GY - 62, 50
    s = shadow(52) + box(-16, -16, 2, 32, 32, 8, tones(p))
    s += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{p["l"]}"/>'
          f'<path d="M{cx - r} {cy} A{r} {r} 0 0 0 {cx + r} {cy} A{r} {r * .5} 0 0 1 {cx - r} {cy}" fill="{p["r"]}" opacity=".55"/>'
          f'<g fill="none" stroke="{p["r"]}" stroke-width="1.6">'
          f'<ellipse cx="{cx}" cy="{cy}" rx="{r * .45}" ry="{r}"/><ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r * .32}"/><path d="M{cx} {cy - r}V{cy + r}"/></g>'
          f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{p["acc"]}" stroke-width="1.6"/>'
          f'<ellipse cx="{cx}" cy="{cy}" rx="{r + 24}" ry="16" fill="none" stroke="{p["acc"]}" stroke-width="1.3" opacity=".8" transform="rotate(-14 {cx} {cy})"/>'
          f'<circle cx="{cx + r + 18}" cy="{cy - 22}" r="4.5" fill="{HOT if ctx.family == "threat" else p["acc"]}"/>')
    return s

def o_magnify(p, c, ctx):
    shape = ('<path d="M0 -40 a40 40 0 1 1 -0.1 0 z M0 -27 a27 27 0 1 0 0.1 0 z" fill-rule="evenodd"/>'
             '<rect x="22" y="22" width="16" height="44" rx="8" transform="rotate(-45 30 44)"/>')
    s = shadow(48) + f'<g transform="translate({GX - 8} {GY - 80})">' + extrude(shape, 12, p['r'], p['top'], p['acc'])
    s += f'<circle cx="0" cy="0" r="26" fill="{p["acc"]}" opacity=".22"/>'
    s += f'<path d="M-12 4 l7 -9 l7 6 l10 -12" fill="none" stroke="{HOT if ctx.family == "threat" else "#fff"}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>'
    return s

def o_target(p, c, ctx, dish=False):
    cx, cy = GX, GY - 70
    s = shadow(44) + box(-10, -10, 2, 20, 20, 10, tones(p))
    rings = ''.join(f'<circle cx="0" cy="0" r="{r}"/>' for r in (52,))
    s += f'<g transform="translate({cx} {cy})">' + extrude(rings, 10, p['r'], p['top'], p['acc'])
    s += ''.join(f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{p["r"]}" stroke-width="1.8"/>' for r in (40, 27, 14))
    if dish:
        s += f'<path d="M0 0 L0 -50 A50 50 0 0 1 43 -25 Z" fill="{p["acc"]}" opacity=".45"/><path d="M0 0 L0 -50" stroke="{p["acc"]}" stroke-width="2"/>'
        s += f'<circle cx="24" cy="-30" r="4" fill="{HOT if ctx.family == "threat" else p["r"]}"/><circle cx="-26" cy="14" r="3" fill="{p["r"]}"/>'
    else:
        s += f'<circle cx="0" cy="0" r="6" fill="{HOT if ctx.family == "threat" else p["acc"]}"/>'
    return s + '</g>'

def o_eye(p, c, ctx):
    shape = '<path d="M-58 0 C-34 -36 34 -36 58 0 C34 36 -34 36 -58 0 Z"/>'
    s = shadow(54) + f'<g transform="translate({GX} {GY - 60})">' + extrude(shape, 12, p['r'], p['top'], p['acc'])
    s += (f'<circle cx="0" cy="0" r="22" fill="{p["acc"]}"/><circle cx="0" cy="0" r="10" fill="{p["bg"]}"/>'
          f'<circle cx="6" cy="-6" r="4" fill="#fff"/></g>')
    return s

def o_key(p, c, ctx):
    shape = ('<path d="M-30 -26 a26 26 0 1 1 -0.1 0 z M-30 -12 a12 12 0 1 0 0.1 0 z" fill-rule="evenodd"/>'
             '<path d="M-6 -7 H58 V8 H50 V22 H38 V8 H28 V18 H16 V8 H-6 Z"/>')
    s = shadow(56) + f'<g transform="translate({GX - 2} {GY - 58})">' + extrude(shape, 10, p['r'], p['top'], p['acc'])
    return s + '</g>'

def o_card(p, c, ctx):
    shape = '<rect x="-56" y="-36" width="112" height="72" rx="10"/>'
    s = shadow(58) + f'<g transform="translate({GX} {GY - 54}) rotate(-6)">' + extrude(shape, 8, p['r'], p['top'], p['acc'])
    s += (f'<rect x="-56" y="-36" width="112" height="16" rx="8" fill="{p["acc"]}" opacity=".9"/>'
          f'<circle cx="-28" cy="6" r="13" fill="{p["l"]}"/><circle cx="-28" cy="2" r="5" fill="{p["r"]}"/><path d="M-37 15 a9 7 0 0 1 18 0" fill="{p["r"]}"/>'
          f'<rect x="-6" y="-4" width="44" height="4" rx="2" fill="{p["r"]}"/><rect x="-6" y="6" width="32" height="4" rx="2" fill="{p["r"]}" opacity=".6"/>'
          f'<rect x="-6" y="16" width="38" height="4" rx="2" fill="{p["r"]}" opacity=".6"/></g>')
    return s

def o_ticket(p, c, ctx):
    shape = '<path d="M-60 -30 H60 V-10 a10 10 0 0 0 0 20 V30 H-60 V10 a10 10 0 0 0 0 -20 Z"/>'
    s = shadow(58) + f'<g transform="translate({GX} {GY - 54}) rotate(-8)">' + extrude(shape, 8, p['r'], p['top'], p['acc'])
    s += (f'<path d="M22 -26 V26" stroke="{p["r"]}" stroke-width="1.6" stroke-dasharray="4 4"/>'
          f'<rect x="-46" y="-14" width="52" height="5" rx="2.5" fill="{p["r"]}"/><rect x="-46" y="-2" width="38" height="5" rx="2.5" fill="{p["r"]}" opacity=".6"/>'
          f'<rect x="-46" y="10" width="44" height="5" rx="2.5" fill="{p["r"]}" opacity=".6"/><circle cx="41" cy="0" r="8" fill="{p["acc"]}"/></g>')
    return s

def o_mail(p, c, ctx, hook=False):
    shape = '<rect x="-54" y="-34" width="108" height="70" rx="8"/>'
    s = shadow(56) + f'<g transform="translate({GX} {GY - 54})">' + extrude(shape, 10, p['r'], p['top'], p['acc'])
    s += f'<path d="M-50 -28 L0 8 L50 -28" fill="none" stroke="{p["r"]}" stroke-width="3" stroke-linejoin="round"/>'
    if hook:
        s += (f'<path d="M10 -96 V-50 a10 10 0 0 1 -20 0" fill="none" stroke="{HOT}" stroke-width="3.2" stroke-linecap="round"/>'
              f'<path d="M-10 -50 l-5 -7" stroke="{HOT}" stroke-width="3.2" stroke-linecap="round"/>')
    return s + '</g>'

def o_gears(p, c, ctx):
    def gear(r, n):
        d = ''
        for i in range(n * 2):
            a0 = i * math.pi / n; a1 = (i + 1) * math.pi / n
            rr = r if i % 2 == 0 else r * .8
            d += ('M' if i == 0 else 'L') + f'{f1(rr * math.cos(a0))} {f1(rr * math.sin(a0))} L{f1(rr * math.cos(a1))} {f1(rr * math.sin(a1))} '
        return f'<path d="{d}Z M{f1(r * .3)} 0 a{f1(r * .3)} {f1(r * .3)} 0 1 0 0.1 0z" fill-rule="evenodd"/>'
    s = shadow(60)
    s += f'<g transform="translate({GX - 22} {GY - 60})">' + extrude(gear(42, 10), 10, p['r'], p['top'], p['acc']) + '</g>'
    s += f'<g transform="translate({GX + 40} {GY - 30})">' + extrude(gear(26, 8), 8, p['r'], p['l'], p['acc']) + '</g>'
    return s

def o_scale(p, c, ctx):
    a, b = (ctx.pair if getattr(ctx, 'pair', None) else ('', ''))
    s = shadow(60) + box(-14, -14, 2, 28, 28, 8, tones(p))
    s += f'<rect x="{GX - 3}" y="{GY - 104}" width="6" height="96" fill="{p["l"]}"/><rect x="{GX - 74}" y="{GY - 104}" width="148" height="6" rx="3" fill="{p["top"]}"/>'
    for sx, sy in ((GX - 60, GY - 54), (GX + 60, GY - 66)):
        s += f'<path d="M{sx} {GY - 98} L{sx - 22} {sy} M{sx} {GY - 98} L{sx + 22} {sy}" stroke="{p["acc"]}" stroke-width="1.3"/>'
        s += f'<path d="M{sx - 28} {sy} h56 a28 12 0 0 1 -56 0z" fill="{p["l"]}" stroke="{p["acc"]}" stroke-width="1.2"/>'
    return s

def o_numeral(p, c, ctx):
    n = ctx.listnum or (ctx.nums[0] if ctx.nums else None)
    if not n: return o_cube(p, c, ctx)
    fs = 130 if len(n) == 1 else 112
    shape = f'<text x="0" y="0" text-anchor="middle" font-family="Archivo, Plus Jakarta Sans, sans-serif" font-weight="900" font-size="{fs}">{e(n)}</text>'
    return shadow(60) + f'<g transform="translate({GX} {GY - 8})">' + extrude(shape, 16, p['r'], p['top'], p['acc']) + '</g>'

def o_compare(p, c, ctx):
    s = shadow(80)
    s += box(-78, -20, 4, 44, 44, 58, tones(p))
    s += box(30, -20, 4, 44, 44, 74, (p['acc'], p['l'], p['r']))
    a, b = P(-6, 0, 40), P(30, 0, 40)
    s += f'<path d="M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}" stroke="{p["acc"]}" stroke-width="1.6" stroke-dasharray="4 4"/>'
    return s

def o_burst(p, c, ctx, mode='out'):
    """spread: copies fly out from the centre; ddos: many blocks converge on it; exfil: one file leaves along a trail."""
    s = shadow(46) + box(-24, -24, 4, 48, 48, 48, tones(p))
    s += f'<g transform="{face_left(-24, 24, 52)}"><path d="M14 30 l10 -16 l10 16z" fill="{HOT if ctx.family == "threat" else p["r"]}"/></g>'
    if mode == 'exfil':
        x0, y0 = P(10, -10, 64)
        s += f'<path d="M{f1(x0)} {f1(y0)} C{f1(x0 + 30)} {f1(y0 - 30)} {f1(x0 + 70)} {f1(y0 - 20)} {f1(x0 + 96)} {f1(y0 - 34)}" fill="none" stroke="{HOT}" stroke-width="1.6" stroke-dasharray="5 5"/>'
        s += f'<g transform="translate({f1(x0 + 96)} {f1(y0 - 62)}) rotate(10)">' + extrude('<path d="M0 0h22l10 10v34H0z"/>', 6, p['r'], p['top'], HOT) + '</g>'
        return s
    rnd = ctx.rnd; n = 7 if mode == 'out' else 9
    for i in range(n):
        ang = -math.pi * (.08 + .84 * i / (n - 1)); dist = rnd.randint(92, 130)
        x, y = GX + math.cos(ang) * dist * 1.25, GY - 60 + math.sin(ang) * dist * .55
        hot = (i % 3 == 1) and ctx.family == 'threat'
        col = HOT if hot else p['acc']
        cx0, cy0 = GX, GY - 60
        s += f'<path d="M{f1(cx0)} {f1(cy0)}L{f1(x)} {f1(y)}" stroke="{col}" stroke-opacity=".55" stroke-width="1.2" stroke-dasharray="3 4"/>'
        sz = rnd.choice((10, 12, 14))
        s += f'<rect x="{f1(x - sz / 2)}" y="{f1(y - sz / 2)}" width="{sz}" height="{sz}" rx="3" fill="{col}" fill-opacity=".25" stroke="{col}" stroke-width="1.2"/>'
    return s

def o_chain(p, c, ctx):
    link_ = lambda: '<path d="M-30 -14 h40 a14 14 0 0 1 0 28 h-40 a14 14 0 0 1 0 -28z M-28 -5 h36 a5 5 0 0 1 0 10 h-36 a5 5 0 0 1 0 -10z" fill-rule="evenodd"/>'
    s = shadow(70)
    for i, (dx, dy, rot) in enumerate(((-58, -40, -18), (0, -62, -18), (58, -84, -18))):
        hot = i == 1 and ctx.family == 'threat'
        s += f'<g transform="translate({GX + dx} {GY + dy}) rotate({rot})">' + extrude(link_(), 8, '#A9332B' if hot else p['r'], HOT if hot else p['top'], p['acc']) + '</g>'
    return s

def o_ai(p, c, ctx):
    s = shadow(54) + box(-32, -32, 14, 64, 64, 64, tones(p))
    s += (f'<g transform="{face_left(-32, 32, 78)}"><path d="M32 12l5 13 13 5-13 5-5 13-5-13-13-5 13-5z" fill="{p["acc"]}"/></g>'
          f'<g transform="{face_right(32, 32, 78)}"><rect x="14" y="14" width="36" height="36" rx="8" fill="none" stroke="{p["l"]}" stroke-width="2"/></g>')
    return s

OBJECTS = {
    'cloud': o_cloud, 'rack': o_rack, 'spark': o_bars, 'doc': o_doc, 'scope': lambda p, c, x: o_target(p, c, x, dish=True),
    'db': o_db, 'timeline': lambda p, c, x: o_bars(p, c, x, rising=True), 'flow': o_network, 'folders': o_folders,
    'hub': lambda p, c, x: o_network(p, c, x, 5), 'magnify': o_magnify, 'globe': o_globe, 'eye': o_eye, 'matrix': o_grid,
    'terminal': o_terminal, 'scale': o_scale, 'target': o_target, 'forest': lambda p, c, x: o_network(p, c, x, 5),
    'spread': o_burst, 'lock': o_lock, 'org': o_network, 'pulse': o_bars, 'numeral': o_numeral,
    'exfil': lambda p, c, x: o_burst(p, c, x, 'exfil'), 'idcard': o_card, 'hive': o_grid, 'gears': o_gears, 'chain': o_chain,
    'phish': lambda p, c, x: o_mail(p, c, x, hook=True), 'compare': o_compare, 'ticket': o_ticket, 'keys': o_key,
    'ddos': lambda p, c, x: o_burst(p, c, x, 'in'),
}
# a few subjects read better as their own object, whatever scene the plan gave them
PHISH = lambda p, c, x: o_mail(p, c, x, hook=True)
SUBJECT = [(r'shadow ai|\bai\b|copilot|artificial intelligence|chatgpt|llm', [o_ai, o_ai, None]), (r'password|credential', [o_key, o_card, None]),
           (r'ransom|encrypt', [o_lock, o_shield, None]), (r'phish', [PHISH, PHISH, None]), (r'\bemail|mailbox|exchange', [o_mail, None]),
           (r'compliance|hipaa|gdpr|pci|cjis|sox\b|nist|iso 27001|ccpa', [o_shield, None, None])]

TILES = {  # icons for the two tiles beside the object, by topic
    'Active Directory': ('users', 'hierarchy'), 'Microsoft 365': ('cloud', 'mail'), 'Copilot & AI': ('ai', 'file'),
    'Compliance': ('checklist', 'report'), 'Permissions': ('key', 'folder'), 'Auditing': ('report', 'clock'),
    'Data Security': ('folder', 'database'), 'Ransomware': ('lock', 'alert'), 'Threats': ('alert', 'shield'),
}

def term(ctx):
    """A short real term from the title for one tile: an event ID, the list number, or an acronym."""
    ids = re.findall(r'\b(4[0-9]{3}|5[0-9]{3}|1[0-9]{3})\b', ctx.title)
    if ids: return ids[0]
    acr = [a for a in ctx.acr if 2 <= len(a) <= 5 and a not in ('AD', 'AI', 'IT', 'VS')]
    return acr[0] if acr else None

def art(ctx, scene, v=0, m=0):
    fam = FAMILY.get(ctx.topic, 'data'); ctx.family = fam
    p = PAL[fam]
    fid = 'c' + hashlib.md5((ctx.key + scene).encode()).hexdigest()[:6]
    fn = OBJECTS.get(scene, o_cube)
    h = int(fid[1:], 16)
    for rx, fs in SUBJECT:
        if re.search(rx, ctx.title, re.I) and scene not in ('numeral', 'compare'):
            fn = fs[h % len(fs)] or fn; break
    G.clear(); G.update({p['top']: f'url(#{fid}t)', p['l']: f'url(#{fid}l)', p['r']: f'url(#{fid}r)'})
    TILE_GLOW[0] = f'{fid}g'
    obj = fn(p, None, ctx)
    lin = lambda i, a, b, x2=0, y2=1: (f'<linearGradient id="{fid}{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{a}"/>'
                                     f'<stop offset="1" stop-color="{b}"/></linearGradient>')
    s = ('<defs>'
         + ''.join(f'<filter id="{fid}{k}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{d}"/></filter>'
                   for k, d in (('b', 34), ('s', 14), ('g', 4)))
         + lin('t', p['top'], p['top2'], 1, 1) + lin('l', p['l'], p['l2']) + lin('r', p['r'], p['r2'])
         + lin('ps', p['pside'], p['bg']) + lin('beam', p['acc'], p['bg'])
         + f'<linearGradient id="{fid}q" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".3"/><stop offset="1" stop-color="{p["acc"]}" stop-opacity=".08"/></linearGradient>'
         + f'<linearGradient id="{fid}h" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{HOT}" stop-opacity=".45"/><stop offset="1" stop-color="{HOT}" stop-opacity=".1"/></linearGradient>'
         + f'<radialGradient id="{fid}pt" cx=".5" cy=".42" r=".6"><stop offset="0" stop-color="{p["pin"]}"/><stop offset="1" stop-color="{p["ptop"]}"/></radialGradient>'
         + f'<radialGradient id="{fid}v" cx=".5" cy=".55" r=".75"><stop offset=".45" stop-color="{p["bg"]}" stop-opacity="0"/><stop offset="1" stop-color="{p["bg"]}" stop-opacity=".9"/></radialGradient>'
         + f'<radialGradient id="{fid}mg" cx=".5" cy=".7" r=".55"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
         + f'<mask id="{fid}m"><rect x="-60" width="{W + 120}" height="{H}" fill="url(#{fid}mg)"/></mask></defs>')
    s += stage(p, fid, v, ctx.rnd)
    s += '<g transform="translate(240 150) scale(1.2) translate(-240 -150)">'
    if v == 0:   # a beam of light onto the object, as in the renders
        s += (f'<rect x="{GX - 26}" y="-40" width="52" height="80" rx="26" fill="{p["acc"]}" opacity=".7" filter="url(#{fid}s)"/>'
              f'<rect x="{GX - 13}" y="-40" width="26" height="68" rx="13" fill="url(#{fid}beam)" stroke="#fff" stroke-opacity=".85" stroke-width="1.2"/>'
              f'<path d="M{GX - 60} 150 L{GX - 14} 28 H{GX + 14} L{GX + 60} 150 Z" fill="{p["acc"]}" opacity=".07"/>')
    s += pedestal(p, v, fid)
    if v == 2:   # an orbit around the object
        s += f'<ellipse cx="{GX}" cy="{GY - 44}" rx="150" ry="40" fill="none" stroke="{p["acc"]}" stroke-width="1.2" opacity=".5"/>'
    s += obj
    if v == 2:
        s += f'<path d="M{GX - 150} {GY - 44} A150 40 0 0 0 {GX + 150} {GY - 44}" fill="none" stroke="#fff" stroke-width="1.4" opacity=".85"/>'
        s += f'<circle cx="{GX + 128}" cy="{GY - 24}" r="4" fill="{p["hi"]}"/><circle cx="{GX - 136}" cy="{GY - 28}" r="3" fill="#fff"/>'
    s += '</g>'
    # tiles
    ic = TILES.get(ctx.topic, ('file', 'database'))
    t = term(ctx); hot = fam == 'threat'
    left, right = (40, 40), (396, 34)
    if m % 2: left, right = (46, 92), (392, 84)
    lt = tile(*left, p, icon=ic[0], size=44)
    rt = tile(*right, p, icon=None if t else ic[1], text=t, hot=hot and not t, size=44)
    s += link(p, (left[0] + 44, left[1] + 22), (116, 174)) + link(p, (right[0], right[1] + 22), (364, 174), hot=hot and not t)
    s += lt + rt
    return (f'<svg class="lcv-art" viewBox="-48 0 {W + 96} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">{s}</svg>')

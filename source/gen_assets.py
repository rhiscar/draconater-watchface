"""Render static assets for the Draconater watch face (v2: themable, weather-driven dragon eye)."""
import math, sys
import cairocffi as cairo

S = 450.0
THEMES = [  # id, display name, [primary, accent A (watch), accent B (phone/world), decoration]
    ('arcana', 'Noite Arcana', ['#C3A6FF', '#9B5CFF', '#4F8DFF', '#8B6CFF']),
    ('abyss', 'Abismo', ['#8EC5FF', '#3D6BFF', '#00D4FF', '#4A7DFF']),
    ('fire', 'Fogo', ['#FFB04A', '#FF7319', '#4DE0FF', '#FFB04A']),
    ('emerald', 'Esmeralda', ['#8CFFB8', '#22C76A', '#00E5C0', '#3FD98A']),
    ('blood', 'Sangue', ['#FF6B78', '#C8102E', '#FF9A3D', '#C2283E']),
    ('frost', 'Gelo', ['#E6F6FF', '#8FD3FF', '#B8A6FF', '#A8DAFF']),
]
EYE_W, EYE_H = 170, 76          # WFF units of the eye image
EYE_CX, EYE_CY = 225, 64
EYE_K = 0.88        # centre on the face

RUNES = {'R': 'ᚱ', 'H': 'ᚺ', 'I': 'ᛁ', 'A': 'ᚨ', 'Z': 'ᛉ', 'O': 'ᛟ', 'T': 'ᛏ', 'S': 'ᛊ',
         'V': 'ᚹ', 'E': 'ᛖ', 'U': 'ᚢ', 'D': 'ᛞ', 'C': 'ᚲ', 'N': 'ᚾ'}
RING_WORDS = ["RHIAZO", "RHIATA", "RHOSVEZU", "DRACONATER"]


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rad(a):  # WFF angle (0 = 12 o'clock, clockwise) -> cairo radians
    return math.radians(a - 90)


def arc(cr, cx, cy, r, a0, a1):
    cr.new_sub_path(); cr.arc(cx, cy, r, rad(a0), rad(a1))


def text_on_circle(cr, txt, cx, cy, r, start, size, rgba):
    cr.select_font_face('Noto Sans Runic'); cr.set_font_size(size)
    cr.set_source_rgba(*rgba)
    ang = start
    for ch in txt:
        adv = cr.text_extents(ch)[4] if ch != ' ' else size * 0.5
        da = math.degrees(adv / r)
        th = rad(ang + da / 2)
        cr.save()
        cr.translate(cx + r * math.cos(th), cy + r * math.sin(th)); cr.rotate(th + math.pi / 2)
        cr.move_to(-adv / 2, size * 0.35); cr.show_text(ch)
        cr.restore()
        ang += da


# ---------------------------------------------------------------- background layers
def draw_base(cr):
    """Neutral, untinted base: black + dark radial + gauge tracks."""
    c = S / 2
    cr.set_source_rgb(0, 0, 0); cr.paint()
    g = cairo.RadialGradient(c, c * 0.8, 10, c, c, c)
    g.add_color_stop_rgb(0, 0.07, 0.06, 0.10)
    g.add_color_stop_rgb(0.65, 0.03, 0.03, 0.05)
    g.add_color_stop_rgb(1, 0.005, 0.005, 0.01)
    cr.set_source(g); cr.arc(c, c, c, 0, 2 * math.pi); cr.fill()
    for a0, a1 in ((200, 340), (20, 160)):
        cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_source_rgba(1, 1, 1, 0.08)
        arc(cr, c, c, 182, a0, a1); cr.stroke()


def draw_tint(cr, rgb=(1, 1, 1)):
    """Decorations drawn in one colour (white in the asset, tinted by the theme on the watch)."""
    c = S / 2
    col = rgb
    # dragon scales, stronger toward the rim
    cr.save(); cr.arc(c, c, 200, 0, 2 * math.pi); cr.clip()
    rs, row, y = 15, 0, -15
    while y < S + rs:
        x = -rs + (rs if row % 2 else 0)
        while x < S + 2 * rs:
            d = math.hypot(x - c, y - c) / c
            cr.set_source_rgba(*col, 0.02 + 0.10 * max(0, d - 0.25))
            cr.set_line_width(1.0); cr.new_sub_path(); cr.arc(x, y, rs, 0, math.pi); cr.stroke()
            x += 2 * rs
        y += rs * 0.9; row += 1
    cr.restore()
    # glow behind the time
    cr.save(); cr.translate(c, 194); cr.scale(1.0, 0.45)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 175)
    g.add_color_stop_rgba(0, *col, 0.20); g.add_color_stop_rgba(1, *col, 0)
    cr.set_source(g); cr.arc(0, 0, 175, 0, 2 * math.pi); cr.fill(); cr.restore()
    # runic ring
    cr.set_line_width(1.2)
    cr.set_source_rgba(*col, 0.50); cr.arc(c, c, 222, 0, 2 * math.pi); cr.stroke()
    cr.set_source_rgba(*col, 0.32); cr.arc(c, c, 200, 0, 2 * math.pi); cr.stroke()
    ring = '  ᛭  '.join(''.join(RUNES[ch] for ch in w) for w in RING_WORDS) + '  ᛭  '
    cr.select_font_face('Noto Sans Runic'); cr.set_font_size(13)
    total = sum(cr.text_extents(ch)[4] if ch != ' ' else 6.5 for ch in ring)
    reps = max(1, int(2 * math.pi * 211 // total))
    text_on_circle(cr, ring * reps, c, c, 211, 0, 13, (*col, 0.7))
    # gauge notches
    cr.set_line_cap(cairo.LINE_CAP_BUTT); cr.set_line_width(1)
    cr.set_source_rgba(*col, 0.45)
    for a0, a1 in ((200, 340), (20, 160)):
        for i in range(11):
            th = rad(a0 + (a1 - a0) * i / 10)
            r1 = 196 if i % 5 == 0 else 193
            cr.move_to(c + 189 * math.cos(th), c + 189 * math.sin(th))
            cr.line_to(c + r1 * math.cos(th), c + r1 * math.sin(th)); cr.stroke()
    # divider
    for side in (-1, 1):
        g = cairo.LinearGradient(c, 0, c + side * 95, 0)
        g.add_color_stop_rgba(0, *col, 0.8); g.add_color_stop_rgba(1, *col, 0)
        cr.set_source(g); cr.move_to(c + side * 8, 258.5); cr.line_to(c + side * 95, 258.5); cr.stroke()
    cr.set_source_rgba(*col, 1)
    cr.move_to(c, 254); cr.line_to(c + 4, 258.5); cr.line_to(c, 263); cr.line_to(c - 4, 258.5)
    cr.close_path(); cr.fill()


# ---------------------------------------------------------------- dragon eye
# Eye in local coords (0,0 = centre). Tilted: inner corner low-left, outer corner high-right.
L = (-60.0, 8.0)
R = (60.0, -8.0)
UP = [(-30.0, -26.0), (28.0, -40.0)]     # upper lid curve control points (open)
LO = [(26.0, 20.0), (-28.0, 26.0)]       # lower lid curve (R -> L)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def almond(cr):
    cr.new_path(); cr.move_to(*L)
    cr.curve_to(*UP[0], *UP[1], *R)
    cr.curve_to(*LO[0], *LO[1], *L); cr.close_path()


def skin_scales(cr, x0, y0, x1, y1, rs=6.0, base=(0.13, 0.12, 0.15)):
    row, y = 0, y0
    while y < y1 + rs:
        x = x0 + (rs if row % 2 else 0)
        while x < x1 + rs:
            g = cairo.RadialGradient(x, y - rs * 0.3, 0.5, x, y, rs * 1.1)
            g.add_color_stop_rgb(0, base[0] * 1.7, base[1] * 1.7, base[2] * 1.7)
            g.add_color_stop_rgb(1, base[0] * 0.6, base[1] * 0.6, base[2] * 0.6)
            cr.set_source(g)
            cr.new_sub_path(); cr.arc(x, y, rs, 0, math.pi); cr.close_path(); cr.fill_preserve()
            cr.set_source_rgba(0, 0, 0, 0.6); cr.set_line_width(0.6); cr.stroke()
            x += 2 * rs
        y += rs * 0.85; row += 1


def draw_eye(cr, openness):
    """openness: 1 open, ~0.45 half, 0 closed."""
    # soft green glow
    g = cairo.RadialGradient(0, 0, 4, 0, 0, 80)
    a = 0.10 + 0.25 * openness
    g.add_color_stop_rgba(0, 0.3, 1.0, 0.4, a); g.add_color_stop_rgba(1, 0.3, 1.0, 0.4, 0)
    cr.set_source(g); cr.save(); cr.scale(1, 0.5); cr.arc(0, 0, 80, 0, 2 * math.pi); cr.restore(); cr.fill()

    # armoured skin patch around the eye
    cr.save()
    cr.new_path(); cr.move_to(-78, 14)
    cr.curve_to(-50, -44, 40, -58, 84, -20)
    cr.curve_to(70, 22, 20, 36, -20, 34)
    cr.curve_to(-50, 32, -70, 26, -78, 14); cr.close_path()
    cr.clip()
    cr.push_group()
    skin_scales(cr, -90, -60, 95, 40, rs=5.5, base=(0.085, 0.08, 0.105))
    cr.pop_group_to_source()
    m = cairo.RadialGradient(0, -4, 30, 0, -4, 82)
    m.add_color_stop_rgba(0, 0, 0, 0, 1); m.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.save(); cr.scale(1, 1); cr.mask(m); cr.restore()
    cr.restore()

    # iris (the whole visible eye on a reptile)
    cr.save(); almond(cr); cr.clip()
    g = cairo.RadialGradient(2, -2, 2, 0, 0, 62)
    g.add_color_stop_rgb(0, 0.92, 1.0, 0.55)
    g.add_color_stop_rgb(0.22, 0.55, 0.98, 0.25)
    g.add_color_stop_rgb(0.6, 0.10, 0.70, 0.22)
    g.add_color_stop_rgb(1, 0.02, 0.22, 0.08)
    cr.set_source(g); cr.paint()
    # fibrous streaks
    cr.set_line_width(0.7)
    for i in range(90):
        th = 2 * math.pi * i / 90 + (i % 3) * 0.02
        r0, r1 = 9 + (i % 4) * 2, 40 + (i * 7) % 22
        cr.set_source_rgba(0.0, 0.25, 0.05, 0.35 if i % 2 else 0.2)
        cr.move_to(r0 * math.cos(th), r0 * math.sin(th) * 0.8)
        cr.line_to(r1 * math.cos(th), r1 * math.sin(th) * 0.8); cr.stroke()
    for i in range(40):
        th = 2 * math.pi * i / 40 + 0.05
        cr.set_source_rgba(0.9, 1, 0.6, 0.18)
        cr.move_to(6 * math.cos(th), 6 * math.sin(th)); cr.line_to(22 * math.cos(th), 22 * math.sin(th) * 0.8); cr.stroke()
    # slit pupil with green-black halo
    for w, al in ((9.5, 0.35), (6.5, 1.0)):
        cr.new_path(); cr.move_to(1, -36)
        cr.curve_to(w + 1, -12, w - 1, 12, -1, 36)
        cr.curve_to(-w - 1, 12, -w + 1, -12, 1, -36); cr.close_path()
        cr.set_source_rgba(0.0, 0.05 if al < 1 else 0.0, 0.0, al); cr.fill()
    # specular highlights
    cr.set_source_rgba(1, 1, 1, 0.85); cr.arc(14, -11, 2.6, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.35); cr.arc(-16, 8, 1.4, 0, 2 * math.pi); cr.fill()
    # inner rim shadow
    almond(cr); cr.set_source_rgba(0, 0.05, 0, 0.9); cr.set_line_width(5); cr.stroke()

    # eyelids: upper lid comes down, lower lid comes up a little; they meet at t_close
    t = 1 - openness
    up_edge = [lerp(UP[0], (LO[1][0], LO[1][1] + 2), t * 0.84), lerp(UP[1], (LO[0][0], LO[0][1] + 2), t * 0.84)]
    lo_edge = [lerp(LO[0], (UP[1][0], UP[1][1] + 30), t * 0.18), lerp(LO[1], (UP[0][0], UP[0][1] + 30), t * 0.18)]
    if t > 0.01:
        # upper lid region
        cr.new_path(); cr.move_to(*L)
        cr.curve_to(*UP[0], *UP[1], *R)
        cr.curve_to(*up_edge[1], *up_edge[0], *L); cr.close_path()
        cr.save(); cr.clip(); cr.set_source_rgb(0.07, 0.065, 0.09); cr.paint(); skin_scales(cr, -70, -50, 70, 30, rs=5, base=(0.13, 0.12, 0.16)); cr.restore()
        cr.new_path(); cr.move_to(*L); cr.curve_to(*up_edge[0], *up_edge[1], *R)
        cr.set_source_rgba(0, 0, 0, 0.95); cr.set_line_width(2.6); cr.stroke()
        cr.new_path(); cr.move_to(*L); cr.curve_to(up_edge[0][0], up_edge[0][1] - 3, up_edge[1][0], up_edge[1][1] - 3, *R)
        cr.set_source_rgba(0.5, 0.45, 0.6, 0.35); cr.set_line_width(1); cr.stroke()
        # lower lid region
        cr.new_path(); cr.move_to(*R)
        cr.curve_to(*LO[0], *LO[1], *L)
        cr.curve_to(*lo_edge[1], *lo_edge[0], *R); cr.close_path()
        cr.save(); cr.clip(); cr.set_source_rgb(0.07, 0.065, 0.09); cr.paint(); skin_scales(cr, -70, -10, 70, 40, rs=5, base=(0.13, 0.12, 0.16)); cr.restore()
    cr.restore()

    # almond outline
    almond(cr); cr.set_source_rgba(0.02, 0.01, 0.03, 1); cr.set_line_width(2.4); cr.stroke()

    # brow ridge: spiky plates sweeping back toward the outer corner
    plates = [(-50, -16, 7), (-32, -25, 8.5), (-10, -31, 9.5), (14, -34, 10), (38, -32, 10), (58, -26, 9), (76, -17, 7)]
    for i, (x, y, s) in enumerate(plates):
        cr.new_path()
        cr.move_to(x - s * 0.9, y + s * 0.35)
        cr.curve_to(x - s * 0.4, y - s * 0.4, x + s * 0.6, y - s * 0.9, x + s * 1.5, y - s * 1.0)  # spike tip
        cr.curve_to(x + s * 0.9, y - s * 0.3, x + s * 0.8, y + s * 0.2, x + s * 0.5, y + s * 0.5)
        cr.close_path()
        g = cairo.LinearGradient(x, y - s, x, y + s * 0.5)
        g.add_color_stop_rgb(0, 0.22, 0.20, 0.27); g.add_color_stop_rgb(1, 0.05, 0.045, 0.07)
        cr.set_source(g); cr.fill_preserve()
        cr.set_source_rgba(0, 0, 0, 0.9); cr.set_line_width(1); cr.stroke()


def render_eye(path, openness, scale=2.0):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(EYE_W * scale), int(EYE_H * scale))
    cr = cairo.Context(surf)
    cr.scale(scale, scale); cr.translate(EYE_W / 2, EYE_H / 2 + 4); cr.scale(EYE_K, EYE_K)
    draw_eye(cr, openness)
    surf.write_to_png(path)


# ---------------------------------------------------------------- preview
def ctext(cr, txt, x, y, font, size, rgba):
    cr.select_font_face(font); cr.set_font_size(size)
    fe = cr.font_extents(); adv = cr.text_extents(txt)[4]
    cr.set_source_rgba(*rgba); cr.move_to(x - adv / 2, y + fe[0]); cr.show_text(txt)


def draw_face(cr, theme, d):
    p, a, b, deco = (hexrgb(h) for h in theme[2])
    c = S / 2
    draw_base(cr)
    draw_tint(cr, deco)
    cr.save(); cr.translate(EYE_CX, EYE_CY + 4); cr.scale(EYE_K, EYE_K); draw_eye(cr, d['eye']); cr.restore()
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(7)
    cr.set_source_rgb(*a); arc(cr, c, c, 182, 200, 200 + 140 * d['watch'] / 100); cr.stroke()
    cr.set_source_rgb(*b); arc(cr, c, c, 182, 160 - 140 * d['phone'] / 100, 160); cr.stroke()
    W = (1, 1, 1, 0.95)
    ctext(cr, d['date'], c, 98, 'Rajdhani SemiBold', 28, (*p, 0.85))
    ctext(cr, d['time'], c, 130, 'OrbitronBoldStatic', 90, (*p, 1))
    ctext(cr, d['city'], c, 262, 'Rajdhani SemiBold', 20, (*b, 0.85))
    ctext(cr, d['wtime'], c, 285, 'OrbitronBoldStatic', 34, (*b, 1))
    ctext(cr, 'WATCH', 110, 276, 'Rajdhani SemiBold', 18, (*a, 0.9))
    ctext(cr, f"{d['watch']}%", 110, 296, 'Rajdhani', 38, W)
    ctext(cr, 'PHONE', 336, 276, 'Rajdhani SemiBold', 18, (*b, 0.9))
    ctext(cr, f"{d['phone']}%", 336, 296, 'Rajdhani', 38, W)
    ctext(cr, 'TEMP', c, 332, 'Rajdhani SemiBold', 18, (*p, 0.7))
    ctext(cr, d['temp'], c, 352, 'OrbitronBoldStatic', 32, W)


def render_face(path, px, theme, d):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, px, px)
    cr = cairo.Context(surf); cr.scale(px / S, px / S)
    cr.arc(S / 2, S / 2, S / 2, 0, 2 * math.pi); cr.clip()
    draw_face(cr, theme, d)
    surf.write_to_png(path)


def render_layer(path, fn, px=480):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, px, px)
    cr = cairo.Context(surf); cr.scale(px / S, px / S)
    cr.arc(S / 2, S / 2, S / 2, 0, 2 * math.pi); cr.clip()
    fn(cr)
    surf.write_to_png(path)


SAMPLE = dict(watch=78, phone=54, date='QUI 10 DEZ', time='16:02', city='SÃO PAULO',
              wtime='13:02', temp='14°C', eye=1.0)

if __name__ == '__main__':
    out = sys.argv[1]
    render_layer(f'{out}/bg_base.png', draw_base)
    render_layer(f'{out}/bg_tint.png', draw_tint)
    for name, o in (('eye_open', 1.0), ('eye_half', 0.45), ('eye_closed', 0.0)):
        render_eye(f'{out}/{name}.png', o)
    render_face(f'{out}/preview.png', 450, THEMES[0], SAMPLE)
    render_face(f'{out}/preview_big.png', 900, THEMES[0], SAMPLE)
    # showcase sheets
    from PIL import Image
    tiles = []
    for name, o, temp in (('sun', 1.0, '24°C'), ('cloud', 0.45, '17°C'), ('rain', 0.0, '12°C')):
        render_face(f'/tmp/w_{name}.png', 450, THEMES[0], dict(SAMPLE, eye=o, temp=temp))
        tiles.append(Image.open(f'/tmp/w_{name}.png'))
    sheet = Image.new('RGBA', (450 * 3 + 40, 450), (0, 0, 0, 0))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * 470, 0))
    sheet.save(f'{out}/sheet_weather.png')
    tiles = []
    for th in THEMES:
        render_face(f'/tmp/t_{th[0]}.png', 360, th, SAMPLE)
        tiles.append(Image.open(f'/tmp/t_{th[0]}.png'))
    sheet = Image.new('RGBA', (360 * 3 + 40, 360 * 2 + 20), (0, 0, 0, 0))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 3) * 380, (i // 3) * 380))
    sheet.save(f'{out}/sheet_themes.png')

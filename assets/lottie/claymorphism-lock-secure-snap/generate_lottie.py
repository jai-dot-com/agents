#!/usr/bin/env python3
"""
Generates a claymorphism-style padlock "snap-to-secure" Lottie animation.

Composition: 512x512, 60fps, ~2.5s.
Story beats:
  0.00s - 0.23s  intro pop-in (scale/opacity)
  0.23s - 0.57s  shackle held open (anticipation)
  0.57s - 0.80s  shackle SNAPS shut (fast ease, overshoot)
  ~0.80s         impact: body squash/stretch, shadow pulse, sparkle burst
  0.80s - 1.10s  settle wobble
  0.83s - 1.10s  success checkmark badge pops in (elastic)
  0.83s - 1.55s  glow ring expands + fades ("secure" cue)
  1.5s - 2.5s    hold + gentle ambient glow pulse (loopable tail)
"""
import json

W, H = 512, 512
FR = 60
OP = 150  # 2.5s

# ---------------------------------------------------------------- helpers --

def lin(dims=1):
    v = [0.42] * dims
    v2 = [0.58] * dims
    return {"o": {"x": v, "y": [0.0] * dims}, "i": {"x": v2, "y": [1.0] * dims}}

def snap_out(dims=1):
    # fast start, hard deceleration - good for the shackle slam
    return {"o": {"x": [0.1] * dims, "y": [0.9] * dims}, "i": {"x": [0.28] * dims, "y": [1.0] * dims}}

def soft(dims=1):
    return {"o": {"x": [0.33] * dims, "y": [0.0] * dims}, "i": {"x": [0.67] * dims, "y": [1.0] * dims}}

def prop(keys, dims=1, ease=None):
    """keys: list of (frame, value_list). value_list length == dims."""
    ease = ease or lin
    out = []
    n = len(keys)
    for idx, (t, v) in enumerate(keys):
        kf = {"t": t, "s": list(v)}
        if idx < n - 1:
            e = ease(dims)
            kf["o"] = e["o"]
            kf["i"] = e["i"]
        out.append(kf)
    return {"a": 1, "k": out}

def static(v):
    return {"a": 0, "k": v}

def col(hexstr, a=1.0):
    hexstr = hexstr.lstrip("#")
    r = int(hexstr[0:2], 16) / 255
    g = int(hexstr[2:4], 16) / 255
    b = int(hexstr[4:6], 16) / 255
    return [round(r, 4), round(g, 4), round(b, 4), round(a, 4)]

def transform(p=None, a=None, s=None, r=None, o=None):
    return {
        "ty": "tr",
        "p": p if p is not None else static([0, 0]),
        "a": a if a is not None else static([0, 0]),
        "s": s if s is not None else static([100, 100]),
        "r": r if r is not None else static(0),
        "o": o if o is not None else static(100),
        "sk": static(0),
        "sa": static(0),
    }

def layer_transform(p=None, a=None, s=None, r=None, o=None):
    return {
        "p": p if p is not None else static([0, 0]),
        "a": a if a is not None else static([0, 0]),
        "s": s if s is not None else static([100, 100, 100]),
        "r": r if r is not None else static(0),
        "o": o if o is not None else static(100),
    }

def fill(color, opacity=100, nm="Fill"):
    return {"ty": "fl", "c": static(color[:3] + [1]) if len(color) == 3 else static(color),
            "o": static(opacity), "r": 1, "nm": nm}

def gfill(t, stops, s, e, opacity=100, nm="Gradient Fill", highlight=False):
    """t: 1=linear, 2=radial. stops: list of (offset, hexcolor, alpha)."""
    colors = []
    alphas = []
    for off, hexc, a in stops:
        rgb = col(hexc, 1.0)
        colors += [off, rgb[0], rgb[1], rgb[2]]
    for off, hexc, a in stops:
        alphas += [off, a]
    nstops = len(stops)
    g = {
        "p": nstops,
        "k": static(colors + alphas),
    }
    d = {
        "ty": "gf", "nm": nm, "o": static(opacity),
        "t": t, "g": g,
        "s": static(list(s)), "e": static(list(e)),
        "a": static(0), "h": static(0),
    }
    if t == 2:
        d["a"] = static(0)
    return d

def stroke(color, width, opacity=100, cap=2, join=2, nm="Stroke"):
    return {"ty": "st", "c": static(color), "o": static(opacity), "w": static(width),
            "lc": cap, "lj": join, "nm": nm}

def gstroke(t, stops, s, e, width, opacity=100, cap=2, join=2, nm="Gradient Stroke"):
    colors = []
    alphas = []
    for off, hexc, a in stops:
        rgb = col(hexc, 1.0)
        colors += [off, rgb[0], rgb[1], rgb[2]]
    for off, hexc, a in stops:
        alphas += [off, a]
    g = {"p": len(stops), "k": static(colors + alphas)}
    return {"ty": "gs", "nm": nm, "o": static(opacity), "t": t, "g": g,
            "s": static(list(s)), "e": static(list(e)),
            "w": static(width), "lc": cap, "lj": join}

def rect(pos, size, radius, nm="Rect"):
    return {"ty": "rc", "p": static(list(pos)), "s": static(list(size)), "r": static(radius), "nm": nm}

def ellipse(pos, size, nm="Ellipse"):
    return {"ty": "el", "p": static(list(pos)), "s": static(list(size)), "nm": nm}

def group(items, nm="Group", tr=None):
    return {"ty": "gr", "it": items + [tr or transform()], "nm": nm, "np": len(items) + 1, "cix": 2, "bm": 0}

def path_shape(verts, itans, otans, closed=False, nm="Path"):
    return {"ty": "sh", "nm": nm, "ks": static({"i": itans, "o": otans, "v": verts, "c": closed})}

LAYER_COUNTER = [100]
def next_ind():
    LAYER_COUNTER[0] += 1
    return LAYER_COUNTER[0]

def shape_layer(nm, shapes, ks, parent=None, ind=None, bm=0):
    d = {
        "ddd": 0, "ind": ind or next_ind(), "ty": 4, "nm": nm, "sr": 1,
        "ks": ks, "ao": 0, "shapes": shapes, "ip": 0, "op": OP, "st": 0, "bm": bm,
    }
    if parent is not None:
        d["parent"] = parent
    return d

def null_layer(nm, ks, parent=None, ind=None):
    d = {
        "ddd": 0, "ind": ind or next_ind(), "ty": 3, "nm": nm, "sr": 1,
        "ks": ks, "ao": 0, "ip": 0, "op": OP, "st": 0, "bm": 0,
    }
    if parent is not None:
        d["parent"] = parent
    return d

# --------------------------------------------------------------- palette ---

BODY_LIGHT = "#9DB0FA"
BODY_DARK = "#5C6EE0"
BODY_HILIGHT = "#FFFFFF"
BODY_SHADOW_IN = "#1C2461"

SHACKLE_LIGHT = "#E3E8FD"
SHACKLE_DARK = "#8592DE"

KEYHOLE = "#232B60"
KEYHOLE_RIM = "#5060C4"

MINT_LIGHT = "#7CF2C0"
MINT_DARK = "#22C08A"

GLOW_COLOR = "#5DE0B8"
SHADOW_COLOR = "#1B2050"
SPARK_A = "#FFE27A"
SPARK_B = "#7CF2C0"

CX, CY = 256, 272  # visual centre of the lock body

# --------------------------------------------------------- ROOT (intro) ----

root_ks = layer_transform(
    p=static([CX, CY]),
    a=static([CX, CY]),
    s=prop([(0, [80, 80, 100]), (14, [100, 100, 100])], dims=3, ease=soft),
    o=prop([(0, [0]), (12, [100])], dims=1, ease=lin),
)
root_ind = next_ind()
root = null_layer("Root", root_ks, ind=root_ind)

# ------------------------------------------------------- LOCK RIG (bounce)--

rig_ks = layer_transform(
    p=static([CX, CY]),
    a=static([CX, CY]),
    s=prop([
        (0, [100, 100, 100]),
        (33, [100, 100, 100]),
        (34, [110, 88, 100]),
        (39, [95, 106, 100]),
        (44, [103, 97, 100]),
        (48, [100, 100, 100]),
    ], dims=3, ease=soft),
    r=prop([
        (0, [0]), (33, [0]), (34, [-2]), (40, [1.4]), (46, [0]),
    ], dims=1, ease=soft),
)
rig_ind = next_ind()
rig = null_layer("LockRig", rig_ks, parent=root_ind, ind=rig_ind)

# --------------------------------------------------------------- SHACKLE ---
# pivot near the left leg base so the right end swings down on the snap

PIVOT = [206, 262]
shackle_verts = [
    [206, 262], [206, 178], [256, 138], [306, 178], [306, 262],
]
shackle_itans = [[0, 0], [0, 0], [-40, 0], [0, -32], [0, 0]]
shackle_otans = [[0, -30], [0, -32], [40, 0], [0, 0], [0, 0]]

shackle_path_back = path_shape(shackle_verts, shackle_itans, shackle_otans, closed=False, nm="Shackle Path")
shackle_group = group(
    [shackle_path_back,
     gstroke(1, [(0, SHACKLE_LIGHT, 1), (1, SHACKLE_DARK, 1)], [206, 150], [340, 260], width=42, nm="Shackle Grad"),
     stroke(col("#48519C"), 3, opacity=35, cap=2, join=2, nm="Shackle Edge")],
    nm="Shackle Shape",
)

shackle_ks = layer_transform(
    p=static(PIVOT),
    a=static(PIVOT),
    r=prop([
        (0, [-34]), (14, [-34]),
        (30, [4.5]),
        (38, [-2]),
        (46, [0]),
    ], dims=1, ease=snap_out),
)
shackle_layer = shape_layer("Shackle", [shackle_group], shackle_ks, parent=rig_ind)

# ------------------------------------------------------------------ BODY ---

body_w, body_h, body_r = 216, 168, 46
body_rect = rect([CX, CY + 24], [body_w, body_h], body_r, nm="Body Rect")
body_grad = gfill(1, [(0, BODY_LIGHT, 1), (1, BODY_DARK, 1)],
                   [CX - body_w / 2, CY - body_h / 2 + 24], [CX + body_w / 2, CY + body_h / 2 + 24],
                   nm="Body Grad")
body_edge = stroke(col("#37409A"), 3, opacity=30, cap=2, join=2, nm="Body Edge")
body_group = group([body_rect, body_grad, body_edge], nm="Body Base")

# soft clay highlight (top-left glossy bump)
hi_ellipse = ellipse([CX - 46, CY - 8], [150, 84], nm="Highlight Ellipse")
hi_grad = gfill(2, [(0, BODY_HILIGHT, 0.55), (1, BODY_HILIGHT, 0)],
                 [CX - 46, CY - 8], [CX - 46 + 75, CY - 8], nm="Highlight Grad")
hi_group = group([hi_ellipse, hi_grad], nm="Highlight")

# soft inner shadow (bottom-right pressed look)
sh_ellipse = ellipse([CX + 40, CY + 66], [150, 70], nm="Inner Shadow Ellipse")
sh_grad = gfill(2, [(0, BODY_SHADOW_IN, 0.35), (1, BODY_SHADOW_IN, 0)],
                 [CX + 40, CY + 66], [CX + 40 + 75, CY + 66], nm="Inner Shadow Grad")
sh_group = group([sh_ellipse, sh_grad], nm="Inner Shadow")

# keyhole
kh_circle = ellipse([CX, CY + 8], [30, 30], nm="Keyhole Circle")
kh_wedge_verts = [[CX - 9, CY + 20], [CX + 9, CY + 20], [CX + 4, CY + 46], [CX - 4, CY + 46]]
kh_wedge_itans = [[0, 0]] * 4
kh_wedge_otans = [[0, 0]] * 4
kh_wedge = path_shape(kh_wedge_verts, kh_wedge_itans, kh_wedge_otans, closed=True, nm="Keyhole Wedge")
kh_fill = fill(col(KEYHOLE), nm="Keyhole Fill")
kh_group = group([kh_wedge, kh_circle, kh_fill], nm="Keyhole")

kh_rim = ellipse([CX - 4, CY + 4], [30, 30], nm="Keyhole Rim")
kh_rim_stroke = stroke(col(KEYHOLE_RIM), 2.5, opacity=45, nm="Keyhole Rim Stroke")
kh_rim_group = group([kh_rim, kh_rim_stroke], nm="Keyhole Rim Group")

body_ks = layer_transform()
body_layer = shape_layer("Lock Body", [kh_rim_group, kh_group, hi_group, sh_group, body_group], body_ks, parent=rig_ind)

# ------------------------------------------------------------------ SHADOW -

shadow_ellipse = ellipse([CX, 400], [230, 34], nm="Shadow Ellipse")
shadow_grad = gfill(2, [(0, SHADOW_COLOR, 0.38), (0.7, SHADOW_COLOR, 0.16), (1, SHADOW_COLOR, 0)],
                     [CX, 400], [CX + 115, 400], nm="Shadow Grad")
shadow_group = group([shadow_ellipse, shadow_grad], nm="Shadow")

shadow_ks = layer_transform(
    p=static([0, 0]),
    a=static([0, 0]),
    s=prop([
        (0, [100, 100, 100]), (33, [100, 100, 100]),
        (34, [128, 100, 100]), (44, [100, 100, 100]),
    ], dims=3, ease=soft),
    o=prop([
        (0, [55]), (33, [55]), (34, [85]), (46, [55]),
    ], dims=1, ease=soft),
)
shadow_layer = shape_layer("Ground Shadow", [shadow_group], shadow_ks, parent=root_ind)

# -------------------------------------------------------------- SUCCESS BADGE

badge_r = 66
badge_circle = ellipse([0, 0], [badge_r, badge_r], nm="Badge Circle")
badge_grad = gfill(2, [(0, MINT_LIGHT, 1), (1, MINT_DARK, 1)], [-16, -16], [badge_r * 0.5, badge_r * 0.5], nm="Badge Grad")
badge_edge = stroke(col("#FFFFFF"), 4, opacity=70, cap=2, join=2, nm="Badge Ring")
badge_circle_group = group([badge_circle, badge_grad, badge_edge], nm="Badge Circle Group")

check_verts = [[-16, 1], [-4, 15], [19, -14]]
check_itans = [[0, 0], [0, 0], [0, 0]]
check_otans = [[0, 0], [0, 0], [0, 0]]
check_path = path_shape(check_verts, check_itans, check_otans, closed=False, nm="Check Path")
check_stroke = stroke(col("#FFFFFF"), 7, opacity=100, cap=2, join=2, nm="Check Stroke")
check_group = group([check_path, check_stroke], nm="Checkmark")

badge_ks = layer_transform(
    p=static([CX + 96, CY - 78]),
    a=static([0, 0]),
    s=prop([
        (40, [0, 0, 100]), (50, [126, 126, 100]), (58, [92, 92, 100]), (64, [100, 100, 100]),
    ], dims=3, ease=soft),
    o=prop([(40, [0]), (46, [100])], dims=1, ease=lin),
)
badge_layer = shape_layer("Success Badge", [check_group, badge_circle_group], badge_ks, parent=root_ind)

# ------------------------------------------------------------------ GLOW ---

def glow_layer(nm, start, peak_scale, dur, delay=0):
    g_ellipse = ellipse([0, 0], [body_w + 40, body_h + 40], nm="Glow Ellipse")
    g_stroke = stroke(col(GLOW_COLOR), 7, opacity=70, nm="Glow Stroke")
    g_group = group([g_ellipse, g_stroke], nm="Glow Group")
    ks = layer_transform(
        p=static([CX, CY + 24]),
        a=static([0, 0]),
        s=prop([(start, [55, 55, 100]), (start + dur, [peak_scale, peak_scale, 100])], dims=3, ease=lin),
        o=prop([(start, [0]), (start + int(dur * 0.25), [65]), (start + dur, [0])], dims=1, ease=lin),
    )
    return shape_layer(nm, [g_group], ks, parent=root_ind)

glow_main = glow_layer("Secure Glow", 36, 172, 34)
glow_pulse2 = glow_layer("Idle Glow Pulse", 100, 140, 40)

# --------------------------------------------------------------- SPARKLES --

import math
spark_defs = [
    (34, 150, -70, SPARK_A, 8),
    (37, -150, -80, SPARK_B, 6),
    (40, 140, 60, SPARK_B, 7),
    (43, -140, 70, SPARK_A, 6),
]
spark_layers = []
for i, (start, dx, dy, color, r) in enumerate(spark_defs):
    e = ellipse([0, 0], [r * 2, r * 2], nm="Spark Ellipse")
    f = fill(col(color), nm="Spark Fill")
    grp = group([e, f], nm="Spark Group")
    ox, oy = CX, CY + 24
    ks = layer_transform(
        p=prop([(start, [ox, oy]), (start + 22, [ox + dx, oy + dy])], dims=2, ease=soft),
        a=static([0, 0]),
        s=prop([(start, [30, 30, 100]), (start + 8, [110, 110, 100]), (start + 22, [40, 40, 100])], dims=3, ease=soft),
        o=prop([(start, [0]), (start + 4, [100]), (start + 22, [0])], dims=1, ease=lin),
    )
    spark_layers.append(shape_layer(f"Sparkle {i+1}", [grp], ks, parent=root_ind))

# ------------------------------------------------------------------ ASSEMBLE

layers = spark_layers + [badge_layer, glow_pulse2, glow_main, shackle_layer, body_layer, rig, shadow_layer, root]

lottie = {
    "v": "5.9.6",
    "fr": FR,
    "ip": 0,
    "op": OP,
    "w": W,
    "h": H,
    "nm": "Claymorphism Lock - Secure Snap",
    "ddd": 0,
    "assets": [],
    "layers": layers,
    "markers": [
        {"tm": 0, "cm": "intro_start", "dr": 0},
        {"tm": 14, "cm": "shackle_open_hold", "dr": 0},
        {"tm": 34, "cm": "snap_impact", "dr": 0},
        {"tm": 46, "cm": "secure_confirmed", "dr": 0},
        {"tm": 150, "cm": "loop_point", "dr": 0},
    ],
}

with open("claymorphism-lock-secure-snap.json", "w") as f:
    json.dump(lottie, f, separators=(",", ":"))

print("wrote claymorphism-lock-secure-snap.json")
print("layers:", len(layers))

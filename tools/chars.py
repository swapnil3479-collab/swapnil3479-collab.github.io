"""Small 2D character rig for make_video's illustrated scenes (side/three-quarter view, drawn with Pillow).

A character is drawn onto an art.Canvas with draw(c, ch, x, y, h, pose, t, facing). Poses are plain dicts so scenes can
animate them with sin() curves; joints use forward kinematics (angles in radians, measured from straight down,
positive = toward the direction the character faces).
"""
import math

# ------------------------------------------------------------------ colors
SKIN = (232, 190, 160)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shade(col, f):
    return tuple(max(0, min(255, int(c * f))) for c in col)


PRESETS = {
    "heroine": dict(skin=SKIN, hair=(226, 184, 96), top=(40, 50, 74), legs=(30, 32, 44), boots=(20, 18, 22), cloak=(26, 32, 54),
                    trim=(170, 180, 205), belt=(88, 62, 40), hair_style="braid", cloak_on=True, helm=None),
    "prisoner": dict(skin=(214, 172, 142), hair=(184, 148, 86), top=(112, 94, 70), legs=(78, 68, 54), boots=(86, 70, 56),
                     cloak=None, trim=(92, 78, 58), belt=(70, 56, 42), hair_style="braid", cloak_on=False, helm=None, chains=True),
    "prince": dict(skin=(236, 196, 166), hair=(44, 30, 26), top=(48, 74, 138), legs=(40, 40, 58), boots=(26, 22, 24),
                   cloak=(118, 30, 42), trim=(220, 176, 76), belt=(220, 176, 76), hair_style="short", cloak_on=True, helm=None),
    "soldier": dict(skin=(214, 168, 134), hair=(60, 40, 30), top=(122, 128, 142), legs=(70, 74, 86), boots=(40, 38, 42),
                    cloak=(110, 28, 34), trim=(190, 196, 208), belt=(60, 44, 34), hair_style="none", cloak_on=True, helm=(138, 144, 158),
                    scale=1.12),
}


def capsule(c, p0, p1, r0, r1, col):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n = math.hypot(dx, dy) or 1
    nx, ny = -dy / n, dx / n
    c.poly([(p0[0] + nx * r0, p0[1] + ny * r0), (p1[0] + nx * r1, p1[1] + ny * r1), (p1[0] - nx * r1, p1[1] - ny * r1), (p0[0] - nx * r0, p0[1] - ny * r0)], col)
    c.ellipse(p0[0] - r0, p0[1] - r0, p0[0] + r0, p0[1] + r0, col)
    c.ellipse(p1[0] - r1, p1[1] - r1, p1[0] + r1, p1[1] + r1, col)


def _fk(origin, length, ang, f):
    return (origin[0] + math.sin(ang) * length * f, origin[1] + math.cos(ang) * length)


def walk_pose(phase, amp=0.55):
    """Returns leg/arm angles for a walk cycle."""
    s, s2 = math.sin(phase), math.sin(phase + math.pi)
    return dict(
        leg_f=(amp * s, amp * s - 0.45 * max(0, -math.cos(phase)) - 0.1),
        leg_b=(amp * s2, amp * s2 - 0.45 * max(0, -math.cos(phase + math.pi)) - 0.1),
        arm_f=(-0.5 * s, -0.3), arm_b=(-0.5 * s2, -0.3), bob=abs(math.cos(phase)) * 0.012)


def idle_pose(t, breath=0.006):
    return dict(leg_f=(0.06, 0.0), leg_b=(-0.1, -0.05), arm_f=(0.12 + 0.03 * math.sin(t * 1.6), -0.25), arm_b=(-0.1, -0.2),
                bob=breath * math.sin(t * 1.6))


# ------------------------------------------------------------------ props
def draw_prop(c, kind, hand, ang, h, f, col=(200, 208, 222), t=0.0):
    """Draw a held item at `hand`, pointing along `ang` (0 = down, positive = forward)."""
    dx, dy = math.sin(ang) * f, math.cos(ang)
    px, py = -dy, dx  # perpendicular
    L = {"dagger": 0.2, "sword": 0.42, "pickaxe": 0.34, "torch": 0.22, "scroll": 0.0}.get(kind, 0.2) * h
    tip = (hand[0] + dx * L, hand[1] + dy * L)
    if kind in ("dagger", "sword"):
        w = 0.014 * h if kind == "dagger" else 0.02 * h
        c.poly([(hand[0] + px * w, hand[1] + py * w), (tip[0] + px * w * 0.3, tip[1] + py * w * 0.3), (tip[0] + dx * 0.04 * h, tip[1] + dy * 0.04 * h),
                (tip[0] - px * w * 0.3, tip[1] - py * w * 0.3), (hand[0] - px * w, hand[1] - py * w)], col)
        c.line([(hand[0] - px * 0.05 * h, hand[1] - py * 0.05 * h), (hand[0] + px * 0.05 * h, hand[1] + py * 0.05 * h)], (150, 120, 60), 0.014 * h)
        return tip
    if kind == "pickaxe":
        c.line([(hand[0] - dx * 0.06 * h, hand[1] - dy * 0.06 * h), tip], (110, 78, 50), 0.016 * h)
        c.poly([(tip[0] + px * 0.1 * h, tip[1] + py * 0.1 * h), (tip[0] + dx * 0.025 * h, tip[1] + dy * 0.025 * h), (tip[0] - px * 0.1 * h, tip[1] - py * 0.1 * h),
                (tip[0] - dx * 0.02 * h, tip[1] - dy * 0.02 * h)], (150, 156, 168))
        return (tip[0] + px * 0.1 * h, tip[1] + py * 0.1 * h)
    if kind == "torch":
        c.line([hand, tip], (96, 66, 40), 0.02 * h)
        fl = 0.045 * h * (1 + 0.25 * math.sin(t * 18) * math.sin(t * 7))
        c.ellipse(tip[0] - fl, tip[1] - fl * 2.2, tip[0] + fl, tip[1] + fl * 0.6, (255, 140, 40, 240))
        c.ellipse(tip[0] - fl * 0.55, tip[1] - fl * 1.5, tip[0] + fl * 0.55, tip[1] + fl * 0.3, (255, 220, 120, 255))
        return (tip[0], tip[1] - fl)
    if kind == "scroll":
        c.rect(hand[0] - 0.05 * h, hand[1] - 0.03 * h, hand[0] + 0.05 * h, hand[1] + 0.03 * h, (232, 218, 180, 255))
        c.rect(hand[0] - 0.055 * h, hand[1] - 0.035 * h, hand[0] - 0.04 * h, hand[1] + 0.035 * h, (170, 130, 80, 255))
        c.rect(hand[0] + 0.04 * h, hand[1] - 0.035 * h, hand[0] + 0.055 * h, hand[1] + 0.035 * h, (170, 130, 80, 255))
        return hand
    return tip


# ------------------------------------------------------------------ the rig
def draw(c, who, x, y, h, pose, t=0.0, facing=1, light=1.0, wind=0.0):
    """Draw a character with feet at (x, y). Returns dict of key points (hands, head) for effects."""
    P = PRESETS[who]
    f = facing
    h = h * P.get("scale", 1.0)
    k = lambda col: shade(col, light)
    skin, hair, top, legs, boots = k(P["skin"]), k(P["hair"]), k(P["top"]), k(P["legs"]), k(P["boots"])
    trim, belt = k(P["trim"]), k(P["belt"])
    leg_len = 0.2 * h
    lean = pose.get("lean", 0.0)
    crouch = pose.get("crouch", 0.0)
    bob = pose.get("bob", 0.0) * h
    hip = (x, y - 0.405 * h * (1 - crouch * 0.28) + bob)
    sh = (hip[0] + math.sin(lean) * 0.3 * h * f, hip[1] - math.cos(lean) * 0.3 * h)
    neck = (sh[0] + math.sin(lean + pose.get("head", 0.0)) * 0.05 * h * f, sh[1] - 0.05 * h)
    head = (neck[0] + math.sin(lean * 0.6 + pose.get("head", 0.0)) * 0.07 * h * f, neck[1] - 0.075 * h)
    hr = 0.062 * h
    out = {"head": head}

    # cloak (behind everything)
    if P["cloak"] and P["cloak_on"]:
        cl = k(P["cloak"])
        sway = math.sin(t * 3.0) * 0.018 * h + wind * 0.04 * h
        back = -f
        pts = [(sh[0] + back * 0.02 * h, sh[1] - 0.01 * h), (sh[0] + f * 0.04 * h, sh[1] + 0.0 * h)]
        tipx = hip[0] + back * (0.2 + 0.08 * abs(math.sin(t * 2.4)) + wind * 0.15) * h
        pts += [(hip[0] + back * 0.01 * h + sway, y - 0.06 * h), (tipx, y - 0.01 * h + sway * 0.4), (tipx - back * 0.12 * h, y - 0.12 * h)]
        c.poly(pts, cl)
        c.poly([pts[0], pts[-1], (hip[0], hip[1] + 0.1 * h)], shade(P["cloak"], light * 0.8))

    # back arm + back leg (darker)
    def leg(angs, col, dark):
        a1, a2 = angs
        knee = _fk(hip, leg_len, a1, f)
        foot = _fk(knee, leg_len, a2, f)
        capsule(c, hip, knee, 0.036 * h, 0.03 * h, shade(col, dark))
        capsule(c, knee, foot, 0.03 * h, 0.024 * h, shade(col, dark))
        bt = (foot[0] + f * 0.045 * h, foot[1] + 0.005 * h)
        capsule(c, (foot[0], foot[1] - 0.012 * h), bt, 0.026 * h, 0.02 * h, shade(boots, dark))
        return foot

    leg(pose.get("leg_b", (-0.1, 0.0)), legs, 0.78)

    def arm(angs, dark, prop=None, prop_ang=0.0, back=False):
        a1, a2 = angs
        s0 = (sh[0] + f * 0.0 * h, sh[1] + 0.025 * h)
        elbow = _fk(s0, 0.15 * h, a1, f)
        wrist = _fk(elbow, 0.14 * h, a1 + a2, f)
        sleeve = shade(top, dark)
        capsule(c, s0, elbow, 0.03 * h, 0.026 * h, sleeve)
        capsule(c, elbow, wrist, 0.026 * h, 0.021 * h, shade(skin if not P.get("chains") else skin, dark))
        if P.get("chains"):
            c.ellipse(wrist[0] - 0.03 * h, wrist[1] - 0.03 * h, wrist[0] + 0.03 * h, wrist[1] + 0.03 * h, (120, 124, 132, 255))
        c.ellipse(wrist[0] - 0.024 * h, wrist[1] - 0.024 * h, wrist[0] + 0.024 * h, wrist[1] + 0.024 * h, shade(skin, dark))
        if prop:
            out[("tip_b" if back else "tip_f")] = draw_prop(c, prop, wrist, a1 + a2 + prop_ang, h, f, t=t)
        out[("hand_b" if back else "hand_f")] = wrist
        return wrist

    arm(pose.get("arm_b", (-0.1, -0.2)), 0.78, pose.get("prop_b"), pose.get("prop_b_ang", 0.0), back=True)

    # torso
    c.poly([(sh[0] - f * 0.075 * h, sh[1] - 0.005 * h), (sh[0] + f * 0.075 * h, sh[1]), (hip[0] + f * 0.07 * h, hip[1] + 0.01 * h), (hip[0] - f * 0.07 * h, hip[1] + 0.01 * h)], top)
    c.poly([(sh[0] + f * 0.075 * h, sh[1]), (sh[0] + f * 0.02 * h, sh[1]), (hip[0] + f * 0.02 * h, hip[1]), (hip[0] + f * 0.07 * h, hip[1] + 0.01 * h)], shade(top, 1.18))
    c.rect(min(hip[0] - 0.07 * h, hip[0] + 0.07 * h), hip[1] - 0.012 * h, max(hip[0] - 0.07 * h, hip[0] + 0.07 * h), hip[1] + 0.014 * h, belt)
    c.line([(sh[0] - f * 0.075 * h, sh[1]), (sh[0] + f * 0.075 * h, sh[1])], trim, 0.012 * h)
    if who == "prince" or who == "soldier":
        c.line([(hip[0], hip[1]), (sh[0], sh[1] + 0.02 * h)], trim, 0.01 * h)

    foot_f = leg(pose.get("leg_f", (0.06, 0.0)), legs, 1.0)
    out["foot_f"] = foot_f

    # head
    c.rect(neck[0] - 0.018 * h, neck[1] - 0.01 * h, neck[0] + 0.018 * h, neck[1] + 0.04 * h, skin)
    if P["hair_style"] == "braid":  # braid trails behind and lags in the wind
        nape = (head[0] - f * 0.045 * h, head[1] + 0.02 * h)
        px_, py_ = nape
        for i in range(9):
            r = (0.03 - i * 0.0018) * h
            px_ = nape[0] - f * (i * 0.034 + 0.01 * wind * i) * h
            py_ = nape[1] + (i * 0.026 + math.sin(t * 3.2 - i * 0.7) * 0.012 * i) * h * (0.6 if pose.get("lean", 0) > 0.2 else 1.0)
            c.ellipse(px_ - r, py_ - r, px_ + r, py_ + r, hair if i % 2 else shade(P["hair"], light * 0.88))
    c.ellipse(head[0] - hr * 0.95, head[1] - hr * 1.12, head[0] + hr * 0.95, head[1] + hr * 1.12, skin)
    if P["hair_style"] in ("braid", "short"):
        top_h = hr * (1.25 if P["hair_style"] == "braid" else 1.18)
        c.ellipse(head[0] - hr * 1.02, head[1] - top_h, head[0] + hr * 1.02, head[1] + hr * 0.12, hair)  # cap over the whole top of the head
        c.ellipse(head[0] - f * hr * 1.25, head[1] - hr * 0.55, head[0] - f * hr * 0.2, head[1] + hr * 0.75, hair)  # mass at the back
        c.poly([(head[0] + f * hr * 0.95, head[1] - hr * 0.1), (head[0] + f * hr * 0.2, head[1] - hr * 0.95), (head[0] - f * hr * 0.6, head[1] - hr * 0.5), (head[0] + f * hr * 0.35, head[1] - hr * 0.05)], hair)  # fringe
    if P["helm"]:
        hm = k(P["helm"])
        c.ellipse(head[0] - hr * 1.1, head[1] - hr * 1.25, head[0] + hr * 1.1, head[1] + hr * 0.15, hm)
        c.rect(head[0] - hr * 1.1, head[1] - hr * 0.3, head[0] + hr * 1.1, head[1] + hr * 0.1, hm)
        c.line([(head[0] + f * hr * 0.3, head[1] - hr * 0.5), (head[0] + f * hr * 0.3, head[1] + hr * 0.6)], shade(P["helm"], 0.7 * light), 0.012 * h)
        c.poly([(head[0] - f * hr * 0.2, head[1] - hr * 1.2), (head[0] - f * hr * 1.4, head[1] - hr * 1.0 + math.sin(t * 4) * hr * 0.2), (head[0] - f * hr * 0.9, head[1] - hr * 0.5)], k(P["cloak"]))
    ex = head[0] + f * hr * 0.42
    ey = head[1] - hr * 0.08 + (hr * 0.1 if pose.get("look_down") else 0)
    blink = 0.15 if (t % 3.4) < 0.12 else 1.0
    c.ellipse(ex - hr * 0.13, ey - hr * 0.16 * blink, ex + hr * 0.13, ey + hr * 0.16 * blink, (30, 26, 30, 255))
    c.line([(ex - hr * 0.22, ey - hr * 0.3), (ex + hr * 0.22 * f, ey - hr * 0.33 + pose.get("brow", 0.0) * hr)], shade(P["hair"], 0.6 * light), 0.008 * h)
    c.poly([(head[0] + f * hr * 0.88, head[1] + hr * 0.05), (head[0] + f * hr * 1.08, head[1] + hr * 0.3), (head[0] + f * hr * 0.82, head[1] + hr * 0.32)], shade(P["skin"], light * 0.93))
    mouth = pose.get("mouth", 0.0)
    my = head[1] + hr * 0.62
    if mouth > 0.05:
        c.ellipse(head[0] + f * hr * 0.35, my - hr * 0.1 * mouth, head[0] + f * hr * 0.65, my + hr * 0.18 * mouth, (120, 50, 56, 255))
    else:
        c.line([(head[0] + f * hr * 0.3, my), (head[0] + f * hr * 0.62, my - hr * 0.03)], (150, 80, 80, 255), 0.007 * h)

    arm(pose.get("arm_f", (0.12, -0.25)), 1.0, pose.get("prop_f"), pose.get("prop_f_ang", 0.0))
    out["hip"], out["shoulder"] = hip, sh
    return out

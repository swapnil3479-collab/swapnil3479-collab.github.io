"""Story scenes with animated characters (uses chars.py). Registered in art.build()."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

import chars
from art import (ACCENT, Canvas, Castle, Particles, Scene, draw_stars, glow, lerp, paste_center, twinkle_stars, vgrad, zoom)


def clamp01(x):
    return max(0.0, min(1.0, x))


def smooth(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def blit(fr, canvas_img, x0, y0):
    fr.paste(canvas_img, (int(x0), int(y0)), canvas_img)


def flame(d, x, y, k, t, seed=0, size=1.0):
    fl = (16 + 4 * math.sin(t * 15 + seed) * math.sin(t * 6.3 + seed)) * k * size
    d.ellipse([x - fl, y - fl * 2.4, x + fl, y + fl * 0.7], fill=(255, 130, 40))
    d.ellipse([x - fl * 0.55, y - fl * 1.7, x + fl * 0.55, y + fl * 0.4], fill=(255, 215, 120))


# ------------------------------------------------------------------ title / outro: heroine on the hill
class CastleHero(Castle):
    def __init__(self, W, H, k, hero_x=0.5):
        super().__init__(W, H, k)
        self.hero_x = hero_x
        rnd = random.Random(17)
        self.birds = [(rnd.uniform(0, 1), rnd.uniform(0.08, 0.3), rnd.uniform(0.02, 0.05), rnd.uniform(0, 6.28)) for _ in range(7)]

    def frame(self, t, dur):
        W, H, k = self.W, self.H, self.k
        fr = super().frame(t, dur)
        d = ImageDraw.Draw(fr)
        for x0, y0, sp, ph in self.birds:  # distant birds
            x = ((x0 + t * sp) % 1.2 - 0.1) * W
            y = (y0 + 0.01 * math.sin(t * 0.8 + ph)) * H
            wing = math.sin(t * 7 + ph) * 8 * k
            d.line([(x - 12 * k, y + wing * 0.5), (x, y - abs(wing) * 0.2), (x + 12 * k, y + wing * 0.5)], fill=(14, 12, 24), width=max(2, int(2.5 * k)))
        # heroine standing on a rock ledge, cloak and braid in the wind
        h = H * 0.36
        gx, gy = W * self.hero_x, H * 0.93
        c = Canvas(int(h * 1.6), int(h * 1.35))
        ox, oy = c.w * 0.5, h * 1.1
        wind = 0.55 + 0.3 * math.sin(t * 0.9)
        pose = {**chars.idle_pose(t), "arm_f": (0.1, -0.2), "arm_b": (-0.05, -0.2), "head": -0.05}
        c.ellipse(ox - h * 0.5, oy - h * 0.02, ox + h * 0.5, oy + h * 0.25, (8, 7, 14, 255))
        chars.draw(c, "heroine", ox, oy, h, pose, t=t, facing=1, light=0.62, wind=wind)
        blit(fr, c.done(), gx - ox, gy - oy)
        return fr


# ------------------------------------------------------------------ salt mines: prisoner swinging a pickaxe
class MinesChar(Scene):
    def __init__(self, W, H, k):
        self.W, self.H, self.k = W, H, k
        self.bg = vgrad(W, H, [(0, (14, 12, 14)), (0.6, (38, 32, 32)), (1, (16, 14, 14))])
        rnd = random.Random(4)
        c = Canvas(W, H)
        for _ in range(60):
            x, y, r = rnd.uniform(0, W), rnd.uniform(0, H * 0.8), rnd.uniform(40, 150) * k
            g = rnd.randint(20, 46)
            c.ellipse(x - r, y - r * 0.7, x + r, y + r * 0.7, (g + 6, g, g - 4, 120))
        for _ in range(40):  # salt veins
            x, y = rnd.uniform(W * 0.45, W), rnd.uniform(H * 0.15, H * 0.8)
            c.line([(x, y), (x + rnd.uniform(-60, 60) * k, y + rnd.uniform(20, 80) * k)], (190, 190, 200, 70), rnd.uniform(1.5, 4) * k)
        self.rock = c.done().filter(ImageFilter.GaussianBlur(6 * k))
        c = Canvas(W, H)
        for i in range(26):
            x = rnd.uniform(0, W)
            wd, ln = rnd.uniform(18, 60) * k, rnd.uniform(0.08, 0.3) * H
            c.poly([(x - wd, 0), (x + wd, 0), (x + rnd.uniform(-8, 8) * k, ln)], (6, 5, 7, 255))
        c.rect(0, 0, W, 0.04 * H, (6, 5, 7, 255))
        c.poly([(0, H * 0.9), (W, H * 0.9), (W, H), (0, H)], (8, 7, 9, 255))
        self.fore = c.done()
        self.glow = glow(int(H * 1.1), (255, 170, 80), 0.75, 2.0)
        self.crystals = [(rnd.uniform(0, W), H * rnd.uniform(0.92, 0.99), rnd.uniform(1.5, 3.5), rnd.uniform(0, 6.28)) for _ in range(40)]
        self.dust = Particles(60, W, H, k, color=(255, 215, 150), speed=(4, 14), size=(1.2, 3), seed=12, rise=False)

    def frame(self, t, dur):
        W, H, k = self.W, self.H, self.k
        p = min(t / max(dur, 1), 1)
        fr = self.bg.copy()
        fr.paste(self.rock, (0, 0), self.rock)
        ang = 0.14 * math.sin(t * 1.4)
        px, py, ln = W * 0.72, H * 0.02, H * 0.3
        lx, ly = px + math.sin(ang) * ln, py + math.cos(ang) * ln
        paste_center(fr, self.glow, lx, ly, 0.85 + 0.15 * math.sin(t * 11) * math.sin(t * 3.1))
        fr.paste(self.fore, (0, 0), self.fore)
        d = ImageDraw.Draw(fr)
        d.line([(px, py), (lx, ly)], fill=(60, 50, 44), width=max(2, int(3 * k)))
        d.rectangle([lx - 9 * k, ly, lx + 9 * k, ly + 24 * k], fill=(255, 205, 120))
        d.rectangle([lx - 12 * k, ly - 5 * k, lx + 12 * k, ly], fill=(40, 34, 30))
        for x, y, r, ph in self.crystals:
            b = 0.25 + 0.75 * max(0, math.sin(t * 2.1 + ph)) ** 3
            col = tuple(int(30 + 225 * b) for _ in range(3))
            rr = r * k * (0.6 + 0.8 * b)
            d.polygon([(x, y - rr * 2), (x + rr, y), (x, y + rr), (x - rr, y)], fill=col)
        self.dust.draw(d, t, 0.8, (30, 26, 26))
        ground = H * 0.93
        # guard on patrol, deep in shadow
        gx = W * (0.86 + 0.04 * math.sin(t * 0.5))
        c = Canvas(int(H * 0.5), int(H * 0.5))
        gh = H * 0.4
        chars.draw(c, "soldier", c.w * 0.5, c.h * 0.97, gh, {**chars.walk_pose(t * 2.2, 0.3), "arm_f": (0.1, -0.1)}, t=t, facing=-1 if math.cos(t * 0.5) > 0 else 1, light=0.32)
        blit(fr, c.done(), gx - c.w / 2, ground - c.h * 0.97)
        # prisoner swinging the pickaxe at the wall
        T = 1.8
        u = (t % T) / T
        raise_ = smooth(u / 0.62)
        strike = smooth((u - 0.62) / 0.1)
        recov = smooth((u - 0.8) / 0.2)
        sw = raise_ * (1 - strike) + strike * 0.0
        a1 = lerp(0.35, 2.7, raise_) if u < 0.62 else lerp(2.7, 1.45, strike) if u < 0.8 else lerp(1.45, 0.35, recov)
        lean = 0.04 + 0.28 * (strike if u < 0.8 else 1 - recov)
        ph = chars.PRESETS["prisoner"]
        hh = H * 0.5
        c = Canvas(int(hh * 1.5), int(hh * 1.2))
        ox, oy = c.w * 0.35, hh * 1.05
        pose = {**chars.idle_pose(t, 0.004), "lean": lean, "crouch": 0.15 + 0.1 * strike, "arm_f": (a1, 0.15), "arm_b": (a1 - 0.1, 0.2),
                "prop_f": "pickaxe", "prop_f_ang": 0.25, "look_down": False, "brow": 0.2}
        out = chars.draw(c, "prisoner", ox, oy, hh, pose, t=t, facing=1, light=0.9)
        hx, hy = W * 0.28 - ox, ground - oy
        d.ellipse([W * 0.28 - hh * 0.22, ground - 8 * k, W * 0.28 + hh * 0.22, ground + 12 * k], fill=(8, 7, 9))
        blit(fr, c.done(), hx, hy)
        if 0.62 <= u < 0.95:  # salt chips fly off the wall
            tip = out.get("tip_f", (ox + hh * 0.5, oy - hh * 0.5))
            sx, sy = hx + tip[0], hy + tip[1]
            since = (u - 0.62) * T
            rnd = random.Random(int(t / T) * 7 + 3)
            for _ in range(16):
                a, sp = rnd.uniform(-2.6, -0.5), rnd.uniform(90, 340) * k
                x = sx + math.cos(a) * sp * since
                y = sy + math.sin(a) * sp * since + 700 * k * since * since
                r = rnd.uniform(1.8, 4.2) * k * max(0.2, 1 - since / 0.6)
                d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=(236, 236, 244))
            paste_center(fr, glow(int(90 * k), (255, 240, 220), 0.7, 2.0), sx, sy, max(0, 1 - since / 0.2))
        shake = 3 * k * math.sin(t * 60) * (1 if 0.62 <= u < 0.7 else 0)
        return zoom(fr, 1.0 + 0.04 * p, 0.35 + shake / W, 0.65)


# ------------------------------------------------------------------ torch-lit hall: the Crown Prince's offer
class Hall(Scene):
    def __init__(self, W, H, k):
        self.W, self.H, self.k = W, H, k
        self.bg = vgrad(W, H, [(0, (12, 12, 22)), (0.7, (34, 30, 44)), (1, (22, 18, 22))])
        c = Canvas(W, H)
        floor_y = H * 0.84
        for i in range(7):  # stone pillars and arches
            x = W * (0.04 + i * 0.16)
            c.rect(x - 34 * k, 0, x + 34 * k, floor_y, (22, 22, 36, 255))
            c.rect(x - 34 * k, 0, x - 24 * k, floor_y, (40, 40, 60, 255))
            if i < 6:
                c.ellipse(x + 40 * k, H * 0.06, x + W * 0.16 - 40 * k, H * 0.5, (44, 52, 90, 255))
                c.ellipse(x + 62 * k, H * 0.1, x + W * 0.16 - 62 * k, H * 0.5, (14, 16, 34, 255))
        c.poly([(0, floor_y), (W, floor_y), (W, H), (0, H)], (28, 24, 30, 255))
        for i in range(1, 9):
            y = floor_y + (H - floor_y) * (i / 8) ** 1.6
            c.line([(0, y), (W, y)], (46, 40, 48, 255), 2 * k)
        self.layer = c.done()
        self.torches = [(W * (0.04 + i * 0.16) + 40 * k, H * 0.42) for i in range(7) if i % 2 == 0]
        self.beams = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(self.beams)
        for i in (1, 3):
            x = W * (0.04 + i * 0.16) + 0.08 * W
            bd.polygon([(x - 40 * k, H * 0.15), (x + 40 * k, H * 0.15), (x + 230 * k, floor_y + 40 * k), (x + 40 * k, floor_y + 40 * k)], fill=(150, 170, 255, 34))
        self.beams = self.beams.filter(ImageFilter.GaussianBlur(14 * k))
        self.tglow = glow(int(H * 0.8), (255, 160, 80), 0.6, 2.0)
        self.dust = Particles(50, W, H, k, color=(220, 220, 255), speed=(3, 9), size=(1, 2.4), seed=33, rise=False)

    def frame(self, t, dur):
        W, H, k = self.W, self.H, self.k
        p = min(t / max(dur, 1), 1)
        fr = self.bg.copy()
        fr.paste(self.layer, (0, 0), self.layer)
        fr.paste(self.beams, (0, 0), self.beams)
        d = ImageDraw.Draw(fr)
        for i, (tx, ty) in enumerate(self.torches):
            paste_center(fr, self.tglow, tx, ty, 0.75 + 0.25 * math.sin(t * 9 + i) * math.sin(t * 4.3 + i))
            d.line([(tx, ty), (tx, ty + 70 * k)], fill=(70, 50, 36), width=max(2, int(6 * k)))
            flame(d, tx, ty, k, t, i)
        self.dust.draw(d, t, 0.6, (30, 28, 40))
        floor_y = H * 0.9
        hh = H * 0.56
        # the prisoner listens, head bowed then raised
        c = Canvas(int(hh * 1.5), int(hh * 1.2))
        ox, oy = c.w * 0.5, hh * 1.05
        look = smooth((t - 3.0) / 1.2)
        pose = {**chars.idle_pose(t, 0.005), "lean": 0.12 * (1 - look), "head": 0.22 * (1 - look), "arm_f": (0.08, -0.2), "arm_b": (-0.08, -0.2), "look_down": look < 0.5}
        chars.draw(c, "prisoner", ox, oy, hh, pose, t=t, facing=1, light=0.95)
        d.ellipse([W * 0.37 - hh * 0.22, floor_y - 8 * k, W * 0.37 + hh * 0.22, floor_y + 12 * k], fill=(14, 12, 16))
        blit(fr, c.done(), W * 0.37 - ox, floor_y - oy)
        # the prince holds out a scroll and speaks
        c = Canvas(int(hh * 1.5), int(hh * 1.2))
        ox, oy = c.w * 0.5, hh * 1.05
        offer = 0.12 * math.sin(t * 1.3)
        pose = {**chars.idle_pose(t, 0.005), "arm_f": (1.25 + offer, 0.1), "arm_b": (-0.08, -0.3), "prop_f": "scroll", "mouth": 0.5 + 0.5 * math.sin(t * 9) ** 2 if int(t * 0.8) % 3 != 2 else 0.0, "head": 0.04}
        chars.draw(c, "prince", ox, oy, hh, pose, t=t, facing=-1, light=1.0, wind=0.2)
        d.ellipse([W * 0.63 - hh * 0.22, floor_y - 8 * k, W * 0.63 + hh * 0.22, floor_y + 12 * k], fill=(14, 12, 16))
        blit(fr, c.done(), W * 0.63 - ox, floor_y - oy)
        return zoom(fr, 1.0 + 0.06 * p, 0.5, 0.6)


# ------------------------------------------------------------------ arena: a real duel
class ArenaChar(Scene):
    def __init__(self, W, H, k):
        self.W, self.H, self.k = W, H, k
        self.sky = vgrad(W, H, [(0, (30, 22, 50)), (0.5, (140, 70, 80)), (0.7, (220, 140, 90)), (1, (60, 36, 40))])
        self.stars = twinkle_stars(40, W, H, 2, 0.3)
        c = Canvas(W, H)
        c.poly([(0, H * 0.6), (W, H * 0.6), (W, H), (0, H)], (22, 16, 24, 255))
        self.stands = c.done()
        c = Canvas(W, H)
        c.poly([(0, H * 0.82), (W, H * 0.82), (W, H), (0, H)], (118, 82, 60, 255))
        c.ellipse(W * 0.12, H * 0.82, W * 0.88, H * 1.08, (140, 102, 76, 255))
        self.floor = c.done()
        self.banners = [(W * f, H * 0.04, (150, 40, 50) if i % 2 else (210, 160, 70)) for i, f in enumerate([0.1, 0.26, 0.42, 0.58, 0.74, 0.9])]
        self.glow = glow(int(H * 0.7), (255, 200, 140), 0.5, 2.4)
        self.embers = Particles(40, W, H, k, seed=21)
        rnd = random.Random(2)
        self.crowd = [(rnd.uniform(0, W), H * rnd.uniform(0.6, 0.7), rnd.uniform(0, 6.28), rnd.randint(0, 2)) for _ in range(60)]
        self.crowd_cols = [(120, 70, 70), (70, 80, 120), (110, 100, 60)]

    def frame(self, t, dur):
        W, H, k = self.W, self.H, self.k
        p = min(t / max(dur, 1), 1)
        fr = self.sky.copy()
        d = ImageDraw.Draw(fr)
        draw_stars(d, self.stars, t, k)
        paste_center(fr, self.glow, W * 0.5, H * 0.55)
        for i, (bx, by, col) in enumerate(self.banners):
            d.line([(bx, by), (bx, by + H * 0.4)], fill=(20, 16, 20), width=max(2, int(5 * k)))
            wave = math.sin(t * 2.2 + i) * 14 * k
            d.polygon([(bx, by + 10 * k), (bx + 90 * k + wave, by + 40 * k), (bx + 70 * k + wave, by + 150 * k), (bx, by + 170 * k)], fill=col)
        fr.paste(self.stands, (0, 0), self.stands)
        for x, y, ph, ci in self.crowd:  # cheering spectators
            up = max(0, math.sin(t * 4 + ph))
            yy = y - up * 14 * k
            col = self.crowd_cols[ci]
            d.rectangle([x - 14 * k, yy + 12 * k, x + 14 * k, yy + 70 * k], fill=tuple(int(c * 0.35) for c in col))
            d.ellipse([x - 12 * k, yy - 12 * k, x + 12 * k, yy + 12 * k], fill=(120, 90, 80))
            d.line([(x - 12 * k, yy + 18 * k), (x - 22 * k, yy - up * 26 * k + 4 * k)], fill=(120, 90, 80), width=max(2, int(5 * k)))
            d.line([(x + 12 * k, yy + 18 * k), (x + 22 * k, yy - up * 26 * k + 4 * k)], fill=(120, 90, 80), width=max(2, int(5 * k)))
        fr.paste(self.floor, (0, 0), self.floor)
        # choreography: soldier winds up, strikes, heroine blocks, counters
        T = 3.2
        u = (t % T) / T
        wind_up = smooth(u / 0.18)
        strike = smooth((u - 0.2) / 0.06)
        retreat = smooth((u - 0.32) / 0.12)
        counter = smooth((u - 0.5) / 0.08)
        recover = smooth((u - 0.7) / 0.25)
        s_a1 = lerp(0.6, 2.6, wind_up) if u < 0.2 else lerp(2.6, 1.2, strike) if u < 0.5 else lerp(1.2, 1.5, smooth((u - 0.5) / 0.1)) if u < 0.7 else lerp(1.5, 0.6, recover)
        h_block = strike * (1 - retreat)
        h_a1 = lerp(0.9, 1.6, h_block) if u < 0.5 else lerp(1.0, 1.9, counter) if u < 0.7 else lerp(1.9, 0.9, recover)
        hero_x = W * (0.38 + 0.04 * counter * (1 - recover) - 0.02 * strike * (1 - retreat))
        sold_x = W * (0.64 - 0.03 * counter * (1 - recover) + 0.025 * retreat * (1 - recover))
        ground = H * 0.93
        hh = H * 0.5
        out = {}
        for who, x, facing, pose in (
            ("heroine", hero_x, 1, {**chars.idle_pose(t, 0.006), "crouch": 0.28 * h_block + 0.12, "lean": 0.16 + 0.15 * counter * (1 - recover), "arm_f": (h_a1, 0.2),
                                    "arm_b": (h_a1 - 0.25, 0.3), "prop_f": "dagger", "prop_f_ang": 0.3, "prop_b": "dagger", "prop_b_ang": 0.3, "brow": 0.3}),
            ("soldier", sold_x, -1, {**chars.idle_pose(t, 0.006), "lean": 0.05 + 0.2 * strike * (1 - retreat), "arm_f": (s_a1, 0.15), "arm_b": (s_a1 - 0.1, 0.25),
                                     "prop_f": "sword", "prop_f_ang": 0.2, "mouth": 0.6 if u < 0.2 else 0.0}),
        ):
            c = Canvas(int(hh * 1.6), int(hh * 1.2))
            ox, oy = c.w * 0.5, hh * 1.05
            out[who] = (chars.draw(c, who, ox, oy, hh, pose, t=t, facing=facing, light=1.05), x - ox, ground - oy)
            d.ellipse([x - hh * 0.24, ground - 8 * k, x + hh * 0.24, ground + 12 * k], fill=(90, 62, 48))
            blit(fr, c.done(), x - ox, ground - oy)
        # sparks where the blades meet
        for (t0, t1) in ((0.26, 0.46), (0.6, 0.8)):
            if t0 <= u < t1:
                hx = out["heroine"][1] + out["heroine"][0].get("tip_f", (0, 0))[0]
                hy = out["heroine"][2] + out["heroine"][0].get("tip_f", (0, 0))[1]
                sx = out["soldier"][1] + out["soldier"][0].get("tip_f", (0, 0))[0]
                sy = out["soldier"][2] + out["soldier"][0].get("tip_f", (0, 0))[1]
                cx, cy = (hx + sx) / 2 if t0 < 0.5 else hx, (hy + sy) / 2 if t0 < 0.5 else hy
                since = (u - t0) * T
                rnd = random.Random(int(t / T) * 11 + int(t0 * 10))
                for _ in range(20):
                    a, sp = rnd.uniform(-math.pi, 0), rnd.uniform(140, 460) * k
                    x = cx + math.cos(a) * sp * since
                    y = cy + math.sin(a) * sp * since + 650 * k * since * since
                    f = max(0.0, 1 - since / 0.45)
                    r = 3.2 * k * f
                    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, int(190 + 60 * f), int(90 + 80 * f)))
                paste_center(fr, glow(int(220 * k), (255, 220, 160), 0.9, 2.0), cx, cy, max(0, 1 - since / 0.2))
        self.embers.draw(d, t, 0.9, (80, 50, 50))
        shake = 6 * k * math.sin(t * 70) * (1 if 0.26 <= u < 0.31 or 0.6 <= u < 0.65 else 0)
        return zoom(fr, 1.0 + 0.04 * p, 0.5 + shake / W, 0.7)


# ------------------------------------------------------------------ corridor: something is watching
class Corridor(Scene):
    def __init__(self, W, H, k):
        self.W, self.H, self.k = W, H, k
        self.bg = vgrad(W, H, [(0, (6, 6, 12)), (0.8, (20, 20, 30)), (1, (10, 10, 14))])
        c = Canvas(W, H)
        floor_y = H * 0.86
        for i in range(10):  # stone blocks
            for j in range(7):
                x = i * W / 9 - (j % 2) * W / 18
                y = j * floor_y / 7
                c.rect(x + 3, y + 3, x + W / 9 - 3, y + floor_y / 7 - 3, (28, 28, 40, 255))
        c.poly([(0, floor_y), (W, floor_y), (W, H), (0, H)], (14, 14, 20, 255))
        c.line([(0, floor_y), (W, floor_y)], (40, 40, 56, 255), 3 * k)
        door_x, door_w = W * 0.8, W * 0.12
        c.rect(door_x - door_w / 2, H * 0.2, door_x + door_w / 2, floor_y, (4, 4, 8, 255))
        c.ellipse(door_x - door_w / 2, H * 0.12, door_x + door_w / 2, H * 0.3, (4, 4, 8, 255))
        c.line([(door_x - door_w / 2, H * 0.21), (door_x - door_w / 2, floor_y)], (60, 60, 84, 255), 4 * k)
        c.line([(door_x + door_w / 2, H * 0.21), (door_x + door_w / 2, floor_y)], (60, 60, 84, 255), 4 * k)
        self.layer = c.done()
        c = Canvas(W, H)
        for fx in (0.015, 0.66):  # foreground pillars (kept clear of the heroine's path)
            c.rect(W * fx - 50 * k, 0, W * fx + 50 * k, H, (4, 4, 8, 255))
        self.fore = c.done()
        self.tglow = glow(int(H * 1.5), (255, 160, 80), 0.7, 1.8)
        self.dust = Particles(40, W, H, k, color=(255, 200, 140), speed=(3, 9), size=(1, 2.4), seed=44, rise=False)
        self.door = (door_x, floor_y)

    def frame(self, t, dur):
        W, H, k = self.W, self.H, self.k
        p = min(t / max(dur, 1), 1)
        fr = self.bg.copy()
        fr.paste(self.layer, (0, 0), self.layer)
        d = ImageDraw.Draw(fr)
        floor_y = H * 0.9
        hh = H * 0.52
        walk_end = 0.55
        wp = min(p / walk_end, 1.0)
        x = W * (0.1 + 0.3 * smooth(wp))
        walking = p < walk_end
        c = Canvas(int(hh * 1.6), int(hh * 1.2))
        ox, oy = c.w * 0.4, hh * 1.05
        pose = {**(chars.walk_pose(t * 4.2, 0.45) if walking else chars.idle_pose(t)), "prop_f": "torch", "prop_f_ang": 0.1,
                "arm_f": (1.05, 0.25) if walking else (1.25, 0.2), "head": 0.0 if walking else 0.12, "brow": 0.0 if walking else -0.5}
        out = chars.draw(c, "heroine", ox, oy, hh, pose, t=t, facing=1, light=1.0, wind=0.1)
        tip = out.get("tip_f", (ox, oy - hh * 0.5))
        tx, ty = x - ox + tip[0], floor_y - oy + tip[1]
        # torchlight on the walls, then the figure in the doorway
        paste_center(fr, self.tglow, tx, ty, 0.8 + 0.2 * math.sin(t * 13) * math.sin(t * 5))
        dx, dfloor = self.door
        appear = smooth((p - 0.38) / 0.12)
        if appear > 0:
            sh = Canvas(int(H * 0.5), int(H * 0.7))
            sw = math.sin(t * 1.3) * 4
            sh.poly([(sh.w / 2 - 40 + sw, sh.h * 0.98), (sh.w / 2 - 22, sh.h * 0.3), (sh.w / 2, sh.h * 0.12), (sh.w / 2 + 22, sh.h * 0.3), (sh.w / 2 + 40 - sw, sh.h * 0.98)], (0, 0, 0, 255))
            sh.ellipse(sh.w / 2 - 26, sh.h * 0.05, sh.w / 2 + 26, sh.h * 0.2, (0, 0, 0, 255))
            for sgn in (-1, 1):
                sh.line([(sh.w / 2 + sgn * 22, sh.h * 0.32), (sh.w / 2 + sgn * (50 + 6 * math.sin(t * 2)), sh.h * 0.62)], (0, 0, 0, 255), 12)
            img = sh.done()
            a = img.getchannel("A").point(lambda v: int(v * appear))
            fr.paste(Image.new("RGB", img.size, (0, 0, 0)), (int(dx - img.width / 2), int(dfloor - img.height)), a)
            blink = 0.2 if (t % 2.6) < 0.15 else 1.0
            ey = dfloor - img.height + img.height * 0.125
            for ex in (dx - 10 * k, dx + 10 * k):
                paste_center(fr, glow(int(40 * k), (255, 70, 60), 0.9, 1.6), ex, ey, appear)
                d.ellipse([ex - 4 * k, ey - 3 * k * blink, ex + 4 * k, ey + 3 * k * blink], fill=(255, int(120 + 80 * appear), 90))
        d.ellipse([x - hh * 0.22, floor_y - 8 * k, x + hh * 0.22, floor_y + 12 * k], fill=(8, 8, 12))
        blit(fr, c.done(), x - ox, floor_y - oy)
        fr.paste(self.fore, (0, 0), self.fore)
        self.dust.draw(d, t, 0.7, (14, 14, 20))
        return zoom(fr, 1.0 + 0.05 * p, 0.45, 0.65)

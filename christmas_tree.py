"""ASCII Christmas Tree - a rotating 3D point-cloud tree drawn with ASCII characters.

Timeline: snow -> tree grows from the ground -> gold garland -> baubles
-> twinkling lights -> presents drop in -> star -> MERRY CHRISTMAS.

Run:   python christmas_tree.py
Keys:  Space pause | R restart | S screenshot | Esc quit
Test:  python christmas_tree.py --snapshot 18 out.png   (render one frame at t=18s)

Needs: pip install numpy pygame-ce
"""
import math
import sys
import time

import numpy as np
import pygame

TAU = math.tau

# ---------------------------------------------------------------- layout
COLS, ROWS = 100, 62
CW, CH, FONT_PX = 9, 14, 15
HUD_H = 60
W, H = COLS * CW, ROWS * CH + HUD_H
FPS = 30

SCALE = 300.0            # pixels per world unit
CX = COLS / 2            # screen column of the tree axis
BASE_ROW = 50            # screen row of world origin
PITCH = 0.18             # camera tilt (radians, looking slightly down)
SPIN = math.radians(18)  # rotation speed, rad/s

# ---------------------------------------------------------------- world
GROUND = 0.0
Y0, Y1 = 0.22, 1.95      # foliage bottom / top

T_GROW = (0.8, 6.5)
T_GARLAND = (6.5, 8.5)
T_BAUBLE = (8.5, 10.5)
T_LIGHTS = (10.0, 12.0)
T_GIFTS = (11.0, 13.0)
T_STAR = 13.0
T_MSG = 14.0
MESSAGE = "M E R R Y   C H R I S T M A S   2 0 2 6"

RAMP = " .,:;-~=+vxX%&#W@"
LIGHT_CHARS = "oO*@"

GREEN_BOX = (0.15, 0.62, 0.28)
RED = (0.92, 0.12, 0.15)
GOLD = (1.0, 0.78, 0.25)
SILVER = (0.82, 0.85, 0.92)
WHITE = (0.95, 0.97, 1.0)
BROWN = (0.45, 0.27, 0.12)
BLUE_BOX = (0.22, 0.38, 0.95)
WARM = (1.0, 0.85, 0.45)
PARTY = [(1.0, 0.3, 0.3), (0.35, 0.6, 1.0), (1.0, 0.9, 0.3), (0.4, 1.0, 0.5), (1.0, 0.45, 0.9)]

DIFFUSE, SHINY, LIGHT = 0, 1, 2

DIM, ACCENT, SIGN = (96, 104, 122), (255, 196, 90), (176, 168, 196)
BG = (8, 10, 18)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def envelope(y):
    u = np.clip((np.asarray(y) - Y0) / (Y1 - Y0), 0, 1)
    return 0.80 * (1 - u) ** 0.92 + 0.02


def grow_time(y):
    return T_GROW[0] + (T_GROW[1] - T_GROW[0]) * np.clip((y - GROUND) / (Y1 - GROUND), 0, 1)


def fib_sphere(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = math.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1)


class Parts:
    """Accumulates point-cloud parts, then freezes them into flat arrays."""

    def __init__(self):
        self.chunks = []

    def add(self, pos, nrm, col, kind, t0, phase=None, fall=0.0, bonus=0.0):
        n = len(pos)
        col = np.broadcast_to(np.asarray(col, float), (n, 3))
        self.chunks.append(dict(
            pos=np.asarray(pos, float), nrm=unit(np.asarray(nrm, float)), col=col,
            kind=np.full(n, kind), t0=np.broadcast_to(np.asarray(t0, float), (n,)),
            phase=np.zeros(n) if phase is None else np.asarray(phase, float),
            fall=np.full(n, fall), bonus=np.full(n, bonus)))

    def freeze(self):
        return {k: np.concatenate([c[k] for c in self.chunks]) for k in self.chunks[0]}


def build():
    rng = np.random.default_rng(7)
    q = Parts()

    # trunk
    m = 1800
    a = rng.random(m) * TAU
    y = rng.random(m) * (Y0 + 0.25)
    radial = np.stack([np.cos(a), np.zeros(m), np.sin(a)], 1)
    q.add(radial * 0.07 + np.stack([np.zeros(m), y, np.zeros(m)], 1), radial,
          np.array(BROWN) * (0.8 + 0.3 * rng.random((m, 1))), DIFFUSE, 0.4 + y)

    # needles: whorls of drooping branches, denser and longer at the bottom
    for i, yy in enumerate(np.linspace(Y0 + 0.02, Y1 - 0.06, 26)):
        u = (yy - Y0) / (Y1 - Y0)
        R = envelope(yy) + 0.05
        nb = int(6 + 12 * (1 - u))
        for b in range(nb):
            a = TAU * (b + 0.5 * rng.random()) / nb + i * 0.77
            L = R * rng.uniform(0.85, 1.08)
            n = int(25 + 270 * L)
            s = rng.random(n) ** 0.65                       # 0 trunk .. 1 tip
            d = np.array([np.cos(a), 0, np.sin(a)])
            side = np.array([-np.sin(a), 0, np.cos(a)])
            spread = (0.025 + 0.09 * s) * rng.normal(0, 1, n)
            sl = s * L
            p = d * sl[:, None] + side * spread[:, None]
            p[:, 1] = yy + 0.06 * sl - 0.20 * sl ** 2 + 0.012 * rng.normal(0, 1, n)
            nrm = unit(d * 0.75 + np.array([0, 0.55, 0]) + 0.3 * rng.normal(0, 1, (n, 3)))
            snow = (s > 0.5) & (rng.random(n) < 0.06 * s) & (nrm[:, 1] > 0.5)
            green = np.array([0.10, 0.48, 0.18]) + np.array([0.12, 0.38, 0.14]) * rng.random((n, 1))
            col = np.where(snow[:, None], WHITE, green)
            q.add(p, nrm, col, DIFFUSE, grow_time(p[:, 1]) + 0.5 * s)

    # tinsel garland: a gold spiral drooping in swags
    u = np.linspace(0, 1, 2600)
    turns = 3.6
    yg = Y0 + 0.15 + (Y1 - Y0 - 0.45) * u
    ag = TAU * turns * u + 0.9
    swag = -0.07 * np.abs(np.sin(ag * 2.5))
    rg = envelope(yg) + 0.07
    line = np.stack([np.cos(ag) * rg, yg + swag, np.sin(ag) * rg], 1)
    nrm = np.stack([np.cos(ag), np.full_like(u, 0.3), np.sin(ag)], 1)
    for _ in range(4):
        q.add(line + 0.016 * rng.normal(0, 1, line.shape), nrm + 0.6 * rng.normal(0, 1, nrm.shape),
              GOLD, SHINY, T_GARLAND[0] + u * (T_GARLAND[1] - T_GARLAND[0]), bonus=0.02)

    # baubles: mostly red, some gold and silver
    sphere = fib_sphere(160)
    for k in range(52):
        yb = rng.uniform(Y0 + 0.08, Y1 - 0.2)
        ab = rng.random() * TAU
        rb = envelope(yb) * 0.95 + 0.04
        c = np.array([np.cos(ab) * rb, yb - 0.05, np.sin(ab) * rb])
        rad = rng.uniform(0.035, 0.05)
        col = [RED, GOLD, SILVER][rng.choice(3, p=[0.6, 0.25, 0.15])]
        ub = (yb - Y0) / (Y1 - Y0)
        q.add(c + sphere * rad, sphere, col, SHINY,
              T_BAUBLE[0] + ub * (T_BAUBLE[1] - T_BAUBLE[0]) + 0.3 * rng.random(), fall=0.3, bonus=0.03)

    # fairy lights
    n = 170
    yl = rng.uniform(Y0 + 0.02, Y1 - 0.08, n)
    al = rng.random(n) * TAU
    rl = envelope(yl) + 0.03
    pos = np.stack([np.cos(al) * rl, yl - 0.02, np.sin(al) * rl], 1)
    nrm = np.stack([np.cos(al), np.full(n, 0.3), np.sin(al)], 1)
    party = np.array(PARTY)[rng.integers(0, len(PARTY), n)]
    col = np.where((rng.random(n) < 0.8)[:, None], WARM, party)
    ul = (yl - Y0) / (Y1 - Y0)
    q.add(pos, nrm, col, LIGHT, T_LIGHTS[0] + ul * (T_LIGHTS[1] - T_LIGHTS[0]),
          phase=rng.random(n) * TAU, bonus=0.05)

    # presents: boxes with a crossed ribbon and a bow
    gifts = [(0.3, 1.02, 0.30, 0.24, 0.28, 0.4, RED, GOLD),
             (1.5, 1.08, 0.26, 0.30, 0.26, 1.0, GOLD, RED),
             (2.6, 1.00, 0.34, 0.18, 0.26, 1.0, GREEN_BOX, RED),
             (3.7, 1.08, 0.24, 0.26, 0.24, 0.3, BLUE_BOX, GOLD),
             (4.7, 1.02, 0.30, 0.22, 0.30, 0.1, WHITE, RED),
             (5.6, 1.10, 0.22, 0.30, 0.22, 0.7, RED, WHITE)]
    loop = fib_sphere(80)
    for g, (ang, dist, w, h, d, rot, body, rib) in enumerate(gifts):
        areas = np.array([w * d, h * d, h * d, h * w, h * w])
        m = int(5000 * areas.sum())
        face = rng.choice(5, m, p=areas / areas.sum())
        fa, fb = rng.random(m) - 0.5, rng.random(m) - 0.5
        lx = np.select([face == 0, face == 1, face == 2], [fa * w, np.full(m, w / 2), np.full(m, -w / 2)], fa * w)
        ly = np.where(face == 0, h, (fb + 0.5) * h)
        lz = np.select([face == 0, face <= 2, face == 3], [fb * d, fa * d, np.full(m, d / 2)], np.full(m, -d / 2))
        nl = np.array([[0, 1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1.0]])[face]
        on_x, on_z = np.abs(lx) < 0.022, np.abs(lz) < 0.022
        ribbon = np.select([face == 0, face <= 2], [on_x | on_z, on_z], on_x)
        col = np.where(ribbon[:, None], rib, body)
        local = np.stack([lx, ly, lz], 1)
        # bow: two small loops on top
        bow = np.concatenate([loop * 0.035 + [0.035, h + 0.025, 0], loop * 0.035 + [-0.035, h + 0.025, 0]])
        local = np.concatenate([local, bow])
        nl = np.concatenate([nl, loop, loop])
        col = np.concatenate([col, np.broadcast_to(rib, (len(bow), 3))])
        cr, sr = math.cos(rot), math.sin(rot)
        rotm = np.array([[cr, 0, -sr], [0, 1, 0], [sr, 0, cr]])
        centre = np.array([math.cos(ang) * dist, GROUND, math.sin(ang) * dist])
        t0 = T_GIFTS[0] + (T_GIFTS[1] - T_GIFTS[0]) * g / len(gifts)
        q.add(local @ rotm.T + centre, nl @ rotm.T, col, SHINY, t0, fall=1.6, bonus=0.01)

    return q.freeze()


# ---------------------------------------------------------------- scene
class Scene:
    def __init__(self):
        self.pts = build()
        rng = np.random.default_rng(11)
        self.top = np.array([0.0, Y1 + 0.06, 0.0])
        # snow (screen space)
        n = 380
        self.snow_x = rng.random(n) * COLS
        self.snow_y = rng.random(n) * ROWS
        self.snow_v = rng.uniform(1.5, 5.0, n)
        self.snow_p = rng.random(n) * TAU
        self.snow_c = np.array([ord(c) for c in rng.choice(list("++++..*"), n)])
        self.snow_b = rng.uniform(0.35, 1.0, n)
        self.snow_front = rng.random(n) < 0.12
        # ground dither pattern (mask is rebuilt each frame because the horizon follows the camera)
        self.rows = np.arange(ROWS)[:, None]
        self.cols = np.arange(COLS)[None, :]
        self.hsh = (np.sin(self.rows * 12.9898 + self.cols * 78.233) * 43758.5453) % 1.0
        self.ground_char = np.where(self.hsh > 0.5, ord("-"), ord(".")).ravel()
        L = np.array([-0.45, 0.55, 0.7])
        self.L = L / np.linalg.norm(L)
        Hv = self.L + np.array([0, 0, 1.0])
        self.Hv = Hv / np.linalg.norm(Hv)
        self.reset()
        self.reset_view()

    def reset(self):
        self.t = 0.0

    def reset_view(self):
        self.yaw = 0.0
        self.yaw_vel = SPIN
        self.pitch = PITCH
        self.scale = SCALE
        self.dragging = False

    # ---- mouse control
    def drag(self, dx, dy):
        """dx, dy in canvas pixels."""
        self.yaw -= dx * 0.008
        self.pitch = float(np.clip(self.pitch + dy * 0.004, -0.15, 0.85))
        self.yaw_vel = -dx * 0.008 * FPS            # fling speed when released

    def zoom(self, steps):
        self.scale = float(np.clip(self.scale * (1.12 ** steps), 160, 520))

    def update(self, dt):
        self.t += dt
        if not self.dragging:
            self.yaw_vel += (SPIN - self.yaw_vel) * min(1.0, dt * 1.2)   # ease back to auto-spin
            self.yaw += self.yaw_vel * dt
        self.snow_y += self.snow_v * dt
        self.snow_x += np.sin(self.t * 0.8 + self.snow_p) * 0.6 * dt
        wrap = self.snow_y >= ROWS
        self.snow_y[wrap] -= ROWS
        self.snow_x %= COLS

    def frame(self):
        """Returns char codes (ROWS*COLS), colours 0..1 (ROWS*COLS, 3), info dict."""
        t = self.t
        N = ROWS * COLS
        char = np.zeros(N, np.int32)
        col = np.zeros((N, 3))

        sc, pitch = self.scale, self.pitch
        cp, sp = math.cos(pitch), math.sin(pitch)
        # zoom around the middle of the tree (world y=1.0 stays at the default row)
        mid_row = BASE_ROW - 1.0 * math.cos(PITCH) * SCALE / CH
        base_row = mid_row + 1.0 * cp * sc / CH

        # ground: horizon = where a point 4 units behind the tree lands on screen
        horizon = base_row - 4.0 * sp * sc / CH
        depth = np.clip((self.rows - horizon) / max(ROWS - horizon, 1), 0, 1)
        gmask = (self.rows >= horizon) & (self.hsh < 0.25 + 0.55 * depth)
        g = np.broadcast_to(0.18 + 0.22 * depth, (ROWS, COLS))
        # soft shadow under the tree
        ex = (self.cols + 0.5 - CX) / (1.0 * sc / CW)
        ey = (self.rows + 0.5 - base_row) / max(1.0 * sp * sc / CH, 1.5)
        g = g * np.clip(0.35 + 0.65 * (ex ** 2 + ey ** 2), 0.35, 1.0)
        gmask, g = gmask.ravel(), g.ravel()
        char[gmask] = self.ground_char[gmask]
        col[gmask] = np.stack([g * 0.85, g * 0.9, g * 1.15], 1)[gmask]

        # shooting star every 9 s across the sky
        ph = (t % 9.0) / 1.1
        if ph < 1.0 and t > 3:
            k = int(t // 9)
            x0, y0 = 8 + (k * 37) % 50, 3 + (k * 5) % 8
            hx, hy = x0 + 40 * ph, y0 + 12 * ph
            for j in range(14):
                cx_, cy_ = int(hx - j * 1.0), int(hy - j * 0.3)
                if 0 <= cx_ < COLS and 0 <= cy_ < ROWS:
                    f = (1 - j / 14) * (1 - ph * 0.5)
                    char[cy_ * COLS + cx_] = ord("*" if j == 0 else ("=" if j < 4 else "-"))
                    col[cy_ * COLS + cx_] = np.array([1.0, 0.95, 0.8]) * f

        # background snow
        tw = 0.75 + 0.25 * np.sin(t * 4 + self.snow_p * 3)
        sidx = self.snow_y.astype(int) * COLS + self.snow_x.astype(int)
        back = ~self.snow_front
        char[sidx[back]] = self.snow_c[back]
        col[sidx[back]] = (self.snow_b * tw)[back, None] * np.array([0.9, 0.93, 1.0])

        # tree point cloud
        P = self.pts
        vis = t >= P["t0"]
        pos = P["pos"][vis].copy()
        if len(pos):
            age = t - P["t0"][vis]
            pos[:, 1] += P["fall"][vis] * np.clip(1 - age / 0.6, 0, 1) ** 2
            c, s = math.cos(self.yaw), math.sin(self.yaw)

            def cam(v):
                x = v[:, 0] * c + v[:, 2] * s
                z = -v[:, 0] * s + v[:, 2] * c
                return x, v[:, 1] * cp - z * sp, z * cp + v[:, 1] * sp

            x, ys, dpt = cam(pos)
            nx, ny, nd = cam(P["nrm"][vis])
            lam = nx * self.L[0] + ny * self.L[1] + nd * self.L[2]
            kind = P["kind"][vis]
            base = P["col"][vis]

            b = 0.28 + 0.72 * np.maximum(lam, 0)
            spec = np.maximum(nx * self.Hv[0] + ny * self.Hv[1] + nd * self.Hv[2], 0) ** 24
            b = np.where(kind == SHINY, 0.25 + 0.6 * np.maximum(lam, 0) + 0.9 * spec, b)
            twk = 0.5 + 0.5 * np.sin(t * 3.2 + P["phase"][vis] * 1.0 + np.sin(t * 1.3 + P["phase"][vis] * 2))
            b = np.where(kind == LIGHT, 0.55 + 0.45 * twk, b)
            b = np.clip(b, 0, 1)

            ci = np.clip((b * (len(RAMP) - 1)).astype(int), 1, len(RAMP) - 1)
            ramp = np.frombuffer(RAMP.encode(), np.uint8).astype(np.int32)
            lights = np.frombuffer(LIGHT_CHARS.encode(), np.uint8).astype(np.int32)
            ch = np.where(kind == LIGHT, lights[np.clip((twk * 4).astype(int), 0, 3)], ramp[ci])
            shade = np.where(kind == LIGHT, 0.45 + 0.65 * twk, 0.3 + 0.85 * b)
            rgb = np.clip(base * shade[:, None] + (kind == SHINY)[:, None] * spec[:, None] * 0.5, 0, 1)

            cc = np.floor(CX + x * sc / CW).astype(int)
            rr = np.floor(base_row - ys * sc / CH).astype(int)
            ok = (cc >= 0) & (cc < COLS) & (rr >= 0) & (rr < ROWS)
            dz = (dpt + P["bonus"][vis])[ok]
            order = np.argsort(dz, kind="stable")          # far -> near, near wins
            idx = (rr * COLS + cc)[ok][order]
            char[idx] = ch[ok][order]
            col[idx] = rgb[ok][order]

            # glow: lights that survived the z-buffer bleed colour into nearby cells
            owner = np.full(N, -1)
            owner[idx] = np.arange(len(idx))
            won = owner >= 0
            lit = np.zeros(N, bool)
            lit[won] = kind[ok][order][owner[won]] == LIGHT
            glow = np.zeros((ROWS, COLS, 3))
            glow.reshape(N, 3)[lit] = col[lit]
            blur = np.zeros_like(glow)
            for dy_ in range(-2, 3):
                for dx_ in range(-3, 4):
                    wgt = math.exp(-(dx_ * dx_ / 5.0 + dy_ * dy_ / 2.0))
                    blur += wgt * np.roll(np.roll(glow, dy_, 0), dx_, 1)
            blur = blur.reshape(N, 3) * 0.22
            col += blur
            halo = (char == 0) & (blur.max(1) > 0.10)
            char[halo] = ord(".")

        # star (billboard, always faces the camera)
        if t >= T_STAR:
            grow = min(1.0, (t - T_STAR) / 0.6)
            sr = base_row - (self.top[1] * cp) * sc / CH
            pulse = 0.8 + 0.2 * math.sin(t * 4)
            zf = sc / SCALE
            r_out, r_in = 62 * grow * zf, 26 * grow * zf
            # slowly turning rays
            for ray in range(8):
                a = ray * TAU / 8 + t * 0.4
                ln = (110 if ray % 2 == 0 else 70) * grow * zf * (0.85 + 0.15 * math.sin(t * 3 + ray))
                for step in range(int(r_out * 0.9), int(ln), 6):
                    cx_ = int(CX + math.sin(a) * step / CW)
                    cy_ = int(sr - math.cos(a) * step / CH)
                    if 0 <= cx_ < COLS and 0 <= cy_ < ROWS:
                        f = 0.75 * (1 - step / ln)
                        i_ = cy_ * COLS + cx_
                        if char[i_] == 0 or col[i_].max() < f:
                            char[i_] = ord(".") if step > ln * 0.6 else ord(":")
                            col[i_] = np.array([1.0, 0.85, 0.45]) * f
            for r in range(int(sr - 6 * zf - 1), int(sr + 7 * zf + 1)):
                for cidx in range(int(CX - 9 * zf - 1), int(CX + 9 * zf + 1)):
                    dx = (cidx + 0.5 - CX) * CW
                    dy = (sr - (r + 0.5)) * CH
                    d = math.hypot(dx, dy)
                    a = math.atan2(dx, dy)
                    k = abs(((a * 5 / TAU) % 1.0) - 0.5) * 2        # 1 at tips, 0 between
                    lim = r_in + (r_out - r_in) * k ** 2.2
                    if 0 <= r < ROWS and d <= lim:
                        core = d < r_in * 0.7
                        char[r * COLS + cidx] = ord("@" if core else ("#" if d < lim * 0.75 else "*"))
                        col[r * COLS + cidx] = np.array([1.0, 0.86 if core else 0.75, 0.35]) * pulse

        # foreground snow
        front = self.snow_front
        char[sidx[front]] = self.snow_c[front]
        col[sidx[front]] = (self.snow_b * tw)[front, None] * np.array([0.9, 0.93, 1.0])

        # message
        if t > T_MSG:
            row = ROWS - 4
            x0 = (COLS - len(MESSAGE)) // 2
            shown = min(len(MESSAGE), int((t - T_MSG) * 12))
            char[row * COLS + max(x0 - 3, 0): row * COLS + x0 + shown + 3] = 0
            tints = [RED, GOLD, GREEN_BOX]
            for i, chs in enumerate(MESSAGE[:shown]):
                if chs != " ":
                    tint = tints[(i // 2 + int(t * 1.5)) % 3]
                    char[row * COLS + x0 + i] = ord(chs)
                    col[row * COLS + x0 + i] = np.array(tint) * (0.85 + 0.25 * math.sin(t * 5 + i))

        info = dict(rotation=math.degrees(self.yaw) % 360, zoom=sc / SCALE,
                    lights=int(((P["kind"] == LIGHT) & vis).sum()),
                    letters=int((char > 0).sum()))
        return char, np.clip(col, 0, 1), info


# ---------------------------------------------------------------- window
MONO = "consolas,menlo,dejavusansmono,couriernew,monospace"
HINT = "Drag rotate · Wheel zoom · Space · R · M music · Esc"


# ---------------------------------------------------------------- music
# "Jingle Bells" (James Lord Pierpont, 1857 - public domain), synthesized as bells.
NOTE = {"C3": 130.81, "E3": 164.81, "F3": 174.61, "G3": 196.00, "A3": 220.00, "B3": 246.94,
        "C4": 261.63, "D4": 293.66,
        "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46, "G5": 783.99}
_L1 = "E5 1 E5 1 E5 2 E5 1 E5 1 E5 2 E5 1 G5 1 C5 1.5 D5 0.5 E5 4"
_L2 = "F5 1 F5 1 F5 1.5 F5 0.5 F5 1 E5 1 E5 1 E5 0.5 E5 0.5 E5 1 D5 1 D5 1 E5 1 D5 2 G5 2"
_L4 = "F5 1 F5 1 F5 1.5 F5 0.5 F5 1 E5 1 E5 1 E5 0.5 E5 0.5 G5 1 G5 1 F5 1 D5 1 C5 4"
MELODY = " ".join([_L1, _L2, _L1, _L4]).split()
# one chord root per bar (4 beats): root then fifth, two beats each
BASS = ["C3 G3", "C3 G3", "C3 G3", "C3 G3", "F3 C4", "C3 G3", "G3 D4", "G3 D4",
        "C3 G3", "C3 G3", "C3 G3", "C3 G3", "F3 C4", "C3 G3", "G3 D4", "C3 G3"]
BEAT = 0.3   # seconds per beat -> the whole chorus lasts ~19 s, like the animation
RATE = 44100


def _tone(freq, dur, bell=True):
    n = int(RATE * dur)
    t = np.arange(n) / RATE
    if bell:
        w = (np.sin(TAU * freq * t) * np.exp(-t * 3.0)
             + 0.45 * np.sin(TAU * freq * 2.0 * t) * np.exp(-t * 5.0)
             + 0.20 * np.sin(TAU * freq * 3.01 * t) * np.exp(-t * 8.0)
             + 0.10 * np.sin(TAU * freq * 4.2 * t) * np.exp(-t * 12.0))
    else:
        w = (np.sin(TAU * freq * t) + 0.3 * np.sin(TAU * freq * 2 * t)) * np.exp(-t * 2.2)
    w *= np.minimum(1, t / 0.004)                       # tiny attack, no click
    return w


def make_music():
    total = sum(float(MELODY[i + 1]) for i in range(0, len(MELODY), 2)) * BEAT
    n = int(RATE * (total + 1.5))
    left, right = np.zeros(n), np.zeros(n)
    rng = np.random.default_rng(3)

    pos = 0.0
    for i in range(0, len(MELODY), 2):
        name, beats = MELODY[i], float(MELODY[i + 1])
        w = _tone(NOTE[name], max(beats * BEAT, 0.25) + 0.9)
        s = int(pos * RATE)
        e = min(n, s + len(w))
        left[s:e] += 0.32 * w[:e - s]
        right[s:e] += 0.26 * w[:e - s]
        pos += beats * BEAT

    for bar, chord in enumerate(BASS):
        for k, name in enumerate(chord.split()):
            w = _tone(NOTE[name], 2 * BEAT + 0.4, bell=False)
            s = int((bar * 4 + k * 2) * BEAT * RATE)
            e = min(n, s + len(w))
            left[s:e] += 0.16 * w[:e - s]
            right[s:e] += 0.20 * w[:e - s]

    # sleigh bells on every beat
    jn = int(RATE * 0.12)
    jt = np.arange(jn) / RATE
    beats = int(total / BEAT)
    for b in range(beats):
        burst = rng.normal(0, 1, jn)
        burst = np.diff(burst, prepend=0) * np.exp(-jt * (35 if b % 2 else 22))
        s = int(b * BEAT * RATE)
        e = min(n, s + jn)
        amp = 0.05 if b % 2 else 0.08
        left[s:e] += amp * burst[:e - s]
        right[s:e] += amp * 1.2 * burst[:e - s]

    stereo = np.stack([left, right], 1)
    stereo /= max(1e-9, np.abs(stereo).max()) / 0.8
    return pygame.sndarray.make_sound(np.ascontiguousarray((stereo * 32767).astype(np.int16)))


class Music:
    def __init__(self):
        self.sound = None
        self.on = True
        try:
            pygame.mixer.init(RATE, -16, 2, 1024)
            self.sound = make_music()
        except pygame.error as err:
            print("no audio:", err)

    def restart(self):
        if self.sound:
            self.sound.stop()
            if self.on:
                self.sound.play(loops=-1, fade_ms=300)

    def toggle(self):
        self.on = not self.on
        self.restart()

    def pause(self, paused):
        if self.sound:
            pygame.mixer.pause() if paused else pygame.mixer.unpause()


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont(MONO, FONT_PX, bold=True)
        self.hud = pygame.font.SysFont(MONO, 14)
        self.cache = {}

    def glyph(self, code, q):
        key = (code, q)
        s = self.cache.get(key)
        if s is None:
            rgb = tuple(int(v * 17) for v in q)
            g = self.font.render(chr(code), True, rgb)
            s = pygame.Surface((CW, CH), pygame.SRCALPHA)
            s.blit(g, ((CW - g.get_width()) // 2, (CH - g.get_height()) // 2))
            self.cache[key] = s
        return s

    def draw(self, char, col, info, t, paused):
        scr = self.screen
        scr.fill(BG)
        q = np.clip((col * 15 + 0.5).astype(int), 0, 15)
        nz = np.nonzero(char)[0]
        blits = []
        for i in nz:
            qq = q[i]
            blits.append((self.glyph(int(char[i]), (int(qq[0]), int(qq[1]), int(qq[2]))),
                          ((i % COLS) * CW, (i // COLS) * CH)))
        scr.blits(blits, doreturn=False)

        y = ROWS * CH
        pygame.draw.line(scr, (30, 34, 48), (0, y), (W, y))
        txt = lambda s, c, pos: scr.blit(self.hud.render(s, True, c), pos)
        txt(f"rotation {info['rotation']:06.2f}°     lights {info['lights']:>3}", DIM, (14, y + 10))
        txt(f"letters {info['letters']:,}     zoom {info['zoom']:.2f}x", DIM, (14, y + 30))
        txt(HINT, SIGN, (W - self.hud.size(HINT)[0] - 14, y + 30))
        state = "paused" if paused else f"t {t:05.2f}s"
        txt(f"● {state}", ACCENT, (W - self.hud.size(f'● {state}')[0] - 14, 10))


def main():
    pygame.init()
    if len(sys.argv) >= 4 and sys.argv[1] == "--snapshot":
        screen = pygame.Surface((W, H))
        scene = Scene()
        target = float(sys.argv[2])
        while scene.t < target:
            scene.update(1 / FPS)
        Renderer(screen).draw(*scene.frame(), scene.t, False)
        pygame.image.save(screen, sys.argv[3])
        return

    # fit the window inside the screen (keeps the aspect ratio, resizable)
    try:
        dw, dh = pygame.display.get_desktop_sizes()[0]
    except (AttributeError, IndexError, pygame.error):
        info = pygame.display.Info()
        dw, dh = info.current_w, info.current_h
    fit = min(1.0, dh * 0.85 / H, dw * 0.95 / W)
    window = pygame.display.set_mode((int(W * fit), int(H * fit)), pygame.RESIZABLE)
    pygame.display.set_caption("ASCII Christmas Tree")
    canvas = pygame.Surface((W, H))
    clock = pygame.time.Clock()
    scene, ren = Scene(), Renderer(canvas)
    music = Music()
    music.restart()
    paused = False
    last_click = 0.0
    while True:
        dt = clock.tick(FPS) / 1000
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_SPACE:
                    paused = not paused
                    music.pause(paused)
                elif e.key == pygame.K_r:
                    scene.reset()
                    scene.reset_view()
                    paused = False
                    music.pause(False)
                    music.restart()
                elif e.key == pygame.K_m:
                    music.toggle()
                elif e.key == pygame.K_s:
                    name = f"christmas_tree_{int(time.time())}.png"
                    pygame.image.save(canvas, name)
                    print("saved", name)
            # mouse: drag to rotate / tilt, wheel to zoom, double-click to reset the view
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                now = time.time()
                if now - last_click < 0.35:
                    scene.reset_view()
                last_click = now
                scene.dragging = True
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_SIZEALL)
            elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                scene.dragging = False
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
            elif e.type == pygame.MOUSEMOTION and scene.dragging:
                ww, wh = pygame.display.get_surface().get_size()
                k = min(ww / W, wh / H)                     # window px -> canvas px
                scene.drag(e.rel[0] / k, e.rel[1] / k)
            elif e.type == pygame.MOUSEWHEEL:
                scene.zoom(e.y)
        if scene.dragging and not pygame.mouse.get_pressed()[0]:
            scene.dragging = False
        if scene.dragging:
            scene.yaw_vel *= 0.5          # holding still stops the fling
        if not paused:
            scene.update(min(dt, 0.1))
        ren.draw(*scene.frame(), scene.t, paused)

        window = pygame.display.get_surface()
        ww, wh = window.get_size()
        k = min(ww / W, wh / H)
        size = (max(1, int(W * k)), max(1, int(H * k)))
        window.fill(BG)
        window.blit(pygame.transform.smoothscale(canvas, size), ((ww - size[0]) // 2, (wh - size[1]) // 2))
        pygame.display.flip()


if __name__ == "__main__":
    main()

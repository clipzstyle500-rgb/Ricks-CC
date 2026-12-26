#!/usr/bin/env python3
"""cam3d - a small 2.5D/3D camera engine for Ricks-style shots (pass 26).

Why: pass 26 measured that Ricks shots move like a real 3D camera: near things slide fast, far things slow
(parallax 0.25 px/frame residual at 180 px wide vs 0.05 in our flat-zoom test clip), 52 % of shots have a
0.3 s speed burst, 19 % of frames roll a little. A zoom on a flat picture can never do that.

What it does:
  * Camera = position + look-at target + roll + field of view (pinhole, 1080x1920).
  * Sky = equirectangular panorama looked up per pixel ray (infinite, turns with the camera).
  * Sets = textured 3D planes (floor, walls, sea...) drawn with a homography; per-pixel depth comes free.
  * Characters and props = flat cut-outs (billboards) standing at a 3D point, always facing the camera
    (exactly how the hits put a flat 2D character into a 3D set).
  * Particles (rain, dust) live in 3D, so they parallax too.
  * Post: depth fog, depth-of-field blur by real depth, then scene_builder.finish (bloom/vignette/grain).
Textures are stored premultiplied with a mip pyramid so far things do not shimmer.
"""
import math
import numpy as np, cv2

W, H = 1080, 1920
XX, YY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))


def rot(yaw, pitch, roll):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    Ry = np.array([[cy, 0, -sy], [0, 1, 0], [sy, 0, cy]])
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    Rz = np.array([[cr, sr, 0], [-sr, cr, 0], [0, 0, 1]])
    return Rz @ Rx @ Ry


class Cam:
    def __init__(self, pos, target, roll=0.0, fov=45.0):
        self.C = np.asarray(pos, float); d = np.asarray(target, float) - self.C
        self.R = rot(math.atan2(d[0], d[2]), math.atan2(d[1], math.hypot(d[0], d[2])), math.radians(roll))
        self.f = (H / 2) / math.tan(math.radians(fov) / 2)
        self.K = np.array([[self.f, 0, W / 2], [0, -self.f, H / 2], [0, 0, 1.0]])

    def proj(self, P):
        p = self.R @ (np.asarray(P, float) - self.C)
        return np.array([self.f * p[0] / p[2] + W / 2, -self.f * p[1] / p[2] + H / 2]), p[2]

    def proj_many(self, P):
        p = (np.asarray(P, float) - self.C) @ self.R.T
        z = p[:, 2]; zz = np.where(np.abs(z) < 1e-6, 1e-6, z)
        return np.stack([self.f * p[:, 0] / zz + W / 2, -self.f * p[:, 1] / zz + H / 2], 1), z

    def right_h(self):
        r = self.R[0].copy(); r[1] = 0; return r / (np.linalg.norm(r) + 1e-9)


class Tex:
    """RGBA uint8 (straight alpha) -> premultiplied float32 pyramid."""
    def __init__(self, rgba, levels=6, skin=False, keep_col=None):
        a = rgba[..., 3:4].astype(np.float32) / 255            # premultiplied, kept as uint8 to save memory
        pm = np.concatenate([rgba[..., :3].astype(np.float32) * a, a * 255], 2).round().clip(0, 255).astype(np.uint8)
        self.pyr = [pm]
        for _ in range(levels):
            if min(self.pyr[-1].shape[:2]) < 16: break
            self.pyr.append(cv2.pyrDown(self.pyr[-1]))
        self.h, self.w = rgba.shape[:2]
        self.fmp = None
        if skin:      # pass 34: mark the character's colourless parts (white face, black lines) so the grade can't tint them
            c = rgba[..., :3].astype(np.int16); ch = c.max(2) - c.min(2)
            Yc = c.mean(2); tone = np.clip((Yc - 110) / 30.0, 0, 1) + np.clip((48 - Yc) / 12.0, 0, 1)   # white face/shading + black lines only
            fm = (np.clip((44 - ch) / 20.0, 0, 1) * np.clip(tone, 0, 1) * a[..., 0] * 255).astype(np.uint8)   # (dark-grey trousers keep their colour)
            self.fmp = [fm]
            for _ in range(len(self.pyr) - 1): self.fmp.append(cv2.pyrDown(self.fmp[-1]))
        self.hmp, self.keep_col = None, keep_col
        if keep_col is not None:  # pass 37: colour that must survive every grade (the main character's cream hair)
            dist = np.abs(rgba[..., :3].astype(np.float32) - np.asarray(keep_col, np.float32)).max(2)
            Yc = rgba[..., :3].astype(np.float32).mean(2); kc = np.mean(keep_col)
            hm = (np.clip((34 - dist) / 14.0, 0, 1) * (Yc > kc * 0.6) * a[..., 0] * 255).astype(np.uint8)
            self.hmp = [hm]
            for _ in range(len(self.pyr) - 1): self.hmp.append(cv2.pyrDown(self.hmp[-1]))


LAST_FM = None
LAST_HM = None


def sun_screen(cam, sun_dir):
    """Pass 35: one sun drives everything. Returns ((x, y) in 0..1 screen units, in_front). Off-screen suns land outside 0..1
    on the side they are on; a sun behind the camera returns in_front=False and the edge it lights from."""
    d = np.asarray(sun_dir, float); d = d / np.linalg.norm(d); p = cam.R @ d
    if p[2] > 0.05: return (float((cam.f * p[0] / p[2] + W / 2) / W), float((-cam.f * p[1] / p[2] + H / 2) / H)), True
    v = np.array([p[0], -p[1]]); v = v / (np.linalg.norm(v) + 1e-9)
    return (float(0.5 + 0.75 * v[0]), float(0.5 + 0.75 * v[1])), False


def sun_shadow(sun_dir):
    """Ground direction + length factor of shadows for a sun direction (low sun = long shadows)."""
    d = np.asarray(sun_dir, float); d = d / np.linalg.norm(d)
    g = np.array([-d[0], -d[2]]); el = math.atan2(d[1], np.hypot(d[0], d[2]))
    return (float(g[0]), float(g[1])), float(np.clip(1 / math.tan(max(el, 0.2)), 0.35, 1.6))
_SH = {}


def _shadow_tex(tex, strength):
    k = (id(tex), strength)
    if k not in _SH:
        al = tex.pyr[min(2, len(tex.pyr) - 1)][..., 3].astype(np.float32); f = tex.h / al.shape[0]
        al = cv2.dilate(al, np.ones((3, 3), np.uint8)); hh = al.shape[0]
        ramp = (np.arange(hh, dtype=np.float32) / max(hh - 1, 1))[:, None]           # 0 = head end, 1 = feet
        soft = cv2.GaussianBlur(al, (0, 0), max(2.0, hh * 0.03))
        al = al * ramp ** 1.5 + soft * (1 - ramp ** 1.5)                               # hits: sharp at the feet, soft far end
        al = al * (0.18 + 0.82 * ramp ** 1.2) * strength                               # darker at the feet, fading out
        pad = int(hh * 0.12); al = np.pad(al, ((0, pad), (pad, pad)))                  # contact pool under the feet
        cv2.ellipse(al, (al.shape[1] // 2, hh - 2), (int(al.shape[1] * 0.16), max(2, int(hh * 0.025))), 0, 0, 360, float(255 * strength * 1.4), -1)
        al = cv2.GaussianBlur(al, (0, 0), 1.0)
        rgba = np.zeros(al.shape + (4,), np.uint8); rgba[..., :3] = (30, 28, 62); rgba[..., 3] = al.clip(0, 255).astype(np.uint8)
        _SH[k] = (Tex(rgba, levels=4), f, pad)
        if len(_SH) > 600: _SH.pop(next(iter(_SH)))
    return _SH[k]


class Frame:
    def __init__(self, cam):
        self.cam = cam
        self.img = np.zeros((H, W, 3), np.float32)
        self.fm = np.zeros((H, W), np.float32); self.hm = np.zeros((H, W), np.float32); self.keep_col = None                  # 'skin' mask: colourless character parts (see Tex skin)
        self.z = np.full((H, W), np.inf, np.float32)
        self.sharpen = 0.7

    # ---------- sky ----------
    def sky(self, pano, gain=1.0):
        s = 4; xs, ys = XX[::s, ::s], YY[::s, ::s]
        c = self.cam; xc = (xs - W / 2) / c.f; yc = -(ys - H / 2) / c.f
        d = np.stack([xc, yc, np.ones_like(xc)], -1) @ c.R          # cam -> world (R^T applied on the right)
        az = np.arctan2(d[..., 0], d[..., 2]); el = np.arctan2(d[..., 1], np.hypot(d[..., 0], d[..., 2]))
        ph, pw = pano.shape[:2]
        mx = ((az / (2 * np.pi) + 0.5) * pw).astype(np.float32); my = ((0.5 - el / np.pi) * ph).astype(np.float32)
        u = np.cos(mx / pw * 2 * np.pi); v = np.sin(mx / pw * 2 * np.pi)                 # resize as an angle, not a number: no seam line where the panorama wraps
        u = cv2.resize(u, (W, H), interpolation=cv2.INTER_LINEAR); v = cv2.resize(v, (W, H), interpolation=cv2.INTER_LINEAR)
        mx = (np.mod(np.arctan2(v, u), 2 * np.pi) / (2 * np.pi) * pw).astype(np.float32); my = cv2.resize(my, (W, H), interpolation=cv2.INTER_LINEAR)
        self.img[:] = cv2.remap(pano, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * gain

    # ---------- planes ----------
    def plane(self, tex, O, U, V, wrap=False, gain=1.0, tint=None):
        c = self.cam; O, U, V = (np.asarray(v, float) for v in (O, U, V))
        M = np.stack([c.R @ U, c.R @ V, c.R @ (O - c.C)], 1); Hm = c.K @ M
        if abs(np.linalg.det(Hm)) < 1e-12: return
        Hi = np.linalg.inv(Hm)
        x0, y0, x1, y1 = 0, 0, W, H
        if not wrap:
            uv = np.array([[0, 0, 1], [tex.w, 0, 1], [0, tex.h, 1], [tex.w, tex.h, 1]], float)
            pz = uv @ M[2]
            if (pz <= 0.02).all(): return
            if (pz > 0.02).all():
                s = uv @ Hm.T; s = s[:, :2] / s[:, 2:3]
                x0, y0 = np.floor(s.min(0)).astype(int); x1, y1 = np.ceil(s.max(0)).astype(int) + 1
                x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
                if x1 <= x0 or y1 <= y0: return
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        t = [Hi @ np.array([cx + dx, cy + dy, 1.0]) for dx, dy in ((0, 0), (1, 0), (0, 1))]
        if t[0][2] > 1e-9 and t[1][2] > 1e-9 and t[2][2] > 1e-9:
            t = [v[:2] / v[2] for v in t]
            tpp = max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0]))
        else: tpp = 1
        lvl = int(np.clip(math.floor(math.log2(max(tpp, 1e-6)) - 0.9), 0, len(tex.pyr) - 1)) if tpp > 1 else 0
        sc = 2.0 ** lvl
        Hl = Hm @ np.diag([sc, sc, 1.0]); T = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.0]])
        bw, bh = x1 - x0, y1 - y0
        wp = cv2.warpPerspective(tex.pyr[lvl], T @ Hl, (bw, bh), flags=cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_WRAP if wrap else cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)).astype(np.float32) / 255
        xs, ys = XX[y0:y1, x0:x1], YY[y0:y1, x0:x1]
        h2 = Hi[2, 0] * xs + Hi[2, 1] * ys + Hi[2, 2]
        valid = (h2 > 1e-4).astype(np.float32)
        a = wp[..., 3] * valid
        rgb = wp[..., :3] * valid[..., None] * gain
        if tint is not None: rgb = rgb * np.asarray(tint, np.float32)
        reg = self.img[y0:y1, x0:x1]
        reg *= (1 - a)[..., None]; reg += rgb
        hr = self.hm[y0:y1, x0:x1]; hr *= (1 - a)
        if getattr(tex, 'hmp', None) is not None:
            hr += cv2.warpPerspective(tex.hmp[lvl], T @ Hl, (bw, bh), flags=cv2.INTER_LINEAR, borderValue=0).astype(np.float32) / 255 * valid
            self.keep_col = tex.keep_col
        fr = self.fm[y0:y1, x0:x1]; fr *= (1 - a)
        if getattr(tex, 'fmp', None) is not None:
            fr += cv2.warpPerspective(tex.fmp[lvl], T @ Hl, (bw, bh), flags=cv2.INTER_LINEAR, borderValue=0).astype(np.float32) / 255 * valid
        depth = np.where(valid > 0, 1.0 / np.maximum(h2, 1e-6), np.inf)
        zr = self.z[y0:y1, x0:x1]; m = a > 0.5; zr[m] = depth[m]

    def billboard(self, tex, anchor, P, height, angle=0.0, gain=1.0, tint=None, facing=True):
        """Cut-out standing at world point P (its anchor pixel), `height` metres tall, facing the camera."""
        s = height / tex.h; r = self.cam.right_h() if facing else np.array([1.0, 0, 0])
        U = r * s; V = np.array([0, -s, 0.0])
        if angle:
            a = math.radians(angle); U, V = math.cos(a) * U - math.sin(a) * V, math.sin(a) * U + math.cos(a) * V
        O = np.asarray(P, float) - anchor[0] * U - anchor[1] * V
        self.plane(tex, O, U, V, gain=gain, tint=tint)

    def decal(self, tex, P, size, y=0.003):
        """Flat thing lying on the floor (contact shadow, puddle)."""
        s = size / tex.w; P = np.asarray(P, float)
        self.plane(tex, P + np.array([-size / 2, y, size * tex.h / tex.w / 2]), [s, 0, 0], [0, 0, -s])

    def cast_shadow(self, tex, anchor, P, height, sun=(0.5, -1.0), stretch=0.85, strength=0.5):
        """Hits' sun trick: every person / prop throws a long soft-edged shadow on the ground, all in the same direction.
        sun = (x, z) direction the shadow points along the ground."""
        st, f, pad = _shadow_tex(tex, strength)
        s = height / tex.h * f; d = np.array([sun[0], 0.0, sun[1]]); d /= np.linalg.norm(d)
        U = self.cam.right_h() * s; V = -d * s * stretch
        O = np.asarray(P, float) + np.array([0, 0.004, 0]) - (anchor[0] / f + pad) * U - anchor[1] / f * V
        self.plane(st, O, U, V)

    # ---------- particles ----------
    def streaks(self, P, tail, col, alpha, width=1.0):
        c = self.cam; a2, za = c.proj_many(P); b2, zb = c.proj_many(P + tail)
        ok = (za > 0.15) & (zb > 0.15)
        ov = np.zeros((H, W), np.float32); dz = np.zeros((H, W), np.float32)
        for (x0, y0), (x1, y1), z in zip(a2[ok], b2[ok], za[ok]):
            if not (-50 < x0 < W + 50 and -50 < y0 < H + 50): continue
            xi, yi = int(np.clip(x0, 0, W - 1)), int(np.clip(y0, 0, H - 1))
            if z > self.z[yi, xi]: continue                              # hidden behind the set
            if z < 1.4: continue                                         # no huge drops smeared over the lens
            k = float(np.clip(alpha * 3.0 / z, 0, 0.6)); th = int(np.clip(round(width * 4 / z), 1, 2))
            p0, p1 = (int(x0), int(y0)), (int(x1), int(y1))
            cv2.line(ov, p0, p1, k, th, cv2.LINE_AA); cv2.line(dz, p0, p1, float(z), th)
        m = ov > 0.01
        self.img += ov[..., None] * (np.asarray(col, np.float32) - self.img) * 1.0
        self.z[m] = np.minimum(self.z[m], np.where(dz[m] > 0, dz[m], np.inf))

    def dots(self, P, col, alpha, size=0.012):
        c = self.cam; p2, z = c.proj_many(P); ov = np.zeros((H, W), np.float32)
        for (x, y), zz in zip(p2, z):
            if zz < 0.2 or not (0 <= x < W and 0 <= y < H): continue
            if zz > self.z[int(y), int(x)]: continue
            r = max(1, int(c.f * size / zz)); cv2.circle(ov, (int(x), int(y)), r, float(np.clip(alpha * 2 / zz, 0, 0.8)), -1, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 1.5)
        self.img += ov[..., None] * np.asarray(col, np.float32)

    # ---------- post ----------
    def post(self, focus, aperture=6.0, fog_col=(0.2, 0.2, 0.3), fog_d=40.0, fog_max=0.7, sky_fog=0.0, bg_gain=1.0):
        global LAST_FM, LAST_HM
        LAST_FM = np.clip(self.fm, 0, 1); LAST_HM = (np.clip(self.hm, 0, 1), self.keep_col)
        z = self.z; fin = np.isfinite(z)
        if bg_gain != 1.0:                                   # lift what is behind the subject (hit close-ups keep a lit background)
            k = np.clip((z - focus * 1.15) / (focus * 0.5), 0, 1)[..., None]
            self.img *= 1 + (bg_gain - 1) * k
        fg = np.where(fin, fog_max * (1 - np.exp(-np.where(fin, z, 0) / fog_d)), sky_fog)[..., None].astype(np.float32)
        x = self.img * (1 - fg) + np.asarray(fog_col, np.float32) * fg
        coc = np.where(fin, aperture * np.abs(1 - focus / np.maximum(z, 0.05)), aperture).astype(np.float32)
        coc = cv2.GaussianBlur(np.clip(coc, 0, 14), (0, 0), 4)
        levels = [0, 2, 4.5, 8, 14]; outs = [x]
        for sg in levels[1:]:
            if sg >= 4:
                sm = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
                outs.append(cv2.resize(cv2.GaussianBlur(sm, (0, 0), sg / 4), (W, H), interpolation=cv2.INTER_LINEAR))
            else: outs.append(cv2.GaussianBlur(x, (0, 0), sg))
        res = np.zeros_like(x)
        for i in range(len(levels) - 1):
            lo, hi = levels[i], levels[i + 1]
            w = np.clip((coc - lo) / (hi - lo), 0, 1)
            inb = ((coc >= lo) & (coc < hi)) | ((i == len(levels) - 2) & (coc >= hi))
            res += np.where(inb[..., None], outs[i] * (1 - w[..., None]) + outs[i + 1] * w[..., None], 0)
        sh = cv2.GaussianBlur(res, (0, 0), 1.1)                          # crisp edges, as the hits (unsharp mask)
        return res + self.sharpen * (res - sh)

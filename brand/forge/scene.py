"""The VJ Forge banner: a smith strikes glowing iron under the name of the house. Drawn with PS1 Engine.

3 seconds that repeat. brand/build.py renders it from second 3 to 6, when fire and sparks are already in balance."""
import math

import numpy as np

from ps1engine import (ADD, BLEND, SOLID, Camera, Character, Frame, Look, Particles, PointLight, Scene, Track, body, box, grid, join, loft, pose, quad,
                       rot_x, rot_z, simple_person, vec)

PERIOD, HITS = 1.5, .55
LETTERS = dict(
    V=("X...X", "X...X", "X...X", ".X.X.", ".X.X.", "..X.."), J=("...X", "...X", "...X", "...X", "X..X", ".XX."), F=("XXXX", "X...", "XXX.", "X...", "X...", "X..."),
    O=(".XX.", "X..X", "X..X", "X..X", "X..X", ".XX."), R=("XXX.", "X..X", "X..X", "XXX.", "X.X.", "X..X"), G=(".XXX", "X...", "X...", "X.XX", "X..X", ".XXX"),
    E=("XXXX", "X...", "XXX.", "X...", "X...", "XXXX"))


def word(text, cell=.15, depth=.16, texture="iron"):
    """Block letters standing on z = 0, centered on x, that look to -y."""
    parts, x = [], 0.
    for c in text:
        if c == " ":
            x += 2 * cell
            continue
        rows = LETTERS[c]
        for i, row in enumerate(rows):
            for j, on in enumerate(row):
                if on == "X":
                    z = (len(rows) - 1 - i) * cell
                    parts.append(box((x + j * cell, -depth / 2, z), (x + (j + 1) * cell, depth / 2, z + cell), texture, 2))
        x += (len(rows[0]) + 1) * cell
    return join(parts).at(None, (-(x - cell) / 2, 0, 0))


def hot(mesh, heat):
    """Light of glowing iron: yellow in the front, red at the sides, brighter near the bottom."""
    front = np.clip(-mesh.nrm[..., 1:2], 0, 1)
    top = np.clip(mesh.nrm[..., 2:3], 0, 1)
    low = 1 - np.clip(mesh.pos[..., 2:3] - mesh.pos[..., 2].min(), 0, 1)
    return (np.array((.62, .10, .02)) + front * np.array((.62, .20, .03)) + top * np.array((.8, .42, .10)) + front * low * np.array((.35, .42, .08))) * heat


def anvil(texture="steel"):
    return join([box((-.16, -.15, .42), (.16, .15, .58), texture), box((-.27, -.20, .30), (.27, .20, .44), texture, taper=(.7, .8)), box((-.36, -.17, .58), (.30, .17, .80), texture),
                 loft([(.36, .010, .010), (.0, .11, .15)], texture, 8).at(np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float), (.30, 0, .71)),
                 loft([(.30, .30, .30), (0, .33, .33)], "bark", 10)])


POSES = dict(
    up=pose(height=.92, lean=-.04, twist=-.50, right_hand=(-.02, -.30, .34), item_direction=(-.45, -.05, .90), left_hand=(.46, .16, -.34), left_foot=(.24, .16), right_foot=(-.24, -.16)),
    hit=pose(height=.82, lean=.34, twist=.22, head_pitch=.15, right_hand=(.40, -.06, -.30), item_direction=(1, .06, -.10), left_hand=(.44, .20, -.30), left_foot=(.24, .16), right_foot=(-.24, -.16)))
SMITH = vec(-3.95, .25, 0)
ANVIL = vec(-2.92, .25, 0)
HEARTH = vec(3.95, .95, 0)


def cycle(t):
    keys = [(0, "smooth", "up", dict(position=tuple(SMITH[:2])))]
    k = 0
    while k * PERIOD < t + PERIOD:
        h = k * PERIOD + HITS
        keys += [(h - .20, "smooth", "up", {}), (h, "in", "hit", {}), (h + .16, "out", "hit", {}), (h + .75, "smooth", "up", {})]
        k += 1
    return Track(POSES, keys)


class Forge(Scene):
    duration = 6.
    seed = 4
    fade = (0, 0)
    text = "VJ FORGE"

    def paint(self):
        t = self.textures
        for name, color in (("cloth", (112, 92, 70)), ("trousers", (52, 50, 56)), ("apron", (92, 58, 36))):
            t.put(name, t.cloth(color))
        for name, color in (("skin", (178, 118, 86)), ("hand", (172, 112, 82)), ("leather", (70, 46, 32)), ("dark", (34, 30, 28)), ("gold", (150, 112, 60)), ("steel", (92, 96, 108)), ("iron", (255, 255, 255))):
            t.put(name, t.solid(32, 32, color, .22))
        hair = (44, 32, 26)
        t.put("hair", t.hair(hair))
        t.put("tips", t.hair(hair), t.fringe())
        body.draw_faces(t, "face", skin=(178, 118, 86), eye=(84, 64, 46), hair=hair, age=.5)
        t.put("bark", t.planks((78, 56, 40), 4, 32, 32))
        t.put("beam", t.planks((66, 46, 34), 3, 64, 64))
        stone = t.solid(128, 128, (92, 88, 90), .45, 8, 4)                       # wall of cut stones
        y, x = np.mgrid[:128, :128]
        row = y // 21
        joint = (y % 21 < 2) | ((x + row * 19) % 42 < 2)
        tone = np.random.default_rng(5).uniform(.72, 1.12, (7, 5))[np.minimum(row, 6), ((x + row * 19) // 42) % 5]
        t.put("wall", np.where(joint[..., None], np.array((34, 31, 34)), stone * tone[..., None]))
        t.put("floor", t.solid(128, 128, (70, 62, 58), .5, 8, 5))

    def smith(self):
        head = join([body.bare_head("face"), body.short_hair("hair", "tips"), body.short_beard("tips"), body.moustache("hair")])
        parts = simple_person("face", head, width=1.12)
        parts["skirt"] = parts["skirt"].retexture({"cloth": "apron"})
        parts["hips"] = parts["hips"].retexture({"cloth": "apron"})
        hammer = join([loft([(.50, .016, .016), (-.10, .019, .019)], "bark", 6), box((-.13, -.06, .42), (.11, .06, .54), "steel")])
        return Character(parts, "face", item=hammer, item_length=.5, width=1.12)

    def place(self):
        wall = quad([(-9, 1.75, 4.4), (9, 1.75, 4.4), (9, 1.75, 0), (-9, 1.75, 0)], "wall", ((0, 0), (9, 0), (9, 2.2), (0, 2.2)), (0, -1, 0))
        # walls and floor in small pieces: the light is worked out at the corners
        n, m = 37, 10
        p = np.array([[(x, 1.75, z) for x in np.linspace(-9, 9, n)] for z in np.linspace(4.4, 0, m)])
        wall = grid(p, np.tile((0, -1., 0), (m, n, 1)), np.stack([p[..., 0] * .5, -p[..., 2] * .5], -1), "wall")
        q = np.array([[(x, y, 0) for x in np.linspace(-9, 9, n)] for y in np.linspace(1.75, -4.5, m)])
        floor = grid(q, np.tile((0, 0, 1.), (m, n, 1)), q[..., :2] * .4, "floor")
        o = [wall, floor, anvil().at(None, ANVIL)]
        for x in (-5.25, 5.85):
            o.append(box((x - .13, 1.42, 0), (x + .13, 1.70, 4.4), "beam"))
        o.append(box((-9, 1.40, 3.12), (9, 1.68, 3.36), "beam"))
        o.append(box((-1.0, -.42, 0), (1.0, .42, .72), "wall", .6).at(None, HEARTH + vec(0, .2, 0)))
        o.append(box((-.95, -.35, .72), (.95, -.25, .84), "wall", .6).at(None, HEARTH + vec(0, .05, 0)))
        o.append(box((-1.0, -.42, 2.05), (1.0, .42, 3.4), "wall", .6, taper=(.55, .8)).at(None, HEARTH + vec(0, .2, 0)))
        for x in (-.92, .92):
            o.append(box((x - .10, -.2, .72), (x + .10, .4, 2.1), "wall", .6).at(None, HEARTH + vec(0, .2, 0)))
        for i, z in enumerate((2.35, 2.3, 2.38)):                                # tools on the wall
            x = -4.75 + i * .27
            o.append(box((x - .018, 1.62, z - .62), (x + .018, 1.68, z), "bark"))
            o.append(box((x - (.10, .05, .08)[i], 1.58, z - .06), (x + (.10, .05, .08)[i], 1.70, z + (.06, .12, .04)[i]), "steel"))
        o.append(loft([(.50, .24, .24), (.25, .28, .28), (0, .24, .24)], "beam", 10).at(None, (-1.75, 1.0, 0)))
        return join(o)

    def setup(self):
        self.paint()
        self.look = Look(sun_direction=(-.2, -.7, .7), sun_color=(.10, .12, .20), ambient_low=(.13, .11, .13), ambient_high=(.17, .16, .21), fog_color=(.05, .04, .05), fog_density=1 / 60, exposure=1.25,
                         vignette=.35, shadow_center=(-2, 0, 0), shadow_size=(6, 5, 20), sky="")
        self.smith_ = self.smith()
        self.characters = {"smith": self.smith_}
        self.scenery = [self.place()]
        self.sign = word(self.text).at(None, (-.42, 1.52, 1.62))
        self.bar = box((-.20, -.035, .80), (.17, .035, .85), "iron").at(rot_z(.12), ANVIL)
        self.sparks, self.embers = Particles(self.rng), Particles(self.rng)
        self.track, self.hit = cycle(self.duration), -9.

    def step(self, t, dt):
        c = self.smith_
        c.look_at = ANVIL[:2]
        k = round((t - HITS) / PERIOD)
        if k >= 0 and abs(t - (k * PERIOD + HITS)) < dt / 2:
            self.hit = t
            self.log(t, "hit")
            self.sparks.burst(ANVIL + vec(0, -.02, .88), 90, (2.4, 1.2, .35), 2.6, size=.034, gravity=6.5, life=.55)
        c.expression = "blink" if t % 3 > 2.86 else ""
        self.mesh = c.place(self.track.at(t), dt)
        if self.rng.random() < .55:
            self.embers.one(HEARTH + vec(self.rng.uniform(-.55, .55), -.1, 1.0), (*self.rng.normal(size=2) * .18, 1.0), 1.3, (1.6, .6, .15), size=.018, gravity=-.3)
        self.sparks.step(dt)
        self.embers.step(dt)

    def camera(self, t):
        a = 2 * math.pi * t / 3
        return Camera((.10 * math.sin(a), -8.3, 1.75), (0, .5, 1.62), 24.5)

    def draw(self, t):
        since = max(0, t - self.hit)
        flash = math.exp(-since * 9) if since < 1.4 else 0
        flicker = 1 + .07 * math.sin(2 * math.pi * t * 7 / 3) + .05 * math.sin(2 * math.pi * t * 13 / 3 + 1)
        heat = 1 + .05 * math.sin(2 * math.pi * t / 3) + .28 * math.exp(-since * 3.2)
        lights = [PointLight(HEARTH + vec(-.2, -.75, 1.2), (1, .46, .16), 3.2 * flicker, .6, .85), PointLight((0, .55, 2.1), (1, .42, .13), 1.5 * heat, .6, .9), PointLight((-2.2, .6, 1.9), (1, .42, .13), 1.0 * heat, .6, .9),
                  PointLight((2.0, .6, 1.9), (1, .42, .13), .9 * heat, .6, .9), PointLight(ANVIL + vec(.1, -.25, 1.15), (1, .62, .28), .8 + 2.6 * flash, .25, .9), PointLight((-3.2, -4, 2.4), (.62, .66, .95), 2.6, 3., .75)]
        f = Frame(self.camera(t), self.look, lights)
        f.add(self.scenery[0])
        f.blob_shadow(*self.smith_.joints["pelvis"][:2])
        f.blob_shadow(*ANVIL[:2], radius=.5)
        f.add(self.mesh, grounded=True)
        f.add_raw(self.sign, hot(self.sign, heat), mode=SOLID)
        f.add_raw(self.bar, hot(self.bar, 1.1 + .6 * flash), mode=SOLID)
        for x in np.linspace(-2.65, 1.85, 7):                                      # halo of the letters on the wall
            f.sprite((x, 1.36, 2.05), .95, "glow", ADD, np.array((.26, .085, .02)) * heat)
        n = int(t * 8)
        for m, x in enumerate((-.52, -.18, .2, .55)):
            f.sprite(HEARTH + vec(x, .02 + .02 * m, 1.02), .30, "fire%d" % ((n + m) % 4), ADD, height=.40 + .10 * (m in (1, 2)))
        f.sprite(HEARTH + vec(0, -.2, 1.1), 1.25, "glow", ADD, (.42 * flicker, .17, .04))
        f.sprite(ANVIL + vec(0, -.1, .86), .22 + .7 * flash, "glow", ADD, (.9, .42, .12))
        self.embers.draw(f)
        self.sparks.draw(f)
        return f

    def sound(self, m):
        m.fire(1.2, .3)
        for t, _ in self.events:
            m.add(m.clang(760, 1.1), t, .5, -.3)


class Badge(Forge):
    """The avatar of the organization: the two letters, hot, on the anvil."""
    text = "VJ"

    def __init__(self, vertical=False):
        super().__init__(vertical)
        self.width = self.height = 100

    def setup(self):
        super().setup()
        self.sign = word(self.text, .125, .15).at(None, (-2.95, ANVIL[1], .80))

    def draw(self, t):
        lights = [PointLight((-2.9, -1.0, 1.5), (1, .45, .16), 1.3, .4, .9), PointLight((-4.6, -1.6, 2.4), (.55, .62, 1), 2.4, 1., .8), PointLight((-1.2, -.3, 1.0), (1, .40, .12), 1.6, .4, .9)]
        f = Frame(Camera((-3.45, -4.6, 1.75), (-2.93, ANVIL[1], 1.02), 17.5), Look(**{**self.look.__dict__, "fog_color": (.075, .06, .075), "sky": "", "vignette": .1}), lights)
        f.add(anvil().at(None, ANVIL))
        f.add(grid(np.array([[(x, y, 0) for x in np.linspace(-9, 3, 25)] for y in np.linspace(6, -4, 21)]), np.tile((0, 0, 1.), (21, 25, 1)), np.zeros((21, 25, 2)), "dark"))
        f.sprite((-2.95, ANVIL[1] + .3, 1.2), 1.0, "glow", ADD, (.50, .17, .04))
        f.add_raw(self.sign, hot(self.sign, 1.05), mode=SOLID)
        f.sprite((-2.95, ANVIL[1] - .2, .82), .5, "glow", ADD, (.28, .10, .02))
        r = np.random.default_rng(12)
        for _ in range(16):
            f.sprite((-2.95 + r.uniform(-.75, .75), ANVIL[1] - .2, .95 + r.uniform(0, .85)), r.uniform(.012, .026), "glow", ADD, (2.4, 1.1, .3))
        return f

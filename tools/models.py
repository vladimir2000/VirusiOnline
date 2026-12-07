# Генерирует уникальные 3D-модели мобов мода (Java-классы) и их текстуры (PNG).
# Запуск: python3 tools/models.py
import os, random, math
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), '..')
JAVA = os.path.join(ROOT, 'src/main/java/ru/pandemic/client/model/PandemicModels.java')
TEX = os.path.join(ROOT, 'src/main/resources/assets/pandemic/textures/entity')
os.makedirs(os.path.dirname(JAVA), exist_ok=True)
os.makedirs(TEX, exist_ok=True)

# коды анимаций (совпадают с PandemicModel.java)
HEAD, LEG, ZARM, WING, BUGLEG, WIGGLE, WIGGLEX, BOB, PULSE, PECK, FOLD = range(11)
PI = math.pi


class Part:
    def __init__(self, name, parent, box, pivot=(0, 0, 0), rot=(0, 0, 0), color=(128, 128, 128), anim=None,
                 deco=None, stripes=None, inflate=0.0, alpha=255, noise=14, spots=None):
        self.name, self.parent, self.box, self.pivot, self.rot = name, parent, box, pivot, rot
        self.color, self.anim, self.deco, self.stripes = color, anim, deco or [], stripes
        self.inflate, self.alpha, self.noise, self.spots = inflate, alpha, noise, spots
        self.u = self.v = 0


class Mob:
    def __init__(self, cls, tex, translucent=False):
        self.cls, self.tex, self.translucent, self.parts = cls, tex, translucent, []

    def add(self, *a, **k):
        p = Part(*a, **k)
        self.parts.append(p)
        return p


def footprint(p):
    w, h, d = [max(1, int(math.ceil(v))) for v in p.box[3:6]]
    return 2 * (w + d), d + h, w, h, d


def pack(mob):
    W = 64
    while True:
        x = y = row = 0
        ok = True
        for p in sorted(mob.parts, key=lambda q: -footprint(q)[1]):
            fw, fh = footprint(p)[:2]
            if fw > W:
                ok = False; break
            if x + fw > W:
                x = 0; y += row; row = 0
            p.u, p.v = x, y
            x += fw; row = max(row, fh)
        if ok:
            H = y + row
            Hp = 32
            while Hp < H: Hp *= 2
            if Hp <= W * 2 or W >= 256:
                return W, Hp
        W *= 2


def paint(mob, W, H, seed):
    rnd = random.Random(seed)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))

    def put(x, y, c, a):
        if 0 <= x < W and 0 <= y < H:
            im.putpixel((x, y), (max(0, min(255, c[0])), max(0, min(255, c[1])), max(0, min(255, c[2])), a))

    for p in mob.parts:
        fw, fh, w, h, d = footprint(p)
        u, v = p.u, p.v
        faces = {
            'top': (u + d, v, w, d), 'bottom': (u + d + w, v, w, d),
            'right': (u, v + d, d, h), 'front': (u + d, v + d, w, h),
            'left': (u + d + w, v + d, d, h), 'back': (u + 2 * d + w, v + d, w, h),
        }
        for fname, (fx, fy, fwid, fhei) in faces.items():
            shade = {'top': 18, 'bottom': -22, 'front': 0, 'back': -8, 'left': -10, 'right': -10}[fname]
            for yy in range(fhei):
                for xx in range(fwid):
                    n = rnd.randint(-p.noise, p.noise) + shade
                    c = [ch + n for ch in p.color]
                    if p.stripes:
                        period, scol = p.stripes
                        along = yy if fname not in ('top', 'bottom') else yy
                        if along % period == period - 1:
                            c = [ch + rnd.randint(-6, 6) for ch in scol]
                    if p.spots and rnd.random() < p.spots[1]:
                        c = [ch + rnd.randint(-8, 8) for ch in p.spots[0]]
                    put(fx + xx, fy + yy, c, p.alpha)
        for (fname, pts) in p.deco:
            fx, fy, fwid, fhei = faces[fname]
            for (xx, yy, col) in pts:
                if xx < 0: xx += fwid
                if yy < 0: yy += fhei
                put(fx + xx, fy + yy, col, 255 if len(col) < 4 else col[3])
    return im


def f(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    if s in ('-0', ''): s = '0'
    return s + 'F'


def java_model(mob, W, H):
    out = []
    cls = mob.cls
    anim = [p for p in mob.parts if p.anim]
    paths = []
    byname = {p.name: p for p in mob.parts}
    for p in anim:
        chain = [p.name]
        q = p
        while q.parent:
            q = byname[q.parent]; chain.append(q.name)
        paths.append('/'.join(reversed(chain)))
    out.append('    public static final class %s extends PandemicModel {' % cls)
    out.append('        private static final String[] PATHS = {%s};' % ', '.join('"%s"' % s for s in paths))
    out.append('        private static final int[] TAGS = {%s};' % ', '.join(str(p.anim[0]) for p in anim))
    def arr(i, default):
        return ', '.join(f(p.anim[i] if len(p.anim) > i else default) for p in anim)
    out.append('        private static final float[] A = {%s};' % arr(1, 1))
    out.append('        private static final float[] B = {%s};' % arr(2, 1))
    out.append('        private static final float[] PHASE = {%s};' % arr(3, 0))
    out.append('')
    out.append('        public %s(ModelPart root) { super(root, %s, PATHS, TAGS, A, B, PHASE); }' % (cls, 'true' if mob.translucent else 'false'))
    out.append('')
    out.append('        public static LayerDefinition createBodyLayer() {')
    out.append('            MeshDefinition mesh = new MeshDefinition();')
    out.append('            PartDefinition root = mesh.getRoot();')
    for p in mob.parts:
        x, y, z, w, h, d = p.box
        par = 'root' if p.parent is None else 'p_' + p.parent
        deform = '' if not p.inflate else ', new CubeDeformation(%s)' % f(p.inflate)
        out.append('            PartDefinition p_%s = %s.addOrReplaceChild("%s", CubeListBuilder.create().texOffs(%d, %d).addBox(%s, %s, %s, %s, %s, %s%s),' % (
            p.name, par, p.name, p.u, p.v, f(x), f(y), f(z), f(w), f(h), f(d), deform))
        out.append('                    PartPose.offsetAndRotation(%s, %s, %s, %s, %s, %s));' % (
            f(p.pivot[0]), f(p.pivot[1]), f(p.pivot[2]), f(p.rot[0]), f(p.rot[1]), f(p.rot[2])))
    out.append('            return LayerDefinition.create(mesh, %d, %d);' % (W, H))
    out.append('        }')
    out.append('    }')
    return '\n'.join(out)


MOBS = []

# ---------------------------------------------------------------- Чихающий зомби
m = Mob('SneezyZombieModel', 'sneezy_zombie'); MOBS.append(m)
SKIN = (110, 160, 95)
m.add('body', None, (-4, 0, -2, 8, 12, 4), (0, 0.5, 0), (0.25, 0, 0), (140, 170, 210), stripes=(3, (90, 110, 170)))
m.add('scarf', 'body', (-4.5, -0.5, -2.5, 9, 2, 5), (0, 0, 0), (0, 0, 0), (210, 40, 40), stripes=(2, (240, 240, 240)), noise=6)
m.add('scarf_end', 'body', (0, 0, 0, 2, 6, 1), (1.5, 1, -2.6), (-0.2, 0, 0.1), (210, 40, 40), stripes=(2, (240, 240, 240)), noise=6, anim=(WIGGLEX, 0.15, 0.12))
m.add('head', None, (-4, -8, -4, 8, 8, 8), (0, 0.5, -1.5), (0.15, 0, 0), SKIN, anim=(HEAD,),
      deco=[('front', [(1, 3, (40, 10, 10)), (2, 3, (180, 20, 20)), (5, 3, (180, 20, 20)), (6, 3, (40, 10, 10)),
                       (2, 6, (60, 30, 30)), (3, 6, (60, 30, 30)), (4, 6, (60, 30, 30)), (5, 6, (60, 30, 30)),
                       (1, 2, (70, 100, 60)), (6, 2, (70, 100, 60))]),
            ('top', [(x, y, (60, 50, 40)) for x in range(8) for y in range(8) if (x * 3 + y * 5) % 4 == 0])])
m.add('nose', 'head', (-1.5, -4.5, -6.5, 3, 3, 3), (0, 0, 0), (0, 0, 0), (235, 60, 60), noise=8,
      deco=[('front', [(0, 0, (255, 140, 140)), (1, 2, (120, 20, 20))])])
m.add('snot', 'nose', (-0.5, -1.5, -6, 1, 3, 1), (0, 0, 0), (0, 0, 0), (170, 230, 90), alpha=220, anim=(PULSE, 0.25, 0.25))
m.add('right_arm', None, (-3, -2, -2, 4, 12, 4), (-5, 2.5, 0), (0, 0, 0), SKIN, anim=(ZARM, 1, 1, 0),
      deco=[('top', [(x, y, (140, 170, 210)) for x in range(4) for y in range(4)])])
m.add('tissue', 'right_arm', (-2.5, 9, -3.5, 3, 3, 3), (0, 0, 0), (0, 0, 0), (245, 245, 245), noise=5,
      deco=[('front', [(1, 1, (190, 230, 120))])])
m.add('left_arm', None, (-1, -2, -2, 4, 12, 4), (5, 2.5, 0), (0, 0, 0), SKIN, anim=(ZARM, 1, 1, PI))
m.add('right_leg', None, (-2, 0, -2, 4, 12, 4), (-2, 12, 0.5), (0, 0, 0), (70, 70, 140), anim=(LEG, 1, 1, 0),
      deco=[('front', [(1, 8, SKIN), (2, 9, SKIN), (1, 9, SKIN)])])
m.add('left_leg', None, (-2, 0, -2, 4, 12, 4), (2, 12, 0.5), (0, 0, 0), (70, 70, 140), anim=(LEG, 1, 1, PI))

# ---------------------------------------------------------------- Нулевой пациент
m = Mob('PatientZeroModel', 'patient_zero'); MOBS.append(m)
SKIN = (120, 150, 110)
GOWN = (150, 200, 205)
m.add('body', None, (-6, 0, -4, 12, 12, 8), (0, 0, 0), (0.1, 0, 0), GOWN, spots=((120, 170, 175), 0.12),
      deco=[('back', [(5, y, (240, 240, 240)) for y in range(0, 12, 3)] + [(6, y, (240, 240, 240)) for y in range(0, 12, 3)]),
            ('front', [(x, 0, SKIN) for x in range(3, 9)])])
for i, (x, y, z) in enumerate([(-5, 2, -4.5), (3, 6, -4.5), (-2, 8, -4.5), (5.5, 3, -2), (-6.5, 7, 0), (1, 1, -4.5)]):
    m.add('pustule%d' % i, 'body', (0, 0, 0, 2, 2, 1) if abs(x) < 6 else (0, 0, 0, 1, 2, 2), (x, y, z), (0, 0, 0),
          (200, 210, 70), noise=10, anim=(PULSE, 0.12, 0.25, i * 1.3), deco=[('front', [(0, 0, (255, 255, 150))])])
m.add('head', None, (-4, -8, -4, 8, 8, 8), (0, 0, -1), (0, 0, 0), SKIN, anim=(HEAD,),
      deco=[('front', [(x, 1, (235, 235, 225)) for x in range(8)] + [(x, 2, (235, 235, 225)) for x in range(8)]
                      + [(2, 4, (255, 40, 40)), (5, 4, (20, 20, 20)), (6, 4, (20, 20, 20)), (2, 6, (60, 20, 20)), (3, 6, (60, 20, 20)),
                         (4, 6, (60, 20, 20)), (5, 6, (60, 20, 20)), (3, 7, (200, 210, 70))]),
            ('left', [(x, 1, (235, 235, 225)) for x in range(8)] + [(x, 2, (235, 235, 225)) for x in range(8)]),
            ('right', [(x, 1, (235, 235, 225)) for x in range(8)] + [(x, 2, (235, 235, 225)) for x in range(8)]),
            ('back', [(x, 1, (235, 235, 225)) for x in range(8)] + [(x, 2, (235, 235, 225)) for x in range(8)]),
            ('top', [(x, y, (235, 235, 225)) for x in range(8) for y in range(8) if (x + y) % 3 == 0])])
m.add('bandage_knot', 'head', (3, -7, 3, 2, 2, 2), (0, 0, 0), (0, 0, 0), (235, 235, 225), noise=5)
m.add('right_arm', None, (-4, -2, -2.5, 5, 13, 5), (-7, 2, 0), (0, 0, 0), SKIN, anim=(ZARM, 1, 1, 0),
      deco=[('front', [(1, 3, (170, 60, 60)), (2, 4, (170, 60, 60)), (3, 3, (220, 220, 220))])])
m.add('iv', 'right_arm', (-2, 3, -3.5, 1, 1, 1), (0, 0, 0), (0, 0, 0), (230, 230, 240), noise=4)
m.add('left_arm', None, (-1, -2, -2.5, 5, 13, 5), (7, 2, 0), (0, 0, 0), SKIN, anim=(ZARM, 1, 1, PI))
m.add('right_leg', None, (-2.5, 0, -2.5, 5, 12, 5), (-3, 12, 0), (0, 0, 0), SKIN, anim=(LEG, 1, 1, 0),
      deco=[('front', [(x, 0, GOWN) for x in range(5)] + [(x, 1, GOWN) for x in range(5)])])
m.add('left_leg', None, (-2.5, 0, -2.5, 5, 12, 5), (3, 12, 0), (0, 0, 0), SKIN, anim=(LEG, 1, 1, PI),
      deco=[('front', [(x, 0, GOWN) for x in range(5)] + [(x, 1, GOWN) for x in range(5)])])

# ---------------------------------------------------------------- Чумная крыса
m = Mob('PlagueRatModel', 'plague_rat'); MOBS.append(m)
FUR = (95, 85, 75)
m.add('body', None, (-3, -2.5, -5, 6, 5, 10), (0, 19.5, 0), (0, 0, 0), FUR, spots=((60, 90, 40), 0.06), anim=(BOB, 0.3, 0.15))
m.add('head', 'body', (-2.5, -2, -5, 5, 4, 5), (0, -0.5, -5), (0, 0, 0), FUR, anim=(HEAD,),
      deco=[('front', [(1, 1, (220, 30, 30)), (3, 1, (220, 30, 30))])])
m.add('snout', 'head', (-1.5, -0.5, -7, 3, 2, 2), (0, 0, 0), (0, 0, 0), (130, 115, 100),
      deco=[('front', [(0, 1, (240, 240, 230)), (2, 1, (240, 240, 230))])])
m.add('nose', 'head', (-0.5, -0.5, -7.6, 1, 1, 1), (0, 0, 0), (0, 0, 0), (240, 140, 160), noise=4)
m.add('ear_r', 'head', (-1, -2, 0, 2, 2, 1), (-2, -2, -1.5), (0, 0, -0.3), (220, 140, 150), noise=6)
m.add('ear_l', 'head', (-1, -2, 0, 2, 2, 1), (2, -2, -1.5), (0, 0, 0.3), (220, 140, 150), noise=6)
for i, (x, z) in enumerate([(-2, -3.5), (2, -3.5), (-2, 3.5), (2, 3.5)]):
    m.add('leg%d' % i, None, (-1, 0, -1, 2, 2, 2), (x, 22, z), (0, 0, 0), (220, 150, 150), noise=6,
          anim=(LEG, 1.6, 0.7, 0 if i in (0, 3) else PI))
m.add('tail', 'body', (-0.5, -0.5, 0, 1, 1, 11), (0, -0.5, 5), (-0.25, 0, 0), (215, 145, 155), noise=6, anim=(WIGGLE, 0.3, 0.35),
      stripes=(2, (190, 120, 130)))

# ---------------------------------------------------------------- Блоха-переросток
m = Mob('GiantFleaModel', 'giant_flea'); MOBS.append(m)
CH = (120, 45, 25)
m.add('body', None, (-3, -7, -3.5, 6, 8, 7), (0, 19, 0), (-0.15, 0, 0), CH, stripes=(2, (80, 25, 15)), anim=(BOB, 0.25, 0.3),
      deco=[('left', [(1, 1, (220, 160, 120)), (2, 1, (220, 160, 120))]), ('right', [(4, 1, (220, 160, 120)), (5, 1, (220, 160, 120))])])
m.add('head', 'body', (-2, -2, -3, 4, 4, 3), (0, -4, -3.5), (0.3, 0, 0), (100, 40, 22), anim=(HEAD,),
      deco=[('front', [(0, 1, (10, 10, 10)), (3, 1, (10, 10, 10))])])
m.add('mouth', 'head', (-0.5, 1, -3.5, 1, 5, 1), (0, 0, 0), (0.5, 0, 0), (60, 25, 15))
m.add('antenna_r', 'head', (-0.5, -3, 0, 1, 3, 1), (-1.5, -2, -2), (-0.3, 0, -0.3), (80, 30, 18), anim=(WIGGLEX, 0.4, 0.15))
m.add('antenna_l', 'head', (-0.5, -3, 0, 1, 3, 1), (1.5, -2, -2), (-0.3, 0, 0.3), (80, 30, 18), anim=(WIGGLEX, 0.4, 0.15, PI))
for i, (x, z) in enumerate([(-3, -2), (3, -2), (-3, 0.5), (3, 0.5)]):
    m.add('leg%d' % i, None, (-0.5, 0, -0.5, 1, 6, 1), (x, 18, z), (0, 0, 0.35 if x > 0 else -0.35), (90, 35, 20),
          anim=(BUGLEG, 1, 0.5, i * 1.6))
m.add('thigh_r', None, (-1, 0, -1, 2, 5, 3), (-3.2, 15, 2.5), (-0.9, 0, 0.2), (130, 50, 28), anim=(LEG, 1.5, 0.6, 0))
m.add('shin_r', 'thigh_r', (-0.5, 0, -0.5, 1, 8, 1), (0, 4.5, 1.5), (1.6, 0, 0), (100, 38, 22))
m.add('thigh_l', None, (-1, 0, -1, 2, 5, 3), (3.2, 15, 2.5), (-0.9, 0, -0.2), (130, 50, 28), anim=(LEG, 1.5, 0.6, PI))
m.add('shin_l', 'thigh_l', (-0.5, 0, -0.5, 1, 8, 1), (0, 4.5, 1.5), (1.6, 0, 0), (100, 38, 22))

# ---------------------------------------------------------------- Бацилла
m = Mob('BacillusModel', 'bacillus', translucent=True); MOBS.append(m)
PURPLE = (150, 70, 190)
m.add('core', None, (-3, -3, -6, 6, 6, 12), (0, 20, 0), (0, 0, 0), PURPLE, spots=((200, 120, 230), 0.10), anim=(BOB, 0.15, 0.6),
      deco=[('top', [(2, 4, (90, 30, 120)), (3, 5, (90, 30, 120)), (3, 6, (90, 30, 120)), (2, 7, (90, 30, 120))])])
m.add('cap_front', 'core', (-2, -2, -7, 4, 4, 1), (0, 0, 0), (0, 0, 0), (170, 90, 205),
      deco=[('front', [(0, 1, (255, 255, 255)), (0, 2, (20, 20, 20)), (3, 1, (255, 255, 255)), (3, 2, (20, 20, 20))])])
m.add('cap_back', 'core', (-2, -2, 6, 4, 4, 1), (0, 0, 0), (0, 0, 0), (170, 90, 205))
m.add('membrane', 'core', (-3, -3, -6, 6, 6, 12), (0, 0, 0), (0, 0, 0), (120, 230, 140), inflate=0.6, alpha=90, noise=20, anim=(PULSE, 0.2, 0.04))
for i, (x, y) in enumerate([(-1.5, -1.5), (1.5, -1.5), (-1.5, 1.5), (1.5, 1.5)]):
    m.add('flagellum%d' % i, 'core', (-0.5, -0.5, 0, 1, 1, 9), (x, y, 6.5), (y * 0.12, x * 0.15, 0), (200, 180, 120),
          anim=(WIGGLE, 0.9, 0.35, i * 1.5))
m.add('pilus0', 'core', (-0.5, -3, -0.5, 1, 3, 1), (0, -3, -3), (0, 0, 0), (200, 180, 120), anim=(WIGGLEX, 0.6, 0.3))
m.add('pilus1', 'core', (-0.5, -3, -0.5, 1, 3, 1), (0, -3, 2), (0, 0, 0), (200, 180, 120), anim=(WIGGLEX, 0.6, 0.3, 2))

# ---------------------------------------------------------------- Летучая мышь-вампир
m = Mob('VampireBatModel', 'vampire_bat'); MOBS.append(m)
BLK = (40, 32, 35)
m.add('body', None, (-2.5, 0, -2, 5, 7, 4), (0, 14, 0), (0.35, 0, 0), BLK, anim=(BOB, 0.35, 0.8))
m.add('head', 'body', (-2.5, -4, -2.5, 5, 4, 5), (0, 0, 0), (-0.25, 0, 0), BLK, anim=(HEAD,),
      deco=[('front', [(1, 1, (255, 30, 30)), (3, 1, (255, 30, 30)), (2, 2, (90, 60, 60))])])
m.add('ear_r', 'head', (-1, -5, -0.5, 2, 5, 1), (-1.8, -3, 0), (0, 0, -0.35), (60, 40, 45), deco=[('front', [(0, 2, (160, 90, 100)), (1, 3, (160, 90, 100))])])
m.add('ear_l', 'head', (-1, -5, -0.5, 2, 5, 1), (1.8, -3, 0), (0, 0, 0.35), (60, 40, 45), deco=[('front', [(1, 2, (160, 90, 100)), (0, 3, (160, 90, 100))])])
m.add('fang_r', 'head', (0, 0, 0, 1, 2, 1), (-1.5, -0.5, -2.6), (0, 0, 0), (250, 250, 245), noise=3)
m.add('fang_l', 'head', (0, 0, 0, 1, 2, 1), (0.5, -0.5, -2.6), (0, 0, 0), (250, 250, 245), noise=3)
m.add('wing_r', 'body', (-9, 0, 0, 9, 8, 1), (-2.5, 0.5, 0.5), (0, 0, 0), (110, 25, 30), anim=(WING, 1.3, 1.0, 0),
      deco=[('front', [(x, 0, BLK) for x in range(9)] + [(0, y, BLK) for y in range(6)] + [(4, y, BLK) for y in range(7)])])
m.add('wingtip_r', 'wing_r', (-7, 0, 0, 7, 6, 1), (-9, 0, 0), (0, 0, 0), (110, 25, 30), anim=(WING, 1.3, 0.5, 0.6),
      deco=[('front', [(x, 0, BLK) for x in range(7)] + [(3, y, BLK) for y in range(5)])])
m.add('wing_l', 'body', (0, 0, 0, 9, 8, 1), (2.5, 0.5, 0.5), (0, 0, 0), (110, 25, 30), anim=(WING, 1.3, -1.0, 0),
      deco=[('front', [(x, 0, BLK) for x in range(9)] + [(-1, y, BLK) for y in range(6)] + [(4, y, BLK) for y in range(7)])])
m.add('wingtip_l', 'wing_l', (0, 0, 0, 7, 6, 1), (9, 0, 0), (0, 0, 0), (110, 25, 30), anim=(WING, 1.3, -0.5, 0.6),
      deco=[('front', [(x, 0, BLK) for x in range(7)] + [(3, y, BLK) for y in range(5)])])
m.add('feet', 'body', (-1.5, 0, -0.5, 3, 3, 1), (0, 7, 0), (0.3, 0, 0), (70, 50, 50))

# ---------------------------------------------------------------- Комар (модель x2, рендер x0.5)
m = Mob('MosquitoModel', 'mosquito', translucent=True); MOBS.append(m)
m.add('thorax', None, (-2, -2, -3, 4, 4, 4), (0, 12, 0), (0, 0, 0), (70, 60, 55), anim=(BOB, 0.3, 0.8),
      deco=[('top', [(1, 1, (230, 230, 230)), (2, 1, (230, 230, 230)), (1, 2, (230, 230, 230)), (2, 2, (230, 230, 230))])])
m.add('abdomen', 'thorax', (-1.5, -1.5, 0, 3, 3, 9), (0, 0, 1), (-0.35, 0, 0), (40, 40, 45), stripes=(2, (235, 235, 235)), anim=(PULSE, 0.5, 0.05))
m.add('blood', 'abdomen', (-1, -1, 5, 2, 2, 3), (0, 0.5, 0), (0, 0, 0), (200, 20, 25), alpha=230)
m.add('head', 'thorax', (-1.5, -1.5, -3, 3, 3, 3), (0, 0, -3), (0.2, 0, 0), (60, 55, 50), anim=(HEAD,),
      deco=[('front', [(0, 0, (150, 20, 20)), (2, 0, (150, 20, 20)), (0, 1, (150, 20, 20)), (2, 1, (150, 20, 20))])])
m.add('proboscis', 'head', (-0.5, 0, -8, 1, 1, 8), (0, 0.5, -2.5), (0.5, 0, 0), (30, 25, 25))
m.add('antenna_r', 'head', (-0.5, -4, 0, 1, 4, 1), (-1, -1.5, -2.5), (-0.4, 0, -0.3), (40, 35, 35), anim=(WIGGLEX, 0.5, 0.1))
m.add('antenna_l', 'head', (-0.5, -4, 0, 1, 4, 1), (1, -1.5, -2.5), (-0.4, 0, 0.3), (40, 35, 35), anim=(WIGGLEX, 0.5, 0.1, 1))
m.add('wing_r', 'thorax', (-11, 0, -2, 11, 1, 4), (-1.5, -2, 0), (0, 0.3, 0), (200, 215, 230), alpha=120, noise=10, anim=(WING, 4.0, 0.6, 0))
m.add('wing_l', 'thorax', (0, 0, -2, 11, 1, 4), (1.5, -2, 0), (0, -0.3, 0), (200, 215, 230), alpha=120, noise=10, anim=(WING, 4.0, -0.6, 0))
for i, (x, z) in enumerate([(-2, -2.5), (2, -2.5), (-2, -1), (2, -1), (-2, 0.5), (2, 0.5)]):
    m.add('leg%d' % i, 'thorax', (-0.5, 0, -0.5, 1, 11, 1), (x, 1.5, z), ((z + 1) * 0.25, 0, 0.6 if x > 0 else -0.6),
          (45, 40, 40), stripes=(3, (220, 220, 220)), anim=(BUGLEG, 0.2, 0.15, i))

# ---------------------------------------------------------------- Муха (модель x2, рендер x0.5)
m = Mob('HouseflyModel', 'housefly', translucent=True); MOBS.append(m)
m.add('thorax', None, (-3, -3, -3, 6, 5, 6), (0, 14, 0), (0, 0, 0), (75, 75, 75), stripes=(2, (30, 30, 30)), anim=(BOB, 0.4, 0.6))
m.add('abdomen', 'thorax', (-2.5, -2.5, 0, 5, 4, 6), (0, 0.5, 3), (-0.2, 0, 0), (60, 90, 70), spots=((25, 25, 25), 0.3), anim=(PULSE, 0.4, 0.04))
m.add('head', 'thorax', (-3, -2.5, -3, 6, 5, 3), (0, -0.5, -3), (0, 0, 0), (55, 50, 45), anim=(HEAD,),
      deco=[('front', [(2, 3, (30, 25, 20)), (3, 3, (30, 25, 20)), (2, 4, (30, 25, 20)), (3, 4, (30, 25, 20))])])
for side, x in (('r', -3.2), ('l', 1.2)):
    m.add('eye_' + side, 'head', (0, 0, 0, 2, 4, 3), (x, -2.5, -2.8), (0, 0, 0), (190, 30, 25), noise=25, spots=((100, 10, 10), 0.3))
m.add('mouth', 'head', (-1, 0, -1, 2, 3, 2), (0, 2, -2), (0.3, 0, 0), (40, 35, 30))
m.add('wing_r', 'thorax', (-9, 0, -2, 9, 1, 6), (-2, -3, 0.5), (0, 0.5, 0), (190, 200, 210), alpha=110, noise=12, anim=(WING, 4.5, 0.5, 0),
      deco=[('top', [(x, 2, (90, 90, 100, 160)) for x in range(9)] + [(x, 4, (90, 90, 100, 160)) for x in range(9)])])
m.add('wing_l', 'thorax', (0, 0, -2, 9, 1, 6), (2, -3, 0.5), (0, -0.5, 0), (190, 200, 210), alpha=110, noise=12, anim=(WING, 4.5, -0.5, 0),
      deco=[('top', [(x, 2, (90, 90, 100, 160)) for x in range(9)] + [(x, 4, (90, 90, 100, 160)) for x in range(9)])])
for i, (x, z) in enumerate([(-3, -2), (3, -2), (-3, 0), (3, 0), (-3, 2), (3, 2)]):
    m.add('leg%d' % i, 'thorax', (-0.5, 0, -0.5, 1, 8, 1), (x, 1.5, z), (z * 0.2, 0, 0.7 if x > 0 else -0.7), (30, 30, 30),
          anim=(BUGLEG, 0.3, 0.2, i))

# ---------------------------------------------------------------- Клещ
m = Mob('TickModel', 'tick'); MOBS.append(m)
m.add('body', None, (-4, -3, -4, 8, 4, 10), (0, 21.5, 0), (0, 0, 0), (110, 45, 35), anim=(PULSE, 0.08, 0.04),
      deco=[('top', [(x, y, (60, 30, 20)) for x in range(1, 7) for y in range(0, 4)] + [(x, 4, (60, 30, 20)) for x in range(2, 6)])])
m.add('belly', 'body', (-3.5, -2.5, -3, 7, 3, 8), (0, 0, 0), (0, 0, 0), (150, 90, 80), inflate=0.4, alpha=255,
      deco=[('top', [(x, y, (120, 60, 50)) for x in range(7) for y in range(8) if (x * 7 + y) % 5 == 0])])
m.add('head', 'body', (-1.5, -1, -3, 3, 2, 3), (0, -0.5, -4), (0.15, 0, 0), (70, 35, 25), anim=(HEAD,))
m.add('fang_r', 'head', (-0.5, 0, -2, 1, 1, 2), (-0.8, 0, -3), (0.3, 0.2, 0), (40, 20, 15))
m.add('fang_l', 'head', (-0.5, 0, -2, 1, 1, 2), (0.8, 0, -3), (0.3, -0.2, 0), (40, 20, 15))
for i, z in enumerate([-3, -1, 1, 3]):
    m.add('leg_r%d' % i, None, (-6, -0.5, -0.5, 6, 1, 1), (-4, 21, z), (0, (z) * -0.15, -0.45), (70, 35, 25), anim=(BUGLEG, 1, 0.4, i * 1.4))
    m.add('leg_l%d' % i, None, (0, -0.5, -0.5, 6, 1, 1), (4, 21, z), (0, (z) * 0.15, 0.45), (70, 35, 25), anim=(BUGLEG, 1, 0.4, i * 1.4 + PI))

# ---------------------------------------------------------------- Голубь
m = Mob('PigeonModel', 'pigeon'); MOBS.append(m)
GREY = (140, 145, 160)
m.add('body', None, (-3, -3, -4, 6, 6, 8), (0, 18, 0), (-0.2, 0, 0), GREY, anim=(BOB, 0.5, 0.15),
      deco=[('bottom', [(x, y, (170, 175, 185)) for x in range(6) for y in range(8)])])
m.add('neck', 'body', (-2, -4, -2, 4, 4, 4), (0, -1, -3), (0.2, 0, 0), (100, 130, 120), spots=((130, 80, 150), 0.35), noise=18)
m.add('head', None, (-2, -3, -2, 4, 3, 4), (0, 13, -4), (0, 0, 0), (120, 125, 140), anim=(PECK, 1, 1.2),
      deco=[('right', [(1, 1, (240, 120, 30)), (2, 1, (20, 20, 20))]), ('left', [(1, 1, (240, 120, 30)), (2, 1, (20, 20, 20))])])
m.add('beak', 'head', (-0.5, -1.5, -4, 1, 1, 2), (0, 0, 0), (0, 0, 0), (60, 55, 55), deco=[('top', [(0, 1, (240, 240, 240))])])
m.add('wing_r', 'body', (-1, 0, 0, 1, 5, 8), (-3, -2.5, -3.5), (0, 0, 0), (130, 135, 150), anim=(FOLD, 1, 1.0),
      deco=[('right', [(y, 2, (60, 60, 70)) for y in range(2, 6)] + [(y, 4, (60, 60, 70)) for y in range(3, 7)])])
m.add('wing_l', 'body', (0, 0, 0, 1, 5, 8), (3, -2.5, -3.5), (0, 0, 0), (130, 135, 150), anim=(FOLD, 1, -1.0),
      deco=[('left', [(y, 2, (60, 60, 70)) for y in range(2, 6)] + [(y, 4, (60, 60, 70)) for y in range(3, 7)])])
m.add('tail', 'body', (-2.5, 0, 0, 5, 1, 5), (0, -2, 3.5), (-0.25, 0, 0), (120, 125, 140), anim=(WIGGLEX, 0.2, 0.08),
      deco=[('top', [(x, 4, (40, 40, 45)) for x in range(5)] + [(x, 3, (40, 40, 45)) for x in range(5)])])
m.add('leg_r', None, (-0.5, 0, -0.5, 1, 4, 1), (-1.5, 20, 0.5), (0, 0, 0), (220, 110, 120), anim=(LEG, 1.6, 0.9, 0))
m.add('foot_r', 'leg_r', (-1, 3, -2, 2, 1, 2), (0, 0, 0), (0, 0, 0), (220, 110, 120))
m.add('leg_l', None, (-0.5, 0, -0.5, 1, 4, 1), (1.5, 20, 0.5), (0, 0, 0), (220, 110, 120), anim=(LEG, 1.6, 0.9, PI))
m.add('foot_l', 'leg_l', (-1, 3, -2, 2, 1, 2), (0, 0, 0), (0, 0, 0), (220, 110, 120))

# ---------------------------------------------------------------- Таракан
m = Mob('CockroachModel', 'cockroach'); MOBS.append(m)
BR = (120, 65, 30)
m.add('body', None, (-3, -2, -4, 6, 2, 10), (0, 22, 0), (0, 0, 0), BR, anim=(BOB, 0.5, 0.08),
      deco=[('top', [(2, y, (70, 35, 15)) for y in range(10)] + [(3, y, (70, 35, 15)) for y in range(10)]
                    + [(x, y, (170, 100, 50)) for x in (0, 5) for y in range(0, 10, 2)])])
m.add('shield', 'body', (-2.5, -2, -3, 5, 2, 3), (0, 0, -4), (0, 0, 0), (200, 150, 90),
      deco=[('top', [(1, 1, (60, 30, 10)), (3, 1, (60, 30, 10)), (1, 2, (60, 30, 10)), (3, 2, (60, 30, 10))])])
m.add('head', 'shield', (-1.5, -1, -2, 3, 2, 2), (0, 0, -3), (0.2, 0, 0), (90, 50, 25), anim=(HEAD,),
      deco=[('front', [(0, 0, (20, 15, 10)), (2, 0, (20, 15, 10))])])
m.add('antenna_r', 'head', (-0.5, -0.5, -13, 1, 1, 13), (-1, -0.5, -1.5), (-0.25, 0.35, 0), (80, 45, 20), anim=(WIGGLE, 0.35, 0.18))
m.add('antenna_l', 'head', (-0.5, -0.5, -13, 1, 1, 13), (1, -0.5, -1.5), (-0.25, -0.35, 0), (80, 45, 20), anim=(WIGGLE, 0.35, 0.18, 2))
m.add('cercus_r', 'body', (-0.5, -0.5, 0, 1, 1, 3), (-1.5, -1, 6), (0.2, -0.4, 0), (100, 55, 25), anim=(WIGGLE, 0.3, 0.1))
m.add('cercus_l', 'body', (-0.5, -0.5, 0, 1, 1, 3), (1.5, -1, 6), (0.2, 0.4, 0), (100, 55, 25), anim=(WIGGLE, 0.3, 0.1, 1))
for i, z in enumerate([-3, 0, 3]):
    m.add('leg_r%d' % i, None, (-5, 0, -0.5, 5, 1, 1), (-3, 22.5, z), (0, z * -0.12, -0.4), (90, 50, 25), anim=(BUGLEG, 1.4, 0.6, i * 2.1))
    m.add('leg_l%d' % i, None, (0, 0, -0.5, 5, 1, 1), (3, 22.5, z), (0, z * 0.12, 0.4), (90, 50, 25), anim=(BUGLEG, 1.4, 0.6, i * 2.1 + PI))

# ---------------------------------------------------------------- Доктор
m = Mob('DoctorModel', 'doctor'); MOBS.append(m)
SKIN = (225, 180, 150)
COAT = (240, 242, 245)
m.add('body', None, (-4, 0, -2, 8, 12, 4), (0, 0, 0), (0, 0, 0), COAT, noise=6,
      deco=[('front', [(3, y, (200, 205, 215)) for y in range(12)] + [(4, y, (200, 205, 215)) for y in range(12)]
                      + [(1, 3, (220, 30, 30)), (0, 3, (220, 30, 30)), (2, 3, (220, 30, 30)), (1, 2, (220, 30, 30)), (1, 4, (220, 30, 30))]
                      + [(6, 2, (40, 90, 200)), (6, 3, (40, 90, 200)), (6, 4, (240, 200, 40))]
                      + [(3, 0, (90, 140, 210)), (4, 0, (90, 140, 210)), (3, 1, (40, 40, 60)), (4, 1, (40, 40, 60))])])
# стетоскоп
m.add('stetho_l', 'body', (0, 0, 0, 1, 6, 1), (-2.5, 0.2, -2.6), (0, 0, 0), (40, 40, 45), noise=4)
m.add('stetho_r', 'body', (0, 0, 0, 1, 6, 1), (1.5, 0.2, -2.6), (0, 0, 0), (40, 40, 45), noise=4)
m.add('stetho_head', 'body', (0, 0, 0, 2, 2, 1), (-0.5, 6, -2.8), (0, 0, 0), (190, 195, 205), noise=4, anim=(WIGGLEX, 0.12, 0.08))
m.add('head', None, (-4, -8, -4, 8, 8, 8), (0, 0, 0), (0, 0, 0), SKIN, anim=(HEAD,),
      deco=[('front', [(1, 3, (255, 255, 255)), (2, 3, (60, 90, 160)), (5, 3, (60, 90, 160)), (6, 3, (255, 255, 255)),
                       (1, 2, (90, 60, 40)), (2, 2, (90, 60, 40)), (5, 2, (90, 60, 40)), (6, 2, (90, 60, 40))]
                      + [(x, y, (130, 200, 220)) for x in range(8) for y in (5, 6, 7)]
                      + [(x, 0, (200, 200, 205)) for x in range(8)]),
            ('top', [(x, y, (200, 200, 205)) for x in range(8) for y in range(8)]),
            ('left', [(x, 0, (200, 200, 205)) for x in range(8)] + [(x, 1, (200, 200, 205)) for x in range(8)] + [(2, 5, (240, 240, 240))]),
            ('right', [(x, 0, (200, 200, 205)) for x in range(8)] + [(x, 1, (200, 200, 205)) for x in range(8)] + [(5, 5, (240, 240, 240))]),
            ('back', [(x, y, (200, 200, 205)) for x in range(8) for y in range(3)])])
# лобный рефлектор
m.add('mirror', 'head', (-1.5, -9.2, -4.6, 3, 3, 1), (0, 0, 0), (0, 0, 0), (230, 235, 240), noise=3,
      deco=[('front', [(1, 1, (140, 200, 255)), (0, 0, (255, 255, 255))])])
m.add('mirror_band', 'head', (-4.3, -8.0, -4.3, 8.6, 1, 8.6), (0, 0, 0), (0, 0, 0), (60, 60, 70), noise=4)
m.add('nose', 'head', (-1, -4, -5, 2, 2, 1), (0, 0, 0), (0, 0, 0), (130, 200, 220), noise=4)
m.add('right_arm', None, (-3, -2, -2, 4, 12, 4), (-5, 2, 0), (0, 0, 0), COAT, anim=(LEG, 1, 0.8, PI), noise=6,
      deco=[('front', [(x, 11, SKIN) for x in range(4)] + [(x, 10, SKIN) for x in range(4)])])
m.add('syringe', 'right_arm', (-1.5, 9, -4.5, 1, 1, 4), (0, 0, 0), (0, 0, 0), (200, 230, 255), noise=4,
      deco=[('top', [(0, 2, (230, 40, 40)), (0, 3, (230, 40, 40))])])
m.add('left_arm', None, (-1, -2, -2, 4, 12, 4), (5, 2, 0), (0, 0, 0), COAT, anim=(LEG, 1, 0.8, 0), noise=6,
      deco=[('front', [(x, 11, SKIN) for x in range(4)] + [(x, 10, SKIN) for x in range(4)])])
m.add('clipboard', 'left_arm', (0.5, 6, -3.5, 1, 5, 4), (0, 0, 0), (0, 0, 0), (150, 100, 60), noise=6,
      deco=[('left', [(x, y, (245, 245, 240)) for x in range(4) for y in range(1, 5)] + [(1, 2, (40, 40, 40)), (2, 3, (40, 40, 40))])])
m.add('right_leg', None, (-2, 0, -2, 4, 12, 4), (-2, 12, 0), (0, 0, 0), (60, 120, 130), anim=(LEG, 1, 1, 0), noise=6,
      deco=[('front', [(x, y, COAT) for x in range(4) for y in range(4)] + [(x, 11, (240, 240, 240)) for x in range(4)])])
m.add('left_leg', None, (-2, 0, -2, 4, 12, 4), (2, 12, 0), (0, 0, 0), (60, 120, 130), anim=(LEG, 1, 1, PI), noise=6,
      deco=[('front', [(x, y, COAT) for x in range(4) for y in range(4)] + [(x, 11, (240, 240, 240)) for x in range(4)])])

# ---------------------------------------------------------------- Заразный скелет
m = Mob('InfectedSkeletonModel', 'infected_skeleton'); MOBS.append(m)
BONE = (215, 210, 185)
SLIME = (110, 200, 60)
m.add('spine', None, (-1, 0, -1, 2, 12, 2), (0, 0, 0), (0.15, 0, 0), BONE, noise=10,
      deco=[('front', [(0, y, (170, 165, 140)) for y in range(0, 12, 2)])])
for i, y in enumerate((2, 4, 6, 8)):
    w = 8 if i < 3 else 6
    m.add('rib%d' % i, 'spine', (-w / 2, 0, -3, w, 1, 4), (0, y, 0), (0, 0, 0), BONE, noise=10,
          deco=[('front', [(x, 0, (170, 165, 140)) for x in range(1, w - 1, 2)])], anim=(PULSE, 0.06, 0.4, i * 0.5))
m.add('heart', 'spine', (-1.5, 3, -2, 3, 3, 2), (0, 0, 0), (0, 0, 0), SLIME, alpha=210, anim=(PULSE, 0.2, 0.35))
m.add('pelvis', 'spine', (-3.5, 11, -1.5, 7, 2, 3), (0, 0, 0), (0, 0, 0), BONE, noise=10)
m.add('head', None, (-4, -8, -4, 8, 8, 8), (0, 0, -0.5), (0, 0, 0), BONE, anim=(HEAD,), spots=(SLIME, 0.12),
      deco=[('front', [(1, 3, (20, 20, 20)), (2, 3, (120, 255, 60)), (1, 4, (20, 20, 20)), (2, 4, (20, 20, 20)),
                       (5, 3, (120, 255, 60)), (6, 3, (20, 20, 20)), (5, 4, (20, 20, 20)), (6, 4, (20, 20, 20)),
                       (3, 5, (40, 40, 40)), (4, 5, (40, 40, 40)),
                       (1, 6, (30, 30, 30)), (2, 7, (230, 225, 200)), (3, 6, (30, 30, 30)), (4, 7, (230, 225, 200)), (5, 6, (30, 30, 30)), (6, 7, (230, 225, 200))]),
            ('top', [(3, y, (150, 140, 120)) for y in range(2, 7)])])
m.add('drip', 'head', (0, 0, 0, 1, 3, 1), (1.5, -1, -4.3), (0, 0, 0), SLIME, alpha=220, anim=(PULSE, 0.3, 0.3))
m.add('jaw', 'head', (-3, 0, -4, 6, 1, 5), (0, -0.5, 0), (0.1, 0, 0), BONE, noise=8, anim=(WIGGLEX, 0.15, 0.2))
m.add('right_arm', None, (-1, -1, -1, 2, 12, 2), (-5, 2, 0), (0, 0, 0), BONE, anim=(ZARM, 1, 1, 0), noise=10,
      deco=[('front', [(0, 5, SLIME), (1, 6, SLIME)])])
m.add('right_claw', 'right_arm', (-1.5, 11, -1.5, 3, 2, 3), (0, 0, 0), (0, 0, 0), (60, 140, 40), noise=10)
m.add('left_arm', None, (-1, -1, -1, 2, 12, 2), (5, 2, 0), (0, 0, 0), BONE, anim=(ZARM, 1, 1, PI), noise=10)
m.add('left_claw', 'left_arm', (-1.5, 11, -1.5, 3, 2, 3), (0, 0, 0), (0, 0, 0), (60, 140, 40), noise=10)
m.add('right_leg', None, (-1, 0, -1, 2, 12, 2), (-2, 12, 0.5), (0, 0, 0), BONE, anim=(LEG, 1, 1, 0), noise=10)
m.add('left_leg', None, (-1, 0, -1, 2, 12, 2), (2, 12, 0.5), (0, 0, 0), BONE, anim=(LEG, 1, 1, PI), noise=10,
      deco=[('front', [(0, 3, SLIME), (1, 4, SLIME), (0, 8, SLIME)])])
# ошмётки слизи на рёбрах
for i, (x, y, z) in enumerate([(-3.5, 2.5, -3.2), (2, 5.5, -3.2), (-1, 8.5, -3.2)]):
    m.add('goo%d' % i, 'spine', (0, 0, 0, 2, 1, 1), (x, y, z), (0, 0, 0), SLIME, alpha=220, anim=(PULSE, 0.15, 0.3, i))

# ---------------------------------------------------------------- Глиста
m = Mob('WormModel', 'worm'); MOBS.append(m)
PINK = (235, 175, 170)
m.add('seg0', None, (-1.25, -1.25, -2, 2.5, 2.5, 2), (0, 22.75, -6), (0, 0, 0), PINK, noise=8, anim=(WIGGLE, 0.35, 0.25),
      deco=[('front', [(0, 0, (30, 10, 10)), (1, 1, (120, 30, 40)), (2, 0, (30, 10, 10))])])
prev = 'seg0'
for i in range(1, 8):
    w = 2.2 - i * 0.12
    m.add('seg%d' % i, prev, (-w / 2, -w / 2, 0, w, w, 2), (0, 0, 0 if i == 1 else 2), (0, 0, 0),
          (235 - i * 4, 170 - i * 3, 165 - i * 3), noise=10, stripes=(1, (210, 140, 140)) if i % 2 else None,
          anim=(WIGGLE, 0.35, 0.3, -i * 0.7))
    prev = 'seg%d' % i

# ---------------------------------------------------------------- Огромный глист (босс)
m = Mob('GiantWormModel', 'giant_worm'); MOBS.append(m)
GW = (220, 150, 150)
TEETH = [(x, y, (245, 240, 220)) for x, y in [(2, 2), (4, 1), (6, 1), (8, 2), (1, 4), (9, 4), (1, 6), (9, 6), (2, 8), (4, 9), (6, 9), (8, 8)]]
MAW = [(x, y, (70, 10, 15)) for x in range(2, 9) for y in range(2, 9) if (x - 5) ** 2 + (y - 5) ** 2 <= 9]
m.add('head', None, (-5.5, -5.5, -5, 11, 11, 5), (0, 18.5, -16), (0, 0, 0), (200, 120, 125), noise=10, anim=(HEAD,),
      deco=[('front', MAW + TEETH), ('top', [(2, 1, (20, 5, 5)), (8, 1, (20, 5, 5)), (2, 2, (255, 60, 40)), (8, 2, (255, 60, 40))])])
m.add('lip', 'head', (-6, -6, -5.5, 12, 12, 1), (0, 0, 0), (0, 0, 0), (170, 60, 70), noise=8,
      deco=[('front', [(x, y, (60, 5, 10)) for x in range(3, 9) for y in range(3, 9)])], anim=(PULSE, 0.25, 0.05))
prev = None
for i in range(10):
    w = 10 - i * 0.6
    m.add('body%d' % i, prev, (-w / 2, -w / 2, 0, w, w, 4), (0, 18.5, -16) if prev is None else (0, 0, 4), (0, 0, 0),
          (GW[0] - i * 3, GW[1] - i * 4, GW[2] - i * 3), noise=12, spots=((240, 190, 180), 0.05),
          stripes=(1, (180, 100, 110)) if i % 2 == 0 else None, anim=(WIGGLE, 0.2, 0.12 if i else 0.06, -i * 0.6))
    prev = 'body%d' % i
for i, (x, y) in enumerate([(-5, -3), (5, -3), (-4, 4), (4, 4), (0, -5.5)]):
    m.add('feeler%d' % i, 'head', (-0.5, -0.5, -5, 1, 1, 5), (x, y, -5), (y * 0.06, x * 0.06, 0), (240, 170, 170), noise=6,
          anim=(WIGGLEX, 0.5, 0.25, i * 1.3))

# ---------------------------------------------------------------- Маленькая какашка
m = Mob('PoopModel', 'poop'); MOBS.append(m)
BRN = (110, 66, 30)
m.add('base', None, (-4, -3, -4, 8, 3, 8), (0, 24, 0), (0, 0, 0), BRN, noise=16, anim=(BOB, 0.6, 0.4),
      deco=[('front', [(2, 1, (40, 15, 5)), (3, 2, (40, 15, 5)), (4, 2, (40, 15, 5)), (5, 1, (40, 15, 5)), (3, 1, (240, 240, 230))])])
m.add('mid', 'base', (-3, -3, -3, 6, 3, 6), (0, -3, 0), (0, 0, 0), (120, 72, 34), noise=16, anim=(WIGGLE, 0.4, 0.1),
      deco=[('front', [(0, 0, (20, 10, 5)), (1, 1, (20, 10, 5)), (5, 0, (20, 10, 5)), (4, 1, (20, 10, 5)),
                       (1, 2, (250, 250, 250)), (4, 2, (250, 250, 250))])])
m.add('top', 'mid', (-2, -2, -2, 4, 2, 4), (0, -3, 0), (0, 0, 0), (128, 78, 38), noise=16, anim=(WIGGLE, 0.5, 0.15, 1))
m.add('tip', 'top', (-1, -2, -1, 2, 2, 2), (0, -2, 0), (0, 0, 0.3), (135, 84, 42), noise=12, anim=(WIGGLEX, 0.7, 0.2, 2))
m.add('fly_r', 'tip', (0, 0, 0, 1, 1, 1), (-3, -4, 0), (0, 0, 0), (30, 30, 30), noise=4, anim=(BOB, 1.6, 1.0))
m.add('fly_l', 'tip', (0, 0, 0, 1, 1, 1), (3, -3, 1), (0, 0, 0), (30, 30, 30), noise=4, anim=(BOB, 1.4, 1.0, 2))


# ---------------------------------------------------------------- вывод
java = ['package ru.pandemic.client.model;', '',
        '// АВТОМАТИЧЕСКИ СГЕНЕРИРОВАНО tools/models.py — не редактируйте руками.', '',
        'import net.minecraft.client.model.geom.ModelPart;',
        'import net.minecraft.client.model.geom.PartPose;',
        'import net.minecraft.client.model.geom.builders.CubeDeformation;',
        'import net.minecraft.client.model.geom.builders.CubeListBuilder;',
        'import net.minecraft.client.model.geom.builders.LayerDefinition;',
        'import net.minecraft.client.model.geom.builders.MeshDefinition;',
        'import net.minecraft.client.model.geom.builders.PartDefinition;', '',
        '/** Уникальные модели всех мобов мода «Пандемия». */',
        'public final class PandemicModels {', '    private PandemicModels() {}', '']
for i, mob in enumerate(MOBS):
    W, H = pack(mob)
    paint(mob, W, H, seed=1000 + i).save(os.path.join(TEX, mob.tex + '.png'))
    java.append(java_model(mob, W, H))
    java.append('')
    print(mob.cls, W, H, len(mob.parts), 'parts')
java.append('}')
open(JAVA, 'w').write('\n'.join(java) + '\n')

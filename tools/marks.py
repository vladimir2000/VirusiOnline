# Генерирует «метки болезней» поверх скина игрока: фурункул на лице, гипс, повязку и т.д.
# Каждая метка — прозрачная текстура 64x64 в раскладке скина игрока.
# Рисуем и на базовом слое, и на внешнем (шляпа/куртка), чтобы метку было видно поверх любого скина.
# Запуск: python3 tools/marks.py
import os, random
from PIL import Image

OUT = os.path.join(os.path.dirname(__file__), '..', 'src/main/resources/assets/pandemic/textures/entity/marks')
os.makedirs(OUT, exist_ok=True)

# (u, v, ширина, высота) граней для базового и внешнего слоя
FACES = {
    'head': {'top': (8, 0, 8, 8), 'bottom': (16, 0, 8, 8), 'right': (0, 8, 8, 8), 'front': (8, 8, 8, 8),
             'left': (16, 8, 8, 8), 'back': (24, 8, 8, 8)},
    'body': {'top': (20, 16, 8, 4), 'right': (16, 20, 4, 12), 'front': (20, 20, 8, 12), 'left': (28, 20, 4, 12),
             'back': (32, 20, 8, 12)},
    'rarm': {'top': (44, 16, 4, 4), 'right': (40, 20, 4, 12), 'front': (44, 20, 4, 12), 'left': (48, 20, 4, 12),
             'back': (52, 20, 4, 12), 'bottom': (48, 16, 4, 4)},
    'larm': {'top': (36, 48, 4, 4), 'right': (32, 52, 4, 12), 'front': (36, 52, 4, 12), 'left': (40, 52, 4, 12),
             'back': (44, 52, 4, 12), 'bottom': (40, 48, 4, 4)},
    'rleg': {'right': (0, 20, 4, 12), 'front': (4, 20, 4, 12), 'left': (8, 20, 4, 12), 'back': (12, 20, 4, 12)},
    'lleg': {'right': (16, 52, 4, 12), 'front': (20, 52, 4, 12), 'left': (24, 52, 4, 12), 'back': (28, 52, 4, 12)},
}
# смещение внешнего слоя относительно базового
OVER = {'head': (32, 0), 'body': (0, 16), 'rarm': (0, 16), 'larm': (16, 0), 'rleg': (0, 16), 'lleg': (-16, 0)}

im = None


def put(part, face, x, y, c, layers=(0, 1)):
    u, v, w, h = FACES[part][face]
    if x < 0: x += w
    if y < 0: y += h
    if not (0 <= x < w and 0 <= y < h): return
    if len(c) == 3: c = c + (255,)
    for l in layers:
        du, dv = OVER[part] if l else (0, 0)
        im.putpixel((u + du + x, v + dv + y), c)


def fill(part, face, x0, y0, x1, y1, c, layers=(0, 1)):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(part, face, x, y, c, layers)


def around(part, y0, y1, c, faces=('front', 'right', 'left', 'back'), layers=(0, 1)):
    for f in faces:
        w = FACES[part][f][2]
        fill(part, f, 0, y0, w - 1, y1, c, layers)


R = random.Random(7)
MARKS = {}


def mark(fn):
    MARKS[fn.__name__] = fn
    return fn


# ---- лицо: глаза в ряду 4 (x 1-2 и 5-6), нос — ряд 5 (x 3-4), рот — ряд 6 (x 2-5)
@mark
def boil():
    # большой фурункул на щеке + поменьше на лбу и на шее
    for (x, y) in [(0, 5), (1, 5), (0, 6), (1, 6)]:
        put('head', 'front', x, y, (200, 40, 40))
    put('head', 'front', 1, 5, (250, 230, 90))
    put('head', 'front', 0, 4, (230, 120, 110)); put('head', 'front', 2, 6, (230, 120, 110))
    put('head', 'front', 5, 1, (210, 50, 50)); put('head', 'front', 6, 1, (250, 220, 80))
    put('head', 'right', 5, 6, (210, 50, 50)); put('head', 'right', 5, 5, (250, 230, 90))
    put('body', 'front', 2, 1, (210, 50, 50)); put('body', 'front', 3, 1, (250, 220, 80))


@mark
def red_nose():
    fill('head', 'front', 3, 5, 4, 5, (235, 40, 40))
    put('head', 'front', 3, 6, (200, 60, 60)); put('head', 'front', 4, 6, (200, 60, 60))
    put('head', 'front', 3, 4, (240, 110, 110))


@mark
def snot():
    red_nose()
    put('head', 'front', 3, 6, (150, 220, 70)); put('head', 'front', 3, 7, (130, 200, 60))
    put('head', 'bottom', 3, 0, (130, 200, 60))
    put('head', 'front', 4, 6, (170, 230, 90, 200))


@mark
def swollen_cheeks():
    for x0 in (0, 6):
        fill('head', 'front', x0, 5, x0 + 1, 6, (240, 140, 140))
    for f in ('right', 'left'):
        fill('head', f, 2, 5, 6, 7, (235, 150, 145))


@mark
def blue_lips():
    fill('head', 'front', 2, 6, 5, 6, (70, 80, 200))
    fill('head', 'front', 3, 7, 4, 7, (90, 100, 210))


@mark
def yellow_eyes():
    for x in (1, 2, 5, 6):
        put('head', 'front', x, 4, (240, 210, 40))
    put('head', 'front', 2, 4, (120, 90, 20)); put('head', 'front', 5, 4, (120, 90, 20))


@mark
def red_eyes():
    for x in (1, 2, 5, 6):
        put('head', 'front', x, 4, (230, 60, 60))
        put('head', 'front', x, 5, (150, 50, 60, 200))
    put('head', 'front', 2, 4, (60, 10, 10)); put('head', 'front', 5, 4, (60, 10, 10))


@mark
def dark_circles():
    for x in (1, 2, 5, 6):
        put('head', 'front', x, 5, (70, 40, 90, 230))
    put('head', 'front', 1, 3, (40, 30, 40, 200)); put('head', 'front', 6, 3, (40, 30, 40, 200))


@mark
def tears():
    for x in (1, 6):
        for y in (5, 6, 7):
            put('head', 'front', x, y, (110, 180, 255, 230))
    put('head', 'front', 2, 6, (160, 210, 255, 200)); put('head', 'front', 5, 6, (160, 210, 255, 200))


@mark
def head_bandage():
    around('head', 1, 2, (245, 245, 240))
    fill('head', 'top', 0, 3, 7, 4, (245, 245, 240))
    put('head', 'front', 5, 1, (200, 30, 30)); put('head', 'front', 6, 1, (200, 30, 30)); put('head', 'front', 6, 2, (170, 30, 30))
    put('head', 'back', 3, 3, (245, 245, 240)); put('head', 'back', 4, 3, (245, 245, 240)); put('head', 'back', 4, 4, (245, 245, 240))


@mark
def eye_patch():
    fill('head', 'front', 0, 3, 3, 5, (25, 25, 25))
    for i in range(4, 8):
        put('head', 'front', i, 3 - (i - 4) // 2, (40, 30, 30))
    around('head', 2, 2, (40, 30, 30), faces=('right', 'left', 'back'))


@mark
def cataract():
    for x in (1, 2):
        put('head', 'front', x, 4, (225, 230, 235))
    put('head', 'front', 5, 4, (200, 205, 215)); put('head', 'front', 6, 4, (225, 230, 235))


@mark
def glasses():
    for x0 in (0, 4):
        fill('head', 'front', x0, 3, x0 + 3, 3, (20, 20, 20)); fill('head', 'front', x0, 5, x0 + 3, 5, (20, 20, 20))
        put('head', 'front', x0, 4, (20, 20, 20)); put('head', 'front', x0 + 3, 4, (20, 20, 20))
        put('head', 'front', x0 + 1, 4, (170, 220, 255, 140)); put('head', 'front', x0 + 2, 4, (170, 220, 255, 140))
    fill('head', 'right', 0, 4, 7, 4, (20, 20, 20)); fill('head', 'left', 0, 4, 7, 4, (20, 20, 20))


@mark
def stitches():
    for y in range(2, 11):
        put('body', 'front', 3, y, (150, 30, 30))
        if y % 2 == 0:
            put('body', 'front', 2, y, (20, 20, 20)); put('body', 'front', 4, y, (20, 20, 20))
    fill('body', 'front', 5, 7, 7, 9, (245, 245, 240))
    put('body', 'front', 6, 8, (200, 40, 40))


@mark
def arm_cast():
    for f in ('front', 'right', 'left', 'back'):
        fill('rarm', f, 0, 3, FACES['rarm'][f][2] - 1, 11, (240, 240, 235))
    fill('rarm', 'bottom', 0, 0, 3, 3, (240, 240, 235))
    put('rarm', 'front', 1, 6, (40, 90, 200)); put('rarm', 'front', 2, 7, (200, 40, 40))  # автографы друзей
    # перевязь
    for y in range(0, 12):
        put('body', 'front', min(7, y * 7 // 11), y, (90, 140, 210))


@mark
def leg_cast():
    for f in ('front', 'right', 'left', 'back'):
        fill('rleg', f, 0, 2, 3, 11, (240, 240, 235))
    put('rleg', 'front', 1, 5, (40, 90, 200)); put('rleg', 'front', 2, 8, (40, 160, 60))


@mark
def foam():
    fill('head', 'front', 1, 6, 6, 7, (250, 250, 250))
    put('head', 'front', 2, 7, (220, 235, 240)); put('head', 'front', 5, 6, (230, 240, 245))
    fill('head', 'bottom', 2, 0, 5, 1, (250, 250, 250))
    put('body', 'front', 3, 0, (250, 250, 250)); put('body', 'front', 4, 1, (240, 245, 250))
    for x in (1, 2, 5, 6):
        put('head', 'front', x, 4, (220, 30, 30))


@mark
def vomit():
    fill('head', 'front', 2, 6, 5, 7, (130, 190, 50))
    put('head', 'front', 3, 7, (160, 210, 60))
    fill('head', 'bottom', 2, 0, 5, 2, (130, 190, 50))
    for y in range(0, 5):
        put('body', 'front', 3 + (y % 2), y, (130, 190, 50))
    put('body', 'front', 2, 3, (150, 200, 60))


@mark
def rainbow_vomit():
    cols = [(230, 40, 40), (240, 140, 30), (240, 230, 40), (60, 200, 60), (50, 120, 230), (150, 60, 220)]
    for i, c in enumerate(cols):
        put('head', 'front', 2 + i % 4, 6 + i // 4, c)
        put('body', 'front', 2 + i % 4, i // 2, c)
        put('head', 'bottom', 2 + i % 4, i // 4, c)


@mark
def sweat():
    for (x, y) in [(1, 1), (5, 0), (6, 2), (2, 2), (0, 3), (7, 4)]:
        put('head', 'front', x, y, (150, 210, 255, 230))
    for f in ('right', 'left'):
        put('head', f, 2, 2, (150, 210, 255, 230)); put('head', f, 5, 4, (150, 210, 255, 230))
    put('body', 'front', 1, 3, (150, 210, 255, 200)); put('body', 'front', 6, 5, (150, 210, 255, 200))


@mark
def flushed():
    for x0 in (0, 6):
        fill('head', 'front', x0, 5, x0 + 1, 5, (240, 60, 60, 220))
        put('head', 'front', x0 + (1 if x0 == 0 else 0), 6, (240, 90, 90, 200))
    fill('head', 'front', 2, 1, 5, 1, (240, 80, 80, 160))


@mark
def sunburn():
    fill('head', 'front', 0, 1, 7, 7, (240, 80, 60, 150))
    fill('head', 'front', 2, 4, 2, 4, (0, 0, 0, 0))
    for (x, y) in [(1, 2), (6, 6), (4, 1), (0, 6)]:
        put('head', 'front', x, y, (250, 235, 220))
    fill('head', 'top', 0, 0, 7, 7, (240, 90, 70, 130))


@mark
def bruises():
    for part, face, pts in [('head', 'front', [(6, 5), (7, 5), (6, 6)]), ('rarm', 'front', [(1, 4), (2, 4), (1, 5), (2, 9)]),
                            ('larm', 'front', [(1, 7), (2, 7), (2, 8)]), ('body', 'front', [(5, 3), (6, 3), (5, 4)]),
                            ('rleg', 'front', [(1, 3), (2, 3)]), ('lleg', 'front', [(2, 7), (1, 8)])]:
        for (x, y) in pts:
            put(part, face, x, y, (110, 50, 140, 230))


@mark
def frostbite():
    fill('head', 'front', 3, 5, 4, 5, (40, 50, 80))
    put('head', 'front', 0, 1, (200, 230, 255)); put('head', 'front', 7, 2, (200, 230, 255))
    for arm in ('rarm', 'larm'):
        for f in ('front', 'right', 'left', 'back'):
            fill(arm, f, 0, 10, 2, 11, (60, 70, 110))
        fill(arm, 'bottom', 0, 0, 3, 3, (60, 70, 110))
    fill('head', 'top', 0, 0, 7, 7, (235, 245, 255, 170))


@mark
def pimples():
    for (x, y) in [(0, 2), (2, 1), (6, 3), (7, 6), (1, 6), (4, 2), (6, 7), (0, 5)]:
        put('head', 'front', x, y, (220, 50, 50))
    put('head', 'front', 2, 1, (250, 240, 190)); put('head', 'front', 6, 3, (250, 240, 190))
    for f in ('right', 'left'):
        put('head', f, 3, 5, (220, 50, 50)); put('head', f, 6, 3, (220, 50, 50))


@mark
def cold_sore():
    fill('head', 'front', 4, 6, 5, 6, (220, 60, 60))
    put('head', 'front', 5, 7, (250, 230, 120)); put('head', 'front', 4, 7, (200, 50, 50))


@mark
def tumor():
    for f in ('right',):
        fill('head', f, 3, 5, 6, 7, (200, 90, 90))
        fill('head', f, 4, 6, 5, 6, (170, 60, 70))
    fill('head', 'bottom', 0, 3, 2, 6, (200, 90, 90))
    put('body', 'front', 1, 0, (200, 90, 90)); put('body', 'front', 0, 1, (200, 90, 90))


@mark
def mask():
    fill('head', 'front', 0, 5, 7, 7, (175, 220, 235))
    fill('head', 'front', 1, 6, 6, 6, (150, 200, 220))
    for f in ('right', 'left'):
        fill('head', f, 1, 5, 7, 5, (230, 230, 230))


@mark
def horn():
    fill('head', 'front', 3, 0, 4, 1, (220, 200, 150))
    fill('head', 'top', 3, 5, 4, 7, (220, 200, 150))
    put('head', 'front', 3, 2, (200, 180, 130))


@mark
def bald():
    fill('head', 'top', 0, 0, 7, 7, (235, 190, 160), layers=(1,))
    fill('head', 'top', 2, 2, 5, 5, (245, 210, 180), layers=(1,))
    for f in ('front', 'right', 'left', 'back'):
        fill('head', f, 0, 0, 7, 0, (235, 190, 160), layers=(1,))
    put('head', 'top', 3, 3, (255, 255, 255), layers=(1,))


@mark
def lice():
    for (x, y) in [(1, 1), (5, 2), (3, 6), (6, 5), (2, 4), (7, 0)]:
        put('head', 'top', x, y, (20, 20, 20))
    for f in ('front', 'right', 'left'):
        put('head', f, 2, 0, (20, 20, 20)); put('head', f, 6, 1, (20, 20, 20))


@mark
def ribs():
    for y in (2, 4, 6, 8):
        fill('body', 'front', 1, y, 2, y, (235, 230, 215, 220))
        fill('body', 'front', 5, y, 6, y, (235, 230, 215, 220))
    for y in range(1, 9):
        put('body', 'front', 3, y, (210, 200, 185, 200)); put('body', 'front', 4, y, (210, 200, 185, 200))
    for f in ('right', 'left'):
        for y in (3, 5, 7):
            fill('body', f, 0, y, 3, y, (235, 230, 215, 200))
    for x in (1, 2, 5, 6):
        put('head', 'front', x, 5, (80, 60, 70, 200))  # впалые щёки


@mark
def bloated():
    fill('body', 'front', 1, 5, 6, 10, (225, 180, 150))
    fill('body', 'front', 2, 4, 5, 11, (225, 180, 150))
    put('body', 'front', 3, 8, (170, 120, 100)); put('body', 'front', 4, 8, (170, 120, 100))
    fill('body', 'front', 2, 6, 3, 6, (245, 210, 190))


@mark
def glowing_eyes():
    for x in (1, 2, 5, 6):
        put('head', 'front', x, 4, (180, 80, 255))
    put('head', 'front', 2, 4, (255, 255, 255)); put('head', 'front', 5, 4, (255, 255, 255))
    for x in (1, 2, 5, 6):
        put('head', 'front', x, 3, (180, 80, 255, 110)); put('head', 'front', x, 5, (180, 80, 255, 110))


@mark
def zombie():
    for part, face, pts in [('head', 'front', [(0, 0), (1, 0), (0, 1), (6, 6), (7, 6), (7, 7)]),
                            ('rarm', 'front', [(0, 3), (1, 3), (1, 4), (2, 8), (2, 9)]),
                            ('body', 'front', [(1, 2), (2, 2), (6, 7), (6, 8), (7, 8)])]:
        for (x, y) in pts:
            put(part, face, x, y, (80, 130, 60))
    fill('head', 'front', 2, 6, 5, 6, (60, 20, 20))
    for x in (2, 3, 4, 5):
        put('head', 'front', x, 7 if x % 2 else 5, (20, 20, 20))


@mark
def gangrene():
    for part, face, pts in [('rarm', 'front', [(x, y) for x in range(3) for y in range(8, 12)]),
                            ('lleg', 'front', [(x, y) for x in range(4) for y in range(8, 12)]),
                            ('head', 'front', [(7, 4), (7, 5), (6, 5)])]:
        for (x, y) in pts:
            put(part, face, x, y, (40, 30, 30) if (x + y) % 3 else (70, 60, 40))


@mark
def warts():
    for part, face, pts in [('rarm', 'front', [(0, 8), (2, 10), (1, 6)]), ('larm', 'front', [(1, 9), (2, 7)]),
                            ('head', 'front', [(7, 5), (0, 2)])]:
        for (x, y) in pts:
            put(part, face, x, y, (120, 110, 60))
    put('head', 'front', 3, 6, (110, 100, 50))


@mark
def rash_hands():
    for arm in ('rarm', 'larm'):
        for f in ('front', 'right', 'left', 'back'):
            for y in range(5, 12):
                for x in range(3):
                    if (x * 3 + y * 5 + len(f)) % 4 == 0:
                        put(arm, f, x, y, (220, 60, 60, 230))


@mark
def scratches():
    for i in range(4):
        put('head', 'front', 5 + i // 2, 1 + i, (190, 30, 30))
        put('head', 'front', 4 + i // 2, 2 + i, (190, 30, 30))
    for i in range(5):
        put('rarm', 'front', i % 3, 4 + i, (190, 30, 30))
        put('body', 'front', 1 + i, 3 + i, (190, 30, 30))


@mark
def ear_cotton():
    for f in ('right', 'left'):
        fill('head', f, 3, 4, 4, 5, (250, 250, 250))
        put('head', f, 3, 3, (230, 230, 230))


@mark
def cow_spots():
    for part, face, pts in [('head', 'front', [(0, 0), (1, 0), (0, 1), (6, 1), (7, 1), (7, 2)]),
                            ('body', 'front', [(x, y) for x in range(1, 4) for y in range(2, 5)] + [(5, 7), (6, 7), (6, 8)]),
                            ('rarm', 'front', [(0, 2), (1, 2), (1, 3)]), ('lleg', 'front', [(1, 4), (2, 4), (2, 5)]),
                            ('body', 'back', [(x, y) for x in range(4, 7) for y in range(4, 7)])]:
        for (x, y) in pts:
            put(part, face, x, y, (25, 25, 25))
    fill('head', 'front', 2, 6, 5, 7, (240, 170, 180))
    put('head', 'front', 2, 6, (120, 60, 70)); put('head', 'front', 5, 6, (120, 60, 70))


@mark
def whiskers():
    for y in (5, 6):
        for x in (0, 1):
            put('head', 'front', x, y + (x == 0 and y == 6), (30, 30, 30))
        for x in (6, 7):
            put('head', 'front', x, y + (x == 7 and y == 6), (30, 30, 30))
    put('head', 'front', 3, 5, (240, 150, 170)); put('head', 'front', 4, 5, (240, 150, 170))
    for x0 in (0, 6):
        put('head', 'top', x0, 0, (200, 150, 120)); put('head', 'top', x0 + 1, 0, (200, 150, 120))


@mark
def bunny_teeth():
    fill('head', 'front', 3, 6, 4, 7, (250, 250, 245))
    put('head', 'front', 3, 6, (230, 230, 225))
    put('head', 'front', 3, 5, (240, 140, 160)); put('head', 'front', 4, 5, (240, 140, 160))


@mark
def dragon_nose():
    fill('head', 'front', 3, 5, 4, 5, (40, 20, 20))
    put('head', 'front', 3, 6, (255, 140, 20)); put('head', 'front', 4, 6, (255, 200, 40))
    put('head', 'front', 2, 7, (255, 100, 20)); put('head', 'front', 5, 7, (255, 100, 20))
    for x in (1, 2, 5, 6):
        put('head', 'front', x, 4, (255, 170, 30))


@mark
def hairy():
    for f in ('front',):
        for (x, y) in [(0, 4), (0, 5), (0, 6), (1, 6), (1, 7), (2, 7), (5, 7), (6, 7), (6, 6), (7, 6), (7, 5), (7, 4)]:
            put('head', f, x, y, (100, 70, 40))
        fill('head', f, 1, 3, 2, 3, (80, 55, 30)); fill('head', f, 5, 3, 6, 3, (80, 55, 30))
    for f in ('right', 'left'):
        fill('head', f, 2, 4, 6, 7, (100, 70, 40))
    for arm in ('rarm', 'larm'):
        for y in range(2, 11, 2):
            put(arm, 'front', y % 3, y, (100, 70, 40))


@mark
def heterochromia():
    put('head', 'front', 1, 4, (250, 250, 250)); put('head', 'front', 2, 4, (40, 120, 240))
    put('head', 'front', 5, 4, (60, 200, 60)); put('head', 'front', 6, 4, (250, 250, 250))


@mark
def bark():
    for part in ('rarm', 'larm'):
        for f in ('front', 'right', 'left', 'back'):
            for y in range(4, 12):
                for x in range(3):
                    if (x + y) % 2 == 0:
                        put(part, f, x, y, (110, 80, 50) if y % 3 else (80, 60, 35))
    for (x, y) in [(0, 6), (0, 7), (1, 7), (7, 0), (7, 1)]:
        put('head', 'front', x, y, (110, 80, 50))


@mark
def stone():
    for part, face, pts in [('head', 'front', [(0, 6), (0, 7), (1, 7), (7, 0), (6, 0), (7, 1)]),
                            ('rarm', 'front', [(x, y) for x in range(3) for y in range(6, 12)]),
                            ('body', 'front', [(x, y) for x in range(5, 8) for y in range(0, 4)])]:
        for (x, y) in pts:
            g = 110 + ((x * 7 + y * 13) % 5) * 12
            put(part, face, x, y, (g, g, g + 5))


@mark
def thermometer():
    # градусник во рту — горячо!
    put('head', 'front', 5, 6, (240, 240, 245))
    for i in range(3):
        put('head', 'front', 6 + i if i < 2 else 7, 6 + i // 2, (240, 240, 245))
    put('head', 'front', 7, 7, (220, 30, 30))
    fill('head', 'front', 1, 1, 6, 1, (240, 80, 80, 140))
    for f in ('left',):
        put('head', f, 0, 6, (240, 240, 245)); put('head', f, 1, 6, (220, 30, 30))


for name, fn in MARKS.items():
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    fn()
    im.save(os.path.join(OUT, name + '.png'))
print(len(MARKS), 'marks')

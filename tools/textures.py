import math
# Генерирует 16x16 пиксельные текстуры предметов мода.
from PIL import Image
import os
OUT = os.path.join(os.path.dirname(__file__), '..', 'src/main/resources/assets/pandemic/textures/item')
os.makedirs(OUT, exist_ok=True)

def img(): return Image.new('RGBA', (16, 16), (0, 0, 0, 0))
def px(im, pts, c):
    for x, y in pts: im.putpixel((x, y), c)
def rect(im, x0, y0, x1, y1, c):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1): im.putpixel((x, y), c)
def outline(im, c=(30, 20, 20, 255)):
    src = im.copy(); w, h = src.size
    for x in range(w):
        for y in range(h):
            if src.getpixel((x, y))[3] == 0:
                for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    nx, ny = x+dx, y+dy
                    if 0 <= nx < w and 0 <= ny < h and src.getpixel((nx, ny))[3] > 0 and src.getpixel((nx,ny)) != c:
                        im.putpixel((x, y), c); break
def save(im, name): im.save(os.path.join(OUT, name + '.png'))

def bottle(liquid, name, cork=(150, 100, 60, 255)):
    im = img()
    glass = (200, 230, 255, 160)
    rect(im, 6, 2, 9, 3, cork)
    rect(im, 6, 4, 9, 5, glass)
    rect(im, 4, 6, 11, 13, glass)
    rect(im, 5, 8, 10, 13, liquid)
    px(im, [(5, 7), (6, 7)], (255, 255, 255, 200))
    outline(im); save(im, name)

# Куриный бульон: миска с бульоном
im = img()
bowl = (139, 90, 43, 255); soup = (240, 200, 80, 255)
rect(im, 2, 8, 13, 9, soup); rect(im, 3, 10, 12, 11, bowl); rect(im, 4, 12, 11, 12, bowl); rect(im, 5, 13, 10, 13, bowl)
px(im, [(2, 7), (13, 7)], bowl); px(im, [(5, 8), (9, 8)], (255, 140, 40, 255)); px(im, [(7, 8)], (120, 200, 80, 255))
px(im, [(6, 4), (7, 3), (9, 5), (10, 4)], (230, 230, 230, 180))
outline(im); save(im, 'chicken_soup')

# Антибиотик: капсула бело-зелёная
im = img()
for i in range(8):
    x, y = 3 + i, 11 - i
    c = (80, 200, 90, 255) if i < 4 else (240, 240, 240, 255)
    rect(im, x, y - 1, x + 1, y + 1, c)
outline(im); save(im, 'antibiotic')

# Активированный уголь: две чёрные таблетки
im = img()
for cx, cy in ((5, 6), (10, 10)):
    rect(im, cx - 2, cy - 1, cx + 2, cy + 1, (40, 40, 40, 255)); rect(im, cx - 1, cy - 2, cx + 1, cy + 2, (40, 40, 40, 255))
    px(im, [(cx - 1, cy - 1)], (100, 100, 100, 255))
outline(im, (10, 10, 10, 255)); save(im, 'activated_charcoal')

# Шапочка из фольги
im = img()
foil = (200, 200, 210, 255); hi = (245, 245, 255, 255); sh = (140, 140, 155, 255)
for row, (a, b) in enumerate([(7, 8), (6, 9), (5, 10), (4, 11), (3, 12), (2, 13), (2, 13)]):
    rect(im, a, 5 + row, b, 5 + row, foil)
px(im, [(7, 4), (8, 3)], foil); px(im, [(6, 7), (5, 9), (8, 6), (10, 9)], hi); px(im, [(9, 8), (11, 10), (4, 11)], sh)
outline(im); save(im, 'foil_hat')

bottle((180, 60, 255, 255), 'anomaly_antidote')
bottle((90, 200, 255, 255), 'vaccine', cork=(220, 220, 220, 255))

# Плацебо: разноцветные таблетки
im = img()
for (cx, cy), c in zip(((5, 5), (10, 6), (6, 10), (11, 11)), ((255, 120, 160, 255), (255, 230, 90, 255), (120, 200, 255, 255), (250, 250, 250, 255))):
    rect(im, cx - 1, cy - 1, cx + 1, cy + 1, c)
outline(im); save(im, 'placebo_pills')

# SCP-500: красная таблетка
im = img()
rect(im, 5, 4, 10, 11, (210, 30, 40, 255)); rect(im, 4, 5, 11, 10, (210, 30, 40, 255))
px(im, [(6, 5), (6, 6), (7, 5)], (255, 150, 150, 255)); px(im, [(9, 10), (10, 9)], (130, 10, 20, 255))
outline(im); save(im, 'scp_500')

# Градусник
im = img()
for i in range(9):
    x, y = 4 + i, 11 - i
    rect(im, x, y, x + 1, y, (230, 230, 240, 255))
rect(im, 2, 11, 4, 13, (220, 40, 40, 255))
for i in range(4): px(im, [(5 + i, 11 - i)], (220, 40, 40, 255))
outline(im); save(im, 'thermometer')

# Энциклопедия SCP-1025: тёмная книга
im = img()
rect(im, 3, 2, 12, 13, (40, 40, 45, 255)); rect(im, 3, 2, 4, 13, (25, 25, 28, 255))
rect(im, 12, 3, 12, 13, (230, 225, 200, 255))
rect(im, 6, 5, 10, 5, (200, 30, 30, 255)); rect(im, 8, 4, 8, 8, (200, 30, 30, 255))
px(im, [(6, 10), (7, 10), (8, 10), (9, 10), (10, 10)], (180, 180, 180, 255))
outline(im, (10, 10, 10, 255)); save(im, 'disease_encyclopedia')

# Шприц с мутным штаммом
im = img()
for i in range(8):
    x, y = 4 + i, 11 - i
    rect(im, x, y - 1, x + 1, y, (210, 230, 240, 255))
for i in range(4): px(im, [(5 + i, 10 - i)], (120, 220, 60, 255))
px(im, [(2, 13), (3, 12)], (160, 160, 170, 255))
rect(im, 12, 2, 13, 3, (90, 90, 100, 255))
outline(im); save(im, 'mystery_syringe')

# Чих-бомба: зелёный шар с пятнами
im = img()
g = (110, 190, 60, 255)
rect(im, 5, 4, 10, 11, g); rect(im, 4, 5, 11, 10, g)
px(im, [(6, 6), (9, 8), (7, 9)], (60, 120, 30, 255)); px(im, [(6, 5)], (200, 255, 160, 255))
outline(im); save(im, 'sneeze_bomb')

# Банки с мобами
jars = {
    'jar_sneezy_zombie': (120, 220, 80, 255),
    'jar_patient_zero': (170, 80, 230, 255),
    'jar_plague_rat': (130, 85, 55, 255),
    'jar_giant_flea': (230, 60, 50, 255),
    'jar_bacillus': (220, 240, 60, 255),
    'jar_vampire_bat': (170, 25, 25, 255),
    'jar_mosquito': (150, 150, 150, 255),
    'jar_housefly': (35, 35, 35, 255),
    'jar_tick': (105, 58, 30, 255),
    'jar_pigeon': (150, 160, 175, 255),
    'jar_cockroach': (75, 42, 20, 255),
    'jar_doctor': (240, 240, 245, 255),
    'jar_infected_skeleton': (110, 200, 60, 255),
}
for name, c in jars.items():
    im = img()
    rect(im, 5, 2, 10, 3, (150, 100, 60, 255))
    rect(im, 4, 4, 11, 13, (200, 230, 255, 150))
    rect(im, 5, 7, 10, 12, c)
    px(im, [(6, 9), (9, 9)], (255, 255, 255, 255)); px(im, [(6, 10), (9, 10)], (0, 0, 0, 255))
    px(im, [(5, 5)], (255, 255, 255, 200))
    outline(im); save(im, name)

# Балык: розовая рыба со стеклянным блеском
im = img()
body = (240, 140, 150, 255); dark = (200, 95, 110, 255); glass = (210, 240, 255, 220)
rect(im, 3, 6, 11, 9, body); rect(im, 4, 5, 10, 5, body); rect(im, 4, 10, 10, 10, body)
rect(im, 4, 9, 10, 10, dark)
px(im, [(12, 5), (12, 6), (13, 4), (12, 9), (12, 10), (13, 11), (12, 7), (12, 8), (13, 7), (13, 8)], dark)
px(im, [(4, 7)], (20, 20, 30, 255))
px(im, [(6, 6), (7, 6), (8, 7), (9, 8), (6, 8)], glass)
px(im, [(2, 2), (14, 13)], (255, 255, 255, 230))
outline(im); save(im, 'balyk')
print('ok', len(os.listdir(OUT)))

# ===== v2.0.0 =====
# Тонометр: манжета + круглый циферблат + груша
im = img()
cuff = (40, 70, 140, 255); dial = (235, 235, 235, 255); rim = (60, 60, 60, 255)
rect(im, 1, 3, 8, 8, cuff); rect(im, 2, 4, 7, 7, (60, 100, 180, 255))
rect(im, 9, 2, 14, 7, rim); rect(im, 10, 3, 13, 6, dial)
px(im, [(11, 4), (12, 5)], (200, 30, 30, 255))
px(im, [(5, 9), (5, 10), (6, 11), (7, 12)], (30, 30, 30, 255))
rect(im, 7, 12, 10, 14, (30, 30, 30, 255)); rect(im, 8, 12, 9, 13, (70, 70, 70, 255))
outline(im); save(im, 'tonometer')

# Скальпель: лезвие по диагонали + ручка
im = img()
blade = (220, 225, 235, 255); edge = (255, 255, 255, 255); handle = (120, 130, 140, 255)
for i in range(6):
    px(im, [(9 + i, 6 - i), (10 + i, 6 - i)], blade)
px(im, [(11, 5), (13, 3), (15, 1)], edge)
for i in range(8):
    px(im, [(1 + i, 14 - i), (2 + i, 14 - i)], handle)
px(im, [(3, 12), (5, 10), (7, 8)], (90, 100, 110, 255))
outline(im); save(im, 'scalpel')

# ---------------- Блоки Желудка и глисты 16x16
import random as _r
BOUT = os.path.join(os.path.dirname(__file__), '..', 'src/main/resources/assets/pandemic/textures/block')
os.makedirs(BOUT, exist_ok=True)
def noisy(base, var, seed):
    _r.seed(seed); im = Image.new('RGBA', (16, 16))
    for x in range(16):
        for y in range(16):
            g = _r.randint(-var, var)
            im.putpixel((x, y), (max(0, min(255, base[0] + g)), max(0, min(255, base[1] + g // 2)), max(0, min(255, base[2] + g // 2)), base[3] if len(base) > 3 else 255))
    return im
def bsave(im, name): im.save(os.path.join(BOUT, name + '.png'))

# Блок из глистов: клубок розовых червей
im = noisy((150, 70, 80), 12, 1)
_r.seed(7)
for k in range(9):
    x, y = _r.randint(0, 15), _r.randint(0, 15)
    dx, dy = _r.choice([(1, 0), (0, 1), (1, 1), (1, -1)])
    for i in range(9):
        xx, yy = (x + dx * i + (i // 3) % 2) % 16, (y + dy * i) % 16
        im.putpixel((xx, yy), (235 - i * 3, 170 - i * 4, 165 - i * 3, 255))
    im.putpixel((x % 16, y % 16), (120, 30, 40, 255))
bsave(im, 'worm_block')

# Мясной блок: красное мясо с прожилками жира
im = noisy((150, 35, 40), 18, 2)
_r.seed(3)
for k in range(5):
    y = _r.randint(0, 15); x = 0
    while x < 16:
        im.putpixel((x, y), (235, 200, 180, 255)); x += 1
        if _r.random() < 0.3: y = (y + _r.choice([-1, 1])) % 16
bsave(im, 'meat_block')

# Стенка кишечника: розовая, влажная, со складками и сосудами
im = noisy((205, 105, 110), 14, 4)
for y in range(0, 16, 4):
    for x in range(16): im.putpixel((x, y), (170, 70, 80, 255))
_r.seed(5)
for k in range(3):
    x, y = _r.randint(0, 15), _r.randint(0, 15)
    for i in range(7):
        im.putpixel((x % 16, y % 16), (130, 20, 40, 255)); x += _r.choice([0, 1]); y += _r.choice([-1, 1])
for k in range(6):
    x, y = _r.randint(0, 15), _r.randint(0, 15); im.putpixel((x, y), (250, 190, 195, 255))
bsave(im, 'intestine_wall')

# Жир: желтоватый, бугристый
im = noisy((235, 210, 140), 12, 6)
_r.seed(8)
for k in range(10):
    x, y = _r.randint(0, 14), _r.randint(0, 14)
    rect(im, x, y, x + 1, y + 1, (250, 235, 180, 255)); im.putpixel((x + 1, y + 1), (200, 170, 100, 255))
bsave(im, 'fat_block')

# Светящийся полип: оранжево-жёлтые пузыри
im = noisy((210, 110, 80), 10, 9)
_r.seed(10)
for k in range(7):
    x, y = _r.randint(1, 13), _r.randint(1, 13)
    rect(im, x, y, x + 2, y + 2, (255, 200, 90, 255)); im.putpixel((x + 1, y + 1), (255, 250, 200, 255))
bsave(im, 'glowing_polyp')

# Портал в Желудок: полупрозрачная коричнево-розовая жижа
im = Image.new('RGBA', (16, 16)); _r.seed(11)
for x in range(16):
    for y in range(16):
        w = math.sin((x + y * 0.7) * 0.8) * 30 + _r.randint(-15, 15)
        im.putpixel((x, y), (int(150 + w), int(80 + w * 0.6), int(70 + w * 0.5), 175))
for k in range(6):
    x, y = _r.randint(0, 15), _r.randint(0, 15); im.putpixel((x, y), (240, 160, 170, 200))
bsave(im, 'stomach_portal')

# ---------------- предметы
im = img()  # глиста
pts = [(3, 12), (4, 11), (5, 11), (6, 10), (7, 9), (7, 8), (8, 7), (9, 7), (10, 6), (11, 6), (12, 5), (12, 4)]
for i, (x, y) in enumerate(pts):
    rect(im, x, y, x, y + 1, (235 - i * 2, 165 - i * 3, 160, 255))
px(im, [(12, 4)], (120, 30, 40, 255)); px(im, [(13, 4)], (240, 180, 180, 255))
outline(im); save(im, 'worm')

im = img()  # меч из глистов: розовое скрученное лезвие
for i in range(10):
    x, y = 4 + i, 11 - i
    c = (235, 165, 165, 255) if i % 2 else (205, 120, 130, 255)
    px(im, [(x, y), (x + 1, y), (x, y - 1)], c)
px(im, [(14, 1), (13, 1), (14, 2)], (250, 200, 200, 255))
rect(im, 2, 11, 5, 12, (120, 40, 50, 255)); rect(im, 3, 9, 4, 14, (120, 40, 50, 255))
px(im, [(1, 14), (2, 13)], (90, 50, 30, 255)); px(im, [(0, 15)], (230, 160, 160, 255))
px(im, [(8, 6), (11, 3)], (90, 20, 30, 255))
outline(im); save(im, 'worm_sword')

# ведро заразной воды: перекрашенное ванильное
wb = Image.open(os.path.join(os.path.dirname(__file__), 'water_bucket.png')).convert('RGBA')
for x in range(wb.width):
    for y in range(wb.height):
        r, g, b, a = wb.getpixel((x, y))
        if a and b > r + 30:
            v = (r + g + b) / 3
            wb.putpixel((x, y), (int(v * 0.5), int(min(255, v * 1.3 + 40)), int(v * 0.35), a))
save(wb, 'infected_water_bucket')

for name, c in {'jar_worm': (235, 165, 165, 255), 'jar_poop': (110, 66, 30, 255), 'jar_giant_worm': (190, 60, 80, 255)}.items():
    im = img()
    rect(im, 5, 2, 10, 3, (150, 100, 60, 255))
    rect(im, 4, 4, 11, 13, (200, 230, 255, 150))
    rect(im, 5, 7, 10, 12, c)
    px(im, [(6, 9), (9, 9)], (255, 255, 255, 255)); px(im, [(6, 10), (9, 10)], (0, 0, 0, 255))
    px(im, [(5, 5)], (255, 255, 255, 200))
    outline(im); save(im, name)

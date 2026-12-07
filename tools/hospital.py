# Генерирует структуру «Больница» для деревень (data/pandemic/structure/village/hospital.nbt).
# Белое здание с красными крестами, койки, котёл, варочная стойка, сундук с лекарствами и Доктор внутри.
# Запуск: python3 tools/hospital.py   (нужен pip install nbtlib)
import os
from nbtlib import File, Compound, List, Int, Double, String, Byte

OUT = os.path.join(os.path.dirname(__file__), '..', 'src/main/resources/data/pandemic/structure/village/hospital.nbt')
os.makedirs(os.path.dirname(OUT), exist_ok=True)

SX, SY, SZ = 10, 7, 9
palette, index, blocks = [], {}, {}


def state(name, **props):
    key = (name, tuple(sorted(props.items())))
    if key not in index:
        c = Compound({'id': String(name)})
        if props:
            c['properties'] = Compound({k: String(str(v)) for k, v in props.items()})
        index[key] = len(palette)
        palette.append(c)
    return index[key]


def put(x, y, z, name, nbt=None, **props):
    blocks[(x, y, z)] = (state(name, **props), nbt)


W = 'minecraft:white_concrete'
R = 'minecraft:red_concrete'
# пол, стены, потолок: здание x 1..9, z 0..8
for x in range(1, 10):
    for z in range(0, 9):
        put(x, 0, z, 'minecraft:smooth_quartz')
        edge = x in (1, 9) or z in (0, 8)
        for y in range(1, 5):
            if edge:
                corner = x in (1, 9) and z in (0, 8)
                if corner:
                    put(x, y, z, 'minecraft:quartz_pillar', axis='y')
                else:
                    put(x, y, z, W)
            else:
                put(x, y, z, 'minecraft:air')
        put(x, 5, z, W)
        if edge:
            put(x, 6, z, 'minecraft:smooth_quartz_slab', type='bottom', waterlogged='false')
# пол больницы — бело-голубая плитка
for x in range(2, 9):
    for z in range(1, 8):
        if (x + z) % 2 == 0:
            put(x, 0, z, 'minecraft:light_blue_glazed_terracotta', facing='north')
# окна
for x in (3, 4, 6, 7):
    for z in (0, 8):
        for y in (2, 3):
            put(x, y, z, 'minecraft:light_blue_stained_glass_pane', north='false', south='false', east='true', west='true', waterlogged='false')
for z in (1, 2, 6, 7):
    for y in (2, 3):
        put(9, y, z, 'minecraft:light_blue_stained_glass_pane', north='true', south='true', east='false', west='false', waterlogged='false')
# дверь (вход с запада, x=1)
put(1, 1, 4, 'minecraft:birch_door', facing='east', half='lower', hinge='right', open='false', powered='false')
put(1, 2, 4, 'minecraft:birch_door', facing='east', half='upper', hinge='right', open='false', powered='false')
# красный крест над дверью
for (y, z) in [(4, 4), (4, 3), (4, 5), (3, 4), (5, 4)]:
    put(1, y, z, R)
# кресты на боковых стенах
for zz in (0, 8):
    for (x, y) in [(5, 3), (5, 2), (5, 4), (4, 3), (6, 3)]:
        put(x, y, zz, R)
# крест на крыше
for (x, z) in [(5, 4), (4, 4), (6, 4), (5, 3), (5, 5)]:
    put(x, 6, z, R)
# освещение
for (x, z) in [(3, 4), (7, 4), (5, 2), (5, 6)]:
    put(x, 5, z, 'minecraft:sea_lantern')
# койки: изголовье у стены
for x in (3, 5, 7):
    put(x, 1, 1, 'minecraft:white_bed', facing='north', part='head', occupied='false')
    put(x, 1, 2, 'minecraft:white_bed', facing='north', part='foot', occupied='false')
    put(x, 1, 7, 'minecraft:red_bed', facing='south', part='head', occupied='false')
    put(x, 1, 6, 'minecraft:red_bed', facing='south', part='foot', occupied='false')
for x in (4, 6):
    put(x, 1, 1, 'minecraft:white_carpet')
    put(x, 1, 7, 'minecraft:white_carpet')
# аптечный угол у дальней стены
put(8, 1, 3, 'minecraft:water_cauldron', level='3')
put(8, 1, 4, 'minecraft:brewing_stand', has_bottle_0='true', has_bottle_1='false', has_bottle_2='true')
chest = Compound({'id': String('minecraft:chest'), 'Items': List[Compound]([
    Compound({'Slot': Byte(0), 'id': String('pandemic:placebo_pills'), 'count': Int(4)}),
    Compound({'Slot': Byte(2), 'id': String('pandemic:chicken_soup'), 'count': Int(1)}),
    Compound({'Slot': Byte(4), 'id': String('pandemic:thermometer'), 'count': Int(1)}),
    Compound({'Slot': Byte(6), 'id': String('pandemic:activated_charcoal'), 'count': Int(2)}),
    Compound({'Slot': Byte(13), 'id': String('pandemic:disease_encyclopedia'), 'count': Int(1)}),
])})
put(8, 1, 5, 'minecraft:chest', nbt=chest, facing='west', type='single', waterlogged='false')
put(8, 2, 4, 'minecraft:potted_red_tulip')
put(8, 1, 2, 'minecraft:white_carpet')
put(8, 1, 6, 'minecraft:white_carpet')
# вывеска снаружи
sign = Compound({'id': String('minecraft:sign'), 'is_waxed': Byte(1),
                 'front_text': Compound({'messages': List[String]([String(''), String('✚ БОЛЬНИЦА ✚'), String('Доктор внутри'), String('')]),
                                         'color': String('red'), 'has_glowing_text': Byte(1)}),
                 'back_text': Compound({'messages': List[String]([String(''), String(''), String(''), String('')]),
                                        'color': String('black'), 'has_glowing_text': Byte(0)})})
put(0, 3, 3, 'minecraft:oak_wall_sign', nbt=sign, facing='west', waterlogged='false')
# вход: джигсо (соединение с улицей деревни)
jig = Compound({'joint': String('aligned'), 'final_state': String('minecraft:dirt_path'), 'name': String('minecraft:building_entrance'),
                'pool': String('minecraft:empty'), 'id': String('minecraft:jigsaw'), 'target': String('minecraft:building_entrance'),
                'selection_priority': Int(0), 'placement_priority': Int(0)})
put(0, 0, 4, 'minecraft:jigsaw', nbt=jig, orientation='west_up')

blist = []
for (x, y, z), (s, nbt) in sorted(blocks.items()):
    b = Compound({'pos': List[Int]([Int(x), Int(y), Int(z)]), 'state': Int(s)})
    if nbt is not None:
        b['nbt'] = nbt
    blist.append(b)

doctor = Compound({'blockPos': List[Int]([Int(5), Int(1), Int(4)]),
                   'pos': List[Double]([Double(5.5), Double(1.0), Double(4.5)]),
                   'nbt': Compound({'id': String('pandemic:doctor'), 'PersistenceRequired': Byte(1)})})

root = Compound({'size': List[Int]([Int(SX), Int(SY), Int(SZ)]), 'entities': List[Compound]([doctor]),
                 'blocks': List[Compound](blist), 'palette': List[Compound](palette), 'DataVersion': Int(5023)})
File(root).save(OUT, gzipped=True)
print('hospital:', len(blist), 'blocks,', len(palette), 'states')

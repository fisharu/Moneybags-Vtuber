"""make_bench_images.py - writes the two 1:1 scale images used by the Warudo scene "Moneybags Test Bench".

python make_bench_images.py <Warudo StreamingAssets/Images dir>
Wall: 3.0 x 2.2 m, 1024 px/m, 10 cm grid, ruler ticks + labels on the left, dashed lines at 1.0/1.5/1.7/2.0 m.
Floor: 3 x 3 m, 10 cm grid, 50 cm major, origin ring, FRONT label.
In Warudo a Screen asset's PIXEL_SIZE is 1 unit = 1 cm, so wall = [300,220] and floor = [300,300].
"""
import sys
from PIL import Image, ImageDraw, ImageFont
IM = sys.argv[1]
try: font = ImageFont.truetype('arial.ttf', 44); fs = ImageFont.truetype('arial.ttf', 30)
except OSError: font = fs = ImageFont.load_default()
PPM = 1024
W, H = int(3.0 * PPM), int(2.2 * PPM)
im = Image.new('RGB', (W, H), (52, 56, 64)); d = ImageDraw.Draw(im)
for i in range(0, W + 1, PPM // 10):
    major = abs(i / PPM * 2 - round(i / PPM * 2)) < 1e-6
    d.line([(i, 0), (i, H)], fill=(96, 102, 114) if major else (68, 72, 82), width=3 if major else 1)
for j in range(0, H + 1, PPM // 10):
    major = abs(j / PPM * 2 - round(j / PPM * 2)) < 1e-6
    d.line([(0, H - j), (W, H - j)], fill=(96, 102, 114) if major else (68, 72, 82), width=3 if major else 1)
for j in range(0, H + 1, PPM // 10):
    cm = round(j / PPM * 100); y = H - j
    d.line([(0, y), (90 if cm % 50 == 0 else 40, y)], fill=(255, 255, 255), width=4)
    if cm % 50 == 0 and cm > 0: d.text((100, y - 24), '%.1f m' % (cm / 100), fill=(255, 255, 255), font=font)
for hm, col, lab in ((1.0, (120, 220, 140), '1.00 m'), (1.5, (255, 200, 80), '1.50 m'),
                     (1.7, (255, 90, 90), '1.70 m  (adult reference)'), (2.0, (120, 170, 255), '2.00 m')):
    y = H - int(hm * PPM)
    for x in range(0, W, 40): d.line([(x, y), (x + 22, y)], fill=col, width=5)
    d.text((W - 560, y - 40), lab, fill=col, font=font)
d.text((W // 2 - 300, H - 60), 'floor = 0.00 m   |   1 square = 10 cm', fill=(230, 230, 230), font=fs)
im.save(IM + '/bench_wall_ruler_3x2.2m.png')
S = int(3.0 * PPM); fl = Image.new('RGB', (S, S), (70, 74, 82)); d = ImageDraw.Draw(fl)
for i in range(0, S + 1, PPM // 10):
    major = abs(i / PPM * 2 - round(i / PPM * 2)) < 1e-6
    c = (150, 156, 168) if major else (96, 100, 110); w = 4 if major else 1
    d.line([(i, 0), (i, S)], fill=c, width=w); d.line([(0, i), (S, i)], fill=c, width=w)
d.line([(S // 2, 0), (S // 2, S)], fill=(255, 110, 110), width=6); d.line([(0, S // 2), (S, S // 2)], fill=(110, 255, 140), width=6)
d.ellipse([S // 2 - 60, S // 2 - 60, S // 2 + 60, S // 2 + 60], outline=(255, 255, 255), width=6)
d.text((S // 2 + 70, S // 2 - 20), 'origin / feet', fill=(255, 255, 255), font=fs)
d.text((S // 2 - 60, S - 70), 'FRONT', fill=(255, 255, 255), font=font)
fl.save(IM + '/bench_floor_grid_3x3m.png')

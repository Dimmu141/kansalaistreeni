"""Generates the launcher icon and the Play Store icon from one geometry.

The mark is a tilted Finnish-flag card with a green "correct" badge.

Run: python scripts/generate-icon.py
Writes the adaptive-icon vector drawables under app/src/main/res, play/icon-512.png
and play/feature-graphic.png.
Pure Python (no Pillow): polygons are rasterised by scanline with 4x4 supersampling.
"""
import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / 'app/src/main/res'

BACKGROUND = '#2E73C9'
CARD = '#FFFFFF'
CARD_EDGE = '#0B2E66'
FLAG_BLUE = '#003580'
BADGE = '#2E9E6E'
CHECK = '#FFFFFF'

# 108 x 108 adaptive-icon canvas; the card and badge stay inside the 66 dp safe zone.
PIVOT = (54, 54)
TILT = -7  # degrees, clockwise positive (same in SVG and VectorDrawable)
CARD_LEFT, CARD_TOP, CARD_RIGHT, CARD_BOTTOM, CARD_RADIUS = 29, 35, 79, 69, 5
EDGE_DROP = 3.5
BAR_LEFT, BAR_RIGHT = 43, 52        # vertical bar of the cross
BAR_TOP, BAR_BOTTOM = 47.5, 56.5    # horizontal bar of the cross
BADGE_CENTRE, BADGE_RADIUS, BADGE_GAP = (70, 68), 11, 3
CHECK_POINTS = [(64.6, 68.5), (68.5, 72.2), (75.6, 64)]
CHECK_WIDTH = 3.4


def fmt(value):
    return f'{value:g}'


def round_rect_path(left, top, right, bottom, radius):
    r = radius
    return (f'M{fmt(left + r)},{fmt(top)} L{fmt(right - r)},{fmt(top)} Q{fmt(right)},{fmt(top)} {fmt(right)},{fmt(top + r)} '
            f'L{fmt(right)},{fmt(bottom - r)} Q{fmt(right)},{fmt(bottom)} {fmt(right - r)},{fmt(bottom)} '
            f'L{fmt(left + r)},{fmt(bottom)} Q{fmt(left)},{fmt(bottom)} {fmt(left)},{fmt(bottom - r)} '
            f'L{fmt(left)},{fmt(top + r)} Q{fmt(left)},{fmt(top)} {fmt(left + r)},{fmt(top)} Z')


def rect_path(left, top, right, bottom):
    return f'M{fmt(left)},{fmt(top)} L{fmt(right)},{fmt(top)} L{fmt(right)},{fmt(bottom)} L{fmt(left)},{fmt(bottom)} Z'


def circle_path(centre, radius, sweep=1):
    (cx, cy), r = centre, radius
    return (f'M{fmt(cx - r)},{fmt(cy)} a{fmt(r)},{fmt(r)} 0 1,{sweep} {fmt(2 * r)},0 '
            f'a{fmt(r)},{fmt(r)} 0 1,{sweep} {fmt(-2 * r)},0 Z')


def check_path():
    return 'M' + ' L'.join(f'{fmt(x)},{fmt(y)}' for x, y in CHECK_POINTS)


HEADER = '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
'''
TILTED = f'<group android:rotation="{TILT}" android:pivotX="{PIVOT[0]}" android:pivotY="{PIVOT[1]}">'


def foreground_vector():
    return HEADER + f'''    {TILTED}
        <path android:fillColor="{CARD_EDGE}" android:pathData="{round_rect_path(CARD_LEFT, CARD_TOP + EDGE_DROP, CARD_RIGHT, CARD_BOTTOM + EDGE_DROP, CARD_RADIUS)}" />
        <path android:fillColor="{CARD}" android:pathData="{round_rect_path(CARD_LEFT, CARD_TOP, CARD_RIGHT, CARD_BOTTOM, CARD_RADIUS)}" />
        <path android:fillColor="{FLAG_BLUE}" android:pathData="{rect_path(BAR_LEFT, CARD_TOP, BAR_RIGHT, CARD_BOTTOM)}" />
        <path android:fillColor="{FLAG_BLUE}" android:pathData="{rect_path(CARD_LEFT, BAR_TOP, CARD_RIGHT, BAR_BOTTOM)}" />
    </group>
    <path android:fillColor="{BACKGROUND}" android:pathData="{circle_path(BADGE_CENTRE, BADGE_RADIUS + BADGE_GAP)}" />
    <path android:fillColor="{BADGE}" android:pathData="{circle_path(BADGE_CENTRE, BADGE_RADIUS)}" />
    <path android:strokeColor="{CHECK}" android:strokeWidth="{CHECK_WIDTH}" android:strokeLineCap="round"
        android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="{check_path()}" />
</vector>
'''


def monochrome_vector():
    """Themed icons draw this layer in one colour: the four flag panels, with the cross and a gap around the badge left open."""
    l, t, r, b, rad = CARD_LEFT, CARD_TOP, CARD_RIGHT, CARD_BOTTOM, CARD_RADIUS
    panels = [
        f'M{fmt(l + rad)},{fmt(t)} L{fmt(BAR_LEFT)},{fmt(t)} L{fmt(BAR_LEFT)},{fmt(BAR_TOP)} L{fmt(l)},{fmt(BAR_TOP)} L{fmt(l)},{fmt(t + rad)} Q{fmt(l)},{fmt(t)} {fmt(l + rad)},{fmt(t)} Z',
        f'M{fmt(BAR_RIGHT)},{fmt(t)} L{fmt(r - rad)},{fmt(t)} Q{fmt(r)},{fmt(t)} {fmt(r)},{fmt(t + rad)} L{fmt(r)},{fmt(BAR_TOP)} L{fmt(BAR_RIGHT)},{fmt(BAR_TOP)} Z',
        f'M{fmt(l)},{fmt(BAR_BOTTOM)} L{fmt(BAR_LEFT)},{fmt(BAR_BOTTOM)} L{fmt(BAR_LEFT)},{fmt(b)} L{fmt(l + rad)},{fmt(b)} Q{fmt(l)},{fmt(b)} {fmt(l)},{fmt(b - rad)} Z',
        f'M{fmt(BAR_RIGHT)},{fmt(BAR_BOTTOM)} L{fmt(r)},{fmt(BAR_BOTTOM)} L{fmt(r)},{fmt(b - rad)} Q{fmt(r)},{fmt(b)} {fmt(r - rad)},{fmt(b)} L{fmt(BAR_RIGHT)},{fmt(b)} Z',
    ]
    panel_xml = '\n'.join(f'            <path android:fillColor="#FFFFFFFF" android:pathData="{p}" />' for p in panels)
    ring_width = 3
    # The clip is the whole canvas with a counter-wound hole around the badge.
    clip = rect_path(0, 0, 108, 108) + ' ' + circle_path(BADGE_CENTRE, BADGE_RADIUS + BADGE_GAP, sweep=0)
    return HEADER + f'''    <group>
        <clip-path android:pathData="{clip}" />
        {TILTED}
{panel_xml}
        </group>
    </group>
    <path android:strokeColor="#FFFFFFFF" android:strokeWidth="{ring_width}" android:fillColor="#00000000"
        android:pathData="{circle_path(BADGE_CENTRE, BADGE_RADIUS - ring_width / 2)}" />
    <path android:strokeColor="#FFFFFFFF" android:strokeWidth="{CHECK_WIDTH}" android:strokeLineCap="round"
        android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="{check_path()}" />
</vector>
'''


ADAPTIVE = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
    <monochrome android:drawable="@drawable/ic_launcher_monochrome" />
</adaptive-icon>
'''


def write_resources():
    (RES / 'drawable/ic_launcher_foreground.xml').write_text(foreground_vector(), encoding='utf-8')
    (RES / 'drawable/ic_launcher_monochrome.xml').write_text(monochrome_vector(), encoding='utf-8')
    anydpi = RES / 'mipmap-anydpi-v26'
    anydpi.mkdir(exist_ok=True)
    for name in ('ic_launcher.xml', 'ic_launcher_round.xml'):
        (anydpi / name).write_text(ADAPTIVE, encoding='utf-8')
    (RES / 'values/ic_launcher_colors.xml').write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
        f'    <color name="ic_launcher_background">{BACKGROUND}</color>\n</resources>\n', encoding='utf-8')


# --- Rasteriser for the PNGs -------------------------------------------------

def tilt(points):
    angle = math.radians(TILT)
    cos, sin = math.cos(angle), math.sin(angle)
    px, py = PIVOT
    return [(px + (x - px) * cos - (y - py) * sin, py + (x - px) * sin + (y - py) * cos) for x, y in points]


def round_rect_polygon(left, top, right, bottom, radius, steps=12):
    points = []
    corners = [(right - radius, top + radius, -90), (right - radius, bottom - radius, 0),
               (left + radius, bottom - radius, 90), (left + radius, top + radius, 180)]
    for cx, cy, start in corners:
        for step in range(steps + 1):
            a = math.radians(start + 90 * step / steps)
            points.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    return points


def rect_polygon(left, top, right, bottom):
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


def circle_polygon(centre, radius, steps=96):
    return [(centre[0] + radius * math.cos(2 * math.pi * a / steps), centre[1] + radius * math.sin(2 * math.pi * a / steps))
            for a in range(steps)]


def stroke_polygons(points, width):
    half, shapes = width / 2, []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        length = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / length * half, (x1 - x0) / length * half
        shapes.append([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])
    for x, y in points:  # round caps and joins
        shapes.append(circle_polygon((x, y), half, steps=48))
    return shapes


def layers():
    """(colour, polygons) from back to front, in the 108 x 108 canvas."""
    return [
        (CARD_EDGE, [tilt(round_rect_polygon(CARD_LEFT, CARD_TOP + EDGE_DROP, CARD_RIGHT, CARD_BOTTOM + EDGE_DROP, CARD_RADIUS))]),
        (CARD, [tilt(round_rect_polygon(CARD_LEFT, CARD_TOP, CARD_RIGHT, CARD_BOTTOM, CARD_RADIUS))]),
        (FLAG_BLUE, [tilt(rect_polygon(BAR_LEFT, CARD_TOP, BAR_RIGHT, CARD_BOTTOM)),
                     tilt(rect_polygon(CARD_LEFT, BAR_TOP, CARD_RIGHT, BAR_BOTTOM))]),
        (BACKGROUND, [circle_polygon(BADGE_CENTRE, BADGE_RADIUS + BADGE_GAP)]),
        (BADGE, [circle_polygon(BADGE_CENTRE, BADGE_RADIUS)]),
        (CHECK, stroke_polygons(CHECK_POINTS, CHECK_WIDTH)),
    ]


def coverage(shapes, width, height, transform, samples=4):
    """Fraction of each pixel covered by the union of the polygons."""
    grid_width, grid_height = width * samples, height * samples
    grid = bytearray(grid_width * grid_height)
    ones = b'\x01' * grid_width
    for shape in shapes:
        poly = [transform(x, y) for x, y in shape]
        poly = [(x * samples, y * samples) for x, y in poly]
        ys = [y for _, y in poly]
        for row in range(max(0, int(min(ys))), min(grid_height, int(max(ys)) + 1)):
            sy = row + 0.5
            xs = []
            for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
                if (y0 <= sy < y1) or (y1 <= sy < y0):
                    xs.append(x0 + (sy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                start, end = max(0, int(round(a))), min(grid_width, int(round(b)))
                if end > start:
                    grid[row * grid_width + start:row * grid_width + end] = ones[:end - start]
    result = []
    for y in range(height):
        row = [0] * width
        for sub in range(samples):
            base = (y * samples + sub) * grid_width
            line = grid[base:base + grid_width]
            for x in range(width):
                row[x] += sum(line[x * samples:(x + 1) * samples])
        result.append([value / (samples * samples) for value in row])
    return result


def rgb(color):
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def write_png(path, size=512, zoom=1.25, width=None):
    """A square icon, or with [width] a wider canvas (the feature graphic) with the mark centred."""
    width = width or size
    scale = size / 108 * zoom
    transform = lambda x, y: (width / 2 + (x - 54) * scale, size / 2 + (y - 54) * scale)
    pixels = [[rgb(BACKGROUND)] * width for _ in range(size)]
    for colour, shapes in layers():
        layer, alpha = rgb(colour), coverage(shapes, width, size, transform)
        for y in range(size):
            row, alpha_row = pixels[y], alpha[y]
            for x in range(width):
                a = alpha_row[x]
                if a:
                    row[x] = layer if a == 1 else tuple(round(c * (1 - a) + l * a) for c, l in zip(row[x], layer))
    raw = bytearray()
    for row in pixels:
        raw.append(0)
        for colour in row:
            raw.extend(colour)

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, size, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b'')
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(png)


if __name__ == '__main__':
    write_resources()
    write_png(ROOT / 'play/icon-512.png')
    write_png(ROOT / 'play/feature-graphic.png', size=500, zoom=1.1, width=1024)
    print('Wrote launcher icon resources, play/icon-512.png and play/feature-graphic.png')

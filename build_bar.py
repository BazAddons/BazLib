"""Build both opaque, tintable BazLib fills. Run sync.py to distribute it."""
from math import cos, exp, sin
from random import Random
from pathlib import Path
from struct import pack

width, height = 512, 64
rng = Random(88)

# Build a wear field with irregular chips and groups of parallel gouges.
wear = [[0.0] * width for _ in range(height)]

def mark(x, y, radius, depth):
    for j in range(max(0, int(y)-2), min(height, int(y)+3)):
        for i in range(max(0, int(x)-2), min(width, int(x)+3)):
            coverage = radius + .5 - ((i-x)**2 + (j-y)**2)**.5
            wear[j][i] = max(wear[j][i], depth * min(1, coverage))

for x, y in [(14, 9), (65, 52), (122, 25), (189, 59), (249, 8),
             (305, 44), (372, 21), (427, 57), (498, 12)]:
    for _ in range(24):
        u, v = rng.gauss(x, 14), rng.gauss(y, 8)
        for _ in range(rng.randint(1, 9)):
            mark(u, v, rng.uniform(.25, 1.15), rng.uniform(42, 127))
            u += rng.uniform(-2, 2)
            v += rng.uniform(-1, 1)
    for angle in (rng.uniform(-.55, .35), rng.uniform(.55, 1.4) if x in (65, 249, 372, 498) else rng.uniform(-1.4, -.65)):
        for _ in range(rng.randint(2, 5)):
            u, v = rng.gauss(x, 8), rng.gauss(y, 4)
            length = rng.randint(18, 77)
            bend = rng.uniform(-6, 6)
            depth = rng.uniform(50, 115)
            for step in range(length):
                t = (step + .5) / length
                d = (t - .4) * length
                if rng.random() > .16:
                    mark(u + d*cos(angle), v + d*sin(angle) + bend*t*t,
                         .52, depth * (4*t*(1-t))**.6)

for _ in range(380):
    mark(rng.random()*width, rng.random()*height, rng.uniform(.25, .85), rng.uniform(30, 90))

# Uncompressed true-color TGA, bottom row first, no alpha channel.
pixels = bytearray(pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, width, height, 24, 0))
for row in range(height):
    y = 1 - (row + .5) / height
    # Satin steel face with a soft reflection along the lower edge.
    face = 214 + 30 * exp(-((y - .24) / .23) ** 2)
    face -= 15 * exp(-((y - .72) / .18) ** 2)
    face += 10 * exp(-((y - .95) / .07) ** 2)
    # Two lengths of horizontal brushing, seeded at full strength at the left.
    coarse, fine = rng.gauss(0, 10), rng.gauss(0, 8)
    for column in range(width):
        x = (column + .5) / width
        coarse = .975 * coarse + rng.gauss(0, 2.22)
        fine = .84 * fine + rng.gauss(0, 4.34)
        light = 12 * exp(-((x + .05 * y - .34) / .14) ** 2)
        light += 8 * exp(-((x + .05 * y - .85) / .1) ** 2)
        # A bright lower lip picks out each cut without darkening the whole bar.
        j = height - row - 1
        lip = wear[j-1][column] if j else 0
        value = face + light + .28*(coarse + fine) + rng.uniform(-5, 5)
        value += .42 * lip - wear[j][column]
        shade = round(max(0, min(255, value)))
        pixels.extend((shade, shade, shade))

Path(__file__).with_name("Assets").joinpath("BazFill.tga").write_bytes(pixels)

# Polished steel. Use the same opaque TGA format and keep the face edge to edge.
polished = pixels[:18]
for row in range(height):
    y = 1 - (row + .5) / height
    face = 215 + 27 * exp(-((y - .23) / .24) ** 2)
    face += 12 * exp(-((y - .09) / .045) ** 2)
    face -= 30 / (1 + exp(-13 * (y - .47)))
    face += 31 * exp(-((y - .88) / .23) ** 2)
    face += 13 * exp(-((y - .95) / .038) ** 2)
    for column in range(width):
        x = (column + .5) / width + .065 * (y - .5)
        reflection = 22 * exp(-((x - .28) / .105) ** 2)
        reflection += 14 * exp(-((x - .83) / .16) ** 2)
        shade = round(min(255, face + reflection))
        polished.extend((shade, shade, shade))

Path(__file__).with_name("Assets").joinpath("BazPolished.tga").write_bytes(polished)

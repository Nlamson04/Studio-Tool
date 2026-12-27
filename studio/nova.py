"""Additional still preset. The editor preview and export use this same function."""

import numpy as np
from PIL import Image, ImageDraw


def nova(size, color, seed, intensity):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[-1 : 1 : complex(size), -1 : 1 : complex(size)].astype("f")
    radius = np.hypot(x, y)
    angle = np.arctan2(y, x)
    cache = rng.standard_normal((256, 256), dtype=np.float32)

    def noise(u, v):
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        a, b = u - i, v - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        i, j = i % 255, j % 255
        return (
            (1 - b) * ((1 - a) * cache[i, j] + a * cache[i + 1, j])
            + b * ((1 - a) * cache[i, j + 1] + a * cache[i + 1, j + 1])
        ).astype("f")

    def turbulence(u, v):
        return sum(noise(u * 2**i, v * 2**i) * 0.64**i for i in range(6))

    swirl = angle - 2.7 * radius
    u, v = radius * np.cos(swirl), radius * np.sin(swirl)
    gas = turbulence(u * 5, v * 5)
    wave = turbulence(x * 3 + 0.31 * gas, y * 3 + 0.32 * gas)
    flow = turbulence(u * 8 + gas * 0.35, v * 8 + 0.18 * wave)
    d = radius - 0.516
    hot = np.clip(0.65 + gas * 0.32 + flow * 0.27, 0.12, 2)

    def glow(z, w):
        return np.exp(-np.abs(z) / w)

    cloud = glow(d, 0.091) * np.maximum(0, 1 + 0.64 * wave + 0.52 * flow) ** 2
    light = 0.28 * cloud + glow(d, 0.155) * 0.20 + glow(d, 0.048) * hot
    for i in range(11):
        arc = angle + i * 2.4
        offset = 0.013 * i * (np.sin(arc * 2 + i) * 0.44 + 0.62) + 0.004 * i * gas
        light += (
            glow(d - offset - 0.008 * flow, 0.0018 + 0.00052 * i)
            * np.maximum(0, np.sin(arc * 3 + 0.72 * gas)) ** 2
            * (1.6 - i * 0.1)
        )
    light += glow(d + 0.008 * wave, 0.006) * hot * 3 + glow(d + 0.004 * flow, 0.0028) * 2
    light += glow(d + 0.055 + 0.011 * gas, 0.002) * np.clip(flow + 0.6, 0, 1)
    for i in range(4):
        a = i * 1.57 + 0.65
        dx = x - 0.52 * np.cos(a)
        dy = y - 0.52 * np.sin(a)
        light += glow(np.hypot(dx, dy), 0.047) * 3 + glow(dx, 0.135) * glow(dy, 0.0025) * 1.65
    # Embers follow the tangents of the shock wave.
    dust = Image.new("L", (size, size))
    draw = ImageDraw.Draw(dust)
    for i in range(int(950 * intensity + 100)):
        a = rng.random() * np.pi * 2
        r = 0.56 + rng.normal() * 0.153
        px = (1 + r * np.cos(a)) * size / 2
        py = (1 + r * np.sin(a)) * size / 2
        length = rng.exponential(0.004) * size
        draw.line(
            (px, py, px + length * np.cos(a + 0.86), py + length * np.sin(a + 0.86)),
            int(rng.uniform(30, 255)),
            width=max(1, round(size / 520)),
        )
    light += np.asarray(dust) / 122
    light *= np.clip((0.99 - radius) * 5, 0, 1) * (0.38 + intensity * 0.86)
    tint = np.array(color, dtype="f") / 255
    rgb = 1 - np.exp(-light[:, :, None] * (tint**1.6 * 2.1) - 0.035 * light[:, :, None] ** 2)
    alpha = np.maximum(rgb.max(axis=2), 0.001)
    return Image.fromarray(np.uint8(np.clip(np.dstack((rgb / alpha[:, :, None], alpha)), 0, 1) * 255))

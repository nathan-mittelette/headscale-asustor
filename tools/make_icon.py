#!/usr/bin/env python3
import math
import os
import struct
import zlib

W = H = 256
OUT = os.path.join(os.path.dirname(__file__), "..", "apkg", "CONTROL", "icon.png")

px = bytearray(W * H * 4)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + int(x)) * 4
        px[i:i + 4] = bytes(color)


def fill_disc(cx, cy, rad, color):
    for y in range(int(cy - rad), int(cy + rad) + 1):
        for x in range(int(cx - rad), int(cx + rad) + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= rad * rad:
                set_px(x, y, color)


def draw_segment(x0, y0, x1, y1, width, color):
    dx, dy = x1 - x0, y1 - y0
    steps = int(math.hypot(dx, dy) * 3) + 1
    rad = width / 2.0
    for s in range(steps + 1):
        t = s / steps
        cx, cy = x0 + dx * t, y0 + dy * t
        for y in range(int(cy - rad), int(cy + rad) + 1):
            for x in range(int(cx - rad), int(cx + rad) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rad * rad:
                    set_px(x, y, color)


def rounded_rect(x0, y0, x1, y1, rad, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            cx = min(max(x, x0 + rad), x1 - rad)
            cy = min(max(y, y0 + rad), y1 - rad)
            if (x - cx) ** 2 + (y - cy) ** 2 <= rad * rad:
                set_px(x, y, color)


def chunk(typ, data):
    return struct.pack(">I", len(data)) + typ + data + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def main():
    bg = (0x20, 0x24, 0x2F, 255)
    line = (0x4A, 0x55, 0x78, 255)
    node = (0x7C, 0x8A, 0xFF, 255)
    core = (0xE8, 0xEC, 0xFF, 255)
    rounded_rect(0, 0, W - 1, H - 1, 56, bg)
    a, b, c = (128, 62), (58, 190), (198, 190)
    draw_segment(*a, *b, 12, line)
    draw_segment(*b, *c, 12, line)
    draw_segment(*c, *a, 12, line)
    for p in (a, b, c):
        fill_disc(p[0], p[1], 27, node)
        fill_disc(p[0], p[1], 10, core)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 4:(y + 1) * W * 4])
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    out = os.path.abspath(OUT)
    with open(out, "wb") as f:
        f.write(png)
    print(out, len(png), "bytes")


if __name__ == "__main__":
    main()

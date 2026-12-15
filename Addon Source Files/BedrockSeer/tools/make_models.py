#!/usr/bin/env python3
"""Generates every overlay model that is not from the BE Technical Resource Pack:
chunk borders, spawn spheres, spawner range, the compass and the FPS readout,
plus the chunk grid texture. Every file is written whole, from scratch.
Run from the BedrockSeer folder:  python3 tools/make_models.py"""
import json, math, os
import numpy as np
from PIL import Image

RP = "BedrockSeer_RP"
M = f"{RP}/models/entity"

# file name -> (identifier, texture width, texture height, visible bounds, bounds y offset)
GEO = {
    "chunk":         ("geometry.asm.chunk",         512, 4096, 4096, 0),
    "chunk3x3":      ("geometry.asm.chunk3x3",      512, 4096, 4096, 0),
    "chunk5x5":      ("geometry.asm.chunk5x5",      512, 4096, 4096, 0),
    "sphere_inner":  ("geometry.asm.sphere_inner",   16,   16, 4096, 0),
    "sphere_outer":  ("geometry.asm.sphere_outer",   16,   16, 4096, 0),
    "spawner_inner": ("geometry.asm.spawner_inner",  16,   16, 4096, 0),
    "spawner_outer": ("geometry.asm.spawner_outer",  16,   16, 4096, 0),
    "compass":       ("geometry.asm.compass",       128,  128, 4096, 0.75),
}

def geometry(identifier, tw, th, bounds, oy, bones):
    return {"description": {"identifier": identifier, "texture_width": tw, "texture_height": th,
                            "visible_bounds_width": bounds, "visible_bounds_height": bounds,
                            "visible_bounds_offset": [0, oy, 0]},
            "bones": bones}

def write(name, geometries):
    with open(f"{M}/{name}.geo.json", "w") as f:
        json.dump({"format_version": "1.12.0", "minecraft:geometry": geometries}, f, indent=1)

def set_bones(name, bones):
    write(name, [geometry(*GEO[name], bones)])

# ---------- chunk borders ----------
CELL, H = 256, 2048          # one chunk = 16 blocks = 256 model units; 128 blocks tall
Y0 = -256.5                  # walls start 16 blocks below the bottom of the stand's 16-block section

def chunk_walls(lo, hi):
    """Grid lines around the cells lo..hi (inclusive) in both directions.
    Cell (i,j) covers x [i*256,(i+1)*256] and z [-(j+1)*256,-j*256]."""
    cubes = []
    for j in range(lo, hi + 1):
        for i in range(lo, hi + 2):      # walls running along z at x = i*256
            cubes.append({"origin": [i * CELL, Y0, -(j + 1) * CELL], "size": [0, H, CELL], "uv": [0, 0]})
    for i in range(lo, hi + 1):
        for j in range(lo, hi + 2):      # walls running along x at z = -j*256
            cubes.append({"origin": [i * CELL, Y0, -j * CELL], "size": [CELL, H, 0], "uv": [0, 0]})
    return [{"name": "chunk", "pivot": [0, 0, 0], "cubes": cubes}]

# keep the stand's own chunk on the same side as before (x 0..256, z -256..0)
set_bones("chunk", chunk_walls(0, 0))
set_bones("chunk3x3", chunk_walls(-1, 1))
set_bones("chunk5x5", chunk_walls(-2, 2))

# ---------- chunk grid texture (1024 x 8192, repeats every 32 px = 1 block) ----------
W, Hh = 1024, 8192
img = np.zeros((Hh, W, 4), np.uint8)
img[..., :] = (60, 220, 200, 36)                 # soft teal fill
y = np.arange(Hh)[:, None]; x = np.arange(W)[None, :]
line = ((y % 32) < 2) | ((x % 32) < 2)
img[line] = (255, 255, 255, 120)                 # block lines
thick = ((y % 512) < 6) | ((x % 512) < 6)        # every 16 blocks (chunk edge) stronger
img[thick] = (60, 255, 220, 230)
Image.fromarray(img, "RGBA").save(f"{RP}/textures/chunk_outer.png")

# ---------- spawn spheres: flat tangent squares, 15 deg steps ----------
def sphere(R, cy, step, axis_pivot):
    size = round(2 * R * math.tan(math.radians(step / 2)), 1)
    n = int(180 // step)
    bones = []
    for k in range(n):
        cubes = []
        for m in range(int(360 // step)):
            if k and m in (0, int(180 // step)):
                continue                      # poles only once
            c = {"origin": [-size / 2, cy + R, -size / 2], "size": [size, 0, size], "uv": [0, 0]}
            if m:
                c["pivot"] = axis_pivot
                c["rotation"] = [-step * m, 0, 0]
            cubes.append(c)
        b = {"name": str(k + 1), "parent": None, "pivot": axis_pivot, "cubes": cubes}
        if k:
            b["rotation"] = [0, -step * k, 0]
        bones.append(b)
    return bones

def build_sphere(name, root, R, pivot_y):
    pv = [0, pivot_y, 0]
    bones = [{"name": root, "pivot": pv}]
    for b in sphere(R, pivot_y, 15, pv):
        b["parent"] = root
        bones.append(b)
    set_bones(name, bones)

build_sphere("sphere_inner", "sphere_inner", 384, 8)      # 24 block radius
build_sphere("sphere_outer", "sphere_outer", 712, 0)      # 44.5 block radius

# ---------- spawner: inner box, outer sphere ----------
def spawner_inner():
    s, h0, h1 = 144, -32, 16
    cubes = [
        {"origin": [-s / 2, h0, -s / 2], "size": [s, 0, s], "uv": [0, 0]},
        {"origin": [-s / 2, h1, -s / 2], "size": [s, 0, s], "uv": [0, 0]},
        {"origin": [-s / 2, h0, s / 2], "size": [s, h1 - h0, 0], "uv": [0, 0]},
        {"origin": [-s / 2, h0, -s / 2], "size": [s, h1 - h0, 0], "uv": [0, 0]},
        {"origin": [s / 2, h0, -s / 2], "size": [0, h1 - h0, s], "uv": [0, 0]},
        {"origin": [-s / 2, h0, -s / 2], "size": [0, h1 - h0, s], "uv": [0, 0]},
    ]
    set_bones("spawner_inner", [{"name": "spawner", "pivot": [0, -8, 0], "cubes": cubes}])

spawner_inner()

def spawner_outer():
    R, step, cy = 256, 10, -32
    size = round(2 * R * math.tan(math.radians(step / 2)), 1)
    n = 180 // step
    pv = [0, cy, 0]
    bones = [{"name": "spawner_outer", "pivot": [0, -24, 0]}]
    for k in range(n):
        cubes = []
        for m in range(n):
            for sy in (R, -R):
                c = {"origin": [-size / 2, cy + sy - (0 if sy > 0 else 0), -size / 2], "size": [size, 0, size], "uv": [0, 0]}
                if m:
                    c["pivot"] = pv
                    c["rotation"] = [0, 0, step * m]
                cubes.append(c)
        b = {"name": str(k + 1), "parent": "spawner_outer", "pivot": [0, -24, 0], "cubes": cubes}
        if k:
            b["rotation"] = [0, -step * k, 0]
        bones.append(b)
    set_bones("spawner_outer", bones)

spawner_outer()

# ---------- compass: flat ring plate, four arms with letter panels beyond the ring ----------
def compass():
    bones = [{"name": "compass", "pivot": [0, 16, 0],
              "cubes": [{"origin": [-16, 0, -16], "size": [32, 0, 32], "uv": [0, 64]}]}]
    for k, (name, turn) in enumerate([("north", 0), ("south", 180), ("east", 90), ("west", -90)]):
        b = {"name": name, "parent": "compass", "pivot": [0, 16, 0],
             "cubes": [{"origin": [-4, 0.3, -16], "size": [8, 0, 16], "uv": [0, 16 * k]},      # arm
                       {"origin": [-6, 0.3, -31], "size": [12, 0, 14], "uv": [64, 16 * k]}]}   # letter
        if turn:
            b["rotation"] = [0, turn, 0]
        bones.append(b)
    set_bones("compass", bones)

compass()

# ---------- FPS readout: label above three digits, repeated on all four sides ----------
# Each element is a thin box whose outward (north) face carries the texture, copied
# round the vertical axis every 90 degrees so it reads from any side while it spins.
def ring(origin, size, uv):
    out = []
    for turn in (0, 90, 180, 270):
        c = {"origin": origin, "size": size, "uv": uv}
        if turn:
            c["pivot"] = [0, 0, 0]
            c["rotation"] = [0, turn, 0]
        out.append(c)
    return out

def fps_readout():
    geos = [geometry("geometry.asm.fps_label", 112, 16, 4096, 0.75,
                     [{"name": "fps_label", "pivot": [0, 0, 0],
                       "cubes": ring([-24, 48, -24.1], [48, 8, 8], [0, 0])}])]
    for digit, x in (("hundreds", -24), ("tens", -8), ("units", 8)):
        geos.append(geometry(f"geometry.asm.fps_{digit}", 64, 64, 1024, 0.75,
                             [{"name": "fps_digit", "pivot": [0, 0, 0],
                               "cubes": ring([x, 32, -24.1], [16, 16, 8], [8, 24])}]))
    write("fps_readout", geos)

fps_readout()
print("models and texture written")

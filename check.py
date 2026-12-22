"""Offline v1 geometry preflight. No credentials or network needed."""

import json
import sys
import re
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check(data):
    require(set(data) == {"target", "metadata", "mesh"}, "Unexpected payload fields")
    west, south, east, north = data["target"]["bounds"]
    mesh = data["mesh"]
    require(
        set(mesh) in ({"vertices", "triangles"}, {"vertices", "triangles", "colors"}),
        "Unexpected mesh fields",
    )
    vertices, faces = mesh["vertices"], mesh["triangles"]
    require(3 <= len(vertices) <= 30000 and 1 <= len(faces) <= 50000, "Mesh size")
    if "colors" in mesh:
        colors = mesh["colors"]
        require(
            type(colors) is list
            and len(colors) == len(faces)
            and all(
                isinstance(c, str) and re.fullmatch("#[0-9a-fA-F]{6}", c)
                for c in colors
            ),
            "One #RRGGBB per triangle",
        )
    for x, y, z in vertices:
        require(
            all(type(i) in (float, int) for i in (x, y, z)),
            "Numeric coordinates required",
        )
        require(
            west <= x <= east and south <= y <= north and -50 <= z <= 1000,
            "Outside bounds",
        )
    used = set()
    for face in faces:
        require(
            len(face) == 3
            and all(type(i) is int and 0 <= i < len(vertices) for i in face),
            "Index",
        )
        a, b, c = (vertices[i] for i in face)
        u, v = ([p[i] - a[i] for i in range(3)] for p in (b, c))
        require(
            any(u[i] * v[i - 1] != v[i] * u[i - 1] for i in range(3)), "Degenerate face"
        )
        used.update(face)
    require(len(used) == len(vertices), "Unused vertices")
    return len(vertices), len(faces)


if __name__ == "__main__":
    with Path(sys.argv[1]).open("rb") as stream:
        raw = stream.read(2_000_001)
    require(len(raw) <= 2_000_000, "Payload too large")
    print("Vertices and triangles:", *check(json.loads(raw.decode("utf8"))))

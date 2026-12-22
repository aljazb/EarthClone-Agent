"""Small metric mesh builder for convex, clockwise building footprints."""

import math


class Building:
    def __init__(self, target):
        self.bounds = target["bounds"]
        ring = target["footprint"]
        if ring[0] != ring[-1] or len(ring) < 4:
            raise ValueError("Expected closed outline")
        self.lat, self.lon = ring[0]
        self.sx = 111320 * math.cos(math.radians(self.lat))
        self.xy = [
            ((x - self.lon) * self.sx, (y - self.lat) * 111320) for y, x in ring[:-1]
        ]
        self.mesh = {"vertices": [], "triangles": [], "colors": []}
        self.lengths = []
        for i, b in enumerate(self.xy):
            a, c = self.xy[i - 1], self.xy[(i + 1) % len(self.xy)]
            if (b[0] - a[0]) * (c[1] - b[1]) >= (b[1] - a[1]) * (c[0] - b[0]):
                raise ValueError("Requires strictly convex clockwise outline")
            self.lengths.append(math.dist(b, c))

    def prism(self, ring, bottom, top, color):
        """Extrude a clockwise local ring with outward winding."""
        if top <= bottom:
            raise ValueError("Invalid elevations")
        vs = self.mesh["vertices"]
        base, n = len(vs), len(ring)
        for z in (bottom, top):
            for x, y in ring:
                vs.append(
                    [
                        round(self.lon + x / self.sx, 10),
                        round(self.lat + y / 111320, 10),
                        round(z, 4),
                    ]
                )

        def tri(a, b, c):
            self.mesh["triangles"].append([base + a, base + b, base + c])
            self.mesh["colors"].append(color)

        for i in range(1, n - 1):
            tri(0, i, i + 1)
            tri(n, n + i + 1, n + i)
        for i in range(n):
            j = (i + 1) % n
            tri(i, i + n, j + n)
            tri(i, j + n, j)

    def shell(self, bottom, top, color, scale=1):
        """Use scale < 1 for inset walls where projections need clearance."""
        cx, cy = [sum(v) / len(v) for v in zip(*self.xy)]
        self.prism(
            [(cx + (x - cx) * scale, cy + (y - cy) * scale) for x, y in self.xy],
            bottom,
            top,
            color,
        )

    def panel(self, edge, start, end, bottom, top, inner, outer, color):
        """Distances in metres from the start of the original edge. Positive depth faces the street."""
        l = self.lengths[edge]
        if not (0 <= start < end <= l and inner < outer):
            raise ValueError("Invalid panel span or depth")
        x, y = self.xy[edge]
        a, b = self.xy[(edge + 1) % len(self.xy)]
        dx, dy = (a - x) / l, (b - y) / l
        self.prism(
            [
                (x + dx * u - dy * v, y + dy * u + dx * v)
                for u, v in [(start, inner), (start, outer), (end, outer), (end, inner)]
            ],
            bottom,
            top,
            color,
        )

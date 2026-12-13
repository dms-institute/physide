"""Ground P1 master coordinates in mm, +X forward, +Y left, Z up."""

import math
from functools import lru_cache
import cadquery as cq
from cadquery import Vector as V

INK = "#222d38"
TIRE = "#161d26"
AL = "#a6b4bf"
SNOW = "#e4e9e7"
BLUE = "#17608b"
TEAL = "#2fc6b1"
GOLD = "#ff912f"
GLASS = "#103449"


@lru_cache(None)
def brick(size, r):
    b = cq.Workplane("XY").box(*size)
    if r:
        b = b.edges().fillet(r)
    return b.val()


def box(p, size, r=0):
    return brick(tuple(size), r).translate(p)


def flat_ends(center, size, radius):
    return cq.Workplane("XY").box(*size).edges("|Z").fillet(radius).val().translate(center)


def cyl(p, d, t, axis="z", hole=0):
    v = {"x": V(1, 0, 0), "y": V(0, 1, 0), "z": V(0, 0, 1)}[axis]
    base = V(*p) - v * t / 2
    outer = cq.Solid.makeCylinder(d / 2, t, base, v)
    return outer.cut(cq.Solid.makeCylinder(hole / 2, t + 2, base - v, v)) if hole else outer


def plate(p, w, h, t, dx, dy, d, r=6):
    b = cq.Workplane("XY").box(w, h, t).edges("|Z").fillet(r)
    return (
        b.faces(">Z")
        .workplane()
        .pushPoints([(i * dx / 2, j * dy / 2) for i in [-1, 1] for j in [-1, 1]])
        .hole(d)
        .val()
        .translate(p)
    )


def bar(a, b, w, h, wall=3):
    x, y, z = V(*b) - V(*a)
    assert abs(y) < 0.00001
    length = math.hypot(x, z)
    part = box((0, 0, 0), (length, w, h))
    if wall:
        part = part.cut(box((0, 0, 0), (length + 2, w - 2 * wall, h - 2 * wall)))
    return part.rotate((0, 0, 0), (0, 1, 0), -math.degrees(math.atan2(z, x))).translate(
        (V(*a) + V(*b)) / 2
    )


def shaft(a, b, diameter):
    v = V(*b) - V(*a)
    return cq.Solid.makeCylinder(diameter / 2, v.Length, V(*a), v.normalized())


class Design:
    def __init__(self):
        self.items = []
        self.axes = {}
        self.origin = {}

    def node(self, key, pos, parent=None, axis=None, span=None, drive=None):
        assert key not in self.axes
        self.axes[key] = (parent, axis, span, drive)
        self.origin[key] = tuple(pos)
        self.group = key

    def add(self, key, shape, col, material="Al alloy", role="custom"):
        self.items.append((self.group, key, shape, col, material, role))

    def body(self, key, p, size, col=SNOW, r=3, mat="Al alloy", role="custom"):
        self.add(key, box(p, size, r), col, mat, role)

    def pod(self, p, d, length, axis="y", sign=1):
        x, y, z = p

        def at(u, a=0, b=0):
            return {
                "y": (x + a, y + u * sign, z + b),
                "x": (x + u * sign, y + a, z + b),
                "z": (x + a, y + b, z + u * sign),
            }[axis]

        self.add("cartridge", cyl(p, d, length, axis), INK, "mixed", "drive envelope")
        self.add("bezel", cyl(at(length / 2 + 2), d * 0.94, 4, axis, d * 0.76), AL)
        self.add("encoder_cap", cyl(at(length / 2 + 2), d * 0.72, 4, axis), BLUE)
        self.add("index", cyl(at(length / 2 + 4.5), d * 0.44, 1, axis, d * 0.36), GOLD)
        for n in range(6):
            theta = math.pi * n / 3
            self.add(
                "cover_screw",
                cyl(
                    at(length / 2 + 4.8, d * 0.425 * math.cos(theta), d * 0.425 * math.sin(theta)),
                    min(d * 0.064, 7),
                    1.6,
                    axis,
                ),
                TIRE,
                "steel",
                "fastener envelope",
            )

    def receiver(self, body, x, y, z, hollow=False):
        """Top-entry inserts. Thread forms are represented by pitch-free cylinders."""
        for i in (-50, 50):
            for j in (-50, 50):
                q = (x + i, y + j, z - 11)
                body = body.cut(cyl((x + i, y + j, z - 10.5), 12, 23))
                self.add("insert", cyl(q, 12, 22, "z", 8), AL, "steel", "thread insert envelope")
        for sign in (-1, 1):
            q = (x + 56 * sign, y, z - 6)
            body = body.cut(cyl((q[0], y, z - 5.5), 6, 13))
            if hollow:
                self.add("locator_boss", cyl((q[0], y, z - 9), 12, 10, "z", 6), AL)
            self.add("locator", cyl((q[0], y, z - 3), 6, 18), GOLD, "steel")
        return body

    def dock(self, x, y, z):
        face = plate((x, y, z + 6), 140, 140, 12, 100, 100, 9, 10)
        face = face.cut(cyl((x - 56, y, z + 3), 6.1, 8))
        slot = cq.Workplane("XY").slot2D(8.1, 6.1).extrude(8).val().translate((x + 56, y, z - 1))
        self.add("D140", face.cut(slot), AL)
        for i in (-50, 50):
            for j in (-50, 50):
                u, v = x + i, y + j
                self.add("dock_washer", cyl((u, v, z + 13), 16, 2, "z", 8.4), AL, "steel")
                bolt = cyl((u, v, z - 2), 8, 32).fuse(cyl((u, v, z + 18), 13, 8))
                socket = (
                    cq.Workplane("XY")
                    .polygon(6, 6 / math.cos(math.pi / 6))
                    .extrude(5)
                    .val()
                    .translate((u, v, z + 18))
                )
                self.add("dock_bolt", bolt.cut(socket), INK, "steel", "threaded fastener envelope")

    def arm(self, tag, parent, x, y, z, side):
        a = self.add
        k = tag + "_"
        self.node(k + "dock", (x, y, z - 158), parent)
        self.dock(x, y, z - 158)
        self.node(k + "yaw", (x, y, z - 146), k + "dock", "z", (-1.57, 1.57), "M")
        self.pod((x, y, z - 106), 116, 68, "z", -1)
        a("yaw_register", cyl((x, y, z - 145), 40, 2), AL)
        self.node(k + "pitch", (x, y, z), k + "yaw", "y", (-1.2, 1.2), "L")
        self.pod((x, y, z), 144, 144, "y", side)
        self.node(k + "roll", (x + 72, y, z), k + "pitch", "x", (-1.57, 1.57), "M")
        self.pod((x + 105, y, z), 106, 66, "x")
        a("roll_register", cyl((x + 143, y, z), 37, 2, "x"), AL)
        a("upper_tube", bar((x + 144, y, z), (x + 214, y, z), 60, 40), SNOW)
        self.body("upper_spine", (x + 179, y, z + 23), (68, 18, 6), BLUE, 2)
        self.node(k + "elbow", (x + 270, y, z), k + "roll", "y", (-1.8, 0.15), "M")
        self.pod((x + 270, y, z), 112, 106, "y", side)
        a("forearm_tube", bar((x + 326, y, z), (x + 456, y, z), 50, 30), SNOW)
        self.body("cable_cover", (x + 391, y, z + 19), (128, 21, 8), INK, 3, "polymer")
        self.node(k + "wrist", (x + 500, y, z), k + "elbow", "y", (-1.2, 1.2), "S")
        self.pod((x + 500, y, z), 88, 78, "y", side)
        self.node(k + "tool", (x + 544, y, z), k + "wrist", "x", (-1.57, 1.57), "S")
        self.pod((x + 568, y, z), 80, 48, "x")
        a("tool_register", cyl((x + 597, y, z), 26, 2, "x"), AL)
        self.body("tool_bridge", (x + 604, y, z), (12, 112, 38), BLUE, 3)
        # The supported fixture eye enters along X. The removable pin is installed along Y.
        for s in (-1, 1):
            q = (x + 632, y + s * 49, z)
            blade = box((x + 638, y + s * 49, z), (56, 14, 34), 3).cut(cyl(q, 14, 16, "y"))
            a("finger", blade, AL)
            a("pin_bush", cyl(q, 14, 14, "y", 10.2), GOLD, "steel")
        pin = cyl((x + 632, y + 7, z), 10, 126, "y").fuse(cyl((x + 632, y - 59, z), 18, 6, "y"))
        a("capture_pin", pin, AL, "steel", "threaded end envelope")
        a("lock_washer", cyl((x + 632, y + 57, z), 20, 2, "y", 10.4), AL, "steel")
        nut = (
            cq.Workplane("XZ")
            .polygon(6, 17 / math.cos(math.pi / 6))
            .extrude(10)
            .val()
            .translate((x + 632, y + 68, z))
        )
        a(
            "lock_nut",
            nut.cut(cyl((x + 632, y + 63, z), 10, 12, "y")),
            GOLD,
            "steel",
            "locking nut envelope",
        )
        self.body(
            "tool_camera", (x + 569, y, z + 51), (34, 36, 22), INK, 4, "mixed", "camera envelope"
        )
        a("lens", cyl((x + 590, y, z + 51), 16, 8, "x"), GLASS, "glass")

    def bench(self):
        self.node("bed", (0, 0, 0))
        self.add("anchor_plate", plate((0, 0, 10), 760, 400, 20, 700, 340, 13, 15), INK)
        for y in (-112, 112):
            self.body("rail", (0, y, 35), (690, 34, 30), AL, 2)
            self.body("slot", (0, y, 51), (664, 7, 2), TIRE, 0.7)
        for i, x in enumerate((-265, -70, 145, 272)):
            self.node("station_" + str(i), (x, 0, 52), "bed")
            self.add("saddle", plate((x, 0, 60), 112, 270, 16, 82, 224, 9), BLUE)
            self.body("post", (x, 0, 100), (80, 70, 64), AL, 3)
            if i == 0:
                self.pod((x, 0, 204), 144, 96, "x", -1)
            if i == 1:
                self.body("sensor_plinth", (x, 0, 144), (76, 70, 24), INK)
                self.add(
                    "torque_cell", cyl((x, 0, 204), 96, 100, "x"), GOLD, "mixed", "sensor envelope"
                )
            if i == 2:
                self.add(
                    "absorber", cyl((x, 0, 204), 144, 160, "x"), INK, "mixed", "brake envelope"
                )
            if i == 3:
                self.body("tail", (x, 0, 178), (36, 120, 92), SNOW, 4)
                self.add("tach", cyl((x + 30, 0, 204), 36, 24, "x"), TEAL)
        self.node("test_axis", (-217, 0, 204), "station_0", "x", (-3.14, 3.14), "L")
        for x, l in [(-168.5, 97), (22.5, 85), (239.5, 29)]:
            self.add("spindle", cyl((x, 0, 204), 24, l, "x"), AL, "steel")
            self.add("coupler", cyl((x, 0, 204), 52, min(l - 2, 48), "x", 24), BLUE)
        self.node("access", (0, 0, 0), "bed")
        for y in [-148, 148]:
            self.body("guard", (0, y, 163), (702, 5, 286), GLASS, 1, "polycarbonate")
            self.body("guard_edge", (0, y, 311), (712, 14, 10), GOLD, 2)
        self.body("visor", (0, 0, 309), (702, 282, 6), GLASS, 1, "polycarbonate")

    def base(self):
        self.node("deck", (0, 0, 400))
        self.body("monocoque", (0, 0, 400), (700, 452, 130), SNOW, 32, "mixed", "chassis envelope")
        for s in [-1, 1]:
            self.body("rub_strip", (0, 231 * s, 408), (390, 10, 55), INK, 4, "polymer")
            self.body("rail", (0, 184 * s, 474), (580, 27, 18), BLUE, 6)
            for i in range(8):
                self.body("fin", (-130 + 32 * i, 238 * s, 408), (14, 4, 36), AL, 1)
        self.add(
            "skid",
            flat_ends((0, 0, 326), (580, 380, 18), 8).cut(
                flat_ends((0, 0, 330), (574, 374, 20), 5)
            ),
            INK,
            "polymer",
        )
        self.body(
            "power_sled",
            (-212, 0, 492),
            (252, 304, 54),
            INK,
            12,
            "mixed",
            "battery and compute bay",
        )
        self.body("release", (-212, 0, 524), (98, 26, 10), GOLD, 4)
        self.body("bumper", (357, 0, 405), (14, 286, 72), INK, 6)
        for y in (-76, 76):
            self.add("front_optic", cyl((371, y, 405), 34, 14, "x"), GLASS, "glass")
            self.add("optic_ring", cyl((371, y, 405), 44, 14, "x", 35), TEAL)
        for sx in [-1, 1]:
            for sy in [-1, 1]:
                key = ("front" if sx == 1 else "rear") + ("_left" if sy == 1 else "_right")
                x, y = sx * 270, sy * 330
                h = V(x, y, 400)
                w = V(sx * 450, y, 80)
                delta = w - h
                u = (240**2 - 230**2 + delta.Length**2) / (2 * delta.Length)
                bend = math.sqrt(240**2 - u * u)
                knee = h + delta.normalized() * u + V(delta.z, 0, -delta.x).normalized() * sx * bend
                self.node(key + "_hip", (x, sy * 280, 400), "deck", "x", (-0.45, 0.45), "M")
                self.pod((x, sy * 280, 400), 108, 110, "x", 1 if sy > 0 else -1)
                self.node(key + "_thigh", h, key + "_hip", "y", (-1.3, 1.3), "L")
                self.pod((x, sy * 368, 400), 140, 68, "y", sy)
                v = (knee - h).normalized()
                self.add("femur", bar(h + v * 70, knee - v * 70, 64, 68), BLUE)
                self.node(key + "_shin", knee, key + "_thigh", "y", (-1.8, 1.8), "L")
                self.pod(knee, 140, 114, "y", sy)
                v = (w - knee).normalized()
                self.add("tibia", bar(knee + v * 70, w - v * 40, 54, 56), SNOW)
                self.add("axle", cyl((w.x, sy * 349, 80), 80, 96, "y", 68), INK)
                y = sy * 437
                w = V(w.x, y, 80)
                self.node(key + "_wheel", w, key + "_shin", "y", (-6.28, 6.28), "W")
                self.add("tyre", cyl(w, 156, 76, "y", 110), TIRE, "rubber")
                rim = cyl(w, 110, 78, "y", 87)
                for side in (-1, 1):
                    rim = rim.cut(cyl((w.x, y + side * 23, 80), 104, 40, "y", 93))
                self.add("rim", rim, AL)
                self.pod(w, 87, 80, "y", sy)
                for j in range(18):
                    theta = math.pi * j / 9
                    self.add(
                        "tread",
                        box((w.x, y, 159), (9, 78, 2), 0.75).rotate(
                            w, w + V(0, 1, 0), math.degrees(theta)
                        ),
                        INK,
                        "rubber",
                    )

    def trunk(self, root, bottom, z):
        self.node("thorax", (0, 0, bottom), root)
        center = (0, 0, (bottom + z - 198) / 2)
        height = z - 198 - bottom
        self.add(
            "backbone",
            flat_ends(center, (124, 202, height), 10).cut(
                flat_ends(center, (116, 194, height + 2), 6)
            ),
            INK,
        )
        beam = box((0, 0, z - 178), (146, 588, 40), 10)
        beam = beam.cut(box((0, 0, z - 178), (138, 590, 32)))
        for j in [-220, 220]:
            for a in [-50, 50]:
                for b in [-50, 50]:
                    sleeve = cyl((a, j + b, z - 178), 16, 32, "z", 9)
                    self.add("crush_sleeve", sleeve.cut(cyl((a, j + b, z - 168), 12, 24)), AL)
                    beam = beam.cut(cyl((a, j + b, z - 178), 9, 42))
            beam = self.receiver(beam, 0, j, z - 158, True)
        self.add("shoulder_beam", beam, BLUE)
        self.body("chest", (0, 0, z - 43), (182, 202, 230), SNOW, 30, "mixed", "compute bay")
        self.body("chest_badge", (94, 0, z - 28), (6, 130, 34), INK, 2)
        self.body("status", (98, 0, z - 28), (2, 93, 6), TEAL, 0.8)
        for y in (-1, 1):
            self.body("flank", (-8, y * 107, z - 45), (94, 12, 156), INK, 4)
        self.node("vision", (0, 0, z + 72), "thorax")
        self.add("neck", cyl((0, 0, z + 98), 86, 52, "z", 76), INK)
        head = (8, 0, z + 191)
        self.add(
            "shell",
            box(head, (164, 204, 134), 38)
            .cut(box(head, (158, 198, 128), 35))
            .cut(cyl((8, 0, z + 126), 64, 12)),
            SNOW,
            "polymer",
        )
        self.body("visor", (99, 0, z + 196), (18, 156, 64), INK, 8)
        for s in [-1, 1]:
            self.group = "vision"
            self.add("stereo", cyl((111, 50 * s, z + 196), 31, 6, "x"), GLASS, "glass")
            self.add("iris", cyl((114.5, 50 * s, z + 196), 19, 1, "x", 13), TEAL)
            self.add("audio", cyl((2, 106 * s, z + 185), 64, 8, "y"), BLUE)
            self.arm("left" if s == 1 else "right", "thorax", 0, 220 * s, z, s)

    def biped(self):
        self.node("pelvis", (0, 0, 820))
        # Through-bridge sleeves allow the motors to be withdrawn upwards.
        bridge = box((0, 0, 944), (168, 542, 32), 10)
        for side in (-1, 1):
            y = side * 200
            bridge = bridge.cut(cyl((0, y, 944), 114, 36))
            flange = cyl((0, y, 964), 138, 8, "z", 108)
            for i in range(8):
                a = (i + 0.5) * math.pi / 4
                x1, y1 = 62 * math.cos(a), y + 62 * math.sin(a)
                hole = cyl((x1, y1, 948), 5.5, 46)
                bridge = bridge.cut(hole)
                flange = flange.cut(hole)
            self.add("yaw_flange", flange, BLUE)
            self.add("yaw_sleeve", cyl((0, y, 944), 112, 32, "z", 108), AL)
        for x in (-45, 45):
            bridge = bridge.cut(box((x, 0, 936), (56, 236, 36), 8))
        self.add("bridge", bridge, INK)
        self.body("sled", (-99, 0, 1015), (74, 264, 110), BLUE, 7, "mixed", "power bay")
        for s in [-1, 1]:
            y = 200 * s
            k = "port" if s == 1 else "starboard"
            self.node(k + "_stator", (0, y, 954), "pelvis")
            self.pod((0, y, 954), 108, 64, "z")
            self.node(k + "_yaw", (0, y, 922), k + "_stator", "z", (-0.7, 0.7), "M")
            self.add("hip_register", cyl((0, y, 919), 100, 6), AL)
            self.body("rear_yoke", (-61, y, 909), (136, 58, 14), AL, 3)
            self.body("bearing_seat", (-110, y, 895), (38, 58, 14), BLUE, 2)
            self.node(k + "_roll", (0, y, 820), k + "_yaw", "x", (-0.55, 0.55), "L")
            self.pod((-110, y, 820), 136, 76, "x", -1)
            self.node(k + "_pitch", (0, y, 820), k + "_roll", "y", (-1.2, 1.1), "L")
            self.pod((0, y, 820), 144, 136, "y", s)
            self.add("femur", bar((0, y, 748), (0, y, 534), 84, 88), SNOW)
            self.body("thigh_cover", (49, y, 641), (10, 73, 186), BLUE, 4)
            self.node(k + "_knee", (0, y, 460), k + "_pitch", "y", (0, 1.8), "XL")
            self.pod((0, y, 460), 148, 134, "y", s)
            self.add("shin", bar((0, y, 386), (0, y, 157), 74, 78), BLUE)
            self.body("shin_shield", (46, y, 274), (14, 64, 188), SNOW, 5)
            self.node(k + "_ankle", (0, y, 100), k + "_knee", "y", (-0.65, 0.65), "M")
            self.pod((0, y, 100), 114, 106, "y", s)
            # The pitch barrel carries the output register. The foot and motor
            # case rotate together about the fore-aft axis through the barrel.
            register = cyl((57, y, 100), 48, 14, "x").cut(cyl((0, y, 100), 114, 110, "y"))
            self.add("roll_register", register, AL)
            self.node(k + "_foot", (64, y, 100), k + "_ankle", "x", (-0.35, 0.35), "M")
            self.pod((96, y, 100), 108, 64, "x")
            sole = plate((120, y, 8), 420, 140, 16, 360, 100, 9, 22)
            foot = plate((120, y, 22), 420, 140, 12, 360, 100, 9, 22)
            bore = cyl((96, y, 100), 108, 70, "x")
            saddle = box((96, y, 64), (60, 136, 72)).cut(bore)
            cap = cyl((96, y, 100), 120, 60, "x").intersect(box((96, y, 130), (62, 140, 60)))
            cap = cap.fuse(box((96, y, 106), (60, 136, 12))).cut(bore).clean()
            for dx in [-20, 20]:
                for dy in [-61, 61]:
                    hole = cyl((96 + dx, y + dy, 64), 5.5, 110)
                    saddle = saddle.cut(hole)
                    cap = cap.cut(hole)
                    foot = foot.cut(hole)
                    sole = sole.cut(cyl((96 + dx, y + dy, 8), 12, 20))
            self.add("roll_saddle", saddle, AL)
            self.add("roll_cap", cap, BLUE)
            self.add("sole", sole, TIRE, "rubber")
            self.add("footplate", foot, AL)
            self.body("toe", (202, y, 38), (116, 118, 20), SNOW, 9, "polymer", "toe cover")
        self.trunk("pelvis", 960, 1280)


def make(key):
    d = Design()
    if key == "actuator-bench":
        d.bench()
    if key == "shared-arm":
        d.node("plinth", (0, 0, 0))
        d.add("table_plate", plate((0, 0, 10), 400, 320, 20, 340, 260, 13), INK)
        d.add(
            "column", d.receiver(plate((0, 0, 101), 128, 128, 162, 100, 100, 9, 8), 0, 0, 182), BLUE
        )
        d.arm("arm", "plinth", 0, 0, 340, 1)
    if key in ("wheeled-dog", "dog-with-arm", "centaur"):
        d.base()
        if key == "dog-with-arm":
            d.node("adapter", (220, 0, 465), "deck")
            d.add(
                "pedestal",
                d.receiver(
                    plate((220, 0, 573.5), 140, 140, 217, 100, 100, 9, 12).cut(
                        box((220, 0, 573.5), (100, 100, 230), 24)
                    ),
                    220,
                    0,
                    682,
                ),
                BLUE,
            )
            d.arm("arm", "adapter", 220, 0, 840, 1)
        if key == "centaur":
            d.trunk("deck", 465, 1020)
    if key == "humanoid":
        d.biped()
    assert d.items
    return d

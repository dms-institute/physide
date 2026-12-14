"""Render the manual hinge from the generated CAD. Run tilt.py before this file."""

from pathlib import Path
import cadquery as cq
import numpy as np
import moderngl as gl
import subprocess, math
from PIL import Image, ImageDraw, ImageFont

base = Path(__file__).resolve().parent
out = base / "tilt"
ctx = gl.create_standalone_context(backend="egl")
fb = ctx.simple_framebuffer((820, 560))
fb.use()
ctx.enable(gl.DEPTH_TEST)
prog = ctx.program(
    vertex_shader="""#version 330
in vec3 pos; in vec3 normal; uniform mat3 cam; uniform mat3 tilt; uniform vec3 color; out vec3 rgb;
void main(){
 vec3 p=cam*(tilt*(pos-vec3(94,0,-16))+vec3(15,0,0));
 gl_Position=vec4(p.x/73.,p.y/50.,-p.z/240.,1.);
 vec3 n=normalize(cam*tilt*normal);
 rgb=color*(.50+.50*abs(dot(n,normalize(vec3(-.3,.8,.55)))))+vec3(.04);
}""",
    fragment_shader="""#version 330
in vec3 rgb; out vec4 c; void main(){ c=vec4(rgb,1.); }""",
)
shapes = []


def add(s, c, rotates):
    v, f = s.tessellate(0.04)
    pts = np.array([p.toTuple() for p in v])[np.asarray(f)]
    normals = np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0])
    normals /= np.maximum(np.linalg.norm(normals, axis=1)[:, None], 1e-8)
    buf = ctx.buffer(
        np.column_stack([pts.reshape(-1, 3), np.repeat(normals, 3, axis=0)])
        .astype("f4")
        .tobytes()
    )
    shapes.append(
        (ctx.vertex_array(prog, [(buf, "3f 3f", "pos", "normal")]), c, rotates)
    )


add(
    cq.importers.importStep(
        str(base.parent / "small-drone-v0.1/geometry/step/unibody_frame.step")
    ).val(),
    (0.27, 0.35, 0.43),
    False,
)
add(cq.importers.importStep(str(out / "fork.step")).val(), (0.05, 0.56, 0.53), False)
add(cq.importers.importStep(str(out / "saddle.step")).val(), (0.98, 0.56, 0.09), True)
add(cq.Solid.makeBox(47, 14.8, 12.5, (70.5, -7.4, -22.25)), (0.09, 0.14, 0.21), True)
add(
    cq.Solid.makeCylinder(4, 0.05, (117.5, 0, -16), (1, 0, 0)), (0.26, 0.74, 0.90), True
)


def font(sz):
    return ImageFont.truetype("DejaVuSans-Bold.ttf", sz)


with subprocess.Popen(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1280x720",
        "-r",
        "24",
        "-i",
        "pipe:0",
        "-c:v",
        "libx264",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out / "Drone-Small-Tilt.mp4"),
    ],
    stdin=subprocess.PIPE,
) as enc:
    for i in range(360):
        t = i / 24

        def ease(v):
            return (1 - math.cos(math.pi * min(1, max(0, v)))) / 2

        deg = 45 * (ease((t - 2) / 3) + ease((t - 7) / 3))
        a = math.radians(deg)
        az = -0.87 - 0.53 * math.sin(t * 0.19)
        el = 0.4 - 0.78 * ease(t / 13)
        eye = [math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)]
        right = [-math.sin(az), math.cos(az), 0]
        prog["cam"].write(
            np.stack([right, np.cross(eye, right), eye]).T.astype("f4").tobytes()
        )
        tr = np.array(
            [[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]
        )
        fb.clear(0.934, 0.95, 0.96, 1)
        for vao, c, moves in shapes:
            prog["color"].value = c
            prog["tilt"].write((tr if moves else np.eye(3)).T.astype("f4").tobytes())
            vao.render()
        frame = Image.new("RGB", (1280, 720), "#eef2f5")
        frame.paste(
            Image.frombytes("RGB", (820, 560), fb.read(components=3)).transpose(
                Image.Transpose.FLIP_TOP_BOTTOM
            ),
            (0, 90),
        )
        d = ImageDraw.Draw(frame)
        d.rectangle((0, 0, 1280, 87), fill="#10293c")
        d.text((34, 25), "FRANKLIN    /    Drone Small", font=font(27), fill="white")
        d.text((937, 31), "MANUAL CAMERA TILT", font=font(21), fill="#8ee3d3")
        d.rounded_rectangle((834, 110, 1251, 657), radius=20, fill="white")
        d.text((867, 140), "ANGLE BELOW LEVEL", font=font(18), fill="#14665d")
        d.text((858, 172), f"{deg:.0f}°", font=font(90), fill="#142d42")
        for j, (item, color) in enumerate(
            [
                ("Fixed fork", "#138e87"),
                ("Rotating saddle", "#d87208"),
                ("Camera envelope", "#182d42"),
            ]
        ):
            y = 326 + 49 * j
            d.ellipse((869, y + 5, 888, y + 24), fill=color)
            d.text((905, y), item, font=font(22), fill="#142d42")
        d.multiline_text(
            (867, 504),
            "Set on the ground with\nthe battery disconnected.\nNo servo installed.",
            font=font(21),
            fill="#314857",
            spacing=10,
        )
        d.text(
            (34, 668),
            "CAD PREVIEW     /     Check actual antenna, wiring, bolt heads and ground clearance.",
            font=font(19),
            fill="#213b51",
        )
        enc.stdin.write(frame.tobytes())
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError("encoding failed")

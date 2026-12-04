import math, os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
S = 2               # supersample
W = H = 1080
FPS = 15
N = 207

BG = (246, 245, 240)
INK = (34, 34, 34)
GRAY = (120, 116, 108)
AGENT = (228, 221, 207)
MCP = (197, 217, 207)
MCP_HI = (160, 196, 180)
SKILL = (208, 207, 226)
SKILL_HI = (176, 174, 212)
TERRA = (210, 122, 95)
WHITE = (255, 255, 255)
PULSE = (210, 122, 95)

SUP = "/System/Library/Fonts/Supplemental/"
def f(name, size, index=0):
    return ImageFont.truetype(name, size * S, index=index)
SERIF = SUP + "Georgia.ttf"
SERIF_B = SUP + "Georgia Bold.ttf"
MONO = "/System/Library/Fonts/Menlo.ttc"

F_TITLE = f(SERIF, 44)
F_AGENT = f(SERIF_B, 38)
F_BOX = f(SERIF, 27)
F_FS = f(SERIF, 27)
F_LLM = f(SERIF_B, 32)
F_CODE = f(MONO, 30, 1)
F_SKILL = f(MONO, 25, 1)
F_FILE = f(MONO, 19)
F_SMALL = f(SERIF, 20)
F_CAP = f(SERIF, 32)

def s(v): return v * S

def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def ramp(i, a, b):
    return ease((i - a) / float(b - a))

def layer():
    return Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))

def comp(base, lay, alpha):
    if alpha <= 0:
        return base
    if alpha < 1:
        a = lay.getchannel("A").point(lambda p: int(p * alpha))
        lay.putalpha(a)
    return Image.alpha_composite(base, lay)

def rrect(d, box, r, fill, outline=None, width=0):
    d.rounded_rectangle([s(box[0]), s(box[1]), s(box[2]), s(box[3])], radius=s(r),
                        fill=fill, outline=outline, width=s(width) if width else 0)

def text_c(d, xy, txt, font, fill):
    d.text((s(xy[0]), s(xy[1])), txt, font=font, fill=fill, anchor="mm")

def text_l(d, xy, txt, font, fill):
    d.text((s(xy[0]), s(xy[1])), txt, font=font, fill=fill, anchor="lm")

def head(d, tip, ang, size=18):
    # open triangle arrowhead pointing along ang
    bx, by = tip[0] - size * math.cos(ang), tip[1] - size * math.sin(ang)
    px, py = -math.sin(ang), math.cos(ang)
    pts = [tip, (bx + px * size * 0.6, by + py * size * 0.6), (bx - px * size * 0.6, by - py * size * 0.6)]
    d.polygon([(s(x), s(y)) for x, y in pts], fill=BG, outline=INK, width=s(3))

def line(d, a, b, w=3, fill=INK):
    d.line([s(a[0]), s(a[1]), s(b[0]), s(b[1])], fill=fill, width=s(w))

def dot(d, c, r, fill):
    d.ellipse([s(c[0] - r), s(c[1] - r), s(c[0] + r), s(c[1] + r)], fill=fill)

def bez(p0, p1, p2, t):
    u = 1 - t
    return (u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
            u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1])

def curve(d, p0, p1, p2, upto=1.0, fill=INK, bg=None):
    pts = [bez(p0, p1, p2, k / 60.0 * upto) for k in range(61)]
    d.line([(s(x), s(y)) for x, y in pts], fill=fill, width=s(3), joint="curve")
    a = bez(p0, p1, p2, 0.97 * upto); b = bez(p0, p1, p2, upto)
    return b, math.atan2(b[1] - a[1], b[0] - a[0])

# geometry
MCP_X0, MCP_X1 = 36, 250
MCP_YS = [395, 520, 645]
MCP_H = 92
AG = (330, 300, 750, 740)
FS = (822, 300, 1048, 760)
SK_X0, SK_X1 = 838, 1032
MODEL_C = (450, 535)
CODE_C = (630, 535)
TOP = ((470, 470), (540, 400), (612, 473))
BOT = ((612, 600), (540, 670), (472, 603))
SKILLS = ["pdf", "docx", "xlsx"]
FILES = ["SKILL.md", "forms.md", "scripts/"]

CAPS = [
    (0, 30, ["An agent is a model in a loop,", "writing and running code"]),
    (30, 60, ["MCP servers connect the agent", "to outside tools and data"]),
    (60, 90, ["Skills are folders of instructions", "and scripts on the filesystem"]),
    (90, 150, ["At first the agent sees only skill names.", "It opens a folder when a task needs that skill."]),
    (150, 207, ["MCP reaches the tools.", "Skills hold the know-how."]),
]

def frame(i):
    img = Image.new("RGBA", (W * S, H * S), BG + (255,))
    out = ramp(i, 195, 206)          # fade out at the end
    keep = 1 - out

    # title
    L = layer(); d = ImageDraw.Draw(L)
    text_c(d, (540, 110), "How an agent uses MCP and skills", F_TITLE, INK)
    line(d, (440, 150), (640, 150), 2, GRAY)
    img = comp(img, L, keep)

    # agent
    a_ag = ramp(i, 0, 9) * keep
    L = layer(); d = ImageDraw.Draw(L)
    rrect(d, AG, 40, AGENT)
    text_c(d, (540, 350), "Agent", F_AGENT, INK)
    rrect(d, (MODEL_C[0] - 58, MODEL_C[1] - 58, MODEL_C[0] + 58, MODEL_C[1] + 58), 24, TERRA)
    text_c(d, MODEL_C, "LLM", F_LLM, WHITE)
    cx, cy = CODE_C
    rrect(d, (cx - 62, cy - 48, cx + 62, cy + 48), 6, WHITE, INK, 3)
    line(d, (cx - 62, cy - 30), (cx + 62, cy - 30), 3)
    line(d, (cx - 44, cy - 48), (cx - 44, cy - 30), 3)
    text_c(d, (cx, cy + 10), "</>", F_CODE, INK)
    b, ang = curve(d, *TOP); head(d, b, ang)
    b, ang = curve(d, *BOT); head(d, b, ang)
    # loop dot, one lap every 2 s
    t = (i % 30) / 30.0
    p = bez(*TOP, t * 2) if t < 0.5 else bez(*BOT, (t - 0.5) * 2)
    dot(d, p, 9, INK)
    img = comp(img, L, a_ag)

    # MCP servers
    a_m = ramp(i, 30, 40) * keep
    slide = (1 - ramp(i, 30, 40)) * -40
    grow = ramp(i, 36, 46)
    L = layer(); d = ImageDraw.Draw(L)
    for k, y in enumerate(MCP_YS):
        hit = 0.0
        if i >= 44:
            ph = ((i - 44 - k * 7) % 21) / 21.0
            hit = max(0.0, 1 - abs(ph - 0.5) * 6)
        fill = tuple(int(MCP[c] + (MCP_HI[c] - MCP[c]) * hit) for c in range(3))
        rrect(d, (MCP_X0 + slide, y - MCP_H / 2, MCP_X1 + slide, y + MCP_H / 2), 14, fill)
        text_c(d, ((MCP_X0 + MCP_X1) / 2 + slide, y), "MCP server", F_BOX, INK)
        x0, x1 = AG[0], MCP_X1 + 16
        xe = x0 + (x1 - x0) * grow
        if grow > 0.05:
            line(d, (x0, y), (xe, y))
            head(d, (xe, y), math.pi)
        if i >= 44:
            ph = ((i - 44 - k * 7) % 21) / 21.0
            px = x0 + (x1 + 20 - x0) * (1 - abs(1 - 2 * ph))
            dot(d, (px, y), 7, PULSE)
    img = comp(img, L, a_m)

    # filesystem + skills
    a_f = ramp(i, 60, 70) * keep
    grow_f = ramp(i, 64, 74)
    expand = ramp(i, 104, 118)
    files_a = ramp(i, 112, 124)
    sel = ramp(i, 100, 106)
    L = layer(); d = ImageDraw.Draw(L)
    rrect(d, FS, 22, BG, (190, 186, 178), 2)
    text_c(d, ((FS[0] + FS[2]) / 2, FS[1] + 40), "Filesystem", F_FS, INK)
    y = FS[1] + 82
    for k, name in enumerate(SKILLS):
        h = 70 + (130 * expand if k == 0 else 0)
        hi = sel if k == 0 else 0
        fill = tuple(int(SKILL[c] + (SKILL_HI[c] - SKILL[c]) * hi) for c in range(3))
        rrect(d, (SK_X0, y, SK_X1, y + h), 12, fill)
        text_l(d, (SK_X0 + 18, y + 35), name, F_SKILL, INK)
        text_l(d, (SK_X0 + 90, y + 36), "skill", F_SMALL, GRAY) if k else None
        if k == 0:
            text_l(d, (SK_X0 + 90, y + 36), "skill", F_SMALL, GRAY)
            if files_a > 0:
                for j, fn in enumerate(FILES):
                    fy = y + 78 + j * 36
                    c = tuple(int(fill[q] + (INK[q] - fill[q]) * files_a) for q in range(3))
                    text_l(d, (SK_X0 + 38, fy), fn, F_FILE, c)
                    line(d, (SK_X0 + 22, fy - 24), (SK_X0 + 22, fy + 1), 2, c)
                    line(d, (SK_X0 + 22, fy + 1), (SK_X0 + 30, fy + 1), 2, c)
        y += h + 16
    # arrow agent -> filesystem
    ay = 520
    x0, x1 = AG[2], FS[0] - 10
    xe = x0 + (x1 - x0) * grow_f
    if grow_f > 0.05:
        line(d, (x0, ay), (xe, ay))
        head(d, (xe, ay), 0)
    # pulse to the pdf skill
    if 92 <= i <= 104:
        t = (i - 92) / 12.0
        if t < 0.5:
            p = (x0 + (x1 - x0) * t * 2, ay)
        else:
            tt = (t - 0.5) * 2
            p = (x1 + (SK_X0 + 40 - x1) * tt, ay + (FS[1] + 117 - ay) * tt)
        dot(d, p, 8, PULSE)
    img = comp(img, L, a_f)

    # captions
    for a, b, lines in CAPS:
        ca = min(ramp(i, a, a + 5), 1 - ramp(i, b - 4, b) if b < 207 else 1.0)
        if b == 207:
            ca = ramp(i, a, a + 5) * keep
        if ca <= 0:
            continue
        L = layer(); d = ImageDraw.Draw(L)
        for j, ln in enumerate(lines):
            text_c(d, (540, 870 + j * 46), ln, F_CAP, INK)
        img = comp(img, L, ca)

    return img.convert("RGB").resize((W, H), Image.LANCZOS)

for i in range(N):
    frame(i).save(os.path.join(OUT, "f%04d.png" % i))
print("done")

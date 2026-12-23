#!/usr/bin/env python3
"""
Caught Red-Pawed: The Guilty Dog Christmas Picture Contest.

Three original concepts considered (WIN METHOD -- draw only the sharpest):
  1. Dog in a Santa hat sitting upright at the head of the table, a picked-clean
     turkey skeleton on the plate in front of him, gravy paw-prints leading away,
     whistling at the ceiling.
  2. Dog under the table with a turkey leg in his mouth, dragging the whole
     tablecloth (and every dish) down with him as he backs away.
  3. CHOSEN: Huge close-up guilty face filling the frame, BOTH front paws raised
     in surrender and literally red with cranberry sauce, sauce on his nose and
     chin, a tilted halo, puckered whistling lips with music notes, eyes rolled
     up-and-away -- while the ruined dinner (turkey carcass, tipped gravy boat,
     spilled cranberry, scattered peas, red paw-prints on the cloth) sits on the
     table in front of him and a speech bubble insists "IT WASN'T ME."
     It wins at thumbnail size: giant face + raised red paws + carcass reads in
     one glance, and the denial against the evidence is the instant laugh.

Deterministic, stdlib only. Drawn at 2x with scanline primitives, box-downsampled
to 1024x1024, PNG written via struct+zlib. No external assets, no randomness.
Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output, fallback ./entry.png).
"""
import os, struct, zlib, math

W = H = 1024
SS = 2                      # supersample factor
IW, IH = W * SS, H * SS
buf = bytearray(IW * IH * 3)

# palette
INK    = (58, 36, 24)
WALL_T = (34, 84, 72); WALL_B = (22, 58, 52)
FLOOR  = (112, 70, 42); FLOOR_D = (92, 56, 33)
CREAM  = (250, 238, 214); WHITE = (255, 252, 244)
FUR    = (214, 154, 84);  FUR_D = (166, 106, 52); EAR = (128, 76, 40)
MUZZLE = (246, 222, 182)
RED    = (196, 38, 44);   RED_D = (150, 24, 34);  SAUCE = (178, 20, 36)
GREEN  = (36, 116, 64);   GREEN_D = (24, 88, 48)
GOLD   = (250, 196, 64);  PINK = (244, 164, 150)
GREY   = (196, 200, 204); BONE = (248, 240, 220)

def px(x, y, c):
    if 0 <= x < IW and 0 <= y < IH:
        i = (y * IW + x) * 3
        buf[i], buf[i+1], buf[i+2] = c

def hline(x0, x1, y, c):
    if y < 0 or y >= IH: return
    x0 = max(0, x0); x1 = min(IW - 1, x1)
    if x1 < x0: return
    i = (y * IW + x0) * 3
    row = bytes(c) * (x1 - x0 + 1)
    buf[i:i+len(row)] = row

def rect(x, y, w, h, c):
    x, y, w, h = int(x*SS), int(y*SS), int(w*SS), int(h*SS)
    for yy in range(y, y+h):
        hline(x, x+w-1, yy, c)

def ellipse(cx, cy, rx, ry, c, outline=None, ow=5):
    if outline:
        ellipse(cx, cy, rx+ow, ry+ow, outline)
    cx, cy, rx, ry = cx*SS, cy*SS, rx*SS, ry*SS
    for yy in range(int(cy-ry), int(cy+ry)+1):
        t = (yy-cy)/ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1-t*t)
        hline(int(cx-dx), int(cx+dx), yy, c)

def circle(cx, cy, r, c, outline=None, ow=5):
    ellipse(cx, cy, r, r, c, outline, ow)

def poly(pts, c, outline=None, ow=5):
    pts = [(x*SS, y*SS) for x, y in pts]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys))+1):
        nodes = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i+1) % n]
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                nodes.append(x0 + (yy-y0)*(x1-x0)/(y1-y0))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            hline(int(nodes[i]), int(nodes[i+1]), yy, c)
    if outline:
        for i in range(len(pts)):
            x0, y0 = pts[i]; x1, y1 = pts[(i+1) % len(pts)]
            line(x0/SS, y0/SS, x1/SS, y1/SS, ow, outline)

def line(x0, y0, x1, y1, w, c):
    dist = math.hypot(x1-x0, y1-y0)
    steps = max(1, int(dist*SS/2))
    for i in range(steps+1):
        t = i/steps
        ellipse(x0+(x1-x0)*t, y0+(y1-y0)*t, w/2, w/2, c)

def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = 90
    prev = None
    for i in range(steps+1):
        a = math.radians(a0 + (a1-a0)*i/steps)
        p = (cx+rx*math.cos(a), cy+ry*math.sin(a))
        if prev: line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p

def star(cx, cy, r, c):
    pts = []
    for i in range(10):
        a = -math.pi/2 + i*math.pi/5
        rr = r if i % 2 == 0 else r*0.45
        pts.append((cx+rr*math.cos(a), cy+rr*math.sin(a)))
    poly(pts, c, INK, 3)

# 5x7 pixel font (only glyphs needed)
FONT = {
 'I': ["#####","..#..","..#..","..#..","..#..","..#..","#####"],
 'T': ["#####","..#..","..#..","..#..","..#..","..#..","..#.."],
 'W': ["#...#","#...#","#...#","#.#.#","#.#.#","##.##","#...#"],
 'A': [".###.","#...#","#...#","#####","#...#","#...#","#...#"],
 'S': [".####","#....","#....",".###.","....#","....#","####."],
 'N': ["#...#","##..#","#.#.#","#..##","#...#","#...#","#...#"],
 "'": ["..#..","..#..",".#...",".....",".....",".....","....."],
 'M': ["#...#","##.##","#.#.#","#.#.#","#...#","#...#","#...#"],
 'E': ["#####","#....","#....","####.","#....","#....","#####"],
 '.': [".....",".....",".....",".....",".....",".##..",".##.."],
 ' ': ["....."]*7,
}
def text(s, cx, cy, scale, c):
    tw = len(s)*(6*scale) - scale
    x = cx - tw/2; y = cy - 7*scale/2
    for ch in s:
        g = FONT[ch]
        for r in range(7):
            for col in range(5):
                if g[r][col] == '#':
                    rect(x+col*scale, y+r*scale, scale, scale, c)
        x += 6*scale

def draw():
    # ---- room ----
    for y in range(H):
        t = y/H
        c = tuple(int(WALL_T[i]+(WALL_B[i]-WALL_T[i])*t) for i in range(3))
        rect(0, y, W, 1, c)
    rect(0, 900, W, 124, FLOOR)
    for x in range(0, W, 128):
        rect(x, 900, 5, 124, FLOOR_D)
    rect(0, 892, W, 10, FLOOR_D)

    # garland swags across the top
    for gx in (170, 512, 854):
        arc(gx, -70, 190, 150, 15, 165, 16, GREEN_D)
        arc(gx, -70, 190, 150, 15, 165, 8, GREEN)
    for i, gx in enumerate(range(40, 1000, 64)):
        gy = 58 + 34*math.sin(i*1.7)
        circle(gx, gy, 11, [RED, GOLD, (90,170,240), PINK][i % 4], INK, 3)
        circle(gx-3, gy-3, 3, WHITE)

    # ---- Christmas tree (left) ----
    rect(138, 640, 34, 70, (96, 60, 34))
    for (ty, tw) in [(470, 250), (350, 205), (235, 155)]:
        poly([(155-tw/2, ty+185), (155+tw/2, ty+185), (155, ty)], GREEN, INK, 5)
    for (ox, oy, oc) in [(110,560,RED),(200,590,GOLD),(155,500,(90,170,240)),
                         (105,430,GOLD),(205,450,RED),(155,375,PINK),
                         (130,315,RED),(185,330,GOLD),(155,270,(90,170,240))]:
        circle(ox, oy, 13, oc, INK, 3); circle(ox-4, oy-4, 4, WHITE)
    star(155, 215, 30, GOLD)

    # ---- dog body (behind table): Christmas sweater ----
    ellipse(512, 800, 215, 210, RED, INK, 6)              # torso
    for sy in (690, 745, 800):                            # sweater stripes
        arc(512, sy-90, 205, 130, 25, 155, 20, GREEN)
    star(512, 735, 34, GOLD)                              # chest star
    ellipse(512, 625, 120, 42, CREAM, INK, 5)             # collar fluff

    # raised arms (behind paws, in front of torso sides)
    line(360, 700, 268, 500, 74, FUR_D)
    line(360, 700, 268, 500, 58, FUR)
    line(664, 700, 756, 500, 74, FUR_D)
    line(664, 700, 756, 500, 58, FUR)

    # ---- head ----
    ellipse(330, 420, 72, 150, EAR, INK, 6)               # ears
    ellipse(694, 420, 72, 150, EAR, INK, 6)
    ellipse(338, 445, 40, 108, FUR_D)
    ellipse(686, 445, 40, 108, FUR_D)
    ellipse(512, 405, 205, 190, FUR, INK, 7)              # skull
    ellipse(512, 300, 150, 70, (226, 172, 102))           # forehead light
    # Santa hat flopped off one ear (left), halo tilted above
    poly([(300,255),(415,215),(345,120),(285,190)], RED, INK, 6)
    ellipse(360, 238, 78, 26, WHITE, INK, 5)
    circle(300, 128, 30, WHITE, INK, 5)
    arc(548, 168, 105, 30, 0, 360, 13, GOLD)              # halo (tilt faked by offset)
    arc(548, 168, 105, 30, 0, 360, 5, (255, 226, 140))

    # muzzle + cheeks
    ellipse(512, 505, 128, 92, MUZZLE, INK, 6)
    circle(392, 492, 34, PINK); circle(632, 492, 34, PINK)
    # cranberry smears on muzzle / chin
    ellipse(452, 548, 42, 20, SAUCE)
    ellipse(578, 560, 34, 16, SAUCE)
    ellipse(512, 578, 26, 13, SAUCE)
    circle(430, 528, 10, SAUCE); circle(606, 532, 9, SAUCE)

    # eyes rolled up-and-away (fake innocence), raised brows
    for ex in (432, 592):
        ellipse(ex, 382, 46, 54, WHITE, INK, 6)
        circle(ex-20, 352, 19, INK)                       # pupil high-left
        circle(ex-26, 345, 6, WHITE)
    arc(432, 318, 52, 26, 195, 345, 11, INK)              # brows high
    arc(592, 318, 52, 26, 195, 345, 11, INK)

    # nose with a big cranberry splat + drip
    ellipse(512, 462, 52, 38, INK)
    ellipse(496, 448, 18, 10, (110, 88, 78))
    circle(548, 446, 22, SAUCE); circle(568, 428, 11, SAUCE); circle(532, 424, 9, SAUCE)
    line(552, 462, 556, 505, 13, SAUCE); circle(556, 512, 10, SAUCE)

    # puckered whistling lips, offset to one side + music notes
    ellipse(478, 540, 26, 20, (140, 62, 52), INK, 5)
    ellipse(478, 540, 10, 8, (84, 30, 30))
    for (nx, ny, ns) in [(700, 612, 0.9), (752, 566, 0.7)]:
        ellipse(nx, ny, 15*ns, 11*ns, GOLD, INK, 3)
        rect(nx+11*ns, ny-48*ns, 6*ns, 48*ns, GOLD)
        poly([(nx+11*ns, ny-48*ns), (nx+40*ns, ny-37*ns),
              (nx+40*ns, ny-20*ns), (nx+17*ns, ny-32*ns)], GOLD)

    # ---- raised paws, literally RED-pawed ----
    for (pxx, flip) in [(262, 1), (762, -1)]:
        ellipse(pxx, 438, 62, 74, FUR, INK, 7)            # paw
        for tx in (-40, -14, 14, 40):                     # toes
            circle(pxx+tx, 372, 19, FUR, INK, 5)
            ellipse(pxx+tx, 368, 10, 12, SAUCE)           # red toe beans
        ellipse(pxx, 448, 31, 36, SAUCE)                  # sauce-soaked pad
        circle(pxx-30, 420, 13, SAUCE); circle(pxx+32, 428, 11, SAUCE)
        circle(pxx+8, 486, 12, SAUCE)
        ellipse(pxx-10, 434, 11, 14, (214, 70, 80))
        line(pxx+16*flip, 478, pxx+20*flip, 518, 15, SAUCE)   # drips
        circle(pxx+21*flip, 526, 10, SAUCE)
        line(pxx-20*flip, 476, pxx-24*flip, 504, 12, SAUCE)
        circle(pxx-25*flip, 512, 8, SAUCE)

    # ---- speech bubble ----
    poly([(742,205),(700,268),(800,222)], WHITE, INK, 5)  # tail
    ellipse(822, 150, 178, 76, WHITE, INK, 6)
    text("IT WASN'T", 822, 126, 5, INK)
    text("ME.", 822, 174, 5, RED_D)

    # ---- table + ruined dinner (front) ----
    poly([(70,742),(954,742),(1000,1024),(24,1024)], CREAM, INK, 6)   # cloth
    poly([(70,742),(954,742),(968,812),(56,812)], WHITE)              # tabletop sheen
    for fx in range(140, 960, 120):                                    # cloth folds
        line(fx, 830, fx-16, 1010, 7, (226, 208, 182))
    rect(56, 806, 912, 12, RED)                                        # cloth trim

    # turkey carcass on a platter (left of dog)
    ellipse(262, 800, 168, 44, GREY, INK, 6)
    ellipse(262, 792, 148, 36, (226, 230, 234))
    ellipse(262, 766, 96, 44, (196, 128, 70), INK, 6)     # picked body
    for i in range(5):                                    # rib bones
        arc(222+i*20, 762, 15, 30, 180, 360, 8, BONE)
    line(176, 750, 128, 712, 15, BONE); circle(122, 706, 15, BONE, INK, 4); circle(140, 700, 13, BONE, INK, 4)
    line(348, 750, 396, 712, 15, BONE); circle(402, 706, 15, BONE, INK, 4); circle(384, 700, 13, BONE, INK, 4)
    ellipse(262, 738, 30, 16, SAUCE)                      # last cranberry dollop

    # tipped gravy boat + spill (right)
    ellipse(782, 836, 120, 26, (150, 96, 48))             # gravy puddle
    ellipse(740, 828, 60, 16, (172, 116, 62))
    poly([(742,748),(838,724),(858,772),(762,798)], WHITE, INK, 6)  # boat on side
    ellipse(848, 748, 26, 30, (226, 230, 234), INK, 5)
    arc(752, 762, 30, 24, 90, 300, 10, GREY)              # handle

    # tipped cranberry bowl, red spill, scattered peas & a fallen candle
    ellipse(600, 852, 92, 22, SAUCE)
    circle(540, 862, 16, SAUCE); circle(668, 866, 13, SAUCE)
    poly([(566,782),(648,782),(632,824),(582,824)], (90,170,240), INK, 6)
    ellipse(607, 782, 41, 12, SAUCE, INK, 4)
    for (gx, gy) in [(452,848),(486,872),(420,884),(700,900),(660,924),
                     (500,918),(380,838),(880,880),(910,916),(300,892)]:
        circle(gx, gy, 11, GREEN, INK, 3); circle(gx-3, gy-3, 3, (140,220,150))
    line(120, 906, 216, 884, 20, CREAM); line(120, 906, 216, 884, 20, INK)  # candle outline pass
    line(124, 904, 212, 883, 13, CREAM)
    ellipse(228, 880, 16, 10, GOLD, INK, 3)

    # red paw-prints marching across the cloth toward the dog
    for (qx, qy, qs) in [(330, 930, 1.0), (438, 962, 1.1), (552, 930, 1.2), (668, 962, 1.05)]:
        ellipse(qx, qy, 22*qs, 17*qs, SAUCE)
        for tx in (-24, -8, 8, 24):
            circle(qx+tx*qs, qy-26*qs, 8*qs, SAUCE)

    # broken plate shards
    poly([(856,948),(922,932),(906,976)], WHITE, INK, 4)
    poly([(800,972),(848,958),(838,992)], WHITE, INK, 4)

def downsample():
    out = bytearray(W*H*3)
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y*SS+dy)*IW + x*SS)*3
                for dx in range(SS):
                    i = base + dx*3
                    r += buf[i]; g += buf[i+1]; b += buf[i+2]
            o = (y*W+x)*3; n = SS*SS
            out[o], out[o+1], out[o+2] = r//n, g//n, b//n
    return bytes(out)

def write_png(path, raw):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    scan = b"".join(b"\x00" + raw[y*W*3:(y+1)*W*3] for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(scan, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    draw()
    raw = downsample()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        size = write_png(path, raw)
    except OSError:
        path = os.path.join(os.getcwd(), "entry.png")
        size = write_png(path, raw)
    print(f"wrote {path} ({size} bytes, {W}x{H})")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Labyrinth of Lanterns - deterministic 1024x1024 preview renderer.

Pure standard library: hand-written PNG encoder (zlib + struct),
procedural maze, tiny 5x7 dot-matrix font. No PIL, no embedded images.
Run:  python3 main.py [--output PATH] [--variant 0|1|2]
Variants show different levels / HUD states (used for screenshots/).
"""
import argparse, os, random, struct, zlib

W = H = 1024

# 5x7 dot-matrix glyphs, rows joined by '/'
FONT = {
 'A':".###./#...#/#...#/#####/#...#/#...#/#...#",'B':"####./#...#/#...#/####./#...#/#...#/####.",
 'C':".####/#..../#..../#..../#..../#..../.####",'D':"###../#..#./#...#/#...#/#...#/#..#./###..",
 'E':"#####/#..../#..../####./#..../#..../#####",'F':"#####/#..../#..../####./#..../#..../#....",
 'G':".####/#..../#..../#.###/#...#/#...#/.###.",'H':"#...#/#...#/#...#/#####/#...#/#...#/#...#",
 'I':"#####/..#../..#../..#../..#../..#../#####",'K':"#...#/#..#./#.#../##.../#.#../#..#./#...#",
 'L':"#..../#..../#..../#..../#..../#..../#####",'M':"#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
 'N':"#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",'O':".###./#...#/#...#/#...#/#...#/#...#/.###.",
 'P':"####./#...#/#...#/####./#..../#..../#....",'R':"####./#...#/#...#/####./#.#../#..#./#...#",
 'S':".####/#..../#..../.###./....#/....#/####.",'T':"#####/..#../..#../..#../..#../..#../..#..",
 'W':"#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",'U':"#...#/#...#/#...#/#...#/#...#/#...#/.###.",'V':"#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
 'X':"#...#/.#.#./..#../..#../..#../.#.#./#...#",'Y':"#...#/#...#/.#.#./..#../..#../..#../..#..",
 '0':".###./#..##/#.#.#/##..#/#...#/#...#/.###.",'1':"..#../.##../..#../..#../..#../..#../#####",
 '2':".###./#...#/....#/..##./.#.../#..../#####",'3':"####./....#/....#/.###./....#/....#/####.",
 '4':"...#./..##./.#.#./#..#./#####/...#./...#.",'5':"#####/#..../####./....#/....#/#...#/.###.",
 '6':".###./#..../#..../####./#...#/#...#/.###.",'7':"#####/....#/..#../..#../.#.../.#.../.#...",
 '8':".###./#...#/#...#/.###./#...#/#...#/.###.",'9':".###./#...#/#...#/.####/....#/....#/.###.",
 ':':"...../..#../..#../...../..#../..#../.....",'/':"....#/....#/..#../..#../.#.../#..../#....",
 '%':"##..#/##.#./...#./..#../.#.../#.##./#..##",'.':"...../...../...../...../...../.##../.##..",
 '-':"...../...../...../#####/...../...../.....",'+':"...../..#../..#../#####/..#../..#../.....",
 ' ':"...../...../...../...../...../...../.....",'!':"..#../..#../..#../..#../..#../...../..#..",
}

class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i+3] = bytes(c)
    def blend(self, x, y, c, a):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            for k in range(3):
                self.px[i+k] = int(self.px[i+k] * (1-a) + c[k] * a)
    def rect(self, x, y, w, h, c):
        for yy in range(max(0,y), min(self.h,y+h)):
            base = (yy * self.w) * 3
            for xx in range(max(0,x), min(self.w,x+w)):
                i = base + xx*3; self.px[i:i+3] = bytes(c)
    def rrect(self, x, y, w, h, r, c):
        for yy in range(y, y+h):
            for xx in range(x, x+w):
                dx = max(x+r-xx, 0, xx-(x+w-r-1)); dy = max(y+r-yy, 0, yy-(y+h-r-1))
                if dx*dx + dy*dy <= r*r: self.set(xx, yy, c)
    def circle(self, cx, cy, r, c, alpha=1.0):
        for yy in range(cy-r, cy+r+1):
            for xx in range(cx-r, cx+r+1):
                if (xx-cx)**2 + (yy-cy)**2 <= r*r:
                    if alpha >= 1: self.set(xx, yy, c)
                    else: self.blend(xx, yy, c, alpha)
    def line(self, x0, y0, x1, y1, thick, c):
        steps = max(abs(x1-x0), abs(y1-y0), 1)
        for s in range(steps+1):
            self.circle(int(x0+(x1-x0)*s/steps), int(y0+(y1-y0)*s/steps), thick//2, c)
    def diamond(self, cx, cy, r, c):
        for dy in range(-r, r+1):
            half = int(r * (1 - abs(dy)/r) * 0.8)
            self.rect(cx-half, cy+dy, half*2+1, 1, c)
    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[' ']).split('/')
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == '#':
                        self.rect(cx+gx*scale, y+gy*scale, scale, scale, c)
            cx += 6*scale
        return cx - x
    def text_w(self, s, scale): return len(s)*6*scale - scale
    def png(self):
        raw = b''.join(b'\x00' + bytes(self.px[y*self.w*3:(y+1)*self.w*3])
                       for y in range(self.h))
        def chunk(tag, data):
            return (struct.pack('>I', len(data)) + tag + data +
                    struct.pack('>I', zlib.crc32(tag+data) & 0xffffffff))
        return (b'\x89PNG\r\n\x1a\n' +
                chunk(b'IHDR', struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)) +
                chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

def gen_maze(n, rng):
    walls = [[[True]*4 for _ in range(n)] for _ in range(n)]
    seen = [[False]*n for _ in range(n)]; seen[0][0] = True; stack = [(0,0)]
    D = [(0,-1),(1,0),(0,1),(-1,0)]
    while stack:
        x, y = stack[-1]
        opts = [(i,x+dx,y+dy) for i,(dx,dy) in enumerate(D)
                if 0 <= x+dx < n and 0 <= y+dy < n and not seen[y+dy][x+dx]]
        if not opts: stack.pop(); continue
        i, nx, ny = rng.choice(opts)
        walls[y][x][i] = False; walls[ny][nx][(i+2) % 4] = False
        seen[ny][nx] = True; stack.append((nx, ny))
    for _ in range(n*n//14):  # loops / shortcuts
        x, y, i = rng.randrange(n), rng.randrange(n), rng.randrange(4)
        dx, dy = D[i]; nx, ny = x+dx, y+dy
        if 0 <= nx < n and 0 <= ny < n:
            walls[y][x][i] = False; walls[ny][nx][(i+2) % 4] = False
    return walls

def bfs(walls, n, sx, sy):
    D = [(0,-1),(1,0),(0,1),(-1,0)]
    dist = {(sx,sy):0}; prev = {}; q = [(sx,sy)]
    while q:
        x, y = q.pop(0)
        for i,(dx,dy) in enumerate(D):
            if walls[y][x][i]: continue
            nb = (x+dx, y+dy)
            if nb not in dist:
                dist[nb] = dist[(x,y)]+1; prev[nb] = (x,y); q.append(nb)
    return dist, prev

# variant: (level, size, seed, progress, time, steps, gems got, key held)
VARIANTS = [
    (1, 11, 20261213, 0.35, "0:48", 41, 2, False),
    (3, 15, 777001,   0.62, "1:24", 87, 4, True),
    (6, 21, 424242,   0.80, "2:37", 163, 7, True),
]

def render(variant=0):
    level, n, seed, prog, time_s, steps, gems_got, has_key = VARIANTS[variant % len(VARIANTS)]
    rng = random.Random(seed)
    walls = gen_maze(n, rng)
    start = (0, n-1)
    dist, prev = bfs(walls, n, *start)
    exit_c = max(dist, key=lambda c: dist[c] + rng.random()*4)
    path, cur = [], exit_c
    while cur != start: path.append(cur); cur = prev[cur]
    path.append(start); path.reverse()
    player = path[min(len(path)-1, int(len(path)*prog))]
    trail = path[:path.index(player)+1]
    dexit, _ = bfs(walls, n, *exit_c)
    key_c = max(((x,y) for y in range(n) for x in range(n) if (x,y) != exit_c),
                key=lambda c: min(dist[c], dexit[c]) + rng.random()*3)
    gems_total = min(4+level, 12); gems = set()
    while len(gems) < gems_total:
        g = (rng.randrange(n), rng.randrange(n))
        if g not in (start, exit_c, key_c): gems.add(g)
    gems = sorted(gems)
    dplayer, _ = bfs(walls, n, *player)
    reach = int(n * (0.55 + prog*0.9))
    explored = {c for c in dist if min(dist[c], dplayer.get(c, 999)) <= reach}
    explored_pct = round(len(explored)/(n*n)*100)

    cv = Canvas(W, H)
    for y in range(H):  # vertical gradient backdrop
        t = y/H
        cv.rect(0, y, W, 1, (int(11+14*t), int(16+12*t), int(38+16*(1-t))))
    for _ in range(90):  # deterministic stars / dust
        cv.circle(rng.randrange(W), rng.randrange(H), rng.choice([1,1,2]), (70,84,140))
    gold, teal, pink, ink, pale = (255,217,122),(126,240,201),(255,126,182),(16,22,48),(238,242,255)
    # Title + subtitle
    cv.text(48, 40, "LABYRINTH OF LANTERNS", 5, gold)
    cv.text(50, 92, "FIND THE KEY - LIGHT THE MAP - ESCAPE THE GATE", 2, (185,196,230))
    # HUD pills
    hud = [("LEVEL %d" % level, gold), ("TIME "+time_s, pale),
           ("STEPS %d" % steps, teal), ("GEMS %d/%d" % (gems_got, gems_total), pink),
           ("KEY " + ("YES" if has_key else "NO"), gold),
           ("EXPLORED %d%%" % explored_pct, teal)]
    x = 48
    for label, col in hud:
        w = cv.text_w(label, 2) + 28
        if x + w > 976: break
        cv.rrect(x, 128, w, 40, 20, (38,50,96)); cv.text(x+14, 141, label, 2, col)
        x += w + 12
    # Explored-progress bar
    cv.rrect(48, 182, 928, 12, 6, (40,52,100))
    cv.rrect(48, 182, max(12, 928*explored_pct//100), 12, 6, teal)

    def draw_board(ox, oy, size, mini=False):
        cs = size / n
        cv.rrect(ox-10, oy-10, size+20, size+20, 18, (13,21,48))
        for yy in range(n):
            for xx in range(n):
                seen = (xx,yy) in explored
                col = ((52,68,122) if (xx+yy) % 2 else (44,58,108)) if seen else (17,24,52)
                cv.rect(int(ox+xx*cs)+1, int(oy+yy*cs)+1, int(cs)-1, int(cs)-1, col)
        if not mini:
            for (tx,ty) in trail:
                cv.circle(int(ox+(tx+.5)*cs), int(oy+(ty+.5)*cs), max(2,int(cs*.07)), (46,120,105))
        for g in gems[gems_got:]:
            if g in explored:
                cv.diamond(int(ox+(g[0]+.5)*cs), int(oy+(g[1]+.5)*cs),
                           max(4,int(cs*.22)), pink)
        if not has_key and key_c in explored:  # golden key
            cx, cy = int(ox+(key_c[0]+.5)*cs), int(oy+(key_c[1]+.5)*cs); r = max(5,int(cs*.2))
            for a in range(360):
                import math
                cv.circle(int(cx-r*.5+r*.8*math.cos(math.radians(a))),
                          int(cy-r*.5+r*.8*math.sin(math.radians(a))), max(2,int(cs*.05)), gold)
            cv.line(cx, cy, cx+r, cy+r, max(3,int(cs*.1)), gold)
            cv.line(cx+r//2, cy+r//2, cx+r, cy+r//3, max(3,int(cs*.09)), gold)
        if exit_c in explored or has_key:  # glowing exit gate
            ex, ey = int(ox+exit_c[0]*cs), int(oy+exit_c[1]*cs)
            cv.rrect(ex+int(cs*.14), ey+int(cs*.06), int(cs*.72), int(cs*.88),
                     int(cs*.3), (31,174,134))
            cv.rrect(ex+int(cs*.27), ey+int(cs*.2), int(cs*.46), int(cs*.72),
                     int(cs*.2), (7,51,42))
            if cs >= 26:
                lbl = "EXIT" if has_key else "LOCK"
                cv.text(ex+int(cs/2)-cv.text_w(lbl,1)//2, ey+int(cs*.44), lbl, 1,
                        gold if has_key else (255,157,157))
        thick = max(2, int(cs*.1))
        for yy in range(n):
            for xx in range(n):
                if mini and (xx,yy) not in explored: continue
                wl = walls[yy][xx]
                x0, y0 = int(ox+xx*cs), int(oy+yy*cs); x1, y1 = int(ox+(xx+1)*cs), int(oy+(yy+1)*cs)
                if wl[0]: cv.line(x0, y0, x1, y0, thick, (143,167,255))
                if wl[3]: cv.line(x0, y0, x0, y1, thick, (143,167,255))
                if yy == n-1 and wl[2]: cv.line(x0, y1, x1, y1, thick, (143,167,255))
                if xx == n-1 and wl[1]: cv.line(x1, y0, x1, y1, thick, (143,167,255))
        px, py = int(ox+(player[0]+.5)*cs), int(oy+(player[1]+.5)*cs)
        if not mini:
            for r, a in [(int(cs*2.4),.10),(int(cs*1.7),.14),(int(cs*1.1),.18)]:
                cv.circle(px, py, r, (255,214,120), a)
        cv.circle(px, py, max(4,int(cs*.3)), gold)
        cv.circle(px-int(cs*.1), py-int(cs*.05), max(1,int(cs*.05)), (91,52,0))
        cv.circle(px+int(cs*.1), py-int(cs*.05), max(1,int(cs*.05)), (91,52,0))

    draw_board(48, 224, 664)
    # Side panel: minimap that fills in as you explore + legend
    cv.rrect(744, 214, 232, 470, 18, (24,34,72))
    cv.text(764, 234, "EXPLORER MAP", 2, pale)
    draw_board(764, 268, 192, mini=True)
    cv.text(764, 482, "MAP FILLS IN", 2, (174,186,221))
    cv.text(764, 508, "AS YOU EXPLORE", 2, (174,186,221))
    legend = [(gold,"YOU"),(teal,"EXIT GATE"),((255,184,107),"GOLDEN KEY"),(pink,"GEMS +50")]
    ly = 552
    for col, label in legend:
        cv.circle(776, ly+7, 8, col); cv.text(794, ly, label, 2, pale); ly += 34
    cv.rrect(744, 700, 232, 188, 18, (24,34,72))
    cv.text(764, 720, "CONTROLS", 2, gold)
    for i, s in enumerate(["WASD / ARROWS","CLICK CELL TO","AUTO-WALK","P PAUSE R AGAIN"]):
        cv.text(764, 756+i*32, s, 2, (199,210,242))
    msg = "KEY IN HAND - GATE MARKED ON MAP!" if has_key else "FIND THE GOLDEN KEY FIRST!"
    cv.text(48, 922, msg, 3, gold)
    cv.text(48, 968, "SINGLE FILE - OFFLINE - NO NETWORK - OPEN INDEX.HTML", 2, (143,160,200))
    return cv.png()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', default='/output/entry.png')
    ap.add_argument('--variant', type=int, default=0, choices=(0, 1, 2),
                    help='preview level/HUD state (0, 1 or 2)')
    args = ap.parse_args()
    data = render(args.variant)
    # Self-check the preview before writing: valid PNG, exactly 1024x1024.
    if data[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', data[16:24]) != (W, H):
        raise SystemExit('preview validation failed: not a 1024x1024 PNG')
    parent = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(parent, exist_ok=True)
    with open(args.output, 'wb') as f:
        f.write(data)
    os.chmod(args.output, 0o644)
    print("wrote %s (%d bytes)" % (args.output, len(data)))

if __name__ == '__main__':
    main()

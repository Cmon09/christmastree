import sys
import time
import random
import shutil

GREEN = "\x1b[32m"
WHITE = "\x1b[97m"
RED = "\x1b[31m"
YELLOW = "\x1b[33m"
DARK_BROWN = "\x1b[38;5;52m"
RESET = "\x1b[0m"

HIDE_CURSOR = "\x1b[?25l"
SHOW_CURSOR = "\x1b[?25h"
CLEAR = "\x1b[2J"
HOME = "\x1b[H"

ASCII_ART = [
" ##   ##  #######  ######   ######   ##  ##              ####   ##   ##  ######    ####     #####   ######   ##   ##    ##      #####  ",
" ### ###   ##   #   ##  ##   ##  ##  ##  ##             ##  ##  ##   ##   ##  ##    ##     ##   ##  # ## #   ### ###   ####    ##   ## ",
" #######   ## #     ##  ##   ##  ##  ##  ##            ##       ##   ##   ##  ##    ##     ##         ##     #######  ##  ##   ##      ",
" #######   ####     #####    #####    ####             ##       #######   #####     ##      #####     ##     #######  ##  ##    #####  ",
" ## # ##   ## #     ## ##    ## ##     ##              ##       ##   ##   ## ##     ##          ##    ##     ## # ##  ######        ## ",
" ##   ##   ##   #   ##  ##   ##  ##    ##               ##  ##  ##   ##   ##  ##    ##     ##   ##    ##     ##   ##  ##  ##   ##   ## ",
" ##   ##  #######  #### ##  #### ##   ####               ####   ##   ##  #### ##   ####     #####    ####    ##   ##  ##  ##    ##### "
]

def build_tree_tokens(height=22, seed=12, density=0.65, red_ratio=0.35):
    """
    트리를 '토큰(문자열)' 2D 배열로 만든다. (각 칸은 " " 또는 ANSI색 포함 문자 1개)
    """
    rng = random.Random(seed)
    width = 2 * height + 1
    center = width // 2

    trunk_h = max(3, height // 5)
    total_h = 1 + height + trunk_h

    grid = [[" " for _ in range(width)] for _ in range(total_h)]

    def deco():
        if rng.random() < 0.65:
            return GREEN + "^" + RESET
        color = RED if rng.random() < red_ratio else WHITE
        ch = "+" if rng.random() < 0.55 else "o"
        return color + ch + RESET

    grid[0][center] = YELLOW + "★" + RESET

    for i in range(1, height + 1):
        left, right = center - i, center + i
        for x in range(left, right + 1):
            if rng.random() < density:
                grid[i][x] = deco()

    trunk_w = max(3, height // 6)
    tl = center - trunk_w // 2
    tr = center + trunk_w // 2
    start = 1 + height
    for y in range(start, start + trunk_h):
        for x in range(tl, tr + 1):
            grid[y][x] = DARK_BROWN + "|" + RESET

    return grid, width, total_h

def animate():
    cols, rows = shutil.get_terminal_size((80, 24))

    height = min(22, max(10, rows - 6))
    tree_grid, tree_w, tree_h = build_tree_tokens(
        height=height, seed=12, density=0.65, red_ratio=0.35
    )

    pos_x = max(0, (cols - tree_w) // 2)
    pos_y = max(0, (rows - tree_h) // 2)

    rng = random.Random(1234)
    snow = []

    spawn_per_frame = max(1, cols // 25)
    frame_delay = 0.08

    sys.stdout.write(CLEAR + HIDE_CURSOR)
    sys.stdout.flush()

    try:
        while True:
            for _ in range(spawn_per_frame):
                x = rng.randrange(0, cols)
                ch = "*" if rng.random() < 0.5 else "+"
                snow.append([x, 0, ch])

            for s in snow:
                s[1] += 1
            snow = [s for s in snow if s[1] < rows]

            frame = [[" " for _ in range(cols)] for _ in range(rows)]

            for ay, line in enumerate(ASCII_ART):
                if ay >= rows:
                    break
                for ax, ch in enumerate(line):
                    if ax >= cols:
                        break
                    if ch != " ":
                        frame[ay][ax] = ch

            for ty in range(tree_h):
                y = pos_y + ty
                if 0 <= y < rows:
                    row = tree_grid[ty]
                    for tx in range(tree_w):
                        x = pos_x + tx
                        if 0 <= x < cols:
                            tok = row[tx]
                            if tok != " ":
                                frame[y][x] = tok

            for x, y, ch in snow:
                if 0 <= x < cols and 0 <= y < rows:
                    frame[y][x] = WHITE + ch + RESET

            lines = ["".join(frame[y]) for y in range(rows)]
            sys.stdout.write(HOME + "\n".join(lines))
            sys.stdout.flush()

            time.sleep(frame_delay)

    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(SHOW_CURSOR + RESET + "\n")
        sys.stdout.flush()

if __name__ == "__main__":
    animate()

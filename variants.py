from typing import List, Tuple, Dict
from config import *

# VARIANT 1 — Classic Langton's Ant
# ════════════════════════════════════════════════════════════════════
class ClassicAnt:
    name = "1 · Classic Langton's Ant"
    info = "White→turn right, Black→turn left"

    def __init__(self):
        self.grid: Dict[Tuple[int,int], int] = {}   # 0=white(off) 1=black(on)
        self.x, self.y = COLS//2, ROWS//2
        self.d = 0   # direction index

    def step(self):
        cell = self.grid.get((self.x, self.y), 0)
        if cell == 0:
            self.d = (self.d + 1) % 4   # turn right
            self.grid[(self.x, self.y)] = 1
        else:
            self.d = (self.d - 1) % 4   # turn left
            self.grid.pop((self.x, self.y))
        dx, dy = DIRS[self.d]
        self.x = (self.x + dx) % COLS
        self.y = (self.y + dy) % ROWS

    def cell_color(self, v):
        return (44, 44, 42) if v == 1 else None

    def ant_color(self):
        return [(186, 117, 23)]


# ════════════════════════════════════════════════════════════════════
# VARIANT 2 — Multi-color Langton's Ant
# Rule string: each character is R(ight) or L(eft) for that color index
# Famous rule strings: "RL" = classic, "RLLR", "LLRR", "RRLLLRLLLRRR"
# ════════════════════════════════════════════════════════════════════
MULTICOLOR_RULES = [
    ("RLLR",  [(255,255,255),(180,80,200),(80,180,200),(44,44,42)]),
    ("LLRR",  [(255,255,255),(200,80,80),(80,200,80),(44,44,42)]),
    ("RRLLLRLLLRRR", [
        (255,255,255),(186,117,23),(200,80,80),(80,180,200),
        (140,80,200),(80,200,140),(200,140,80),(80,80,200),
        (200,80,140),(140,200,80),(80,140,200),(44,44,42)
    ]),
]

class MultiColorAnt:
    name = "2 · Multi-color Ant"
    info = "Each color has its own turn (R/L); cycles through N colors"

    def __init__(self, rule_idx=2):
        rule_str, palette = MULTICOLOR_RULES[rule_idx]
        self.rule = rule_str          # e.g. "RLLR"
        self.n = len(rule_str)
        self.palette = palette
        self.grid: Dict[Tuple[int,int], int] = {}
        self.x, self.y = COLS//2, ROWS//2
        self.d = 0

    def step(self):
        c = self.grid.get((self.x, self.y), 0)
        turn = self.rule[c]
        self.d = (self.d + (1 if turn == 'R' else -1)) % 4
        self.grid[(self.x, self.y)] = (c + 1) % self.n
        dx, dy = DIRS[self.d]
        self.x = (self.x + dx) % COLS
        self.y = (self.y + dy) % ROWS

    def cell_color(self, v):
        c = self.palette[v % len(self.palette)]
        return c if v != 0 else None

    def ant_color(self):
        return [(60, 200, 255)]


# ════════════════════════════════════════════════════════════════════
# VARIANT 3 — Multiple Ants on same grid
# ════════════════════════════════════════════════════════════════════
ANT_COLORS = [
    (186,117,23),(200,80,80),(80,200,80),(80,80,200),
    (200,80,200),(80,200,200)
]

class MultipleAnts:
    name = "3 · Multiple Ants"
    info = "Several classic ants share the same grid — interactions create unique patterns"

    def __init__(self, n_ants=4):
        self.grid: Dict[Tuple[int,int], int] = {}
        # spread ants around center
        offsets = [(-20,-20),(20,-20),(-20,20),(20,20),(0,-30),(0,30)]
        self.ants = [
            [COLS//2 + offsets[i][0], ROWS//2 + offsets[i][1], i % 4]
            for i in range(min(n_ants, len(offsets)))
        ]

    def step(self):
        for ant in self.ants:
            x, y, d = ant
            cell = self.grid.get((x, y), 0)
            if cell == 0:
                d = (d + 1) % 4
                self.grid[(x, y)] = 1
            else:
                d = (d - 1) % 4
                self.grid.pop((x, y))
            dx, dy = DIRS[d]
            ant[0] = (x + dx) % COLS
            ant[1] = (y + dy) % ROWS
            ant[2] = d

    def cell_color(self, v):
        return (44, 44, 42) if v == 1 else None

    def ant_color(self):
        return [ANT_COLORS[i % len(ANT_COLORS)] for i in range(len(self.ants))]


# ════════════════════════════════════════════════════════════════════
# VARIANT 4 — Turmite
# The ant has an internal state. Rule: (cell_color, ant_state) →
#   (new_cell_color, turn, new_ant_state)
# turn: 0=no turn, 1=right, 2=U-turn, 3=left  (mod 4)
#
# Famous turmite — "Fibonacci spiral":
#   state 0: white → (black, R, 1); black → (white, N, 1)
#   state 1: white → (white, L, 0); black → (black, R, 0)
# ════════════════════════════════════════════════════════════════════

TURMITE_RULES = {
    # (color, state): (new_color, turn, new_state)
    # turn: 1=R, 3=L, 0=N, 2=U
    "Fibonacci spiral": {
        (0, 0): (1, 1, 1),
        (1, 0): (0, 0, 1),
        (0, 1): (0, 3, 0),
        (1, 1): (1, 1, 0),
    },
    "Spiral triangle": {
        (0, 0): (1, 1, 1),
        (1, 0): (1, 0, 1),
        (0, 1): (0, 3, 0),
        (1, 1): (0, 3, 0),
    },
}

TURMITE_COLORS = [(255,255,255),(44,44,42)]

class Turmite:
    name = "4 · Turmite"
    info = "Ant has internal state; rule depends on (cell_color, ant_state)"

    def __init__(self, rule_name="Fibonacci spiral"):
        self.rule = TURMITE_RULES[rule_name]
        self.grid: Dict[Tuple[int,int], int] = {}
        self.x, self.y = COLS//2, ROWS//2
        self.d = 0
        self.state = 0

    def step(self):
        c = self.grid.get((self.x, self.y), 0)
        new_c, turn, new_state = self.rule.get((c, self.state), (c, 0, self.state))
        self.grid[(self.x, self.y)] = new_c
        if new_c == 0:
            self.grid.pop((self.x, self.y), None)
        self.d = (self.d + turn) % 4
        self.state = new_state
        dx, dy = DIRS[self.d]
        self.x = (self.x + dx) % COLS
        self.y = (self.y + dy) % ROWS

    def cell_color(self, v):
        return (44, 44, 42) if v == 1 else None

    def ant_color(self):
        return [(186, 117, 23)]


# ════════════════════════════════════════════════════════════════════
# VARIANT 5 — Relative-turn multi-color ant
# Rule chars: N(one) L(eft) R(ight) U(turn)
# Each color maps to a relative turn. Produces very different patterns.
# ════════════════════════════════════════════════════════════════════
REL_RULES = [
    ("LRRRULLRU", [
        (255,255,255),(220,80,80),(80,180,220),(44,44,42),
        (200,140,60),(80,200,140),(180,80,200),(220,180,60),(60,60,200)
    ]),
    ("NRRLUULR", [
        (255,255,255),(186,117,23),(80,200,80),(200,80,80),
        (80,80,200),(200,80,200),(80,200,200),(44,44,42)
    ]),
]

TURN_MAP = {'N': 0, 'R': 1, 'U': 2, 'L': 3}

class RelativeTurnAnt:
    name = "5 · Relative-turn Multi-color"
    info = "Turn rule: N=none L=left R=right U=U-turn; more exotic patterns"

    def __init__(self, rule_idx=0):
        rule_str, palette = REL_RULES[rule_idx]
        self.rule = rule_str
        self.n = len(rule_str)
        self.palette = palette
        self.grid: Dict[Tuple[int,int], int] = {}
        self.x, self.y = COLS//2, ROWS//2
        self.d = 0

    def step(self):
        c = self.grid.get((self.x, self.y), 0)
        turn = TURN_MAP[self.rule[c]]
        self.d = (self.d + turn) % 4
        nc = (c + 1) % self.n
        if nc == 0:
            self.grid.pop((self.x, self.y), None)
        else:
            self.grid[(self.x, self.y)] = nc
        dx, dy = DIRS[self.d]
        self.x = (self.x + dx) % COLS
        self.y = (self.y + dy) % ROWS

    def cell_color(self, v):
        c = self.palette[v % len(self.palette)]
        return c if v != 0 else None

    def ant_color(self):
        return [(255, 100, 100)]


# ════════════════════════════════════════════════════════════════════

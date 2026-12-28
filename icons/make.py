"""Draws the project tiles in the banner's style: one dot grid, only the dot size changes.

New project: add an 11x11 drawing (# full dot, + half dot, . empty), then run `python icons/make.py`.
"""
from collections import defaultdict
from pathlib import Path

ICONS = {
    "tapedeck": """
        ...#####...
        .##.....##.
        .#.......#.
        #.........#
        #...###...#
        #...###...#
        #...###...#
        #.........#
        .#.......#.
        .##.....##.
        ...#####...""",
    "tapedeck-extensions": """
        ####...####
        ####...####
        ####...####
        ####...####
        ...........
        ...........
        ........#..
        ####....#..
        ####..#####
        ####....#..
        ####....#..""",
    "osu-tablet-optimizer": """
        ...........
        ###########
        #.........#
        #.+++++++.#
        #.++###++.#
        #.++###++.#
        #.++###++.#
        #.+++++++.#
        #.........#
        ###########
        ...........""",
    "cartlift": """
        .....#.....
        ....###....
        ...#####...
        ..#######..
        ....###....
        ....###....
        #...###...#
        #.........#
        #.........#
        ###########
        ###########""",
    "rusty-lyrics": """
        ...########
        ...########
        ...##......
        ...##.+++++
        ...##.+++++
        ...##......
        ...##......
        .####......
        #####......
        #####......
        .###.......""",
    "mod-manager": """
        ...........
        ...........
        ..#######..
        .#.....###.
        #.....#####
        #.....#####
        #.....#####
        .#.....###.
        ..#######..
        ...........
        ...........""",
    "cheat-menu": """
        ...........
        ...........
        .###...###.
        ##.##.##.##
        #...###...#
        #....#....#
        #...###...#
        ##.##.##.##
        .###...###.
        ...........
        ...........""",
    "mod-library": """
        ###########
        ###########
        #.........#
        #.####.++.#
        #.........#
        #.####.++.#
        #.........#
        #.####.++.#
        #.........#
        ###########
        ...........""",
    "mcp-server": """
        ..#........
        ..##.......
        ..###......
        ..####.....
        ..#####....
        ..######...
        ..#######..
        ..#####....
        ..##.##....
        ..#...##...
        ......##...""",
    "soundboard-combos": """
        ...##......
        ...##....##
        ...##....##
        ##.##.##.##
        ##.##.##.##
        ##.##.##.##
        ##.##.##.##
        ##.##.##.##
        ...##....##
        ...##....##
        ...##......""",
    "spotify-activity-toggle": """
        ...........
        ..#######..
        ##.......##
        ...........
        ...#####...
        .##.....##.
        ...........
        ....###....
        ..##...##..
        ...........
        ...........""",
}

SIZE, CELL, PAD = 11, 8, 2
WIDTH = (SIZE + 2 * PAD) * CELL


def tile(name, art):
    rows = art.split()
    assert len(rows) == SIZE and all(len(r) == SIZE and set(r) <= set("#+.") for r in rows), name
    dots = [(x, y, c) for y, r in enumerate(rows) for x, c in enumerate(r) if c != "."]
    lit = {(x, y): c for x, y, c in dots}
    paths = defaultdict(str)
    for y in range(-PAD, SIZE + PAD):
        for x in range(-PAD, SIZE + PAD):
            if (x, y) in lit:
                size = 7 if lit[x, y] == "#" else 4
            else:  # fade out around the drawing, like the edges of the banner's wave
                near = min(max(abs(x - a), abs(y - b)) for a, b, _ in dots)
                size = {1: 2, 2: 1.5}.get(near, 1)
            paths[size] += f"M{(x + PAD) * CELL + CELL // 2} {(y + PAD) * CELL + CELL // 2}h0"
    body = "\n".join(f'    <path stroke-width="{s}" d="{d}"/>' for s, d in sorted(paths.items()))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {WIDTH}">
  <style>
    svg {{ --page: #f3f5f7; --accent: #e39a00 }}
    @media (prefers-color-scheme: dark) {{
      svg {{ --page: #161c25; --accent: #f5b12e }}
    }}
  </style>
  <rect width="{WIDTH}" height="{WIDTH}" rx="16" fill="var(--page)"/>
  <g stroke="var(--accent)" stroke-linecap="round">
{body}
  </g>
</svg>
"""


for name, art in ICONS.items():
    Path(__file__).with_name(f"{name}.svg").write_text(tile(name, art), encoding="utf-8", newline="\n")

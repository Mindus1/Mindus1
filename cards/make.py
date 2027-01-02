"""Draws the banner and the project cards: one dot grid, only the dot size changes, and each project has its color.

The banner has a letter for every color. Each one flips into the drawings of the projects that share its color.

The words on a card come from its alt text in README.md, written as "Name: description".

New project: add its card to README.md and a drawing below, then run `python cards/make.py`.
A drawing is (color, seconds per step, order of the steps, frames side by side).
Frame 0 is the resting picture. # is a full dot, + a medium one, - a small one and . is empty.
"""
import re
import textwrap
from collections import defaultdict
from pathlib import Path

ICONS = {
    "tapedeck": ("#7c3aed", .16, "1230" * 4, """
        ...#####... ...#####... ...#####... ...#####...
        .##.....##. .##.....##. .##.....##. .##.....##.
        .#..+#+..#. .#....+..#. .#.......#. .#..+....#.
        #.........# #......#..# #.........# #..#......#
        #...###...# #...###.+.# #.+.###.+.# #.+.###...#
        #...###...# #...###...# #.#.###.#.# #...###...#
        #...###...# #.+.###...# #.+.###.+.# #...###.+.#
        #.........# #..#......# #.........# #......#..#
        .#..+#+..#. .#..+....#. .#.......#. .#....+..#.
        .##.....##. .##.....##. .##.....##. .##.....##.
        ...#####... ...#####... ...#####... ...#####..."""),
    "tapedeck-extensions": ("#7c3aed", .4, "122220", """
        ####...#### ####...#### ####...####
        ####...#### ####...#### ####...####
        ####...#### ####...#### ####...####
        ####...#### ####...#### ####...####
        ........... ........... ...........
        ........... ........... ...........
        ........#.. ........... ...........
        ####....#.. ####...++++ ####...####
        ####..##### ####...++++ ####...####
        ####....#.. ####...++++ ####...####
        ####....#.. ####...++++ ####...####"""),
    "osu-tablet-optimizer": ("#ff66ab", .45, "1230", """
        ........... ........... ........... ...........
        ########### ########### ########### ###########
        #.........# #.........# #.........# #+++++++++#
        #.+++++++.# #..+......# #...###+..# #+..###+.+#
        #.++###++.# #....#.+..# #...##.+..# #+..###+.+#
        #.++###++.# #...#.....# #..+###+..# #+.+###+.+#
        #.++###++.# #......+..# #...###...# #+..###..+#
        #.+++++++.# #....+....# #....+....# #+++++++++#
        #.........# #.........# #.........# #.........#
        ########### ########### ########### ###########
        ........... ........... ........... ..........."""),
    "cartlift": ("#2857c9", .28, "12340", """
        .....#..... ...#####... ....###.... ........... ...........
        ....###.... ..#######.. ........... ........... ...........
        ...#####... ....###.... ........... ........... ...........
        ..#######.. ....###.... ........... ........... .....#.....
        ....###.... ........... ........... ........... ....###....
        ....###.... ........... ........... .....#..... ...#####...
        #...###...# #.........# #.........# #...###...# #.#######.#
        #.........# #.........# #.........# #..#####..# #...###...#
        #.........# #.........# #.........# #.#######.# #...###...#
        ########### ########### ########### ########### ###########
        ########### ########### ########### ########### ###########"""),
    "rusty-lyrics": ("#b7410e", .35, "123450", """
        ...######## ...######## ...######## ...######## ...######## ...########
        ...######## ...######## ...######## ...######## ...######## ...########
        ...##...... ...##...... ...##...... ...##...... ...##...... ...##......
        ...##.###++ ...##.##### ...##.++++. ...##.##++. ...##.####. ...##.+++++
        ...##...... ...##...... ...##...... ...##...... ...##...... ...##......
        ...##.++++. ...##.++++. ...##.+++++ ...##.+++++ ...##.+++++ ...##.++++.
        ...##...... ...##...... ...##...... ...##...... ...##...... ...##......
        .####...... .####...... .####...... .####...... .####...... .####......
        #####...... #####...... #####...... #####...... #####...... #####......
        #####...... #####...... #####...... #####...... #####...... #####......
        .###....... .###....... .###....... .###....... .###....... .###......."""),
    "furemu": ("#0f7c8f", .5, "1230", """
        ...+++++... ........... ...+++++... ...+++++...
        ........... ...+++++... ........... ...........
        ..#######.. ........... ..#######.. ..#######..
        ........... ..#######.. ........... ...........
        ########### ########### ########### ###########
        #.........# #.........# #.........# #.........#
        #.#######.# #.........# #.###.....# #.#######.#
        #.........# #.........# #.........# #.........#
        #.####....# #.........# #.........# #.#.......#
        #.........# #.........# #.........# #.........#
        ########### ########### ########### ###########"""),
    "mod-manager": ("#f5b12e", .35, "11110", """
        ........... ...........
        ........... ...........
        ..#######.. ..+++++++..
        .#.....###. .###.....+.
        #.....##### #####.....+
        #.....##### #####.....+
        #.....##### #####.....+
        .#.....###. .###.....+.
        ..#######.. ..+++++++..
        ........... ...........
        ........... ..........."""),
    "cheat-menu": ("#f5b12e", .16, "1234561234560", """
        ........... ........... ........... ........... ........... ........... ...........
        ........... ........... ........... ........... ........... ........... ...........
        .###...###. .###...+++. .###...###. .###...###. .+++...###. .###...###. .###...###.
        ##.##.##.## ##.##.++.++ ##.##.##.++ ##.##.##.## ++.++.##.## ++.##.##.## ##.##.##.##
        #...###...# #...###...# #...###...+ #...###...# #...###...# +...###...# #...###...#
        #....#....# #....#....# #....#....+ #....#....# #....#....# +....#....# #....#....#
        #...###...# #...###...# #...###...+ #...###...# #...###...# +...###...# #...###...#
        ##.##.##.## ##.##.##.## ##.##.##.++ ##.##.++.++ ##.##.##.## ++.##.##.## ++.++.##.##
        .###...###. .###...###. .###...###. .###...+++. .###...###. .###...###. .+++...###.
        ........... ........... ........... ........... ........... ........... ...........
        ........... ........... ........... ........... ........... ........... ..........."""),
    "mod-library": ("#f5b12e", .4, "12330", """
        ########### ########### ########### ###########
        ########### ########### ########### ###########
        #.........# #.........# #.........# #.........#
        #.####.++.# #.####.##.# #.####.##.# #.####.##.#
        #.........# #.........# #.........# #.........#
        #.####.++.# #.####.++.# #.####.##.# #.####.##.#
        #.........# #.........# #.........# #.........#
        #.####.++.# #.####.++.# #.####.++.# #.####.##.#
        #.........# #.........# #.........# #.........#
        ########### ########### ########### ###########
        ........... ........... ........... ..........."""),
    "mcp-server": ("#f5b12e", .24, "1120200", """
        ..#........ ........... +.#.+......
        ..##....... ...#....... ..##.......
        ..###...... ...##...... +.###......
        ..####..... ...###..... ..####.....
        ..#####.... ...####.... ..#####....
        ..######... ...#####... ..######...
        ..#######.. ...######.. ..#######..
        ..#####.... ...#######. ..#####....
        ..##.##.... ...#####... ..##.##....
        ..#...##... ...##.##... ..#...##...
        ......##... ...#...##.. ......##..."""),
    "soundboard-combos": ("#5865f2", .22, "123132120", """
        ...##...... ......##... .........## ...........
        ...##....## ##....##... .........## ...##......
        ...##....## ##....##... ...##.##.## ##.##......
        ##.##.##.## ##.##.##... ...##.##.## ##.##....##
        ##.##.##.## ##.##.##.## ##.##.##.## ##.##.##.##
        ##.##.##.## ##.##.##.## ##.##.##.## ##.##.##.##
        ##.##.##.## ##.##.##.## ##.##.##.## ##.##.##.##
        ##.##.##.## ##.##.##... ...##.##.## ##.##....##
        ...##....## ##....##... ...##.##.## ##.##......
        ...##....## ##....##... .........## ...##......
        ...##...... ......##... .........## ..........."""),
    "spotify-activity-toggle": ("#1ed760", .32, "1111230", """
        ........... ........... ........... ...........
        ..#######.. ..-------.. ..-------.. ..-------..
        ##.......## --.......-- --.......-- --.......--
        ........... ........... ........... ...........
        ...#####... ...-----... ...-----... ...#####...
        .##.....##. .--.....--. .--.....--. .##.....##.
        ........... ........... ........... ...........
        ....###.... ....---.... ....###.... ....###....
        ..##...##.. ..--...--.. ..##...##.. ..##...##..
        ........... ........... ........... ...........
        ........... ........... ........... ..........."""),
}

NAME = "Tovaorin"
LETTERS = {
    "T": """
        ########### ########### ########### ....###.... ....###.... ....###.... ....###.... ....###.... ....###....
        ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###.... ....###....""",
    "O": """
        ..#######.. .#########. ########### ####...#### ###.....### ###.....### ###.....### ###.....### ###.....###
        ###.....### ###.....### ###.....### ###.....### ####...#### ########### .#########. ..#######..""",
    "V": """
        ###.....### ###.....### ###.....### ###.....### ###.....### ###.....### ###.....### ####...#### .###...###.
        .###...###. .###...###. .####.####. ..###.###.. ..###.###.. ..#######.. ...#####... ....###....""",
    "A": """
        ....###.... ...#####... ..#######.. ..###.###.. ..###.###.. .####.####. .###...###. .###...###. .###...###.
        ####...#### ###.....### ########### ########### ########### ###.....### ###.....### ###.....###""",
    "R": """
        #########.. ##########. ########### ###....#### ###.....### ###.....### ###.....### ###....#### ###########
        ##########. #########.. ###.####... ###..####.. ###..####.. ###...####. ###...####. ###....####""",
    "I": """
        .#########. .#########. .#########. ....###.... ....###.... ....###.... ....###.... ....###.... ....###....
        ....###.... ....###.... ....###.... ....###.... ....###.... .#########. .#########. .#########.""",
    "N": """
        ###.....### ####....### ####....### #####...### #####...### ######..### ######..### ###.###.### ###.###.###
        ###.###.### ###..###### ###..###### ###...##### ###...##### ###....#### ###....#### ###.....###""",
}

ROOT = Path(__file__).parent.parent
LEVELS = {"#": .85, "+": .5, "-": .3, ".": .14}  # dot size as a share of the grid step


def contrast(a, b):
    def light(color):
        parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        return sum(k * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for k, c in zip((.2126, .7152, .0722), parts))
    low, high = sorted((light(a), light(b)))
    return (high + .05) / (low + .05)


def ink(color):
    best = max("#ffffff", "#171c24", key=lambda i: contrast(i, color))
    assert contrast(best, color) >= 4.5, f"{color}: no text is readable on it"
    return best


def frames(name):
    out = [list(f) for f in zip(*(line.split() for line in ICONS[name][3].split("\n") if line.strip()))]
    shape = {len(row) for f in out for row in f}
    assert len(shape) == 1 and all(len(f) == 11 for f in out), f"{name}: uneven drawing"
    assert set("".join(map("".join, out))) <= set(LEVELS), f"{name}: unknown dot"
    return out


def svg(width, height, css, body, attrs=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"{attrs}>
  <style>
    path {{ fill: none; stroke-linecap: round }}
{textwrap.indent(textwrap.dedent(css).strip(), "    ")}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important }} }}
  </style>
{body}
</svg>
"""


def dots(groups, step, attrs=""):
    """groups: {css: [(column, row)]}. Dots that behave the same share one path."""
    lines = "\n".join(
        f'    <path style="{css}" d="{"".join(f"M{x * step + step // 2} {y * step + step // 2}h0" for x, y in at)}"/>'
        for css, at in sorted(groups.items()))
    return f"  <g {attrs}>\n{lines}\n  </g>"


def card(name, title, text, turn, turns):
    step, cols, rows, gap = 12, 35, 13, 5  # the gap below matches the space that GitHub leaves between two cards
    color, beat, play, _ = ICONS[name]
    pics = frames(name)
    width, height, left, top = cols * step, rows * step, cols - 12, 1

    still, moving = defaultdict(list), defaultdict(list)
    for y in range(-1, 12):
        for x in range(-1, 12):
            sizes = [f"{step * LEVELS[f[y][x] if 0 <= x < 11 and 0 <= y < 11 else '.']:g}" for f in pics]
            if len(set(sizes)) > 1:
                moving[";".join(f"--{i}:{s}" for i, s in enumerate(sizes))].append((x + left, y + top))
            else:
                still[f"stroke-width:{sizes[0]}"].append((x + left, y + top))

    # the cards take turns, so the movement runs down the page
    cycle, ease, before = turns * .9, min(.3, beat * .8), 0
    stops = ["0%{stroke-width:var(--0)}"]
    for i, now in enumerate(int(c) for c in play):
        stops.append(f"{i * beat / cycle:.2%}{{stroke-width:var(--{before})}}")
        stops.append(f"{(i * beat + ease) / cycle:.2%}{{stroke-width:var(--{now})}}")
        before = now
    assert before == 0 and len(play) * beat < cycle, f"{name}: has to end on frame 0 within {cycle}s"
    stops.append("to{stroke-width:var(--0)}")

    wraps = [textwrap.wrap(text, width) for width in range(20, 35)]
    lines = next(w for w in wraps if len(w) == len(wraps[-1]))  # the narrowest, so that no word is left alone
    assert len(lines) <= 4, f"{name}: description is too long"
    body = "\n".join([
        f'  <clipPath id="edge"><rect width="{width}" height="{height}" rx="12"/></clipPath>',
        f'  <g clip-path="url(#edge)"><rect width="{width}" height="{height}" fill="{color}"/>'
        f'<rect x="{width - height}" width="{height}" height="{height}" opacity=".16"/></g>',
        dots(still, step, f'stroke="{ink(color)}"'), dots(moving, step, f'class="play" stroke="{ink(color)}"'),
        f'  <text x="24" y="42" class="name">{title}</text>',
        *(f'  <text x="24" y="{69 + 20 * i}">{line}</text>' for i, line in enumerate(lines))])
    return svg(width, height + gap, f"""
        text {{ font: 14px -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; fill: {ink(color)} }}
        .name {{ font-size: 22px; font-weight: 700; letter-spacing: -.01em }}
        .play path {{ stroke-width: var(--0); animation: play {cycle:g}s {1.5 + turn * .9:g}s ease-in-out infinite }}
        @keyframes play {{ {"".join(stops[1:])} }}""", body)


def banner(names):
    """A wave crosses the name and turns each letter into a project, the next one brings the letter back."""
    step, cols, rows = 12, 13, 23
    first, read, look, cross = 3, 5, 3.5, 1.6  # seconds until the first wave, to read the name, to look at the drawings, for a wave to cross
    tiles = defaultdict(list)
    for name in names:
        tiles[ICONS[name][0]].append(frames(name)[0])
    assert len(tiles) == len(NAME), f"{NAME} has {len(NAME)} letters, so the projects have to share {len(NAME)} colors, not {len(tiles)}"
    width, height, rounds = len(NAME) * cols * step, rows * step, max(map(len, tiles.values()))

    body = [f'  <clipPath id="edge"><rect width="{width}" height="{height}" rx="18"/></clipPath>', '  <g clip-path="url(#edge)">']
    for i, (letter, (color, pics)) in enumerate(zip(NAME.upper(), tiles.items())):
        shapes = [LETTERS[letter].split()] + [pics[r % len(pics)] for r in range(rounds)]
        flip = defaultdict(list)
        for y in range(rows):
            for x in range(cols):
                sizes = []
                for shape in shapes:
                    row, column = y - (rows - len(shape)) // 2, x - 1
                    sizes.append(step * LEVELS[shape[row][column] if 0 <= row < len(shape) and 0 <= column < 11 else "."])
                delay = first + cross * (i * cols + x) / (len(NAME) * cols)
                flip[";".join(f"--{n}:{s:g}" for n, s in enumerate(sizes)) + f";animation-delay:{delay:.2f}s"].append((i * cols + x, y))
        body += [f'  <rect x="{i * cols * step}" width="{cols * step}" height="{height}" fill="{color}"/>',
                 dots(flip, step, f'stroke="{ink(color)}"')]

    cycle, stops = rounds * (read + look), ""
    for r in range(rounds):
        for start, old, new in ((r * (read + look), 0, r + 1), (r * (read + look) + look, r + 1, 0)):
            stops += (f"{start / cycle:.2%}{{stroke-width:var(--{old});animation-timing-function:ease-in}}"
                      f"{(start + .25) / cycle:.2%}{{stroke-width:0;animation-timing-function:cubic-bezier(.3,1.6,.5,1)}}"
                      f"{(start + .7) / cycle:.2%}{{stroke-width:var(--{new})}}")
    return svg(width, height, f"""
        path {{ stroke-width: var(--0); animation: flip {cycle:g}s infinite }}
        @keyframes flip {{ {stops}to{{stroke-width:var(--0)}} }}""", "\n".join(body + ["  </g>"]), f' role="img" aria-label="{NAME}"')


readme = (ROOT / "README.md").read_text(encoding="utf-8")
cards = re.findall(r'cards/([\w-]+)\.svg" alt="(.+?): (.+?)"', readme)
names = [name for name, _, _ in cards]
assert set(ICONS) == set(names), "README.md and ICONS list different projects"
for turn, (name, title, text) in enumerate(cards):
    (ROOT / f"cards/{name}.svg").write_text(card(name, title, text, turn, len(cards)), encoding="utf-8", newline="\n")
(ROOT / "banner.svg").write_text(banner(names), encoding="utf-8", newline="\n")

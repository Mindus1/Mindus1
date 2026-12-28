"""Draws the banner and the project cards: one dot grid, only the dot size changes.

The words on a card come from its alt text in README.md, written as "Name: description".

New project: add its card to README.md and a drawing below, then run `python cards/make.py`.
A drawing is (seconds per step, order of the steps, frames side by side).
Frame 0 is the resting picture. # is a full dot, + a medium one, - a small one and . is empty.
"""
import re
import textwrap
from collections import defaultdict
from math import exp, sin
from pathlib import Path

ICONS = {
    "tapedeck": (.16, "1230" * 4, """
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
    "tapedeck-extensions": (.4, "122220", """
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
    "osu-tablet-optimizer": (.45, "1230", """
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
    "osu-tablet-optimizer-wide": (.45, "1233440", """
        ############################### ############################### ############################### ############################### ###############################
        #.............................# #.............................# #.............................# #.............................# #.............................#
        #.......++++++++++++++........# #.+++++++++++++++++++++++++++.# #.+++++++++++++++++++++++++++.# #.+++++++++++++++++++++++++++.# #....+++++++++++++++++++++....#
        #.......+....--+-....+........# #.+.........................+.# #.+.........................+.# #.+..........--+-...........+.# #....+.......--+-........+....#
        #.......+..-+###+-...+........# #.+.........................+.# #.+.........+....-..........+.# #.+........-+###+-..........+.# #....+.....-+###+-.......+....#
        #.......+.-+#####+-..+........# #.+.........................+.# #.+............#............+.# #.+.......-+#####+-.........+.# #....+....-+#####+-......+....#
        #.......+..-+###+-...+........# #.+.........................+.# #.+..........-..............+.# #.+........-+###+-..........+.# #....+.....-+###+-.......+....#
        #.......+....-+--....+........# #.+.........................+.# #.+............+............+.# #.+..........-+--...........+.# #....+.......-+--........+....#
        #.......++++++++++++++........# #.+++++++++++++++++++++++++++.# #.+++++++++++++++++++++++++++.# #.+++++++++++++++++++++++++++.# #....+++++++++++++++++++++....#
        #.............................# #.............................# #.............................# #.............................# #.............................#
        ############################### ############################### ############################### ############################### ###############################"""),
    "cartlift": (.28, "12340", """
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
    "rusty-lyrics": (.35, "123450", """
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
    "mod-manager": (.35, "11110", """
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
    "cheat-menu": (.16, "1234561234560", """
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
    "mod-library": (.4, "12330", """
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
    "mcp-server": (.24, "1120200", """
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
    "soundboard-combos": (.22, "123132120", """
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
    "spotify-activity-toggle": (.32, "1111230", """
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

ROOT = Path(__file__).parent.parent
LEVELS = {"#": .85, "+": .5, "-": .3}  # dot size as a share of the grid step
FADE = [.2, .2, .15, .1]  # empty dots, by distance to the drawing


def frames(name):
    out = [list(f) for f in zip(*(line.split() for line in ICONS[name][2].split("\n") if line.strip()))]
    shape = {len(row) for f in out for row in f}
    assert len(shape) == 1 and all(len(f) == 11 for f in out), f"{name}: uneven drawing"
    assert set("".join(map("".join, out))) <= set("#+-."), f"{name}: unknown dot"
    return out


def svg(width, height, css, body, head=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"{head}>
  <style>
    svg {{ --page: #f3f5f7; --ink: #171c24; --soft: #59636e; --accent: #e39a00 }}
    @media (prefers-color-scheme: dark) {{
      svg {{ --page: #161c25; --ink: #f0f3f7; --soft: #a3adba; --accent: #f5b12e }}
    }}
{textwrap.indent(textwrap.dedent(css).strip(), "    ")}
    @media (prefers-reduced-motion: reduce) {{ path {{ animation: none !important }} }}
  </style>
  <rect width="{width}" height="{height}" rx="{height // 12}" fill="var(--page)"/>
{body}
</svg>
"""


def dots(groups, step, cls=""):
    """groups: {css: [(column, row)]}. Dots that behave the same share one path."""
    lines = "\n".join(
        f'    <path style="{css}" d="{"".join(f"M{x * step + step // 2} {y * step + step // 2}h0" for x, y in at)}"/>'
        for css, at in sorted(groups.items()))
    return f'  <g{cls} fill="none" stroke="var(--accent)" stroke-linecap="round">\n{lines}\n  </g>'


def card(name, title, text, turn, turns):
    step, rows = 10, 15
    beat, play, _ = ICONS[name]
    pics = frames(name)
    wide = len(pics[0][0]) > 11
    cols = 82 if wide else 41
    left, top = cols - 2 - len(pics[0][0]), 2

    lit = [(x + left, y + top) for y, row in enumerate(pics[0]) for x, c in enumerate(row) if c != "."]
    still, moving = defaultdict(list), defaultdict(list)
    for y in range(rows):
        for x in range(cols):
            near = min(max(abs(x - a), abs(y - b)) for a, b in lit)
            empty = FADE[near] if near < len(FADE) else 0
            inside = 0 <= y - top < 11 and 0 <= x - left < len(pics[0][0])
            sizes = [round(step * (LEVELS.get(f[y - top][x - left], empty) if inside else empty), 1) for f in pics]
            if len(set(sizes)) > 1:
                moving[";".join(f"--{i}:{s:g}" for i, s in enumerate(sizes))].append((x, y))
            elif sizes[0]:
                still[f"stroke-width:{sizes[0]:g}"].append((x, y))

    # the cards take turns, so the movement runs down the page
    cycle, ease, before = turns * .9, min(.3, beat * .8), 0
    stops = ["0%{stroke-width:var(--0)}"]
    for i, now in enumerate(int(c) for c in play):
        stops.append(f"{i * beat / cycle:.2%}{{stroke-width:var(--{before})}}")
        stops.append(f"{(i * beat + ease) / cycle:.2%}{{stroke-width:var(--{now})}}")
        before = now
    assert before == 0 and len(play) * beat < cycle, f"{name}: has to end on frame 0 within {cycle}s"
    stops.append("to{stroke-width:var(--0)}")

    lines = textwrap.wrap(text, 62 if wide else 34)
    assert len(lines) <= 4, f"{name}: description is too long"
    body = "\n".join([
        dots(still, step), dots(moving, step, ' class="play"'),
        f'  <text x="24" y="42" class="name">{title}</text>',
        *(f'  <text x="24" y="{66 + 18 * i}">{line}</text>' for i, line in enumerate(lines))])
    return svg(cols * step, rows * step, f"""
        text {{ font: 13px -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; fill: var(--soft) }}
        .name {{ font-size: 19px; font-weight: 600; fill: var(--ink) }}
        .play path {{ stroke-width: var(--0); animation: play {cycle:g}s {1.5 + turn * .9:g}s ease-in-out infinite }}
        @keyframes play {{ {"".join(stops[1:])} }}""", body)


def banner(names, wordmark):
    step, cols, rows, beat = 20, 64, 18, 3.4
    left, top = 48, 3
    pics = [frames(n)[0] for n in names]
    wave, show = defaultdict(list), defaultdict(list)
    ramp = lambda v, a, b: min(max((v - a) / (b - a), 0), 1)
    for y in range(rows):
        for x in range(cols):
            # a ribbon that leaves the name, swells and thins out where the drawings are
            off = y - (rows / 2 - .5 - 3.4 * sin((x - 28) / 3.9))
            rise, end = ramp(x, 23, 38), ramp(x, left - 5, left)
            rest = 2 * ramp(x, 18, 32)
            calm = rest + 12 * rise * (1 - end) * exp(-(off / 2.7) ** 2)
            crest = rest + 15 * ramp(x, 21, 34) * exp(-(off / (3.4 + 9 * end)) ** 2)
            wait = round(1 + (x - 20) * .042 + .16 * sin(y / 2.4), 2)
            if rest:
                wave[f"--b:{calm:.1f};--p:{crest:.0f};animation-delay:{wait:g}s"].append((x, y))
            if 0 <= y - top < 11 and 0 <= x - left < 11:
                sizes = [round(step * LEVELS.get(p[y - top][x - left], 0)) for p in pics]
                if any(sizes):
                    show[";".join(f"--{i}:{s}" for i, s in enumerate(sizes)) + f";animation-delay:{wait:g}s"].append((x, y))
    n = len(pics)
    stops = "".join(
        f"{(i + .06) / n:.2%}{{stroke-width:var(--{i})}}{(i + .24) / n:.2%}{{stroke-width:var(--{(i + 1) % n})}}"
        for i in range(n))
    return svg(cols * step, rows * step, f"""
        .wave path {{ stroke-width: var(--b); animation: swell {beat}s ease-in-out infinite }}
        .show path {{ stroke-width: var(--0); animation: show {beat * n:g}s ease-in-out infinite }}
        @keyframes swell {{ 0%,32%,to{{stroke-width:var(--b)}}15%{{stroke-width:var(--p)}} }}
        @keyframes show {{ 0%,to{{stroke-width:var(--0)}}{stops} }}""", "\n".join([
        "  <!-- each swell of the wave leaves the next project's drawing behind -->",
        dots(wave, step, ' class="wave"'), dots(show, step, ' class="show"'),
        '  <!-- "Mindus" set in Lato Semibold (SIL Open Font License), converted to outlines. make.py carries it over. -->',
        "  " + wordmark]), ' role="img" aria-label="Mindus"')


readme = (ROOT / "README.md").read_text(encoding="utf-8")
cards = re.findall(r'cards/([\w-]+)\.svg" alt="(.+?): (.+?)"', readme)
names = [name.removesuffix("-wide") for name, _, _ in cards]
assert {n.removesuffix("-wide") for n in ICONS} == set(names), "README.md and ICONS list different projects"
for turn, (name, title, text) in enumerate(cards):
    for each in {name, name.removesuffix("-wide")}:  # phones get the normal card in place of the wide one
        (ROOT / f"cards/{each}.svg").write_text(card(each, title, text, turn, len(cards)), encoding="utf-8", newline="\n")

old = (ROOT / "banner.svg").read_text(encoding="utf-8")
wordmark = re.search(r'<path id="name".*?/>', old, re.S)[0]
(ROOT / "banner.svg").write_text(banner(names, wordmark), encoding="utf-8", newline="\n")

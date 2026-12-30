"""Draws the banner and the project cards: one dot grid, only the dot size changes, and each project has its color.

The words on a card come from its alt text in README.md, written as "Name: description".

New project: add its card to README.md and a drawing below, then run `python cards/make.py`.
A drawing is (color, seconds per step, order of the steps, frames side by side).
Frame 0 is the resting picture. # is a full dot, + a medium one, - a small one and . is empty.
"""
import re
import textwrap
from collections import defaultdict
from math import gcd, sin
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
    "osu-tablet-optimizer-wide": ("#ff66ab", .45, "1233440", """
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
    "furemu-wide": ("#0f7c8f", .8, "120", """
        ############################### ############################### ###############################
        ############################### ############################### ###############################
        ########......................# ########......................# ########......................#
        #.....##..##########..........# ########..####..####..####....# ########..++++++++++++++++++..#
        ########......................# ########..####..####..####....# ########......................#
        ########..++++++++++++++++++..# #.....##..####..####..####....# ########..##############......#
        ########......................# ########......................# ########......................#
        ########..++++++++++++++......# ########..++++..++++..++++....# #.....##..########............#
        ########......................# ########......................# ########......................#
        ########......................# ########......................# ########......................#
        ############################### ############################### ###############################"""),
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

ROOT = Path(__file__).parent.parent
LEVELS = {"#": .85, "+": .5, "-": .3, ".": .14}  # dot size as a share of the grid step
FULL = 1.5  # from here on neighboring dots leave no gap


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


def svg(width, height, color, css, body, head=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"{head}>
  <style>
    path {{ fill: none; stroke-linecap: round }}
{textwrap.indent(textwrap.dedent(css).strip(), "    ")}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important }} }}
  </style>
  <clipPath id="edge"><rect width="{width}" height="{height}" rx="{height // 12}"/></clipPath>
  <g clip-path="url(#edge)">
  <rect class="page" width="{width}" height="{height}" fill="{color}"/>
{body}
  </g>
</svg>
"""


def dots(groups, step, attrs=""):
    """groups: {css: [(column, row)]}. Dots that behave the same share one path."""
    lines = "\n".join(
        f'    <path style="{css}" d="{"".join(f"M{x * step + step // 2} {y * step + step // 2}h0" for x, y in at)}"/>'
        for css, at in sorted(groups.items()))
    return f"  <g {attrs}>\n{lines}\n  </g>"


def shade(cols, rows, step, start, end):
    """A darker tone that begins as small dots at start and is solid from end on."""
    out = defaultdict(list)
    for y in range(rows):
        for x in range(cols):
            size = (x - start + 2.2 * sin(y / rows * 5 + 1)) / (end - start)
            if size > .06:
                out[f"stroke-width:{round(step * FULL * min(size, 1), 1):g}"].append((x, y))
    return dots(out, step, 'stroke="#000" opacity=".16"')


def card(name, title, text, turn, turns):
    step, rows = 10, 15
    color, beat, play, _ = ICONS[name]
    pics = frames(name)
    span = len(pics[0][0])
    wide = span > 11
    cols = 82 if wide else 41
    left, top = cols - 2 - span, 2

    still, moving = defaultdict(list), defaultdict(list)
    for y in range(11):
        for x in range(span):
            sizes = [f"{step * LEVELS[f[y][x]]:g}" for f in pics]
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

    lines = textwrap.wrap(text, 62 if wide else 34)
    assert len(lines) <= 4, f"{name}: description is too long"
    body = "\n".join([
        shade(cols, rows, step, left - 9, left + 3),
        dots(still, step, f'stroke="{ink(color)}"'), dots(moving, step, f'class="play" stroke="{ink(color)}"'),
        f'  <text x="24" y="44" class="name">{title}</text>',
        *(f'  <text x="24" y="{69 + 18 * i}">{line}</text>' for i, line in enumerate(lines))])
    return svg(cols * step, rows * step, color, f"""
        text {{ font: 13px -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; fill: {ink(color)} }}
        .name {{ font-size: 22px; font-weight: 700; letter-spacing: -.01em }}
        .play path {{ stroke-width: var(--0); animation: play {cycle:g}s {1.5 + turn * .9:g}s ease-in-out infinite }}
        @keyframes play {{ {"".join(stops[1:])} }}""", body)


def banner(names, wordmark):
    """A wave of dots in the next project's color crosses the banner, grows together and leaves its drawing behind."""
    width, height, fine, big = 1280, 416, 16, 32
    first, beat, cross, grow = 2, 4.4, 1.5, .7  # seconds until the first wave, per project, for the wave to cross, for a dot to grow
    n = len(names)
    # jump through the list, so that no color follows itself
    colors = lambda order: [ICONS[name][0] for name in order]
    names = next(order for order in ([names[i * hop % n] for i in range(n)] for hop in range(1, n) if gcd(hop, n) == 1)
                 if all(a != b for a, b in zip(colors(order), colors(order[1:] + order[:1]))))
    pics, color = [frames(name)[0] for name in names], colors(names)
    cycle, at = n * beat, lambda seconds: f"{seconds / (n * beat):.3%}"
    wait = lambda x, y: first + cross * min(max((x / width + .05 * sin(y / 52 + 1) + .03 * sin(x / 70 + y / 31)) / 1.05, 0), 1)

    wave, show = defaultdict(list), defaultdict(list)
    for y in range(height // fine):
        for x in range(width // fine):
            delay = round(wait(x * fine, y * fine) / .03) * .03  # few steps, so that few paths have to move
            wave[f"animation-delay:{delay:.2f}s"].append((x, y))
    left, top = 27, 1
    for y in range(11):
        for x in range(11):
            sizes = ";".join(f"--{i}:{big * LEVELS[p[y][x]]:.3g}" for i, p in enumerate(pics))
            show[f"{sizes};animation-delay:{wait((x + left) * big, (y + top) * big):.2f}s"].append((x + left, y + top))

    flood, page, draw, name = "", "", "", ""
    for i in range(n):
        j, t = (i + 1) % n, i * beat
        # every stop names its color, or it would drift towards the next one
        flood += (f"{at(t)}{{stroke-width:0;stroke:{color[j]};animation-timing-function:ease-in}}"
                  f"{at(t + grow)}{{stroke-width:{fine * FULL:g};stroke:{color[j]}}}"
                  f"{at(t + cross + grow + .1)}{{stroke-width:0;stroke:{color[j]}}}")
        page += f"{at(t + cross + grow + .05)}{{fill:{color[j]}}}"
        draw += (f"{at(t)}{{stroke-width:var(--{i});stroke:{ink(color[i])};animation-timing-function:ease-in}}"
                 f"{at(t + grow * .5)}{{stroke-width:0;stroke:{ink(color[i])}}}"
                 f"{at(t + grow * .5 + .01)}{{stroke-width:0;stroke:{ink(color[j])};animation-timing-function:cubic-bezier(.3,1.6,.5,1)}}"
                 f"{at(t + grow * 1.2)}{{stroke-width:var(--{j});stroke:{ink(color[j])}}}")
        name += f"{at(t + grow * .5)}{{fill:{ink(color[i])};animation-timing-function:ease-in-out}}{at(t + grow * .8)}{{fill:{ink(color[j])}}}"
    letters = [170, 299, 387, 509, 633, 744]  # where each one has its middle
    letters = "\n        ".join(f"#name :nth-child({i}) {{ animation-delay: {wait(x, height / 2):.2f}s }}" for i, x in enumerate(letters, 1))
    return svg(width, height, color[0], f"""
        .page {{ animation: page {cycle:g}s {first}s step-end infinite }}
        .flood path {{ stroke-width: 0; animation: flood {cycle:g}s step-end infinite }}
        .show path {{ stroke-width: var(--0); animation: show {cycle:g}s step-end infinite }}
        #name path {{ fill: {ink(color[0])}; animation: name {cycle:g}s step-end infinite }}
        {letters}
        @keyframes page {{ 0%{{fill:{color[0]}}}{page} }}
        @keyframes flood {{ {flood} }}
        @keyframes show {{ {draw} }}
        @keyframes name {{ 0%{{fill:{ink(color[0])}}}{name} }}""", "\n".join([
        dots(wave, fine, 'class="flood"'), shade(width // fine, height // fine, fine, 38, 58),
        dots(show, big, f'class="show" stroke="{ink(color[0])}"'),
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
wordmark = re.search(r'<g id="name".*?</g>', old, re.S)[0]
(ROOT / "banner.svg").write_text(banner(names, wordmark), encoding="utf-8", newline="\n")

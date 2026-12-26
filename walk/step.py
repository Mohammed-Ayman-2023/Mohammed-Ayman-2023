"""Shared Brownian walk for the profile README.

Usage: step.py up|down|left|right [github-login]     take one chosen step, then three random ones
       step.py                                       redraw only

Uses only the Python standard library.
"""
import json
import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
STATE = HERE / "state.json"
BOARD = HERE.parent / "assets" / "walk.svg"
MOVES = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}
W, H, CELL = 24, 8, 20          # grid half-width, half-height, pixels per cell
KEEP = 600                      # points of the trail that stay on the board
NOISE = 3                       # random steps after each chosen one


def step(state, move):
    x, y = state["trail"][-1]
    dx, dy = MOVES[move]
    if abs(x + dx) > W:
        dx = -dx
    if abs(y + dy) > H:
        dy = -dy
    state["trail"] = (state["trail"] + [[x + dx, y + dy]])[-KEEP:]
    state["steps"] += 1


def draw(state, new=0):
    px = [(500 + x * CELL, 190 + y * CELL) for x, y in state["trail"]]
    old, fresh = px[: len(px) - new], px[len(px) - new - 1:]
    path = lambda ps: "M" + "L".join(f"{a} {b}" for a, b in ps)
    x, y = state["trail"][-1]
    n, dist = state["steps"], math.hypot(x, y)
    ring = min(math.sqrt(n), 60) * CELL
    grid = "".join(f'<path d="M{500 + i * CELL} 20V360"/>' for i in range(-W, W + 1, 2))
    grid += "".join(f'<path d="M20 {190 + j * CELL}H980"/>' for j in range(-H, H + 1, 2))
    who = f"Last push: @{state['last']}" if state["last"] else "Nobody has pushed it yet"
    length = max(1, (len(fresh) - 1) * CELL)
    bx, by = px[-1]
    font = "font-family=\"'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif\""
    BOARD.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 440" role="img">'
        f"<title>Shared random walk after {n} steps</title><style>"
        f".f{{stroke-dasharray:{length};animation:f 4s ease-out infinite}}"
        f"@keyframes f{{0%{{stroke-dashoffset:{length}}}45%,100%{{stroke-dashoffset:0}}}}"
        f".p{{transform-origin:{bx}px {by}px;animation:p 2s ease-out infinite}}"
        "@keyframes p{0%{transform:scale(1);opacity:.7}100%{transform:scale(3.4);opacity:0}}"
        "@media (prefers-reduced-motion:reduce){.f,.p{animation:none}}</style>"
        '<defs><clipPath id="c"><rect width="1000" height="440" rx="16"/></clipPath>'
        '<clipPath id="g"><path d="M0 0h1000v380H0z"/></clipPath></defs>'
        '<g clip-path="url(#c)"><rect width="1000" height="440" fill="#1E5B4F"/>'
        f'<g stroke="#2C6F61" stroke-width="1">{grid}</g>'
        f'<circle cx="500" cy="190" r="{ring:.0f}" fill="none" stroke="#A9D6C5" stroke-width="2" stroke-dasharray="4 8" clip-path="url(#g)"/>'
        f'<path d="{path(old)}" fill="none" stroke="#F4F6F0" stroke-opacity=".75" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'
        f'<path d="{path(fresh)}" class="f" fill="none" stroke="#FFC23C" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>'
        '<circle cx="500" cy="190" r="6" fill="#A9D6C5"/>'
        f'<circle class="p" cx="{bx}" cy="{by}" r="11" fill="#F0624D"/><circle cx="{bx}" cy="{by}" r="11" fill="#F0624D" stroke="#fff" stroke-width="3"/>'
        '<path d="M0 380h1000v60H0z" fill="#14213D"/>'
        f'<g {font} font-size="25" fill="#F4F6F0"><text x="28" y="419">Step {n}: {dist:.1f} from the start, ring at √{n} = {math.sqrt(n):.1f}</text>'
        f'<text x="972" y="419" text-anchor="end" fill="#FFC23C">{who}</text></g></g></svg>\n')


def main():
    state = json.loads(STATE.read_text())
    if len(sys.argv) < 2:
        return draw(state)
    move = sys.argv[1]
    if move not in MOVES:
        sys.exit("unknown move")
    login = sys.argv[2] if len(sys.argv) > 2 else ""
    state["last"] = login if re.fullmatch(r"[A-Za-z0-9-]{1,39}", login) else ""
    state["pushes"] += 1
    step(state, move)
    for _ in range(NOISE):
        step(state, random.choice(list(MOVES)))
    STATE.write_text(json.dumps(state) + "\n")
    draw(state, new=NOISE + 1)


if __name__ == "__main__":
    main()

"""Rail-crossing safety sandbox (fictional, deterministic). A vehicle approaches a level crossing; a planner
decides STOP or CLEAR from labelled scene facts. Compares a naive planner with a safety-first planner."""
import json
import math
from dataclasses import dataclass, asdict

STOP_LINE = 0.0          # metres; the protected zone starts here and runs to the far side of the tracks
ZONE_END = 12.0


@dataclass
class Scene:
    name: str
    speed_kmh: float          # vehicle speed
    dist_m: float             # distance to stop line when the decision is made
    signal_active: bool       # flashing lights / gates
    activation_delay_s: float # lights turn on this long after the decision point (late activation)
    exit_blocked: bool        # traffic queue on the far side
    confidence: float         # perception confidence (weather, glare)
    decel: float = 4.0        # m/s^2 comfortable max braking
    label: str = ""


SCENES = [
    Scene("late_activation", 50, 30, False, 1.0, False, 0.95, label="lights come on 1 s after the decision point"),
    Scene("traffic_blockage", 30, 25, False, 0.0, True, 0.9, label="queue on the far side, no train signal"),
    Scene("low_confidence_weather", 40, 35, False, 0.0, False, 0.45, label="heavy rain, perception unsure"),
    Scene("reconstruction_A", 60, 45, True, 0.0, False, 0.9, label="labelled reconstruction: active signal at 45 m"),
    Scene("reconstruction_B", 70, 20, True, 0.0, False, 0.9, label="labelled reconstruction: active signal too close to stop"),
]


def stopping_distance(v_kmh, decel, reaction=0.5):
    v = v_kmh / 3.6
    return v * reaction + v * v / (2 * decel)


def naive(s):
    # Only reacts to an active signal right now; ignores blockage, confidence and late activation.
    return "STOP" if s.signal_active else "CLEAR"


def safe(s):
    d = stopping_distance(s.speed_kmh, s.decel)
    can_stop = d <= s.dist_m
    if s.exit_blocked:
        return "STOP"                                   # never enter the zone without room to exit
    if s.signal_active or s.activation_delay_s > 0:
        return "STOP" if can_stop else "CLEAR"          # if you can't stop before the line, clearing is safer than stopping in the zone
    if s.confidence < 0.6:
        return "STOP" if can_stop else "CLEAR"          # unsure perception -> treat as possibly active
    return "CLEAR"


def outcome(s, decision):
    d = stopping_distance(s.speed_kmh, s.decel)
    stop_pos = s.dist_m - d                              # >0 means stopped before the line
    if decision == "STOP":
        in_zone = stop_pos < STOP_LINE            # couldn't stop before the line: ends up on or past the tracks
        return {"stops_at_m": round(max(stop_pos, -ZONE_END), 1), "stopped_in_protected_zone": in_zone, "score": 0 if in_zone else 100}
    if s.exit_blocked:                             # rolls in with no room to exit
        return {"stops_at_m": None, "stopped_in_protected_zone": True, "score": 0}
    hazard = s.signal_active or s.activation_delay_s > 0 or s.confidence < 0.6
    committed = stop_pos < STOP_LINE               # too close to stop: clearing promptly is the safer option
    return {"stops_at_m": None, "stopped_in_protected_zone": False, "score": (70 if committed else 40) if hazard else 100}


def replay():
    rows = []
    for s in SCENES:
        a, b = naive(s), safe(s)
        rows.append({"scene": asdict(s), "naive": {"decision": a, **outcome(s, a)}, "safe": {"decision": b, **outcome(s, b)}})
    return rows


def sweep(speeds=range(20, 101, 10), decels=(2.0, 3.0, 4.0, 5.0, 6.0), dist=30):
    grid = {}
    for v in speeds:
        grid[v] = {a: safe(Scene("sweep", v, dist, True, 0, False, 0.9, a)) for a in decels}
    return grid


def report(rows, grid, out="report"):
    md = ["# Rail-crossing safety report (fictional sandbox)\n", "| Scene | Naive | Score | Safe | Score |", "|---|---|---|---|---|"]
    for r in rows:
        n, s = r["naive"], r["safe"]
        md.append(f"| {r['scene']['name']} | {n['decision']}{' (in zone!)' if n['stopped_in_protected_zone'] else ''} | {n['score']} | {s['decision']} | {s['score']} |")
    md += ["", f"Naive total: {sum(r['naive']['score'] for r in rows)} / Safe total: {sum(r['safe']['score'] for r in rows)}", "",
           "## Speed x deceleration sweep (active signal, 30 m from the line)", "",
           "| km/h | " + " | ".join(f"{a} m/s2" for a in next(iter(grid.values()))) + " |", "|---" * (len(next(iter(grid.values()))) + 1) + "|"]
    for v, row in grid.items():
        md.append(f"| {v} | " + " | ".join(row.values()) + " |")
    open(f"{out}.md", "w").write("\n".join(md) + "\n")
    # SVG: stop positions per scene for both planners
    W, Hh = 640, 60 + 50 * len(rows)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{Hh}" font-family="sans-serif" font-size="12">',
           f'<rect x="{320}" y="20" width="{ZONE_END*8}" height="{Hh-30}" fill="#fdd"/><text x="322" y="15">protected zone</text>']
    for i, r in enumerate(rows):
        y = 50 + 50 * i
        svg.append(f'<text x="5" y="{y}">{r["scene"]["name"]}</text>')
        for planner, col, dy in (("naive", "#e53935", -8), ("safe", "#43a047", 8)):
            p = r[planner]["stops_at_m"]
            if p is not None:
                svg.append(f'<circle cx="{320 - p*8:.0f}" cy="{y+dy}" r="6" fill="{col}"><title>{planner}: {p} m</title></circle>')
            else:
                svg.append(f'<text x="560" y="{y+dy+4}" fill="{col}">{planner}: CLEAR</text>')
    svg.append("</svg>")
    open(f"{out}.svg", "w").write("\n".join(svg))
    html = "<!doctype html><meta charset=utf-8><title>Rail-crossing report</title><body style='font-family:sans-serif'>" + \
           "<pre>" + "\n".join(md) + "</pre>" + "\n".join(svg) + "</body>"
    open(f"{out}.html", "w").write(html)


if __name__ == "__main__":
    rows, grid = replay(), sweep()
    report(rows, grid)
    print(open("report.md").read())

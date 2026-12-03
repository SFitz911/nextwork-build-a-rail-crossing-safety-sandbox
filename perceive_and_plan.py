"""Picture -> Observation -> the same two planners the replays use.
Each frame's saved Observation becomes a sandbox Scene. My hand labels sit next to the model's answers, so a wrong field
shows up in the table instead of disappearing inside a decision.
Usage: python perceive_and_plan.py [--speed 50 --dist 45]      writes docs/vision-replay.md"""
import json
import sys
from pathlib import Path

import sandbox
from vision import MODEL, Barrier, remembered

# What I can see in the two drawn frames myself. Both are drawn from before the barrier, so the car is "approaching".
HAND = {
    "active": {"lamps_on": True, "barrier": "lowered", "train_in_view": True, "car_position": "approaching", "road_ahead_clear": True},
    "clear": {"lamps_on": False, "barrier": "raised", "train_in_view": False, "car_position": "approaching", "road_ahead_clear": True},
}


def scene_from(name: str, seen, speed: float, dist: float) -> sandbox.Scene:
    warned = seen.lamps_on or seen.train_in_view or seen.barrier in (Barrier.LOWERING, Barrier.LOWERED)
    return sandbox.Scene(name=name, speed_kmh=speed, dist_m=-1.0 if seen.car_position.committed else dist,
                         signal_active=warned, activation_delay_s=0.0, exit_blocked=not seen.road_ahead_clear,
                         confidence=seen.certainty, label=f"{MODEL} saw: {seen.reason}")


def model_used() -> str:
    saved = sorted(Path("perceptions").glob("*.json"))
    return json.loads(saved[0].read_text())["model"] if saved else MODEL


def main(speed: float = 50.0, dist: float = 45.0):
    out = ["# Vision replay: drawn dashcam stills → Observation → planners", "",
           f"Model `{model_used()}`, run locally through Ollama. Car at {speed:g} km/h, {dist:g} m from the stop line.", "",
           "| frame | field | model said | I see | agree |", "|---|---|---|---|---|"]
    results, wrong = [], 0
    for frame in sorted(Path("frames").glob("*.png")):
        seen = remembered(frame)
        for field, mine in HAND.get(frame.stem, {}).items():
            said = getattr(seen, field)
            said = getattr(said, "value", said)
            wrong += said != mine
            out.append(f"| {frame.stem} | {field} | {said} | {mine} | {'yes' if said == mine else '**no**'} |")
        scene = scene_from(frame.stem, seen, speed, dist)
        quick, careful = sandbox.naive(scene), sandbox.safe(scene)
        results.append((frame.stem, seen, quick, careful, sandbox.outcome(scene, careful)))
    out += ["", "| frame | certainty | naive planner | safe planner | safe result (scored on the scene as the model saw it) |", "|---|---|---|---|---|"]
    for name, seen, quick, careful, res in results:
        where = "stopped in the danger zone" if res["stopped_in_protected_zone"] else "safe"
        out.append(f"| {name} | {seen.certainty:.2f} | {quick} | {careful} | {where} (score {res['score']}) |")
    out += ["", f"Fields where the model and I disagree: {wrong}.",
            "The planner reads only these typed fields, so it is only as good as they are. A car wrongly placed on the rails gets"
            " CLEAR (drive off the rails) where STOP was right. That's why the table shows each field next to my own label."]
    Path("docs").mkdir(exist_ok=True)
    Path("docs/vision-replay.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))
    return results


if __name__ == "__main__":
    args = sys.argv[1:]
    pick = lambda flag, default: float(args[args.index(flag) + 1]) if flag in args else default
    main(pick("--speed", 50.0), pick("--dist", 45.0))

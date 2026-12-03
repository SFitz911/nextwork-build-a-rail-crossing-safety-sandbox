# Build a Rail-Crossing Safety Sandbox

> 📚 **NextWork learning project.** This is a practice project I built while working through NextWork's [Build a Rail-Crossing Safety Sandbox](https://nextwork.ai/projects/512ec31c-f113-4a33-ac8b-0fbce928bdae) guide. It is part of my **Learning** portfolio and is fully separate from my production projects.

**Category:** Learning › Creative & Real-World AI Builds  
**Status:** ✅ Completed

## Overview

This is a small, deterministic safety simulation. Each fictional scene (late signal activation, blocked exit, low-confidence weather, and two labelled reconstructions) is replayed through a naive planner and a safety-first planner. The report shows where the naive planner ends up stopped inside the protected zone over the tracks.

## Summary

Five deterministic replays, a naive-vs-safe planner report (Markdown, HTML, SVG), and the speed × deceleration sweep (secret mission: the commit boundary) all run. The vision step runs on a real vision model: two drawn dashcam stills become validated 7-field Observation objects, which feed the same planners. The model is qwen2.5vl:3b, a local open model through Ollama, standing in for the guide's hosted model. Its answers are cached, so replays never send another image request. 9 tests pass.

The checks behind this are in [`docs/verification.txt`](docs/verification.txt).

## Skills & tools

Python, Safety-case thinking, Simulation, SVG/HTML reports, pytest

## What I built

- `sandbox.py`: the scenes, stopping-distance physics, both planners, scoring, the report writer (`report.md`, `report.html`, `report.svg`), and the sweep.
- `docs/report.*`: the generated reports.
- `test_sandbox.py`: determinism, the naive planner's in-zone stop, the safe planner never scoring lower, blocked-exit handling, and the STOP/CLEAR switch in the sweep.
- `make_frames.py`: draws two fictional dashcam stills (gates down + lamps lit + train approaching; gates up + clear), so no real footage or licensing is involved.
- `vision.py` (my own code): picture → `Observation` (lamps_on, barrier, train_in_view, car_position, road_ahead_clear, certainty, reason). It uses my own prompt and schema; pydantic rejects any answer outside the schema, and answers are saved in `perceptions/`.
- `perceive_and_plan.py` + `docs/vision-replay.md`: saved Observation → Scene → both planners, with each model field next to my own label. On the 3 Dec rerun the 3B model got 6 of 10 fields right. It missed the train, put the car on the rails in the active frame (so the safe planner said CLEAR where STOP was right), and saw lit lamps and a lowered barrier in the clear frame. The point of the table is that these mistakes are visible.
- `test_vision.py`: the schema refuses bad answers and file types, observations steer the planner the right way (STOP before the barrier, CLEAR once on the rails, STOP with a queue ahead), and the replay never calls the model.

## How to run

```bash
pip install pytest
python sandbox.py    # writes report.md / .html / .svg
pytest -q
```

## Verification

I ran the verification command on 2026-12-03. The full output is in [`docs/verification.txt`](docs/verification.txt).

```bash
python3 sandbox.py && mkdir -p docs && cp report.md report.html report.svg docs/ && PATH=/workspace/nextwork-portfolio/.venv/bin:$PATH python -m pytest -q -p no:cacheprovider && /workspace/nextwork-portfolio/.venv/bin/python make_frames.py && /workspace/nextwork-portfolio/.venv/bin/python -m pytest -q -p no:cacheprovider test_vision.py && /workspace/nextwork-portfolio/.venv/bin/python perceive_and_plan.py | grep -q 'Fields where the model and I disagree'
```

## Notes

**Model substitution:** the guide uses a hosted vision model with structured output. I don't have that API key, so a local qwen2.5vl:3b in Ollama answers in my own JSON schema instead.

**Rewritten 3 Dec 2026:** the earlier vision adapter followed the guide's code and prompt. `vision.py`, its schema and prompt, the glue and the tests are now my own, and the model answers were regenerated (the previous run scored 6 of 8; this one scored 6 of 10 on more fields).

---

Original project: <https://nextwork.ai/projects/512ec31c-f113-4a33-ac8b-0fbce928bdae> · Part of my NextWork Learning portfolio ([hub](https://github.com/SFitz911/nextwork-portfolio)).

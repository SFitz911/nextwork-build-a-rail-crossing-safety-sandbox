import shutil
from pathlib import Path

import pytest
from pydantic import ValidationError

import make_frames
import perceive_and_plan
import sandbox
import vision

if not Path("frames/active.png").exists():          # the frames are drawn by code, not stored
    make_frames.frame(Path("frames/active.png"), True)
    make_frames.frame(Path("frames/clear.png"), False)

SAMPLE = {"lamps_on": True, "barrier": "lowered", "train_in_view": False, "car_position": "approaching",
          "road_ahead_clear": True, "certainty": 0.8, "reason": "red lamps lit and the arm is across the road"}


def test_schema_refuses_bad_answers():
    vision.Observation.model_validate(SAMPLE)
    for broken in ({"certainty": 2}, {"barrier": "halfway"}, {"car_position": "flying"}):
        with pytest.raises(ValidationError):
            vision.Observation.model_validate({**SAMPLE, **broken})


def test_unsupported_picture_type_is_refused():
    with pytest.raises(ValueError):
        vision.ask_model(Path("notes.txt"))


def test_observation_drives_the_planner_the_right_way():
    seen = vision.Observation.model_validate(SAMPLE)
    ahead = perceive_and_plan.scene_from("t", seen, 50, 45)
    assert ahead.signal_active and sandbox.safe(ahead) == "STOP"
    on_rails = perceive_and_plan.scene_from("t", seen.model_copy(update={"car_position": vision.CarPosition.ON_RAILS}), 50, 45)
    assert sandbox.safe(on_rails) == "CLEAR"          # never stop on the rails, drive off them
    queue = perceive_and_plan.scene_from("t", seen.model_copy(update={"road_ahead_clear": False}), 50, 45)
    assert queue.exit_blocked and sandbox.safe(queue) == "STOP"


def test_replay_never_calls_the_model(tmp_path, monkeypatch):
    shutil.copytree("frames", tmp_path / "frames")
    shutil.copytree("perceptions", tmp_path / "perceptions")
    monkeypatch.chdir(tmp_path)

    def refuse(_):
        raise AssertionError("the model was called during a replay")

    monkeypatch.setattr(vision, "ask_model", refuse)
    rows = perceive_and_plan.main(50, 45)
    assert {r[0] for r in rows} == {"active", "clear"}
    assert Path("docs/vision-replay.md").exists()

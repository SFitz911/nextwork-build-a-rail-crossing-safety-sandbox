from sandbox import SCENES, naive, outcome, replay, safe, stopping_distance, sweep


def test_replays_are_deterministic():
    assert replay() == replay() and len(replay()) == 5


def test_naive_planner_stops_in_protected_zone():
    rows = {r["scene"]["name"]: r for r in replay()}
    assert rows["reconstruction_B"]["naive"]["stopped_in_protected_zone"]
    assert not rows["reconstruction_B"]["safe"]["stopped_in_protected_zone"]


def test_safe_planner_never_scores_lower():
    for r in replay():
        assert r["safe"]["score"] >= r["naive"]["score"]


def test_blocked_exit_always_stops():
    s = next(s for s in SCENES if s.exit_blocked)
    assert safe(s) == "STOP" and naive(s) == "CLEAR"


def test_sweep_switches_between_stop_and_clear():
    vals = {d for row in sweep().values() for d in row.values()}
    assert vals == {"STOP", "CLEAR"}
    assert stopping_distance(100, 2.0) > 30 > stopping_distance(20, 6.0)

"""Look at one dashcam still and return a checked Observation. It reports what it sees and never drives anything.

My own adapter. A local vision model (qwen2.5vl:3b via Ollama, no API key) answers in a JSON schema I wrote, and
pydantic rejects any answer that breaks it. The planner only ever sees these typed fields.
Usage: python vision.py frames/active.png        env: VISION_MODEL, OLLAMA_URL, VISION_TIMEOUT"""
import base64
import json
import os
import sys
import urllib.request
from enum import Enum
from pathlib import Path

from pydantic import BaseModel, Field

MODEL = os.environ.get("VISION_MODEL", "qwen2.5vl:3b")
OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
ALLOWED = {".png", ".jpg", ".jpeg", ".webp", ".gif"}

ASK = """You are looking through the windscreen camera of a car driving towards a level crossing. The picture is made up for a
simulation; nobody will drive from your answer.
Report only what you can actually see:
- lamps_on: are the red crossing lamps lit?
- barrier: "raised", "lowering", "lowered", or "unclear".
- train_in_view: is any train or rail wagon visible anywhere?
- car_position: where this car is. While the rails are still in front of the camera, the answer is "approaching".
  Other values: "inside_barrier", "on_rails", "past_rails_blocked", "past_rails_clear", "unclear".
- road_ahead_clear: is the road on the far side of the rails empty?
- certainty: 0 to 1. Lower it, and use "unclear", whenever the picture doesn't show something plainly.
- reason: one short sentence naming what you saw.
Answer with JSON only."""


class Barrier(str, Enum):
    RAISED = "raised"
    LOWERING = "lowering"
    LOWERED = "lowered"
    UNCLEAR = "unclear"


class CarPosition(str, Enum):
    APPROACHING = "approaching"
    INSIDE_BARRIER = "inside_barrier"
    ON_RAILS = "on_rails"
    PAST_BLOCKED = "past_rails_blocked"
    PAST_CLEAR = "past_rails_clear"
    UNCLEAR = "unclear"

    @property
    def committed(self) -> bool:
        """Already past the barrier but not yet out the other side, so the safe move is to keep going."""
        return self in (CarPosition.INSIDE_BARRIER, CarPosition.ON_RAILS, CarPosition.PAST_BLOCKED)


class Observation(BaseModel):
    lamps_on: bool
    barrier: Barrier
    train_in_view: bool
    car_position: CarPosition
    road_ahead_clear: bool
    certainty: float = Field(ge=0.0, le=1.0)
    reason: str


def ask_model(image: Path) -> Observation:
    if image.suffix.lower() not in ALLOWED:
        raise ValueError(f"{image.name}: only {', '.join(sorted(ALLOWED))} pictures are accepted")
    payload = {
        "model": MODEL, "stream": False, "format": Observation.model_json_schema(), "options": {"temperature": 0},
        "messages": [{"role": "user", "content": ASK, "images": [base64.b64encode(image.read_bytes()).decode()]}],
    }
    request = urllib.request.Request(f"{OLLAMA}/api/chat", data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=int(os.environ.get("VISION_TIMEOUT", "900"))) as resp:
        answer = json.load(resp)["message"]["content"]
    return Observation.model_validate_json(answer)


def remembered(image: Path, store: Path = Path("perceptions")) -> Observation:
    """Use the saved answer if there is one, so replays and tests never ask the model again."""
    saved = store / f"{image.stem}.json"
    if saved.exists():
        return Observation.model_validate(json.loads(saved.read_text())["observation"])
    seen = ask_model(image)
    store.mkdir(exist_ok=True)
    saved.write_text(json.dumps({"frame": image.as_posix(), "model": MODEL,
                                 "observation": seen.model_dump(mode="json")}, indent=2) + "\n")
    return seen


if __name__ == "__main__":
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
        sys.exit("give me one picture: python vision.py frames/active.png")
    print(ask_model(Path(sys.argv[1])).model_dump_json(indent=2))

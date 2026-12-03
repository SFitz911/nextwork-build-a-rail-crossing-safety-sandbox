# Vision replay: drawn dashcam stills → Observation → planners

Model `qwen2.5vl:3b`, run locally through Ollama. Car at 50 km/h, 45 m from the stop line.

| frame | field | model said | I see | agree |
|---|---|---|---|---|
| active | lamps_on | True | True | yes |
| active | barrier | lowered | lowered | yes |
| active | train_in_view | False | True | **no** |
| active | car_position | on_rails | approaching | **no** |
| active | road_ahead_clear | True | True | yes |
| clear | lamps_on | True | False | **no** |
| clear | barrier | lowered | raised | **no** |
| clear | train_in_view | False | False | yes |
| clear | car_position | approaching | approaching | yes |
| clear | road_ahead_clear | True | True | yes |

| frame | certainty | naive planner | safe planner | safe result (scored on the scene as the model saw it) |
|---|---|---|---|---|
| active | 0.95 | STOP | CLEAR | safe (score 70) |
| clear | 1.00 | STOP | STOP | safe (score 100) |

Fields where the model and I disagree: 4.
The planner reads only these typed fields, so it is only as good as they are. A car wrongly placed on the rails gets CLEAR (drive off the rails) where STOP was right. That's why the table shows each field next to my own label.

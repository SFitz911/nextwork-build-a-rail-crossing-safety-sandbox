# Rail-crossing safety report (fictional sandbox)

| Scene | Naive | Score | Safe | Score |
|---|---|---|---|---|
| late_activation | CLEAR | 70 | CLEAR | 70 |
| traffic_blockage | CLEAR (in zone!) | 0 | STOP | 100 |
| low_confidence_weather | CLEAR | 40 | STOP | 100 |
| reconstruction_A | STOP | 100 | STOP | 100 |
| reconstruction_B | STOP (in zone!) | 0 | CLEAR | 70 |

Naive total: 210 / Safe total: 440

## Speed x deceleration sweep (active signal, 30 m from the line)

| km/h | 2.0 m/s2 | 3.0 m/s2 | 4.0 m/s2 | 5.0 m/s2 | 6.0 m/s2 |
|---|---|---|---|---|---|
| 20 | STOP | STOP | STOP | STOP | STOP |
| 30 | STOP | STOP | STOP | STOP | STOP |
| 40 | CLEAR | STOP | STOP | STOP | STOP |
| 50 | CLEAR | CLEAR | CLEAR | STOP | STOP |
| 60 | CLEAR | CLEAR | CLEAR | CLEAR | CLEAR |
| 70 | CLEAR | CLEAR | CLEAR | CLEAR | CLEAR |
| 80 | CLEAR | CLEAR | CLEAR | CLEAR | CLEAR |
| 90 | CLEAR | CLEAR | CLEAR | CLEAR | CLEAR |
| 100 | CLEAR | CLEAR | CLEAR | CLEAR | CLEAR |

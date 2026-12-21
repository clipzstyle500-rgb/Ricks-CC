# Pass 36: how many people (and cars) per scene

## Ricks: counted by eye
I counted all 380 Ricks shots by eye, including tiny background people. Data: `crowd_count_ricks.csv`.

An automatic head detector was tried first (`scripts/crowd_count.py`). It was too wrong (3 found in a crowd of about 25), so its numbers are not used.

| People in the shot | Share of shots |
|---|---|
| 0 (object, place, close-up of a thing) | 25.5% |
| 1 | 45.3% |
| 2 | 16.6% |
| 3-5 | 8.7% |
| 6-20 | 2.4% |
| 21+ | 1.6% |

So 70% of Ricks shots show 1-5 people, and only 4% show more than 5.

The 15 busy shots all come from places or stories that are busy:
- The Cart army: 100-200 soldiers at 3%, 65%, 67% and 92% of the video, and 6-15 soldiers at 33-58%.
- "Half the town" in a garden: 25 people at 65% of the video.
- The roller-coaster grand-opening queue: 8-9 people at 50% of the video.

11 of the 14 videos never show more than 5 people at once.

Crowds appear in the middle and later part as a scale reveal ("everyone came"). The hook shot is usually 1 person (53%) or no person (25%).

Roads in Ricks show 1-3 vehicles per shot (rural roads and the western town). The large train station shot (Railroads) shows only 1-4 people.

## What I built (the user's numbers)
- **Beach:** 36 people having fun (waving, arms up, walking, talking, kids) plus 6 curious people on the seabed and Rio, about 43 in all. In the "everyone runs" shot, 32 people run. Close shots (E1, E4) still show only a few people near the camera, like Ricks.
- **Station:** 20 people waiting (idle, on the phone, talking, walking) plus 6 placed by hand, so 26 in all, spread along the platform.
- **Main road:** 9 vehicles: the hero coupe, blue, white, green and yellow cars, a bus, a van, a scooter and 2 bikes. There are 8 people plus Rio. Vehicles are turned 3/4 toward the camera so they read clearly, and each has a soft shadow pad. There are no words or logos on them.

Tools: `crowd_kit.py` (`crowd()` places people with a minimum gap, away from the hero and the camera; vehicle sprites; `along()` places a vehicle).

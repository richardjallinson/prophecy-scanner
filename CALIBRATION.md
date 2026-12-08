# Covenant Meter calibration rules

The needle is never set by hand. Every scan sets it from the news, or the lack of news, using these rules. The reading is the % lean toward the 2027 window (Aug 14–30, 2027); 100 minus it is the lean toward 2028 (Sep 2–18, 2028). Always keep it between 0 and 100.

## 1. News (every scan)
- One factor clearly shifting: 1–2 points in that direction.
- A major event (a signed agreement, a government forming or falling): 5 or more points.
- Rumours, single-source or partisan reports: no move.
- Factors: Saudi talks, Board of Peace / Gaza, Iran, Israeli coalition talks, US political clock.

## 2. Dated checkpoints (checkpoints.json)
- Each checkpoint is an event that should happen by its "due" date if 2027 is the window.
- When a scan finds reporting that a checkpoint's "met_if" is satisfied, set its status to "met" and add "met_on" (YYYY-MM-DD). Meeting a checkpoint adds no extra points (the news itself already moved the needle under rule 1).
- The MORNING scan only: for every checkpoint still "upcoming" whose due date is before today (Eastern Time), set status "missed" and "missed_on", and move the needle toward 2028 by its "points". Say so in the reason, e.g. "Checkpoint missed: Saudi–Israel formal talks by Mar 31 (−5)."

## 3. Time pressure (MORNING scan on Mondays only)
- If no factor moved toward 2027 in the past 7 days, move the needle toward 2028 by the weekly drift:
  - until Mar 31, 2027: 1 point
  - Apr 1 – Jun 30, 2027: 2 points
  - Jul 1 – Aug 13, 2027: 3 points
- Say so in the reason, e.g. "Time drift: no movement toward 2027 this week (−1)."

## 4. Lock after the 2027 window
- After Aug 30, 2027: if no qualifying covenant was confirmed in Aug 14–30, 2027, set the reading to 0 (fully toward 2028), set the "window-2027" checkpoint to "missed", and keep it at 0 from then on. Reason: "2027 window passed without a qualifying covenant; meter locked to 2028."

## Saving
- Any scan that changes checkpoints.json commits it along with its other files.

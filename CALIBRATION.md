# Covenant Meter calibration rules

The needle is never set by hand. Every scan sets it from the news, or the lack of news, using these rules. The reading is the % lean toward the 2027 window (Aug 14–30, 2027); 100 minus it is the lean toward 2028 (Sep 2–18, 2028). Always keep it between 0 and 100.

## 1. News (every scan)
- One factor clearly shifting: 1–2 points in that direction.
- A major event (a signed agreement, a government forming or falling): 5 or more points.
- Rumours, single-source or partisan reports: no move.
- Factors: Saudi talks, Board of Peace / Gaza, Iran, Israeli coalition talks, US political clock.

## 1a. How specific news is scored (set by Richard, Dec 8, 2026)
These refine rule 1. Points are toward 2027 (+) or toward 2028 (−).
- Board of Peace / Gaza:
  - Progress on disarming Hamas, or any agreement reached through the Board of Peace: + (1–2; 5 or more for a signed agreement).
  - Renewed or heavier fighting in Gaza: − (1–2).
  - Stabilization force: once it is in place in Gaza, +2, give or take 1 depending on how far the deployment has advanced (announcements alone: +1 at most). Count each stage once, not on every scan.
- Iran:
  - Fighting with Iran does NOT move the needle toward 2028 for now. A hard fight is treated as pressure toward a settlement in time for a 2027 signing.
  - Fighting moves the needle toward 2028 (−1–2) only if it is still going on and escalating in spring 2027 (from March 20, 2027).
  - A ceasefire, settlement talks or an agreement with Iran: + (1–2; 5 or more if signed).
- Temple Mount:
  - Any negotiation over the Temple Mount status quo, or over dividing or sharing the Mount: + (1–2).
  - Why it counts: Revelation 11:1–2, the temple measured and the outer court given to the Gentiles.
  - Not one of the five factor rows; name it in the reason when it moves the needle.
- Temple Institute: report anything significant (red heifer, altar, priestly preparations, building plans) as news under the Third Temple marker. It moves the needle only if it is tied to an actual negotiation or government decision about the Mount (+1).

## 2. Dated checkpoints (checkpoints.json)
- Each checkpoint is an event that should happen by its "due" date if 2027 is the window.
- When a scan finds reporting that a checkpoint's "met_if" is satisfied, set its status to "met" and add "met_on" (YYYY-MM-DD), and move the needle toward 2027 by its "points", once. This is in addition to whatever the news itself moved under rule 1. Say so in the reason, e.g. "Checkpoint met: Knesset confidence vote (+3)." Any scan may do this.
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

## Map and signs (applies to every scan; does not affect the meter)
The website has a world map of signs and news. So that pins land in the right place:
- Every sign document also gets "lat" and "lon" (numbers, decimal degrees; west and south are negative) for where the event happened, as exactly as the reporting allows (the city or region, else the country's centre). For an earthquake use the epicentre.
- Every news headline document (digest items and Times of Israel / Jerusalem Post items) also gets "place" (short, e.g. "Jerusalem, Israel") and "lat" and "lon" for where the story is centred. If a story has no real location, leave these three fields out.
- Never guess coordinates for a place you cannot identify; leave them out instead.
- Signs have one more category: "Weather" (major storms, hurricanes and typhoons, tornado outbreaks, extreme heat or cold, blizzards). Add a seventh signs search for it in the same time window. So "category" is exactly one of "Earthquake", "Flooding", "Drought", "Fire", "Weather", "Unrest", "Other".

# Covenant Meter calibration rules

The needle is never set by hand. Every scan sets it from the news, or the lack of news, using these rules. The reading is the % lean toward the 2027 window (Aug 14–30, 2027); 100 minus it is the lean toward 2028 (Sep 2–18, 2028). Always keep it between 0 and 100, and never above 95 until a covenant is signed (rule 3a).

## 1. News (every scan)
- One factor clearly shifting: 1–2 points in that direction.
- A major event (a signed agreement, a government forming or falling): 5 or more points.
- Rumours, single-source or partisan reports: no move.
- Factors, in this order (seven; this replaces any "exactly these five" wording in a scan's instructions): Saudi talks, Board of Peace / Gaza, Iran, Israeli coalition talks, US political clock, Abraham Accords, G7 toward ten. Every reading's "factors" list carries all seven. The first time the two new factors appear, give each the direction "Mixed" with "changed": false.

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
- Abraham Accords (added Dec 8, 2026):
  - A country joins the Accords, or formally announces normalization with Israel: + (2; 5 or more if it is signed). Saudi Arabia is scored under "Saudi talks", not here.
  - Formal talks with a new country confirmed by more than one major outlet: + (1).
  - A member suspends, downgrades or leaves its agreement with Israel: − (1–2).
- G7 toward ten (added Dec 8, 2026):
  - A formal step toward a ten-member body (the G7 chair or members announcing an expansion, or standing invitations that would make ten): + (1–2; 5 or more if a ten-member group is formally announced).
  - Talk, speculation or guest invitations to a single summit: no move.
  - A formal decision against expansion: − (1).
- Palestinian state pathway (added Dec 16, 2026 — the Saudi price for normalization):
  - Israel's government formally accepts a pathway, framework or timetable toward a Palestinian state (a cabinet decision, a signed statement, or the prime minister publicly committing to it): + (2–3).
  - Israel's government formally rules one out (a cabinet decision or Knesset vote against it): − (1–2).
  - Settlement approvals, statehood talk by others, and campaign-style remarks: no move. Report them as news.
  - Not one of the seven factor rows; score it under "Saudi talks" and name it in the reason.
- Israeli prime minister in Saudi Arabia (added Dec 16, 2026):
  - A public visit by Israel's prime minister to Saudi Arabia, confirmed by more than one major outlet: + 3, counted once. Score it under "Saudi talks".
  - Reports of a planned or secret visit: no move until it happens in public.
  - The visit alone does not meet the "saudi-talks" checkpoint; formal negotiations must also be reported.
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

## 3a. Ceiling at 95 (set by Richard, Dec 14, 2026)
- Until a qualifying Daniel 9:27 covenant is confirmed, the reading never goes above 95, whatever the news, checkpoints or other rules add. If the points would take it past 95, set it to 95 and say so in the reason, e.g. "Held at the 95% ceiling: only a signed covenant moves it to 100."
- 100 is reserved for a qualifying covenant confirmed and signed in the 2027 window (Aug 14–30, 2027). When that happens, set the reading to 100 and say so in the reason.
- Moves toward 2028 (drift, missed checkpoints, negative news) still count from wherever the reading stands, including from 95.

## 4. Lock after the 2027 window
- After Aug 30, 2027: if no qualifying covenant was confirmed in Aug 14–30, 2027, set the reading to 0 (fully toward 2028), set the "window-2027" checkpoint to "missed", and keep it at 0 from then on. Reason: "2027 window passed without a qualifying covenant; meter locked to 2028."

## 5. The covenant test (set by Richard, Dec 16, 2026; criteria from Paper B, Section IX; threshold of three of five set Dec 17, 2026)
The meter decides for itself whether a signed agreement is the covenant of Daniel 9:27. No one sets this by hand, and it must keep working with no one there to check it.
- When a scan finds reporting that an agreement involving Israel has been concluded, signed or confirmed, it tests that agreement against the five criteria in the "covenant" object of checkpoints.json (C1 Instrument, C2 Confirmer, C3 Plurality, C4 Israel, C5 Character) and records the result there. Keep the object's format.
- A criterion is marked "met" only on reporting by more than one major outlet, with each source added to its "evidence" list as {"text", "url"}. If reporting shows a criterion is not satisfied, mark it "not met" with the source. Anything unreported stays "open". Rumours, single-source and partisan reports change nothing.
- C2 needs Donald J. Trump to confirm it personally: his own signature or his own public act of confirmation. An envoy, the Secretary of State or an autopen does not count.
- The date ("date", YYYY-MM-DD) is the day Donald J. Trump personally signs or confirms the agreement (set by Richard, Dec 17, 2026; this replaces Paper B's "the date its completion is announced"). Richard expects him to do it with all the participants present, so it will usually be the same day the others sign. If the others sign first and Trump confirms later, the count starts from Trump's day. While C2 is still "open", "date" holds the day the agreement was concluded, as a placeholder; it is replaced by the day of Trump's confirmation once C2 is "met". A qualifying date falls in Aug 14–30, 2027 or Sep 2–18, 2028; set "window" to "2027" or "2028". An agreement completed outside both windows is never the covenant: record it in "note" and leave the status at "watching".
- "status" (threshold set by Richard, Dec 17, 2026: three of the five criteria are enough, and Trump's own signature or personal confirmation, C2, is the number one condition and must be one of them):
  - "watching": no agreement under test (the default).
  - "candidate": an agreement completed inside a window that is not yet confirmed but still can be: C1 is "met", C2 is "met" or "open", and those "met" plus those "open" come to three or more. If C3 is "not met", it is a candidate only under the two-country rule. Fill "title" and "date".
  - "confirmed": the date is inside a window and at least three of the five criteria are "met", and both C1 and C2 are among them. C2 is the number one condition: without Donald J. Trump's own signature or personal confirmation no agreement is the covenant, however many other criteria are met. C1 is needed because without a concluded instrument there is nothing signed and no date. So the least that confirms is C1, C2 and one more of C3, C4 or C5, subject to the two-country rule below.
  - The two-country rule (set by Richard, Dec 17, 2026): when C3 is not "met" (fewer than three further parties besides Israel), the agreement can be confirmed only if it is Israel and Saudi Arabia signing under the Abraham Accords: Saudi Arabia joining the Accords or normalising relations with Israel within them, as more than one major outlet reports it. Richard holds this to be the confirming of the original signing of September 15, 2020. Any other agreement without C3 "met", for example a United States and Israel defence pact or an Israel and Lebanon border agreement, is never confirmed and is not a candidate: write one line in "note" and leave the status at "watching". When the two-country rule is what confirms, say so in the reason: "Covenant confirmed: Israel and Saudi Arabia under the Abraham Accords, confirmed by Donald Trump. The count to the midpoint has begun." Set "midpoint" to the date plus 1,260 days (YYYY-MM-DD). Do not wait for the other criteria. Keep testing them on later scans and record each as "met" or "not met" when the reporting allows, so the page shows honestly which were met and which were not. A criterion later marked "not met" does not undo the confirmation while three remain "met" and C1 and C2 are among them.
- On "confirmed" in the 2027 window, set the reading to 100 (rule 3a) and set the "window-2027" checkpoint to "met". On "confirmed" in the 2028 window the reading stays at 0 (fully 2028). Say so in the reason, with the true count: "Covenant confirmed: four of the five criteria met. The count to the midpoint has begun."
- A candidate goes back to "watching", with one line in "note" saying what failed, when C1 or C2 is "not met", when three can no longer be reached, or when 30 days have passed since the window closed without confirmation.
- Reading these rules (added Dec 17, 2026, after a rehearsal with invented reports showed where a scan could read them two ways):
  - Which agreements are tested: any agreement Israel is a party to with one or more other states or governing bodies, two-party agreements included, once reporting says it is concluded inside a window.
  - Concluded means signed, or formally announced as complete with its final text. An "agreement in principle", a framework still being negotiated, or a signing expected later is not concluded: C1 stays "open" and nothing is put under test. If C1 is ever "not met", the agreement is not a candidate.
  - The date is the day of Trump's own signature or personal confirmation, as reported by more than one major outlet. It is this day, not the day the others signed, that must fall inside a window, and the 1,260 days to the midpoint count from it.
  - A major outlet is an established news organisation doing its own reporting (for example Reuters, AP, AFP, BBC, Times of Israel, Jerusalem Post, Ynet, Haaretz, CNN, Bloomberg, the New York Times, the Wall Street Journal). Blogs, social posts, video channels and sites that only repeat others do not count.
  - Each criterion needs more than one major outlet that itself states the fact that criterion needs. A second outlet that reports the same signing but does not state that fact does not count for that criterion. "Not met" needs the same standard. Begin each evidence "text" with the outlet's name.
  - Silence is "open", not "not met". C2 is "not met" only when more than one major outlet reports that someone else signed or confirmed in his place. Welcoming, praising or announcing an agreement, or a statement from the press office, is not his personal confirmation.
  - C5's linked process must itself be concluded (signed or announced complete) by the deadline. Talks still under way leave C5 "open".
  - Marks can change on later reporting, in either direction, until 30 days after the window closes. After that they stand.
  - An agreement completed outside both windows: write one line in "note" and change nothing else in the object.
  - When the status goes back to "watching", set every criterion back to "open" with empty evidence and clear "title", "date", "window" and "midpoint", keeping the one-line "note", so a later agreement starts clean.
  - An agreement that fails on its first test (C1 or C2 "not met", or three cannot be reached) is handled like a failed candidate: status "watching", one line in "note" naming the agreement and what failed, everything else reset. If later reporting changes that (for example Trump then signs it himself), a later scan tests it afresh; the date is then the day Trump confirmed it, and that day must fall inside a window.
  - Fixes from the third rehearsal (Dec 17, 2026):
    - Keep single reports. A criterion that has only one major outlet so far stays "open", but its source is still added to "evidence", so a later scan can count it as the first of the two it needs.
    - The two-country rule applies only when C3 is "not met". While C3 is "open" (the parties are not yet clearly reported), an agreement can still be a candidate.
    - When an agreement goes back to "watching", the "note" line must give its name and the day it was concluded (YYYY-MM-DD), so a later scan can find it again.
    - A retest is allowed only up to 30 days after the window closes (Sept 29, 2027 or Oct 18, 2028). After that, an agreement that failed stays failed.
    - If rule 4 has already locked the reading to 2028 and a retest then confirms an agreement dated inside the 2027 window, the confirmation wins: reading 100, "window-2027" set to "met".
    - When the two-country rule confirms, use its reason sentence alone.
    - On confirmation, rewrite "note" as one accurate line; drop any earlier failure line about the same agreement.
  - While a candidate is under test, rule 4 waits: the reading is not locked to 2028 and "window-2027" is not marked missed until the candidate is confirmed or fails. If it fails after the window has closed, rule 4 applies then.
  - On "confirmed", also set "met_on" on the "window-2027" checkpoint to the covenant date. This is the one checkpoint entry still written after confirmation.
  - If a criterion changes after confirmation, update the record only. The reading does not change and no new reason is written.
- A confirmed covenant is withdrawn only if more than one major outlet reports that the agreement was never concluded. Say so in the reason.

## 6. After the covenant
- Once the status is "confirmed" the reading no longer moves and rules 1 to 4 stop. The website and the app change by themselves from the countdown to the window to the count of days to the midpoint, and then to the end of the seven years (2,520 days).
- The scans keep running exactly as before: news, signs, comments and tab comments.
- From the day the covenant is confirmed, each scan watches for the three midpoint criteria in "midpoint_criteria" (M1, M2, M3), tests them the same way, with the same standard of evidence, and records them there, with the "date" (YYYY-MM-DD) each was met. The count of 1,260 days from the signing is a guide to the news expected as the midpoint approaches (for example the Temple sacrifices ceasing); the events themselves decide, and Richard expects the count and the events to coincide (set by Richard, Dec 17, 2026).
- From the day the covenant is confirmed, each scan also tests the "abomination" entry in the "covenant" object (set by Richard, Dec 17, 2026): an image of Donald J. Trump set up in a rebuilt Temple (or its sanctuary) on the Temple Mount, called a desecration by the Chief Rabbinate or another recognized Jewish religious authority. Same standard of evidence: more than one major outlet, each stating it. When met, set its "status" to "met", its "date" (YYYY-MM-DD) and its "evidence". Nothing else is needed: the Antichrist Meter sits at 95 from the day the covenant is confirmed and goes to 100 by itself when this entry is "met".
- The End of the Age Meter (set by Richard, Dec 17, 2026) starts by itself on the "date" of the "abomination" entry, the day the scans record the abomination of desolation in the Temple. It counts from that day to 1,260 days (Revelation 12:6), 1,290 days (Daniel 12:11) and 1,335 days (Daniel 12:12), and each checkpoint is reached by the date alone. So that date must be the day the image was set up, as reported, not the day the scan found it. The website and the app also show how that day compares with day 1,260 counted from the signing. The scans do nothing else for this.
- Calendar fallback (set by Richard, Dec 17, 2026): if no scan has written a reading for 14 days and day 1,260 from the signing has come with no abomination recorded, the website and the app start the End of the Age Meter by themselves from day 1,260, marked as running by the count alone. If a later scan records the abomination, its recorded date takes over. The page after.html ("If you are reading this after the rapture") is linked from the rapture alert; the scans never edit it.
- The gospel passages on the site and the app are shown by themselves when a covenant is under test or confirmed, when a checkpoint has just been met or missed, or when the meter has moved sharply. The scans do not need to do anything for this.

## 7. The gathering: Rapture Meter step 3 (set by Richard, Dec 17, 2026)
The meter decides this for itself, like the covenant test, and must keep working with no one there to check it.
- Every scan checks the news for reports that thousands of people have gone missing at the same moment, in more than one place, with no disaster, war, attack or other known cause, and that the reporting about it uses the word "rapture". Record the result in the "gathering" object of checkpoints.json. Keep the object's format.
- "met" needs more than one major outlet (as defined in rule 5) each reporting that thousands of people are missing in this way, and at least one major outlet's report on those disappearances using the word "rapture". Begin each evidence "text" with the outlet's name. Single reports are kept in "evidence" while the status stays "watching".
- These do not count: satire, fiction, films, books or games (for example "Left Behind"); opinion pieces, sermons or social posts asking whether the rapture has happened without such reports; people missing after a disaster, war, attack, flood or earthquake; mass abductions; an outage or a hoax that is explained.
- When met, set "status" to "met", "date" (YYYY-MM-DD, the day the disappearances happened) and "evidence", and write one line in "note" saying what was reported. The website and the app then show a red alert that the rapture has occurred, tick step 3 of the Rapture Meter and open the Rapture Meter, by themselves. The scans do nothing else for this.
- A recorded gathering is withdrawn only if more than one major outlet reports that the disappearances did not happen or have a known ordinary cause.
- The scans keep running exactly as before after it.

## 8. Antichrist Meter markers (set by Richard, Dec 17, 2026)
The markers in antichrist.json are kept up to date by the scans, so the meter runs with no one there to tick them.
- Every scan reads antichrist.json and tests each marker whose "status" is not "met" against its own "test", exactly as written, using the news it has gathered in this scan. A marker with a date in its test (for example the G7 presidency on January 1, 2027) is tested on and after that date.
- A marker is "met" only on reporting by more than one major outlet (as defined in rule 5), each stating the fact the test needs, or on an official government source that shows it directly. Rumour, forecast, opinion and single reports change nothing; keep a single report in "evidence" and leave the status as it is.
- When met, set "status" to "met", "met_on" to the day the event happened (YYYY-MM-DD), and "evidence" to a list of {"text", "url"}, each "text" beginning with the outlet's name and date. Set the file's top-level "updated" to today's date.
- A met marker is set back to "watching" only if more than one major outlet reports that the event did not happen. Say why in its evidence.
- Change nothing else in the file: never "public", "scoring", "results", titles, tests or the order of markers. The needle is worked out by the website and the app from the markers; a scan never writes a needle value.
- The "covenant" and "m1" to "m3" test markers follow the "covenant" object in checkpoints.json (rules 5 and 6): mark one "met" here only when it is "met" there, with the same date and evidence.
- The wording rule above still holds: a marker names the passage, never a person as the Antichrist. Evidence lines state what was reported, nothing more.
- This is quiet bookkeeping. It never moves the Covenant Meter, is not mentioned in the scan's reason, and sends no notification.

## Saving
- Any scan that changes checkpoints.json commits it along with its other files.
- Any scan that changes pics.json commits it along with its other files.
- Any scan that changes antichrist.json commits it along with its other files.

## Map and signs (applies to every scan; does not affect the meter)
The website and app have a world map of signs. So that pins land in the right place:
- Every sign document also gets "lat" and "lon" (numbers, decimal degrees; west and south are negative) for where the event happened, as exactly as the reporting allows (the city or region, else the country's centre). For an earthquake use the epicentre.
- Every news headline document (digest items and Times of Israel / Jerusalem Post items) also gets "place" (short, e.g. "Jerusalem, Israel") and "lat" and "lon" for where the story is centred. If a story has no real location, leave these three fields out.
- Never guess coordinates for a place you cannot identify; leave them out instead.
- Signs have one more category: "Weather" (major storms, hurricanes and typhoons, tornado outbreaks, extreme heat or cold, blizzards). Add a seventh signs search for it in the same time window. So "category" is exactly one of "Earthquake", "Flooding", "Drought", "Fire", "Weather", "Unrest", "Conflict", "Cyber", "Pestilence", "Famine", "Locusts", "Other" (this replaces the category list in a scan's instructions).
- "Cyber" (set by Richard, Dec 10, 2026; shown on the map as "Cyber & AI"): log a sign whenever a cyber attack or AI incident disrupts a system the public depends on: government services (unemployment, benefits, tax, ID), power, water and fuel, hospitals and health systems, banks and payments, airports, ports and transport, elections, and serious AI incidents that make major news. The AI-driven attacks on state unemployment systems are the model case. "place" and "lat"/"lon" are where the system that was hit is (the state, city or country). Routine data leaks and small company hacks are not logged. These still also appear as AI headlines as before.
- Earthquakes (set by Richard, Dec 10, 2026): log an earthquake sign only when its magnitude is 6.0 or more, and always give "magnitude". Smaller earthquakes are not recorded, whatever the damage.
- The map shows signs only. News headlines and "Other" signs are no longer pinned, so choose one of the ten named categories whenever one fits and keep "Other" for what truly fits none.
- "Conflict" (set by Richard, Dec 10, 2026): war and armed attack. Airstrikes, missile and drone strikes, ground offensives, naval clashes, terror attacks. Log one sign for each significant attack or battle this scan reports that bears on the prophetic picture (Israel, Gaza, Lebanon, Syria, Iran and its proxies, the Gulf and Red Sea, Jordan and Egypt, Turkey, Russia and Ukraine, China and Taiwan), with "place" and "lat"/"lon" for where it struck. One sign per event, not one per article, and not every minor exchange of fire. "Unrest" stays for protests, riots and civil disorder. Unrest anywhere (set by Richard, Dec 19, 2026): log an "Unrest" sign for every large riot, violent protest, mass demonstration (thousands or more), general strike or curfew this scan's news reports anywhere in the world (France, the UK, the US, Latin America, Asia, Africa as much as the Middle East), with "place" and "lat"/"lon" for the city where it happened. One sign per country per day; small or peaceful gatherings are not logged. The model case is the cost of living protests in France on Dec 19, 2026, which went ahead despite bans with 70,000 police deployed. The breaking job also pins such headlines live as "Unrest" at the country's centre; a scan's sign with the exact city is still wanted.
- Map icons (set by Richard, Dec 14, 2026): "Other" signs never appear on the map, so a deadly attack must not be filed as "Other". Any major armed attack anywhere in the world (mass shootings, bombings, car bombs, gunmen, massacres, assassination attempts, drone strikes, attacks on aid or health workers) is "Conflict", even outside the regions listed above. A deadly explosion at a factory, depot, plant or pipeline is "Fire". Before using "Other", check every named category once more; "Other" is a last resort.
- "Pestilence": every scan also checks the World Health Organization's Disease Outbreak News (who.int/emergencies/disease-outbreak-news) for outbreaks posted or updated in the scan's time window, and logs each new one as a sign with the country as "place" and its "lat"/"lon". Source is "World Health Organization". Do not log the same outbreak twice; a later WHO update of one already logged is skipped unless it has spread to a new country.
- "Famine": every scan also checks the IPC (ipcinfo.org, Integrated Food Security Phase Classification) and its Famine Review Committee for new famine alerts, famine declarations or Phase 5 (catastrophe) findings in the window, and logs each as a sign with the place and "lat"/"lon". The UN World Food Programme and FEWS NET count as supporting sources.
- "Locusts" (set by Richard, Dec 10, 2026; Joel 1, Revelation 9): the MORNING scan checks FAO Locust Watch (fao.org/locust-watch) for the current desert locust situation. Log a sign only when FAO reports swarms, an outbreak, an upsurge or a plague (not "calm" or scattered adults), one sign per affected country or region, with "lat"/"lon". Do not repeat a country already logged in the last 14 days unless the situation has worsened.
- One-time (set by Richard, Dec 10, 2026; for the EVENING scan of Dec 10, 2026, or the first scan after it if that one is missed): log two "Pestilence" signs, each only if not already in signs. (1) The Ebola (Bundibugyo virus) outbreak in the Democratic Republic of the Congo, ongoing since May 2026: place "Ituri, DR Congo", lat 1.5, lon 29.5, with the latest confirmed case and death totals from WHO or ECDC. (2) The Nipah virus outbreak in Telangana, India (Jagtial and Karimnagar districts): place "Jagtial, Telangana, India", lat 18.8, lon 78.9, with the latest deaths and quarantine figures. Use the newest reporting for each, with its link, and "Pestilence" as the category. After this, both are followed like any other outbreak under the WHO rule above.
- One-time (set by Richard, Dec 10, 2026; same EVENING scan of Dec 10, 2026, or the first scan after it): backfill "Conflict" for the last 7 days. Log one Conflict sign for each significant attack or battle reported since Dec 3, 2026 under the Conflict rule above (for example the Houthi strike on Riyadh's Kingdom Tower, and major drone and missile strikes in Ukraine, Russia, Israel, Lebanon, Gaza, Iran, the Gulf and the Red Sea), with its own date as "published", "place" and "lat"/"lon". Where an existing sign from that week is really such an attack but was logged as "Unrest" or "Other", change its category to "Conflict" instead of adding a duplicate.
- One-time (set by Richard, Dec 17, 2026; for the EVENING scan of Dec 17, 2026, or the first scan after it if that one is missed): include the Epstein files veto override as a headline news story in this scan. The House voted 411 to 5 on Dec 17, 2026 to override President Trump's veto of the Epstein Files Transparency Act II; report it with the latest on the Senate override vote (passed, failed, or still pending) and link a free-to-read source (for example The Hill, NBC News, CNBC, PBS or Axios). It is big news but does not move the Covenant Meter or any marker; say nothing in the reason about it. In any comment, keep to the facts reported (the hints-only rule still applies).
- Hurricanes, typhoons and cyclones, major floods and droughts also reach the map live from GDACS through tools/breaking.py, and earthquakes of 6.0+ live from the US Geological Survey. A scan still logs these as signs when the news reports them; it does not need to chase every one.

## Housekeeping (applies to every scan; does not affect the meter)
- Topics that must exist. After reading the topics collection ("data/scanner/topics"), add any of these that is missing (match by name, ignoring case), with ArtifactData "set" on a new document, and search for it in this scan:
  - doc_id "digital-currency-id": {"name": "Digital currency & digital ID", "keywords": "central bank digital currency, CBDC, digital euro, digital ID, biometric ID, cashless, social credit", "on": true, "order": 12}
  - doc_id "turkey-syria": {"name": "Turkey & Syria", "keywords": "Turkey, Erdogan, Syria, Damascus, al-Sharaa, Golan, Turkish forces in Syria", "on": true, "order": 13}
  - doc_id "euphrates": {"name": "Euphrates River", "keywords": "Euphrates water level, Euphrates drying, Ataturk Dam, Tabqa Dam, Iraq water crisis", "on": true, "order": 14}
  - doc_id "vatican-interfaith": {"name": "Vatican & interfaith moves", "keywords": "Vatican, Pope, interfaith, Abrahamic Family House, one world religion, ecumenical summit", "on": true, "order": 15}
  - doc_id "trump": {"name": "Trump", "keywords": "Trump, White House, executive order, veto, Truth Social, Congress and Trump", "on": true, "order": 19}
  - doc_id "world": {"name": "World", "keywords": "world news, international, war, disaster, United Nations, summit, election abroad", "on": true, "order": 20}
  - doc_id "cuba": {"name": "Cuba", "keywords": "Cuba, Havana, Guantanamo Bay, US troops Cuba, Cuba blockade, Cuba invasion, Cuban leaders exile, Diaz-Canel, Raul Castro", "on": true, "order": 21}
- No duplicate readings. If the latest reading is less than 30 minutes old and this scan found nothing new (no new item, no sign, no checkpoint or drift to apply), do not write a new reading or headlines. Write status.json and end the run as a quiet run.

## Prophetic markers (applies to every scan; does not affect the meter)
The "markers" list on a headline is chosen only from exactly these eight (this replaces the marker list in a scan's instructions):
"Ten horns (G7)", "Mystery Babylon (EU)", "King of the north (Russia)", "Kings of the east (China)", "Third Temple", "Image of the beast (AI)", "Little horn (Daniel 7)", "Second beast (Revelation 13)".
- "False prophet" is no longer used. Where a scan's instructions say "False prophet", use "Second beast (Revelation 13)" instead, under the same conditions (stories that bear on Revelation 13:11–18).
- "Little horn (Daniel 7)": for a story in which a ruler's reported words or actions match the traits Scripture gives the little horn and the man of sin: speaking great things (Daniel 7:8, 20), exalting himself (Daniel 11:36; 2 Thessalonians 2:4), changing times and laws (Daniel 7:25), subduing other rulers (Daniel 7:8, 24), confirming a covenant with many (Daniel 9:27), the world wondering after him (Revelation 13:3). Use it only when the match is clear from the reporting; most stories get neither of these two markers.
- A marker names the passage, never a person. Markers, headlines and summaries never say that anyone is the Antichrist, the little horn, the man of sin, the beast or the false prophet. Comments may hint by pointing to the verse, as the scan's instructions describe, and never state it.

## Cyber attacks in the AI category (applies to every scan; does not affect the meter; set by Richard, Dec 10, 2026)
- Besides the two extra AI searches, run a third for the same window: cyber attacks of any kind, especially any that use or are suspected of using AI. That covers attacks on government systems (benefits, pensions, tax, ID, elections), on banks, payments and digital currency, on hospitals, power, water and other infrastructure, ransomware, large data breaches and account takeovers, and state-backed hacking.
- File such a story under the topic "AI, cyber attacks & Nvidia". When it is significant, give it a place among the digest items alongside the AI story (or as the AI story).
- Say whether AI involvement is confirmed on the record or only claimed. If the claim comes from an anonymous or single source, set "unconfirmed": true.
- Add "Image of the beast (AI)" to the markers only when the attack bears on a system of control over buying and selling, identity or surveillance (Revelation 13:16–17), such as payment, benefit, banking or digital-ID systems. Otherwise leave the markers empty.
- Follow-ups count: when a cyber attack already reported has a real new development (states named, a federal investigation, attribution, money stolen), report it again with what is new.

## The author's name (applies to every scan; set by Richard, Dec 17, 2026)
- Never write Richard's name (Richard J. Allinson, Richard Allinson or Allinson) in anything a scan publishes: reasons, comments, headlines, summaries, notes or evidence. Readers know whose app this is. Where a source is needed, say "the framework" or "Paper B". Do not name the book either; it appears only in the app's More menu.

## Saying why the meter moved (applies to every scan; set by Richard, Dec 17, 2026)
- When a scan moves the reading (a non-zero "change"), its "verse" object's "story" must be the exact headline, word for word, of the headline in this same scan that moved it, so the app and the website can link to it. That headline must have a working article URL.
- The reason must include one sentence saying the move and its cause in the form already used: "The meter moves up one point to 67%: an agreement reached through the Board of Peace (+1)." If more than one story moved it, name the largest in "story".

## Top stories of the day (applies to every scan; does not affect the meter; set by Richard, Dec 17, 2026)
- Besides the prophecy searches, every scan finds the single most important story of the day in each of these sections and includes it as a headline, unless a headline in this scan already covers it: Trump (topic "Trump"), Israel (the Israel topic it fits, or "Israel's government"), AI (topic "AI, cyber attacks & Nvidia") and World (topic "World"). "Most important" means the story the major outlets lead with, not the most prophetic one. Use free-to-read outlets only, as for every headline.
- Prefer an article page that carries a photo (a major outlet's own story page, not a live blog, video page or Google News link), so the picture box can show it.
- These stories never move the Covenant Meter, add no points, tick no checkpoint and add no marker. Leave "markers" empty unless one of the eight markers truly applies under the marker rules. Say nothing about them in the reason.
- If a section has no story of real weight today, skip it. Never pad.
- The picture box (the lead story on the Meter and News tabs) shows the headline with rank 1 that has a picture. Give rank 1 to the most important story of the day across all sections and the prophecy searches together. On a quiet day, when nothing stands out, rank the prophecy stories first as before.
- Comments follow the usual rules, including the hints-only rule.

## Cuba watch (applies to every scan; does not affect the Covenant Meter; set by Richard, Dec 17, 2026; Cuba made a topic of its own, Dec 18, 2026)
- Richard expects Donald Trump to move against Cuba in some way, and reads it as a prelude to Revelation 6:2 ("he went forth conquering, and to conquer"). Besides the other searches, every scan runs one more search of its own for the same window: US military moves on Cuba or around Guantanamo Bay (troop deployments, exercises, warships, a blockade, strikes, a raid, an invasion), the reported ultimatum that Cuba's leaders go into exile (Turkey) or face a Maduro-style operation, its year-end deadline, and anything Trump himself says about Cuba.
- Background as of Dec 17, 2026: NBC, CBS and ABC report the Pentagon plans to send hundreds of troops, Special Operations and National Guard among them, to Guantanamo Bay for training exercises in the coming weeks; the Pentagon will not confirm or deny it. The New York Times and ABC report Cuba's leaders were told to act before the year is out or risk US military intervention. Cuba's deputy foreign minister called an invasion a "heinous international crime".
- Cuba is now a topic of interest of its own (doc_id "cuba", name "Cuba"). When there is a real development, include it as a headline under the topic "Cuba" (not "Trump"), one or two headlines a scan at most. A US strike, raid or invasion of Cuba, or the removal of its leaders, gets rank 1 that day. Model case: Dec 17, 2026, Military.com, "Hundreds of US Troops, Including Special Operations Forces and Guard, Will Train at Guantanamo Bay as Pressure on Cuba Grows".
- It never moves the Covenant Meter, adds no points and ticks no checkpoint; say nothing about it in the reason. Markers: the Antichrist Meter has a watching marker "Goes forth conquering" (id "conquer", Rev 6:2, added by Richard, Dec 19, 2026). It is met only by an actual invasion or seizure of a sovereign state or its territory by US forces, reported by more than one major outlet, on or after Dec 19, 2026. Strikes, raids that do not take control, troop deployments, exercises, blockades, ultimatums and threats do not meet it. Cuba is the one watched first; Panama, Canada, Greenland and Iceland have also been named by Richard. Earlier actions (Venezuela, Iran, Yemen) do not count towards it. Otherwise no markers, unless another marker rule truly applies. Comments may point to Revelation 6:2 as a hint, and follow the hints-only rule.
- Breaking list (Dec 18, 2026): Cuba also has its own 15-minute Breaking list (key "cuba"). Each scan writes a comment for it in comments.json under "tabs" as "cuba", with its article under "links" as "cuba", by the same rules as the other tabs (hints-only included). Skip it when nothing of weight happened.
- If nothing new happened in the window, skip it. Never pad.

## AP, Yahoo News, NBC, CTV, Sky News and DW (applies to every scan; set by Richard, Dec 17, 2026)
- Add the Associated Press (apnews.com) and Yahoo News (news.yahoo.com, yahoo.com/news) to the outlets every scan searches. Both are free to read and carry a photo on nearly every story.
- Also add NBC News (nbcnews.com), CTV News (ctvnews.ca), Sky News (news.sky.com) and DW (dw.com, English) (set by Richard, Dec 17, 2026). All are free to read with a photo on nearly every story. Link NBC's own page, not a Google News link.
- When two outlets cover the same story, prefer the one whose own article page has a photo, in this order: AP, then the Jerusalem Post, BBC, NBC News, ABC News, CBS News, Sky News, DW, CTV News, PBS, then Yahoo News. A full Times of Israel article (not a live-blog entry) is fine when it is the best report.
- Avoid Times of Israel live-blog entries (URLs containing "/liveblog_entry/") and Google News links (news.google.com) as a headline's link when a full article with a photo covers the same story; they carry no picture.
- AP counts as a major outlet for every evidence rule. A Yahoo News repost counts as the outlet that wrote it (for example AP or Reuters), not as a separate outlet.
- The free-to-read rule still holds: no Al Jazeera, Guardian or paywalled outlets. The Telegraph (telegraph.co.uk) is paywalled and is never cited. When a Telegraph story is republished free on Yahoo News, cite the Yahoo News page, as Yahoo News (added by Richard, Dec 19, 2026). Yahoo News is also searched by the 15-minute Breaking lists.
- Fox News is dropped (set by Richard, Dec 17, 2026): never use foxnews.com as a headline's link or as evidence. When Fox is the only outlet reporting a story, find another free outlet that reports it, or leave the story out.

## Missing pictures (applies to every scan; does not affect the meter; set by Richard, Dec 17, 2026)
- The 15-minute breaking job runs on GitHub, which the Times of Israel and AP refuse, and Google News links carry no picture. The scans can reach those pages, so each scan fills in what the job cannot.
- Read breaking.json. In each list ("items", "world", "trump", "iran", "saudi", "turkey", "cuba", "temple", "ruchina", "ai"), look at the first six stories. For each one with no "image" whose source is the Times of Israel or AP News, or whose "url" is a news.google.com link: open the outlet's own article page for that headline and read its share picture (the og:image address). Do the same for this scan's own headlines from the Times of Israel or AP.
- Write the results to pics.json: {"at": "<now, ISO>", "pics": {"<the story's url exactly as it appears in breaking.json or in the headline>": "<the picture's https address>"}}. Keep the entries already there, drop any whose story is in neither breaking.json nor the last three scans' headlines, and keep no more than 150.
- Record only the outlet's own picture address for that article. Never download, copy or store a picture, never use a picture from another site or another story, and never use a logo. If the page has no picture or cannot be opened, leave that story out.
- No more than 15 look-ups per scan, the leading stories of each list first. This never delays or changes the reading, the headlines or the comments; if it fails, skip it and say nothing.

## Breaking lists: Saudi / Gulf and Turkey / Syria (applies to every scan; set by Richard, Dec 17, 2026)
- The Breaking "Saudi" list is now "Saudi / Gulf" (key still "saudi"): Saudi Arabia plus the UAE, Qatar, Bahrain, Kuwait and Oman, normalization and the Abraham Accords. Its comment in comments.json ("saudi") may be about any of these, Saudi Arabia and the Accords first.
- A new Breaking list, "Turkey / Syria" (key "turkey"), sits beside it. Each scan writes a comment for it in comments.json under "tabs" as "turkey", with its article under "links" as "turkey", by the same rules as the other tabs (hints-only included). Skip it when nothing of weight happened.
- Arab News (arabnews.com) and Al Arabiya English (english.alarabiya.net) are added to the outlets every scan searches. Both are free to read with photos and often report Saudi and Abraham Accords moves before Western outlets. Both are Saudi-owned: for the covenant test and every other evidence rule they count as one outlet between them, and a claim about a signing still needs a major outlet outside the Gulf as well.

## Israel topics (applies to every scan; set by Richard, Dec 10, 2026)
- Never use "Times of Israel & Jerusalem Post" or "Jerusalem and the nations" as a headline's "topic". This replaces the scan instructions that use "Times of Israel & Jerusalem Post" for an extra item that fits none of the topics.
- File every Times of Israel / Jerusalem Post item under the topic it fits (for example "Iran war" or "Board of Peace / Gaza"). If it fits none, or it is about Israel generally, use "Israel's government".
- Stories about the nations and Jerusalem (antisemitism rising, UN votes on Israel, recognition of a Palestinian state, the two-state solution, dividing Jerusalem, East Jerusalem, sanctions on Israel, the ICC, the ICJ) go under "Israel's government".
- The "Jerusalem and the nations" topic is switched off as a separate chip, but its search still runs every scan: one search with those keywords, for the same window. Do not switch the topic back on.

## Elon Musk in the AI category (applies to every scan; does not affect the meter; set by Richard, Dec 11, 2026)
- Elon Musk is watched as a possible False Prophet (Revelation 13:11). Besides the topic search and the AI searches, every scan runs one more search of its own for the same window: anything important Musk says or does. That covers his posts on X that news outlets report, xAI and Grok, Tesla's Optimus robot, Neuralink, SpaceX (Starship, Starlink and its AI compute), the finances of his AI companies, his role with the government and Project Meridian.
- A comment or warning from him on AI that major outlets report counts, even when it is a single post. Model case: Dec 11, 2026, when he said the AI data-centre debt crisis is "Already here" after Nscale paused a data-centre project for lack of financing.
- When it is significant, give it a place among the digest items. File it under "Musk & Project Meridian", or under "AI, cyber attacks & Nvidia" when the story is mainly about the AI industry and he is commenting on it.
- Markers: "Second beast (Revelation 13)" only when the story bears on Revelation 13:11–18 as the scan instructions describe (a role before the first beast, fire from heaven, an image that speaks, a mark tied to buying and selling); "Image of the beast (AI)" when it bears on AI as an image that speaks, surveillance or control. Otherwise leave the markers empty. Never state that he is the False Prophet; comments may hint by pointing to the verse.

# New Hire Ramp SOP

Oct 30, 2026 · @Sheila · updated Dec 10, 2026 to match the scheduled tasks that run today

## Purpose and scope

This SOP is how SMB Deal Hunter takes a new closer from hire to the end of ramp month 3, and decides at each gate whether they move on, go on watch, or are let go. It covers two tracks: **new hire closers** and **setter promotes** (setters moving up to closer). Every stage moves on readiness, not on a fixed calendar.

| Who | Owns |
| --- | --- |
| Sheila | The roster (names and dates), the roadmap rules, keep-or-cut decisions with Jay |
| Jay | Mock calls, call reviews, feedback, approval onto the closer calendar, keep-or-cut decisions with Sheila |
| Claude | Pulling and checking the data, the daily milestone sweep, the Saturday ramp table, the ramp dashboard, tagging Jay at checkpoints |

Everything posts to #new-hire-onboarding (`C0CD29P851Q`), a Slack channel with only Sheila and Jay. New hires are not in it. Since Dec 9 the posts come from Augustus, Zain's Slack bot (`docs/AUGUSTUS.md`); if Augustus fails, the post goes out from Sheila's account and Sheila gets one line saying why.

## Key dates and definitions

Three dates drive everything, and they are entered on the Roster tab of the New Hire Tracker. Ramp months are counted from go-live, not by calendar month.

| Term | Definition |
| --- | --- |
| Org start | First day of onboarding. Week 1 starts on this exact day, so a Friday starter's week 1 runs Friday to Thursday. |
| Closer calendar go-live | The date of the first 45-minute discovery call actually held. Jay approves the move; this is the date it took effect. |
| Ramp month N | Runs from go-live plus N−1 months to the day before go-live plus N months. Go-live 10/15 means month 1 is 10/15–11/14. |
| Ascension start | Setter promotes only: first day of promote training or the first cohort call. |
| First self-set call | Setter promotes only: the first closer call they booked to themselves. Pre-ramp month 1 starts here. |
| Paused clock | A setter promote's pre-ramp clock stops while they are away and restarts when they return. |
| Booked call | A 45-minute discovery call on the rep's calendar in Close, whether or not the prospect showed. |
| Showed call | A discovery call where the prospect showed up, as the call reviewer settles it (Zoom guests, recordings, the closer's form). Set and follow-up calls don't count. |
| Setter call | A 15–20 minute intro call. If a setter call turns into a pitch and runs about 45 minutes, it counts as a closer call. |
| Call-to-close (CTC) | Closes ÷ showed calls. |

## New hire closer track

About two weeks of pre-ramp, then three ramp months on the closer calendar, each with a cash floor that decides keep or cut.

**Pre-ramp (about 2 weeks, readiness-gated)**

1. Day 1: added to a Slack channel with Sheila and Jay; sent the self-learning links and the new hire tracker.
2. Week 1: self-guided learning (Guru, Kajabi, recent call recordings). Submits a call audit: grades one top closer's recording with the call review rubric.
3. End of week 1 or early week 2: 45-minute mock discovery call, Jay as the client. The new hire self-reviews the recording against the rubric; Jay gives feedback on the key areas to improve, which are logged for later checks.
4. Week 2, setter week: 15-minute setter calls following the setter SOP. Floor: 6 booked a day, 4 live a day (80% show), 20 live calls for the week. Picks 1–2 setter calls for Jay to review at cohort office hours. Must keep the CRM up to date and file setter EOD reports.
5. Graduation: once the call audit, self-review, Jay's feedback, setter calls, CRM and EODs are all clear, Jay approves them for the closer calendar. The first discovery call held is go-live.

**Ramp months on the closer calendar**

| Month | Scheduled calls | Cash target | Cash floor | CTC target | If below the floor |
| --- | --- | --- | --- | --- | --- |
| 1 | 60 open slots | $100K | $75K | 12–15% | Out (discretionary, see below) |
| 2, open path (M1 ≥ $100K) | Up to 75 | $200K | $150K | 20% | Out |
| 2, throttled path (M1 < $100K) | 60 | $150K | $150K | 20% | Out |
| 3 | 75 | $200K | $200K and 25% CTC | 25% | Out if either is missed |

- **Near miss:** month 1 cash of $95K–$99.9K is flagged to Sheila to decide the month 2 path.
- **Checkpoints:** if issues Jay flagged are still there at the 5th showed call, the rep goes on watch; still there at the 10th, they are out.
- **Keep-or-cut is discretionary.** Cash is the headline, but the call is made against how many calls the rep actually got and where in the calendar month they went live, compared with past hires at the same point (Kevin and Daniel were kept for this reason).

## Setter promote track

Setter promotes earn the closer calendar through two self-set pre-ramp months; after go-live they follow the same ramp months, targets and cuts as new hire closers.

1. Training: the same materials, call audit and mock call with Jay as new hire closers. There is no separate setter week.
2. Self-set phase: they keep taking inbound setter calls and book closer calls to themselves. Daily mix: about 5–6 booked setter calls and 1–2 closer calls.
3. Pre-ramp months (clock starts at the first self-set call and pauses for time off):

| Pre-ramp month | Closer calls | CTC target | Gate |
| --- | --- | --- | --- |
| 1 | About 20 | 15% | Enough calls to judge |
| 2 | About 40 | 15% | Below 15% CTC: not ascended |

4. Ascension: if pre-ramp month 2 clears, Jay puts them fully on the closer calendar. Go-live and ramp months 1–3 then work exactly as in the new hire closer track.

**Watch-out:** low self-set volume is the main failure mode (Quinn, Yobani and Dave today). How long pre-ramp takes varies by person, so a promote who stays in pre-ramp without enough closer calls to judge is flagged.

**Comparison group:** current promotes are compared with past promotes Jay Z (Jordan Zadrozny), EJ (Ezra Isla) and Omar (Omar Kaddoura) at the same pre-ramp and ramp months.

## Call review and feedback loop

Jay's feedback is the basis for the 5th and 10th call checkpoints, so every piece of it gets written down in #new-hire-onboarding and tracked until it is fixed.

1. **Rubric:** all reviews use the latest call review rubric (the sheet ending ...GsicTc78), not the old "Call Review" tab.
2. **Call audit and self-review:** the new hire grades a top closer's call before the mock, then grades their own mock recording. Jay checks the self-review shows they understand what matters.
3. **Jay's mock feedback:** logged as open items per rep (for example, Oliver: rebate explained wrong; Tyler: more personality in discovery).
4. **Checkpoint reviews:** when a rep reaches their 5th or 10th showed closer call and Jay has open items for them (in `config/feedback.json`, or logged from his replies to the sweep in `data/review_log.json`), the daily milestone sweep tags Jay the next weekday and asks him to review one recent call against the open items and reply with fixed or still open. Each checkpoint posts once.
5. **Follow-up:** every sweep run reads the threads under its posts from the last 14 days and logs Jay's and Sheila's replies to `data/review_log.json`: a new hire's call review Google Sheet, feedback Jay gave, and items fixed or still open at a 5th or 10th showed-call recheck. Only what a reply clearly says is logged; anything unclear goes in the run summary. `config/feedback.json` is still edited by hand in a normal session. There is no automatic re-ping. Once a rep has no open items, their checkpoints stop posting.
6. **Setter call reviews:** in setter week, the rep picks 1–2 calls for Jay to review at cohort office hours, live or async.

Jay can post feedback in a reply thread in any format, for example: *Oliver, call with X 10/28. Fix: rushed price. Better: discovery.*

## Monitoring cadence

Two scheduled posts go to #new-hire-onboarding. The milestone sweep only says what Sheila or Jay need to act on; the ramp table is for reference.

| Post | Scheduled task | When (ET) | What it covers |
| --- | --- | --- | --- |
| Daily milestone sweep | New Closer Daily milestone sweep | Runs every day at 6:53 AM; posts only when something is due | One message tagging Jay and Sheila, one entry per rep who needs action: a free replacement period ending (14, 7 and 3 days before, and the last weekday before it; Jay gives a keep-or-replace call), a ramp month 1–3 ending in 7 days (pace against target and floor), a ramp month 1–3 just ended (final numbers and the path, keep or cut decision), a 5th or 10th showed call reached while Jay has open feedback items, and pre-ramp call reviews for new hires not on the closer calendar yet (call recording audits and mock call with self-review in week 1, full-team call reviews in setter week, and the end of week 2). The week 1 reminder asks Jay to reply in the thread with the new hire's call review Google Sheet and the feedback he gave after the mock; the sweep logs those replies and uses them for the 5th and 10th showed-call rechecks. New hires aren't in the channel, so Jay DMs them. Reminders that would land on a weekend move to the Friday before and results to the Monday after, so it normally posts only on weekdays. Each reminder posts once. On a quiet day it posts nothing. |
| Saturday ramp table | Saturday ramp table | Saturdays, 7:42 AM, data through Friday | An image with every ramping rep at the same point in their ramp month, compared with past reps (booked, showed, closes, cash, CTC), plus anyone who finished month 3 that week. Reps come from `weekly_table.reps` in `config/roster.json`. |

Also refreshed every morning, with nothing posted to Slack:

| Output | Scheduled task | When (ET) | What it covers |
| --- | --- | --- | --- |
| Ramp dashboard | Ramp dashboard refresh | Daily, 7:23 AM, data through yesterday | The "New Closer Ramp Months 1–3" dashboard: each 2026 new-hire closer in each ramp month next to that month's expectation. |

Not running today: the Monday digest (replaced by the Saturday ramp table on 11/3) and office hour prep (no scheduled task; prepared on request). Step-by-step routines: `docs/milestone_routine.md`, `docs/weekly_table_routine.md`, `docs/dashboard_routine.md`.

## Data sources and rules

Each number has one main source and a backup, and conflicts are flagged rather than silently picked.

| Metric | Main source | Backup / cross-check |
| --- | --- | --- |
| Roster and dates | Roster tab, New Hire Tracker | Close, Slack, Google Calendar, Calendly |
| Booked and showed discovery calls | Call reviewer (Supabase `call-reviewer`, `eod.closer_day_final`: Close, Zoom, recordings and the closer's form; closer calls only, set and follow-up calls left out) | Close, Calendly |
| Setter promotes' self-set closer calls | Close (no scheduled task counts them yet) | Calendly |
| Offers, closes | Sales Tracker 2026 (Inputs) | Call reviewer |
| Cash collected | Sales Tracker 2026 (Inputs) | 2M tracker (read-only; matched the Sales Tracker for every 2026 new hire on 11/3) |
| Calendar capacity | Messi reports in #sales-reports | Calendly |
| Jay's feedback | #new-hire-onboarding, Granola notes | Review sheets |

**Known gaps**

- The call reviewer only has offers from 11/20, so offers stay on the Sales Tracker for now.
- The EOD Tracker sheet and the Close meetings pull are no longer read (Dec 4): live calls come from the call reviewer.
- Nothing here reads or writes the setter-data Supabase project. Supabase is read-only for these tasks, through the call-reviewer read-only query endpoint.
- The Weekly/Monthly Report numbers mix conventions (go-live window, first-call window, calendar month); one convention still needs to be chosen.
- The 2M tracker is never modified; it is read only.

## Roles and checklists

**Sheila**

- [ ] Add each new hire to the Roster tab: name, track, org start
- [ ] Enter the go-live date once Jay approves the closer calendar (setter promotes: first self-set date and any time off)
- [ ] Make keep-or-cut and near-miss path decisions with Jay at each month end

**Jay**

- [ ] Run the mock call and give feedback within a day
- [ ] Approve the move onto the closer calendar
- [ ] Reply in the channel at each 5th and 10th showed-call checkpoint with what's fixed and what isn't
- [ ] Review the setter calls each rep picks, at office hours

**Claude**

- [ ] Read the New Hire Tracker Roster tab, the call reviewer and the Sales Tracker each morning; stop and post nothing if the Roster tab can't be read
- [ ] Post the daily milestone sweep when something is due, and the Saturday ramp table
- [ ] Refresh the ramp dashboard each morning
- [ ] Tag Jay at 5th and 10th showed-call checkpoints while he has open items
- [ ] Log Jay's and Sheila's thread replies to `data/review_log.json` on each sweep run
- [ ] Update `config/feedback.json` when asked, in a normal session

**Open items**

- Choose one convention for the ramp-month comparison numbers
- Rework the office hour prep format and decide whether it should be a scheduled post
- Set Jay's office hour cadence per cohort
- Design the database for storing every run

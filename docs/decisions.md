# Ramp tracking rules (agreed with Sheila)

## Dates
- Closer calendar go-live = date of the first 45-min Discovery call actually held (Close meeting, duration 2700s, completed).
- Ramp month N = 30-day-ish windows counted from go-live (e.g. go-live 10/15 → month 1 is 10/15–11/14), not calendar months.
- Setter promotes: "ascension start" (training/cohort start) and "first self-set closer call" are separate dates. Pre-ramp month 1 starts at the first self-set call.
  - Dave: ascension start 9/8 (first cohort call), first self-set 9/25 (back from travel).
- Pre-ramp clock pauses while the person is away (Quinn's vacation); it resumes on return.

## New hire closer track
- Pre-ramp ~2 weeks: self-guided training + call audit (week 1, from actual start day), mock call with Jay + self-review, setter week.
- Setter week floor: 6 booked/day, 4 live/day (80% show), 20 live calls for the week.
- Ramp month 1: 60 open slots, $100K target, $75K floor (below = out), 12–15% CTC.
  - Watch if Jay-flagged issues are unfixed by the 5th shown call; out if unfixed by the 10th shown call (both tracks).
- Ramp month 2: month 1 ≥ $100K → open path (75 scheduled, $200K, 20% CTC); < $100K → throttled (60 scheduled, $150K, 20% CTC). $95K–$99.9K: flag to Sheila to decide. $150K floor on both paths.
- Ramp month 3: 75 scheduled, $200K and 25% CTC; missing either is a cut.

## Setter promote track
- Same training, call audit, mock call.
- Self-set phase: ~5–6 booked setter calls + 1–2 closer calls daily.
- Pre-ramp month 1: ~20 closer calls, 15% CTC. Pre-ramp month 2: ~40 closer calls, 15% CTC. Below 15% → not ascended.
- After closer calendar go-live: same ramp months 1–3 targets and cuts as new hire closers.
- Owen is out of every ramp comparison (Sheila, 11/3). He ramped in 2025, when the company was very different. The new-hire comparison set is Nick, Julien, Harry, Chris, Kevin, Daniel and Solomon.
- Comparison set (past promotes): Jay Z (Jordan Zadrozny), EJ (Ezra Isla), Omar (Omar Kaddoura).

## Sources
- Cash: 2M tracker read API (read-only; never modify that repo). Backup: Sales Tracker 2026.
- Calls (scheduled/shown/closed), setter bookings, self-sets: Close. Backup: EOD tracker.
- Roster inputs: "Roster" tab in the New Hire Tracker sheet. Snapshot saved to this repo each run.
- Call review: track Jay's feedback against the latest rubric; no AI pre-grading for now.
- Ramp comparison method stays as is (confirmed 11/2): corrected go-live dates, full calendar ramp month, cash from the 2M tracker, live calls and closes from EOD reports (#closer-eod). The New Hire Tracker's Weekly/Monthly Report is only a backup check. It differs by design: 28-day months, old go-live dates, and Sales Tracker Inputs for calls and closes.

## Delivery
- One Slack channel: Sheila + Jay only. No new-hire-facing posts yet. Samples approved by Sheila before anything posts.
- Daily alert 7:00 AM ET weekdays. Monday digest 7:30 AM ET, separate post.
- Office hour prep: weekly per cohort, 24h before the session.
- Every generated or posted output is saved in this repo.
- Ramp comparison dashboard: separate from the 2M tracker app.
- Weekly ramp table (from 11/2): Sheila only needs the "everyone at the same point" table, not the curves. It's posted as an image to #new-hire-onboarding every Monday morning ET, covering the reps in `weekly_table.reps`. Steps: docs/weekly_table_routine.md. Code: `ramp/weekly_table.py`, `ramp/slack_eod.py`.
- Ramp table delivery (11/3): one post a week, Saturday morning to #new-hire-onboarding, with data through Friday. The Monday post is paused, not deleted, and nothing goes to #sales-leadership.
- Ramp dashboard (11/3): https://claude.ai/artifact/Mofjm28dzLmLnzHK5SU5vc shows months 1–3 for every 2026 new-hire closer, with the same columns as the New Hire Tracker's ramp table (no Capacity column: there's no source for it in this repo yet). Refreshed daily; steps are in docs/dashboard_routine.md.
- Call counts (Sheila, 11/3, replaces the Close-booking rule below): scheduled, live calls and offers come from the EOD Tracker, as closers reported them, historical dates included. The Sales Tracker fills days with no EOD, and a blank EOD "showed" = scheduled - no-shows - cancels - reschedules. Closes (Close 1) and cash come from the Sales Tracker. Close bookings are no longer used, so reschedules don't count twice. This matches the closer-scorecard repo.
- Reschedules and cancels (Sheila, 11/3, with an example of 5 calls booked and 4 showed): a cancel the day before is not scheduled, but a same-day cancel is. A reschedule the day before, or the same day before the call, is not scheduled. A no-show that rebooks after the call time is scheduled. In code (`ramp/sheets.py`): EOD "rescheduled" comes off "scheduled", never below showed + no-shows + cancels. The EOD doesn't record when a cancel or reschedule happened, so a day-before cancel listed in an EOD still counts, and a no-show the closer logged as "rescheduled" comes off.
- Cash and closes cross-check (11/3): the Sales Tracker matches the 2M tracker exactly for every 2026 new hire and every month, except Chris, a former rep with no tracker data.
- (Superseded 11/3) - Live calls = 45-minute discovery calls only (Sheila, 11/2). Each day's EOD shows are capped at the 45-min Close bookings that day; 15-minute intro (setter) calls aren't counted. Later, once Zoom length can be read from Close, intro calls that ran past the 15-minute mark into the ~25-minute zone will count as closer calls. Close's `actual_duration` field isn't reliable yet: it's blank for most calls and under 5 minutes on many held 45-minute calls.
- Live calls leave out Intro calls (Sheila, 11/16, refines the 11/3 call-count rule). On the calendar, "Discovery Call" is a closer call and "Intro Call" is a setter call. New closers stay on the setter calendar and self-set for a while after go-live, and their EODs count those Intro calls as shows (Tyler and Oliver, 10/21–10/29). The call type comes from the "Event Name" line of each Close meeting (`ramp/close_meetings.py`). In code (`ramp/sheets.py`), only days with an Intro call held in Close change:
  1. Shows the EOD lists by lead (`showed_leads`, on EODs from mid-September) that match an Intro call held that day, or the day before or after, come off.
  2. What's left, and any Sales Tracker day, is capped at the non-Intro meetings held that day (Discovery calls plus 30/60-minute follow-ups).
  Follow-up meetings still count as live calls. The rule applies to everyone in a table, past closers included. For month 1 it took out Tyler 11 and Oliver 17. Kevin, Daniel, Chris and Julien also held a few Intro calls in month 1, but never reported more shows than non-Intro meetings on those days, so their numbers didn't change. Without `close_meetings.json` in the snapshot, live calls are counted the 11/3 way.
- Daily milestone sweep (Sheila, 11/5): every day, check each closer on the calendar for replacement-period deadlines, ramp month endings and results, and 5th/10th showed-call checkpoints with open feedback. If anything is due, post one message to #new-hire-onboarding tagging Jay and Sheila; otherwise post nothing. Steps: docs/milestone_routine.md. Code: `ramp/milestones.py`.
- Roster source for the milestone sweep (Sheila, 11/5): always read the New Hire Tracker Roster tab before acting; new hires are added there. The sweep reads it fresh each run and stops if it can't. (The 11/5 read showed Tyler's replacement deadline as 11/13, not the 11/9 copied into `config/roster.json` on 11/3; that copy is now 11/13 too.)
- Call counts from the call reviewer (Sheila, 12/4, replaces the 11/3 EOD Tracker rule and the 11/16 Intro-call rule): scheduled and live calls come from Supabase `call-reviewer`, `eod.closer_day_final` (`ramp/call_reviewer.py`, steps in docs/sheets.md), for all three outputs (milestone sweep, Saturday ramp table, dashboard) and for past closers too. It counts closer calls only (set and follow-up calls are left out), settles shows from Zoom, recordings and the closer's form, applies reviewer corrections, and covers days with no EOD. Its `scheduled` includes the day's reschedules, like the EOD did, so the 11/3 reschedule rule still applies. Offers, closes and cash stay on the Sales Tracker (the call reviewer only has offers from 11/20). The EOD Tracker sheet and the Close meetings pull are no longer used. Compared with the old counts: most months move by a few calls; Harry's month 3 goes from 43 to 59 live (missing EODs), and Tyler and Oliver's month 1 drop (57 and 44) because the old EOD counts included Intro calls.
- Pre-ramp call review reminders (Sheila, 12/4): the daily sweep also covers new hires who aren't on the closer calendar yet, dated from their start date (New Hire Tracker roadmap): call recording audits by day 3 and the mock call plus self-review by day 4 (one reminder), full-team call reviews in setter week on days 9 and 11, and, for new hire closers, the end of week 2 (Jay decides on the closer calendar; a follow-up a week later if there's still no go-live). New hires aren't in #new-hire-onboarding, which is only for Sheila and Jay: the reminders tell Jay to DM them. The week 1 reminder asks Jay to reply in the thread with the new hire's call review Google Sheet and the feedback he gave after the mock (Justin's sheet may not exist yet); if either is still missing, he's asked again on days 6 and 10. The routine logs his replies to `data/review_log.json`, and logged feedback counts as open items for the 5th and 10th showed-call rechecks. The free replacement period reminders now also cover people who aren't live yet.

# Weekly ramp table: routines

The ramp table is posted, as an image, for the reps in `config/roster.json` → `weekly_table.reps`:

| Routine | When (ET) | Channel |
|---|---|---|
| Saturday ramp table (the one weekly send, from 11/3) | Saturday morning, data through Friday | #new-hire-onboarding (`C0CD29P851Q`, Sheila and Jay only) |
| Weekly ramp table (paused 11/3) | Monday morning | #new-hire-onboarding (`C0CD29P851Q`) |

What the image holds:
- One table per group of reps in the same ramp month. Reps within 3 days of each other share a table; anyone else gets their own, at their own current day.
- In the week after a rep's ramp month 3 ends (including when yesterday was its last day), they get one final "Ramp month 3 · complete" table against past closers' full month 3. After that they drop out on their own.

The method is fixed (docs/decisions.md). Do not change how numbers are counted in a run.

## Steps

`DATE` = today's date (US Eastern), `YYYY-MM-DD`. Data runs through yesterday.

1. Start from the latest `main`: `git fetch origin main && git checkout -B claude/weekly-ramp-table origin/main`. Then `mkdir -p data/snapshots/$DATE`.
2. Get the numbers (read-only), following docs/sheets.md: call counts from the call reviewer, then the Sales Tracker. That writes `data/snapshots/$DATE/eod_tracker.json` and `sales_inputs.json`.
   (Step 3, the Close meetings pull for the Intro-call rule, retired 12/4: the call reviewer already leaves set calls out. Steps 4–5 retired 11/3.)
6. Build: `python3 -m ramp.weekly_table $DATE`. It writes `outputs/$DATE/weekly_table.png`, `.html` and `.md`.
7. Look at the PNG. Check that each ramping rep's row is filled in and that the day and dates in the footnote are right.
8. Post to Slack **from Augustus** (Sheila, Dec 9, 2026), following docs/AUGUSTUS.md: the check (`auth.test` must return `U0AQJDPAY4X`), then `files.getUploadURLExternal` (filename `ramp_table_$DATE.png`, exact byte size; add `--data-urlencode "alt_txt=<alt text from weekly_table.md>"`), POST the bytes with curl (`Content-Type: image/png`), then `files.completeUploadExternal` with `files=[{"id":"<file_id>","title":"Ramp table, data through <M/D>"}]`, the `channel_id` for this routine (table above), and a one-line `initial_comment` from `weekly_table.md`. If Augustus fails, post it with `slack_get_file_upload_url` and `slack_complete_file_upload` as Sheila, as docs/AUGUSTUS.md "Fallback" says. Add any failed tracker check to the comment. Post only to that one channel, and post only this one file.
   - If nobody on the list is in ramp months 1–3, post nothing. End the run and say that `weekly_table.reps` needs updating.
9. Commit `data/snapshots/$DATE` and `outputs/$DATE`, then push to `claude/weekly-ramp-table`. Don't open a PR.

## Rules

- Since 12/4, scheduled and live calls come from the call reviewer (closer calls only: set and follow-up calls are left out), and offers, closes and cash from the Sales Tracker. See docs/sheets.md. Past closers' rows use the same sources, so the comparison is like for like.
- Read-only everywhere except the one Slack post (from Augustus, or as Sheila only when Augustus fails, plus the one fallback line to Sheila that docs/AUGUSTUS.md describes) and the git push. Never write to Google Sheets, Close, Supabase or the tracker.
- If the upload fails partway, check whether the file was already shared in the channel before trying again, so it never posts twice.
- Commission and replacement expiry come from `config/roster.json` (`commission_pct`, `replacement_deadline`), which mirrors the New Hire Tracker Roster tab. The routine can't read Google Sheets, so update those fields in a normal session when the sheet changes.
- Past closers come from `weekly_table.past_snapshot`. When a new cohort finishes a month and should become a comparison row, that needs a fresh snapshot and a config change, made in a normal session.

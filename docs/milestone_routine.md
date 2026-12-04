# Daily milestone sweep: routine

Every morning, check every closer on the calendar for milestones Jay and Sheila need to act on. If anything is due, post **one** message to #new-hire-onboarding (`C0CD29P851Q`, Sheila and Jay only) tagging both. If nothing is due, post nothing.

Who is ramping, and every date, comes from the **Roster tab of the New Hire Tracker** (Google Sheet `1I2HbtdeFMC_rszI9BJnm3hozt5XQDkyFJ0XP481Kp3Q`), read fresh on every run (Sheila, 11/5). A new hire added to the Roster tab is picked up the next morning with no repo change. `config/roster.json` only supplies lookup keys (a closer's full Close user name, as the call reviewer writes it); anyone missing from it is looked up by their Roster tab name.

What counts as a milestone (code: `ramp/milestones.py`, docstring has the full rules):

| Milestone | When it posts |
|---|---|
| Free replacement period ending (Roster tab "Deadline" row) | 14, 7 and 3 days before, and the last weekday before it |
| Ramp month 1, 2 or 3 ending | 7 days before the month's last day, with pace against target and floor |
| Ramp month 1, 2 or 3 ended | The first weekday after, with final numbers and the decision it triggers (path, keep, cut) |
| 5th and 10th showed call while Jay has open items in `config/feedback.json` | The weekday after the call |

Advance reminders that would land on a weekend move to the Friday before, and results move to the Monday after. Each reminder posts once: `data/milestones_sent.json` on branch `claude/milestone-reminders` logs what went out.

## Steps

`DATE` = today's date (US Eastern), `YYYY-MM-DD`. Data runs through yesterday.

1. Start from the branch that holds the sent log, brought up to date with `main`:
   `git fetch origin main claude/milestone-reminders`, then `git checkout -B claude/milestone-reminders origin/claude/milestone-reminders && git merge --no-edit origin/main`. If the branch doesn't exist yet (first run), `git checkout -B claude/milestone-reminders origin/main`. Then `mkdir -p data/snapshots/$DATE`.
2. Read the New Hire Tracker first (read-only): with the Google Drive connector, `download_file_content` for `1I2HbtdeFMC_rszI9BJnm3hozt5XQDkyFJ0XP481Kp3Q` as .xlsx, decode it into its own folder outside the repo (as in docs/sheets.md), then `python3 -m ramp.roster_sheet data/snapshots/$DATE <folder>/new_hire_tracker.xlsx`. It prints one line per person (name, track, go-live, status, deadline): check it looks right.
   - **If the tracker can't be read, stop. Post nothing**, and say so in the run summary. Never fall back to old dates.
3. Get the numbers (read-only), following docs/sheets.md: call counts from the call reviewer, then the Sales Tracker. That writes `eod_tracker.json` and `sales_inputs.json`. If either can't be read, carry on without numbers: the reminders still go out, without numbers, and the message says so. (Without call counts, that day's 5th and 10th showed-call checkpoints can't be found.)
4. Sweep: `python3 -m ramp.milestones $DATE` (use `python3.13` if `python3` lacks openpyxl). It prints the message and writes `outputs/$DATE/milestones.md` and `milestones.json`.
   - If it prints "Nothing of note today: post nothing.", post nothing. Go to step 7.
5. Read the message. Check the names, dates and numbers look right (no rep with 0 live calls who was taking calls, no deadline already past).
6. Post the contents of `outputs/$DATE/milestones.md` exactly as written, as one `slack_send_message` to `C0CD29P851Q`. Then run `python3 -m ramp.milestones $DATE --mark` to log it as sent.
7. Commit `data/milestones_sent.json`, `data/snapshots/$DATE` and `outputs/$DATE/milestones.*`, then `git push -u origin claude/milestone-reminders`. Don't open a PR.

## Rules

- The one post to `C0CD29P851Q` is the only write outside git. Never message anyone else, never write to Google Sheets, Close, Supabase or the tracker.
- Post only once a day. If the send fails or its result is unclear, read the channel before retrying, so it never posts twice. Run `--mark` only after the message is in the channel.
- Don't change the milestone rules, targets or wording in a run.
- Dates and the people list come only from the New Hire Tracker Roster tab, read that morning. Jay's open feedback items come from `config/feedback.json`; update it in a normal session when an item is fixed or added.
- If someone new on the Roster tab shows up in the call reviewer under a different name than on the Roster tab, add their full Close user name to `eod_names` in `config/roster.json` (and `sales_name` if the Sales Tracker differs), in a normal session.

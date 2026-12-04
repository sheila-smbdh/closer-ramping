# Getting the numbers: call reviewer and Sales Tracker

The daily milestone sweep, the Saturday ramp table and the daily dashboard all read the same two sources, read-only:

| Source | Where | Used for |
|---|---|---|
| Call reviewer | Supabase project `call-reviewer` (`rcpzrxuhzacakrlglxuv`), schema `eod`: `closer_day_final` and `calls` | scheduled, live (showed), no-show, cancelled, rescheduled calls per closer per day |
| Sales Tracker 2026 (Inputs) | Google Sheet `1Y7LCecej4lj2XNfVw0b_9L0KAp7Qj8WKeYM711UGsp0` | offers, closes (Close 1) and cash |
| New Hire Tracker (Roster) | Google Sheet `1I2HbtdeFMC_rszI9BJnm3hozt5XQDkyFJ0XP481Kp3Q` | who is ramping, go-live dates, status, replacement deadline (daily milestone sweep only; `python3 -m ramp.roster_sheet`) |

Sheila, 12/4: live call counts come from the call reviewer, not the EOD Tracker sheet. The call reviewer counts closer calls only: set (Intro) calls and follow-ups are left out, a call that showed is settled from Zoom guests, Zain's recordings and the closer's form, and reviewer corrections are applied. It also counts days a closer didn't file an EOD. Offers, closes and cash stay on the Sales Tracker (the call reviewer only has offers from 11/20). The EOD Tracker sheet is no longer read.

## Steps

`DATE` = today's date (US Eastern), `YYYY-MM-DD`. Data runs through yesterday.

1. **Call reviewer.** `python3 -m ramp.call_reviewer plan data/snapshots/$DATE`. It writes two request files and prints two `curl` commands (Supabase Management API, read-only query endpoint). Run each as its own command, exactly as printed. Then `python3 -m ramp.call_reviewer build data/snapshots/$DATE`. It prints how many closer days it read and the last day, and writes `eod_tracker.json`.
   - If a curl fails, or `build` says STOP (no rows, or an error from the API), stop and say so. Don't build from old data.
   - If `build` says a recount is still pending on a day, carry on. Those counts may still move, so mention it in the run summary.
2. **Sales Tracker.** With the Google Drive connector, call `download_file_content` for `1Y7LCecej4lj2XNfVw0b_9L0KAp7Qj8WKeYM711UGsp0` with `exportMimeType` `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`. The result is saved to a tool-results file: either the .xlsx itself or JSON with a base64 `content`. Copy or decode it into its own new folder, outside the repo:
   `python3 -c "import json,base64,sys; j=json.load(open(sys.argv[1])); open(sys.argv[2],'wb').write(base64.b64decode(j['content']))" <saved result> <folder>/sales.xlsx`
3. `python3 -m ramp.sheets data/snapshots/$DATE <folder>/sales.xlsx`. It prints the row count and writes `sales_inputs.json`. If the download fails or the count is 0, stop and say so.

If `python3` can't import `openpyxl` (on some routine machines the default `python3` is 3.11 without it), run every `python3 -m ramp...` step with `python3.13` instead.

## Rules

- Call Supabase only with the inline curl commands `plan` prints, one request per command. Never from a script. These are reads; write nothing to Supabase.
- Never edit either sheet.
- A closer is matched by their Close user name (as the call reviewer's `eod.person` holds it) or Close user id. If a new closer's calls don't show up, add their full Close name to `eod_names` (or their `close_user_id`) in `config/roster.json`, in a normal session.

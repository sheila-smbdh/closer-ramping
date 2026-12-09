# Posting to Slack as Augustus

Sheila, Dec 8, 2026 (this repo from Dec 9, 2026). Augustus is Zain's Slack bot ("COO bot", Slack user `U0AQJDPAY4X`); Zain made Sheila a collaborator on Dec 4, 2026. The routines that name Augustus post through the Slack Web API with Augustus's bot token instead of the Slack connector (which posts as Sheila).

## The token

It is saved as a network secret for `slack.com` on Sheila's cloud environment, so the network proxy adds it to every request to `https://slack.com/api/...`. Send the header `Authorization: Bearer proxy-injected` (the proxy replaces it). Never look for, print or store a real token. The upload URLs Slack hands back (`files.slack.com`) need no token.

## Where Augustus posts

- Channels: Augustus must be a member. In this repo it posts only to #new-hire-onboarding (`C0CD29P851Q`), which Sheila invited it to on Dec 9, 2026.
- DMs to Sheila: Augustus's DM with her, channel `D0BR6QP5WKF`. Not her self-DM `D0BLE68V517`, which Augustus can't post in (and which never notifies her).

## Calls

1. **Check, once per run before the first post:** `curl -s -X POST https://slack.com/api/auth.test -H "Authorization: Bearer proxy-injected"` must return `"ok": true` and `"user_id": "U0AQJDPAY4X"`.
2. **Text message:** write the body with `python3 -c` and `json.dump` (so quotes and new lines are escaped) to a file, for example `{"channel": "D0BR6QP5WKF", "text": "..."}` (add `"thread_ts"` for a thread reply), then `curl -s -X POST https://slack.com/api/chat.postMessage -H "Authorization: Bearer proxy-injected" -H "Content-Type: application/json; charset=utf-8" --data-binary @<file>`. It must return `"ok": true`; keep its `ts` when a thread hangs off it.
3. **Image:**
   - `curl -s -X POST https://slack.com/api/files.getUploadURLExternal -H "Authorization: Bearer proxy-injected" --data-urlencode "filename=<name>" --data-urlencode "length=<the PNG's exact size in bytes>"`. Returns `upload_url` and `file_id`.
   - `curl -sS -X POST "<upload_url>" -H "Content-Type: image/png" --data-binary @<png>`
   - `curl -s -X POST https://slack.com/api/files.completeUploadExternal -H "Authorization: Bearer proxy-injected" --data-urlencode 'files=[{"id":"<file_id>","title":"<name>"}]' --data-urlencode "channel_id=<channel>"`, plus `--data-urlencode "initial_comment=<caption>"` when there is a caption and `--data-urlencode "thread_ts=<ts>"` for a thread reply. It must return `"ok": true`.
4. **Never twice:** before posting, read the target's latest messages with the Slack connector's `slack_read_channel` (Sheila is in `D0BR6QP5WKF` too), or `curl -s "https://slack.com/api/conversations.history?channel=<channel>&limit=50" -H "Authorization: Bearer proxy-injected"`, and skip anything already there, whoever posted it.

## Fallback

Sheila, Dec 8, 2026: if the check in step 1 fails, or any Augustus call returns `"ok": false`, an HTTP error or no answer, don't stop. Read the target first, then post whatever isn't there yet with the Slack connector exactly as the routine did before Augustus (channel posts to the same channel, DMs to Sheila to `D0BLE68V517`), and send Sheila one line in `D0BLE68V517`: "<Routine>: sent from your account because posting as Augustus failed: <error>." If the failure was `not_in_channel`, say Augustus needs `/invite @Augustus` in that channel.

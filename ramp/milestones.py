"""Daily milestone sweep: what Jay and Sheila need to act on for each ramping closer.

Usage:
  python3 -m ramp.milestones <YYYY-MM-DD>          sweep; writes outputs/<date>/milestones.md and milestones.json
  python3 -m ramp.milestones <YYYY-MM-DD> --mark   after the Slack post went out: log what was sent

Reads data/snapshots/<date>/roster_sheet.json (the New Hire Tracker's Roster tab, from ramp.roster_sheet: who is
ramping, go-live dates, status, replacement deadlines; required, the sweep stops without it), config/roster.json
(lookup keys only: call reviewer and Sales Tracker names), config/feedback.json (Jay's open items),
data/milestones_sent.json (what was already posted) and, if present, data/snapshots/<date>/eod_tracker.json (call counts
from the call reviewer, ramp.call_reviewer) and sales_inputs.json (closes and cash, from ramp.sheets). Without the snapshot the reminders still go out,
just without numbers.

Milestones (Sheila, 11/5; targets from docs/decisions.md and docs/SOP.md):
- Free replacement period ending (roster `replacement_deadline`): 14, 7 and 3 days before, and on the last
  weekday before it. Jay should watch the closer's calls closely and give a keep-or-replace call before it ends.
- Ramp month 1-3 ending: 7 days before the month's last day, with pace against target and floor.
- Ramp month 1-3 ended: the first weekday after, with final numbers and the keep / path / cut decision it triggers.
- 5th and 10th showed call (from go-live) while Jay has open feedback items: ask Jay to review a recent call.
- Pre-ramp call reviews (Sheila, 12/4), dated from the start date (org start; a setter promote's ascension start),
  for anyone not on the closer calendar yet. From the New Hire Tracker roadmap: call recording audits by day 3 and
  the end-of-week mock call with the new hire's self-review by day 4 (one reminder); in week 2, full-team call
  reviews on days 9 and 11, where the new hire picks 1-2 setter calls for Jay to review; and, for new hire closers,
  the end of week 2, when Jay decides on the closer calendar. The week 1 reminder asks Jay for the new hire's call
  review Google Sheet and for the feedback he gave after the mock; if either is still missing, Jay is asked again
  on day 6 and day 10. New hires aren't in the channel: Jay DMs them.
- Jay's replies are logged in data/review_log.json (python3 -m ramp.milestones log ..., by the routine, from replies
  under the sweep's posts): the call review sheet link and each feedback item. Logged items count as open items for
  the 5th and 10th showed-call rechecks, alongside config/feedback.json.
- The free replacement period reminder also covers people who aren't live yet.
Advance reminders that land on a weekend move to the Friday before; results move to the Monday after, so nothing
posts on a weekend unless a run was missed. Each reminder posts once. If a run is missed, the next run sends only
the latest stage that is due (e.g. "3 days left", not also "7 days left").
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

from ramp.build import RAMP, THROTTLED_M2, OPEN_PATH_LINE, NEAR_MISS, ROOT, add_months, d

JAY, SHEILA = "U06Q63DTS13", "U0BM6J8KM32"
SENT = ROOT / "data/milestones_sent.json"
REVIEW_LOG = ROOT / "data/review_log.json"


def fmt_money(x):
    x = round(x or 0)
    if not x:
        return "$0"
    return f"${x / 1000:,.1f}K".replace(".0K", "K")


def fmt_day(day):
    return f"{day:%a %-m/%-d}"


def ctc(closes, live):
    return f"{round(closes / live * 100)}%" if live else "n/a"


def back_to_weekday(day):
    while day.weekday() >= 5:
        day -= timedelta(days=1)
    return day


def fwd_to_weekday(day):
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return day


def active(people):
    """Everyone on the Roster tab who isn't out."""
    for p in people:
        if p.get("status") not in ("active", "watch") or p.get("sheet_status") == "Out":
            continue
        yield p


def preramp(people, today):
    """Active people who aren't on the closer calendar yet, with the day their pre-ramp started."""
    for p in active(people):
        if p.get("go_live") and d(p["go_live"]) <= today:
            continue
        start = p.get("ascension_start") if p.get("track") == "setter_promote" else p.get("org_start")
        if start:
            yield p, d(start)


def ramping(people):
    """Closers on the calendar who aren't out: they have a go-live date and the Roster tab doesn't say Out."""
    for p in people:
        if not p.get("go_live"):
            continue
        if p.get("status") not in ("active", "watch") or p.get("sheet_status") == "Out":
            continue
        yield p


class Numbers:
    def __init__(self, snap):
        self.sh = None
        if (snap / "eod_tracker.json").exists() and (snap / "sales_inputs.json").exists():
            from ramp.sheets import Sheets
            self.sh = Sheets(snap)

    def month(self, p, k, through):
        if not self.sh:
            return None
        gl = d(p["go_live"])
        s, e = add_months(gl, k - 1), add_months(gl, k) - timedelta(days=1)
        if through < s:
            return None
        m = self.sh.measure(p, s, min(e, through))
        m.update(start=s, end=e, through=min(e, through), day=(min(e, through) - s).days + 1, days=(e - s).days + 1)
        return m

    def live_crossings(self, p, through):
        """Day the rep's showed calls since go-live first reached 5 and 10."""
        if not self.sh:
            return {}
        gl, out, total = d(p["go_live"]), {}, 0
        cur = gl
        while cur <= through:
            total += self.sh.measure(p, cur, cur)["live"]
            for n in (5, 10):
                if n not in out and total >= n:
                    out[n] = cur
            cur += timedelta(days=1)
        return out


def month_targets(k, m1_cash=None):
    if k == 2 and m1_cash is not None and m1_cash < OPEN_PATH_LINE:
        return THROTTLED_M2
    return RAMP[k]


def stats_line(m):
    return (f"{m['sched']} scheduled, {m['live']} live, {m['closes']} close{'' if m['closes'] == 1 else 's'}, "
            f"{ctc(m['closes'], m['live'])} CTC, {fmt_money(m['cash'])} cash")


def open_items(feedback, name):
    return [f for f in feedback.get(name, []) if f.get("status") != "fixed"]


def items_text(items):
    return "; ".join(f"{f['issue']} ({f['category'].lower()}, {d(f['date']):%-m/%-d})" for f in items)


def events(today, people, feedback, nums):
    """Every reminder group for every ramping closer: (group, [(stage, due, valid_until)], render(stage))."""
    through = today - timedelta(days=1)
    out = []
    for p in active(people):
        name = p["name"]
        gl = d(p["go_live"]) if p.get("go_live") else None
        k_now = next((k for k in range(1, 4) if add_months(gl, k - 1) <= through < add_months(gl, k)), None) if gl else None
        cur = nums.month(p, k_now, through) if k_now else None
        items = open_items(feedback, name)

        # Free replacement period.
        if p.get("replacement_deadline"):
            dl = d(p["replacement_deadline"])
            last_wd = back_to_weekday(dl - timedelta(days=1))
            stages = [(f"{n}d", back_to_weekday(dl - timedelta(days=n)), dl) for n in (14, 7, 3)]
            stages.append(("last_weekday", last_wd, dl))

            def render(stage, p=p, dl=dl, last_wd=last_wd, cur=cur, k_now=k_now, items=items):
                left = (dl - today).days
                src = f" ({p['referral_payout_status']})" if p.get("referral_payout_status") else ""
                when = "tomorrow" if left == 1 else ("today" if left == 0 else f"in {left} days")
                lines = [f"*{p['name']}: free replacement period ends {when}, {fmt_day(dl)}*{src}. "
                         f"After that, replacing {p['name']} costs us."]
                if today >= last_wd:
                    lines.append(f"Today is the last weekday before it ends: please make the keep-or-replace call today.")
                else:
                    lines.append(f"Jay: please give {p['name']}'s calls extra attention (listen to 2-3 live calls) "
                                 f"and make the keep-or-replace call by {fmt_day(last_wd)}.")
                if cur:
                    t = RAMP[k_now]
                    lines.append(f"Ramp month {k_now}, day {cur['day']} of {cur['days']} (through {cur['through']:%-m/%-d}): "
                                 f"{stats_line(cur)}. Month target {fmt_money(t['cash'])}, floor {fmt_money(t['floor'])}.")
                if items:
                    lines.append(f"Jay's open feedback items: {items_text(items)}.")
                return lines
            out.append((f"{name}:replacement:{dl}", stages, render))
        if gl is None:
            continue  # not live yet: the ramp months and showed-call checkpoints start at go-live

        # Ramp months 1-3: ending soon, and ended.
        for k in range(1, 4):
            s, e = add_months(gl, k - 1), add_months(gl, k) - timedelta(days=1)
            if e < through - timedelta(days=14):
                continue

            def render_ending(stage, p=p, k=k, e=e):
                m = nums.month(p, k, through)
                m1 = nums.month(p, 1, through) if k == 2 else None
                t = month_targets(k, m1["cash"] if m1 else None)
                left = (e - today).days
                when = "today" if left == 0 else ("tomorrow" if left == 1 else f"in {left} days")
                lines = [f"*{p['name']}: ramp month {k} ends {when}, {fmt_day(e)}.*"]
                if m:
                    need = max(0, t["floor"] - m["cash"])
                    lines.append(f"Day {m['day']} of {m['days']}: {stats_line(m)}. "
                                 f"Target {fmt_money(t['cash'])}, floor {fmt_money(t['floor'])}, {t['sched']} scheduled, "
                                 f"{round(t['ctc'] * 100)}% CTC.")
                    lines.append(f"{fmt_money(need)} more needed to reach the floor." if need
                                 else "Already above the floor.")
                lines.append({1: "$100K or more puts month 2 on the open path; under the $75K floor is out.",
                              2: "Under the $150K floor is out.",
                              3: "Missing $200K or 25% CTC is a cut; otherwise the ramp is complete."}[k])
                return lines

            def render_ended(stage, p=p, k=k, e=e):
                m = nums.month(p, k, through)
                m1 = nums.month(p, 1, through) if k == 2 else None
                t = month_targets(k, m1["cash"] if m1 else None)
                lines = [f"*{p['name']}: ramp month {k} ended {fmt_day(e)}.* Sheila and Jay: decision needed."]
                if m:
                    lines.append(f"Final: {stats_line(m)}. Target {fmt_money(t['cash'])}, floor {fmt_money(t['floor'])}.")
                    cash, rate = m["cash"], (m["closes"] / m["live"] if m["live"] else 0)
                    if k == 1:
                        if cash >= OPEN_PATH_LINE:
                            v = "At or above $100K: month 2 on the open path (75 scheduled, $200K, 20% CTC)."
                        elif cash >= NEAR_MISS:
                            v = "Near miss ($95K-$99.9K): Sheila decides the month 2 path."
                        elif cash >= t["floor"]:
                            v = "Above the $75K floor but under $100K: month 2 on the throttled path (60 scheduled, $150K)."
                        else:
                            v = "Below the $75K floor: out by the SOP, unless you keep them given calls received and start date."
                    elif k == 2:
                        v = ("Below the $150K floor: out by the SOP, unless you decide otherwise." if cash < t["floor"]
                             else "Above the floor: on to ramp month 3 ($200K and 25% CTC).")
                    else:
                        miss = [x for x, bad in (("$200K", cash < t["floor"]), ("25% CTC", rate < t["ctc"])) if bad]
                        v = (f"Missed {' and '.join(miss)}: a cut by the SOP, unless you decide otherwise." if miss
                             else "Hit $200K and 25% CTC: ramp complete.")
                    lines.append(v)
                return lines

            ending_due = back_to_weekday(e - timedelta(days=7))
            out.append((f"{name}:month{k}_ending:{e}", [("7d", ending_due, e)], render_ending))
            ended_due = fwd_to_weekday(e + timedelta(days=1))
            out.append((f"{name}:month{k}_ended:{e}", [("result", ended_due, e + timedelta(days=10))], render_ended))

        # 5th and 10th showed call checkpoints, only while Jay has open items.
        if items:
            for n, day_ in nums.live_crossings(p, through).items():
                def render_cp(stage, p=p, n=n, day_=day_, items=items):
                    lines = [f"*{p['name']}: reached showed call #{n} on {fmt_day(day_)}.* "
                             f"Jay: please review one recent call against the open items and reply here with fixed / still open."]
                    lines.append(f"Open items: {items_text(items)}.")
                    lines.append("By the SOP, items still open now mean watch." if n == 5 else
                                 "By the SOP, items still open at the 10th showed call mean out.")
                    return lines
                due = fwd_to_weekday(day_ + timedelta(days=1))
                out.append((f"{name}:showed{n}", [(f"call{n}", due, due + timedelta(days=7))], render_cp))
    out += preramp_events(today, people, feedback)
    return out


def preramp_events(today, people, feedback):
    """Pre-ramp call reviews: what the new hire and Jay need to do in weeks 1-2 (Sheila, 12/4)."""
    log = review_log()
    out = []
    for p, start in preramp(people, today):
        name, first = p["name"], p["name"].split()[0]
        if today > start + timedelta(days=27):
            continue  # weeks 1-2 are long past; only the closer-calendar reminder below can still be live
        day = lambda n: start + timedelta(days=n - 1)  # day 1 = the start date
        due = lambda n: fwd_to_weekday(day(n))
        sheet = (log.get(name) or {}).get("sheet")
        items = open_items(feedback, name)
        src = f"(started {fmt_day(start)})"

        def when(x):
            return "today" if x == today else (f"was due {fmt_day(x)}" if x < today else f"due {fmt_day(x)}")

        def asks(first=first, sheet=sheet, items=items):
            lines = []
            if not sheet:
                lines.append(f"Jay: please reply in this thread with the link to {first}'s call review Google Sheet, so "
                             f"{first}'s self-reviews and your reviews on it can be checked.")
            if not items:
                lines.append(f"Jay: after the mock call, reply here with the feedback you gave {first} (what to fix). "
                             f"It gets logged, and you'll be reminded to recheck it at {first}'s 5th and 10th showed calls.")
            return lines

        def render_w1(stage, p=p, first=first, a=due(3), m=due(4), src=src, asks=asks, items=items):
            lines = [f"*{p['name']}: pre-ramp week 1 call reviews* {src}.",
                     f"Call recording audits (grade a top closer's recording on the Call Review Rubric): {when(a)}. "
                     f"End-of-week mock call with you as the client, plus {first}'s self-review of the recording: {when(m)}.",
                     f"Jay: please DM {first} to get both done if they aren't yet."]
            lines += asks()
            if items:
                lines.append(f"Logged feedback to recheck later: {items_text(items)}.")
            return lines
        out.append((f"{name}:preramp:week1", [("audit", due(3), day(14)), ("mock", due(4), day(14))], render_w1))

        if not sheet or not items:
            def render_ask(stage, p=p, asks=asks):
                return [f"*{p['name']}: still needed from Jay for the call reviews.*"] + asks()
            out.append((f"{name}:preramp:jay_inputs",
                        [("ask1", due(6), day(21)), ("ask2", due(10), day(21))], render_ask))

        def render_w2(stage, p=p, first=first, r1=due(9), r2=due(11), src=src):
            r = r1 if stage == "review1" else r2
            return [f"*{p['name']}: setter week (pre-ramp week 2), full-team call review {when(r)}* {src}.",
                    f"{first} self-reviews on the Call Review Rubric and picks 1-2 setter calls for you to review at "
                    f"office hours, live or async. Jay: please DM {first} a reminder, and reply here with any new "
                    f"feedback so it gets logged."]
        out.append((f"{name}:preramp:week2", [("review1", due(9), day(10)), ("review2", due(11), day(14))], render_w2))

    for p, start in preramp(people, today):
        if p.get("track") != "new_hire_closer":
            continue  # setter promotes move on through their self-set months instead
        name, first = p["name"], p["name"].split()[0]
        end = start + timedelta(days=13)  # last day of week 2
        items = open_items(feedback, name)

        def render_grad(stage, p=p, first=first, end=end, items=items):
            lines = [f"*{p['name']}: pre-ramp week 2 {'ended' if end < today else 'ends'} {fmt_day(end)}; not on the "
                     f"closer calendar yet.*",
                     f"Jay: if the call audits, self-review, your feedback, setter calls, CRM and EODs are all clear, "
                     f"approve {first} for the closer calendar and DM {first}. Sheila enters the go-live date on the "
                     f"Roster tab once {first}'s first discovery call is held."]
            if items:
                lines.append(f"Feedback to check first: {items_text(items)}.")
            return lines
        out.append((f"{name}:preramp:graduation",
                    [("end_week2", back_to_weekday(end), end + timedelta(days=7)),
                     ("overdue", fwd_to_weekday(end + timedelta(days=8)), end + timedelta(days=21))], render_grad))
    return out


def review_log():
    return json.loads(REVIEW_LOG.read_text()) if REVIEW_LOG.exists() else {}


def all_feedback():
    """Jay's feedback items: config/feedback.json plus what was logged from his Slack replies."""
    fb = {k: list(v) for k, v in json.loads((ROOT / "config/feedback.json").read_text()).items()
          if not k.startswith("_")}
    for name, rec in review_log().items():
        fb.setdefault(name, []).extend(rec.get("feedback", []))
    return fb


def log_cmd(args):
    """Record what Jay sent in Slack (run by the routine, from replies under the sweep's posts).

    log sheet "<name>" <url> <slack link>
    log feedback "<name>" <YYYY-MM-DD> "<category>" "<issue>" <slack link>
    log status "<name>" "<issue as logged>" fixed|open <slack link>
    <name> is the person's name as the Roster tab has it (e.g. "Justin Wood").
    """
    log = review_log()
    kind, name, rest = args[0], args[1], args[2:]
    rec = log.setdefault(name, {"sheet": None, "feedback": []})
    if kind == "sheet" and len(rest) == 2:
        rec["sheet"], rec["sheet_source"] = rest
    elif kind == "feedback" and len(rest) == 4:
        dt, cat, issue, src = rest
        d(dt)
        if any(f["issue"] == issue for f in rec["feedback"]):
            print("already logged"); return
        rec["feedback"].append({"date": dt, "category": cat, "issue": issue, "source": src, "status": "open"})
    elif kind == "status" and len(rest) == 3 and rest[1] in ("fixed", "open"):
        hit = [f for f in rec["feedback"] if f["issue"] == rest[0]]
        if not hit:
            raise SystemExit(f"no logged item for {name} reads exactly: {rest[0]}")
        for f in hit:
            f["status"], f["status_source"] = rest[1], rest[2]
    else:
        raise SystemExit(log_cmd.__doc__)
    REVIEW_LOG.write_text(json.dumps(log, indent=1) + "\n")
    print(f"logged {kind} for {name}")


def sweep(today):
    roster = json.loads((ROOT / "config/roster.json").read_text())
    snap = ROOT / "data/snapshots" / today.isoformat()
    if not (snap / "roster_sheet.json").exists():
        raise SystemExit("STOP: no roster_sheet.json for today. Read the New Hire Tracker Roster tab first "
                         "(python3 -m ramp.roster_sheet). Post nothing.")
    from ramp.roster_sheet import merged
    people = merged(snap, roster)
    feedback = all_feedback()
    sent = set(json.loads(SENT.read_text())) if SENT.exists() else set()
    nums = Numbers(snap)
    due, mark = [], []
    for group, stages, render in events(today, people, feedback, nums):
        live = [(st, du, vu) for st, du, vu in stages if du <= today <= vu and f"{group}:{st}" not in sent]
        if not live:
            continue
        stage = max(live, key=lambda x: x[1])
        # Mark every stage already due (including skipped earlier ones), so only the latest is ever sent.
        keys = [f"{group}:{st}" for st, du, _ in stages if du <= today]
        due.append({"group": group, "stage": stage[0], "lines": render(stage[0]), "keys": keys})
        mark += keys
    return due, mark, nums.sh is not None


def message(today, due, have_numbers):
    if not due:
        return ""
    # Most urgent first: replacement deadlines, then month results, checkpoints, month endings.
    order = {"replacement": 0, "ended": 1, "showed": 2, "ending": 3, "graduation": 4, "preramp": 5}
    due = sorted(due, key=lambda x: next((v for k, v in order.items() if k in x["group"]), 9))
    out = [f"<@{JAY}> <@{SHEILA}> New-closer milestones for {today:%a %-m/%-d}:"]
    if any("preramp" in x["group"] for x in due):
        out.append("_New hires aren't in this channel: Jay, please DM them for their part._")
    for x in due:
        out.append("")
        out.append("• " + x["lines"][0])
        out += [f"    {line}" for line in x["lines"][1:]]
    if not have_numbers:
        out += ["", "_Numbers left out: the call reviewer or the Sales Tracker couldn't be read this morning._"]
    else:
        out += ["", "_Numbers through yesterday from the call reviewer (calls) and Sales Tracker (closes, cash). "
                     "Dates from the New Hire Tracker Roster tab._"]
    return "\n".join(out)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "log":
        return log_cmd(sys.argv[2:])
    today = d(sys.argv[1])
    outdir = ROOT / "outputs" / today.isoformat()
    if "--mark" in sys.argv:
        sent = set(json.loads(SENT.read_text())) if SENT.exists() else set()
        sent |= set(json.loads((outdir / "milestones.json").read_text())["mark"])
        SENT.write_text(json.dumps(sorted(sent), indent=1) + "\n")
        print(f"logged {len(sent)} sent reminders")
        return
    due, mark, have = sweep(today)
    outdir.mkdir(parents=True, exist_ok=True)
    text = message(today, due, have)
    (outdir / "milestones.md").write_text(text + ("\n" if text else ""))
    (outdir / "milestones.json").write_text(json.dumps({"due": due, "mark": mark, "numbers": have}, indent=1, default=str))
    print(text or "Nothing of note today: post nothing.")


if __name__ == "__main__":
    main()

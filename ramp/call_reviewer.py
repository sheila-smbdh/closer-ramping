"""Closer call counts from the call reviewer (Supabase project call-reviewer, schema eod) (Sheila, 12/4).

Scheduled, live (showed), no-show, cancelled and rescheduled per closer per day come from
eod.closer_day_final: Close counted by code, Zoom guests and recordings to settle who showed, reviewer corrections
applied. Only closer calls count there: set (Intro) calls and follow-ups are left out, so the old Intro-call cut
isn't needed. Offers, closes and cash still come from the Sales Tracker (ramp.sheets): the call reviewer only has
offers from 11/20.

This module never calls Supabase. `plan` writes the request bodies and prints one curl command per request; run each
exactly as printed (inline curl, one request per command, read-only Management API endpoint). `build` then turns the
saved results into data/snapshots/<date>/eod_tracker.json, the same file and row shape ramp.sheets writes from the
EOD Tracker sheet, so ramp.milestones, ramp.weekly_table and ramp.dashboard_data read it unchanged.

Usage:
  python3 -m ramp.call_reviewer plan  <snapshot_dir> [<from YYYY-MM-DD>] [<through YYYY-MM-DD>]
  python3 -m ramp.call_reviewer build <snapshot_dir>
Defaults: from 2026-01-01 (every 2026 hire), through the day before the snapshot date.
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

PROJECT = "rcpzrxuhzacakrlglxuv"
URL = f"https://api.supabase.com/v1/projects/{PROJECT}/database/query/read-only"

DAYS_SQL = """select f.day, f.closer, p.close_user_id, f.scheduled, f.showed, f.no_show, f.canceled, f.rescheduled,
f.offers, f.to_confirm, f.recount_pending, f.computed_at
from eod.closer_day_final f left join eod.person p on p.name = f.closer
where f.day between '{s}' and '{e}' order by f.day, f.closer"""

# Lead ids of the closer calls that showed, for the record (ramp.sheets keeps them as showed_lead_ids).
CALLS_SQL = """select day, closer, lead_id from eod.calls
where call_type = 'close' and counted and outcome = 'showed' and day between '{s}' and '{e}' order by day, closer"""

FILES = {"days": ("cr_days.request.json", "cr_days.json", DAYS_SQL),
         "calls": ("cr_calls.request.json", "cr_calls.json", CALLS_SQL)}


def _snap_date(snap):
    try:
        return date.fromisoformat(Path(snap).name)
    except ValueError:
        raise SystemExit(f"STOP: {snap} isn't a data/snapshots/<YYYY-MM-DD> folder.")


def plan(snap, s=None, e=None):
    snap = Path(snap)
    snap.mkdir(parents=True, exist_ok=True)
    s = s or "2026-01-01"
    e = e or (_snap_date(snap) - timedelta(days=1)).isoformat()
    for req, out, sql in FILES.values():
        (snap / req).write_text(json.dumps({"query": " ".join(sql.format(s=s, e=e).split())}))
        print(f'curl -s -X POST "{URL}" -H "Content-Type: application/json" -d @{snap / req} -o {snap / out}')


def _load(path):
    if not path.exists():
        raise SystemExit(f"STOP: {path} is missing. Run the curl commands `plan` printed first.")
    data = json.loads(path.read_text())
    if not isinstance(data, list):  # the API answers errors as an object, e.g. {"message": "..."}
        raise SystemExit(f"STOP: the call reviewer didn't answer with rows in {path.name}: {str(data)[:300]}")
    return data


def build(snap):
    snap = Path(snap)
    days = _load(snap / "cr_days.json")
    calls = _load(snap / "cr_calls.json")
    if not days:
        raise SystemExit("STOP: the call reviewer returned no closer days. Post nothing that depends on call counts.")
    leads = {}
    for c in calls:
        if c.get("lead_id"):
            leads.setdefault((c["day"], c["closer"]), []).append(c["lead_id"])
    rows = []
    for r in days:
        rows.append({"date": r["day"][:10], "name": r["closer"], "close_user_id": r.get("close_user_id"),
                     "scheduled": r["scheduled"], "showed": r["showed"], "no_showed": r["no_show"],
                     "cancelled": r["canceled"], "rescheduled": r["rescheduled"], "offers_made": r["offers"],
                     # Closes and cash come from the Sales Tracker, as before.
                     "closed": None, "cash_collected": None,
                     "posted": r.get("computed_at") or "",
                     "showed_lead_ids": leads.get((r["day"][:10], r["closer"]), []),
                     "unsettled": r.get("to_confirm") or 0, "recount_pending": bool(r.get("recount_pending")),
                     "source": "call_reviewer"})
    (snap / "eod_tracker.json").write_text(json.dumps(rows))
    last = max(r["date"] for r in rows)
    pending = sorted({r["date"] for r in rows if r["recount_pending"]})
    print(f"call reviewer: {len(rows)} closer days, {len({r['name'] for r in rows})} closers, through {last}"
          + (f"; recount still pending on {', '.join(pending)}" if pending else ""))
    return len(rows)


if __name__ == "__main__":
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd == "plan" and 1 <= len(args) <= 3:
        plan(*args)
    elif cmd == "build" and len(args) == 1:
        build(*args)
    else:
        raise SystemExit(__doc__)

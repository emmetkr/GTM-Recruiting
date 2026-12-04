"""Pipeline rules, as code, so every skill and every routine applies them the same way.
Standard library only (Python 3.9). Tested by ../tests/test_rules.py.

A deal is a flat dict of Notion property values (strings, dates as YYYY-MM-DD, lists for
relations), as notion.py prints them. Evidence is what the agent found in Gmail or the calendar:
  {"kind": "invite" | "reply" | "meeting", "date": "YYYY-MM-DD",       # when it was sent / held
   "when": "YYYY-MM-DD" (meeting or invite only: the day of the call), "who": "...", "source": "..."}
"""
import datetime as dt
import re

OPEN_STAGES = ("Drafting", "Reached out", "Applied", "Screen", "Interviewing", "Offer", "Stalled")
CLOSED_STAGES = ("Accepted", "Rejected", "Withdrawn")
STALL_STAGES = ("Reached out", "Applied")
STALL_DAYS = 14
ORDER = ("Drafting", "Reached out", "Applied", "Screen", "Interviewing", "Offer")
NUDGE_WORDS = ("nudge", "follow up", "follow-up", "chase", "ping", "check in", "if no reply")


def day(s):
    """'2026-12-08', '2026-12-08T13:00:00-08:00' or a date -> date. None if empty or unreadable."""
    if not s:
        return None
    if isinstance(s, dt.date):
        return s
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(s))
    return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def last_dated_line(notes):
    """The latest YYYY-MM-DD that starts a line in Notes."""
    dates = [day(m) for m in re.findall(r"(?m)^\s*(\d{4}-\d{2}-\d{2})", notes or "")]
    dates = [d for d in dates if d]
    return max(dates) if dates else None


def last_activity(deal):
    """What the stall rule counts from: Last activity, else Applied, else the last dated note."""
    return day(deal.get("Last activity")) or day(deal.get("Applied")) or last_dated_line(deal.get("Notes"))


def is_nudge(text):
    t = (text or "").lower()
    return any(w in t for w in NUDGE_WORDS)


def booked(evidence, today):
    """A call on or after today, from a calendar event or an invite email. Latest first."""
    calls = [e for e in evidence if e.get("kind") in ("invite", "meeting") and day(e.get("when") or e.get("date"))]
    calls = [e for e in calls if day(e.get("when") or e.get("date")) >= today]
    return sorted(calls, key=lambda e: day(e.get("when") or e.get("date")))


def heard_back(evidence, since):
    """Replies, invites or held meetings dated after `since` (None = any)."""
    return [e for e in evidence if e.get("kind") in ("reply", "invite", "meeting")
            and (since is None or (day(e.get("date")) and day(e.get("date")) > since))]


def stage_after_call(stage):
    """A booked first call makes a deal a Screen; later calls keep Interviewing or beyond."""
    if stage in ("Screen", "Interviewing", "Offer"):
        return stage
    return "Screen"


def assess(deal, evidence, today):
    """One verdict per open deal. Returns (verdict, detail). Verdicts:
    closed      - Accepted / Rejected / Withdrawn: never touched.
    booked      - a call is on the calendar: set Stage (detail = new stage), Next step = the call,
                  cancel any nudge. This is the check that was missing on 2026-12-04 (Profound).
    replied     - they wrote back after the last activity: a reply is owed, not a nudge.
    revive      - Stalled, but they have since replied or booked: move back to the real stage.
    stalled     - Reached out / Applied, quiet 14+ days, nothing future on the books.
    nudge-due   - the next step is a nudge, it is due, and nothing came back.
    ok          - none of the above.
    """
    today = day(today)
    stage = deal.get("Stage") or ""
    if stage in CLOSED_STAGES:
        return "closed", ""
    since = last_activity(deal)
    calls = booked(evidence, today)
    if calls:
        return "booked", stage_after_call(stage if stage != "Stalled" else "Reached out")
    back = heard_back(evidence, since)
    if stage == "Stalled":
        return ("revive", "Reached out") if back else ("ok", "")
    if back:
        return "replied", back[-1].get("who") or ""
    nxt = day(deal.get("Next step date"))
    if stage in STALL_STAGES and since and (today - since).days >= STALL_DAYS and (nxt is None or nxt < today):
        return "stalled", since.isoformat()
    if nxt and nxt <= today and is_nudge(deal.get("Next step")):
        return "nudge-due", nxt.isoformat()
    return "ok", ""


def moves_forward(old, new):
    """Stage never moves backwards, except Stalled -> its real stage."""
    if old == "Stalled":
        return new in ORDER
    if old not in ORDER or new not in ORDER:
        return False
    return ORDER.index(new) > ORDER.index(old)

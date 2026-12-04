"""Run: python3 .claude/skills/notion-crm/tests/test_rules.py
Each case is a real situation from the pipeline. Add one whenever a rule gets a deal wrong."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from rules import assess, last_activity, moves_forward

TODAY = "2026-12-04"


class Rules(unittest.TestCase):
    def test_profound_booked_call_beats_nudge(self):
        # 2026-12-04: the session check said "nudge James on 2026-12-07" while James had already
        # sent an invite for 2026-12-08. A booked call must win over the nudge.
        deal = {"Stage": "Reached out", "Next step": "name it in the nudge to James on 2026-12-07 if no reply",
                "Next step date": "2026-12-07", "Last activity": "2026-12-03"}
        ev = [{"kind": "invite", "date": "2026-12-03", "when": "2026-12-08", "who": "James Underhill"}]
        self.assertEqual(assess(deal, ev, TODAY), ("booked", "Screen"))

    def test_nudge_due_with_no_word_back(self):
        deal = {"Stage": "Reached out", "Next step": "Nudge Bence", "Next step date": "2026-12-04",
                "Last activity": "2026-12-01"}
        self.assertEqual(assess(deal, [], TODAY), ("nudge-due", "2026-12-04"))

    def test_reply_means_answer_not_nudge(self):
        deal = {"Stage": "Applied", "Next step": "Nudge recruiter", "Next step date": "2026-12-03",
                "Last activity": "2026-11-28"}
        ev = [{"kind": "reply", "date": "2026-12-02", "who": "Recruiter"}]
        self.assertEqual(assess(deal, ev, TODAY)[0], "replied")

    def test_old_reply_does_not_count(self):
        deal = {"Stage": "Applied", "Last activity": "2026-11-10"}
        ev = [{"kind": "reply", "date": "2026-11-05", "who": "Recruiter"}]
        self.assertEqual(assess(deal, ev, TODAY), ("stalled", "2026-11-10"))

    def test_stalled_needs_14_days(self):
        self.assertEqual(assess({"Stage": "Applied", "Last activity": "2026-11-21"}, [], TODAY)[0], "ok")
        self.assertEqual(assess({"Stage": "Applied", "Last activity": "2026-11-20"}, [], TODAY)[0], "stalled")

    def test_future_next_step_blocks_stall(self):
        deal = {"Stage": "Reached out", "Last activity": "2026-11-01", "Next step date": "2026-12-09",
                "Next step": "Nudge Bence"}
        self.assertEqual(assess(deal, [], TODAY)[0], "ok")

    def test_stall_counts_from_applied_then_notes(self):
        self.assertEqual(str(last_activity({"Applied": "2026-11-02"})), "2026-11-02")
        self.assertEqual(str(last_activity({"Notes": "2026-10-01: sent\n2026-11-03: chased"})), "2026-11-03")

    def test_stalled_deal_revives_on_reply(self):
        deal = {"Stage": "Stalled", "Last activity": "2026-11-01"}
        ev = [{"kind": "reply", "date": "2026-12-02", "who": "Hiring manager"}]
        self.assertEqual(assess(deal, ev, TODAY), ("revive", "Reached out"))

    def test_past_meeting_is_not_a_booking(self):
        deal = {"Stage": "Screen", "Last activity": "2026-12-01"}
        ev = [{"kind": "meeting", "date": "2026-12-01", "when": "2026-12-01"}]
        self.assertEqual(assess(deal, ev, TODAY)[0], "ok")

    def test_closed_is_never_touched(self):
        ev = [{"kind": "invite", "date": "2026-12-03", "when": "2026-12-08"}]
        self.assertEqual(assess({"Stage": "Rejected"}, ev, TODAY)[0], "closed")

    def test_interviewing_stays_interviewing(self):
        ev = [{"kind": "invite", "date": "2026-12-03", "when": "2026-12-10"}]
        self.assertEqual(assess({"Stage": "Interviewing"}, ev, TODAY), ("booked", "Interviewing"))

    def test_stage_never_backwards(self):
        self.assertFalse(moves_forward("Interviewing", "Screen"))
        self.assertTrue(moves_forward("Reached out", "Screen"))
        self.assertTrue(moves_forward("Stalled", "Applied"))


if __name__ == "__main__":
    unittest.main(verbosity=1)

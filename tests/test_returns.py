import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from build import analyse  # noqa: E402
from connectors import Event  # noqa: E402
from returns import example_data  # noqa: E402
from returns.checks import clean  # noqa: E402
from returns.journey import find_moments  # noqa: E402

RULES = {"answer_within_hours": 24, "look_again_after_days": 7, "real_call_seconds": 60, "human_senders": ["rep"]}
START = datetime(2026, 1, 1)


def day(n, kind, who, detail="", seconds=0):
    return Event("L1", START + timedelta(days=n), kind, who, detail, seconds)


def one(*events, today=40):
    return find_moments(events, {"L1": "Rep"}, RULES, START + timedelta(days=today))


PASSED = day(1, "stage", "system", "nurture")


class Journey(unittest.TestCase):
    def test_many_messages_are_one_return(self):
        found = one(PASSED, day(5, "sms", "lead"), day(5.1, "sms", "lead"), day(5.5, "sms", "rep"))
        self.assertEqual([(m.channel, m.outcome) for m in found], [("sms", "active")])
        self.assertEqual(found[0].answered_after, timedelta(days=0.5))

    def test_message_while_with_sales_is_not_a_return(self):
        self.assertEqual(one(day(1, "sms", "lead")), [])

    def test_robots_and_short_dials_are_not_answers(self):
        found = one(PASSED, day(5, "email", "lead"), day(5.1, "sms", "robot"), day(5.2, "call", "rep", seconds=12))
        self.assertEqual(found[0].outcome, "no_answer")

    def test_back_to_crm_only_after_an_answer(self):
        back = day(9, "stage", "system", "unresponsive")
        self.assertEqual(one(PASSED, day(5, "sms", "lead"), day(6, "sms", "rep"), back)[0].outcome, "back_to_crm")
        self.assertEqual(one(PASSED, day(5, "sms", "lead"), back)[0].outcome, "no_answer")

    def test_fresh_return_waits(self):
        self.assertEqual(one(PASSED, day(5, "sms", "lead"), today=8), [])

    def test_a_lead_can_return_twice(self):
        found = one(PASSED, day(5, "sms", "lead"), day(6, "sms", "rep"), day(8, "stage", "system", "unresponsive"),
                    day(20, "email", "lead"))
        self.assertEqual([m.channel for m in found], ["sms", "email"])


class Data(unittest.TestCase):
    def test_repeats_and_unknown_leads_are_removed(self):
        stranger = Event("X", START, "sms", "lead")
        events, quality = clean([PASSED, PASSED, stranger], {"L1": "Rep"})
        self.assertEqual((events, quality["repeated records"], quality["unknown leads"]), ([PASSED], 1, 1))

    def test_every_view_adds_up_to_the_same_total(self):
        with tempfile.TemporaryDirectory() as folder:
            example_data.save(Path(folder))
            result = analyse(Path(folder), example_data.TODAY)
        for view in ("by_channel", "by_rep"):
            for key in ("total", "in_time", "active", "back_to_crm", "no_answer"):
                self.assertEqual(sum(g[key] for g in result[view].values()), result["returned"][key])


if __name__ == "__main__":
    unittest.main()

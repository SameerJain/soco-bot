"""python -m unittest"""
import os
import unittest
from datetime import date
from unittest.mock import patch

import board_reminders
from board_reminders import deadlines, reminders

PIZZA = ("2027-02-03", "Tech Hot Topics", True)
MOVIE = ("2027-04-14", "Movie night", False)


class BoardReminders(unittest.TestCase):
    def test_deadlines_are_counted_back_from_the_event(self):
        self.assertEqual([(d.isoformat(), t) for d, t in deadlines([PIZZA])], [
            ("2027-01-13", "Events Chair: book the room for Tech Hot Topics"),
            ("2027-01-20", "Events Chair: send in the food permit for Tech Hot Topics"),
            ("2027-01-27", "Outreach Chair: post the flyer and UBLinked event for Tech Hot Topics"),
            ("2027-01-28", "Outreach Chair: email Tech Hot Topics to the SEAS bulletin"),
        ])

    def test_packaged_food_needs_no_permit(self):
        self.assertFalse([t for _, t in deadlines([MOVIE]) if "permit" in t])

    def test_the_bulletin_is_the_thursday_of_the_week_before_for_any_weekday(self):
        for day in range(1, 8):  # Monday Feb 1 to Sunday Feb 7, 2027
            due = {t: d for d, t in deadlines([(f"2027-02-0{day}", "X", False)])}
            self.assertEqual(due["Outreach Chair: email X to the SEAS bulletin"], date(2027, 1, 28))

    def test_reminds_three_days_before_and_on_the_day_only(self):
        said = {day: reminders([PIZZA], date(2027, 1, day)) for day in range(9, 15)}
        self.assertEqual({day for day, text in said.items() if text}, {10, 13})
        self.assertEqual(said[10], "**By Wednesday, January 13** Events Chair: book the room for Tech Hot Topics")
        self.assertEqual(said[13], "**Today** Events Chair: book the room for Tech Hot Topics")

    @patch("builtins.print")
    @patch("board_reminders.requests.post")
    def test_posts_only_with_a_webhook_and_something_due(self, send, _print):
        for webhook, today, posts in [("", date(2027, 1, 13), 0), ("https://hook", date(2027, 1, 12), 0), ("https://hook", date(2027, 1, 13), 1)]:
            send.reset_mock()
            with patch.object(board_reminders, "EVENTS", [PIZZA]), patch.object(board_reminders, "date", wraps=date) as clock, \
                 patch.dict(os.environ, {"BOARD_WEBHOOK_URL": webhook}), patch("sys.argv", ["board_reminders.py"]):
                clock.today.return_value = today
                board_reminders.main()
            self.assertEqual(send.call_count, posts)
        self.assertEqual(send.call_args.args[0], "https://hook")


if __name__ == "__main__":
    unittest.main()

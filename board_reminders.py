"""Reminds the e-board in Discord when an event's room, food permit, flyer or bulletin email is due.

Run by GitHub Actions every morning. It posts 3 days before a deadline and again on the day.
Deadlines are counted back from the event dates in settings.py.
  python board_reminders.py            # post what's due
  python board_reminders.py --dry-run  # print every deadline still to come
"""
import os
import sys
from datetime import date, timedelta

import requests

from settings import EVENTS, REMIND_DAYS


def deadlines(events):
    """(due date, what to do) for every event, soonest first. The lead times are the club's own."""
    due = []
    for day, name, permit in events:
        day = date.fromisoformat(day)
        due.append((day - timedelta(days=21), f"Events Chair: book the room for {name}"))
        if permit:
            due.append((day - timedelta(days=14), f"Events Chair: send in the food permit for {name}"))
        due.append((day - timedelta(days=7), f"Outreach Chair: post the flyer and UBLinked event for {name}"))
        thursday_before = day - timedelta(days=day.weekday() + 4)
        due.append((thursday_before, f"Outreach Chair: email {name} to the SEAS bulletin"))
    return sorted(due)


def reminders(events, today):
    lines = []
    for due, task in deadlines(events):
        left = (due - today).days
        if left in REMIND_DAYS:
            when = "today" if left == 0 else f"by {due:%A, %B} {due.day}"
            lines.append(f"**{when[0].upper()}{when[1:]}** {task}")
    return "\n".join(lines)


def main():
    today = date.today()
    if "--dry-run" in sys.argv:
        for due, task in deadlines(EVENTS):
            if due >= today:
                print(f"{due:%a %b %d}  {task}")
        return
    text = reminders(EVENTS, today)
    webhook = os.environ.get("BOARD_WEBHOOK_URL")
    if not text or not webhook:
        print("Nothing due." if not text else "Something is due, but BOARD_WEBHOOK_URL isn't set.")
        return
    requests.post(webhook, json={"username": "SoCo Bot", "content": text}, timeout=20).raise_for_status()
    print(f"Reminded the e-board:\n{text}")


if __name__ == "__main__":
    main()

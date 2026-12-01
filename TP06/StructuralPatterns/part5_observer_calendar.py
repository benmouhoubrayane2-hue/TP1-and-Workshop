#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Observer, question 2: a calendar that sends reminders.

Each Event is a subject: users sign up to it and choose how long before it they want a
reminder. When the calendar's clock moves, every event notifies the subscribers whose
reminder time has come (once each). If an event is moved, its subscribers are notified
of the change too.
"""
from datetime import datetime, timedelta


class Event:
    """Subject: an event of the calendar."""

    def __init__(self, title, start):
        self.title = title
        self.start = start
        self._subscribers = {}                       # user -> [delay, already reminded]

    def sign_up(self, user, before=timedelta(hours=1)):
        self._subscribers[user] = [before, False]

    def cancel(self, user):
        self._subscribers.pop(user, None)

    def move(self, new_start):
        self.start = new_start
        for user, sub in self._subscribers.items():
            sub[1] = False                           # a new reminder will be needed
            user.update(self, f"moved to {new_start:%d/%m %H:%M}")

    def check(self, now):
        for user, sub in self._subscribers.items():
            before, reminded = sub
            if not reminded and now >= self.start - before:
                sub[1] = True
                user.update(self, f"starts at {self.start:%H:%M}")


class Calendar:
    """Holds the events and the clock."""

    def __init__(self, now):
        self.now = now
        self.events = []

    def add(self, event):
        self.events.append(event)
        return event

    def advance_to(self, now):
        self.now = now
        print(f"[{now:%d/%m %H:%M}]")
        for event in self.events:
            event.check(now)


class User:
    """Observer."""

    def __init__(self, name):
        self.name = name

    def update(self, event, message):
        print(f"   {self.name} <- {event.title}: {message}")


def main():
    print("=== Observer - question 2: calendar with reminders ===")
    cal = Calendar(datetime(2026, 12, 6, 8, 0))
    exam = cal.add(Event("MTI exam", datetime(2026, 12, 7, 9, 0)))
    lab = cal.add(Event("RCB lab (OMNeT++)", datetime(2026, 12, 6, 13, 0)))
    amine, sara = User("Amine"), User("Sara")
    exam.sign_up(amine, before=timedelta(days=1))
    exam.sign_up(sara, before=timedelta(hours=2))
    lab.sign_up(sara, before=timedelta(minutes=30))
    for t in [datetime(2026, 12, 6, 9, 0), datetime(2026, 12, 6, 12, 30)]:
        cal.advance_to(t)
    exam.move(datetime(2026, 12, 7, 10, 0))            # the exam is moved
    cal.advance_to(datetime(2026, 12, 7, 8, 0))


if __name__ == "__main__":
    main()

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Observer, question 1: notifications from the department site.

DepartmentSite is the subject: when a new post is published, it notifies every
registered student. A student registers for all posts or only for some categories
(exams, timetable, internships...), and can unregister at any time. The site does not
know how each student is notified (e-mail, SMS...): it only calls update().
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Post:
    category: str
    title: str


class Subscriber(ABC):
    """Observer: what the site needs from a subscriber."""

    @abstractmethod
    def update(self, post):
        """A new post was published."""


class DepartmentSite:
    """Subject."""

    def __init__(self):
        self._subscribers = {}                    # subscriber -> categories (None = all)

    def register(self, subscriber, categories=None):
        self._subscribers[subscriber] = set(categories) if categories else None

    def unregister(self, subscriber):
        self._subscribers.pop(subscriber, None)

    def publish(self, post):
        print(f"Site: new post [{post.category}] {post.title}")
        for subscriber, categories in list(self._subscribers.items()):
            if categories is None or post.category in categories:
                subscriber.update(post)


class Student(Subscriber):
    """Concrete observer: keeps the notifications it received."""

    def __init__(self, name, channel="e-mail"):
        self.name = name
        self.channel = channel
        self.inbox = []

    def update(self, post):
        self.inbox.append(post)
        print(f"   -> {self.channel} to {self.name}: {post.title}")


def main():
    print("=== Observer - question 1: notifications of new posts ===")
    site = DepartmentSite()
    rayane, yanis, lina = Student("Rayane"), Student("Yanis", "SMS"), Student("Lina")
    site.register(rayane)                                  # all the posts
    site.register(yanis, categories=["exams"])          # only the exams
    site.register(lina, categories=["internships", "exams"])
    site.publish(Post("exams", "Exam timetable of semester 1"))
    site.publish(Post("timetable", "Room change for M1 GSI"))
    site.unregister(lina)                                  # Lina leaves
    site.publish(Post("internships", "Internship offers 2027"))
    print("Received:", ", ".join(f"{s.name} {len(s.inbox)}" for s in (rayane, yanis, lina)))


if __name__ == "__main__":
    main()

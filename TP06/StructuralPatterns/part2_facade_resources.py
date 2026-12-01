#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Facade, question 1.

A computer science student has to visit several information resources, each with its
own way of giving news. StudentPortal is a facade that groups their displays in one
place: one call, one list sorted by date, whatever the source.
"""
from dataclasses import dataclass
from datetime import date


@dataclass
class News:
    day: date
    source: str
    title: str


# ---------------------------------------------------------------- subsystems
# Each resource has its own interface (names, formats): the client should not need them.

class DepartmentSite:
    def latest_articles(self):
        return [("2026-11-30", "Timetable of semester 1 exams"),
                ("2026-11-24", "MTI workshop n°6 published")]


class ElearningInfoPlatform:
    def get_courses_updates(self, student_id):
        return [{"date": date(2026, 11, 28), "course": "MTI", "what": "New chapter: design patterns"}]


class UniversityElearning:
    def announcements(self):
        return ["01/12/2026|Registration for the English certificate is open"]


class FacebookPages:
    PAGES = ["Department", "Faculty", "University"]

    def posts(self, page):
        data = {"Department": [(date(2026, 11, 29), "Room change for M1 GSI")],
                "Faculty": [(date(2026, 11, 26), "Scientific day on AI")],
                "University": []}
        return data[page]


class StudentGroups:
    def messages(self, group):
        return [(date(2026, 11, 30), f"[{group}] Shared notes of the RCB lab")]


# -------------------------------------------------------------------- facade
class StudentPortal:
    """Facade: one place for all the information of a student."""

    def __init__(self, student_id, group):
        self.student_id = student_id
        self.group = group
        self._site = DepartmentSite()
        self._elearning_info = ElearningInfoPlatform()
        self._university = UniversityElearning()
        self._facebook = FacebookPages()
        self._groups = StudentGroups()

    def news(self):
        """Everything, from every resource, newest first."""
        items = []
        for day, title in self._site.latest_articles():
            items.append(News(date.fromisoformat(day), "Department site", title))
        for update in self._elearning_info.get_courses_updates(self.student_id):
            items.append(News(update["date"], "e-learning-Info", f"{update['course']}: {update['what']}"))
        for line in self._university.announcements():
            day, title = line.split("|")
            d, m, y = map(int, day.split("/"))
            items.append(News(date(y, m, d), "University e-learning", title))
        for page in self._facebook.PAGES:
            for day, title in self._facebook.posts(page):
                items.append(News(day, f"Facebook {page}", title))
        for day, title in self._groups.messages(self.group):
            items.append(News(day, "Student group", title))
        return sorted(items, key=lambda n: n.day, reverse=True)

    def show(self):
        for n in self.news():
            print(f"{n.day:%d/%m}  {n.source:<22} {n.title}")


def main():
    print("=== Facade - question 1: all the student's information in one place ===")
    StudentPortal(student_id="M1-GSI-042", group="M1 GSI G1").show()


if __name__ == "__main__":
    main()

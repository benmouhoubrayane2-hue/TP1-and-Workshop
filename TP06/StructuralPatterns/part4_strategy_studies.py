#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Strategy, question 1: moving to the next year of study.

The decision depends on the cycle: YearTransition (the context) asks the strategy of
the student's cycle. Each strategy uses the average, the credits (60 per year) and the
required (fundamental) units in its own way. The thresholds are parameters of each
strategy (example rules): changing a rule, or adding a cycle, does not touch the context.
"""
from dataclasses import dataclass, field


@dataclass
class Student:
    name: str
    year: str                      # "L1", "L2", "L3", "M1", "M2"
    average: float                 # /20
    credits: int                   # credits of the year (60 max)
    failed_units: list = field(default_factory=list)


class TransitionStrategy:
    """Strategy: decide what happens at the end of the year."""
    NEXT = {}

    def decide(self, student):
        raise NotImplementedError

    def promote(self, student):
        nxt = self.NEXT[student.year]
        return f"graduates: {nxt}" if "degree" in nxt else f"admitted to {nxt}"


class BachelorStrategy(TransitionStrategy):
    """Licence: the year average validates the year (compensation between units);
    the student can move up 'with debts' with at least half of the credits."""
    NEXT = {"L1": "L2", "L2": "L3", "L3": "Licence degree"}
    PASS_AVERAGE = 10
    DEBT_CREDITS = 30

    def decide(self, s):
        if s.average >= self.PASS_AVERAGE or s.credits == 60:
            return self.promote(s)
        if s.credits >= self.DEBT_CREDITS and s.year != "L3":
            return f"admitted to {self.NEXT[s.year]} with debts ({60 - s.credits} credits)"
        return f"repeats {s.year}"


class MasterStrategy(TransitionStrategy):
    """Master: the fundamental units are required; moving up with debts needs
    more credits than in the licence."""
    NEXT = {"M1": "M2", "M2": "Master degree"}
    PASS_AVERAGE = 10
    DEBT_CREDITS = 45
    REQUIRED_UNITS = {"Fundamental unit 1", "Fundamental unit 2"}

    def decide(self, s):
        missing = self.REQUIRED_UNITS & set(s.failed_units)
        if missing:
            return f"repeats {s.year}: required unit not validated ({', '.join(sorted(missing))})"
        if s.average >= self.PASS_AVERAGE or s.credits == 60:
            return self.promote(s)
        if s.credits >= self.DEBT_CREDITS and s.year == "M1":
            return f"admitted to M2 with debts ({60 - s.credits} credits)"
        return f"repeats {s.year}"


class YearTransition:
    """Context: the deliberation; it chooses the strategy of the student's cycle."""
    STRATEGIES = {"L": BachelorStrategy(), "M": MasterStrategy()}

    def decide(self, student):
        strategy = self.STRATEGIES[student.year[0]]
        return strategy.decide(student)


def main():
    print("=== Strategy - question 1: transition between years (Licence / Master) ===")
    jury = YearTransition()
    students = [
        Student("Amine", "L1", 11.20, 60),
        Student("Sara", "L2", 9.10, 42, ["Algorithms 3"]),
        Student("Yacine", "L3", 9.40, 48, ["Compilation"]),
        Student("Meriem", "L3", 14.10, 60),
        Student("Lina", "M1", 12.75, 60),
        Student("Karim", "M1", 9.60, 50, ["Option unit"]),
        Student("Nadia", "M1", 10.40, 54, ["Fundamental unit 2"]),
        Student("Walid", "M2", 13.05, 60),
    ]
    for s in students:
        print(f"{s.name:<7} {s.year}  avg {s.average:5.2f}  {s.credits:2d} cr  -> {jury.decide(s)}")


if __name__ == "__main__":
    main()

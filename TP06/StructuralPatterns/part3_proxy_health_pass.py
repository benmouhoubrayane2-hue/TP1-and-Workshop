#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Proxy, question 1: entering a sports hall or a stadium.

Venue is the interface (Subject). SportsHall is the real subject: it only lets people
in and counts them. HealthPassProxy has the same interface and checks the health pass
(covid19) BEFORE passing the visitor to the real hall; the hall's code is not changed.
Accepted passes: full vaccination, recovery certificate (6 months), negative test (72 h).
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional


@dataclass
class HealthPass:
    owner: str
    kind: str                  # "vaccination", "recovery" or "test"
    issued: datetime
    doses: int = 0


@dataclass
class Visitor:
    name: str
    health_pass: Optional[HealthPass] = None


class Venue(ABC):
    """Subject: what the entrance gate uses."""

    @abstractmethod
    def enter(self, visitor):
        """Return True if the visitor is now inside."""


class SportsHall(Venue):
    """Real subject: lets people in, up to its capacity."""

    def __init__(self, name, capacity):
        self.name = name
        self.capacity = capacity
        self.inside = []

    def enter(self, visitor):
        if len(self.inside) >= self.capacity:
            print(f"  {self.name}: full")
            return False
        self.inside.append(visitor.name)
        print(f"  {self.name}: {visitor.name} enters ({len(self.inside)} inside)")
        return True


class HealthPassProxy(Venue):
    """Proxy: checks the health pass, then lets the real hall do its work."""
    TEST_VALIDITY = timedelta(hours=72)
    RECOVERY_VALIDITY = timedelta(days=180)
    FULL_DOSES = 2

    def __init__(self, venue, now):
        self._venue = venue
        self.now = now
        self.refused = []

    def enter(self, visitor):
        reason = self.check(visitor)
        if reason:
            self.refused.append(visitor.name)
            print(f"Proxy: {visitor.name} refused - {reason}")
            return False
        print(f"Proxy: {visitor.name} - {visitor.health_pass.kind} pass valid")
        return self._venue.enter(visitor)

    def check(self, visitor):
        """The reason of a refusal, or None if the pass is valid."""
        p = visitor.health_pass
        if p is None:
            return "no health pass"
        if p.owner != visitor.name:
            return f"the pass belongs to {p.owner}"
        age = self.now - p.issued
        if p.kind == "vaccination" and p.doses < self.FULL_DOSES:
            return f"incomplete vaccination ({p.doses} dose)"
        if p.kind == "test" and age > self.TEST_VALIDITY:
            return f"test too old ({age.days} days)"
        if p.kind == "recovery" and age > self.RECOVERY_VALIDITY:
            return "recovery certificate expired"
        return None


def main():
    print("=== Proxy - question 1: health pass check before entering ===")
    now = datetime(2026, 12, 1, 18, 0)
    stadium = SportsHall("Stadium", capacity=50_000)
    gate = HealthPassProxy(stadium, now)
    visitors = [
        Visitor("Amine", HealthPass("Amine", "vaccination", now - timedelta(days=90), doses=2)),
        Visitor("Sara", HealthPass("Sara", "test", now - timedelta(hours=20))),
        Visitor("Yacine", HealthPass("Yacine", "test", now - timedelta(days=5))),
        Visitor("Lina"),
        Visitor("Karim", HealthPass("Amine", "vaccination", now - timedelta(days=90), doses=2)),
        Visitor("Nadia", HealthPass("Nadia", "vaccination", now - timedelta(days=30), doses=1)),
        Visitor("Walid", HealthPass("Walid", "recovery", now - timedelta(days=60))),
    ]
    for v in visitors:
        gate.enter(v)                 # the gate only knows the Venue interface
    print(f"Inside: {len(stadium.inside)}   refused: {', '.join(gate.refused)}")


if __name__ == "__main__":
    main()

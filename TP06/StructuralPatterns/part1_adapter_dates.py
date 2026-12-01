#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Adapter, question 2.

The machine stores dates as YYYY/MM/DD (the adaptee, which we do not change).
The display code only knows the DateDisplay interface (the target).
Each adapter shows a machine date in another style:
  - USDateAdapter       -> MM/DD/YYYY
  - EuropeanDateAdapter -> DD/MM/YYYY
A new style only needs a new adapter.
"""
from abc import ABC, abstractmethod
from datetime import date


class MachineDate:
    """Adaptee: a date as the machine stores it, "YYYY/MM/DD"."""

    def __init__(self, text):
        self._text = text

    @classmethod
    def today(cls):
        return cls(date.today().strftime("%Y/%m/%d"))

    def get_date(self):
        return self._text


class DateDisplay(ABC):
    """Target: what the display code expects."""
    STYLE = ""

    @abstractmethod
    def display(self):
        """The date as a string in this style."""


class DateAdapter(DateDisplay):
    """Base of the adapters: reads the machine date and checks it."""

    def __init__(self, machine_date):
        self.machine_date = machine_date          # the adaptee

    def parts(self):
        year, month, day = self.machine_date.get_date().split("/")
        date(int(year), int(month), int(day))     # raises ValueError if the date is wrong
        return year, month, day


class USDateAdapter(DateAdapter):
    STYLE = "MM/DD/YYYY"

    def display(self):
        year, month, day = self.parts()
        return f"{month}/{day}/{year}"


class EuropeanDateAdapter(DateAdapter):
    STYLE = "DD/MM/YYYY"

    def display(self):
        year, month, day = self.parts()
        return f"{day}/{month}/{year}"


def show(displays):
    """Client code: it only knows DateDisplay."""
    for d in displays:
        print(f"  {d.STYLE:<11} {d.display()}")


def main():
    print("=== Adapter - question 2: dates in several styles ===")
    for machine_date in (MachineDate("2027/03/15"), MachineDate.today()):
        print(f"Stored on the machine (YYYY/MM/DD): {machine_date.get_date()}")
        show([USDateAdapter(machine_date), EuropeanDateAdapter(machine_date)])
    try:
        USDateAdapter(MachineDate("2026/13/40")).display()
    except ValueError:
        print("Stored date 2026/13/40 -> refused: not a valid date")


if __name__ == "__main__":
    main()

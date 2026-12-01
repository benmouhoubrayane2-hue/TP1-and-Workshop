#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Proxy, question 2: filing a visa application.

The embassy (real subject) examines the applications. It works with a specialized
company, the visa centre (proxy): the applicant files at the visa centre exactly as he
would at the embassy (same interface, VisaService), and the centre:
  - checks that the file is complete (an incomplete file never reaches the embassy),
  - collects the fees and takes the fingerprints and the photo (biometrics),
  - forwards the file to the embassy and keeps a tracking number for the applicant,
  - gives the passport back with the embassy's decision.
The class diagram is in visa_proxy_diagram.png.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from itertools import count

REQUIRED = ["passport", "form", "photo", "travel insurance", "bank statement", "booking"]


@dataclass
class Application:
    applicant: str
    documents: list
    funds: int                       # money available for the stay, in euros
    stay_days: int
    biometrics: bool = False
    fees_paid: bool = False
    history: list = field(default_factory=list)


class VisaService(ABC):
    """Subject: filing an application."""

    @abstractmethod
    def submit(self, application):
        """Return the decision ("granted", "refused", or why the file was returned)."""


class Embassy(VisaService):
    """Real subject: examines the files (slow and costly: it must only get complete ones)."""
    FUNDS_PER_DAY = 50

    def __init__(self):
        self.examined = 0

    def submit(self, application):
        self.examined += 1
        if not (application.fees_paid and application.biometrics):
            return "refused: file not processed by the visa centre"
        if application.funds < self.FUNDS_PER_DAY * application.stay_days:
            return "refused: not enough funds for the stay"
        return "granted"


class VisaCentre(VisaService):
    """Proxy: the specialized company between the applicants and the embassy."""
    FEES = 90

    def __init__(self, embassy):
        self._embassy = embassy
        self._numbers = count(1001)
        self.tracking = {}

    def submit(self, application):
        missing = [d for d in REQUIRED if d not in application.documents]
        if missing:
            return f"file returned, missing: {', '.join(missing)}"
        self.collect_fees(application)
        self.take_biometrics(application)
        number = next(self._numbers)
        self.tracking[number] = application.applicant
        decision = self._embassy.submit(application)          # the real request
        print(f"  centre: file n°{number} forwarded to the embassy, passport returned")
        return decision

    def collect_fees(self, application):
        application.fees_paid = True
        application.history.append(f"fees {self.FEES} EUR paid")

    def take_biometrics(self, application):
        application.biometrics = True
        application.history.append("fingerprints and photo taken")


def apply(service, application):
    """Client code: the applicant only knows VisaService."""
    print(f"{application.applicant}: {service.submit(application)}")


def main():
    print("=== Proxy - question 2: visa application through a visa centre ===")
    embassy = Embassy()
    centre = VisaCentre(embassy)
    apply(centre, Application("Yanis", list(REQUIRED), funds=1500, stay_days=15))
    apply(centre, Application("Meriem", ["passport", "form", "photo"], funds=2000, stay_days=10))
    apply(centre, Application("Sofiane", list(REQUIRED), funds=300, stay_days=20))
    print(f"Files examined by the embassy: {embassy.examined} of 3")
    print("Directly at the embassy, without the centre:")
    apply(embassy, Application("Amel", list(REQUIRED), funds=900, stay_days=7))


if __name__ == "__main__":
    main()

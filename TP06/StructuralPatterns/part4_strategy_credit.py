#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Strategy, question 2: a bank credit with or without interest.

The credit (context) computes its monthly payment with the strategy chosen by the
customer; the strategies can be swapped without changing the credit:
  - WithInterest   : conventional loan, fixed annual rate (constant monthly payments)
  - WithoutInterest: no interest; the bank may add a profit margin fixed at signing
                     (murabaha-style sale): the total cost is known from day one.
"""
from abc import ABC, abstractmethod


class RepaymentStrategy(ABC):
    NAME = ""

    @abstractmethod
    def monthly_payment(self, amount, months):
        """The amount to pay each month."""


class WithInterest(RepaymentStrategy):
    def __init__(self, annual_rate):
        self.annual_rate = annual_rate
        self.NAME = f"with interest {annual_rate:.1%}/year"

    def monthly_payment(self, amount, months):
        r = self.annual_rate / 12
        return amount * r / (1 - (1 + r) ** -months)


class WithoutInterest(RepaymentStrategy):
    def __init__(self, margin=0.0):
        self.margin = margin
        self.NAME = "without interest" + (f", margin {margin:.0%} fixed" if margin else "")

    def monthly_payment(self, amount, months):
        return amount * (1 + self.margin) / months


class Credit:
    """Context: a credit request; the repayment strategy is interchangeable."""

    def __init__(self, amount, months, strategy):
        self.amount = amount
        self.months = months
        self.strategy = strategy

    def summary(self):
        monthly = self.strategy.monthly_payment(self.amount, self.months)
        total = monthly * self.months
        return (f"{self.strategy.NAME:<36}{monthly:>12,.0f}{total:>14,.0f}"
                f"{total - self.amount:>12,.0f}")


def main():
    print("=== Strategy - question 2: bank credit with or without interest ===")
    print("Credit of 1,000,000 DA over 36 months")
    print(f"{'Strategy':<36}{'Monthly (DA)':>12}{'Total (DA)':>14}{'Cost (DA)':>12}")
    credit = Credit(1_000_000, 36, WithInterest(0.065))
    print(credit.summary())
    for strategy in (WithoutInterest(margin=0.10), WithoutInterest()):
        credit.strategy = strategy             # same credit, another strategy
        print(credit.summary())


if __name__ == "__main__":
    main()

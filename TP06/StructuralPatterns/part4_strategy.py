#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Strategy (behavioral pattern): the program of the reference book.

Define a family of algorithms, encapsulate each one, and make them interchangeable.
The Context only knows the Strategy interface; the strategy can be changed while the
program runs. (The book's algorithms only contain `pass`: a print was added to see
which one runs.)
"""


class Context:
    """Define the interface of interest to clients.
    Maintain a reference to a Strategy object."""

    def __init__(self, strategy):
        self._strategy = strategy

    def set_strategy(self, strategy):
        self._strategy = strategy

    def context_interface(self):
        self._strategy.algorithm_interface()


class Strategy:
    """Declare an interface common to all supported algorithms.
    Context uses this interface to call the algorithm defined by a ConcreteStrategy."""

    def algorithm_interface(self):
        pass


class ConcreteStrategyA(Strategy):
    """Implement the algorithm using the Strategy interface."""

    def algorithm_interface(self):
        print("ConcreteStrategyA: algorithm A")


class ConcreteStrategyB(Strategy):
    """Implement the algorithm using the Strategy interface."""

    def algorithm_interface(self):
        print("ConcreteStrategyB: algorithm B")


def main():
    print("=== Strategy - program of the book ===")
    concrete_strategy_a = ConcreteStrategyA()
    context = Context(concrete_strategy_a)
    context.context_interface()
    context.set_strategy(ConcreteStrategyB())       # same context, other algorithm
    context.context_interface()


if __name__ == "__main__":
    main()

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Facade: the program of the reference book.

The client only talks to the Facade (one simple interface); the Facade knows which
subsystem handles each request (CCP, ADE water bills, Sonelgaz electricity/gas bills).
The subsystems do not know the facade.
"""


class Facade:
    """Know which subsystem classes are responsible for a request.
    Delegate client requests to appropriate subsystem objects."""

    def __init__(self):
        self._subsystem_1 = Subsystem1()
        self._subsystem_2 = Subsystem2()
        self._subsystem_3 = Subsystem3()

    def operation_retait_ccp(self):
        self._subsystem_1.operation1()

    def operation_virment_ccp(self):
        self._subsystem_1.operation2()

    def operation_fact_eau(self):
        self._subsystem_2.operation1()

    def operation_fact_elec_gaz(self):
        self._subsystem_3.operation1()


class Subsystem1:
    """CCP: withdrawal and transfer."""

    def operation1(self):
        print("operation retrait ccp")

    def operation2(self):
        print("operation virement ccp")


class Subsystem2:
    """ADE: water bills."""

    def operation1(self):
        print("operation payment facture de l'eau ADE")


class Subsystem3:
    """Sonelgaz: electricity and gas bills."""

    def operation1(self):
        print("operation payment facture de Electricite/gaz Sonelgaz")


def main():
    print("=== Facade - program of the book ===")
    facade = Facade()
    facade.operation_retait_ccp()
    facade.operation_virment_ccp()
    facade.operation_fact_eau()
    facade.operation_fact_elec_gaz()


if __name__ == "__main__":
    main()

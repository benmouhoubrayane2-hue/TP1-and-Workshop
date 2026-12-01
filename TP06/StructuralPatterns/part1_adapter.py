#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Adapter: the program of the reference book.

The client expects a `personne` (one attribute `nom` holding the full name);
the existing class `Person` has two attributes (`nom`, `prenom`).
`adapter` is a `personne` built from a `Person`: it adapts one interface to the other.
"""


class Person:
    """Adaptee: the existing class."""

    def __init__(self, nom, prenom):
        self.nom = nom
        self.prenom = prenom


class personne:
    """Target: what the client code expects."""

    def __init__(self, nomcomplet):
        self.nom = nomcomplet


class adapter(personne):
    """Adapter: a `personne` made from a `Person`."""

    def __init__(self, person):
        self.nom = person.nom + "-" + person.prenom


def main():
    print("=== Adapter - program of the book ===")
    personOne = Person("Akli", "Mohand")
    per = adapter(personOne)
    print(per.nom)
    return 0


if __name__ == '__main__':
    main()

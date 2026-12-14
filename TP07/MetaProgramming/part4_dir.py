#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°7 - The dir() function: the names (methods and attributes) of an object.

Correction of the book's last script: `__init__` returned `self.x` (an __init__ must
return None, and self.x did not exist yet) and `Student()` was called without its
argument x.
"""
import random


def public(names):
    """The names that do not start with '_' (the special __methods__ are left out)."""
    return [n for n in names if not n.startswith("_")]


def module_and_list():
    print("The random library's contents are as follows::")
    print(dir(random))
    number = [1, 2, 3]
    print(dir(number))


def retest():
    """The previous script again with a list, a dict, a float, and without parameters."""
    for value in ([1, 2, 3], {"a": 1}, 3.14):
        names = dir(value)
        print(f"{type(value).__name__:<5} {len(names)} names, {len(names) - len(public(names))} special; "
              f"public: {', '.join(public(names))}")
    print("dir() without parameters, inside a function (its local names):", dir())


class Student():
    def __init__(self, x):
        self.x = x


class CustomStudent():
    def __init__(self, x):
        self.x = x

    def __dir__(self):
        return [10, 20, 30]


if __name__ == "__main__":
    print("=== dir() of a module and of a list ===")
    module_and_list()
    print("=== dir() re-tested: list, dict, float, no parameters ===")
    retest()
    print("dir() without parameters, at module level:", dir())
    print("=== dir() of a class ===")
    att = dir(Student)
    print(att)
    print("=== dir() customized with __dir__ ===")
    s = CustomStudent(5)
    att = dir(s)
    print(att)

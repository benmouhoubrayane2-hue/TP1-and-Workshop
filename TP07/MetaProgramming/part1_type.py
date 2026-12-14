#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°7 - Meta programming (reflection): the type() function.

Run the scripts of the book and note the results, create a type dynamically with
type(), then explore the documentation of type() and vars().
"""


def script_1():
    a = 12
    b = 13.57
    c = True
    d = 12 + 3j
    print(type(a))
    print(type(b))
    print(type(c))
    print(type(d))


def script_2():
    mystr = 'Salam Alykom!'
    mylist = [1, 2, 3, 4, 5, 6, 7]
    mytuple = (80, 'TD', 15, 'Cours')
    print(type(mystr))
    print(type(mylist))
    print(type(mytuple))


def script_3():
    my_tuple = (10, 'Hello', 45, 'Hi')
    my_dict = {1: 'One', 2: 'Two', 3: 'Three'}
    if type(my_tuple) is not type(my_dict):
        print("Both variables have different object types.")
    else:
        print("Same Object type")


def script_4():
    """type(name, bases, dict) creates a new class while the program runs."""
    a = type('Test', (object, ), dict(x='Hello', y=10, z='World'))
    print(type(a))
    print(vars(a))
    t = a()                                   # the new class is a real class
    print("Instance of Test:", t.x, t.y, t.z, "| name:", a.__name__, "| bases:", a.__bases__)


def documentation():
    print("type.__doc__:", type.__doc__.replace("\n", " | "))
    print("vars.__doc__:", " ".join(vars.__doc__.split()))
    try:
        vars(5)                               # an int has no __dict__
    except TypeError as error:
        print("vars(5) -> TypeError:", error)


if __name__ == "__main__":
    print("=== type() - script 1: numbers ===")
    script_1()
    print("=== type() - script 2: sequences ===")
    script_2()
    print("=== type() - script 3: comparing types ===")
    script_3()
    print("=== type() - script 4: creating a type dynamically ===")
    script_4()
    print("=== Documentation of type() and vars() ===")
    documentation()

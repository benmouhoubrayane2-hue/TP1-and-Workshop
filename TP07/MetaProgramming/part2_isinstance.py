#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°7 - The isinstance() function.

Correction of the book's script: the list was created as `list_3` but used as `list_1`
(NameError), and the strings were closed with typographic quotes (SyntaxError).
"""


def standard_types():
    int_1 = 7
    str_1 = "Learn Python"
    list_1 = [2, 4, 6]

    print("Is int_1 an integer? " + str(isinstance(int_1, int)))
    print("Is int_1 a string? " + str(isinstance(int_1, str)))
    print("Is str_1 a string? " + str(isinstance(str_1, str)))
    print("Is list_1 an integer? " + str(isinstance(list_1, int)))
    print("Is list_1 a list? " + str(isinstance(list_1, list)))

    # test if its types is in a list
    print("Is int_1 integer or list or string? "
          + str(isinstance(int_1, (list, str, int))))
    print("Is list_1 string or tuple? "
          + str(isinstance(list_1, (str, tuple))))


class Test1:
    a = 6


def instance_of_a_class():
    testInstance = Test1()
    print(isinstance(testInstance, Test1))
    print(isinstance(testInstance, (list, tuple)))
    print(isinstance(testInstance, (list, tuple, Test1)))


if __name__ == "__main__":
    print("=== isinstance() - standard types ===")
    standard_types()
    print("=== isinstance() - instance of a class ===")
    instance_of_a_class()

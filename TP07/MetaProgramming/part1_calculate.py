#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°7 - Application example: calculate by checking the type of the arguments.

calculate_book() is the function of the book: it only accepts integers.
calculate() is the improved version asked by the book: it accepts integers AND real
numbers. It checks the arguments with isinstance() against numbers.Real, the abstract
class of every real number (int, float, Fraction...); bool is refused even though it is
a subclass of int.
"""
from fractions import Fraction
from numbers import Real


def calculate_book(x, y, op='sum'):
    if not (isinstance(x, int) and isinstance(y, int)):
        print(f'Invalid Types of Arguments - x:{type(x)}, y:{type(y)}')
        raise TypeError('Incompatible types of arguments, must be integers')
    if op == 'diff':
        return x - y
    if op == 'mult':
        return x * y
    # default is sum
    return x + y


def calculate(x, y, op='sum'):
    for name, value in (("x", x), ("y", y)):
        if isinstance(value, bool) or not isinstance(value, Real):
            print(f'Invalid Types of Arguments - {name}:{type(value)}')
            raise TypeError('Incompatible types of arguments, must be integers or real numbers')
    if op == 'diff':
        return x - y
    if op == 'mult':
        return x * y
    # default is sum
    return x + y


def run(function, *args):
    call = f"{function.__name__}{args}"
    try:
        print(f"{call} = {function(*args)}")
    except TypeError as error:
        print(f"{call} -> TypeError: {error}")


if __name__ == "__main__":
    print("=== calculate() of the book: integers only ===")
    run(calculate_book, 7, 2)
    run(calculate_book, 7, 2.5)
    print("=== Improved calculate(): integers and real numbers ===")
    run(calculate, 7, 2.5)
    run(calculate, 7.5, 2, 'diff')
    run(calculate, 3, 1.5, 'mult')
    run(calculate, Fraction(1, 3), 2)
    run(calculate, "4", 2)
    run(calculate, True, 2)

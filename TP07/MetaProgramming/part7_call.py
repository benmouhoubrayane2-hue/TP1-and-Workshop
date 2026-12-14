#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°7 - The __call__() method and the callable() function."""


class Product:
    def __init__(self):
        print("Instance Created")

    # Defining __call__ method
    def __call__(self, a, b):
        print(a * b)


def product():
    # Instance created
    ans = Product()
    # __call__ method will be called
    ans(10, 20)


def callable_function():
    print("Is str callable? ", callable(str))     # str class
    print("Is len callable? ", callable(len))     # len function
    print("Is list callable? ", callable(list))   # list class
    num = 10
    print("Is variable callable? ", callable(num))


def script_1():
    class student:
        def greet(self):
            print("Hello there")

    std = student()
    print("Is student class callable? ", callable(student))
    print("Is student.greet() callable? ", callable(std.greet))
    print("Is student instance callable? ", callable(std))


def script_2():
    class student:
        def greet(self):
            print("Hello there")

        def __call__(self):
            print("Hello, I am a student.")

    std = student()
    print("Is student instance callable? ", callable(std))
    print(std())


if __name__ == "__main__":
    print("=== __call__(): an instance called like a function ===")
    product()
    print("=== callable() ===")
    callable_function()
    print("=== Test script 1: a class without __call__ ===")
    script_1()
    print("=== Test script 2: a class with __call__ ===")
    script_2()

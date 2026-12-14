#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°7 - Dynamic modification of attributes, of methods and of the code."""


def attributes():
    class A:
        pass
    # Dynamic adding of attribute to class A
    A.x = 1
    a = A()

    # Dynamic adding of attribute to object a
    a.y = 2

    print("Attributes of class A: ", vars(A))
    print("Attributes of instance a: ", vars(a))
    print("a.x =", a.x, "(found in the class), a.y =", a.y, "(in the instance)")


def methods():
    def init(self):          # the function and argument can have any name
        self.x = 1

    class A:
        pass
    setattr(A, '__init__', init)
    a = A()
    print(a.x)


def code():
    def test():
        return "Test old code"
    print(test())
    # ~ test.__code__ = (lambda x : print("Hello", x)).__code__
    test.__code__ = (lambda: "Test new code").__code__
    print(test())


if __name__ == "__main__":
    print("=== Adding attributes to a class and to an object ===")
    attributes()
    print("=== Adding the __init__ method at run time ===")
    methods()
    print("=== Changing the __code__ of a function ===")
    code()

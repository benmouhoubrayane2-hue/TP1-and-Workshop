#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°7 - Application: a class for the management of complex numbers.

ComplexIt defines the special methods that Python calls for the operators: a + b calls
a.__add__(b), abs(a) calls a.__abs__(), print(a) calls a.__str__()...
Correction of the book's code: `sqrt` was used without `from math import sqrt`.
"""
from math import sqrt


class ComplexIt(object):

    def __init__(self, real, imag=0.0):
        self.real = real
        self.imag = imag

    def __add__(self, other):
        return ComplexIt(self.real + other.real,
                         self.imag + other.imag)

    def __sub__(self, other):
        return ComplexIt(self.real - other.real,
                         self.imag - other.imag)

    def __mul__(self, other):
        return ComplexIt(self.real*other.real - self.imag*other.imag,
                         self.imag*other.real + self.real*other.imag)

    def __truediv__(self, other):
        # short forms
        sr, si, orl, oi = self.real, self.imag, other.real, other.imag
        r = float(orl**2 + oi**2)
        return ComplexIt((sr*orl+si*oi)/r, (si*orl-sr*oi)/r)

    def __abs__(self):
        return sqrt(self.real**2 + self.imag**2)

    def __neg__(self):
        # defines -c (c is ComplexIt)
        return ComplexIt(-self.real, -self.imag)

    def __eq__(self, other):
        return self.real == other.real and self.imag == other.imag

    def __ne__(self, other):
        return not self.__eq__(other)

    def __str__(self):
        return '(%g, %g)' % (self.real, self.imag)

    def __repr__(self):
        return 'ComplexIt' + str(self)

    def __pow__(self, power):
        raise NotImplementedError(
            'self**power is not yet impl. for ComplexIt')

    def _illegal(self, op):
        print('illegal operation "%s" for ComplexIt numbers' % op)

    def __gt__(self, other):  self._illegal('>')
    def __ge__(self, other):  self._illegal('>=')
    def __lt__(self, other):  self._illegal('<')
    def __le__(self, other):  self._illegal('<=')


def book_main():
    a = ComplexIt(1, 5)
    b = ComplexIt(3, 2)

    # usual operations
    print(a)
    print(b)
    print(a+b)
    print(a-b)
    print(a*b)
    print(a/b)
    print(a <= b)

    # addition with integer
    x = a + 4.5
    y = a + ComplexIt(4.5, 0)
    print(x, y, x == y)


def checks():
    """The results compared with Python's complex type, and what the class cannot do."""
    a, b = ComplexIt(1, 5), ComplexIt(3, 2)
    ca, cb = complex(1, 5), complex(3, 2)
    same = all(abs(complex(r.real, r.imag) - c) < 1e-12
               for r, c in ((a+b, ca+cb), (a-b, ca-cb), (a*b, ca*cb), (a/b, ca/cb), (-a, -ca)))
    print("Same results as Python's complex for + - * / and -a:", same)
    print("abs(a) =", round(abs(a), 4), "| repr(a) =", repr(a))
    for text, operation in (("4.5 + a", lambda: 4.5 + a), ("a ** 2", lambda: a ** 2)):
        try:
            operation()
        except Exception as error:
            print(f"{text} -> {type(error).__name__}: {error}")
    print("Special methods defined by ComplexIt:",
          ", ".join(n for n in vars(ComplexIt) if n.startswith("__") and callable(vars(ComplexIt)[n])))


if __name__ == "__main__":
    print("=== ComplexIt - main of the book ===")
    book_main()
    print("=== ComplexIt - checks ===")
    checks()

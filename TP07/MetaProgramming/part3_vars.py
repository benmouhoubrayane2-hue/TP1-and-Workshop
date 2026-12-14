#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°7 - The vars() function: the attributes of an object as a dictionary."""


class Student:
    def __init__(self, name='Leo', age=22, course='MBA', city='Mumbai'):
        self.Name = name
        self.Age = age
        self.Course = course
        self.City = city


if __name__ == "__main__":
    print("=== vars() ===")
    obj = Student()
    print('Dictionary output is:', vars(obj))

    obj2 = obj = Student("Samir", 22, "MBB", "Bouira")
    print('Dictionary output is:', vars(obj2))

    vars(obj2)["Age"] = 23                     # vars() gives the real __dict__ of the object
    print('After vars(obj2)["Age"] = 23, obj2.Age =', obj2.Age)

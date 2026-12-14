#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°7 - Extracting Python class details: analyze the execution result."""


class Data:
    """Data Class"""
    d_id = 10


class SubData(Data):
    """SubData Class"""
    sd_id = 20


if __name__ == "__main__":
    print("=== Class details of Data ===")
    print(Data.__class__)
    print(Data.__bases__)
    print(Data.__dict__)
    print(Data.__doc__)

    print("=== Class details of SubData ===")
    print(SubData.__class__)
    print(SubData.__bases__)
    print(SubData.__dict__)
    print(SubData.__doc__)

    print("=== For the analysis ===")
    print("'d_id' in SubData.__dict__:", 'd_id' in SubData.__dict__, "| SubData.d_id =", SubData.d_id)
    print("SubData.__mro__:", SubData.__mro__)

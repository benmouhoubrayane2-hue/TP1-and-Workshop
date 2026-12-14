# Workshop n°7 — Meta programming (reflection)

Reference book, pages 92–98. One program per section of the book: `python <file>.py`.

| Section of the book | Program |
|---|---|
| The `type()` function (scripts 1–4, type created dynamically, documentation of `type()` and `vars()`) | `part1_type.py` |
| Application example: calculate by checking the type of the arguments — improved for integers and real numbers | `part1_calculate.py` |
| The `isinstance()` function (standard types, instance of a class) | `part2_isinstance.py` |
| The `vars()` function | `part3_vars.py` |
| The `dir()` function (module, list, re-test with list/dict/float/no parameters, class, customized `__dir__`) | `part4_dir.py` |
| Extracting Python class details (`__class__`, `__bases__`, `__dict__`, `__doc__`) | `part5_class_details.py` |
| Dynamic modification of attributes, of methods (`setattr`) and of the code (`__code__`) | `part6_dynamic.py` |
| The `__call__()` method and the `callable()` function | `part7_call.py` |
| Application: the `ComplexIt` class for complex numbers | `part8_complexit.py` |

Corrections of the book's code: `list_1` was created as `list_3` and closed with
typographic quotes (isinstance); the customized `__dir__` script returned a value from
`__init__` and called `Student()` without its argument; `ComplexIt` used `sqrt` without
importing it.

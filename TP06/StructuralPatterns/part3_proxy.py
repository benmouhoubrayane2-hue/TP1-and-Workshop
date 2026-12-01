#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Proxy: the program of the reference book.

The Proxy has the same interface as the RealSubject; the client code works with both.
The proxy checks the access before passing the request to the real subject, then logs it.
Correction of the book's code: the constructor's parameter was called `RealSubject`
while the body used `real_subject` (NameError); it is now `real_subject`.
"""


class RealSubject:
    """The RealSubject contains some core business logic (maybe slow or sensitive).
    A Proxy can solve these issues without any change to the RealSubject's code."""

    def request(self):
        print("RealSubject: Handling request.")


class Proxy(RealSubject):
    """The Proxy has an interface identical to the RealSubject."""

    def __init__(self, real_subject):
        self._real_subject = real_subject

    def request(self):
        """Lazy loading, caching, access control, logging... then the real request."""
        if self.check_access():
            self._real_subject.request()
            self.log_access()

    def check_access(self):
        print("Proxy: Checking access prior to firing a real request.")
        return True

    def log_access(self):
        print("Proxy: Logging the time of request.")


def client_code(subject: RealSubject):
    """The client code works with all objects (real subjects and proxies)
    through the same interface."""
    subject.request()


if __name__ == "__main__":
    print("=== Proxy - program of the book ===")
    print("Client: Executing the client code with a real subject:")
    real_subject = RealSubject()
    client_code(real_subject)

    print("")

    print("Client: Executing the same client code with a proxy:")
    proxy = Proxy(real_subject)
    client_code(proxy)

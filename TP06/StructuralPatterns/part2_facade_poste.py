#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Workshop n°6 - Facade, question 2: the two strategies of Algerie Poste.

- Unique counter: every window is a FACADE to all the services (CCP, ADE, Sonelgaz):
  one queue, a customer does all his operations at the same window. The agents must
  know every service, so each operation takes a bit longer.
- Specialized counters: the customer talks to each service's window directly (no
  facade): one window per service, faster agents, but one queue per operation.

A small simulation of a morning shows the strengths and the weaknesses of each one.
"""
import heapq
import random

# minutes needed by a specialist for each operation, and the service that does it
OPERATIONS = {"withdrawal": (2, "CCP"), "transfer": (4, "CCP"),
              "water bill": (3, "ADE"), "elec/gas bill": (3, "Sonelgaz")}
WINDOWS = ["CCP", "ADE", "Sonelgaz"]          # 3 windows in both strategies
GENERALIST = 1.25                             # an agent who does everything is 25 % slower


def customers(n, weights, seed):
    """n customers, one per minute; one or two operations each."""
    rng = random.Random(seed)
    names = list(OPERATIONS)
    result = []
    for minute in range(n):
        ops = rng.choices(names, weights, k=2 if rng.random() < 0.25 else 1)
        result.append((minute, ops))
    return result


def unique_counter(clients):
    """One queue; the first free window does ALL the customer's operations."""
    free = [0.0] * len(WINDOWS)
    waits, busy = [], [0.0] * len(WINDOWS)
    for arrival, ops in clients:
        w = min(range(len(free)), key=lambda i: free[i])
        start = max(arrival, free[w])
        duration = sum(OPERATIONS[op][0] for op in ops) * GENERALIST
        free[w] = start + duration
        busy[w] += duration
        waits.append(start - arrival)
    return waits, max(free), busy, 1


def specialized_counters(clients):
    """One window per service; a customer queues again for each operation."""
    free = {w: 0.0 for w in WINDOWS}
    busy = {w: 0.0 for w in WINDOWS}
    waits = [0.0] * len(clients)
    ready = [(arrival, c, 0) for c, (arrival, ops) in enumerate(clients)]
    heapq.heapify(ready)
    end = 0.0
    while ready:
        t, c, i = heapq.heappop(ready)
        op = clients[c][1][i]
        duration, window = OPERATIONS[op]
        start = max(t, free[window])
        free[window] = start + duration
        busy[window] += duration
        waits[c] += start - t
        end = max(end, free[window])
        if i + 1 < len(clients[c][1]):
            heapq.heappush(ready, (free[window], c, i + 1))
    return waits, end, [busy[w] for w in WINDOWS], 2


def report(title, clients):
    print(f"--- {title}: {len(clients)} customers, 1 per minute ---")
    rows = [("Average wait (min)", lambda r: f"{sum(r[0]) / len(r[0]):.1f}"),
            ("Longest wait (min)", lambda r: f"{max(r[0]):.0f}"),
            ("Last customer leaves (min)", lambda r: f"{r[1]:.0f}"),
            ("Busy % of windows 1/2/3", lambda r: "/".join(f"{100 * b / r[1]:.0f}" for b in r[2])),
            ("Queues for 2 operations", lambda r: str(r[3]))]
    a, b = unique_counter(clients), specialized_counters(clients)
    print(f"{'(spec.: 1=CCP 2=ADE 3=Sonelgaz)':32}{'Unique':>10}{'Specialized':>14}")
    for name, value in rows:
        print(f"{name:32}{value(a):>10}{value(b):>14}")


def main():
    print("=== Facade - question 2: unique counter vs specialized counters ===")
    report("Pension day (mostly CCP withdrawals)", customers(40, [70, 10, 10, 10], seed=1))
    report("Ordinary day (balanced operations)", customers(40, [30, 10, 30, 30], seed=2))


if __name__ == "__main__":
    main()

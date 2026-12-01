# Workshop n°6 — Structural (and behavioral) design patterns

Reference book, pages 83–90. One program per exercise: `python <file>.py`.

| Pattern | Book program | Questions |
|---|---|---|
| Adapter | `part1_adapter.py` | Q2: `part1_adapter_dates.py` (YYYY/MM/DD shown as MM/DD/YYYY and DD/MM/YYYY) |
| Facade | `part2_facade.py` | Q1: `part2_facade_resources.py` (all the student's information in one place) — Q2: `part2_facade_poste.py` (unique counter vs specialized counters) |
| Proxy | `part3_proxy.py` | Q1: `part3_proxy_health_pass.py` (health pass checked before entering) — Q2: `part3_proxy_visa.py` and `visa_proxy_diagram.png` (visa centre between the applicant and the embassy) |
| Strategy | `part4_strategy.py` | Q1: `part4_strategy_studies.py` (moving to the next year, Licence/Master) — Q2: `part4_strategy_credit.py` (credit with or without interest) |
| Observer | `part5_observer.py` | Q1: `part5_observer_department.py` (notifications of new posts) — Q2: `part5_observer_calendar.py` (calendar reminders) |

Correction of the book's code: in the Proxy, the constructor's parameter was named
`RealSubject` while the body used `real_subject` (NameError).

# ⛓️ Parallel plan

Which roadmap tickets can run at the same time, and when the software tickets can be built. Everything between the
markers below is written by `python3 .claude/scripts/reports/roadmap_gantt.py build`, never by hand.

<!-- gantt:plan -->

## <a id="timeline"></a>📆 Timeline

As of 6 Dec 2026: 19 of the 120 tickets are merged. The 101 software tickets left are scheduled in working days of 6 hours, without holidays. The [interactive Gantt chart](gantt/parallel-plan.html) shows every ticket.

| Scenario | Lanes | Review time | Working days | Built by | Review load |
| --- | --- | --- | --- | --- | --- |
| One ticket at a time | 1 | full | 18 | 31 Dec 2026 | 47 % |
| 2 tickets at once | 2 | full | 15 | 25 Dec 2026 | 57 % |
| 3 tickets at once | 3 | full | 15 | 25 Dec 2026 | 56 % |
| 4 tickets at once | 4 | full | 15 | 25 Dec 2026 | 56 % |
| 4 at once, lighter review | 4 | halved off the security-critical code | 11 | 22 Dec 2026 | 38 % |
| 6 at once, lighter review | 6 | halved off the security-critical code | 11 | 22 Dec 2026 | 38 % |

```mermaid
gantt
    title Building the software tickets, by scenario
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    One ticket at a time :serial, 2026-12-06, 2026-12-31
    2 tickets at once :k2, 2026-12-06, 2026-12-25
    3 tickets at once :k3, 2026-12-06, 2026-12-25
    4 tickets at once :k4, 2026-12-06, 2026-12-25
    4 at once lighter review :k4_light, 2026-12-06, 2026-12-22
    6 at once lighter review :k6_light, 2026-12-06, 2026-12-22
```

With 4 tickets at once, every phase overlaps the others:

```mermaid
gantt
    title Phases, 4 tickets at once
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    P0 Foundations (4) :p0, 2026-12-07, 2026-12-07
    P2 Language packs and project setup (12) :p2, 2026-12-07, 2026-12-08
    P3 Rules and specifications (13) :p3, 2026-12-08, 2026-12-10
    P4 Git hosts, project management and credentials (11) :p4, 2026-12-10, 2026-12-14
    P5 Orchestrator and tickets (14) :p5, 2026-12-14, 2026-12-16
    P6 Board, GitFlow and release (13) :p6, 2026-12-16, 2026-12-18
    P7 Project adoption (10) :p7, 2026-12-18, 2026-12-22
    P8 QA persona fleet (7) :p8, 2026-12-22, 2026-12-23
    P9 Distribution, documentation and 1.0 (12) :p9, 2026-12-23, 2026-12-25
    P10 SimpleERP on Harness-Scaffold (5) :p10, 2026-12-25, 2026-12-25
```

## <a id="dependencies"></a>⛓️ Dependencies

**Ready now**, every ticket they need merged:

- T0.01: Repository layout, uv workspace and Apache-2.0 licence
- T0.02: Coding rules of SimpleERP's AGENT.md and their convention tests
- T0.03: CI on Windows, macOS and Linux
- T0.04: Bootstrap harness to build Harness-Scaffold
- T2.01: Language pack interface
- T2.02: Python pack
- T2.03: TypeScript pack
- T2.04: Several packs in one repository
- T2.10: Question catalogue of the requirements interview, functional and technical, and its coverage of SimpleERP
- T2.11: Interview skill rendered for each AI coding tool, writing INTERVIEW.md

**Critical path**, 20 tickets and 21 hours of work: the floor, whatever the number of lanes.

T2.01 › T2.05 › T3.01 › T3.07 › T4.01 › T4.04 › T4.06 › T5.01 › T5.05 › T5.09 › T6.01 › T6.05 › T7.01 › T7.05 › T8.01 › T8.05 › T9.01 › T9.05 › T9.08 › T10.01

**Waves**: a ticket's wave is one more than the latest wave of the tickets it needs. Tickets of a wave can run together when they share no area.

| Wave | Tickets | Count |
| --- | --- | --- |
| 1 | T0.01 T0.02 T0.03 T0.04 T2.01 T2.02 T2.03 T2.04 T2.10 T2.11 | 10 |
| 2 | T2.05 T2.06 T2.07 T2.08 T2.09 T2.12 | 6 |
| 3 | T3.01 T3.02 T3.03 T3.04 T3.05 T3.06 | 6 |
| 4 | T3.07 T3.08 T3.09 T3.10 T3.11 T3.12 T3.13 | 7 |
| 5 | T4.01 T4.02 T4.03 T4.08 | 4 |
| 6 | T4.04 T4.05 T4.09 T4.10 | 4 |
| 7 | T4.06 T4.07 T4.11 | 3 |
| 8 | T5.01 T5.02 T5.03 T5.04 | 4 |
| 9 | T5.05 T5.06 T5.07 T5.08 T5.14 | 5 |
| 10 | T5.09 T5.10 T5.11 T5.12 T5.13 | 5 |
| 11 | T6.01 T6.02 T6.03 T6.04 T6.08 T6.09 | 6 |
| 12 | T6.05 T6.06 T6.07 T6.10 T6.11 T6.12 T6.13 | 7 |
| 13 | T7.01 T7.02 T7.03 T7.04 T7.08 T7.09 | 6 |
| 14 | T7.05 T7.06 T7.07 T7.10 | 4 |
| 15 | T8.01 T8.02 T8.03 T8.04 | 4 |
| 16 | T8.05 T8.06 T8.07 | 3 |
| 17 | T9.01 T9.02 T9.03 T9.04 | 4 |
| 18 | T9.05 T9.06 T9.07 T9.09 | 4 |
| 19 | T9.08 T9.10 T9.11 T9.12 | 4 |
| 20 | T10.01 T10.02 T10.03 T10.04 T10.05 | 5 |

## <a id="external"></a>🤝 External acceptance

0 software tickets are built and tested here first, but their acceptance waits for an external item: a partner, a real company or a certification. 0 more only exist once an external item has happened. These keep the dates of the roadmap: parallel work does not move them.

```mermaid
gantt
    title External acceptance
    dateFormat YYYY-MM-DD
    axisFormat %b %Y
    section Software
    101 tickets, 4 at once :sw, 2026-12-06, 2026-12-25
```

| Item | Date | Tickets waiting for it | Tickets after it |
| --- | --- | --- | --- |

<!-- /gantt:plan -->

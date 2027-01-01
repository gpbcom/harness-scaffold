# 🛣️ Parallel plan

Which roadmap tickets can run at the same time, and when the software tickets can be built. Everything between the
markers below is written by `python3 .claude/scripts/reports/roadmap_gantt.py build`, never by hand.

<!-- gantt:plan -->

## <a id="timeline"></a>🛣️ Timeline

As of 1 Jan 2027: 221 of the 243 tickets are merged. The 22 software tickets left are scheduled in working days of 6 hours, without holidays. The [interactive Gantt chart](gantt/parallel-plan.html) shows every ticket.

| Scenario | Lanes | Review time | Working days | Built by | Review load |
| --- | --- | --- | --- | --- | --- |
| One ticket at a time | 1 | full | 5 | 7 Jan 2027 | 50 % |
| 2 tickets at once | 2 | full | 4 | 6 Jan 2027 | 61 % |
| 3 tickets at once | 3 | full | 4 | 6 Jan 2027 | 60 % |
| 4 tickets at once | 4 | full | 4 | 6 Jan 2027 | 60 % |
| 4 at once, lighter review | 4 | halved off the security-critical code | 3 | 5 Jan 2027 | 41 % |
| 6 at once, lighter review | 6 | halved off the security-critical code | 3 | 5 Jan 2027 | 41 % |

```mermaid
gantt
    title Building the software tickets, by scenario
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    One ticket at a time :serial, 2027-01-01, 2027-01-07
    2 tickets at once :k2, 2027-01-01, 2027-01-06
    3 tickets at once :k3, 2027-01-01, 2027-01-06
    4 tickets at once :k4, 2027-01-01, 2027-01-06
    4 at once lighter review :k4_light, 2027-01-01, 2027-01-05
    6 at once lighter review :k6_light, 2027-01-01, 2027-01-05
```

With 4 tickets at once, every phase overlaps the others:

```mermaid
gantt
    title Phases, 4 tickets at once
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    P0 Foundations (4) :p0, 2027-01-01, 2027-01-01
    P9 Distribution, documentation and 1.0 (11) :p9, 2027-01-01, 2027-01-05
    P10 SimpleERP on Harness-Scaffold (7) :p10, 2027-01-05, 2027-01-06
```

## <a id="dependencies"></a>⛓️ Dependencies

**Ready now**, every ticket they need merged:

- T0.01: Repository layout, uv workspace and Apache-2.0 licence
- T0.02: Coding rules of SimpleERP's AGENT.md and their convention tests
- T0.03: CI on Windows, macOS and Linux
- T0.04: Bootstrap harness to build Harness-Scaffold
- T9.71: No field of a Pydantic model is a dictionary
- T9.80: The open tickets of another harness carried over

**Critical path**, 10 tickets and 14 hours of work: the floor, whatever the number of lanes.

T9.71 › T9.74 › T9.78 › T9.79 › T9.70 › T10.01 › T10.07 › T10.03 › T10.06 › T10.05

**Waves**: a ticket's wave is one more than the latest wave of the tickets it needs. Tickets of a wave can run together when they share no area.

| Wave | Tickets | Count |
| --- | --- | --- |
| 1 | T0.01 T0.02 T0.03 T0.04 T9.71 T9.80 | 6 |
| 2 | T9.72 T9.73 T9.74 T9.75 T9.76 | 5 |
| 3 | T9.77 T9.78 | 2 |
| 4 | T9.79 | 1 |
| 5 | T9.70 | 1 |
| 6 | T10.01 T10.02 T10.04 | 3 |
| 7 | T10.07 | 1 |
| 8 | T10.03 | 1 |
| 9 | T10.06 | 1 |
| 10 | T10.05 | 1 |

## <a id="external"></a>☑️ External acceptance

0 software tickets are built and tested here first, but their acceptance waits for an external item: a partner, a real company or a certification. 0 more only exist once an external item has happened. These keep the dates of the roadmap: parallel work does not move them.

```mermaid
gantt
    title External acceptance
    dateFormat YYYY-MM-DD
    axisFormat %b %Y
    section Software
    22 tickets, 4 at once :sw, 2027-01-01, 2027-01-06
```

| Item | Date | Tickets waiting for it | Tickets after it |
| --- | --- | --- | --- |

<!-- /gantt:plan -->

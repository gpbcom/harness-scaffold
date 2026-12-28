# 🛣️ Parallel plan

Which roadmap tickets can run at the same time, and when the software tickets can be built. Everything between the
markers below is written by `python3 .claude/scripts/reports/roadmap_gantt.py build`, never by hand.

<!-- gantt:plan -->

## <a id="timeline"></a>🛣️ Timeline

As of 25 Dec 2026: 162 of the 176 tickets are merged. The 14 software tickets left are scheduled in working days of 6 hours, without holidays. The [interactive Gantt chart](gantt/parallel-plan.html) shows every ticket.

| Scenario | Lanes | Review time | Working days | Built by | Review load |
| --- | --- | --- | --- | --- | --- |
| One ticket at a time | 1 | full | 2 | 29 Dec 2026 | 47 % |
| 2 tickets at once | 2 | full | 2 | 28 Dec 2026 | 62 % |
| 3 tickets at once | 3 | full | 2 | 28 Dec 2026 | 60 % |
| 4 tickets at once | 4 | full | 2 | 29 Dec 2026 | 57 % |
| 4 at once, lighter review | 4 | halved off the security-critical code | 2 | 28 Dec 2026 | 38 % |
| 6 at once, lighter review | 6 | halved off the security-critical code | 2 | 28 Dec 2026 | 38 % |

```mermaid
gantt
    title Building the software tickets, by scenario
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    One ticket at a time :serial, 2026-12-25, 2026-12-29
    2 tickets at once :k2, 2026-12-25, 2026-12-28
    3 tickets at once :k3, 2026-12-25, 2026-12-28
    4 tickets at once :k4, 2026-12-25, 2026-12-29
    4 at once lighter review :k4_light, 2026-12-25, 2026-12-28
    6 at once lighter review :k6_light, 2026-12-25, 2026-12-28
```

With 4 tickets at once, every phase overlaps the others:

```mermaid
gantt
    title Phases, 4 tickets at once
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    P0 Foundations (4) :p0, 2026-12-25, 2026-12-28
    P5 Orchestrator and tickets (1) :p5, 2026-12-25, 2026-12-25
    P9 Distribution, documentation and 1.0 (4) :p9, 2026-12-25, 2026-12-25
    P10 SimpleERP on Harness-Scaffold (5) :p10, 2026-12-25, 2026-12-29
```

## <a id="dependencies"></a>⛓️ Dependencies

**Ready now**, every ticket they need merged:

- T0.01: Repository layout, uv workspace and Apache-2.0 licence
- T0.02: Coding rules of SimpleERP's AGENT.md and their convention tests
- T0.03: CI on Windows, macOS and Linux
- T0.04: Bootstrap harness to build Harness-Scaffold
- T5.27: Parity with the bootstrap harness
- T9.08: User manual
- T9.10: Documentation site published at each release
- T9.11: README with the owner's logo

**Critical path**, 5 tickets and 5 hours of work: the floor, whatever the number of lanes.

T9.08 › T9.12 › T10.01 › T10.03 › T10.05

**Waves**: a ticket's wave is one more than the latest wave of the tickets it needs. Tickets of a wave can run together when they share no area.

| Wave | Tickets | Count |
| --- | --- | --- |
| 1 | T0.01 T0.02 T0.03 T0.04 T5.27 T9.08 T9.10 T9.11 | 8 |
| 2 | T9.12 | 1 |
| 3 | T10.01 T10.02 T10.04 | 3 |
| 4 | T10.03 | 1 |
| 5 | T10.05 | 1 |

## <a id="external"></a>☑️ External acceptance

0 software tickets are built and tested here first, but their acceptance waits for an external item: a partner, a real company or a certification. 0 more only exist once an external item has happened. These keep the dates of the roadmap: parallel work does not move them.

```mermaid
gantt
    title External acceptance
    dateFormat YYYY-MM-DD
    axisFormat %b %Y
    section Software
    14 tickets, 4 at once :sw, 2026-12-25, 2026-12-29
```

| Item | Date | Tickets waiting for it | Tickets after it |
| --- | --- | --- | --- |

<!-- /gantt:plan -->

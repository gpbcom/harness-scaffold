# ⛓️ Parallel plan

Which roadmap tickets can run at the same time, and when the software tickets can be built. Everything between the
markers below is written by `python3 .claude/scripts/reports/roadmap_gantt.py build`, never by hand.

<!-- gantt:plan -->

## <a id="timeline"></a>📆 Timeline

As of 22 Dec 2026: 114 of the 176 tickets are merged. The 62 software tickets left are scheduled in working days of 6 hours, without holidays. The [interactive Gantt chart](gantt/parallel-plan.html) shows every ticket.

| Scenario | Lanes | Review time | Working days | Built by | Review load |
| --- | --- | --- | --- | --- | --- |
| One ticket at a time | 1 | full | 11 | 6 Jan 2027 | 47 % |
| 2 tickets at once | 2 | full | 6 | 29 Dec 2026 | 91 % |
| 3 tickets at once | 3 | full | 6 | 29 Dec 2026 | 90 % |
| 4 tickets at once | 4 | full | 6 | 29 Dec 2026 | 90 % |
| 4 at once, lighter review | 4 | halved off the security-critical code | 3 | 25 Dec 2026 | 79 % |
| 6 at once, lighter review | 6 | halved off the security-critical code | 3 | 25 Dec 2026 | 78 % |

```mermaid
gantt
    title Building the software tickets, by scenario
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    One ticket at a time :serial, 2026-12-22, 2027-01-06
    2 tickets at once :k2, 2026-12-22, 2026-12-29
    3 tickets at once :k3, 2026-12-22, 2026-12-29
    4 tickets at once :k4, 2026-12-22, 2026-12-29
    4 at once lighter review :k4_light, 2026-12-22, 2026-12-25
    6 at once lighter review :k6_light, 2026-12-22, 2026-12-25
```

With 4 tickets at once, every phase overlaps the others:

```mermaid
gantt
    title Phases, 4 tickets at once
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    P0 Foundations (4) :p0, 2026-12-25, 2026-12-29
    P3 Rules and specifications (3) :p3, 2026-12-22, 2026-12-25
    P5 Orchestrator and tickets (17) :p5, 2026-12-22, 2026-12-29
    P6 Board, GitFlow and release (13) :p6, 2026-12-22, 2026-12-28
    P7 Project adoption (6) :p7, 2026-12-22, 2026-12-24
    P8 QA persona fleet (3) :p8, 2026-12-22, 2026-12-24
    P9 Distribution, documentation and 1.0 (11) :p9, 2026-12-22, 2026-12-28
    P10 SimpleERP on Harness-Scaffold (5) :p10, 2026-12-28, 2026-12-29
```

## <a id="dependencies"></a>⛓️ Dependencies

**Ready now**, every ticket they need merged:

- T0.01: Repository layout, uv workspace and Apache-2.0 licence
- T0.02: Coding rules of SimpleERP's AGENT.md and their convention tests
- T0.03: CI on Windows, macOS and Linux
- T0.04: Bootstrap harness to build Harness-Scaffold
- T3.11: Screenshots of the mock-ups per device and theme
- T3.38: Every persona and entity used, and named once
- T5.09: Review and the person's push approval
- T5.12: Timings, tokens and the efficiency report
- T5.13: Specifications generated from INTERVIEW.md by writer and reviewer agents
- T5.26: An adapter for an open, multi-provider coding agent
- T5.31: This repository's specification and ticket pages restyled from the icon list
- T6.07: Customer issue forms and the approval label
- T6.08: People and their approval roles
- T7.05: Code conventions inferred by an agent
- T7.11: Importers from BMAD and OpenSpec
- T8.05: Deterministic verdicts
- T9.03: Homebrew tap
- T9.04: winget and Scoop
- T9.06: Checksums and signing

**Critical path**, 13 tickets and 14 hours of work: the floor, whatever the number of lanes.

T5.09 › T5.10 › T5.15 › T5.18 › T5.17 › T5.19 › T9.08 › T9.10 › T9.11 › T9.12 › T10.01 › T10.03 › T10.05

**Waves**: a ticket's wave is one more than the latest wave of the tickets it needs. Tickets of a wave can run together when they share no area.

| Wave | Tickets | Count |
| --- | --- | --- |
| 1 | T0.01 T0.02 T0.03 T0.04 T3.11 T3.38 T5.09 T5.12 T5.13 T5.26 T5.31 T6.07 T6.08 T7.05 T7.11 T8.05 T9.03 T9.04 T9.06 | 19 |
| 2 | T3.12 T5.10 T5.24 T5.25 T5.29 T6.09 T6.11 T6.15 T7.07 T7.08 T8.06 T9.05 | 12 |
| 3 | T5.15 T5.23 T6.02 T6.04 T7.09 T8.07 T9.07 | 7 |
| 4 | T5.18 T5.20 T5.21 T6.03 T6.10 T6.14 T6.16 T7.10 | 8 |
| 5 | T5.17 T6.12 T6.13 T9.15 | 4 |
| 6 | T5.19 T9.13 | 2 |
| 7 | T5.27 T9.08 | 2 |
| 8 | T9.10 | 1 |
| 9 | T9.11 | 1 |
| 10 | T9.12 | 1 |
| 11 | T10.01 T10.02 T10.04 | 3 |
| 12 | T10.03 | 1 |
| 13 | T10.05 | 1 |

## <a id="external"></a>🤝 External acceptance

0 software tickets are built and tested here first, but their acceptance waits for an external item: a partner, a real company or a certification. 0 more only exist once an external item has happened. These keep the dates of the roadmap: parallel work does not move them.

```mermaid
gantt
    title External acceptance
    dateFormat YYYY-MM-DD
    axisFormat %b %Y
    section Software
    62 tickets, 4 at once :sw, 2026-12-22, 2026-12-29
```

| Item | Date | Tickets waiting for it | Tickets after it |
| --- | --- | --- | --- |

<!-- /gantt:plan -->

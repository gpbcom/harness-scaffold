# 🛣️ Parallel plan

Which roadmap tickets can run at the same time, and when the software tickets can be built. Everything between the
markers below is written by `python3 .claude/scripts/reports/roadmap_gantt.py build`, never by hand.

<!-- gantt:plan -->

## <a id="timeline"></a>🛣️ Timeline

As of 17 Dec 2026: 72 of the 175 tickets are merged. The 103 software tickets left are scheduled in working days of 6 hours, without holidays. The [interactive Gantt chart](gantt/parallel-plan.html) shows every ticket.

| Scenario | Lanes | Review time | Working days | Built by | Review load |
| --- | --- | --- | --- | --- | --- |
| One ticket at a time | 1 | full | 18 | 12 Jan 2027 | 47 % |
| 2 tickets at once | 2 | full | 9 | 30 Dec 2026 | 92 % |
| 3 tickets at once | 3 | full | 9 | 29 Dec 2026 | 98 % |
| 4 tickets at once | 4 | full | 9 | 29 Dec 2026 | 98 % |
| 4 at once, lighter review | 4 | halved off the security-critical code | 5 | 24 Dec 2026 | 79 % |
| 6 at once, lighter review | 6 | halved off the security-critical code | 5 | 24 Dec 2026 | 83 % |

```mermaid
gantt
    title Building the software tickets, by scenario
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    One ticket at a time :serial, 2026-12-17, 2027-01-12
    2 tickets at once :k2, 2026-12-17, 2026-12-30
    3 tickets at once :k3, 2026-12-17, 2026-12-29
    4 tickets at once :k4, 2026-12-17, 2026-12-29
    4 at once lighter review :k4_light, 2026-12-17, 2026-12-24
    6 at once lighter review :k6_light, 2026-12-17, 2026-12-24
```

With 4 tickets at once, every phase overlaps the others:

```mermaid
gantt
    title Phases, 4 tickets at once
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    P0 Foundations (4) :p0, 2026-12-24, 2026-12-25
    P3 Rules and specifications (19) :p3, 2026-12-17, 2026-12-28
    P4 Git hosts, project management and credentials (3) :p4, 2026-12-17, 2026-12-28
    P5 Orchestrator and tickets (23) :p5, 2026-12-17, 2026-12-29
    P6 Board, GitFlow and release (16) :p6, 2026-12-21, 2026-12-29
    P7 Project adoption (11) :p7, 2026-12-18, 2026-12-24
    P8 QA persona fleet (7) :p8, 2026-12-17, 2026-12-29
    P9 Distribution, documentation and 1.0 (15) :p9, 2026-12-17, 2026-12-28
    P10 SimpleERP on Harness-Scaffold (5) :p10, 2026-12-28, 2026-12-29
```

## <a id="dependencies"></a>⛓️ Dependencies

**Ready now**, every ticket they need merged:

- T0.01: Repository layout, uv workspace and Apache-2.0 licence
- T0.02: Coding rules of SimpleERP's AGENT.md and their convention tests
- T0.03: CI on Windows, macOS and Linux
- T0.04: Bootstrap harness to build Harness-Scaffold
- T3.04: Byte budget of what every session loads
- T3.08: Retro-specs
- T3.09: Graphical interfaces declared and GUI screen specifications
- T3.13: Hook catalogue
- T3.24: Structural rules through a multi-language syntax-tree engine
- T3.25: A rule added from the chat
- T3.26: Rule packs, rules turned off with their reason, and adoption backlogs
- T3.28: A generic language pack
- T3.31: The common layer for any AI coding tool
- T3.32: Clarification questions in place of refusals
- T3.35: What a change touches
- T3.37: Change proposals as deltas, opt-in
- T4.07: CI pipeline per Git host
- T4.11: GitLab issues and boards adapter
- T5.07: Run and integrate a ticket
- T5.08: Done check from the language packs
- T5.22: Plan questions
- T5.26: An adapter for an open, multi-provider coding agent
- T5.28: Interview facilitation
- T6.05: Branch verdicts and prune
- T6.08: People and their approval roles
- T7.01: Scan of an existing project
- T8.01: Fleet contracts
- T9.14: Telemetry, opt-in and off by default

**Critical path**, 15 tickets and 16 hours of work: the floor, whatever the number of lanes.

T5.28 › T5.30 › T5.09 › T5.10 › T5.15 › T5.18 › T5.17 › T5.19 › T9.08 › T9.10 › T9.11 › T9.12 › T10.01 › T10.03 › T10.05

**Waves**: a ticket's wave is one more than the latest wave of the tickets it needs. Tickets of a wave can run together when they share no area.

| Wave | Tickets | Count |
| --- | --- | --- |
| 1 | T0.01 T0.02 T0.03 T0.04 T3.04 T3.08 T3.09 T3.13 T3.24 T3.25 T3.26 T3.28 T3.31 T3.32 T3.35 T3.37 T4.07 T4.11 T5.07 T5.08 T5.22 T5.26 T5.28 T6.05 T6.08 T7.01 T8.01 T9.14 | 28 |
| 2 | T3.10 T3.30 T3.33 T3.34 T3.36 T4.17 T5.11 T5.30 T6.06 T6.09 T7.02 T7.03 T7.04 T7.05 T7.06 T8.02 T8.03 T8.04 T9.01 T9.02 T9.09 | 21 |
| 3 | T3.11 T5.09 T5.12 T5.13 T5.23 T5.31 T6.01 T7.07 T7.11 T8.05 T9.03 T9.04 T9.06 | 13 |
| 4 | T3.12 T5.10 T5.24 T5.25 T5.29 T6.07 T6.10 T6.11 T6.15 T7.08 T8.06 T9.05 | 12 |
| 5 | T5.15 T6.02 T6.04 T7.09 T8.07 T9.07 | 6 |
| 6 | T5.18 T5.20 T5.21 T6.03 T6.14 T6.16 T7.10 | 7 |
| 7 | T5.17 T6.12 T6.13 T9.15 | 4 |
| 8 | T5.19 T9.13 | 2 |
| 9 | T5.27 T9.08 | 2 |
| 10 | T9.10 | 1 |
| 11 | T9.11 | 1 |
| 12 | T9.12 | 1 |
| 13 | T10.01 T10.02 T10.04 | 3 |
| 14 | T10.03 | 1 |
| 15 | T10.05 | 1 |

## <a id="external"></a>☑️ External acceptance

0 software tickets are built and tested here first, but their acceptance waits for an external item: a partner, a real company or a certification. 0 more only exist once an external item has happened. These keep the dates of the roadmap: parallel work does not move them.

```mermaid
gantt
    title External acceptance
    dateFormat YYYY-MM-DD
    axisFormat %b %Y
    section Software
    103 tickets, 4 at once :sw, 2026-12-17, 2026-12-29
```

| Item | Date | Tickets waiting for it | Tickets after it |
| --- | --- | --- | --- |

<!-- /gantt:plan -->

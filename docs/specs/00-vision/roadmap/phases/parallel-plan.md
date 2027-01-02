# 🛣️ Parallel plan

Which roadmap tickets can run at the same time, and when the software tickets can be built. Everything between the
markers below is written by `python3 .claude/scripts/reports/roadmap_gantt.py build`, never by hand.

<!-- gantt:plan -->

## <a id="timeline"></a>🛣️ Timeline

As of 2 Jan 2027: 224 of the 252 tickets are merged. The 28 software tickets left are scheduled in working days of 6 hours, without holidays. The [interactive Gantt chart](gantt/parallel-plan.html) shows every ticket.

| Scenario | Lanes | Review time | Working days | Built by | Review load |
| --- | --- | --- | --- | --- | --- |
| One ticket at a time | 1 | full | 7 | 12 Jan 2027 | 52 % |
| 2 tickets at once | 2 | full | 5 | 11 Jan 2027 | 63 % |
| 3 tickets at once | 3 | full | 5 | 11 Jan 2027 | 62 % |
| 4 tickets at once | 4 | full | 5 | 11 Jan 2027 | 62 % |
| 4 at once, lighter review | 4 | halved off the security-critical code | 4 | 7 Jan 2027 | 43 % |
| 6 at once, lighter review | 6 | halved off the security-critical code | 4 | 7 Jan 2027 | 43 % |

```mermaid
gantt
    title Building the software tickets, by scenario
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    One ticket at a time :serial, 2027-01-02, 2027-01-12
    2 tickets at once :k2, 2027-01-02, 2027-01-11
    3 tickets at once :k3, 2027-01-02, 2027-01-11
    4 tickets at once :k4, 2027-01-02, 2027-01-11
    4 at once lighter review :k4_light, 2027-01-02, 2027-01-07
    6 at once lighter review :k6_light, 2027-01-02, 2027-01-07
```

With 4 tickets at once, every phase overlaps the others:

```mermaid
gantt
    title Phases, 4 tickets at once
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    P0 Foundations (4) :p0, 2027-01-04, 2027-01-05
    P9 Distribution, documentation and 1.0 (17) :p9, 2027-01-04, 2027-01-08
    P10 SimpleERP on Harness-Scaffold (7) :p10, 2027-01-08, 2027-01-11
```

## <a id="dependencies"></a>⛓️ Dependencies

**Ready now**, every ticket they need merged:

- T0.01: Repository layout, uv workspace and Apache-2.0 licence
- T0.02: Coding rules of the source project's AGENT.md and their convention tests
- T0.03: CI on Windows, macOS and Linux
- T0.04: Bootstrap harness to build Harness-Scaffold
- T9.73: The queues of a run, measured
- T9.74: Only what a fix changed, verified between full runs
- T9.76: The test job of the generated pipelines split into shards
- T9.80: The open tickets of another harness carried over
- T9.81: The screencast in colour, with every command and its menu
- T9.83: Adoption reads the instructions, settings and hooks of every AI tool
- T9.84: Every tool's hooks, role guard in CI and status line, or their fallback
- T9.85: Structured output, sandbox, tokens, MCP client, rule layout and rate-limit answers on every tool, or their…

**Critical path**, 12 tickets and 17 hours of work: the floor, whatever the number of lanes.

T9.74 › T9.78 › T9.79 › T9.87 › T9.88 › T9.89 › T9.70 › T10.01 › T10.07 › T10.03 › T10.06 › T10.05

**Waves**: a ticket's wave is one more than the latest wave of the tickets it needs. Tickets of a wave can run together when they share no area.

| Wave | Tickets | Count |
| --- | --- | --- |
| 1 | T0.01 T0.02 T0.03 T0.04 T9.73 T9.74 T9.76 T9.80 T9.81 T9.83 T9.84 T9.85 | 12 |
| 2 | T9.77 T9.78 T9.86 | 3 |
| 3 | T9.79 T9.82 | 2 |
| 4 | T9.87 | 1 |
| 5 | T9.88 | 1 |
| 6 | T9.89 | 1 |
| 7 | T9.70 | 1 |
| 8 | T10.01 T10.02 T10.04 | 3 |
| 9 | T10.07 | 1 |
| 10 | T10.03 | 1 |
| 11 | T10.06 | 1 |
| 12 | T10.05 | 1 |

## <a id="external"></a>☑️ External acceptance

0 software tickets are built and tested here first, but their acceptance waits for an external item: a partner, a real company or a certification. 0 more only exist once an external item has happened. These keep the dates of the roadmap: parallel work does not move them.

```mermaid
gantt
    title External acceptance
    dateFormat YYYY-MM-DD
    axisFormat %b %Y
    section Software
    28 tickets, 4 at once :sw, 2027-01-02, 2027-01-11
```

| Item | Date | Tickets waiting for it | Tickets after it |
| --- | --- | --- | --- |

<!-- /gantt:plan -->

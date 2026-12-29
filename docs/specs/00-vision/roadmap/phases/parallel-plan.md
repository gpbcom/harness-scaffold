# 🛣️ Parallel plan

Which roadmap tickets can run at the same time, and when the software tickets can be built. Everything between the
markers below is written by `python3 .claude/scripts/reports/roadmap_gantt.py build`, never by hand.

<!-- gantt:plan -->

## <a id="timeline"></a>🛣️ Timeline

As of 28 Dec 2026: 167 of the 232 tickets are merged. The 65 software tickets left are scheduled in working days of 6 hours, without holidays. The [interactive Gantt chart](gantt/parallel-plan.html) shows every ticket.

| Scenario | Lanes | Review time | Working days | Built by | Review load |
| --- | --- | --- | --- | --- | --- |
| One ticket at a time | 1 | full | 12 | 13 Jan 2027 | 50 % |
| 2 tickets at once | 2 | full | 8 | 6 Jan 2027 | 80 % |
| 3 tickets at once | 3 | full | 7 | 6 Jan 2027 | 83 % |
| 4 tickets at once | 4 | full | 8 | 6 Jan 2027 | 82 % |
| 4 at once, lighter review | 4 | halved off the security-critical code | 5 | 4 Jan 2027 | 61 % |
| 6 at once, lighter review | 6 | halved off the security-critical code | 5 | 4 Jan 2027 | 60 % |

```mermaid
gantt
    title Building the software tickets, by scenario
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    One ticket at a time :serial, 2026-12-28, 2027-01-13
    2 tickets at once :k2, 2026-12-28, 2027-01-06
    3 tickets at once :k3, 2026-12-28, 2027-01-06
    4 tickets at once :k4, 2026-12-28, 2027-01-06
    4 at once lighter review :k4_light, 2026-12-28, 2027-01-04
    6 at once lighter review :k6_light, 2026-12-28, 2027-01-04
```

With 4 tickets at once, every phase overlaps the others:

```mermaid
gantt
    title Phases, 4 tickets at once
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    P0 Foundations (4) :p0, 2026-12-29, 2026-12-30
    P9 Distribution, documentation and 1.0 (56) :p9, 2026-12-28, 2027-01-05
    P10 SimpleERP on Harness-Scaffold (5) :p10, 2027-01-05, 2027-01-06
```

## <a id="dependencies"></a>⛓️ Dependencies

**Ready now**, every ticket they need merged:

- T0.01: Repository layout, uv workspace and Apache-2.0 licence
- T0.02: Coding rules of SimpleERP's AGENT.md and their convention tests
- T0.03: CI on Windows, macOS and Linux
- T0.04: Bootstrap harness to build Harness-Scaffold
- T9.16: Error and retry decorators of core
- T9.17: One agent kind per role
- T9.18: A throwaway worktree for read-only calls
- T9.27: The other runnables
- T9.30: The desktop capabilities of the adapters and the notification sink
- T9.31: Pull request comments, answers and a lease push on every Git host
- T9.34: The QA fleet on a pull request's build
- T9.35: The read-only hscaffold MCP server
- T9.36: One plugin bundle for both desktop apps, and the setup skill
- T9.38: Team-owned files and name clashes at adoption
- T9.39: MCP and settings files merged key by key, TOML included, and MCP servers checked
- T9.40: Pluggable capture
- T9.41: The pack index and pack licences
- T9.42: Generated files that follow the vendors' practice
- T9.43: Untrusted content in agent briefs
- T9.51: A replay suite and a plain-session baseline
- T9.53: The machine throttle and the heavy checks
- T9.54: The watch and the progress report
- T9.55: Re-runs and plan checks
- T9.56: Blocker claims proved before a file changes hands
- T9.57: The start rule and groups
- T9.58: The roadmap's parallel plan
- T9.59: Review and verdicts
- T9.60: Finish and the fix-up commit
- T9.61: Git calls, the branch sync and the board refresh
- T9.62: Git hooks and agent hooks
- T9.63: Lessons and document checks
- T9.64: Release definitions and their check
- T9.65: A release's artefacts, built by the language packs
- T9.67: The published benchmark

**Critical path**, 12 tickets and 16 hours of work: the floor, whatever the number of lanes.

T9.38 › T9.44 › T9.45 › T9.48 › T9.49 › T9.52 › T9.68 › T9.69 › T9.70 › T10.01 › T10.03 › T10.05

**Waves**: a ticket's wave is one more than the latest wave of the tickets it needs. Tickets of a wave can run together when they share no area.

| Wave | Tickets | Count |
| --- | --- | --- |
| 1 | T0.01 T0.02 T0.03 T0.04 T9.16 T9.17 T9.18 T9.27 T9.30 T9.31 T9.34 T9.35 T9.36 T9.38 T9.39 T9.40 T9.41 T9.42 T9.43 T9.51 T9.53 T9.54 T9.55 T9.56 T9.57 T9.58 T9.59 T9.60 T9.61 T9.62 T9.63 T9.64 T9.65 T9.67 | 34 |
| 2 | T9.19 T9.24 T9.44 T9.46 T9.66 T9.71 | 6 |
| 3 | T9.20 T9.21 T9.22 T9.23 T9.25 T9.29 T9.32 T9.45 T9.47 T9.50 | 10 |
| 4 | T9.26 T9.33 T9.37 T9.48 | 4 |
| 5 | T9.28 T9.49 | 2 |
| 6 | T9.52 | 1 |
| 7 | T9.68 | 1 |
| 8 | T9.69 | 1 |
| 9 | T9.70 | 1 |
| 10 | T10.01 T10.02 T10.04 | 3 |
| 11 | T10.03 | 1 |
| 12 | T10.05 | 1 |

## <a id="external"></a>☑️ External acceptance

0 software tickets are built and tested here first, but their acceptance waits for an external item: a partner, a real company or a certification. 0 more only exist once an external item has happened. These keep the dates of the roadmap: parallel work does not move them.

```mermaid
gantt
    title External acceptance
    dateFormat YYYY-MM-DD
    axisFormat %b %Y
    section Software
    65 tickets, 4 at once :sw, 2026-12-28, 2027-01-06
```

| Item | Date | Tickets waiting for it | Tickets after it |
| --- | --- | --- | --- |

<!-- /gantt:plan -->

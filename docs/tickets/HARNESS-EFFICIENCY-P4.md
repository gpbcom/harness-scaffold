<div align="center">

# 🎛️ Harness efficiency: P4 Git hosts, project management and credentials

**How well the ticket harness delivered phase P4, where its time and tokens went, and the levers that would make
the next phase cheaper and faster.**

![Phase](https://img.shields.io/badge/phase-P4-475569) ![Tickets](https://img.shields.io/badge/tickets-17%2F17%20merged-15803d) ![Tokens](https://img.shields.io/badge/tokens-409.98M-6d28d9) ![Rule](https://img.shields.io/badge/rule-TKT--30-1d4ed8)

</div>

> [!NOTE]
> 🟡 All 17 tickets of P4 are merged, with 24.12M tokens per ticket (P2 28.75M) and no failing CI check but cancelled
> runs. But the agent time per ticket rose to 3h09m27s (P2 1h14m33s): the whole test suite that every Verify round runs
> grew from 67.73s to 585.85s, so Verify took 13h22m16s (P2 1h33m02s), and six project-management adapters waited
> about a day for the start rule's fix (#323). Of the 38 lessons met in the window, 33 are closed, 4 still 🔴 open.
> Written on 2026-12-21 by the `harness-efficiency` skill from
> `python3 .claude/scripts/reports/efficiency.py collect --phase P4` (TKT-30). Every number below comes from that
> output; what it could not know is written as **not known** (TKT-8). P3 has no report yet, so P4 is compared with
> [the P2 report](HARNESS-EFFICIENCY-P2.md), lever by lever.

## 📑 Table of contents

- [📊 Phase at a glance](#-phase-at-a-glance)
- [⏱️ Where the time went](#️-where-the-time-went)
- [🪙 Where the tokens went](#-where-the-tokens-went)
- [🔁 Rework](#-rework)
- [🧱 Harness gaps met during the phase](#-harness-gaps-met-during-the-phase)
- [👤 The person's load](#-the-persons-load)
- [🎛️ Levers to improve the harness](#️-levers-to-improve-the-harness)
- [📎 Data sources](#-data-sources)

Legend: 🟢 good · 🟡 to watch · 🔴 to fix | models 🟣 opus 🔵 sonnet 🟢 haiku 🟠 fable | ⏱️ time · 🪙 tokens ·
🔁 rework · ❌ failure · 🧱 harness gap · 🔜 follow-up · 👤 the person.

## 📊 Phase at a glance

P4 has 17 tickets: the credential store (T4.01), the Git host interface and its four adapters (T4.02 to T4.06), the CI
pipelines (T4.07, T4.17), the project-management interface and its seven adapters (T4.08 to T4.15) and the scan of
skills and hooks (T4.16). The harness ran all 17. Its window overlapped tickets of other phases (P3, P5 to P9) run by
the same harness; the figures below are P4's only.

| Measure | P4 | P2 | Verdict |
| --- | --- | --- | --- |
| Tickets in the graph · merged | 17 · 17 | 13 · 13 | 🟢 the phase is done |
| First ticket started | 2026-12-11 20:16:48 | 2026-12-08 09:06:04 | 🟢 |
| Last ticket merged | 2026-12-21 09:46:47 | 2026-12-09 10:18:39 | 🟢 |
| ⏱️ Wall time (first start to last merge) | 229h29m59s | 25h12m35s | 🟡 9.1 times P2's, for 17 tickets against 13; T4.07 and T4.17, the end of the critical path, were planned on 2026-12-17 and 2026-12-19 |
| Most tickets in flight at once (start to merge) | 10 | 12 | 🟢 |
| Most workflow runs at once (plan or run) | 10 | 12 | 🟢 the `max_running` of 10 that TKT-35 gives the throttle (LV-P2-19) |
| Most ticket-run workflows at once | 6 | 2 | 🟢 the six project-management adapters ran together once #323 let them (below) |
| ⏱️ Wall time with at least one run working | 33h35m41s | 10h12m18s | 🔴 15 % of the wall time (33h35m41s of 229h29m59s), against 41 % in P2 |
| ⏱️ Sum of overall ticket times | 479h34m57s | 137h18m00s | 🟡 summed over tickets that overlap |
| 🤖 Sum of agent time (runs) | 53h40m45s | 16h09m04s | 🔴 3h09m27s per ticket (53h40m45s over 17), against 1h14m33s in P2: Verify alone is 13h22m16s (below) |
| ⏸️ Sum of time between runs (approvals, reviews, fixes) | 425h54m07s | 121h08m54s | 🟡 7.9 times the agent time (425h54m07s against 53h40m45s), P2 7.5. The six project-management adapters hold 277h56m41s of it (65 %) |
| 🔁 Workflow runs | 93 (28 ticket-plan, 65 ticket-run) | 62 (21, 41) | 🟡 28 plan runs for 17 tickets: 10 of them stopped at their `claim` step in under a minute (below), T4.08 was planned twice |
| 🔁 Runs per ticket | 5.5 | 4.8 | 🟡 T4.03 alone made 12 runs |
| 🪙 Tokens | 409.98M | 373.77M | 🟡 24.12M per ticket (409.98M over 17), against 28.75M in P2 |
| Critical path by agent time | T4.02 → T4.03 → T4.07 → T4.17 = 16h28m24s | 4h43m51s | 🟡 49 % of the busy wall time (16h28m24s of 33h35m41s) |

```mermaid
pie showData title 🪙 Tokens by model, P4 (millions)
    "🔵 sonnet (workers)" : 205.31
    "🟢 haiku (documents, fixed commands)" : 117.01
    "🟣 opus (planner, reviewer)" : 87.67
```

## ⏱️ Where the time went

**By workflow phase** (sum over runs, from the collector):

| Workflow · phase | ⏱️ Time | P2 | Verdict |
| --- | --- | --- | --- |
| ticket-run · Waves | 18h03m07s | 5h03m29s | 🟡 34 % of the agent time (18h03m07s of 53h40m45s). T4.17 run 2 alone 2h42m07s; integrate 7h27m25s ([L-130](LESSONS.md#l-130)) |
| ticket-run · Verify | 13h22m16s | 1h33m02s | 🔴 8.6 times P2's: one verify step takes 10m16s on average (15h24m44s over 90 steps), against 1m41s in P2 (LV-P4-01) |
| ticket-run · Review | 8h04m54s | 1h24m22s | 🟡 17 full reviews and 21 confirm rounds, 43 blocking findings (P2 18) |
| ticket-plan · Plan | 5h02m37s | 4h23m33s | 🟢 9 % of the agent time (P2 27 %) |
| ticket-plan · Write | 2h38m03s | 2h30m07s | 🟡 the scribe still copies the plan: 35 steps, 1h03m30s (LV-P4-12) |
| ticket-run · Finish | 2h19m58s | 26m01s | 🟡 the push runs' own verify rounds are in Verify, not here |
| ticket-run · Gate | 1h53m43s | 15m15s | 🟡 |
| ticket-plan · Ticket | 1h19m14s | 22m45s | 🟡 includes the 10 plan runs stopped at `claim` (0m55s to 0m58s each) |
| ticket-plan · Check | 53m16s | 7m55s | 🟡 |

The run workflows add up to 43h43m58s (Waves + Verify + Review + Finish + Gate) and the plan workflows to 9h53m10s
(Plan + Write + Ticket + Check). The nine phases sum to 53h37m08s, 3m37s under the collector's agent time; why is
**not known**.

```mermaid
pie showData title ⏱️ Agent time by workflow phase, P4 (seconds)
    "ticket-run · Waves" : 64987
    "ticket-run · Verify" : 48136
    "ticket-run · Review" : 29094
    "ticket-plan · Plan" : 18157
    "ticket-plan · Write" : 9483
    "ticket-run · Finish" : 8398
    "ticket-run · Gate" : 6823
    "ticket-plan · Ticket" : 4754
    "ticket-plan · Check" : 3196
```

**By agent kind** (the collector's agent-kind table): 🟢 verifier 15h24m44s, 🔵 implementer 8h45m05s, 🔵 test-writer
8h05m02s, 🟢 integrate 7h27m25s, 🟣 planner 6h31m24s, 🟢 runner 2h34m14s, 🔵 integrator 1h55m44s, 🟢 outline 1h37m08s,
🟢 doc-writer 1h22m19s, 🟣 reviewer 1h07m33s, 🟢 scribe 1h03m30s, 🔵 ticket-writer 40m05s, 🔵 explainer 21m40s,
🟢 verdict 20m21s, 🟢 claim 19m57s, 🟢 `plan.py` 10m01s, 🟢 events 8m30s, 🟢 timings 1m36s, 🟢 adopt 0m59s, 🔵 K12 0m53s,
🔵 `DOC-TICKET.md` 0m18s, 🟢 event 0m03s, 🔵 K11 0m01s, 🔵 K08 0m00s.

- 🔴 **The verifier is the largest kind by time, and among the cheapest by tokens** (8.30M, 47k output): it waits on
  `checks.py`. The whole suite in each ticket's `tests-evidences/pytest.txt`, run as `uv run pytest tests -q -n 2`,
  took 67.73s with 7,351 tests in T4.02 (2026-12-11), 401.69s with 13,850 in T4.13 (2026-12-16) and 585.85s with
  23,979 in T4.17 (2026-12-21); P2's T2.13 took 67.11s with 6,709. The tests of every phase run in every round of
  every ticket. The last run of each ticket (its push run, after the code review) spent 2h25m33s in Verify in all
  (LV-P4-01).
- 🟡 **integrate: 170 steps, 7h27m25s, 20k output tokens.** [L-130](LESSONS.md#l-130), seen in T4.17 among others:
  every integration redrew the graph of `src/hscaffold` (18,433 nodes) for about 20 minutes. Closed by #409 on
  2026-12-19 (LV-P4-29).
- 🟡 **The verdict kind is new** (81 steps, 20m21s, 5.82M) and **claim** too (19 steps, 19m57s, 843k, TKT-36).

**The wait of the project-management adapters.** Six of the 17 tickets (T4.09, T4.10, T4.12 to T4.15) hold 277h56m41s
of the 425h54m07s between runs (sum of their "Between runs"). Their plans were approved at 12:54 and 12:55 on
2026-12-14; T4.10's first build run started at 14:59:30 on 2026-12-15 and the five others at 15:46:09, two minutes
after [#323](https://github.com/gpbcom/harness-scaffold/pull/323) merged at 15:44. Its commit says why: "The file lock
ran independent tickets one after the other for one line of pyproject.toml: the project-management adapters share
nothing else." Those five run-3s then ended between 16:10:51 and 16:22:20 in their Waves phase, each with its last
steps at 0k tokens (🔄) and no event written, and went on at 10:22 on 2026-12-16 (run headings of each `PROGRESS.md`).
Why they ended at once is **not known** (open point, LV-P4-07);
[#325](https://github.com/gpbcom/harness-scaffold/pull/325) ("an integration cut off half-way loses nothing") merged at
10:40 that morning.

**The tickets**, slowest first by agent time, against the ticket graph's estimate (every P4 ticket is size M,
estimated at 34m12s):

| Ticket | 🤖 Agent time | Ratio to estimate | ⏱️ Overall | ⏸️ Between runs | 🔁 Runs | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| [T4.17](T4.17/PROGRESS.md) Pipelines of projects with images, an API or front ends | 4h54m30s | 8.6 | 39h18m37s | 34h24m06s | 4 | 🔴 run 2's Waves 2h42m07s and a wave-4 stop (K11), 4 blocked rounds (5 files), 4 retries; code review wait 34h10m00s |
| [T4.03](T4.03/PROGRESS.md) GitHub adapter | 4h30m58s | 7.9 | 6h12m05s | 1h41m07s | 12 | 🔴 6 of 9 verify rounds failed, 2 wave stops, a review stop, 4 plan changes, 7 person actions |
| [T4.07](T4.07/PROGRESS.md) CI pipeline per Git host | 4h30m33s | 7.9 | 40h00m33s | 35h30m00s | 4 | 🟡 25 tasks; run 2 2h57m01s ended on "1 failure(s) name no file"; plan wait 12h21m00s |
| [T4.13](T4.13/PROGRESS.md) Trello adapter | 3h46m02s | 6.6 | 50h50m48s | 47h04m46s | 6 | 🟡 a check stop on `tests/contract/README.md` onto develop; 5 blocking findings |
| [T4.11](T4.11/PROGRESS.md) GitLab issues and boards adapter | 3h18m18s | 5.8 | 3h43m04s | 24m46s | 4 | 🟡 a check stop on DEBUG lines (L-95) and a plan change (L-100) |
| [T4.15](T4.15/PROGRESS.md) Shortcut adapter | 3h11m42s | 5.6 | 49h17m03s | 46h05m21s | 6 | 🟡 waited for #323 |
| [T4.10](T4.10/PROGRESS.md) Jira adapter | 3h11m08s | 5.6 | 48h32m45s | 45h21m37s | 5 | 🟡 waited; 4 blocking findings |
| [T4.09](T4.09/PROGRESS.md) GitHub Projects adapter | 3h08m19s | 5.5 | 49h40m49s | 46h32m30s | 5 | 🟡 waited for #323; 4 blocking findings |
| [T4.04](T4.04/PROGRESS.md) GitLab adapter | 3h03m19s | 5.4 | 10h59m39s | 7h56m20s | 5 | 🟡 5 blocked rounds (7 files) |
| [T4.14](T4.14/PROGRESS.md) Notion adapter | 2h55m55s | 5.1 | 49h22m55s | 46h27m00s | 5 | 🟡 waited for #323 |
| [T4.12](T4.12/PROGRESS.md) Linear adapter | 2h52m02s | 5.0 | 49h17m30s | 46h25m27s | 6 | 🟡 waited for #323; 4 blocking findings |
| [T4.06](T4.06/PROGRESS.md) Plain Git adapter | 2h41m25s | 4.7 | 27h36m16s | 24h54m50s | 7 | 🟡 2 check stops, a plan change (L-100) |
| [T4.05](T4.05/PROGRESS.md) Bitbucket adapter | 2h38m17s | 4.6 | 8h08m41s | 5h30m23s | 6 | 🟢 |
| [T4.08](T4.08/PROGRESS.md) Project-management adapter interface | 2h35m19s | 4.5 | 18h37m22s | 16h02m03s | 5 | 🟡 two plans, a plan check failed at 21:08 |
| [T4.02](T4.02/PROGRESS.md) Git host adapter interface | 2h32m23s | 4.5 | 3h21m35s | 49m12s | 5 | 🟡 4 of 6 verify rounds failed, 2 check stops |
| [T4.16](T4.16/PROGRESS.md) Skills and hooks scanned before they are written | 2h08m11s | 3.7 | 3h04m39s | 56m28s | 4 | 🟢 |
| [T4.01](T4.01/PROGRESS.md) Credentials in the OS keyring | 1h42m24s | 3.0 | 21h30m36s | 19h48m11s | 4 | 🟡 a wave-4 stop on one-class-per-entity, then a plan change |

- **Estimates against measures:** 17 × 34m12s = 9h41m24s estimated against 53h40m45s measured, 5.5 times more (P2 2.2).
  The graph's `calibration` block is still the copied one (LV-P2-17 not done, LV-P4-18).
- **Critical path against wall time:** 16h28m24s of agent time against 33h35m41s with a run working and 229h29m59s of
  wall time. The two longest waits on the path were the person's: T4.07's plan (12h21m00s) and T4.17's code review
  (34h10m00s).

## 🪙 Where the tokens went

**By model**, with the TKT-7 tier (balanced: opus for the planner and the reviewer, sonnet for the coding agents, haiku
for documents and fixed commands):

| Model | Tier | Output | Cache write | Cache read | 🪙 Total | Share (P2) | Cache hit (P2) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔵 sonnet | workers | 3.11M | 23.23M | 178.96M | 205.31M | 50 % (49 %) | 89 % (88 %) | 🟡 implementer 116.22M over 155 steps, test-writer 69.82M over 205 |
| 🟢 haiku | documents, fixed commands | 2.65M | 37.00M | 77.35M | 117.01M | 29 % (25 %) | 68 % (73 %) | 🔴 the cheapest tier writes the most cache (37.00M, P2 24.38M) and its hit fell to 68 % |
| 🟣 opus | planner, reviewer | 3.18M | 9.05M | 75.42M | 87.67M | 21 % (26 %) | 89 % (93 %) | 🟢 planner 1.67M a step (51.83M over 31, P2 2.44M), reviewer 0.94M (35.81M over 38, P2 1.30M) |

Input tokens are 0k for every model (rounded). Cost in money is **not known**: the repository holds no price list.

**By agent kind** (steps · ❌ failed · 🔁 fixes · tokens · share · cache hit · smallest step):

| Kind | Model | Steps | ❌ | 🔁 | 🪙 Tokens | Share | Cache hit | Smallest step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| implementer | 🔵 sonnet | 155 | 45 | 33 | 116.22M | 28 % | 92 % | 74k |
| test-writer | 🔵 sonnet | 205 | 1 | 83 | 69.82M | 17 % | 86 % | 109k |
| planner | 🟣 opus | 31 | 0 | 11 | 51.83M | 13 % | 91 % | 264k |
| doc-writer | 🟢 haiku | 57 | 5 | 18 | 43.66M | 11 % | 91 % | 160k |
| reviewer | 🟣 opus | 38 | 0 | 0 | 35.81M | 9 % | 87 % | 115k |
| scribe | 🟢 haiku | 35 | 0 | 3 | 14.30M | 3 % | 77 % | 123k |
| outline | 🟢 haiku | 189 | 0 | 0 | 12.67M | 3 % | 51 % | 64k |
| runner | 🟢 haiku | 187 | 0 | 0 | 12.33M | 3 % | 52 % | 34k |
| integrate | 🟢 haiku | 170 | 0 | 0 | 11.76M | 3 % | 46 % | 63k |
| explainer | 🔵 sonnet | 25 | 0 | 0 | 8.60M | 2 % | 81 % | 70k |
| verifier | 🟢 haiku | 90 | 0 | 0 | 8.30M | 2 % | 35 % | 68k |
| ticket-writer | 🔵 sonnet | 19 | 0 | 1 | 7.89M | 2 % | 85 % | 162k |
| verdict | 🟢 haiku | 81 | 0 | 0 | 5.82M | 1 % | 49 % | 66k |
| events | 🟢 haiku | 65 | 0 | 0 | 3.61M | 1 % | 51 % | 32k |
| integrator | 🔵 sonnet | 20 | 0 | 0 | 2.42M | 1 % | 57 % | 34k |
| `plan.py` | 🟢 haiku | 21 | 0 | 8 | 1.36M | 0 % | 54 % | 64k |
| timings | 🟢 haiku | 17 | 0 | 0 | 1.11M | 0 % | 52 % | 64k |
| claim | 🟢 haiku | 19 | 0 | 0 | 843k | 0 % | 52 % | 64k |
| adopt | 🟢 haiku | 12 | 0 | 0 | 768k | 0 % | 53 % | 33k |
| `DOC-TICKET.md` | 🔵 sonnet | 2 | 0 | 0 | 154k | 0 % | 48 % | 77k |
| event | 🟢 haiku | 1 | 0 | 0 | 63k | 0 % | 52 % | 63k |
| K08 · K12 · K11 | 🔵 sonnet | 1 · 2 · 1 | 0 | 0 | 0k | 0 % | ? | 0k |

- 🔴 **The implementers** failed 45 of 155 steps (29 %, P2 45 of 168, 27 %). The **test-writers** made 83 fix steps
  (P2 64). [L-90](LESSONS.md#l-90) (tests handed off that break the convention rules) is still open (LV-P4-03).
- 🟡 **The scribe** fell to 35 steps and 14.30M (P2 42 and 25.25M), but the Write phase did not (2h38m03s, P2
  2h30m07s) (LV-P4-12).
- 🟡 **Fixed commands:** the seven haiku kinds that only run a command (outline, runner, integrate, events, timings,
  adopt, event) made 641 of the 1,443 steps (44 %) and spent 42.31M (12.67M + 12.33M + 11.76M + 3.61M + 1.11M + 768k +
  63k), 10 % of 409.98M (P2 469 steps, 30.72M, 8 %). The outline is 189 steps, still three per ticket-run:
  `outline_parts` is 3 in [`.claude/harness.json`](../../.claude/harness.json) (LV-P4-11). The smallest runner,
  adopt and integrator steps are now 33k to 34k (P2 62k to 63k), near a first call.
- 🟡 Four "kinds" are not agent kinds: `DOC-TICKET.md` (a file name), and K08, K11, K12 (task IDs, 0k tokens). The
  collector or a step's label misreads them (LV-P4-14).

**By ticket:** T4.03 42.94M (12 runs, 15 tasks), T4.04 30.64M, T4.07 27.71M (25 tasks), T4.11 27.03M, T4.10 26.09M,
T4.13 25.70M, T4.05 24.17M, T4.16 22.37M, T4.02 22.30M, T4.09 21.85M, T4.08 21.77M, T4.12 21.44M, T4.01 21.07M,
T4.15 20.78M, T4.17 19.89M, T4.14 18.48M, T4.06 15.75M. 🟡 T4.03 holds 10 % of the phase (42.94M of 409.98M).

**The fixed cost of a step:** every session loads `CLAUDE.md` (4,368 bytes), `AGENT.md` (46,403 bytes) and
`.claude/rules/tickets.md` (12,225 bytes): 62,996 bytes in all (P2 62,306), 74 % of it `AGENT.md`. A step's first call
costs 29k tokens at the smallest, 31k at the median of the tickets' medians and 171k at the largest, over 17 tickets
(P2: 29k, 32k, 151k over 13) (LV-P4-19).

**The coordinator:** **not known**. `docs/tickets/HARNESS-WORK-P4.md` does not exist; the collector asks for
`python3 .claude/scripts/reports/progress.py coordinator --phase P4 --write` on the machine that holds the transcripts
(LV-P4-06). In P2 the coordinator was 47 % of the phase's tokens.

## 🔁 Rework

| Measure | P4 | P2 | Verdict |
| --- | --- | --- | --- |
| ❌ Verify rounds failed / all | 28 / 67 | 25 / 52 | 🟡 T4.03 6/9, T4.02 4/6, T4.11 3/5, T4.04 and T4.06 2 each, one each for 11 others, none for T4.10. All converged |
| ❌ Check stops · environment stops | 9 · 0 | 6 · 0 | 🟡 T4.02, T4.03, T4.06 2 each; T4.07, T4.11, T4.13 1 each |
| 🔁 Blocked rounds (files sent back, TKT-19) | 24 (30 files) | 24 (42) | 🟡 T4.04 5 (7), T4.03 and T4.17 4 (5) each |
| ❌ Wave stops | 6 | 6 | 🟡 T4.03 2, T4.01, T4.05, T4.16, T4.17 1 each |
| 🔁 Retries | 29 | 34 | 🟡 T4.03 and T4.17 4 each, T4.04 3 |
| ❌ Failed steps | 51 of 1,443 | 50 of 1,062 | 🟡 implementer 45, doc-writer 5, test-writer 1 |
| 🔁 Fix steps | 157 | 125 | 🟡 test-writer 83, implementer 33, doc-writer 18, planner 11, `plan.py` 8, scribe 3, ticket-writer 1 |
| Review rounds full / confirm | 17 / 21 | 13 / 11 | 🟢 one full review per ticket |
| Blocking findings | 43 | 18 | 🟡 2.5 per ticket (43 over 17, P2 1.4). T4.13 5; T4.03, T4.04, T4.09, T4.10, T4.12 4 each |
| ❌ Review stops | 1 | 0 | 🟡 T4.03, 15:01 on 2026-12-14: one finding left after three rounds, closed by a plan change at 15:05 |
| 🔁 Plan changes | 10 | 5 | 🟡 T4.03 4, T4.01, T4.04, T4.05, T4.06, T4.09, T4.11 1 each |
| 🔜 Follow-ups (harness) | 125 (0) | 88 (0) | 🟢 none holds a merge (TKT-12) |
| Assumptions | 63 | 28 | 🟡 T4.06 8, T4.02 and T4.14 7 each |
| Evidence files | 219 | 146 | 🟢 |
| ❌ Pull requests with a failing check run | 2 of 16 (#294, #300) | 0 of 12 | 🟡 "failing" here is cancelled runs only: #294 (T4.02 and T4.16, 5 commits) 8 cancelled, #300 (T4.08, 2 commits) 1 |

**What the events say:**

- **Plans that break one-class-per-entity.** T4.01 stopped in wave 4 at 16:53 on 2026-12-12 and its plan changed at
  17:02 ("CredentialManager folds into CredentialStore (one class per entity)"); T4.03's plan changed at 13:30 on
  2026-12-14 because "one-class-per-entity refuses three GitHub* classes in one folder". `check_plan.py` judged neither
  (LV-P4-03).
- **A test that takes a real adapter as an example of one not built ([L-100](LESSONS.md#l-100)).**
  `tests/setup/wizard/step/git/test_step.py` broke when T4.03 registered GitHub (coordinator fix at 14:48) and was
  given to T4.06 by a plan change (11:12 on 2026-12-15); T4.11's run 2 stopped on the management step's test and its
  plan changed at 18:00 on 2026-12-17 (LV-P4-05).
- **A pytest failure sent by captured DEBUG lines ([L-95](LESSONS.md#l-95)).** T4.03 stopped at 14:47 and T4.11 at
  17:59 with "Open: pytest tests: DEBUG hscaffold..."; T4.07 stopped at 00:41 on 2026-12-19 on "1 failure(s) name no
  file, so no task could take them" (LV-P4-04).
- **Files no task owned.** T4.03's runs wrote 11 "No task owned" or "Fixer added" events and needed
  the coordinator twice (mkdocs nav at 14:28, a setup README at 16:02).

## 🧱 Harness gaps met during the phase

**Merges during the phase's window** (the collector's table): 45 merges, 42 harness and 3 fixes (#348, #360, #399);
none came after the phase, before this report. The collector lists **no ticket waiting** for any of them. The largest:
#352 (140 files, 8,725 lines, a graph drawn without its Markdown report), #343 (78 files, 1,623 lines, the saved times,
L-96 and L-97), #323 (28 files, 1,028 lines, the start rule's own worktrees). #360 (Windows CI) took 13h03m00s from
first commit to merge, the longest; the others took 0m00s to 1h16m00s (#352).

One merge outside the collector's table is named by the tickets' events: the adapter groundwork
[#311](https://github.com/gpbcom/harness-scaffold/pull/311) (merged 12:19 on 2026-12-14, 25 files) took tasks out of
nine plans written from 11:18 that morning (the coordinator's events of 12:19 and 12:20 in T4.03, T4.04, T4.05, T4.09,
T4.10, T4.12, T4.13, T4.14, T4.15).

**Lessons of `docs/tickets/LESSONS.md` dated in the phase's window** (`lessons.py list`, 2026-12-11 to 2026-12-21):

| Lesson | Problem | Status | Closed by (merge of the window) |
| --- | --- | --- | --- |
| [L-94](LESSONS.md#l-94) | A run hands a convention scanner to a worker | 🔴 Open | LV-P4-03 |
| [L-95](LESSONS.md#l-95) | The verdict sends a pytest failure to files named in captured DEBUG lines | 🔴 Open | LV-P4-04 |
| [L-96](LESSONS.md#l-96) | A report shows agents running for 16 hours when they took minutes | 🟢 Closed | #343 |
| [L-97](LESSONS.md#l-97) | The saved times of a ticket leave out its commit and its publication | 🔴 Open | LV-P4-13 |
| [L-98](LESSONS.md#l-98) | A failing test no task owns gets no fixer, and the run stops without naming it | 🟢 Closed | #356 |
| [L-99](LESSONS.md#l-99) | A problem a finished task reports in another file is lost | 🟢 Closed | #356 |
| [L-100](LESSONS.md#l-100) | A test that takes a real adapter as its example of one not built yet breaks when it is built | 🔴 Open | LV-P4-05 |
| [L-101](LESSONS.md#l-101) | An agent that starts in a sub-folder of the main checkout is taken for a worker | 🟢 Closed | #357 |
| [L-102](LESSONS.md#l-102) | The run gate reads a default value of the product's configuration as a missing repository path | 🟢 Closed | #361 |
| [L-103](LESSONS.md#l-103) | A ticket in its own worktree home cannot get a fix-up | 🟢 Closed | #362 |
| [L-104](LESSONS.md#l-104) | A pull request merged by hand leaves the other open pull requests behind develop | 🟡 Worked around | LV-P4-15 |
| [L-105](LESSONS.md#l-105) to [L-131](LESSONS.md#l-131) | 27 lessons: publication, worktrees, adopt, the gate's paths, the runner, refresh, finish, graphs, telemetry, the screen pages | 🟢 Closed | #363 to #412 |

Of the 38 lessons of the window, 33 are closed with a test, 1 worked around and 4 open (P2: 17, of them 2 closed).
Still 🔴 open or 🟡 worked around from earlier windows, and ranked below: [L-48](LESSONS.md#l-48),
[L-49](LESSONS.md#l-49), [L-50](LESSONS.md#l-50), [L-51](LESSONS.md#l-51), [L-54](LESSONS.md#l-54),
[L-57](LESSONS.md#l-57), [L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79), [L-80](LESSONS.md#l-80),
[L-81](LESSONS.md#l-81), [L-82](LESSONS.md#l-82), [L-83](LESSONS.md#l-83), [L-84](LESSONS.md#l-84),
[L-85](LESSONS.md#l-85), [L-86](LESSONS.md#l-86), [L-87](LESSONS.md#l-87), [L-88](LESSONS.md#l-88),
[L-89](LESSONS.md#l-89), [L-90](LESSONS.md#l-90) and [L-91](LESSONS.md#l-91).

Gaps met in P4 with no lesson: the whole test suite's growth in every Verify round; the five runs that ended at once
at about 16:20 on 2026-12-15; the 10 ticket-plan runs of 11:14:27 on 2026-12-14 that stopped at their `claim` step
(🔄, 0k) and ran again at 11:18:20 (open points).

**What each P2 lever changed:**

| P2 lever | Done by | Measured in P4 | Verdict |
| --- | --- | --- | --- |
| LV-P2-01 plan once prerequisites and decisions are in | not done | no plan replaced after its approval, but nine plans written before #311 merged and trimmed by the coordinator; T4.08 planned twice | 🟡 carried as LV-P4-02 |
| LV-P2-02 convention checks before a test-writer's hand-off | not done | test-writer fixes 83 (P2 64); blocked rounds 24 | 🔴 carried as LV-P4-03 |
| LV-P2-03 a safe `adopt` | in part: #366 (L-108), #377 (L-113), #388 (L-119), #397 (L-124) | L-85 and L-88 still open; no P4 event names them | 🟡 carried as LV-P4-08 |
| LV-P2-04 entity-folder names in `check_plan.py`, the "-es" plurals | not done | two plan changes on one-class-per-entity (T4.01, T4.03); L-91 open | 🔴 carried into LV-P4-03 |
| LV-P2-05 `plan.py` writes `PLAN.md` | not known | scribe 35 steps, 14.30M (P2 42, 25.25M); Write 2h38m03s | 🟡 carried as LV-P4-12 |
| LV-P2-06 environment verdict, follow develop | in part: #393, #401, #406 (L-121, L-126, L-128) | L-78, L-79, L-81 open; T4.13 stopped on a README onto develop | 🟡 carried as LV-P4-10 |
| LV-P2-07 coordinator by activity | not done | `HARNESS-WORK-P4.md` not written | 🔴 worse, carried as LV-P4-06 |
| LV-P2-08, LV-P2-09 fixed commands, outline slices | in part: smallest steps 33k to 34k | 641 steps, 42.31M; outline 189 steps, `outline_parts` 3 | 🟡 carried as LV-P4-11 |
| LV-P2-10 record the person's code review | not done | not known for 17 of 17 | carried as LV-P4-09 |
| LV-P2-11 `approve` names what it skips | not done | L-83, L-84 still worked around | carried as LV-P4-16 |
| LV-P2-12 stale-path gate | in part: #361, #385, #394, #405 (L-102, L-116, L-122, L-127) | L-86 still worked around; no P4 gate stop on it | 🟢 carried as LV-P4-17 |
| LV-P2-13 planner writes interfaces | not done | T4.08's plan check failed at 21:08; 10 "Plan fixed" events | carried into LV-P4-02 |
| LV-P2-14 `.github/workflows/` and `needs-person` | not done | 1 pull request left to a person (#304), open 6m00s | 🟢 no lever |
| LV-P2-16 collector fixes | not done | K08, K11, K12, `DOC-TICKET.md` read as kinds | carried as LV-P4-14 |
| LV-P2-17 calibrate estimates | not done | 5.5 times the estimate (P2 2.2) | carried as LV-P4-18 |
| LV-P2-18 instruction files | not done | 62,996 bytes, first call up to 171k | carried as LV-P4-19 |
| LV-P2-19 one cap for agents | done in effect | most runs at once 10, the throttle's `max_running` | 🟢 no lever |
| LV-P2-20 to LV-P2-26 (L-80, L-54, L-49, L-48, L-50, L-51, L-57) | in part: #386 (L-117), #393 and #409 (graphs) | the seven lessons still open or worked around; no P4 event cites them | carried as LV-P4-20 to LV-P4-26 |
| LV-P2-15 pnpm (L-87) | not done | no P4 event cites it | carried as LV-P4-27 |

## 👤 The person's load

| Measure | Value | Verdict |
| --- | --- | --- |
| Plan approvals | 17 plans in 7 group approvals (2026-12-11 21:09 and 21:33, 2026-12-14 12:54 and 12:55, 2026-12-17 16:15, 2026-12-18 09:10, 2026-12-19 18:39) | 🟢 |
| Plan waits | 26h08m00s over 17 tickets | 🟡 T4.07 12h21m00s (plan 20:54 on 2026-12-17, approved 09:10 the next day); the others 7m00s to 1h16m00s |
| Code-review waits | 40h50m00s over 17 tickets | 🟡 T4.17 34h10m00s (23:08 on 2026-12-19 to 09:00 on 2026-12-21); the others 4m00s to 1h06m00s. No event says why (open point) |
| Code review time (the person's) | **not known** | 🟡 no `Code review started` or `ended` event for any ticket (LV-P4-09) |
| Person actions (collector) | 28 | 🟡 11 trims of 9 plans after #311, 8 code reviews written as events, 4 plan fixes approved (T4.01 twice, T4.08, T4.17), 5 coordinator fixes in T4.03 |
| Plan changes approved during runs | 10 | 🟡 T4.03 4 |
| Hand fixes by the coordinator | 16 events | 🟡 11 trims after #311; in T4.03 the mkdocs nav (14:28), two Verify fixes (14:37, 14:48), a rerun (15:45) and a README (16:02) |
| Pull requests left to a person (`needs-person`) | 1 of 16 (#304, T4.01) | 🟢 open 6m00s |
| Waits for the ticket or the harness | 0 / 0 | 🟢 |
| Pushes approved | 17 of 17 | 🟢 |
| Pull request kept behind develop | #358 (T4.11), open 15h08m00s, 16 check runs | 🟡 [L-104](LESSONS.md#l-104): after #360 was merged by hand, #358 stayed behind develop; worked around with GitHub's update-branch (LV-P4-15) |

## 🎛️ Levers to improve the harness

Ranked by priority, then by the size of their evidence. Every lesson still 🔴 open or 🟡 worked around has its lever,
by ID. LV-P4-28 and LV-P4-29 are already closed by merges of the window and stay so the next report can measure them.

| ID | Lever | Evidence (numbers and files) | Expected gain | Cost | Rule or file to change | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| LV-P4-01 | Make a Verify round cost what the ticket changed: run the full suite once, the tests of the touched packages in the fix rounds, more `pytest -n` workers, and no second full run in the push run when the tree has not changed since the last passing verify | Verify 13h22m16s (P2 1h33m02s); verifier 90 steps, 15h24m44s, 8.30M, 35 % cache hit. Suite in `tests-evidences/pytest.txt`: 67.73s (T4.02) to 401.69s (T4.13) to 585.85s (T4.17), `-n 2`. Last runs' Verify 2h25m33s | ⏱️ up to 2h25m33s from the push runs, and part of 13h22m16s · 🪙 small (8.30M) | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js) Verify, [`verifier.md`](../../.claude/agents/verifier.md), TKT-6 | 🔴 |
| LV-P4-02 | Plan a ticket only once its prerequisites and the groundwork it waits on are merged, show the planner its siblings' interfaces, and have it write the interfaces a task depends on into the brief ([L-89](LESSONS.md#l-89), [L-82](LESSONS.md#l-82), 🔴 open; LV-P2-01, LV-P2-13) | Nine plans written from 11:18 on 2026-12-14, trimmed by the coordinator at 12:19 and 12:20 after #311. T4.08 planned twice (52m09s, 17m51s), its plan check failed at 21:08. 10 "Plan fixed" events. Plan changes 10 (P2 5) | ⏱️ up to 17m51s and 9 hand trims · 🔁 1 plan run · 👤 fewer approvals | M | [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md), [`planner.md`](../../.claude/agents/planner.md), [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), TKT-3, TKT-20 | 🔴 |
| LV-P4-03 | Run the convention rules and strict mypy on a test-writer's files before its hand-off, refuse a scanner of `tests/convention/` in a worker's files, and have `check_plan.py` judge one-class-per-entity and entity-folder names, with a tested "-es" plural ([L-90](LESSONS.md#l-90), [L-94](LESSONS.md#l-94), [L-91](LESSONS.md#l-91) 🔴; [L-84](LESSONS.md#l-84) 🟡; LV-P2-02, LV-P2-04) | Test-writer 83 fix steps (P2 64); implementer ❌ 45 of 155. T4.01 wave-4 stop (16:53) and plan change (17:02); T4.03 plan change (13:30), both on one-class-per-entity | 🔁 2 plan changes, 1 wave stop, part of 83 fixes · ⏱️ T4.01 run 2 14m41s | S | [`check_touched.py`](../../.claude/hooks/check_touched.py), [`test-writer.md`](../../.claude/agents/test-writer.md), [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), TKT-13, TKT-3, TKT-33 | 🔴 |
| LV-P4-04 | Let the verdict read a pytest failure's own file, never the captured DEBUG lines, and send a failure that names no file to a fixer of the failing test ([L-95](LESSONS.md#l-95), 🔴 open) | T4.03 stop at 14:47 and T4.11 stop at 17:59 on "pytest tests: DEBUG ..."; T4.07 run 2 stop at 00:41 on "1 failure(s) name no file", its next run 10h32m later | 🔁 3 check stops · ⏱️ T4.07 run 3 30m57s | S | `.claude/scripts/bootstrap_harness/checks/verdicts/`, [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-19 | 🔴 |
| LV-P4-05 | Give the tests that use a real adapter as "one not built" to the ticket that builds it, or make them use a registry without it ([L-100](LESSONS.md#l-100), 🔴 open) | `tests/setup/wizard/step/git/test_step.py`: coordinator fix in T4.03 (14:48), plan change in T4.06 (11:12 on 2026-12-15). T4.11's management step test: stop at 17:59 and plan change at 18:00 | 🔁 2 plan changes and 1 hand fix · 👤 2 approvals | S | [`planner.md`](../../.claude/agents/planner.md), [`test-writer.md`](../../.claude/agents/test-writer.md), TKT-3 | 🟡 |
| LV-P4-06 | Write `HARNESS-WORK-P<n>.md` before the report, and split the coordinator's tokens by activity (LV-P2-07) | `HARNESS-WORK-P4.md` missing: the coordinator's work is **not known**. P2: 328.72M, 47 % of the phase | 📊 the phase's whole cost becomes known | S | [`progress.py`](../../.claude/scripts/reports/progress.py) `coordinator`, [`harness-efficiency`](../../.claude/skills/harness-efficiency/SKILL.md) step 1, TKT-30 | 🟡 |
| LV-P4-07 | A run that ends in its Waves writes its stop and the reason, and the main session restarts it | Five run-3s (T4.09, T4.12, T4.13, T4.14, T4.15) ended between 16:10:51 and 16:22:20 on 2026-12-15, steps 🔄 at 0k, no event; they went on at 10:22 the next day. #325 (an integration cut off) merged at 10:40 | ⏱️ up to 18h of wall time for 5 tickets · 🔁 **not known** | M | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`progress.py`](../../.claude/scripts/reports/progress.py), TKT-9, TKT-11 | 🟡 |
| LV-P4-08 | Finish a safe `adopt`: refuse a `blocked_by` that is not one path, drop a block another task already fixed ([L-85](LESSONS.md#l-85), [L-88](LESSONS.md#l-88), 🔴 open; LV-P2-03) | No P4 event names them; #366, #377, #388, #397 closed four other adopt lessons. T4.03 adopted 11 files in its runs | 🔁 **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) `adopt`, TKT-19 | 🟡 |
| LV-P4-09 | Record the person's code review: the run that writes `Awaiting code review` names the `progress-review` skill, the next run writes its end (LV-P2-10) | Code review time **not known** for 17 of 17. Waits 40h50m00s, T4.17 34h10m00s | 👤 the person's load becomes measured | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`progress.py`](../../.claude/scripts/reports/progress.py), TKT-18, TKT-10 | 🟡 |
| LV-P4-10 | Give Verify an environment verdict, a variable for "CI's tools are here", and follow develop when it moves under a run ([L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79), [L-81](LESSONS.md#l-81), 🔴 open; LV-P2-06) | T4.13 stopped at 12:34 on 2026-12-16 on `tests/contract/README.md` onto develop. #393, #401, #406 closed L-121, L-126, L-128 | 🔁 1 check stop · ⏱️ T4.13 run 5 17m41s | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-6, TKT-25 | 🟡 |
| LV-P4-11 | Run more fixed commands in one runner step, and size the outline's slices by the plan (LV-P2-08, LV-P2-09) | 641 of 1,443 steps, 42.31M, cache hit 46 % to 53 %. Outline 189 steps, 12.67M, `outline_parts` 3 in `.claude/harness.json` | 🪙 up to 42.31M, **not known** how much · ⏱️ small | M | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`runner.md`](../../.claude/agents/runner.md), `.claude/harness.json`, TKT-7 | 🟡 |
| LV-P4-12 | Let `plan.py` write `PLAN.md` from the planner's graph (LV-P2-05) | scribe 35 steps, 1h03m30s, 14.30M; Write 2h38m03s | ⏱️ up to 2h38m03s · 🪙 up to 14.30M | M | [`scribe.md`](../../.claude/agents/scribe.md), [`ticket-plan.js`](../../.claude/workflows/ticket-plan.js), TKT-3 | 🟡 |
| LV-P4-13 | Count a ticket's commit and publication in its saved times ([L-97](LESSONS.md#l-97), 🔴 open) | L-97 seen on all 71 merged tickets; Finish 2h19m58s here may miss them | 📊 the next report's figures | S | [`progress.py`](../../.claude/scripts/reports/progress.py) `timings`, TKT-10 | 🟡 |
| LV-P4-14 | Fix the collector: no task ID or file name as an agent kind, a plan run stopped at `claim` counted apart, cancelled checks apart from failing ones (LV-P2-16) | K08, K11, K12, `DOC-TICKET.md` as kinds; 10 plan runs of 0m55s to 0m58s at 11:14:27 on 2026-12-14 stopped at `claim` (🔄, 0k), cause **not known**; #294 and #300 "failing" by cancelled runs | 📊 the next report's figures | S | [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-30, TKT-36 | 🟢 |
| LV-P4-15 | After a pull request is merged by hand, update the other open pull requests' branches ([L-104](LESSONS.md#l-104), 🟡 worked around) | #358 (T4.11) open 15h08m00s with 16 check runs, behind develop after #360 | ⏱️ part of 15h08m00s | S | `.github/workflows/automerge.yml`, [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-25 | 🟡 |
| LV-P4-16 | `tickets.py approve` names every ticket it skips with its reason ([L-83](LESSONS.md#l-83), [L-84](LESSONS.md#l-84), 🟡; LV-P2-11) | No P4 event cites them | 👤 **not known** | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-20 | 🟢 |
| LV-P4-17 | The stale-path gate leaves a `tmp_path` path unread ([L-86](LESSONS.md#l-86), 🟡; LV-P2-12) | Four kin lessons closed in the window (L-102, L-116, L-122, L-127); no P4 gate stop on L-86 | 🔁 **not known** | S | [`stale_plan_paths.py`](../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py), TKT-3 | 🟢 |
| LV-P4-18 | Calibrate the ticket graph's estimates from the measured phases (LV-P2-17) | 9h41m24s estimated against 53h40m45s (5.5 times) | ⏱️ better schedules | S | `phases/gantt/ticket-graph.json`, [`roadmap_gantt.py`](../../.claude/scripts/reports/roadmap_gantt.py) | 🟢 |
| LV-P4-19 | Measure what the instruction files cost the agents that write no code (LV-P2-18) | 62,996 bytes, `AGENT.md` 46,403; first call 29k to 171k | 🪙 **not known** | M | `CLAUDE.md`, `.claude/agents/*.md`, TKT-7 | 🟢 |
| LV-P4-20 | Track a coordinator's edit outside the plan by itself ([L-80](LESSONS.md#l-80), 🟡) | T4.03's coordinator edits at 14:28 and 16:02 | 🔁 **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-5 | 🟢 |
| LV-P4-21 | Start CI on `develop` after an automerge merge ([L-54](LESSONS.md#l-54), 🔴 open) | No P4 event cites it | 🔁 **not known** | M | `.github/workflows/automerge.yml`, TKT-15 | 🟢 |
| LV-P4-22 | Bring `develop` into `feature/tickets` as soon as a harness merge lands ([L-49](LESSONS.md#l-49), 🟡) | #386 closed L-117 (the main checkout follows develop); 45 merges in the window | 🔁 **not known** | M | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-25 | 🟢 |
| LV-P4-23 | A scratch sub-folder of its own for each agent ([L-48](LESSONS.md#l-48), 🟡) | No P4 event cites it | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-27 | 🟢 |
| LV-P4-24 | Tell a resumed session that its older process still runs ([L-50](LESSONS.md#l-50), 🟡) | No P4 event cites it | 🔁 **not known** | M | `.claude/hooks/`, TKT-9 | 🟢 |
| LV-P4-25 | Launch runs by `scriptPath` after a workflow change ([L-51](LESSONS.md#l-51), 🟡) | 42 harness merges in the window; whether runs loaded the merged copies is **not known** | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-11 | 🟢 |
| LV-P4-26 | Draw graphs with develop's drawer at `finish` ([L-57](LESSONS.md#l-57), 🟡) | #393 and #409 moved graphs to the checks and the finish | 🔁 **not known** | M | [`readmes.py`](../../.claude/scripts/docs/readmes.py), TKT-29 | 🟢 |
| LV-P4-27 | Run the generated projects on the latest pnpm in CI ([L-87](LESSONS.md#l-87), 🟡) | No P4 event cites it | 🔁 **not known** | S | `.github/workflows/ci.yml`, TKT-6 | 🟢 |
| LV-P4-28 | Closed by #323: a ticket that shares only mergeable files starts in its own worktree | The project-management adapters waited from 12:55 on 2026-12-14 to 15:46 on 2026-12-15; 277h56m41s between runs for six tickets | ⏱️ to measure in the next report | S | TKT-16 | 🟢 |
| LV-P4-29 | Closed by #409 ([L-130](LESSONS.md#l-130)): integration leaves the graphs to the checks and the finish | integrate 170 steps, 7h27m25s, 20k output | ⏱️ up to 7h27m25s, to measure | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-29 | 🟢 |

**LV-P4-01 comes first** because Verify is the one phase that grew with the code, not with the tickets: the suite
grew 8.6 times in time (67.73s to 585.85s) within the phase, and every verify round, fix round and push run pays it
again. The next report should show the average verify step well under 10m16s and Verify under a quarter of the agent
time.

**LV-P4-02** is the third phase in a row where plans are written before what they depend on is merged: here the
groundwork #311, 61 minutes after the plans started. The next report should show no plan trimmed by the coordinator
and one ticket-plan run per ticket.

**LV-P4-03** carries two P2 levers that were not done, and the rework they name grew: test-writer fixes from 64 to 83,
and two plan changes on a rule `check_plan.py` could have judged. The next report should show no wave stop or plan
change on a convention rule.

**LV-P4-04** is small and stopped three runs: a verdict that cannot name the failing file makes the coordinator read
the log. The next report should show no stop on DEBUG lines or on a failure that names no file.

## 📎 Data sources

- **Command:** `python3 .claude/scripts/reports/efficiency.py collect --phase P4`, on 2026-12-21 with `origin/develop`
  at `5a475c205` (#417); GitHub **known**.
- **Coordinator:** not recorded (`docs/tickets/HARNESS-WORK-P4.md` does not exist).
- **Lessons:** `python3 .claude/scripts/reports/lessons.py list` and the summary of `docs/tickets/LESSONS.md` (L-94 to
  L-131 dated in the window, read only).
- **Files read for causes:** `docs/tickets/T4.01/` to `docs/tickets/T4.17/` (`PROGRESS.md`: events, run headings,
  phase rows, step rows; `tests-evidences/pytest.txt` of T4.02, T4.13 and T4.17, and of T2.13 for P2);
  [`HARNESS-EFFICIENCY-P2.md`](HARNESS-EFFICIENCY-P2.md); `.claude/harness.json` (`outline_parts`);
  `git log --first-parent origin/develop` for the merge commits of #311, #323 and #325.
- **Figures computed here,** each naming its terms: the ratios of busy to wall time, of time between runs to agent
  time, of the critical path to busy time and of Verify to P2's; agent time and tokens per ticket; the six adapters'
  time between runs; the plan and run workflows' sums; the estimates' sum and ratios; the fixed-command kinds' steps
  and tokens; the verifier's time per step; the last runs' Verify sum (from each `PROGRESS.md`); the planner's and
  reviewer's tokens per step; the approval acts (events).
- **Limits:** times are local (UTC+1; git dates converted). Token figures are rounded (k, M) by the collector. The sums
  of overall ticket time and of time between runs add tickets that overlap. Money is **not known** (no price list).
  Every timing of P4 was written after 2026-11-28, so the earlier double counting of tokens does not apply, and P2's
  figures compare. The saved times leave out each ticket's commit and publication ([L-97](LESSONS.md#l-97)).

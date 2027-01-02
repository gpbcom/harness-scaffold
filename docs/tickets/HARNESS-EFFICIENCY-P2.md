<div align="center">

# 🎛️ Harness efficiency: P2 Language packs and project setup

**How well the ticket harness delivered phase P2, where its time and tokens went, and the levers that would make
the next phase cheaper and faster.**

![Phase](https://img.shields.io/badge/phase-P2-475569) ![Tickets](https://img.shields.io/badge/tickets-13%2F13%20merged-15803d) ![Tokens](https://img.shields.io/badge/tokens-373.77M-6d28d9) ![Rule](https://img.shields.io/badge/rule-TKT--30-1d4ed8)

</div>

> [!NOTE]
> 🟡 All 13 tickets of P2 are merged in 25h12m35s, with no failing check run and no review stop. But 8 approved
> plans were replaced and T2.12's first build run was thrown away (2h55m32s and 51.04M tokens, 14 % of the phase),
> the rounds that sent blocking files back rose from 9 to 24, and 10 of the 17 lessons met in the window are still
> 🔴 open. Written on 2026-12-09 by the `harness-efficiency` skill from
> `python3 .claude/scripts/reports/efficiency.py collect --phase P2` (TKT-30). Every number below comes from that
> output; what it could not know is written as **not known** (TKT-8). It is compared with
> [the P1 report](HARNESS-EFFICIENCY-P1.md), lever by lever.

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

P2 has 13 tickets in three sprints of the ticket graph: S06 (T2.01 to T2.04, T2.10, T2.11), S07 (T2.05, T2.06,
T2.07, T2.09, T2.12) and S08 (T2.08, T2.13). T2.13 joined the phase during it, and T2.08 moved to S08, with
[#218](https://github.com/gpbcom/harness-scaffold/pull/218) (12:40 on 2026-12-08). The harness ran all 13.

| Measure | P2 | P1 | Verdict |
| --- | --- | --- | --- |
| Tickets in the graph · merged | 13 · 13 | 12 · 12 | 🟢 the phase is done |
| First ticket started | 2026-12-08 09:06:04 | 2026-12-04 20:18:22 | 🟢 |
| Last ticket merged | 2026-12-09 10:18:39 | 2026-12-06 16:51:00 | 🟢 |
| ⏱️ Wall time (first start to last merge) | 25h12m35s | 44h32m38s | 🟢 the phase took 57 % of P1's wall time (25h12m35s of 44h32m38s) |
| Most tickets in flight at once (start to merge) | 12 | 12 | 🟡 `/issue-plan P2` started 12 ticket-plan runs at 09:06, S07 and T2.08 included (LV-P2-01) |
| Most workflow runs at once (plan or run) | 12 | 12 | 🟡 above TKT-4's 8 agents at once; the shared throttle of TKT-35 (#214) merged at 11:11, after that start (LV-P2-19) |
| Most ticket-run workflows at once | 2 | 3 | 🟡 |
| ⏱️ Wall time with at least one run working | 10h12m18s | 5h45m34s | 🟢 41 % of the wall time (10h12m18s of 25h12m35s), against 13 % in P1 |
| ⏱️ Sum of overall ticket times | 137h18m00s | 380h19m39s | 🟢 summed over tickets that overlap |
| 🤖 Sum of agent time (runs) | 16h09m04s | 11h36m07s | 🟡 1h14m33s per ticket (16h09m04s over 13), against 58m01s in P1 |
| ⏸️ Sum of time between runs (approvals, reviews, fixes) | 121h08m54s | 368h43m27s | 🟡 7.5 times the agent time (121h08m54s against 16h09m04s), against 31.8 in P1. T2.08's code review wait of 8h15m00s is the largest single wait |
| 🔁 Workflow runs | 62 (21 ticket-plan, 41 ticket-run) | 58 (23, 35) | 🔴 21 plans for 13 tickets: 8 were replaced after the person approved them (below) |
| 🔁 Runs per ticket | 4.8 | 4.8 | 🟡 unchanged, above the 3 of a plan, a run and a push run |
| 🪙 Tokens | 373.77M | 244.70M | 🔴 28.75M per ticket (373.77M over 13), against 20.39M. S07 holds 182.14M (5 tickets), S06 140.11M (6), S08 51.52M (2). With the coordinator's 328.72M, the phase cost 702.49M (P1 325.01M) |
| Critical path by agent time | T2.11 → T2.12 → T2.13 = 4h43m51s | 5h06m45s | 🟢 46 % of the busy wall time (4h43m51s of 10h12m18s): the agents' parallelism, not one chain, held the phase |

```mermaid
pie showData title 🪙 Tokens by model, P2 (millions)
    "🔵 sonnet (workers)" : 184.29
    "🟣 opus (planner, reviewer)" : 96.86
    "🟢 haiku (documents, fixed commands)" : 92.60
```

## ⏱️ Where the time went

**By workflow phase** (sum over runs, from the collector):

| Workflow · phase | ⏱️ Time | P1 | Verdict |
| --- | --- | --- | --- |
| ticket-run · Waves | 5h03m29s | 2h10m15s | 🟡 31 % of the agent time (5h03m29s of 16h09m04s). 45 ❌ implementer steps, 24 blocked rounds |
| ticket-plan · Plan | 4h23m33s | 4h30m27s | 🟡 27 % of the agent time (P1 39 %). 27 planner steps for 13 tickets, 8 of the 21 plans replaced (below) |
| ticket-plan · Write | 2h30m07s | 1h44m49s | 🔴 15 % of the agent time, up by 45m18s. The scribe copies `PLAN.md` from the planner's graph: 42 steps, 1h38m42s (LV-P2-05) |
| ticket-run · Verify | 1h33m02s | 55m32s | 🟡 25 of 52 verify rounds failed, T2.02 9 of 11 |
| ticket-run · Review | 1h24m22s | 1h17m53s | 🟢 13 full reviews and 11 confirm rounds, no review stop |
| ticket-run · Finish | 26m01s | 24m41s | 🟢 |
| ticket-plan · Ticket | 22m45s | 14m44s | 🟢 |
| ticket-run · Gate | 15m15s | 13m05s | 🟡 three gate stops: T2.04 run 2, T2.10 run 2 (L-86) and T2.13 run 3 (L-92) |
| ticket-plan · Check | 7m55s | 2m02s | 🟡 two plans refused by `check_plan.py` and fixed by the coordinator (T2.02, T2.12) |

The plan workflows add up to 7h24m20s (Plan + Write + Ticket + Check) and the run workflows to 8h42m09s (Waves +
Verify + Review + Finish + Gate). This time building took more agent time than planning, unlike P1 (6h32m02s against
5h01m26s). The nine phases sum to 16h06m29s, 2m35s under the collector's agent time; why is **not known**.

```mermaid
pie showData title ⏱️ Agent time by workflow phase, P2 (seconds)
    "ticket-run · Waves" : 18209
    "ticket-plan · Plan" : 15813
    "ticket-plan · Write" : 9007
    "ticket-run · Verify" : 5582
    "ticket-run · Review" : 5062
    "ticket-run · Finish" : 1561
    "ticket-plan · Ticket" : 1365
    "ticket-run · Gate" : 915
    "ticket-plan · Check" : 475
```

**By agent kind** (the collector's agent-kind table): 🟣 planner 5h17m30s, 🔵 implementer 3h45m29s, 🔵 test-writer
3h07m53s, 🟢 verifier 1h40m40s, 🟢 scribe 1h38m42s, 🟢 integrate 1h14m26s, 🟣 reviewer 43m22s, 🟢 doc-writer 42m38s,
🔵 ticket-writer 26m05s, 🟢 runner 20m06s, 🔵 explainer 16m17s, 🟢 outline 12m02s, 🟢 events 4m26s, 🟢 adopt 1m03s,
🟢 timings 0m47s, 🔵 integrator 0m41s, 🟢 event 0m06s, 🟢 `DOC-PLAN.md` 0m05s.

- 🟡 `integrate` rose from 19m24s (97 steps) in P1 to 1h14m26s (141 steps), with 4k output tokens. The throttle of
  TKT-35 (#214) makes every agent wait in its `SubagentStart` hook for a slot; whether that wait counts in a step's
  time is **not known** (open point, LV-P2-16).

**The replaced plans and the thrown-away run** (run headings of each `PROGRESS.md`, summed here):

- **A specification decided after the plans were written (6 runs).** `/issue-plan P2` wrote 12 plans from 09:06,
  approved at 09:52 and 09:55. [#211](https://github.com/gpbcom/harness-scaffold/pull/211) then merged at 10:24 with
  D39 ("the P2 rows of T2.02, T2.03 and T2.05, which are planned again"), and
  [#215](https://github.com/gpbcom/harness-scaffold/pull/215) at 11:21 with the toolchain entry for T2.06, T2.07 and
  T2.08. Events: "Plan set aside: D39 replaces D22 ... (the person's request)" at 10:47 (T2.02, T2.03, T2.05) and
  "Planned again for D39 after #215" at 11:32 (T2.06, T2.07, T2.08). Their first plans cost 1h52m20s (12m19s + 26m12s
  + 23m56s + 16m49s + 20m56s + 12m08s) and 28.82M (2.49M + 6.87M + 6.81M + 4.05M + 5.45M + 3.15M). Four of the six
  (T2.05 to T2.08, 1h13m49s and 19.46M) belong to S07 and S08, whose prerequisites were not merged.
- **Sibling plans that could not see each other (1 run, [L-82](LESSONS.md#l-82)).** T2.08's second plan pinned two
  seams no ticket implemented; it was planned again at 12:13 "by the person's choice" (event). Its second plan: 17m19s,
  3.98M. T2.07 and T2.08 were then "held until" their siblings merged, by hand, since one sprint has no order (D33).
- **A plan written before its prerequisite merged (1 plan and 1 run, [L-89](LESSONS.md#l-89)).** T2.12's plan of
  09:32 pinned interview models that T2.11 delivered otherwise. Its run 2 stopped in wave 2 at 21:19 ("K09 not
  done"), its wave-1 work was discarded and it was planned again at 21:24. The first plan: 37m30s, 8.76M. Run 2:
  8m23s, 9.48M.
- **In all:** 8 replaced plans (2h47m09s, 41.56M) and one discarded run (8m23s, 9.48M): 2h55m32s and 51.04M, 18 % of
  the agent time (2h55m32s of 16h09m04s) and 14 % of the tokens (51.04M of 373.77M). In P1: 11 runs, 2h55m42s and
  37.96M, 16 %.

**The tickets**, slowest first by agent time, against the ticket graph's estimate (every P2 ticket is size M,
estimated at 34m12s):

| Ticket | 🤖 Agent time | Ratio to estimate | ⏱️ Overall | ⏸️ Between runs | 🔁 Runs | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| [T2.12](T2.12/PROGRESS.md) Interview check, resume, technical answers | 2h14m07s | 3.9 | 15h15m27s | 13h01m20s | 7 | 🔴 two plans, two wave stops (L-89 in wave 2, L-90 in wave 5), a check stop, 14 ❌ implementer steps, 5 blocked rounds (14 files) |
| [T2.11](T2.11/PROGRESS.md) Interview skill for each AI coding tool | 1h35m47s | 2.8 | 6h23m46s | 4h47m59s | 5 | 🔴 a wave-3 stop on `tests/conventions/helpers.py` (L-84), a Verify stop on a block already adopted (L-85), 5 adopted files |
| [T2.07](T2.07/PROGRESS.md) Generation with progress bars | 1h32m07s | 2.7 | 11h59m54s | 10h27m47s | 4 | 🟡 two plans (D39), the second 35m11s; an adopted "file" that is a sentence (L-88) |
| [T2.05](T2.05/PROGRESS.md) Wizard steps and their prompts | 1h30m29s | 2.6 | 9h34m14s | 8h03m45s | 4 | 🟡 two plans (D39); one 44m30s build run, Verify 1 with 7 failures |
| [T2.03](T2.03/PROGRESS.md) TypeScript pack | 1h23m42s | 2.4 | 6h26m27s | 5h02m45s | 4 | 🟡 two plans (D39), 3 blocking findings; its pull request #224 waited 1h27m00s for a person (it changes `.github/workflows/`) |
| [T2.08](T2.08/PROGRESS.md) Replay from `harness.yaml` | 1h21m17s | 2.4 | 24h10m47s | 22h49m29s | 5 | 🔴 three plans (D39, then L-82); L-90 and L-91 in its one build run; code review wait 8h15m00s |
| [T2.02](T2.02/PROGRESS.md) Python pack | 1h08m19s | 2.0 | 3h00m51s | 1h52m32s | 6 | 🔴 two plans (D39), 9 of 11 verify rounds failed, 3 check stops (L-78, L-79, L-81) |
| [T2.10](T2.10/PROGRESS.md) Question catalogue | 1h06m46s | 2.0 | 8h42m17s | 7h35m31s | 4 | 🟡 a gate stop (L-86), Verify 1 with 8 failures |
| [T2.06](T2.06/PROGRESS.md) Summary and `harness.yaml` | 1h06m04s | 1.9 | 10h26m37s | 9h20m33s | 5 | 🟡 two plans (D39), a wave-5 stop (K12 not done) |
| [T2.09](T2.09/PROGRESS.md) Resume of a setup | 1h04m56s | 1.9 | 11h16m22s | 10h11m26s | 4 | 🟡 a wave-3 stop, 4 blocked rounds, 6 ❌ implementer steps, 5 retries |
| [T2.13](T2.13/PROGRESS.md) The `init` command end to end | 53m57s | 1.6 | 20h51m45s | 19h57m48s | 4 | 🟡 three review rounds and a gate stop on its push run (L-92) |
| [T2.01](T2.01/PROGRESS.md) Language pack interface | 38m17s | 1.1 | 1h37m21s | 59m04s | 5 | 🟡 two check stops on `test_exception_catalog.py`, which no task owned until a plan change at 10:31 |
| [T2.04](T2.04/PROGRESS.md) Several packs in one repository | 33m16s | 1.0 | 7h32m12s | 6h58m55s | 5 | 🟡 a gate stop (L-86) and a wave-3 stop (L-87, L-88), each a plan change |

- **Estimates against measures:** 13 × 34m12s = 7h24m36s estimated against 16h09m04s measured, 2.2 times more (P1
  1.7). Only T2.01 and T2.04 ran near the estimate. The graph's `calibration` block is still the one of 25 the project the engine was extracted from
  tickets copied in T0.04 (LV-P1-11 not done, LV-P2-17).
- **Critical path against wall time:** 4h43m51s of agent time against 10h12m18s with a run working, and 25h12m35s of
  wall time. The longest single wait was the person's: T2.08's code review (01:01 to 09:16).

## 🪙 Where the tokens went

**By model**, with the TKT-7 tier (balanced: opus for the planner and the reviewer, sonnet for the coding agents, haiku
for documents and fixed commands):

| Model | Tier | Output | Cache write | Cache read | 🪙 Total | Share (P1) | Cache hit (P1) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔵 sonnet | workers | 3.01M | 20.94M | 160.31M | 184.29M | 49 % (38 %) | 88 % (87 %) | 🟡 doubled from 91.98M: implementer 88.79M over 168 steps (P1 38.12M over 75), test-writer 73.94M over 173 (P1 38.75M over 100) |
| 🟣 opus | planner, reviewer | 2.81M | 6.47M | 87.58M | 96.86M | 26 % (31 %) | 93 % (92 %) | 🟡 planner 65.78M over 27 steps (2.44M a step, P1 1.84M), reviewer 31.11M over 24 (1.30M, P1 1.12M) |
| 🟢 haiku | documents, fixed commands | 2.91M | 24.38M | 65.28M | 92.60M | 25 % (31 %) | 73 % (73 %) | 🟡 the cheapest tier still writes the most cache (24.38M); the scribe is 25.25M of its total |

Input tokens are 0k or 1k for every model (rounded). Cost in money is **not known**: the repository holds no price
list.

**By agent kind** (steps · ❌ failed · 🔁 fixes · tokens · share · cache hit · smallest step):

| Kind | Model | Steps | ❌ | 🔁 | 🪙 Tokens | Share | Cache hit | Smallest step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| implementer | 🔵 sonnet | 168 | 45 | 30 | 88.79M | 24 % | 90 % | 107k |
| test-writer | 🔵 sonnet | 173 | 2 | 64 | 73.94M | 20 % | 88 % | 107k |
| planner | 🟣 opus | 27 | 0 | 6 | 65.78M | 18 % | 93 % | 315k |
| reviewer | 🟣 opus | 24 | 0 | 0 | 31.11M | 8 % | 93 % | 164k |
| doc-writer | 🟢 haiku | 41 | 3 | 10 | 30.13M | 8 % | 91 % | 160k |
| scribe | 🟢 haiku | 42 | 0 | 6 | 25.25M | 7 % | 75 % | 72k |
| ticket-writer | 🔵 sonnet | 30 | 0 | 9 | 15.48M | 4 % | 86 % | 168k |
| runner | 🟢 haiku | 145 | 0 | 0 | 9.47M | 3 % | 52 % | 62k |
| integrate | 🟢 haiku | 141 | 0 | 0 | 9.14M | 2 % | 53 % | 62k |
| outline | 🟢 haiku | 114 | 0 | 0 | 7.63M | 2 % | 52 % | 63k |
| verifier | 🟢 haiku | 60 | 0 | 0 | 6.10M | 2 % | 79 % | 68k |
| explainer | 🔵 sonnet | 13 | 0 | 0 | 5.35M | 1 % | 82 % | 274k |
| events | 🟢 haiku | 39 | 0 | 0 | 2.56M | 1 % | 51 % | 31k |
| adopt | 🟢 haiku | 15 | 0 | 0 | 969k | 0 % | 51 % | 63k |
| timings | 🟢 haiku | 13 | 0 | 0 | 831k | 0 % | 52 % | 63k |
| integrator | 🔵 sonnet | 14 | 0 | 0 | 545k | 0 % | 14 % | 33k |
| event | 🟢 haiku | 2 | 0 | 0 | 124k | 0 % | 52 % | 62k |
| `DOC-PLAN.md` | 🟢 haiku | 1 | 0 | 0 | 69k | 0 % | 47 % | 69k |

- 🔴 **The implementers** failed 45 of 168 steps (27 %, P1 13 of 75). T2.12 holds 14 of them, T2.11 7, T2.09 6
  (❌ rows of each `PROGRESS.md`). The **test-writers** made 64 fix steps (P1 30). [L-90](LESSONS.md#l-90) names one
  cause: tests handed off in wave 1 that break the convention rules or strict mypy, found only by a later implementer
  (LV-P2-02).
- 🔴 **The scribe:** 42 steps and 25.25M (P1 41 and 26.78M), 7 % of the phase, for a copy of the planner's graph
  (LV-P1-04 not done, LV-P2-05).
- 🟡 **Fixed commands:** the seven haiku kinds that only run a command (outline, runner, integrate, events, timings,
  adopt, event) made 469 of the 1062 steps (44 %) and spent 30.72M tokens (7.63M + 9.47M + 9.14M + 2.56M + 831k +
  969k + 124k), 8 % of 373.77M (P1: 388 steps, 24.63M, 10 %), at a cache hit of 51 % to 53 %. The outline is 114
  steps: still three per ticket-run, as [`ticket-run.js`](../../.claude/workflows/ticket-run.js) keeps
  `OUTLINE_PARTS = 3` (line 708) (LV-P1-06, LV-P1-07 not done, LV-P2-08, LV-P2-09).
- 🟡 A kind named `DOC-PLAN.md` (1 step, 69k) is a file name, not an agent kind: the collector or a step's label
  misread it (LV-P2-16).
- 🔵 The `integrator` still runs on sonnet (14 steps, 545k, 14 % cache hit) for `finish`, a fixed command TKT-7 gives
  to haiku. Its share is too small to rank.

**By ticket:**

| Ticket | 🪙 Tokens | Tasks · waves | Verdict |
| --- | --- | --- | --- |
| T2.12 | 61.45M | 25 · 8 | 🔴 16 % of the phase: a replaced plan (8.76M), a discarded run (9.48M), then 19.64M and 15.58M for the two runs around its wave-5 stop |
| T2.05 | 37.62M | 22 · 8 | 🟡 a replaced plan (6.81M); its one build run 25.37M |
| T2.07 | 37.15M | 20 · 5 | 🟡 a replaced plan (5.45M); its second plan 10.20M, the largest plan run of the phase |
| T2.11 | 35.72M | 25 · 8 | 🟡 three build runs (13.95M, 9.36M, 5.06M) around two stops |
| T2.10 | 29.85M | 24 · 7 | 🟡 its build run 23.03M |
| T2.08 | 28.95M | 18 · 7 | 🟡 three plans: 12.90M (3.15M + 3.98M + 5.77M) of its 28.95M |
| T2.03 | 27.87M | 14 · 4 | 🟡 a replaced plan (6.87M) |
| T2.06 | 24.19M | 16 · 6 | 🟡 a replaced plan (4.05M) |
| T2.13 | 22.57M | 12 · 5 | 🟢 |
| T2.09 | 21.73M | 13 · 7 | 🟢 |
| T2.02 | 17.86M | 10 · 4 | 🟡 a replaced plan (2.49M) and a 1.27M run on a file already right (L-81) |
| T2.01 | 15.63M | 17 · 5 | 🟢 |
| T2.04 | 13.18M | 12 · 4 | 🟢 |

**The fixed cost of a step:** every session loads `CLAUDE.md` (4,368 bytes), `AGENT.md` (46,055 bytes) and
`.claude/rules/tickets.md` (11,883 bytes): 62,306 bytes in all (P1 61,997), 74 % of it `AGENT.md`. A step's first call
costs 29k tokens at the smallest, 32k at the median of the tickets' medians and 151k at the largest, over 13 tickets
(P1: 29k, 31k, 182k over 12). The smallest fixed-command step is 62k or 63k, about two first calls, but for `events`
(31k) (LV-P1-12 not done, LV-P2-18).

**The coordinator** ([`HARNESS-WORK-P2.md`](HARNESS-WORK-P2.md), from 2026-12-08 09:06:04 to 2026-12-09
10:30:56): 2 main sessions and 3 helper agents, 15h12m01s active and 328.72M tokens (P1: 39 sessions, 0 helper
agents, 7h17m27s, 80.31M). The tickets' branch took 14h13m16s and 312.09M, 83 % of the phase's ticket tokens (P1
23 %), or 24.01M per ticket (312.09M over 13, P1 4.78M over 12). Other branches took 58m44s and 16.63M, `develop`
13.14M of it. With the workflows' 373.77M, the phase cost 702.49M tokens (P1 325.01M), 47 % of it the coordinator's
(328.72M of 702.49M, P1 25 %).

- 🔴 **The coordinator now costs almost as much as the workflows** (328.72M against 373.77M), and 4.1 times its P1
  tokens (328.72M against 80.31M). Of the tickets' branch, 305.85M is cache read (98 % of 312.09M). What these tokens
  went to (the relayed progress reports of TKT-9, the stops handled by hand, the replans) is **not known**: the file
  splits them by branch only (open point, LV-P2-07).
- 🟡 **Harness branches: 0m00s and 0k.** Yet two harness pull requests (#213, #214), two specification ones (#211,
  #215), a CI one (#216) and a roadmap one (#218) merged during the window. Where that work was recorded is **not
  known** (LV-P2-07).
- 🟡 Seven `worktree-wf_*` branches (758k + 616k + 608k + 527k + 397k + 299k + 282k = 3.49M) are listed as main
  sessions of the coordinator, as in P1 (2.10M). Their names are the workflows' worktrees; whether they are also
  counted in the tickets' timings is **not known** (LV-P2-07).

## 🔁 Rework

| Measure | P2 | P1 | Verdict |
| --- | --- | --- | --- |
| ❌ Verify rounds failed / all | 25 / 52 | 12 / 40 | 🔴 T2.02 9/11 (a missing tool, then a file develop moved), T2.01 5/7, T2.12 2/5, one each for the 10 others. All converged |
| ❌ Check stops · environment stops | 6 · 0 | 1 · 0 | 🟡 T2.02 3 (Poetry missing on the checking machine, then `ci.yml` onto develop twice), T2.01 2 (`tests/exceptions/test_exception_catalog.py`, no task owned it), T2.12 1 (the `silent-function` rule on `folder_check.py`). T2.02's first stop was environmental ([L-78](LESSONS.md#l-78)), yet counted as a check stop |
| 🔁 Blocked rounds (files sent back, TKT-19) | 24 (42 files) | 9 (12) | 🔴 T2.12 5 (14 files), T2.09 4 (5), and 1 or 2 for every other ticket but T2.02 |
| ❌ Wave stops | 6 | 4 | 🟡 T2.04 (L-88), T2.06 (K12 not done), T2.09 (K08 not done), T2.11 (L-84), T2.12 twice (L-89, L-90) |
| ❌ Gate stops (run headings, no collector column) | 3 | not counted | 🟡 T2.04 run 2 and T2.10 run 2 on stale paths ([L-86](LESSONS.md#l-86)), T2.13 run 3 on a README without its graph ([L-92](LESSONS.md#l-92)). T2.13's has no event in its Events table |
| ➕ Files no task owned, adopted by `ticket_tree.py adopt` | 16 events, plus 3 "Fixer added" | 41 events | 🟡 T2.11 5, T2.03, T2.08 and T2.09 2 each. 5 were in `tests/conventions/`: `helpers.py` in T2.09, T2.10, T2.11, the scanners `runnable.py` (T2.07) and `entity_folder.py` (T2.08) |
| ➕ Adopted entries that are not a path | 2 | not counted | 🔴 T2.04 15:42 ("... and the TypeScript pack's skeleton in ... (owner: T2.03 / ...") and T2.07 20:41 ("tests/conventions/scanners/lifecycle/runnable.py (or the pinned interface of SetupGeneration.run") ([L-88](LESSONS.md#l-88)) |
| 🔁 Retries | 34 | 12 | 🔴 T2.12 6, T2.09 5, T2.11 4, T2.05, T2.08 and T2.10 3 each |
| ❌ Failed steps | 50 of 1062 | 18 of 793 | 🟡 implementer 45, doc-writer 3, test-writer 2 |
| 🔁 Fix steps | 125 | 53 | 🟡 test-writer 64, implementer 30, doc-writer 10, ticket-writer 9, planner 6, scribe 6 |
| Review rounds full / confirm | 13 / 11 | 14 / 13 | 🟢 one full review per ticket. T2.13 needed two confirm rounds: round 2 still had 1 blocking finding, on `commands/README.md` |
| Blocking findings | 18 | 21 | 🟢 T2.03 and T2.12 3, T2.07, T2.10, T2.11 and T2.13 2, T2.02, T2.05, T2.06 and T2.08 1 |
| ❌ Review stops | 0 | 2 | 🟢 |
| 🔁 Plan changes | 5 | 10 | 🟡 T2.01 (10:31), T2.04 twice (15:36, 15:51), T2.10 (17:06), T2.11 (13:48); plus 8 replaced plans and 2 plans fixed by the coordinator |
| 🔜 Follow-ups (harness) | 88 (0) | 85 (0) | 🟢 none holds a merge (TKT-12) |
| Assumptions | 28 | 38 | 🟢 T2.01, T2.04 and T2.09 6 each |
| Evidence files | 146 | 131 | 🟢 |
| ❌ Pull requests with a failing check run | 0 of 12 | 4 of 9 | 🟢 every pull request passed CI on its first commit |

**What the events say:**

- **Tests that break the rules reach the implementers ([L-90](LESSONS.md#l-90)).** In T2.12's run 4, three test
  files of wave 1 broke `one-class-per-file`, `pytest-files` and `any-object`; K16 and K17 used up their retry and the
  run stopped in wave 5 at 22:14. In T2.08, three convention breaks blocked K10, and five mypy errors in wave-1 tests
  failed Verify 1 (L-90's text; `T2.08/REVIEW.md`: "13 errors before, none now"). The cause L-90 names: when a change
  holds only tests, `check_touched.py` runs no rule of `tests/conventions/`. No file of T2.13 names a convention or
  mypy break: its wave-3 block on `tests/setup/init_flows/init_flow/test_init_flow_edits.py` has no stated cause (open
  point).
- **Conventions edited by workers.** T2.08's K14 adopted `tests/conventions/scanners/shape/entity_folder.py` and added
  a "ches" plural with no test ([L-91](LESSONS.md#l-91)). T2.11 stopped in wave 3 because its plan put seven files in
  part folders the `entity-folders` rule refuses, and K16 had added a `NO_ENTITY_FOLDERS` exemption to
  `tests/conventions/helpers.py` ([L-84](LESSONS.md#l-84)); the coordinator renamed the tasks and the person approved
  the change at 13:48.
- **`adopt` is the weak step.** It wrote a sentence as a file twice ([L-88](LESSONS.md#l-88)); T2.11's Verify stopped
  at 14:08 on K13's stale block of a file K15 had already adopted and fixed ([L-85](LESSONS.md#l-85)); T2.13's review
  fix gave K12 `src/hscaffold/commands/README.md` but not its `.graphify/`, so the push run stopped at
  `check_plan.py` at 10:06 and ran again at 10:13 ([L-92](LESSONS.md#l-92)).
- **A tool missing and develop moving under a run (T2.02).** Three verify rounds failed on the poetry toolchain's
  generated-project test because Poetry was not installed and `checks.py` sets `CI=true`
  ([L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79)); the person had Poetry installed at 11:47. Then #216 changed
  `ci.yml` on develop, and six more rounds failed on the "onto develop" check of a file already right, until the
  coordinator moved `feature/tickets` onto develop at 11:49 ([L-81](LESSONS.md#l-81)).
- **Graphs and READMEs.** No review stop this time (P1 2). Three follow-ups still say a `.graphify/` the plan owns was
  untracked or missing from `ticket_tree.py diff` (T2.03, T2.04, T2.11), and L-92 stopped a push run.

## 🧱 Harness gaps met during the phase

**Merges between P1 and P2** (`git log --first-parent origin/develop`, local time, after #207, the last P1 ticket,
and before P2's first start at 09:06 on 2026-12-08). The collector does not list them, because they precede P2's
window. Files and lines come from `git diff --shortstat` of each merge:

| PR | Merged | Files · lines (+/−) | What it closed | Rule · lever |
| --- | --- | --- | --- | --- |
| [#208](https://github.com/gpbcom/harness-scaffold/pull/208) | 2026-12-06 17:07 | 2 · +461 | The P1 report | TKT-30 |
| [#209](https://github.com/gpbcom/harness-scaffold/pull/209) | 2026-12-06 19:01 | 249 · +69926 −76703 | Files named after their entity, one generic base per family | TKT-33 |
| [#210](https://github.com/gpbcom/harness-scaffold/pull/210) | 2026-12-06 19:16 | 61 · +804 −106 | Each class stores its own logger and never passes it to its base | TKT-33 |

None of them names a P1 lever.

**Merges during the phase's window** (the collector's table for the harness merges, git and `gh pr view` for the
others). The collector lists no ticket waiting for either harness merge:

| PR | Kind | Merged | Files · lines | First commit to merge | What it closed | Rule · lesson |
| --- | --- | --- | --- | --- | --- | --- |
| [#211](https://github.com/gpbcom/harness-scaffold/pull/211) | specification | 2026-12-08 10:24 | 35 · +796 −71 (git) | not known | D39 (toolchains per pack, superseding D22), D40, D41: T2.02, T2.03 and T2.05 "planned again" | no lesson |
| [#213](https://github.com/gpbcom/harness-scaffold/pull/213) | harness | 2026-12-08 10:48 | 34 · 785 | 3m00s | Every harness command the person runs is a skill called from the chat | TKT-34, D40 · [L-76](LESSONS.md#l-76) |
| [#214](https://github.com/gpbcom/harness-scaffold/pull/214) | harness | 2026-12-08 11:11 | 32 · 2121 | 8m00s | One API throttle shared by every session | TKT-35, D41 · [L-77](LESSONS.md#l-77) |
| [#215](https://github.com/gpbcom/harness-scaffold/pull/215) | specification | 2026-12-08 11:21 | 7 · +41 −41 (git) | not known | The chosen toolchain reaches `harness.yaml`, the skeleton and the replay (D39): T2.06, T2.07, T2.08 planned again | no lesson |
| [#216](https://github.com/gpbcom/harness-scaffold/pull/216) | CI | 2026-12-08 11:47 | 10 · +347 −19 (git) | not known | CI minutes spent where they find faults (D42); `needs-person`, merged by the person. It moved `ci.yml` under T2.02's run | TKT-15 · [L-81](LESSONS.md#l-81) |
| [#218](https://github.com/gpbcom/harness-scaffold/pull/218) | roadmap | 2026-12-08 12:40 | 13 · +210 −213 (git) | not known | T2.13 added in a new sprint S08, T2.08 moved there | no lesson |

No harness merge came after the phase: #232 (T2.13) is the last first-parent merge of `origin/develop` and the last
pull request on GitHub. So every lever below is still open.

**Lessons of `docs/tickets/LESSONS.md` dated in the phase's window** (`lessons.py list`, 2026-12-08 and 2026-12-09):

| Lesson | Problem | Status | Seen |
| --- | --- | --- | --- |
| [L-76](LESSONS.md#l-76) | The harness told the person to type its commands in a terminal | 🟢 Closed (#213) | IDEAS.md, D40 |
| [L-77](LESSONS.md#l-77) | Several sessions started agents with no shared limit | 🟢 Closed (#214) | D41 |
| [L-78](LESSONS.md#l-78) | A fix round cannot fix a missing tool | 🔴 Open | T2.02, Verify rounds 1 to 3 |
| [L-79](LESSONS.md#l-79) | `checks.py` emulates CI against tools CI installs but the laptop lacks | 🔴 Open | T2.02 |
| [L-80](LESSONS.md#l-80) | A coordinator edit outside the plan needs `ticket_tree.py track` | 🟡 Worked around | P2 run (no ticket named) |
| [L-81](LESSONS.md#l-81) | A run does not follow develop when develop moves under it | 🔴 Open | T2.02, after #216 |
| [L-82](LESSONS.md#l-82) | Plans of one sprint written at once cannot see each other's interfaces | 🔴 Open | T2.06, T2.07, T2.08 |
| [L-83](LESSONS.md#l-83) | `tickets.py approve` skips a plan in silence for 90 seconds after its run ends | 🟡 Worked around | T2.13 |
| [L-84](LESSONS.md#l-84) | A plan change of a running ticket has no approval command, and the plan check misses entity-folder names | 🟡 Worked around | T2.11 |
| [L-85](LESSONS.md#l-85) | A run stops on a block that adopt already resolved | 🔴 Open | T2.11 |
| [L-86](LESSONS.md#l-86) | The stale-path gate reads a product test's `tmp_path` paths as repository paths | 🟡 Worked around | T2.04, T2.10 |
| [L-87](LESSONS.md#l-87) | The TypeScript pack's generated projects do not install with pnpm 11 and later | 🟡 Worked around | T2.04 |
| [L-88](LESSONS.md#l-88) | adopt writes a `blocked_by` sentence into a task's files as if it were a path | 🔴 Open | T2.04 (and T2.07's event of 20:41) |
| [L-89](LESSONS.md#l-89) | A plan written before its prerequisite merged pins an interface the prerequisite delivered differently | 🔴 Open | T2.12 |
| [L-90](LESSONS.md#l-90) | A test-writer hands off tests that break the convention rules | 🔴 Open | T2.12, T2.08 |
| [L-91](LESSONS.md#l-91) | The entity-folder scanner makes a wrong singular for "-es" plurals | 🔴 Open | T2.08 |
| [L-92](LESSONS.md#l-92) | A review fix that gives a task a README leaves out its graph folder | 🔴 Open | T2.13 |

Of the 17 lessons of the window, 2 are closed with a test, 5 worked around and 10 open (P1: 4 lessons, all closed).
Still 🔴 open or 🟡 worked around from earlier windows, and ranked below:
[L-48](LESSONS.md#l-48), [L-49](LESSONS.md#l-49), [L-50](LESSONS.md#l-50), [L-51](LESSONS.md#l-51),
[L-54](LESSONS.md#l-54) and [L-57](LESSONS.md#l-57).

Two gaps met in P2 have no lesson: the plans refused by `check_plan.py` because a task's brief did not hold the
interface of the task it depends on, fixed by the coordinator in T2.02 (11:11) and T2.12 (11:34), as in T1.09 in P1;
and the plans written before the specification decisions of #211 and #215 (6 replaced plans).

**What each P1 lever changed:**

| P1 lever | Done by | Measured in P2 | Verdict |
| --- | --- | --- | --- |
| LV-P1-01 plan only the tickets whose prerequisites are done | not done | `/issue-plan P2` planned S06, S07 and T2.08 at 09:06. 21 plans for 13 tickets (P1 23 for 12); T2.12's S07 plan replaced (L-89) | 🔴 carried as LV-P2-01 |
| LV-P1-02 settle what siblings share, show the planner its siblings' plans | not done | T2.08's seams bound by no sibling (L-82), T2.07 and T2.08 held by hand. Plan changes 5, against 10 | 🟡 carried into LV-P2-01 |
| LV-P1-03 graphs as derived files, one owner per container README | not done | review stops 0 (P1 2), but L-92 stopped a push run and three follow-ups name an untracked `.graphify/` | 🟡 carried as LV-P2-03, LV-P2-26 |
| LV-P1-04 `plan.py` writes `PLAN.md` | not done | scribe 42 steps, 25.25M, 1h38m42s; Write 2h30m07s (P1 1h44m49s) | 🔴 carried as LV-P2-05 |
| LV-P1-05 Freeze checks in `checks.py`, CI gaps as lessons | not done | no failing check run on any pull request; the laptop and CI tool gap is now recorded (L-78, L-79) | 🟢 carried into LV-P2-06 |
| LV-P1-06 fixed commands in one step | not done | 469 steps, 30.72M | carried as LV-P2-08 |
| LV-P1-07 outline slices | not done | outline 114 steps, 7.63M, `OUTLINE_PARTS = 3` | carried as LV-P2-09 |
| LV-P1-08 record the person's code review | not done | code review time **not known** for 13 of 13 | carried as LV-P2-10 |
| LV-P1-09 coordinator by activity | not done | 328.72M by branch only (P1 80.31M), the tickets' branch 312.09M; harness branches 0m00s again; seven `worktree-wf_*` branches, 3.49M, counted as main sessions | 🔴 worse, carried as LV-P2-07 |
| LV-P1-10 collector fixes | not done | no cancelled check this phase; plan waits still counted from replaced plans (T2.12 2h35m00s); `DOC-PLAN.md` read as an agent kind | carried as LV-P2-16 |
| LV-P1-11 calibrate estimates | not done | 2.2 times the estimate (P1 1.7) | carried as LV-P2-17 |
| LV-P1-12 instruction files | not done | 62,306 bytes, first call up to 151k | carried as LV-P2-18 |
| LV-P1-13 hold `/issue-plan` to 8 agents | in part, by #214 (TKT-35, `max_running` 10 in `.claude/harness.json`) | 12 runs at once at 09:06, before #214 merged at 11:11 | 🟡 carried as LV-P2-19 |
| LV-P1-14 to LV-P1-18 (L-54, L-49, L-48, L-50, L-51) | not done | no P2 event cites L-54, L-48, L-50 or L-51; L-49's kin L-81 stopped T2.02 | carried as LV-P2-21 to LV-P2-25 |

## 👤 The person's load

| Measure | Value | Verdict |
| --- | --- | --- |
| Plan approvals | 21 plans approved in 8 acts (09:52, 09:55, 11:14, 12:07, 12:13, 12:35, 13:40, 21:47) | 🟡 8 of the 21 approved plans were later replaced |
| Plan waits | 8h20m00s over 13 tickets | 🟡 T2.12 2h35m00s (its plan of 09:32 failed the plan check at 09:43 and was fixed by the coordinator at 11:34), the others 1m00s to 37m00s |
| Code-review waits | 13h57m00s over 13 tickets | 🟡 T2.08 8h15m00s (01:01 to 09:16), T2.03 1h35m00s, T2.12 1h26m00s, T2.11 1h12m00s. The others 3m00s to 37m00s. No event says why (open point) |
| Code review time (the person's) | **not known** | 🟡 no `Code review started` or `ended` event for any ticket (LV-P1-08 not done) |
| Person actions (collector) | 12 | 🟡 6 replans for D39 (10:47, 11:32), T2.08 planned again by the person's choice (12:13), Poetry installed (11:47), `feature/tickets` moved onto develop (11:49), 2 plan checks fixed (11:11, 11:34), T2.02's code review (12:06) |
| Plan changes approved during runs | 5 | 🟡 T2.01, T2.04 twice, T2.10, T2.11; T2.04's (15:36) and T2.10's (17:06) only worked around the stale-path gate (L-86) |
| Tickets held by hand | 2 | 🟡 T2.07 "held until T2.06 and T2.09 merge", T2.08 "held until T2.05, T2.06, T2.07 and T2.09 merge": one sprint has no order (D33, L-82) |
| Hand fixes by the main session | 5 events | 🟡 the two plan-check fixes, T2.11's plan edited (L-84), the sentence `adopt` wrote into K05's files removed (L-88), `follow-develop` for T2.02 (L-81) |
| Decisions taken during the phase | D39, D40, D41 (#211), D42 (#216), T2.13 and sprint S08 (#218) | 🟡 D39 came after the plans were written and replaced six of them |
| Waits for the ticket or the harness | 0 / 0 | 🟢 |
| Pull requests merged outside `automerge.yml` | 2 of 12 (#217, #224), plus #216 | 🟡 each changes `.github/workflows/`, which "GitHub lets only a person merge" (the automerge comment); open 1h13m00s and 1h27m00s, against 2m00s to 4m00s for the others |
| Pushes approved | 13 of 13 | 🟢 |

## 🎛️ Levers to improve the harness

Ranked by priority, then by the size of their evidence. No harness merge came after the phase, so no lever below is
closed yet. Every lesson still 🔴 open or 🟡 worked around has its lever, by ID.

| ID | Lever | Evidence (numbers and files) | Expected gain | Cost | Rule or file to change | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| LV-P2-01 | Plan a ticket only once its prerequisites are merged and the specification decisions it waits on are in: `/issue-plan` of a phase plans the first sprint, the next sprint when its prerequisites merge; the gate of `ticket-run` checks a plan written before a prerequisite merged against what it delivered, and a planner sees its siblings' pinned interfaces. Covers [L-89](LESSONS.md#l-89) and [L-82](LESSONS.md#l-82) (🔴 open), LV-P1-01 and LV-P1-02 | 8 replaced plans and a discarded run: 2h55m32s, 51.04M (14 % of 373.77M). T2.12: plan 37m30s 8.76M, run 2 8m23s 9.48M (L-89). T2.08: second plan 17m19s 3.98M (L-82). T2.05 to T2.08 of S07 and S08 planned at 09:06 and replaced for D39: 1h13m49s, 19.46M. T2.07 and T2.08 held by hand. [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md) step 2 | ⏱️ 1h03m12s to 2h17m01s · 🪙 22.22M to 41.68M · 🔁 3 to 7 runs | M | [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md), [`ticket-run.js`](../../.claude/workflows/ticket-run.js) gate, [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), [`planner.md`](../../.claude/agents/planner.md), TKT-20, TKT-3 | 🔴 |
| LV-P2-02 | `check_touched.py` runs `tests/conventions/` and strict mypy on the test files a test-writer changed, before its hand-off ([L-90](LESSONS.md#l-90), 🔴 open) | T2.12 run 4 stopped in wave 5 (K16, K17) on three wave-1 tests; T2.08: three convention breaks blocked K10, five mypy errors failed Verify 1. Blocked rounds 24 (42 files), P1 9 (12). Test-writer fix steps 64 (P1 30), implementer ❌ 45 of 168 (P1 13 of 75) | 🔁 up to 1 wave stop and part of 24 blocked rounds · ⏱️ 🪙 **not known**: T2.12's run 5 after the stop was 32m14s and 15.58M, with the rest of its work | S | [`check_touched.py`](../../.claude/hooks/check_touched.py), [`test-writer.md`](../../.claude/agents/test-writer.md), TKT-13 | 🔴 |
| LV-P2-03 | Make `ticket_tree.py adopt` safe: refuse a `blocked_by` that is not one path, drop a block whose file another task adopted and integrated, adopt a README with its `.graphify/`, and run `check_plan.py` right after an adoption ([L-88](LESSONS.md#l-88), [L-85](LESSONS.md#l-85), [L-92](LESSONS.md#l-92), 🔴 open) | T2.04: wave-3 stop at 15:47 and a plan change at 15:51 (L-88); T2.07: an adopted entry that is a sentence (20:41). T2.11: Verify stop at 14:08 on K13's stale block (L-85), run 4 10m12s 5.06M. T2.13: review round 3 and a gate stop on its push run (10:06, 69k), run again at 10:13 (L-92) | 🔁 3 stops, 1 plan change · ⏱️ 🪙 **not known**: each run after a stop also did the work left | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) `adopt`, [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-19, TKT-29 | 🔴 |
| LV-P2-04 | `check_plan.py` judges the planned Python paths against the `entity-folders` rule and refuses a task that owns a file of `tests/conventions/`; `_singular` of the entity-folder scanner gets a tested rule for -ches, -shes, -xes, -zes ([L-84](LESSONS.md#l-84) 🟡, [L-91](LESSONS.md#l-91) 🔴) | T2.11: wave-3 stop (K17, K18), seven files renamed by a plan change at 13:48. 5 files of `tests/conventions/` adopted by workers: `helpers.py` (T2.09, T2.10, T2.11), `runnable.py` (T2.07), `entity_folder.py` (T2.08, "ches" added with no test) | 🔁 1 wave stop, 5 convention files changed outside a plan · ⏱️ T2.11 run 2 stopped after 19m52s | S | [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), `tests/conventions/scanners/shape/entity_folder.py`, TKT-3, TKT-22, TKT-33 | 🔴 |
| LV-P2-05 | Let `plan.py` write `PLAN.md` from the planner's graph instead of the scribe copying it (LV-P1-04, LV-P0-10) | scribe: 42 steps, 1h38m42s, 25.25M (7 %), 1.92M output. ticket-plan · Write 2h30m07s (P1 1h44m49s), 15 % of the agent time | ⏱️ up to 2h30m07s · 🪙 up to 25.25M, **not known** how much | M | [`scribe.md`](../../.claude/agents/scribe.md), [`ticket-plan.js`](../../.claude/workflows/ticket-plan.js), `plan.py`, TKT-3 | 🔴 |
| LV-P2-06 | Give the Verify loop a verdict for an environment failure (a tool missing: stop and say what to install), a variable of its own for "CI's tools are here", and the step that moves `feature/tickets` onto develop when an "onto develop" conflict is develop's own change ([L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79), [L-81](LESSONS.md#l-81), 🔴 open) | T2.02: 9 of 11 verify rounds failed, 3 check stops. About 11 minutes on Poetry (L-78); run 4 (1m59s, 1.27M) and six rounds on `ci.yml` already right after #216 (L-81). Poetry installed by hand at 11:47, `follow-develop` by the coordinator at 11:49 | ⏱️ about 11 minutes and 1m59s · 🪙 1.27M and part of run 3 (4.81M) · 🔁 up to 9 verify rounds and 3 stops | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js) Verify, [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) `follow-develop`, TKT-6, TKT-25 | 🟡 |
| LV-P2-07 | `progress.py coordinator` splits the coordinator's tokens by activity (progress reports, stops handled, replans, merges), finds the harness work wherever it was done, and keeps the workflows' worktrees out of the main sessions (LV-P1-09). [`HARNESS-WORK-P2.md`](HARNESS-WORK-P2.md) was written by the coordinator after this report's first draft | 328.72M and 15h12m01s of coordinator work, 47 % of the phase's 702.49M (P1 80.31M, 25 %). Tickets' branch 312.09M, 24.01M per ticket (P1 4.78M), 98 % cache read. Harness branches 0m00s though #213 and #214 merged in the window. Seven `worktree-wf_*` branches, 3.49M, counted as main sessions | 📊 what the coordinator's 328.72M went to becomes known · 🪙 **not known** until measured | M | [`progress.py`](../../.claude/scripts/reports/progress.py) `coordinator`, [`harness-efficiency`](../../.claude/skills/harness-efficiency/SKILL.md) step 1, TKT-30 | 🟡 |
| LV-P2-08 | Run more fixed commands in one runner step, as TKT-7 asks of each gate (LV-P1-06) | outline 114, runner 145, integrate 141, events 39, timings 13, adopt 15, event 2: 469 of 1062 steps, 30.72M, cache hit 51 % to 53 %. Smallest step 62k against a 29k first call | 🪙 up to 30.72M, **not known** how much · ⏱️ small | M | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`ticket-plan.js`](../../.claude/workflows/ticket-plan.js), [`runner.md`](../../.claude/agents/runner.md), TKT-7 | 🟡 |
| LV-P2-09 | Size the outline's slices by the plan: one `plan.py outline` call below a task count (LV-P1-07) | outline: 114 steps, 7.63M, 52 % cache hit. `OUTLINE_PARTS = 3` (`ticket-run.js` line 708). Largest P2 plans: 25 tasks (T2.11, T2.12) | 🪙 about 5.09M (76 of 114 steps at the 67k average) · ⏱️ small | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), `plan.py outline`, TKT-7 | 🟡 |
| LV-P2-10 | Record the person's code review: the run that writes `Awaiting code review` prints the `progress-review` skill to call, and the next run writes its end (LV-P1-08) | Code review time **not known** for 13 of 13. Code-review waits 13h57m00s, T2.08 8h15m00s | 👤 the person's load becomes measured | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`progress.py`](../../.claude/scripts/reports/progress.py), TKT-18, TKT-10 | 🟡 |
| LV-P2-11 | `tickets.py approve` names every ticket it skips with its reason, counts a ticket-plan run ended once its last step is recorded, and accepts an open ticket whose plan was set back to awaiting approval ([L-83](LESSONS.md#l-83), [L-84](LESSONS.md#l-84), 🟡 worked around) | T2.13: approve printed nothing twice after its plan (L-83). T2.11: approve printed nothing after the person approved the plan change; the Plan line set by the coordinator (L-84) | 👤 fewer silent refusals · 🔁 **not known** | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py) `approve`, TKT-20, TKT-11 | 🟡 |
| LV-P2-12 | The stale-path gate leaves unread a path a brief places under `tmp_path` or quotes as data of another repository ([L-86](LESSONS.md#l-86), 🟡 worked around) | T2.04 run 2 (0m09s, 67k) and T2.10 run 2 (0m12s, 70k) stopped at the gate; each needed a plan change the person approved (15:36, 17:06) | 🔁 2 gate stops, 2 plan changes · 👤 2 approvals | S | [`stale_plan_paths.py`](../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py) (`StalePlanPaths`), TKT-3 | 🟡 |
| LV-P2-13 | The planner writes the interface of every task a task depends on in full into its brief, before `check_plan.py`, and the gap gets its lesson (TKT-22) | T2.02 plan check failed with 5 problems (11:11), T2.12 with 2 (09:43, fixed 11:34): both fixed by the coordinator copying interfaces into briefs. Same in T1.09 (P1). No lesson in `LESSONS.md` | 👤 2 hand fixes · ⏱️ part of T2.12's 2h35m00s plan wait | S | [`planner.md`](../../.claude/agents/planner.md), `check_plan.py`, `LESSONS.md`, TKT-3, TKT-22 | 🟡 |
| LV-P2-14 | When a ticket's change touches `.github/workflows/`, the run that pushes says at once that the person must merge it, or such a change goes in a pull request of its own | #217 open 1h13m00s and #224 1h27m00s, both `needs-person`, merged by the person; the other 10 pull requests 2m00s to 4m00s. Whether the person was told at push time is **not known** | ⏱️ up to 2h40m00s of pull requests open | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) `finish`, `automerge.yml`, TKT-15, TKT-28 | 🟢 |
| LV-P2-15 | Run the generated projects on the latest pnpm in CI too, and name the skipped tests in the evidence (`-rs`) ([L-87](LESSONS.md#l-87), 🟡 worked around) | T2.04 met pnpm 12.21 (wave-3 stop, task K12 added). Follow-ups of T2.04, T2.07 and T2.13: "13 skipped" tests not named in `pytest.txt` | 🔁 **not known** | S | `.github/workflows/ci.yml`, [`checks.py`](../../.claude/scripts/tickets/checks.py), TKT-6 | 🟢 |
| LV-P2-16 | Fix the collector: count plan waits from the plan approved last, a column for gate stops (with an event for each), an environment stop for a missing tool, no file name as an agent kind, and say whether the throttle's wait is in a step's time (LV-P1-10) | T2.12 plan wait 2h35m00s from its replaced plan; T2.13 run 3's gate stop has no event; T2.02's Poetry stop counted as a check stop; `DOC-PLAN.md` as a kind; integrate 1h14m26s with 4k output | 📊 the next report's figures | S | [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js) events, TKT-30, TKT-10 | 🟢 |
| LV-P2-17 | Calibrate the ticket graph's estimates from P0's, P1's and P2's measures (LV-P1-11) | 13 × 34m12s = 7h24m36s against 16h09m04s (2.2 times). Calibration from 25 tickets of the source project | ⏱️ better schedules, no direct gain | S | `phases/gantt/ticket-graph.json`, [`roadmap_gantt.py`](../../.claude/scripts/reports/roadmap_gantt.py) | 🟢 |
| LV-P2-18 | Measure what the instruction files cost the agents that write no code, and see whether they can start without `AGENT.md` (LV-P1-12) | 62,306 bytes loaded by every session, `AGENT.md` 46,055. First call 29k smallest, 151k largest. Fixed-command steps 62k | 🪙 **not known** | M | `CLAUDE.md`, `.claude/agents/*.md`, TKT-7 | 🟢 |
| LV-P2-19 | Let TKT-4's "at most 8 agents" and TKT-35's `max_running` (10) say one cap, and hold `/issue-plan` to it (LV-P1-13) | 12 ticket-plan runs at once at 09:06, before #214 merged at 11:11 | 🔁 **not known** | S | [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md), `.claude/harness.json`, TKT-4, TKT-35 | 🟢 |
| LV-P2-20 | Track a coordinator's edit of a ticket file outside its plan by itself, not by a hand-run `ticket_tree.py track` ([L-80](LESSONS.md#l-80), 🟡 worked around) | L-80 "seen: P2 run, a coordinator fix"; no ticket event names it | 🔁 **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-5 | 🟢 |
| LV-P2-21 | Start CI on `develop` after an automerge merge ([L-54](LESSONS.md#l-54), 🔴 open, LV-P1-14) | No P2 event cites it. Harness-Scaffold has no images or Playwright yet, so nothing missed is known | 🔁 **not known** | M | `.github/workflows/automerge.yml`, TKT-15, TKT-26 | 🟢 |
| LV-P2-22 | Bring `develop` into `feature/tickets` as soon as a harness or specification merge lands ([L-49](LESSONS.md#l-49), 🟡 worked around, LV-P1-15) | Six non-ticket merges during the window (#211, #213, #214, #215, #216, #218); #216's `ci.yml` stopped T2.02 (L-81, LV-P2-06) | 🔁 **not known** | M | [`tickets.py`](../../.claude/scripts/tickets/tickets.py) `sync`, [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-25 | 🟢 |
| LV-P2-23 | Give each agent a scratch sub-folder of its own in its brief, by the workflow ([L-48](LESSONS.md#l-48), 🟡 worked around, LV-P1-16) | No P2 event cites it | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-27 | 🟢 |
| LV-P2-24 | Tell a resumed session that its older process still runs ([L-50](LESSONS.md#l-50), 🟡 worked around, LV-P1-17) | No P2 event cites it | 🔁 **not known** | M | `.claude/hooks/`, TKT-9 | 🟢 |
| LV-P2-25 | After a change to `.claude/workflows/` lands, launch runs by `scriptPath` ([L-51](LESSONS.md#l-51), 🟡 worked around, LV-P1-18) | No P2 event cites it. #213 and #214 merged while P2's runs went on; whether later runs loaded the merged copies is **not known** | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-11 | 🟢 |
| LV-P2-26 | Draw a ticket's graphs with develop's drawer at `finish`, and track a task's `.graphify/` with its README ([L-57](LESSONS.md#l-57), 🟡 worked around, LV-P1-03) | No P2 event cites L-57. Follow-ups of T2.03, T2.04 and T2.11: a `.graphify/` the plan owns untracked or missing from `ticket_tree.py diff` | 🔁 **not known** | M | [`readmes.py`](../../.claude/scripts/docs/readmes.py), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-29 | 🟢 |

**LV-P2-01 comes first** because it is the largest waste again: 8 approved plans replaced and a build run thrown away,
14 % of the phase's tokens. P1's LV-P1-01 was not done, and P2 repeated it with a new cause on top: two specification
merges (#211, #215) landed after the plans of their tickets were written. The next report should show one ticket-plan
run per ticket (P2: 21 for 13), no plan replaced after its approval, and no ticket held by hand.

**LV-P2-02** is behind the jump in rework: blocked rounds from 9 to 24, retries from 12 to 34, test-writer fixes from
30 to 64. A test-writer can hand off a test that the convention tests refuse, and an implementer who may not touch it
pays for it. The next report should show fewer than 10 blocked rounds and no wave stop on a test file of wave 1.

**LV-P2-03** gathers three open lessons of one command, `adopt`, each of which stopped a run in P2. The next report
should show no adopted entry that is not a path, no stop on a block already resolved, and no gate stop on a push run.

**LV-P2-04** keeps the convention tests in the harness's hands: five files of `tests/conventions/` were changed by
ticket workers, one with an untested rule. The next report should count no adoption of a `tests/conventions/` file and
no wave stop on an entity-folder name.

**LV-P2-05** stays 🔴 from P1: the Write phase grew from 1h44m49s to 2h30m07s. The next report should show the scribe's
tokens and the Write phase well below 25.25M and 2h30m07s.

## 📎 Data sources

- **Command:** `python3 .claude/scripts/reports/efficiency.py collect --phase P2` (run as
  `uv run --python 3.13 --with pyyaml --no-project python ...`), on 2026-12-09 with `origin/develop` at `cea4307`
  (#232); GitHub **known** (`gh` logged in). Also `--json` for the per-ticket records.
- **Coordinator:** [`HARNESS-WORK-P2.md`](HARNESS-WORK-P2.md), written by the coordinator with
  `python3 .claude/scripts/reports/progress.py coordinator --phase P2 --write` after this report's first draft, then
  `efficiency.py collect --phase P2` run again to read it.
- **Lessons:** `python3 .claude/scripts/reports/lessons.py list` and `docs/tickets/LESSONS.md` (L-76 to L-92, read
  only; the page held uncommitted changes in the checkout when it was read).
- **Files read for causes:** `docs/tickets/T2.01/` to `docs/tickets/T2.13/` (`PROGRESS.md`: events, run headings,
  run token lines, ❌ step rows, follow-ups; `REVIEW.md` of T2.08 and T2.13;
  `T2.13/tests-evidences/review-findings.json`). Also read: [`HARNESS-EFFICIENCY-P1.md`](HARNESS-EFFICIENCY-P1.md),
  `.claude/skills/issue-plan/SKILL.md`, `.claude/workflows/ticket-run.js` (`OUTLINE_PARTS`, `MAX_PARALLEL`),
  `.claude/harness.json` (the throttle), `.github/workflows/automerge.yml` (`needs-person`), the ticket graph
  `docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json` (sprints, `deps`, `calibration`), the pull requests
  #211, #215, #216, #217, #218 and #224 (`gh pr view`: labels, merged by, comments, files), and
  `git log --first-parent origin/develop` with `git diff --shortstat` for the merges #208 to #218.
- **Figures computed here,** each naming its terms: the ratios of busy to wall time, of time between runs to agent
  time, and of the critical path to busy time; agent time and tokens per ticket; the sprint token sums; the phase's whole cost (373.77M + 328.72M) and the
  coordinator's share, its tokens per ticket and the `worktree-wf_*` sum; the plan and
  run workflows' sums and phase shares; the replaced plans and the discarded run (sums of their run headings); the
  estimates' sum and ratios; the fixed-command kinds' steps, tokens and time; the outline's saving (76 steps at the
  67k average of 7.63M over 114); the planner's and reviewer's tokens per step; the approval acts and the adoption
  counts (events of each `PROGRESS.md`).
- **Limits:** times are local (git and GitHub dates converted to UTC+1). Token figures are rounded (k, M) by the
  collector. The sums of overall ticket time and of time between runs add tickets that overlap. Money is **not known**
  (no price list). Every timing of P2 was written on 2026-12-08 or 2026-12-09, after 2026-11-28, so the earlier
  double counting of tokens does not apply, and P1's figures compare.

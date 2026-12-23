<div align="center">

# 🎛️ Harness efficiency: P3 Rules and specifications

**How well the ticket harness delivered phase P3, where its time and tokens went, and the levers that would make
the next phase cheaper and faster.**

![Phase](https://img.shields.io/badge/phase-P3-475569) ![Tickets](https://img.shields.io/badge/tickets-38%2F38%20merged-15803d) ![Tokens](https://img.shields.io/badge/tokens-936.31M-6d28d9) ![Rule](https://img.shields.io/badge/rule-TKT--30-1d4ed8)

</div>

> [!NOTE]
> 🟡 All 38 tickets of P3 are merged, at 24.64M tokens per ticket (936.31M over 38, P2 28.75M), with no review stop
> and one pull request left to a person (#421, T3.10). But the agent time per ticket rose to 3h05m05s (117h13m21s
> over 38, P2 1h14m33s): Verify is 27 % of it while the suite grew from 69.80s (8,346 tests, T3.01) to 849.23s (35,651
> tests, T3.38), and 64 blocked rounds sent 100 files back to their owners, 79 of them under `tests/`. The
> coordinator spent 3945.91M tokens and 173h18m23s over the window, 4.2 times the tickets' tokens, but the window also
> ran tickets of P4 to P9, so P3's own share of it is **not known**. Of the 74 lessons dated in the window (L-94 to
> L-167), 69 are closed, 4 still 🔴 open and 1 🟡 worked around.
> Written on 2026-12-23 by the `harness-efficiency` skill from
> `python3 .claude/scripts/reports/efficiency.py collect --phase P3` (TKT-30). Every number below comes from that
> output; what it could not know is written as **not known** (TKT-8). It is compared with the previous phase's report,
> [P2's](HARNESS-EFFICIENCY-P2.md), lever by lever; [P4's](HARNESS-EFFICIENCY-P4.md) and
> [P8's](HARNESS-EFFICIENCY-P8.md) cover overlapping windows, and their matching levers are named.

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

P3 has 38 tickets: the rules, their renderings and packs (T3.01 to T3.04, T3.23 to T3.28), managed files and the AI
coding tools' common layer (T3.29 to T3.31), the specifications folder, its checks, retro-specs, screens, mock-ups and
screenshots (T3.05 to T3.12), the hook catalogue (T3.13), clarification questions, wording, glossary, impact,
contradictions, change proposals and personas (T3.32 to T3.38), and nine tickets of epic E3.4, "Bootstrap harness
V2", that fix the harness building this repository (T3.14 to T3.22). Its window, 2026-12-11 to 2026-12-23, overlapped tickets of P4 to P9 run by the same harness (`git log
--first-parent origin/develop`); the figures below are P3's only.

| Measure | P3 | P2 | Verdict |
| --- | --- | --- | --- |
| Tickets in the graph · merged | 38 · 38 | 13 · 13 | 🟢 the phase is done |
| First ticket started | 2026-12-11 20:16:47 | 2026-12-08 09:06:04 | 🟢 |
| Last ticket merged | 2026-12-23 19:07:00 | 2026-12-09 10:18:39 | 🟢 |
| ⏱️ Wall time (first start to last merge) | 286h50m13s | 25h12m35s | 🟡 for 38 tickets in a chain of 6 (the critical path below) |
| Most tickets in flight at once (start to merge) | 12 | 12 | 🟡 12 plans written from 20:33 to 20:57 on 2026-12-17 (T3.04, T3.08, T3.09, T3.13, T3.24 to T3.26, T3.28, T3.31, T3.32, T3.35, T3.37) |
| Most workflow runs at once (plan or run) | 12 | 12 | 🟡 above TKT-4's 8 agents at once (LV-P3-20) |
| Most ticket-run workflows at once | 5 | 2 | 🟢 more runs together than in P2 |
| ⏱️ Wall time with at least one run working | 61h29m06s | 10h12m18s | 🔴 21 % of the wall time (61h29m06s of 286h50m13s), P2 41 % |
| ⏱️ Sum of overall ticket times | 707h09m00s | 137h18m00s | 🟡 summed over tickets that overlap |
| 🤖 Sum of agent time (runs) | 117h13m21s | 16h09m04s | 🔴 3h05m05s per ticket (117h13m21s over 38), P2 1h14m33s. The nine E3.4 harness tickets took 1h13m35s each (11h02m20s over 9), the 29 others 3h39m41s |
| ⏸️ Sum of time between runs (approvals, reviews, fixes) | 589h55m18s | 121h08m54s | 🟡 5.0 times the agent time (589h55m18s against 117h13m21s), P2 7.5 |
| 🔁 Workflow runs | 163 (44 ticket-plan, 119 ticket-run) | 62 (21, 41) | 🟡 44 plan runs for 38 tickets: 6 ended at the claim step in under a minute (below) |
| 🔁 Runs per ticket | 4.3 | 4.8 | 🟡 T3.02 and T3.12 made 8 each, T3.27 7 |
| 🪙 Tokens | 936.31M | 373.77M | 🟢 24.64M per ticket (936.31M over 38), P2 28.75M. The E3.4 tickets 13.43M each (120.83M over 9), the 29 others 28.12M. The coordinator's 3945.91M covers the whole window, every phase's tickets included (below) |
| Critical path by agent time | T3.05 → T3.06 → T3.09 → T3.10 → T3.11 → T3.12 = 20h22m07s | 4h43m51s | 🟡 33 % of the busy wall time (20h22m07s of 61h29m06s), P2 46 % |

```mermaid
pie showData title 🪙 Tokens by model, P3 (millions)
    "🔵 sonnet (workers)" : 487.50
    "🟢 haiku (documents, fixed commands)" : 265.84
    "🟣 opus (planner, reviewer)" : 182.97
```

## ⏱️ Where the time went

**By workflow phase** (sum over runs, from the collector):

| Workflow · phase | ⏱️ Time | P2 | Verdict |
| --- | --- | --- | --- |
| ticket-run · Waves | 46h46m14s | 5h03m29s | 🟡 40 % of the agent time (46h46m14s of 117h13m21s), P2 31 %; integrate 403 steps, 19h23m42s |
| ticket-run · Verify | 31h36m15s | 1h33m02s | 🔴 27 % of the agent time (31h36m15s of 117h13m21s); one verifier step takes 13m19s on average (35h44m57s over 161 steps) (LV-P3-01) |
| ticket-run · Review | 12h01m31s | 1h24m22s | 🟡 10 % of the agent time; reviewer steps 2h21m20s in all, the rest is fix rounds |
| ticket-plan · Plan | 8h26m23s | 4h23m33s | 🟢 7 % of the agent time (P2 27 %) |
| ticket-run · Gate | 5h28m49s | 15m15s | 🟡 7 ticket-runs ended at the gate in under a minute (🔁 Rework) |
| ticket-run · Finish | 3h46m05s | 26m01s | 🟡 refresh and finish meet README conflicts with develop ([L-141](LESSONS.md#l-141), [L-142](LESSONS.md#l-142), seen in T3.10's refresh) |
| ticket-plan · Ticket | 3h15m05s | 22m45s | 🟡 claim 31 steps, 45m36s |
| ticket-plan · Check | 3h13m57s | 7m55s | 🟡 11 "Plan fixed" events |
| ticket-plan · Write | 2h30m57s | 2h30m07s | 🟢 3m58s per ticket (2h30m57s over 38), P2 11m32s (2h30m07s over 13): T3.18 (#299) writes the plan from the planner's answer |

The run workflows add up to 99h38m54s (Waves + Verify + Review + Gate + Finish) and the plan workflows to 17h26m22s
(Plan + Ticket + Check + Write). The nine phases sum to 117h05m16s, 8m05s under the collector's agent time; why is
**not known**.

```mermaid
pie showData title ⏱️ Agent time by workflow phase, P3 (seconds)
    "ticket-run · Waves" : 168374
    "ticket-run · Verify" : 113775
    "ticket-run · Review" : 43291
    "ticket-plan · Plan" : 30383
    "ticket-run · Gate" : 19729
    "ticket-run · Finish" : 13565
    "ticket-plan · Ticket" : 11705
    "ticket-plan · Check" : 11637
    "ticket-plan · Write" : 9057
```

**By agent kind** (the collector's agent-kind table): 🟢 verifier 35h44m57s, 🔵 implementer 23h24m07s, 🟢 integrate
19h23m42s, 🔵 test-writer 16h44m43s, 🟣 planner 9h19m44s, 🟢 runner 8h14m20s, 🟢 doc-writer 4h17m16s, 🔵 integrator
2h53m19s, 🔵 ticket-writer 2h31m44s, 🟣 reviewer 2h21m20s, 🟢 outline 2h13m44s, 🟢 scribe 1h25m30s, 🔵 explainer
1h21m13s, 🟢 claim 45m36s, 🟢 verdict 42m54s, 🟢 `plan.py` 16m29s, 🟢 events 16m15s, 🟢 `DOC-PLAN.md` 10m46s, 🟢 follow
4m53s, 🟢 adopt 4m05s, 🟢 timings 3m41s, 🟢 guard 0m58s, 🟢 blocker 0m08s.

- 🔴 **The verifier is the largest kind by time, and among the cheapest by tokens** (14.77M, 61k output): it waits on
  `checks.py`. The whole suite in each ticket's `tests-evidences/pytest.txt` took 69.80s with 8,346 tests in
  [T3.01](T3.01/tests-evidences/pytest.txt) (merged 2026-12-12), 367.30s with 14,633 in
  [T3.07](T3.07/tests-evidences/pytest.txt) (2026-12-16), 505.06s with 19,904 in
  [T3.24](T3.24/tests-evidences/pytest.txt) (2026-12-18), 778.73s with 20,950 in
  [T3.35](T3.35/tests-evidences/pytest.txt) (2026-12-19), 787.02s with 31,511 in
  [T3.11](T3.11/tests-evidences/pytest.txt) and 849.23s with 35,651 in [T3.38](T3.38/tests-evidences/pytest.txt)
  (2026-12-23): 12.2 times longer (849.23s against 69.80s) within the phase. T3.11 stopped on "pytest tests: timed out
  after 900 s" at 21:50 on 2026-12-22 ([L-157](LESSONS.md#l-157), cap raised by #469, then by #481 for
  [L-163](LESSONS.md#l-163)) (LV-P3-01).
- 🔴 **The runs after the push approval verify again.** The ticket-runs that started after each ticket's first push
  approval event spent at least 4h43m21s in Verify (computed here from each `PROGRESS.md`'s run headings and Verify
  rows; T3.11 45m50s over 2 runs, T3.34 29m25s, T3.33 28m56s, T3.35 27m59s over 2 runs, T3.30 21m11s). A verdict is
  reused only when the code is unchanged since it passed (LV-P3-01).
- 🟡 **integrate: 403 steps, 19h23m42s**, 2m53s a step (P8 1m52s). Every integration redrew the graph of the whole
  package, 20 minutes at a time ([L-130](LESSONS.md#l-130), seen in T3.30, T3.33 and T3.37), until #409 merged at 20:36
  on 2026-12-19 (LV-P3-30, closed).
- 🟢 **The scribe fell to 61 steps for 44 plan runs, 19.35M** (P2 42 steps for 21, 25.25M): T3.18 (#299, 2026-12-12)
  has the plan written from the planner's structured answer ([T3.18](T3.18/TICKET.md)).

**The tickets**, slowest first by agent time, against the ticket graph's estimate (every P3 ticket is size M,
estimated at 34m12s):

| Ticket | 🤖 Agent time | Ratio to estimate | ⏱️ Overall | ⏸️ Between runs | 🔁 Runs | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| [T3.26](T3.26/PROGRESS.md) Rule packs, rules turned off, adoption backlogs | 6h48m59s | 12.0 | 39h55m16s | 33h06m16s | 5 | 🔴 31 tasks in 9 waves, 10 blocked rounds (17 files, 15 under `tests/`), 11 retries, 58.12M, the phase's largest |
| [T3.11](T3.11/PROGRESS.md) Screenshots of the mock-ups | 5h28m01s | 9.6 | 11h27m30s | 5h59m29s | 6 | 🔴 a wave stop (K08), a check stop on the 900 s cap ([L-157](LESSONS.md#l-157)), an environment stop on pytest's shared temporary folder ([L-158](LESSONS.md#l-158)) |
| [T3.28](T3.28/PROGRESS.md) A generic language pack | 5h16m59s | 9.3 | 38h58m37s | 33h41m37s | 4 | 🟡 a plan change at 23:13 on 2026-12-18; a blocker path refused as a guard test ([L-124](LESSONS.md#l-124)); code review wait 9h03m00s |
| [T3.24](T3.24/PROGRESS.md) Structural rules through a syntax-tree engine | 5h05m57s | 8.9 | 24h58m50s | 19h52m52s | 6 | 🟡 two full reviews; [L-113](LESSONS.md#l-113) and [L-119](LESSONS.md#l-119) seen in its runs; 2 plan changes |
| [T3.37](T3.37/PROGRESS.md) Change proposals as deltas | 5h03m34s | 8.9 | 49h22m58s | 44h19m24s | 3 | 🟡 3 blocked rounds (4 files), 6 retries; [L-130](LESSONS.md#l-130) seen |
| [T3.34](T3.34/PROGRESS.md) Glossary and terminology drift | 5h02m33s | 8.8 | 39h43m23s | 34h40m49s | 3 | 🟡 code review wait 35h10m00s; 12 follow-ups |
| [T3.35](T3.35/PROGRESS.md) What a change touches | 4h56m28s | 8.7 | 39h56m40s | 35h00m12s | 6 | 🔴 3 of 7 verify rounds failed; two gate stops; a stop on a telemetry test from develop fixed by #399 ([L-125](LESSONS.md#l-125)), then a plan change |
| [T3.13](T3.13/PROGRESS.md) Hook catalogue | 4h48m29s | 8.4 | 38h34m41s | 33h46m11s | 4 | 🟡 34 tasks, the phase's largest plan; a check stop; code review wait 10h50m00s |
| [T3.12](T3.12/PROGRESS.md) Mock-up and screenshot checks | 4h34m04s | 8.0 | 5h14m07s | 40m02s | 8 | 🔴 a wave-1 stop on an adoption that left `PLAN.md` failing `check_plan.py`, a check stop on the 📚 Specifications section, an environment stop when Claude Code shut down |
| [T3.33](T3.33/PROGRESS.md) Wording rules | 4h25m16s | 7.8 | 39h40m18s | 35h15m02s | 3 | 🟡 code review wait 35h43m00s; #425 open 3h33m00s ([L-137](LESSONS.md#l-137)) |
| ... the 28 others | 36m28s (T3.21) to 4h06m39s (T3.08) | 1.1 to 7.2 | | | 3 to 8 | 🟢 the E3.4 harness tickets T3.14 to T3.22 took 36m28s to 1h57m32s |

- **Estimates against measures:** 38 × 34m12s = 21h39m36s estimated against 117h13m21s measured, 5.4 times more (P2
  2.2). The graph's estimates are still the copied ones (LV-P3-12).
- **Critical path against wall time:** 20h22m07s of agent time against 61h29m06s with a run working and 286h50m13s of
  wall time. On the path, T3.09 waited 12h18m00s for its plan approval and
  T3.10 32h46m00s for its code review.

## 🪙 Where the tokens went

**By model**, with the TKT-7 tier (balanced: opus for the planner and the reviewer, sonnet for the coding agents, haiku
for documents and fixed commands):

| Model | Tier | Output | Cache write | Cache read | 🪙 Total | Share (P2) | Cache hit (P2) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔵 sonnet | workers | 7.46M | 60.11M | 419.89M | 487.50M | 52 % (49 %) | 87 % (88 %) | 🟡 implementer 262.95M over 491 steps, test-writer 167.82M over 439 |
| 🟢 haiku | documents, fixed commands | 5.00M | 74.63M | 186.18M | 265.84M | 28 % (25 %) | 71 % (73 %) | 🔴 the cheapest tier writes the most cache (74.63M, above sonnet's 60.11M); the doc-writer is 127.94M of it |
| 🟣 opus | planner, reviewer | 4.33M | 16.00M | 162.60M | 182.97M | 20 % (26 %) | 91 % (93 %) | 🟢 planner 1.78M a step (94.29M over 53, P2 2.44M), reviewer 1.32M (88.63M over 67, P2 1.30M) |

Input tokens are 0k to 2k for every model (rounded). Cost in money is **not known**: the repository holds no price
list.

**By agent kind** (steps · ❌ failed · 🔁 fixes · tokens · share · cache hit · smallest step):

| Kind | Model | Steps | ❌ | 🔁 | 🪙 Tokens | Share | Cache hit | Smallest step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| implementer | 🔵 sonnet | 491 | 120 | 78 | 262.95M | 28 % | 89 % | 77k |
| test-writer | 🔵 sonnet | 439 | 13 | 159 | 167.82M | 18 % | 87 % | 109k |
| doc-writer | 🟢 haiku | 127 | 9 | 26 | 127.94M | 14 % | 92 % | 106k |
| planner | 🟣 opus | 53 | 0 | 10 | 94.29M | 10 % | 90 % | 137k |
| reviewer | 🟣 opus | 67 | 0 | 0 | 88.63M | 9 % | 93 % | 78k |
| ticket-writer | 🔵 sonnet | 59 | 0 | 19 | 27.86M | 3 % | 87 % | 111k |
| integrate | 🟢 haiku | 403 | 0 | 0 | 26.98M | 3 % | 43 % | 31k |
| runner | 🟢 haiku | 372 | 0 | 0 | 24.81M | 3 % | 52 % | 31k |
| outline | 🟢 haiku | 348 | 0 | 0 | 23.70M | 3 % | 51 % | 63k |
| explainer | 🔵 sonnet | 55 | 0 | 0 | 21.83M | 2 % | 82 % | 70k |
| scribe | 🟢 haiku | 61 | 0 | 4 | 19.35M | 2 % | 77 % | 70k |
| verifier | 🟢 haiku | 161 | 0 | 0 | 14.77M | 2 % | 36 % | 32k |
| verdict | 🟢 haiku | 145 | 0 | 0 | 10.78M | 1 % | 48 % | 66k |
| events | 🟢 haiku | 103 | 0 | 0 | 7.07M | 1 % | 52 % | 32k |
| integrator | 🔵 sonnet | 56 | 0 | 0 | 6.51M | 1 % | 59 % | 33k |
| timings | 🟢 haiku | 39 | 0 | 0 | 2.60M | 0 % | 52 % | 64k |
| `plan.py` | 🟢 haiku | 33 | 0 | 6 | 2.32M | 0 % | 55 % | 64k |
| adopt | 🟢 haiku | 28 | 0 | 0 | 1.93M | 0 % | 53 % | 64k |
| claim | 🟢 haiku | 31 | 0 | 0 | 1.81M | 0 % | 52 % | 63k |
| `DOC-PLAN.md` | 🟢 haiku | 3 | 0 | 0 | 373k | 0 % | 58 % | 72k |
| follow | 🟢 haiku | 3 | 0 | 0 | 271k | 0 % | 44 % | 83k |
| blocker | 🟢 haiku | 2 | 0 | 0 | 139k | 0 % | 49 % | 68k |
| guard | 🟢 haiku | 1 | 0 | 0 | 67k | 0 % | 52 % | 67k |

- 🟡 **The implementers** failed 120 of 491 steps (24 %, P2 27 %). 🔴 **The test-writers** made 159 fix steps over 38
  tickets, 4.2 a ticket (P2 64 over 13, 4.9): [L-90](LESSONS.md#l-90) (tests handed off that break the convention
  rules) is still open, and 79 of the 100 files sent back to their owners are under `tests/` (the "blocking file(s)
  sent" events of every `PROGRESS.md`) (LV-P3-03).
- 🟡 **The doc-writer is the third kind by tokens:** 127.94M over 127 steps, 1.01M a step (P2 30.13M over 41, 0.73M),
  at 92 % cache hit. Why its steps grew is **not known** (LV-P3-29).
- 🟡 **Fixed commands:** the six haiku kinds that only run a command (outline, runner, integrate, events, timings,
  adopt) made 1,293 of the 3,080 steps (42 %) and spent 87.09M (23.70M + 24.81M + 26.98M + 7.07M + 2.60M + 1.93M), 9 %
  of 936.31M (P2 469 steps, 30.72M, 8 %), at a cache hit of 43 % to 53 %. The outline made 348 steps for 119
  ticket-runs, 2.9 a run (LV-P3-09).
- 🟡 Four "kinds" are not agent kinds: `DOC-PLAN.md` (a file name), `follow`, `blocker` and `guard` (LV-P3-17).

**By ticket:** T3.26 58.12M, T3.02 46.60M, T3.08 46.19M, T3.13 42.64M, T3.37 36.17M, then 7.60M (T3.21) to 32.95M
(T3.01). 🟢 No ticket holds more than 7 % of the phase (58.12M of 936.31M).

**The fixed cost of a step:** every session loads `CLAUDE.md` (4,323 bytes), `AGENT.md` (46,403 bytes) and
`.claude/rules/tickets.md` (12,269 bytes): 62,995 bytes in all (P2 62,306), 74 % of it `AGENT.md`. A step's first call
costs 29k tokens at the smallest, 33k at the median of the tickets' medians and 122k at the largest, over 38 tickets
(P2: 29k smallest, 151k largest) (LV-P3-19).

**The coordinator** ([`HARNESS-WORK-P3.md`](HARNESS-WORK-P3.md), written by step 1 of the skill): from
2026-12-11 20:16:47 to 2026-12-23 19:23:27, 2 main sessions and 125 helper agents, 173h18m23s active and 3945.91M
tokens.

| Work | ⏱️ Active time | 🪙 Tokens | Of which cache read | Share of P3's ticket tokens (collector) | Verdict |
| --- | --- | --- | --- | --- | --- |
| 🧰 harness and fix branches | 1h12m48s | 29.99M | 29.02M | 3 % | 🟢 identical to the P8 report's row (1h12m48s, 29.99M) |
| 🎫 `feature/tickets` | 146h45m58s | 3233.42M | 3094.49M | 345 % | 🔴 96 % cache read (3094.49M of 3233.42M) |
| ⚪ other branches | 25h19m37s | 682.51M | 656.55M | 73 % | 🟡 `develop` 337.40M (6h44m20s); 264 `worktree-wf_*` rows, 332.64M in all (computed here from the rows' rounded figures) |

- 🔴 **These figures are the window's, not P3's.** The window ran tickets of P4 to P9 beside P3's 38 (`git log
  --first-parent origin/develop`), so the collector's shares, which divide by P3's 936.31M alone, overstate P3's part;
  P3's own share of the coordinator is **not known** (LV-P3-04).
- 🟡 **The "other" rows are mostly the workflow runs' worktrees** (`worktree-wf_<hex>-<hex>-<n>`). Whether their
  332.64M counts workflow agents that the tickets' timings count too is **not known** (open point, LV-P3-04).
- 🟡 **The main session works on `feature/tickets` almost all the time:** 146h45m58s of 173h18m23s active (85 %). Which
  activities (progress reports, stops, hand fixes, merges) share it is **not known**: the file splits by branch only.

## 🔁 Rework

| Measure | P3 | P2 | Verdict |
| --- | --- | --- | --- |
| ❌ Verify rounds failed / all | 50 / 137 | 25 / 52 | 🟡 36 % failed (P2 48 %): T3.02 5/9, T3.12 4/6, T3.11 and T3.35 3 each. All converged |
| ❌ Check stops · environment stops | 7 · 2 | 6 · 0 | 🔴 check stops T3.02, T3.11, T3.12, T3.13, T3.25, T3.26, T3.27; environment stops T3.11 and T3.12 (below) |
| 🔁 Blocked rounds (files sent back, TKT-19) | 64 (100 files) | 24 (42) | 🔴 T3.26 10 (17), T3.36 5 (9), T3.07 and T3.08 4 each (7 and 8); 79 of the 100 files under `tests/`, 20 under `src/`, 1 under `.claude/` |
| ❌ Wave stops | 11 | 6 | 🟡 T3.08 and T3.16 2 each; T3.01, T3.05, T3.07, T3.11, T3.12, T3.22, T3.28 1 each |
| ❌ Gate stops (run headings, no collector column) | 7 | 3 | 🟡 ticket-runs under a minute: T3.05 run 2, T3.06 run 3, T3.08 run 2, T3.24 run 3, T3.26 run 4, T3.35 runs 2 and 5; only T3.08's has an event ("Run again with --force: the stale plan paths are default values of a setting (L-98)", [L-102](LESSONS.md#l-102)) |
| ➕ Files no task owned, adopted | 42 "No task owned" events, 11 "Fixer added" | 16, 3 | 🟡 three runs stopped on "a fixer blocked, or a hand-off refused as a whole" (T3.02, T3.31, T3.35) |
| 🔁 Retries | 95 | 34 | 🟡 T3.26 11, T3.01, T3.36 and T3.37 6 each, T3.08 and T3.11 5 each |
| ❌ Failed steps | 142 of 3,080 | 50 of 1,062 | 🟢 implementer 120, test-writer 13, doc-writer 9 |
| 🔁 Fix steps | 302 | 125 | 🟡 test-writer 159, implementer 78, doc-writer 26, ticket-writer 19, planner 10, `plan.py` 6, scribe 4 |
| Review rounds full / confirm | 39 / 27 | 13 / 11 | 🟢 one full review per ticket, two for T3.24 |
| Blocking findings | 36 | 18 | 🟢 0.9 per ticket (36 over 38, P2 1.4). T3.07 and T3.31 3 each |
| ❌ Review stops | 0 | 0 | 🟢 |
| 🔁 Plan changes | 16 | 5 | 🟡 T3.02, T3.03, T3.23 and T3.24 2 each; 11 "Plan fixed" events besides |
| 🔜 Follow-ups (harness) | 243 (41) | 88 (0) | 🟢 none holds a merge (TKT-12); the 41 harness follow-ups are the E3.4 tickets' |
| Assumptions | 79 | 28 | 🟡 T3.04 and T3.24 7 each, T3.12 and T3.33 6 each |
| Evidence files | 460 | 146 | 🟢 |
| ❌ Pull requests with a failing check run | 5 of 35 (#292, #293, #294, #300, #421) | 0 of 12 | 🟡 every failing run of #292, #293, #294 and #300 is cancelled, on pull requests with 2 to 5 commits pushed, and automerge merged them; #421 was left to a person |

**What the events say:**

- **Tests that break the rules reach the implementers ([L-90](LESSONS.md#l-90), [L-94](LESSONS.md#l-94)).** 15 of the
  17 files T3.26's runs sent back to their owners are under `tests/`, among them
  `tests/model/core/config/rule/test_packs.py` and `tests/module/rule/pack/removal/helpers.py`, each "blocked again
  ... with a new problem"; L-94 (a run hands a convention scanner to a worker) was seen in T3.02 (LV-P3-03).
- **The verdict and DEBUG lines ([L-95](LESSONS.md#l-95)).** Seen in T3.02's verify rounds 1 and 2 on 2026-12-14; no
  later P3 event cites it (LV-P3-15).
- **The check cap and the temporary folder.** T3.11 stopped at 21:50 on 2026-12-22 on "pytest tests: timed out after
  900 s", then at 22:41 on an environment problem: `OSError: could not create numbered dir with prefix log-state in
  /tmp/pytest-of-guillaume/...` ([L-157](LESSONS.md#l-157) closed by #469, [L-158](LESSONS.md#l-158) by #470).
- **A verdict lost when the session ended.** T3.12 stopped at 13:31 on 2026-12-23: "the single foreground run of
  `python3 .claude/scripts/tickets/checks.py --ticket T3.12` was killed by signal 15 while Claude Code shut down (exit
  137) ... No verdict JSON was printed". The same stop on the Bash timeout cost T8.07 three runs (LV-P8-02) (LV-P3-02).
- **A changed develop under a run.** T3.26 run 4 and T3.35 run 5 ended at the gate at 11:52 on 2026-12-19, after
  T3.13's merge, on a checkout that could not take develop ([L-126](LESSONS.md#l-126), closed by #401); T3.35 had
  stopped at 11:11 on a telemetry test, "whose failure came from develop and was fixed by #399" ([L-125](LESSONS.md#l-125)), and
  the person approved a plan change to drop its fix from K15 (LV-P3-08).
- **Adoptions that stop the run.** T3.12's wave 1 stopped at 10:03 on 2026-12-23: a file given to K03 left `PLAN.md`
  failing `check_plan.py`, as no task owned `src/hscaffold/model/core/config/README.md` (LV-P3-07).
- **Coordinator edits outside the plan ([L-80](LESSONS.md#l-80)).** T3.02: `render.py` "tracked back into the ticket,
  lost from its paths by the sub-folder move" (13:56 on 2026-12-14), then 85 convention templates "that the ticket
  wrote but had not tracked, so the check tree lacked them (162 failures in round 3)" (14:19); T3.27: 11 new files of
  `src/hscaffold/registry/source/` tracked into the ticket (14:05) (LV-P3-21).
- **A worker's edit of a file of no task.** T3.03 at 16:59 on 2026-12-14: K09 had changed
  `src/hscaffold/orchestrator/journal/recorder.py`, a file of no task, into "a TypeError at runtime", undone by hand.
  No lesson names it (open point, LV-P3-31).
- **Plan runs that ended at the claim.** T3.02, T3.03, T3.06, T3.23, T3.27 and T3.29 started a ticket-plan run at
  11:14:26 or 11:14:27 on 2026-12-14 that ended at 11:15:21 or 11:15:22, after a `done check` and a `claim` step of 0k
  tokens; each ran again from about 11:18. No event says why (open point, LV-P3-13).

## 🧱 Harness gaps met during the phase

**Merges during the phase's window** (the collector's table): 80 merges, 76 harness and 4 fixes (#348, #360, #399,
#432), 923 files and 25,176 lines; none came after the phase, before this report. The collector lists **no ticket
waiting** for any of them. The largest: #442 (71 files, 2,576 lines, the README graphs drawn only when a milestone
ends, [L-144](LESSONS.md#l-144)), #343 (78 files, 1,623 lines, the saved times and an agent's time from its own task,
[L-96](LESSONS.md#l-96)), #323 (28 files, 1,028 lines, a ticket that shares only mergeable files starts in its own
worktree). #352 touched the most files, 140. #360 (Windows CI) took 13h03m00s from first commit to merge, the longest;
then #461 1h18m00s, #487 1h17m00s, #352 1h16m00s, #480 1h11m00s; the others 0m00s to 1h09m00s. Besides them, the nine
E3.4 tickets of P3 itself were harness work: T3.14 (fix routing), T3.15 (the done check's verdict file), T3.16
(progress states), T3.17 (a verified assignee, TKT-36), T3.18 (the plan from the planner's answer), T3.19 (board
moves), T3.20 (workflow constants as data), T3.21 (a shared credit check) and T3.22 (finish and refresh rebuild on
`origin/develop`), 11h02m20s and 120.83M in all.

**Lessons of `docs/tickets/LESSONS.md` dated in the phase's window** (`lessons.py list`, 2026-12-11 to 2026-12-23):

| Lesson | Problem | Status | Closed by (merge of the window) or lever |
| --- | --- | --- | --- |
| [L-94](LESSONS.md#l-94) | A run hands a convention scanner to a worker (T3.02) | 🔴 Open | LV-P3-03 |
| [L-95](LESSONS.md#l-95) | The verdict sends a pytest failure to files named in captured DEBUG lines (T3.02) | 🔴 Open | LV-P3-15 |
| [L-96](LESSONS.md#l-96), [L-98](LESSONS.md#l-98), [L-99](LESSONS.md#l-99), [L-101](LESSONS.md#l-101) | Report times, fixers for unowned failures, lost reports, agents in a sub-folder | 🟢 Closed | #343, #356, #357 |
| [L-97](LESSONS.md#l-97) | The saved times of a ticket leave out its commit and its publication | 🔴 Open | LV-P3-10 (#343's title cites it; the page holds it open) |
| [L-100](LESSONS.md#l-100) | A test that takes a real adapter as its example of one not built yet breaks when it is built | 🔴 Open | LV-P3-16 |
| [L-102](LESSONS.md#l-102), [L-103](LESSONS.md#l-103), [L-105](LESSONS.md#l-105) to [L-131](LESSONS.md#l-131) | 29 lessons of 2026-12-18 and 2026-12-19: the gate's paths (T3.08, T3.35), fix-ups, publication, refresh (T3.25, T3.26), adopt, the runner, guard tests (T3.24, T3.28), the start set, finish, graphs (T3.30, T3.33, T3.37), telemetry, `conf/app.yaml` sections (T3.36), screen pages | 🟢 Closed | #361 to #412 |
| [L-104](LESSONS.md#l-104) | A pull request merged by hand leaves the other open pull requests behind develop | 🟡 Worked around | LV-P3-11 |
| [L-132](LESSONS.md#l-132) to [L-135](LESSONS.md#l-135) | `@include` targets as stale paths, a guard test fixed in the same round, a retry before the blocker's owner is integrated, a worker's false claim | 🟢 Closed | #418, #420, #423, #426 |
| [L-136](LESSONS.md#l-136), [L-137](LESSONS.md#l-137) | automerge after the binaries workflow; a GitHub API error in the merge step (#425, T3.33) | 🟢 Closed | #427 |
| [L-138](LESSONS.md#l-138) to [L-140](LESSONS.md#l-140) | The progress report's worktrees section, README-only conflicts at finish, a test keyring | 🟢 Closed | #429, #430, #432 |
| [L-141](LESSONS.md#l-141) to [L-146](LESSONS.md#l-146) | T3.10's refresh: waiting on other homes' finishes, `finish.lock` held 100 minutes drawing graphs, README graph merges, a hand-merged copy that dropped develop's lines (#421) | 🟢 Closed | #434, #435, #438, #442, #445, #446 |
| [L-147](LESSONS.md#l-147) to [L-156](LESSONS.md#l-156) | A ticket shown with another's pull request, stop-hook refusals for other tasks' files, plan-check paths, the plan view, macOS legs, an icon in a commit title, done tickets' plans | 🟢 Closed | #449 to #467 |
| [L-157](LESSONS.md#l-157) to [L-160](LESSONS.md#l-160) | The check cap and pytest's shared temporary folder (T3.11), file modes (T3.11), fix-ups in a home | 🟢 Closed | #469, #470, #472 |
| [L-161](LESSONS.md#l-161) to [L-167](LESSONS.md#l-167) | Throttle slots, an unawaited coroutine, the check cap again, a checkout without its prerequisite (T3.12), the failing test file, a changed integrated task, a second run on a live ticket | 🟢 Closed | #477, #481, #480, #487, #488, #489 (L-162: no merge of the collector's table names it, **not known**) |

Of the 74 lessons of the window, 69 are closed with a test, 1 worked around and 4 open (P2's report: 17 lessons,
10 of them open). Still 🔴 open or 🟡 worked around from earlier windows, and ranked below: [L-48](LESSONS.md#l-48),
[L-49](LESSONS.md#l-49), [L-50](LESSONS.md#l-50), [L-51](LESSONS.md#l-51), [L-54](LESSONS.md#l-54),
[L-57](LESSONS.md#l-57), [L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79), [L-80](LESSONS.md#l-80),
[L-81](LESSONS.md#l-81), [L-82](LESSONS.md#l-82), [L-83](LESSONS.md#l-83), [L-84](LESSONS.md#l-84),
[L-85](LESSONS.md#l-85), [L-86](LESSONS.md#l-86), [L-87](LESSONS.md#l-87), [L-88](LESSONS.md#l-88),
[L-89](LESSONS.md#l-89), [L-90](LESSONS.md#l-90) and [L-91](LESSONS.md#l-91).

Gaps met in P3 with no lesson: T3.12's verdict lost when Claude Code shut down; the six plan runs that ended at the
claim on 2026-12-14; six of the seven gate stops, which have no event; K09's edit of a file of no task in T3.03 (open
points).

**What each P2 lever changed** (P2 is the previous phase; the matching lever of the P8 report, written on the same day
over an overlapping window, is named where there is one):

| P2 lever | Done by | Measured in P3 | Verdict |
| --- | --- | --- | --- |
| LV-P2-01 plan once prerequisites are merged | in part: #480 ([L-164](LESSONS.md#l-164), seen in T3.12) | 11 "Plan fixed" events, 16 plan changes; L-82, L-89 open | 🟡 carried as LV-P3-05 (LV-P8-05) |
| LV-P2-02 convention checks before a test-writer's hand-off | in part: #450, #455 ([L-148](LESSONS.md#l-148), [L-152](LESSONS.md#l-152)) | test-writer 4.2 fixes a ticket (P2 4.9); 79 of 100 files sent back are tests; L-90 open | 🔴 carried as LV-P3-03 (LV-P8-04) |
| LV-P2-03 a safe `adopt` | in part: #364, #366, #387, #388, #426 ([L-107](LESSONS.md#l-107), [L-108](LESSONS.md#l-108), [L-118](LESSONS.md#l-118), [L-119](LESSONS.md#l-119), [L-135](LESSONS.md#l-135)) | 42 "No task owned"; 3 runs stopped on a refused hand-off; T3.12's wave-1 stop; L-85, L-88 open | 🟡 carried as LV-P3-07 (LV-P8-08) |
| LV-P2-04 `check_plan.py` and entity folders | in part: #451, #453 ([L-149](LESSONS.md#l-149), [L-150](LESSONS.md#l-150)) | L-84 worked around, L-91 open | 🟡 carried in LV-P3-03 |
| LV-P2-05 `plan.py` writes `PLAN.md` | done by T3.18 (#299) | Write 3m58s a ticket (P2 11m32s); scribe 19.35M for 44 plan runs (P2 25.25M for 21) | 🟢 no lever |
| LV-P2-06 environment verdict, follow develop | in part: an "environment problem" stop exists; #386, #401, #430, #434, #435 | 2 environment stops, T3.26 and T3.35 gate stops after T3.13's merge; L-78, L-79, L-81 open | 🟡 carried as LV-P3-02 and LV-P3-08 (LV-P8-02, LV-P8-07) |
| LV-P2-07 the coordinator by activity | in part: `HARNESS-WORK-P3.md` written, by branch only | 3945.91M and 173h18m23s over a window shared with P4 to P9 | 🔴 carried as LV-P3-04 (LV-P8-03) |
| LV-P2-08, LV-P2-09 fixed commands in one step, outline slices | not done | 1,293 of 3,080 steps, 87.09M; outline 2.9 a run | 🟡 carried as LV-P3-09 (LV-P8-09) |
| LV-P2-10 record the person's code review | not done | not known for 38 of 38 | 🟡 carried as LV-P3-06 (LV-P8-06) |
| LV-P2-11 `approve` names what it skips | in part: T3.18 (#299), "tickets-approve is never silent" ([T3.18](T3.18/TICKET.md)) | L-83, L-84 still 🟡 on the page | 🟢 carried as LV-P3-18 (LV-P8-19) |
| LV-P2-12 the stale-path gate | in part: #361, #385, #394, #405, #418, #452 ([L-102](LESSONS.md#l-102), [L-116](LESSONS.md#l-116), [L-122](LESSONS.md#l-122), [L-127](LESSONS.md#l-127), [L-132](LESSONS.md#l-132), [L-151](LESSONS.md#l-151)) | T3.08 run with `--force` twice; 7 gate stops; L-86 worked around | 🟢 carried as LV-P3-14 (LV-P8-20) |
| LV-P2-13 interfaces in the briefs | not known | 11 "Plan fixed" events | 🟡 carried in LV-P3-05 |
| LV-P2-14 a workflow change says the person must merge | not done | #421 (T3.10) changes `.github/workflows/ci.yml`, labelled `needs-person`, open 7h41m00s | 🟡 carried in LV-P3-11 |
| LV-P2-15 the latest pnpm in CI | not done | no P3 event cites L-87 | 🟢 carried as LV-P3-28 |
| LV-P2-16 collector fixes | in part: #438 counts cancelled checks ([L-143](LESSONS.md#l-143)), #449 ([L-147](LESSONS.md#l-147)) | four non-kinds; verifier 35h44m57s above Verify's 31h36m15s | 🟢 carried as LV-P3-17 (LV-P8-18) |
| LV-P2-17 calibrate estimates | not done | 5.4 times the estimate (P2 2.2) | 🟡 carried as LV-P3-12 (LV-P8-12) |
| LV-P2-18 instruction files | not done | 62,995 bytes; first call 29k to 122k | 🟢 carried as LV-P3-19 (LV-P8-21) |
| LV-P2-19 one cap for agents at once | not done | 12 workflow runs at once | 🟢 carried as LV-P3-20 |
| LV-P2-20 to LV-P2-26 (L-80, L-54, L-49, L-48, L-50, L-51, L-57) | in part: #386 ([L-117](LESSONS.md#l-117)), #480, #442 | the seven lessons still open or worked around; L-80 met three times (T3.02, T3.27) | carried as LV-P3-21 to LV-P3-27 |

## 👤 The person's load

| Measure | Value | Verdict |
| --- | --- | --- |
| Plan approvals | 38 "Plan approved" events for 38 tickets | 🟢 |
| Plan waits | 162h23m00s over 38 tickets | 🟡 148h29m00s of it is the 12 plans written from 20:33 to 20:57 on 2026-12-17 and approved by one group approval at 09:09 and 09:10 on 2026-12-18 (12h12m00s to 12h37m00s each); the others 3m00s to 1h17m00s |
| Code-review waits | 172h52m00s over 38 tickets | 🔴 T3.33 35h43m00s, T3.34 35h10m00s and T3.10 32h46m00s (approved at 09:00 on 2026-12-21), T3.01 14h04m00s, T3.17 13h47m00s, T3.13 10h50m00s, T3.35 9h56m00s, T3.28 9h03m00s: 161h19m00s for these eight. No event says why (open point) |
| Code review time (the person's) | **not known** | 🟡 no `Code review started` or `ended` event for any ticket (LV-P3-06) |
| Person actions (collector) | 33 | 🟡 18 code reviews and push approvals, 2 plan changes approved (T3.28, T3.35), 13 decisions and hand fixes (T3.02 4, T3.07 2, T3.08 2, T3.27 2, T3.03, T3.05, T3.06 1 each) |
| Hand fixes by the coordinator | 13 events | 🔴 files tracked back into a ticket (T3.02, T3.27, [L-80](LESSONS.md#l-80)), plan wording for the stale-path check (T3.02, T3.05, T3.06), a stray edit undone (T3.03), changes dropped from the main checkout and links removed (T3.07), a line too long fixed (T3.02), two starts with `--force` (T3.08), a failing test outside its code run again (T3.27) |
| Environment stops to restart | 2 | 🟡 T3.11 on 2026-12-22, T3.12 on 2026-12-23 |
| Pull requests left to a person (`needs-person`) | 1 of 35 (#421) | 🟡 open 7h41m00s, 2 commits, its second "keep the QA and wording text of the READMEs that develop added" ([L-146](LESSONS.md#l-146)); it changes `.github/workflows/ci.yml` |
| Waits for the ticket or the harness | 0 / 0 | 🟢 |
| The coordinator's active time | 173h18m23s over the window, 146h45m58s of it on `feature/tickets` | 🟡 the window's, every phase's tickets included ([`HARNESS-WORK-P3.md`](HARNESS-WORK-P3.md)) |

## 🎛️ Levers to improve the harness

Ranked by priority, then by the size of their evidence. Every lesson still 🔴 open or 🟡 worked around has its lever,
by ID. LV-P3-30 is already closed by a merge of the window and stays so the next report can measure it.

| ID | Lever | Evidence (numbers and files) | Expected gain | Cost | Rule or file to change | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| LV-P3-01 | Split the suite in the Verify loop: the tests of the touched packages and the convention tests in the fix rounds and the push run, the whole suite once per run (as LV-P8-01, and L-163's fix: "the next growth past 1200 s needs the suite split") | Verify 31h36m15s, 27 % of the agent time; verifier 161 steps, 35h44m57s, 13m19s a step. Suite in `tests-evidences/pytest.txt`: 69.80s (T3.01, 8,346 tests) to 849.23s (T3.38, 35,651). At least 4h43m21s of Verify after the push approvals. T3.11's stop on the 900 s cap | ⏱️ up to 4h43m21s from the push runs and part of 31h36m15s · 🪙 small (14.77M) | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js) Verify, [`verifier.md`](../../.claude/agents/verifier.md), TKT-6 | 🔴 |
| LV-P3-02 | Keep a verdict when the verifier's call ends: `checks.py` writes its verdict to a file the next run reads back, and a run whose checks were killed resumes them instead of stopping; the gap gets its lesson (as LV-P8-02; [L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79), 🔴 open) | T3.12 at 13:31 on 2026-12-23: `checks.py` "killed by signal 15 while Claude Code shut down (exit 137) ... No verdict JSON was printed"; T3.11's environment stop at 22:41 on 2026-12-22; T3.12 made 8 runs | ⏱️ one run's restart each · 👤 2 restarts · 🔁 2 environment stops | S | [`verifier.md`](../../.claude/agents/verifier.md), [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-6, TKT-22 | 🔴 |
| LV-P3-03 | Run the convention rules and strict mypy on a test-writer's files before its hand-off, refuse a scanner of `tests/convention/` in a worker's files, and have `check_plan.py` judge entity-folder names with a tested "-es" plural ([L-90](LESSONS.md#l-90), [L-94](LESSONS.md#l-94), [L-91](LESSONS.md#l-91) 🔴; [L-84](LESSONS.md#l-84) 🟡; LV-P2-02, LV-P2-04, LV-P8-04) | Test-writer 159 fix steps over 38 tickets, 4.2 a ticket; 64 blocked rounds sent 100 files back, 79 under `tests/`; T3.26 10 rounds (17 files, 15 tests), 11 retries, 6h48m59s; 95 retries in all | 🔁 part of 159 fixes and 64 blocked rounds · ⏱️ part of Waves' 46h46m14s | S | [`check_touched.py`](../../.claude/hooks/check_touched.py), [`test-writer.md`](../../.claude/agents/test-writer.md), [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), TKT-13, TKT-3, TKT-33 | 🔴 |
| LV-P3-04 | Measure the coordinator by phase and by activity: share its work by the ticket it served, tell the workflow agents' worktrees (`worktree-wf_*`) apart from its own helpers, and split `feature/tickets` by activity (LV-P2-07, LV-P8-03) | `HARNESS-WORK-P3.md`: 3945.91M and 173h18m23s over a window shared with P4 to P9; `feature/tickets` 3233.42M, 96 % cache read; "other" 682.51M, of it 264 `worktree-wf_*` rows (332.64M) and `develop` 337.40M; collector shares 345 % and 73 % against P3's 936.31M; 13 hand fixes in the events | 📊 the phase's whole cost becomes known · 🪙 **not known** until measured, the largest token figure of the window | M | [`progress.py`](../../.claude/scripts/reports/progress.py) `coordinator`, [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-10, TKT-30 | 🔴 |
| LV-P3-05 | Plan a ticket once its prerequisites are merged, show the planner its siblings' interfaces, and write the interfaces a task depends on into its brief ([L-82](LESSONS.md#l-82), [L-89](LESSONS.md#l-89), 🔴 open; LV-P2-01, LV-P2-13, LV-P8-05) | 12 plans written at once from 20:33 to 20:57 on 2026-12-17; 11 "Plan fixed" events, 16 plan changes, planner 10 and `plan.py` 6 fix steps | 🔁 part of 16 plan changes · ⏱️ part of Check's 3h13m57s | M | [`planner.md`](../../.claude/agents/planner.md), [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md), [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), TKT-3, TKT-20 | 🟡 |
| LV-P3-06 | Record the person's code review: the run that writes `Awaiting code review` names the `progress-review` skill, the next run writes its end (LV-P2-10, LV-P8-06) | Code review time **not known** for 38 of 38. Waits 172h52m00s, 161h19m00s of it for eight tickets; T3.10's 32h46m00s on the critical path | 👤 the person's load becomes measured | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`progress-review`](../../.claude/skills/progress-review/SKILL.md), TKT-18, TKT-10 | 🟡 |
| LV-P3-07 | Finish a safe `adopt`: refuse a `blocked_by` that is not one path, drop a block another task already fixed, give a README with the code it documents ([L-85](LESSONS.md#l-85), [L-88](LESSONS.md#l-88), 🔴 open; LV-P2-03, LV-P8-08) | 42 "No task owned", 11 "Fixer added"; three stops on "a fixer blocked, or a hand-off refused as a whole" (T3.02, T3.31, T3.35); T3.12's wave-1 stop on an adoption that left `PLAN.md` failing | 🔁 4 stops · ⏱️ **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) `adopt`, TKT-19 | 🟡 |
| LV-P3-08 | Follow develop when it moves under a run, and tell a failure that came from develop from the ticket's own ([L-81](LESSONS.md#l-81), 🔴 open; LV-P2-06, LV-P8-07) | T3.26 run 4 and T3.35 run 5 ended at the gate at 11:52 on 2026-12-19 after T3.13's merge ([L-126](LESSONS.md#l-126)); T3.35's telemetry stop from develop (#399) needed a plan change; T3.12's check stop on its 📚 Specifications section | 🔁 3 stops · 👤 1 plan change | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-6, TKT-25 | 🟡 |
| LV-P3-09 | Run more fixed commands in one runner step, and size the outline's slices by the plan (LV-P2-08, LV-P2-09, LV-P8-09) | 1,293 of 3,080 steps, 87.09M, cache hit 43 % to 53 %; outline 348 steps for 119 ticket-runs | 🪙 up to 87.09M, **not known** how much · ⏱️ part of integrate's 19h23m42s | M | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`runner.md`](../../.claude/agents/runner.md), `.claude/harness.json`, TKT-7 | 🟡 |
| LV-P3-10 | Count a ticket's commit and publication in its saved times ([L-97](LESSONS.md#l-97), 🔴 open; LV-P8-10) | Finish 3h46m05s here may miss them; #421 open 7h41m00s, #425 3h33m00s after their pushes | 📊 the next report's figures | S | [`progress.py`](../../.claude/scripts/reports/progress.py) `timings`, TKT-10 | 🟡 |
| LV-P3-11 | After a hand merge, update the other open pull requests' branches; when a ticket changes `.github/workflows/`, say at once that the person merges it ([L-104](LESSONS.md#l-104), 🟡 worked around; LV-P2-14, LV-P8-11) | #421 (T3.10) changes `.github/workflows/ci.yml`, `needs-person`, 2 commits, 5 cancelled runs, open 7h41m00s | ⏱️ part of 7h41m00s · 👤 1 merge | S | [`automerge.yml`](../../.github/workflows/automerge.yml), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-25, TKT-15 | 🟡 |
| LV-P3-12 | Calibrate the ticket graph's estimates from the measured phases (LV-P2-17, LV-P8-12) | 21h39m36s estimated against 117h13m21s (5.4 times, P2 2.2); 1.1 (T3.21) to 12.0 (T3.26) | ⏱️ better schedules | S | `phases/gantt/ticket-graph.json`, [`roadmap_gantt.py`](../../.claude/scripts/reports/roadmap_gantt.py) | 🟡 |
| LV-P3-13 | Every run that ends early writes its reason as an event: the gate's refusal, a plan run ended at the claim | 7 ticket-runs ended at the gate in under a minute, 6 with no event; 6 ticket-plan runs ended at the claim at 11:15 on 2026-12-14 (T3.02, T3.03, T3.06, T3.23, T3.27, T3.29), no event | 🔁 13 runs · 👤 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`ticket-plan.js`](../../.claude/workflows/ticket-plan.js), [`progress.py`](../../.claude/scripts/reports/progress.py) `event`, TKT-10 | 🟡 |
| LV-P3-14 | The stale-path gate leaves a `tmp_path` path unread ([L-86](LESSONS.md#l-86), 🟡; LV-P2-12, LV-P8-20) | Kin closed in the window: #361, #385, #394, #405, #418, #452; T3.08 started twice with `--force`; plan wording fixed by hand for T3.02, T3.05, T3.06 | 🔁 **not known** · 👤 part of 5 hand fixes | S | [`stale_plan_paths.py`](../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py), TKT-3 | 🟢 |
| LV-P3-15 | Let the verdict read a pytest failure's own file, never the captured DEBUG lines ([L-95](LESSONS.md#l-95), 🔴 open; LV-P8-15) | Seen in T3.02's verify rounds 1 and 2; #487 ([L-165](LESSONS.md#l-165)) routes a failure to its failing test file | 🔁 **not known** | S | `.claude/scripts/bootstrap_harness/checks/verdicts/`, TKT-19 | 🟢 |
| LV-P3-16 | Give the tests that use a real adapter as "one not built" to the ticket that builds it ([L-100](LESSONS.md#l-100), 🔴 open; LV-P8-16) | Seen in T4.11; no P3 event names it | 🔁 **not known** | S | [`planner.md`](../../.claude/agents/planner.md), [`test-writer.md`](../../.claude/agents/test-writer.md), TKT-3 | 🟢 |
| LV-P3-17 | Fix the collector: no file name, `follow`, `blocker` or `guard` as an agent kind, and the verifier's time within Verify's (LV-P2-16, LV-P8-18) | `DOC-PLAN.md`, `follow`, `blocker`, `guard` as kinds; verifier 35h44m57s, 4h08m42s above Verify's 31h36m15s; the nine phases 8m05s under the agent time | 📊 the next report's figures | S | [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-30 | 🟢 |
| LV-P3-18 | Check whether T3.18's silent-free `tickets-approve` closes [L-83](LESSONS.md#l-83) and [L-84](LESSONS.md#l-84) (🟡), and update the lessons with their test (LV-P2-11, LV-P8-19) | T3.18 (#299): "`tickets-approve` is never silent" ([T3.18](T3.18/TICKET.md)); both lessons still 🟡 on the page | 👤 **not known** | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), `docs/tickets/LESSONS.md` through `lessons.py`, TKT-22 | 🟢 |
| LV-P3-19 | Measure what the instruction files cost the agents that write no code (LV-P2-18, LV-P8-21) | 62,995 bytes, `AGENT.md` 46,403; first call 29k to 122k | 🪙 **not known** | M | `CLAUDE.md`, `.claude/agents/*.md`, TKT-7 | 🟢 |
| LV-P3-20 | Let TKT-4's "at most 8 agents" and TKT-35's `max_running` say one cap, and hold `/issue-plan` to it (LV-P2-19) | 12 workflow runs at once; 12 plans written within 24 minutes on 2026-12-17 | 🔁 **not known** | S | [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md), TKT-4, TKT-35 | 🟢 |
| LV-P3-21 | Track a coordinator's edit outside the plan by itself ([L-80](LESSONS.md#l-80), 🟡; LV-P2-20, LV-P8-22) | T3.02: `render.py` and 85 templates tracked by hand (162 failures in round 3); T3.27: 11 files tracked by hand | 🔁 a verify round of 162 failures · 👤 3 hand fixes | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-5 | 🟡 |
| LV-P3-22 | Start CI on `develop` after an automerge merge ([L-54](LESSONS.md#l-54), 🔴 open; LV-P2-21, LV-P8-23) | No P3 event cites it | 🔁 **not known** | M | [`automerge.yml`](../../.github/workflows/automerge.yml), TKT-15 | 🟢 |
| LV-P3-23 | Bring `develop` into `feature/tickets` as soon as a harness merge lands ([L-49](LESSONS.md#l-49), 🟡; LV-P2-22, LV-P8-24) | #386 ([L-117](LESSONS.md#l-117)) and #480 ([L-164](LESSONS.md#l-164), seen in T3.12); 80 merges in the window | 🔁 **not known** | M | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-25 | 🟢 |
| LV-P3-24 | A scratch sub-folder of its own for each agent ([L-48](LESSONS.md#l-48), 🟡; LV-P2-23, LV-P8-25) | No P3 event cites it | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-27 | 🟢 |
| LV-P3-25 | Tell a resumed session that its older process still runs ([L-50](LESSONS.md#l-50), 🟡; LV-P2-24, LV-P8-26) | No P3 event cites it | 🔁 **not known** | M | `.claude/hooks/`, TKT-9 | 🟢 |
| LV-P3-26 | Launch runs by `scriptPath` after a workflow change ([L-51](LESSONS.md#l-51), 🟡; LV-P2-25, LV-P8-13) | 76 harness merges in the window; whether a run loaded an older copy is **not known** | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-11 | 🟢 |
| LV-P3-27 | Draw graphs with develop's drawer ([L-57](LESSONS.md#l-57), 🟡; LV-P2-26, LV-P8-27) | #442 ([L-144](LESSONS.md#l-144)) draws the README graphs only when a milestone ends | 🔁 **not known** | M | [`readmes.py`](../../.claude/scripts/docs/readmes.py), TKT-29 | 🟢 |
| LV-P3-28 | Run the generated projects on the latest pnpm in CI ([L-87](LESSONS.md#l-87), 🟡; LV-P2-15, LV-P8-28) | No P3 event cites it | 🔁 **not known** | S | [`ci.yml`](../../.github/workflows/ci.yml), TKT-6 | 🟢 |
| LV-P3-29 | Find why the doc-writer's steps cost 1.01M each, and give it only the README and the files it documents | doc-writer 127.94M over 127 steps, 14 % of the phase (P2 30.13M over 41, 0.73M a step) | 🪙 part of 127.94M, **not known** how much | S | [`doc-writer.md`](../../.claude/agents/doc-writer.md), [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-7 | 🟢 |
| LV-P3-30 | Closed by #409 ([L-130](LESSONS.md#l-130)), #430, #434, #435, #445, #446: integration and refresh leave the README graphs to the checks and the finish | integrate 403 steps, 19h23m42s, 2m53s a step; L-130 seen in T3.30, T3.33, T3.37; T3.10's refresh held `finish.lock` 100 minutes ([L-142](LESSONS.md#l-142)) | ⏱️ to measure in the next report | S | TKT-29, TKT-25 | 🟢 |
| LV-P3-31 | Find how K09's edit of a file of no task reached integration in T3.03, and give the gap its lesson | T3.03 at 16:59 on 2026-12-14: `recorder.py` changed by K09, "a TypeError at runtime", undone by hand | 🔁 **not known** | S | [`check_touched.py`](../../.claude/hooks/check_touched.py), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) `handoff`, TKT-19, TKT-22 | 🟢 |

**LV-P3-01 comes first** because Verify is the one phase that grows with the code, not with the tickets: the suite
grew twelvefold within P3 (69.80s to 849.23s), the check cap was raised twice to keep up, and every verify round, fix
round and push run pays it again. P8's report ranks the same lever first. The next report should show a verifier step
well under 13m19s and Verify under a fifth of the agent time.

**LV-P3-02** is small: a verdict lost when a session ends or a call times out makes the person restart the run. The
next report should show no environment stop without its cause, and no run restarted for a verdict already computed.

**LV-P3-03** carries LV-P2-02 into a third phase: 79 of the 100 files sent back to their owners are tests, and T3.26
alone spent 10 blocked rounds and 11 retries on them. The next report should show fewer test-writer fix steps per
ticket than 4.2 and fewer than 64 blocked rounds for a phase of this size.

**LV-P3-04** comes before the next phase because the coordinator's 3945.91M is the largest token figure of the window,
4.2 times the tickets' 936.31M, and cannot be put against any phase: P8's report measured 2175.62M over its shorter
window, which overlaps P3's. Until the work is shared out by ticket and the workflow agents' worktrees are told apart,
no lever can be ranked against it. The next report should give the coordinator's share of its own phase.

## 📎 Data sources

- **Command:** `python3 .claude/scripts/reports/efficiency.py collect --phase P3`, on 2026-12-23 with `origin/develop`
  at `bed5732ea` (#502, T3.38's merge); GitHub **known**.
- **Coordinator:** `docs/tickets/HARNESS-WORK-P3.md`, written by
  `python3 .claude/scripts/reports/progress.py coordinator --phase P3 --write` (step 1), read by the collector run again
  after it; its branch rows read for the `develop` and `worktree-wf_*` figures.
- **Lessons:** `python3 .claude/scripts/reports/lessons.py list` and the summary of `docs/tickets/LESSONS.md` (L-94 to
  L-167 dated in the window, read only; each lesson's "Seen" line for the P3 tickets it names).
- **Files read for causes:** `docs/tickets/T3.01/` to `docs/tickets/T3.38/` (`PROGRESS.md`: events, run headings,
  phase rows; `tests-evidences/pytest.txt` of the 29 tickets that have one), [`T3.18/TICKET.md`](T3.18/TICKET.md);
  [`HARNESS-EFFICIENCY-P2.md`](HARNESS-EFFICIENCY-P2.md) and [`HARNESS-EFFICIENCY-P8.md`](HARNESS-EFFICIENCY-P8.md);
  `gh pr view 421` for its commits, labels and `.github/` files; `git log --first-parent origin/develop` for the
  window.
- **Figures computed here,** each naming its terms: the ratios of busy to wall time, of time between runs to agent
  time, of the critical path to busy time, of each workflow phase to the agent time; agent time and tokens per ticket,
  and for the E3.4 tickets against the others; the coordinator's tokens against the tickets' and its
  `feature/tickets` share of its active time; the sum of the `worktree-wf_*` rows; the verifier's and integrate's time per step; the Verify of the runs
  that started after each ticket's first push-approval event (a lower bound); the plan and run workflows' sums; the
  estimates' sum and ratios; the fixed-command kinds' steps and tokens; the planner's, reviewer's and doc-writer's
  tokens per step; test-writer fixes per ticket; the files sent back by root folder; the sums of the largest plan and
  code-review waits; the counts of "No task owned", "Fixer added", "Plan fixed", "Plan approved" and stop events.
- **Limits:** times are local (UTC+1; git and GitHub dates converted). Token figures are rounded (k, M) by the
  collector. The sums of overall ticket time and of time between runs add tickets that overlap. Money is **not known**
  (no price list). Every timing of P3 was written after 2026-11-28, so the earlier double counting of tokens does not
  apply, and P2's figures compare. The saved times leave out each ticket's commit and publication
  ([L-97](LESSONS.md#l-97)). The coordinator's figures cover the whole window, every phase's tickets included.

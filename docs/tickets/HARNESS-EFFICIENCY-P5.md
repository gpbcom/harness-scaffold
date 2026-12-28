<div align="center">

# 🎛️ Harness efficiency: P5 Orchestrator and tickets

**How well the ticket harness delivered phase P5, where its time and tokens went, and the levers that would make
the next phase cheaper and faster.**

![Phase](https://img.shields.io/badge/phase-P5-475569) ![Tickets](https://img.shields.io/badge/tickets-31%2F31%20merged-15803d) ![Tokens](https://img.shields.io/badge/tokens-888.89M-6d28d9) ![Rule](https://img.shields.io/badge/rule-TKT--30-1d4ed8)

</div>

> [!NOTE]
> 🟡 All 31 tickets of P5 are merged, the last (T5.27) by #544 at 11:31 on 2026-12-28, with 28.67M tokens per ticket
> (P4 24.12M) and 7 of 31 pull requests with a failing or cancelled check run. But the agent time per ticket rose to
> 4h45m59s (P4 3h09m27s): 40h45m54s of it is four runs whose last steps stood still from about 01:00 to 09:23 on
> 2026-12-23, and Verify took 48h21m03s as the whole suite grew from 59.46s to 1001.75s within the phase. Of the 102
> lessons met in the window, 97 are closed, 4 still 🔴 open and 1 🟡 worked around; 106 harness and fix merges landed
> during it. Written on 2026-12-28 by the `harness-efficiency` skill from
> `python3 .claude/scripts/reports/efficiency.py collect --phase P5` (TKT-30). Every number below comes from that
> output; what it could not know is written as **not known** (TKT-8). P5 is compared with
> [the P4 report](HARNESS-EFFICIENCY-P4.md), lever by lever.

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

P5 has 31 tickets, all size M: the orchestrator's task graph, agent runs, worktrees, journal and progress (T5.01 to
T5.05), opening, running, reviewing and finishing a ticket (T5.06 to T5.10), groups and the start rule (T5.11), the
timings and the efficiency report (T5.12), specifications from `INTERVIEW.md` (T5.13), the shared credit check (T5.14),
workflow packs and model catalogues (T5.15 to T5.20), review lenses, plan questions, the verified assignee, fix routing,
progress states (T5.21 to T5.25), the open multi-provider adapter (T5.26), parity with the bootstrap harness (T5.27),
the interview facilitation (T5.28), the data model (T5.29) and the icon list (T5.30, T5.31). Its window overlapped
tickets of other phases run by the same harness; the figures below are P5's only.

| Measure | P5 | P4 | Verdict |
| --- | --- | --- | --- |
| Tickets in the graph · merged | 31 · 31 | 17 · 17 | 🟢 the phase is done |
| First ticket started | 2026-12-11 20:16:48 | 2026-12-11 20:16:48 | 🟢 |
| Last ticket merged | 2026-12-28 11:31:59 | 2026-12-21 09:46:47 | 🟢 |
| ⏱️ Wall time (first start to last merge) | 399h15m11s | 229h29m59s | 🟡 1.7 times P4's for 1.8 times its tickets. T5.26 was held from 2026-12-18 to 2026-12-25 by the owner's decision on Q17, and T5.27 waited on it (below) |
| Most tickets in flight at once (start to merge) | 6 | 10 | 🟢 |
| Most workflow runs at once (plan or run) | 6 | 10 | 🟢 |
| Most ticket-run workflows at once | 5 | 6 | 🟢 |
| ⏱️ Wall time with at least one run working | 74h04m34s | 33h35m41s | 🔴 18.6 % of the wall time (74h04m34s of 399h15m11s), P4 15 %; it includes about 8h20m of the night of 2026-12-23 when four runs stood still (below) |
| ⏱️ Sum of overall ticket times | 796h59m20s | 479h34m57s | 🟡 summed over tickets that overlap |
| 🤖 Sum of agent time (runs) | 147h45m40s | 53h40m45s | 🔴 4h45m59s per ticket (147h45m40s over 31), P4 3h09m27s. Without the four stalled runs (40h45m54s) it is 3h27m05s |
| ⏸️ Sum of time between runs (approvals, reviews, fixes) | 649h13m22s | 425h54m07s | 🟡 4.39 times the agent time (649h13m22s against 147h45m40s), P4 7.9. T5.26 alone holds 181h57m50s (28 %) |
| 🔁 Workflow runs | 164 (34 ticket-plan, 130 ticket-run) | 93 (28, 65) | 🟡 34 plan runs for 31 tickets: T5.16 and T5.28 each made a plan run of 0m59s at 11:14:27 on 2026-12-14 before the real one, T5.26 was planned twice |
| 🔁 Runs per ticket | 5.3 | 5.5 | 🟡 T5.31 14 runs, T5.28 12 |
| 🪙 Tokens | 888.89M | 409.98M | 🟡 28.67M per ticket (888.89M over 31), P4 24.12M |
| Critical path by agent time | T5.02 → T5.06 → T5.07 → T5.09 → T5.10 → T5.15 → T5.21 → T5.27 = 34h18m22s | 16h28m24s | 🟡 46.3 % of the busy wall time (34h18m22s of 74h04m34s); T5.10's stalled run is on it |

```mermaid
pie showData title 🪙 Tokens by model, P5 (millions)
    "🔵 sonnet (workers)" : 479.45
    "🟢 haiku (documents, fixed commands)" : 234.07
    "🟣 opus (planner, reviewer)" : 175.38
```

## ⏱️ Where the time went

**By workflow phase** (sum over runs, from the collector):

| Workflow · phase | ⏱️ Time | P4 | Verdict |
| --- | --- | --- | --- |
| ticket-run · Verify | 48h21m03s | 13h22m16s | 🔴 32.7 % of the agent time (48h21m03s of 147h45m40s): the whole suite grew 16.8 times within the phase (below), and T5.31's run 10 spent 8h17m17s in it on one stalled verifier step (LV-P5-01, LV-P5-02) |
| ticket-run · Waves | 45h08m10s | 18h03m07s | 🟡 30.5 %; 48 blocked rounds (70 files) and 17 wave stops (P4 24 and 6) |
| ticket-run · Review | 20h49m59s | 8h04m54s | 🟡 32 full reviews and 31 confirm rounds, 53 blocking findings; T5.24's run 2 spent 8h39m27s in it, on its stalled "verifier after review 1" step |
| ticket-run · Finish | 19h05m02s | 2h19m58s | 🔴 8.2 times P4's; T5.29's run 2 spent 8h20m43s in it (its explainer step, 8h20m18s) and T5.10's run 4 8h17m51s (its events step, 8h16m18s), both in the stalled night (LV-P5-02) |
| ticket-plan · Plan | 6h05m57s | 5h02m37s | 🟢 4 % of the agent time |
| ticket-run · Gate | 2h49m48s | 1h53m43s | 🟡 |
| ticket-plan · Ticket | 2h16m36s | 1h19m14s | 🟢 |
| ticket-plan · Write | 1h42m33s | 2h38m03s | 🟢 down by 55m30s although the plans are twice as many |
| ticket-plan · Check | 1h20m05s | 53m16s | 🟢 |

The nine phases sum to 147h39m13s, 6m27s under the collector's agent time; why is **not known**.

```mermaid
pie showData title ⏱️ Agent time by workflow phase, P5 (seconds)
    "ticket-run · Verify" : 174063
    "ticket-run · Waves" : 162490
    "ticket-run · Review" : 74999
    "ticket-run · Finish" : 68702
    "ticket-plan · Plan" : 21957
    "ticket-run · Gate" : 10188
    "ticket-plan · Ticket" : 8196
    "ticket-plan · Write" : 6153
    "ticket-plan · Check" : 4805
```

**The stalled night of 2026-12-23.** Four runs ended between 09:23:42 and 09:25:05 on 2026-12-23 after their last step
stood still for about eight hours (run headings and step rows of each `PROGRESS.md`):

| Run | ⏱️ Run time | The step that stood still |
| --- | --- | --- |
| [T5.24](T5.24/PROGRESS.md) run 2, from 21:33:47 on 2026-12-22 | 11h50m44s | verifier after review 1, 00:51:26 to 09:22:40, 8h31m14s, 0k output |
| [T5.29](T5.29/PROGRESS.md) run 2, from 21:33:47 on 2026-12-22 | 11h51m17s | explainer, 01:04:32 to 09:24:51, 8h20m18s |
| [T5.10](T5.10/PROGRESS.md) run 4, from 00:49:24 | 8h34m22s | events, 01:06:20 to 09:22:39, 8h16m18s, 0k output |
| [T5.31](T5.31/PROGRESS.md) run 10, from 00:54:10 | 8h29m31s | verifier round 1, 01:05:31 to 09:22:39, 8h17m08s, 0k output |

Together 40h45m54s, 27.6 % of the phase's agent time; T5.24, T5.31, T5.29 and T5.10 are the four slowest tickets by
agent time. No event of these tickets says why the steps stood still: an open point (LV-P5-02).
[L-161](LESSONS.md#l-161) was seen on "the paused ticket workflows of 2026-12-23" (four agents of runs paused by hand
held throttle slots, closed by #477 at 09:51 that morning); whether these four runs are those is **not known**. Each of
the four stalled step rows is written twice in its `PROGRESS.md`, and the collector counts both (LV-P5-06).

**By agent kind** (the collector's agent-kind table, steps that run side by side summed): 🟢 verifier 76h21m16s,
🔵 implementer 41h56m10s, 🔵 test-writer 21h22m06s, 🔵 explainer 17h31m54s, 🟢 events 16h51m58s, 🟢 integrate
8h26m28s, 🟣 planner 6h41m51s, 🟢 runner 3h34m17s, 🟢 doc-writer 3h33m27s, 🟢 outline 2h33m12s, 🟣 reviewer 2h10m43s,
🔵 ticket-writer 1h41m31s, 🔵 integrator 1h03m13s, 🟢 scribe 54m01s, 🟢 verdict 51m23s, 🟢 blocker 46m52s,
🟢 `DOC-PLAN.md` 43m33s, 🟢 claim 22m06s, 🟢 adopt 12m36s, 🟢 `plan.py` 10m40s, 🔵 `DOC-TICKET.md` 8m11s, 🟢 timings
2m43s, 🟢 follow 1m41s, 🟢 guard 1m16s, 🔵 K09 0m52s, 🟢 READMEs 0m08s.

- 🔴 **The verifier's 76h21m16s over 185 steps** (24m46s a step, P4 10m16s) holds the two stalled verifier rows twice,
  33h36m44s; without them it is 42h44m32s over 181 rows, 14m10s a row. The whole suite of each ticket's
  `tests-evidences/pytest.txt` (`uv run pytest tests -q -n 2`, harness and CI tests left out) took 59.46s with 6,923
  tests in T5.01 (merged 2026-12-11), 393.55s with 15,049 in T5.06 (2026-12-17), 607.99s with 24,009 in T5.11
  (2026-12-21), 854.11s with 33,506 in T5.24 (2026-12-23) and 1001.75s with 43,654 in T5.27 (2026-12-28). Every round
  of every ticket runs it (LV-P5-01).
- 🟡 **The explainer** (17h31m54s) and **events** (16h51m58s) are 16h40m36s and 16h32m36s of stalled rows counted twice;
  the other explainer steps take 1m52s to 2m49s at the longest, the other events steps 0m06s to 0m58s.
- 🟢 **integrate: 349 steps, 8h26m28s,** 1m27s a step against 2m38s in P4 (7h27m25s over 170): #409 (L-130) took the
  graphs out of the integration on 2026-12-19 (LV-P4-29).

**The waits between runs.** T5.26 holds 181h57m50s: on 2026-12-18 at 10:26 the owner decided that "the agent-neutral
base stays unmerged until Q17 is answered; T5.26 is not run again before then"; it was planned again at 01:53 on
2026-12-25 and merged at 14:37 that day (#534). Three approved plans waited days for their first build run, with no
event saying why (open point, LV-P5-09):

| Ticket | Plan approved | First build run | ⏸️ Wait |
| --- | --- | --- | --- |
| [T5.28](T5.28/PROGRESS.md) | 12:55 on 2026-12-14 | 15:33:26 on 2026-12-17 | about 74h38m |
| [T5.27](T5.27/PROGRESS.md) | 15:52 on 2026-12-25 | 08:56:04 on 2026-12-28 | about 65h04m |
| [T5.30](T5.30/PROGRESS.md) | 18:39 on 2026-12-19 | 12:39:09 on 2026-12-21 | about 42h00m |

The collector's "plan wait" stops at the approval, so these waits are only in "between runs".

**The tickets**, slowest first by agent time, against the ticket graph's estimate (every P5 ticket is size M, estimated
at 34m12s):

| Ticket | 🤖 Agent time | Ratio to estimate | ⏱️ Overall | ⏸️ Between runs | 🔁 Runs | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| [T5.31](T5.31/PROGRESS.md) Repository pages restyled from the icon list | 18h22m28s | 32.2 | 24h10m31s | 5h48m02s | 14 | 🔴 run 10 stalled 8h29m31s; 8 plan changes, 15 retries, 6 wave stops, 8 blocked rounds (12 files); its overall time is read against #339, not its own merge (LV-P5-06) |
| [T5.24](T5.24/PROGRESS.md) Fix routing, retries and the verdict file | 13h38m35s | 23.9 | 15h43m36s | 2h05m01s | 5 | 🔴 run 2 stalled 11h50m44s; 5 blocked rounds (7 files), 2 check stops |
| [T5.29](T5.29/PROGRESS.md) The data model drafted and enforced | 12h26m32s | 21.8 | 13h18m10s | 51m38s | 3 | 🔴 run 2 stalled 11h51m17s; code review wait 8h52m00s |
| [T5.10](T5.10/PROGRESS.md) Finish: one commit and its pull request | 10h53m29s | 19.1 | 14h06m15s | 3h12m45s | 4 | 🔴 run 4 stalled 8h34m22s; code review wait 8h49m00s |
| [T5.28](T5.28/PROGRESS.md) Interview facilitation | 8h04m14s | 14.2 | 97h36m54s | 89h32m39s | 12 | 🟡 34 tasks; 6 of 10 verify rounds failed, 6 blocking findings, 2 plan changes (the YAML move asked at 14:14 on 2026-12-14) |
| [T5.30](T5.30/PROGRESS.md) The icons of every generated document | 5h28m21s | 9.6 | 47h49m08s | 42h20m46s | 5 | 🟡 4 blocked rounds (8 files), 7 retries, 2 wave stops |
| [T5.23](T5.23/PROGRESS.md) A verified assignee | 5h26m44s | 9.6 | 5h32m56s | 6m12s | 7 | 🟡 2 environment stops, 3 blocked rounds (6 files) |
| [T5.09](T5.09/PROGRESS.md) Review and the person's push approval | 5h05m29s | 8.9 | 6h56m48s | 1h51m18s | 7 | 🟡 7 of 9 verify rounds failed, 2 check stops on DEBUG lines ([L-95](LESSONS.md#l-95)) |
| [T5.13](T5.13/PROGRESS.md) Specifications from `INTERVIEW.md` | 4h54m38s | 8.6 | 8h02m05s | 3h07m26s | 5 | 🟡 a review stop, 4 confirm rounds |
| [T5.15](T5.15/PROGRESS.md) Workflow packs | 4h40m53s | 8.2 | 5h03m07s | 22m13s | 9 | 🟡 2 environment stops |
| [T5.12](T5.12/PROGRESS.md) Timings and the efficiency report | 4h10m00s | 7.3 | 5h31m24s | 1h21m24s | 5 | 🟡 4 blocked rounds (6 files) |
| [T5.26](T5.26/PROGRESS.md) Open multi-provider adapter | 3h54m53s | 6.9 | 185h52m44s | 181h57m50s | 8 | 🟡 held by the owner's decision on Q17; a review stop |
| [T5.18](T5.18/PROGRESS.md) The `quick` and `thorough` packs | 3h51m39s | 6.8 | 4h16m15s | 24m35s | 4 | 🟡 an environment stop at 19:23 on 2026-12-23 |
| [T5.07](T5.07/PROGRESS.md) Run and integrate a ticket | 3h47m39s | 6.7 | 4h01m39s | 13m59s | 4 | 🟡 5 blocked rounds (6 files); PR open 13h39m00s |
| [T5.25](T5.25/PROGRESS.md) Progress states and turn counts | 3h37m41s | 6.4 | 17h19m06s | 13h41m24s | 7 | 🟡 2 environment stops, 9 assumptions |
| [T5.06](T5.06/PROGRESS.md) Open and plan a ticket | 3h27m57s | 6.1 | 43h36m50s | 40h08m53s | 6 | 🟡 plan wait 19h38m00s, 5 person actions |
| [T5.21](T5.21/PROGRESS.md) Review lenses in parallel | 2h59m48s | 5.3 | 3h28m51s | 29m03s | 3 | 🟡 6 retries |
| [T5.16](T5.16/PROGRESS.md) Model catalogues | 2h58m57s | 5.2 | 50h57m16s | 47h58m19s | 6 | 🟡 first run at 15:46:09 on 2026-12-15, two minutes after #323 merged; 5 blocking findings |
| [T5.20](T5.20/PROGRESS.md) Agent kinds on several tools | 2h40m14s | 4.7 | 2h50m27s | 10m12s | 3 | 🟢 |
| [T5.17](T5.17/PROGRESS.md) Provider neutrality | 2h29m06s | 4.4 | 12h15m31s | 9h46m24s | 3 | 🟢 |
| [T5.03](T5.03/PROGRESS.md) Worktrees and hand-offs | 2h20m00s | 4.1 | 3h26m08s | 1h06m07s | 6 | 🟡 9 of 11 verify rounds failed, 3 check stops |
| [T5.22](T5.22/PROGRESS.md) Plan questions | 2h11m51s | 3.9 | 23h27m22s | 21h15m31s | 4 | 🟡 started twice with `--force` |
| [T5.14](T5.14/PROGRESS.md) One credit check | 2h10m02s | 3.8 | 25h23m38s | 23h13m36s | 5 | 🟡 8 person actions: the folder layout, 1,837 files moved |
| [T5.27](T5.27/PROGRESS.md) Parity with the bootstrap harness | 2h01m40s | 3.6 | 68h54m47s | 66h53m07s | 5 | 🟡 planned before T5.26 merged, a wave-4 stop and a plan change at 09:18 on 2026-12-28 |
| [T5.19](T5.19/PROGRESS.md) Workflow commands | 1h55m06s | 3.4 | 2h48m16s | 53m10s | 3 | 🟢 |
| [T5.08](T5.08/PROGRESS.md) Done check from the language packs | 1h48m02s | 3.2 | 2h05m52s | 17m50s | 3 | 🟢 |
| [T5.05](T5.05/PROGRESS.md) Progress report | 1h46m28s | 3.1 | 23h02m24s | 21h15m55s | 3 | 🟢 |
| [T5.04](T5.04/PROGRESS.md) Run journal and resume | 1h37m21s | 2.8 | 18h02m23s | 16h25m02s | 4 | 🟢 |
| [T5.02](T5.02/PROGRESS.md) Agent runs through headless modes | 1h21m27s | 2.4 | 19h58m36s | 18h37m08s | 4 | 🟡 3 of 5 verify rounds failed |
| [T5.01](T5.01/PROGRESS.md) Task graph and waves | 1h03m42s | 1.9 | 1h23m42s | 19m59s | 3 | 🟢 |

- **Estimates against measures:** 31 × 34m12s = 17h40m12s estimated against 147h45m40s measured, 8.4 times more (P4
  5.5). The graph's `calibration` block is still the copied one (LV-P5-18).
- **Critical path against wall time:** 34h18m22s of agent time against 74h04m34s with a run working and 399h15m11s of
  wall time. The longest waits on the path were T5.27's 65 hours between approval and first run, and T5.06's plan wait
  of 19h38m00s.

## 🪙 Where the tokens went

**By model**, with the TKT-7 tier (balanced: opus for the planner and the reviewer, sonnet for the coding agents, haiku
for documents and fixed commands):

| Model | Tier | Output | Cache write | Cache read | 🪙 Total | Share (P4) | Cache hit (P4) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔵 sonnet | workers | 6.92M | 58.21M | 414.31M | 479.45M | 54 % (50 %) | 88 % (89 %) | 🟡 implementer 255.60M over 388 steps, test-writer 171.63M over 389 |
| 🟢 haiku | documents, fixed commands | 4.37M | 72.40M | 157.27M | 234.07M | 26 % (29 %) | 68 % (68 %) | 🔴 the cheapest tier still writes the most cache (72.40M, P4 37.00M) |
| 🟣 opus | planner, reviewer | 3.75M | 13.70M | 157.92M | 175.38M | 20 % (21 %) | 92 % (89 %) | 🟡 planner 2.48M a step (96.78M over 39, P4 1.67M), reviewer 1.23M (78.61M over 64, P4 0.94M) |

Input tokens are 0k to 1k for every model (rounded). Cost in money is **not known**: the repository holds no price list.

**By agent kind** (steps · ❌ failed · 🔁 fixes · tokens · share · cache hit · smallest step):

| Kind | Model | Steps | ❌ | 🔁 | 🪙 Tokens | Share | Cache hit | Smallest step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| implementer | 🔵 sonnet | 388 | 94 | 52 | 255.60M | 29 % | 90 % | 73k |
| test-writer | 🔵 sonnet | 389 | 16 | 133 | 171.63M | 19 % | 87 % | 110k |
| doc-writer | 🟢 haiku | 119 | 12 | 37 | 101.58M | 11 % | 91 % | 162k |
| planner | 🟣 opus | 39 | 0 | 7 | 96.78M | 11 % | 93 % | 106k |
| reviewer | 🟣 opus | 64 | 0 | 0 | 78.61M | 9 % | 91 % | 134k |
| explainer | 🔵 sonnet | 40 | 0 | 0 | 23.93M | 3 % | 82 % | 71k |
| outline | 🟢 haiku | 345 | 0 | 0 | 23.67M | 3 % | 51 % | 64k |
| integrate | 🟢 haiku | 349 | 0 | 0 | 23.34M | 3 % | 46 % | 30k |
| ticket-writer | 🔵 sonnet | 40 | 0 | 6 | 22.96M | 3 % | 86 % | 111k |
| runner | 🟢 haiku | 322 | 0 | 0 | 21.97M | 2 % | 51 % | 33k |
| verifier | 🟢 haiku | 185 | 0 | 0 | 15.60M | 2 % | 32 % | 32k |
| scribe | 🟢 haiku | 47 | 0 | 0 | 14.09M | 2 % | 78 % | 114k |
| verdict | 🟢 haiku | 171 | 0 | 0 | 12.45M | 1 % | 49 % | 66k |
| events | 🟢 haiku | 118 | 0 | 0 | 8.04M | 1 % | 50 % | 32k |
| integrator | 🔵 sonnet | 46 | 0 | 0 | 4.60M | 1 % | 59 % | 34k |
| adopt | 🟢 haiku | 41 | 0 | 0 | 2.68M | 0 % | 52 % | 63k |
| `plan.py` | 🟢 haiku | 33 | 0 | 7 | 2.20M | 0 % | 55 % | 64k |
| timings | 🟢 haiku | 31 | 0 | 0 | 2.06M | 0 % | 52 % | 64k |
| `DOC-PLAN.md` | 🟢 haiku | 16 | 0 | 0 | 1.99M | 0 % | 62 % | 71k |
| claim | 🟢 haiku | 26 | 0 | 0 | 1.74M | 0 % | 52 % | 63k |
| blocker | 🟢 haiku | 21 | 0 | 0 | 1.42M | 0 % | 46 % | 32k |
| `DOC-TICKET.md` | 🔵 sonnet | 1 | 0 | 0 | 319k | 0 % | 77 % | 319k |
| follow · READMEs · guard | 🟢 haiku | 3 · 1 · 1 | 0 | 0 · 1 · 0 | 242k · 70k · 68k | 0 % | 48 % · 51 % · 52 % | 76k · 70k · 68k |
| K09 | 🔵 sonnet | 1 | 0 | 0 | 0k | 0 % | ? | 0k |

- 🔴 **The implementers** failed 94 of 388 steps (24 %, P4 29 %). The **test-writers** made 133 fix steps (P4 83).
  [L-90](LESSONS.md#l-90) (tests handed off that break the convention rules) is still open (LV-P5-03).
- 🟡 **The planner** costs 2.48M a step (P4 1.67M); the plans grew to 11 to 34 tasks (T5.28 34, T5.06 and T5.11 29).
- 🟡 **Fixed commands:** the six haiku kinds that only run a command (outline, runner, integrate, events, timings, adopt)
  made 1,206 of the 2,837 steps (43 %) and spent 81.76M (23.67M + 21.97M + 23.34M + 8.04M + 2.06M + 2.68M), 9.2 % of
  888.89M (P4 641 steps, 42.31M, 10 %). The outline made 345 steps (P4 189); #516 cut its parts by size rather than by
  task count on 2026-12-24 ([L-173](LESSONS.md#l-173)) (LV-P5-12).
- 🟡 Three "kinds" are not agent kinds: `DOC-TICKET.md` and `DOC-PLAN.md` (file names a step's label starts with: the
  `DOC-PLAN.md scribe (fix)` rows of [T5.29](T5.29/PROGRESS.md)) and K09 (a task ID, 0k tokens) (LV-P5-06).

**By ticket:** T5.31 82.87M (14 runs), T5.28 50.36M, T5.30 50.21M, T5.24 39.23M, T5.27 39.02M, T5.06 36.91M, T5.07
36.34M, T5.12 35.88M, T5.11 34.72M, T5.29 33.37M, T5.09 30.65M, T5.13 28.57M, T5.15 27.73M, T5.26 27.21M, T5.23 25.79M,
T5.16 25.09M, T5.18 23.23M, T5.17 21.28M, T5.25 21.33M, T5.10 20.93M, T5.03 20.43M, T5.14 20.39M, T5.19 20.32M, T5.08
20.00M, T5.05 18.78M, T5.20 18.48M, T5.02 18.22M, T5.22 17.67M, T5.21 15.81M, T5.04 15.63M, T5.01 12.44M. 🟡 T5.31
holds 9 % of the phase (82.87M of 888.89M).

**The fixed cost of a step:** every session loads `CLAUDE.md` (4,323 bytes), `AGENT.md` (46,400 bytes) and
`.claude/rules/tickets.md` (12,269 bytes): 62,992 bytes in all (P4 62,996), 74 % of it `AGENT.md`; #509 keeps
`AGENT.md` within the always-loaded budget since 2026-12-24. A step's first call costs 29k tokens at the smallest, 33k
at the median of the tickets' medians and 166k at the largest, over 31 tickets (P4: 29k, 31k, 171k over 17)
(LV-P5-19).

**The coordinator:** **not known**. `docs/tickets/HARNESS-WORK-P5.md` does not exist; the collector asks for
`python3 .claude/scripts/reports/progress.py coordinator --phase P5 --write` on the machine that holds the transcripts.
This report's brief allowed writing only this report, so it was not run (LV-P5-07).

## 🔁 Rework

| Measure | P5 | P4 | Verdict |
| --- | --- | --- | --- |
| ❌ Verify rounds failed / all | 72 / 147 | 28 / 67 | 🟡 49 % failed (P4 42 %). T5.03 9/11, T5.09 7/9, T5.28 6/10; none for T5.01, T5.10, T5.26. All converged |
| ❌ Check stops · environment stops | 18 · 8 | 9 · 0 | 🔴 the 8 environment stops all say "checks.py did not end within the Bash timeout": T5.15, T5.23 and T5.25 twice each between 12:48 and 13:31 on 2026-12-23, after #481 had raised the check cap at 10:53, and T5.18 at 19:23 (LV-P5-01) |
| 🔁 Blocked rounds (files sent back, TKT-19) | 48 (70 files) | 24 (30) | 🔴 T5.31 8 (12), T5.07 and T5.24 5 (6 and 7) |
| ❌ Wave stops | 17 | 6 | 🔴 T5.31 6, T5.30 2, one each for 9 others |
| 🔁 Retries | 89 | 29 | 🔴 T5.31 15, T5.30 7, T5.06, T5.07, T5.21 and T5.24 6 each |
| ❌ Failed steps | 122 of 2,837 | 51 of 1,443 | 🟡 implementer 94, test-writer 16, doc-writer 12 |
| 🔁 Fix steps | 243 | 157 | 🟡 test-writer 133, implementer 52, doc-writer 37, planner 7, `plan.py` 7, ticket-writer 6, READMEs 1 |
| Review rounds full / confirm | 32 / 31 | 17 / 21 | 🟢 one full review per ticket, two for T5.26, which was planned twice |
| Blocking findings | 53 | 43 | 🟢 1.7 per ticket (53 over 31, P4 2.5). T5.28 6, T5.16 5 |
| ❌ Review stops | 2 | 1 | 🟡 T5.13 and T5.26 |
| 🔁 Plan changes | 20 | 10 | 🔴 T5.31 8, T5.16 and T5.28 2 each, one each for 8 others |
| 🔜 Follow-ups (harness) | 205 (0) | 125 (0) | 🟢 none holds a merge (TKT-12) |
| Assumptions | 84 | 63 | 🟡 T5.25 9, T5.28 8, T5.03 and T5.16 7 each |
| Evidence files | 382 | 219 | 🟢 |
| ❌ Pull requests with a failing check run | 7 of 31 (#292, #306, #359, #378, #447, #463, #476) | 2 of 16 | 🟡 #292 and #447 cancelled runs only; #359 (T5.07) open 13h39m00s with 17 cancelled and 1 failing; #463 (T5.09) 6 commits, 4 failing (Binary, Homebrew, Freeze, Keyring legs) |

**What the events say:**

- **Check stops, by what they named** (the 18 `Stopped: checks failing` events): 5 named the folder `tests` rather
  than a file (T5.02, T5.04, T5.11, T5.12, T5.28, the last at 16:38 on 2026-12-22); #487 sent such failures to the
  failing test's file at 14:15 on 2026-12-23 ([L-165](LESSONS.md#l-165)) and no stop named the folder after it. 2 named
  captured DEBUG lines, both T5.09's, at 16:19 and 17:35 on 2026-12-22 ("Open: pytest
  src/hscaffold/conf/templates/ticket/review/full.md: DEBUG hscaffold.core.file.text...", [L-95](LESSONS.md#l-95),
  LV-P5-05). The other 11 named a file.
- **A ticket whose subject moved under it ([L-81](LESSONS.md#l-81)).** T5.31 restyles every page from the icon list:
  its 8 plan changes from 13:12 on 2026-12-22 to 11:34 on 2026-12-23 add headings found with no icon, pin interfaces,
  and at last a task K24 that "restyles the pages of the 20 tickets merged during the run (review 1, finding 1)"
  (LV-P5-04).
- **A plan written before its prerequisite merged ([L-89](LESSONS.md#l-89)).** T5.27 depends on T5.26 in the ticket
  graph; its plan was written from 14:15:25 to 14:27:26 on 2026-12-25 and T5.26 merged at 14:37 (#534). Its run 2
  stopped in wave 4 at 09:17 on 2026-12-28 and its plan changed at 09:18 (K16 also owns
  `tests/layout/documentation/test_site.py`) (LV-P5-04).
- **A worker that relaxed a scanner ([L-94](LESSONS.md#l-94)).** In T5.14, at 19:37 on 2026-12-12, "K07 relaxed
  `tests/convention/scanner/name/unit_name.py` instead of renaming": the coordinator restored the scanner and renamed
  the constant (LV-P5-03).
- **Files no task owned:** 17 of the 31 tickets wrote "No task owned" or "Fixer added" events; T5.31 gave four test
  files to K03 at 13:28 on 2026-12-22 and refused the hand-off as out of scope at 13:41.

## 🧱 Harness gaps met during the phase

**Merges during the phase's window** (the collector's table): 106 merges, 101 harness and 5 fixes (#348, #360, #399,
#432, #526), 1,235 files and 34,332 lines in all (sums of the table); none came after the phase, before this report.
The collector lists **no ticket waiting** for any of them. The largest: #442 (71 files, 2,576 lines, README graphs drawn
only when a milestone ends, [L-144](LESSONS.md#l-144)), #343 (78 files, 1,623 lines, the saved times), #323 (28 files,
1,028 lines). The longest from first commit to merge: #360 (Windows CI, 13h03m00s), then #540, #539, #538, #537 and
#536 (3h38m00s to 2h15m00s, merged one after the other on the evening of 2026-12-25). Six merges are efficiency reports
or graphs of other phases (#419, #498, #503, #528, #530, #532).

**Lessons of `docs/tickets/LESSONS.md` dated in the phase's window** (`lessons.py list` and the page's summary,
2026-12-11 to 2026-12-28):

| Lesson | Problem | Status | Lever or merges |
| --- | --- | --- | --- |
| [L-94](LESSONS.md#l-94) | A run hands a convention scanner to a worker | 🔴 Open | LV-P5-03 |
| [L-95](LESSONS.md#l-95) | The verdict sends a pytest failure to files named in captured DEBUG lines | 🔴 Open | LV-P5-05 |
| [L-97](LESSONS.md#l-97) | The saved times of a ticket leave out its commit and its publication | 🔴 Open | LV-P5-14 |
| [L-100](LESSONS.md#l-100) | A test that takes a real adapter as its example of one not built yet breaks when it is built | 🔴 Open | LV-P5-11 |
| [L-104](LESSONS.md#l-104) | A pull request merged by hand leaves the other open pull requests behind develop | 🟡 Worked around | LV-P5-15 |
| L-96, L-109, L-110, L-138, L-143, L-147, L-155 | Times, the progress report and the efficiency report | 🟢 Closed | #343, #371, #373, #429, #438, #449, #466 |
| L-98, L-99, L-107, L-108, L-113, L-118, L-119, L-124, L-133, L-134, L-135, L-170, L-175, L-178, L-185, L-186, L-187, L-195 | Blocked files, fixers, blocker claims and `adopt` (TKT-19) | 🟢 Closed | #356, #364, #366, #377, #387, #388, #397, #420, #423, #426, #511, #518, #525, #538, #543 |
| L-102, L-116, L-122, L-127, L-132, L-149, L-150, L-151, L-168, L-173, L-177 | The run gate's stale paths and the plan check | 🟢 Closed | #361, #385, #394, #405, #418, #451, #452, #453, #504, #516, #522 |
| L-103, L-105, L-106, L-111, L-114, L-117, L-121, L-123, L-126, L-128, L-139, L-141, L-142, L-145, L-146, L-159, L-160, L-164, L-172, L-179 | Refresh, finish, publication and following develop | 🟢 Closed | #362, #363, #370, #375, #382, #386, #393, #396, #401, #406, #430, #434, #435, #445, #446, #472, #480, #515, #535 |
| L-101, L-112, L-148, L-152, L-156, L-157, L-158, L-162, L-163, L-165, L-169, L-171, L-174, L-176, L-180, L-188 | Checks, hooks and the verdict | 🟢 Closed | #357, #376, #450, #455, #467, #469, #470, #481, #487, #508, #509, #513, #517, #520, #535, #539 |
| L-115, L-129, L-161, L-166, L-167, L-182, L-183, L-184, L-191, L-194 | Starting, re-running and stopping runs, the throttle | 🟢 Closed | #384, #408, #477, #488, #489, #537, #540, #542 |
| L-120, L-130, L-144, L-189, L-190 | README graphs | 🟢 Closed | #392, #409, #442, #539 |
| L-125, L-131, L-136, L-137, L-140, L-153, L-154, L-181, L-192, L-193 | Telemetry, screen pages, automerge, the keyring, the plan view, macOS packaging, a racy test, the scratchpad, Git's locale | 🟢 Closed | #399, #412, #427, #432, #462, #461, #536, #540, #541 |

Of the 102 lessons of the window, 97 are closed with a test, 1 worked around and 4 open (P4: 38, of them 33 closed).
Still 🔴 open or 🟡 worked around from earlier windows, and ranked below: [L-48](LESSONS.md#l-48),
[L-49](LESSONS.md#l-49), [L-50](LESSONS.md#l-50), [L-51](LESSONS.md#l-51), [L-54](LESSONS.md#l-54),
[L-57](LESSONS.md#l-57), [L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79), [L-80](LESSONS.md#l-80),
[L-81](LESSONS.md#l-81), [L-82](LESSONS.md#l-82), [L-83](LESSONS.md#l-83), [L-84](LESSONS.md#l-84),
[L-85](LESSONS.md#l-85), [L-86](LESSONS.md#l-86), [L-87](LESSONS.md#l-87), [L-88](LESSONS.md#l-88),
[L-89](LESSONS.md#l-89), [L-90](LESSONS.md#l-90) and [L-91](LESSONS.md#l-91).

Gaps met in P5 with no lesson (open points): the four runs that stood still on the night of 2026-12-23 and their step
rows written twice; T5.31's merge read as #339 (below); the days between an approved plan and its first build run.

**What each P4 lever changed:**

| P4 lever | Done by | Measured in P5 | Verdict |
| --- | --- | --- | --- |
| LV-P4-01 a Verify round that costs what the ticket changed | not done; the caps were raised instead (#469, #481, #508) | Verify 48h21m03s (P4 13h22m16s); suite 59.46s to 1001.75s; 8 environment stops on the Bash timeout. A push run whose tree had not changed reused its verdict in 10 tickets (`reused-verdict.txt`) | 🔴 worse, carried as LV-P5-01 |
| LV-P4-02 plan once prerequisites are merged, interfaces in the brief | in part: #537 (only a material plan change runs a task again, L-183, L-184) | plan changes 20 (P4 10); T5.27 planned before T5.26 merged | 🔴 carried as LV-P5-04 |
| LV-P4-03 convention checks before a test-writer's hand-off, `check_plan.py` on entity names | in part: #450, #455 (the stop hook judges a worker's own files), #451, #453 (plan paths and folder names) | test-writer fixes 133 (P4 83); blocked rounds 48; wave stops 17 | 🔴 carried as LV-P5-03 |
| LV-P4-04 the verdict reads a failure's own file | in part: #487 (L-165), #520 (L-176) | no folder-named stop after #487; 2 DEBUG stops in T5.09 | 🟡 carried as LV-P5-05 |
| LV-P4-05 tests that use a real adapter as one not built | not done | no P5 event cites L-100 | 🟢 carried as LV-P5-11 |
| LV-P4-06 write `HARNESS-WORK-P<n>.md` first | not done | `HARNESS-WORK-P5.md` missing | 🟡 carried as LV-P5-07 |
| LV-P4-07 a run that ends silently writes why | in part: #477 (L-161), #540 (L-191), #542 (L-194) | four runs stood still about 8h20m on 2026-12-23, 40h45m54s | 🔴 carried as LV-P5-02 |
| LV-P4-08 a safe `adopt` | in part: #426, #511, #525, #538, #543 | L-85 and L-88 still open; no P5 event names them | 🟡 carried as LV-P5-10 |
| LV-P4-09 record the person's code review | not done | not known for 31 of 31 | 🟡 carried as LV-P5-08 |
| LV-P4-10 environment verdict, follow develop | in part: #480 (a ticket never starts without its merged prerequisites), #472, #535 | 8 environment stops, all timeouts; T5.31's 8 plan changes | 🟡 split into LV-P5-01, LV-P5-04, LV-P5-28 |
| LV-P4-11 fixed commands, outline slices | in part: #516 (L-173), #522 (L-177) | 1,206 steps, 81.76M; outline 345 steps | 🟡 carried as LV-P5-12 |
| LV-P4-12 `plan.py` writes `PLAN.md` | not done | scribe 47 steps, 54m01s, 14.09M; Write 1h42m33s (P4 2h38m03s) | 🟢 carried as LV-P5-13 |
| LV-P4-13 commit and publication in the saved times | not done | L-97 still open | 🟡 carried as LV-P5-14 |
| LV-P4-14 collector fixes | in part: #449 (L-147), #438 (L-143), #466 (L-155) | K09, `DOC-PLAN.md`, `DOC-TICKET.md` as kinds; duplicate rows counted; T5.31 read as #339 | 🟡 carried as LV-P5-06 |
| LV-P4-15 update open pull requests after a hand merge | not done | 3 pull requests left to a person (#306, #355, #463) | 🟡 carried as LV-P5-15 |
| LV-P4-16, LV-P4-17 `approve` names what it skips, `tmp_path` paths | not done; #452 closed a kin lesson (L-151) | no P5 event cites L-83, L-84 or L-86 | 🟢 carried as LV-P5-16, LV-P5-17 |
| LV-P4-18 calibrate the estimates | not done | 8.4 times the estimate (P4 5.5) | 🟢 carried as LV-P5-18 |
| LV-P4-19 the instruction files | in part: #509 (AGENT.md budget) | 62,992 bytes; first call 29k to 166k | 🟢 carried as LV-P5-19 |
| LV-P4-20 to LV-P4-27 (L-80, L-54, L-49, L-48, L-50, L-51, L-57, L-87) | in part: #540 (L-192, workers out of the session's folder), #442 (graphs per milestone) | T5.22 started with `--force` because "the main checkout lags develop" (17:58 on 2026-12-18, L-49); coordinator tracking in T5.28 at 11:01 on 2026-12-18 (L-80) | carried as LV-P5-20 to LV-P5-27 |
| LV-P4-28 #323, mergeable files in their own worktree | done | most ticket-run workflows at once 5 (P4 6); T5.16's first run came two minutes after it | 🟢 no lever |
| LV-P4-29 #409, integration without graphs | done | integrate 1m27s a step (P4 2m38s) | 🟢 no lever |

## 👤 The person's load

| Measure | Value | Verdict |
| --- | --- | --- |
| Plan approvals | 28 `Plan approved` events in 16 distinct minutes, most of them group approvals (6 plans at 21:09 on 2026-12-11) | 🟢 |
| Plan waits | 57h21m00s over 27 tickets | 🟡 T5.06 19h38m00s (plan 16:07 on 2026-12-15, approved 11:45 on 2026-12-16), T5.26 12h28m00s, T5.22 12h22m00s; the others 2m00s to 2h00m00s. Not known for T5.18, T5.20, T5.21 and T5.23 |
| Approved plans waiting for their first run | T5.28 about 74h38m, T5.27 about 65h04m, T5.30 about 42h00m | 🔴 no event says why (open point, LV-P5-09) |
| Code-review waits | 43h14m00s over 31 tickets | 🟡 T5.28 13h05m00s, T5.29 8h52m00s, T5.10 8h49m00s (both in the stalled night of 2026-12-23); the others 4m00s to 1h58m00s |
| Code review time (the person's) | **not known** | 🟡 no `Code review started` or `ended` event for any ticket (LV-P5-08) |
| Person actions (collector) | 32 | 🟡 T5.14 8 (the folder layout of `LAYOUT-PROPOSAL.md`, 1,837 files moved by script, a rename across 24 files), T5.06 and T5.28 5 each, T5.22 and T5.26 3 each |
| Plan changes approved during runs | 20 | 🔴 T5.31 8 |
| Runs started with `--force` | 2, both T5.22 (17:58 and 19:41 on 2026-12-18) | 🟡 "the main checkout lags develop, so the stale-path check still refuses sample paths that #385 accepts" ([L-49](LESSONS.md#l-49)) |
| Hand fixes by the coordinator | T5.09 at 17:40 on 2026-12-22, T5.14 at 19:52 and 20:16 on 2026-12-12, T5.28 at 11:01 on 2026-12-18 | 🟡 [L-80](LESSONS.md#l-80) |
| Environment stops to restart | 8 | 🔴 all on 2026-12-23 (LV-P5-01) |
| Pull requests left to a person (`needs-person`) | 3 of 31 (#306, #355, #463) | 🟡 open 48m00s, 11m00s and 3h54m00s |
| Waits for the ticket or the harness | 0 / 0 | 🟢 |

## 🎛️ Levers to improve the harness

Ranked by priority, then by the size of their evidence. Every lesson still 🔴 open or 🟡 worked around has its lever,
by ID. LV-P5-29 is already closed by a merge of the window and stays so the next report can measure it.

| ID | Lever | Evidence (numbers and files) | Expected gain | Cost | Rule or file to change | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| LV-P5-01 | Make a Verify round cost what the ticket changed: the full suite once, then only the tests of the touched packages in the fix rounds, more `pytest -n` workers, and a time cap from the measured suite (LV-P4-01) | Verify 48h21m03s, 32.7 % of the agent time (P4 13h22m16s). Suite in `tests-evidences/pytest.txt` at `-n 2`: 59.46s, 6,923 tests (T5.01) to 1001.75s, 43,654 tests (T5.27). 8 environment stops on "checks.py did not end within the Bash timeout" on 2026-12-23, after #481. Verify rounds 147, 72 failed | ⏱️ part of 48h21m03s, at least the 8 restarts · 🪙 small (verifier 15.60M) · 👤 8 restarts | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js) Verify, [`verifier.md`](../../.claude/agents/verifier.md), TKT-6 | 🔴 |
| LV-P5-02 | Catch a step that stands still: the progress report flags a step with no transcript activity for a set time, the run writes a stop event, and a hand pause counts as between runs, not as agent time (LV-P4-07) | Four runs (T5.24 run 2, T5.29 run 2, T5.10 run 4, T5.31 run 10) whose last step stood still from about 01:00 to 09:23 on 2026-12-23: 40h45m54s, 27.6 % of 147h45m40s; three of the four steps at 0k output. No event; L-161 names paused workflows that day | ⏱️ up to 40h45m54s of run time per such night · 📊 true agent time | M | [`progress.py`](../../.claude/scripts/reports/progress.py) `watch`, [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-9, TKT-10 | 🔴 |
| LV-P5-03 | Run the convention rules and strict mypy on a test-writer's files before its hand-off, refuse a scanner of `tests/convention/` in a worker's files, and have `check_plan.py` judge one-class-per-entity and entity-folder names with a tested "-es" plural ([L-90](LESSONS.md#l-90), [L-94](LESSONS.md#l-94), [L-91](LESSONS.md#l-91) 🔴; [L-84](LESSONS.md#l-84) 🟡; LV-P4-03) | Test-writer 133 fix steps (P4 83); implementer ❌ 94 of 388; blocked rounds 48 (70 files), wave stops 17, retries 89. T5.14's K07 relaxed `unit_name.py` at 19:37 on 2026-12-12 | 🔁 part of 133 fixes and 48 blocked rounds · ⏱️ part of Waves 45h08m10s | S | [`check_touched.py`](../../.claude/hooks/check_touched.py), [`test-writer.md`](../../.claude/agents/test-writer.md), [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), TKT-13, TKT-3, TKT-33 | 🔴 |
| LV-P5-04 | Plan a ticket only once its prerequisites are merged, show the planner the interfaces they delivered, and let a long ticket follow develop when the tickets it reads merge under it ([L-89](LESSONS.md#l-89), [L-82](LESSONS.md#l-82), [L-81](LESSONS.md#l-81) 🔴; LV-P4-02) | Plan changes 20 (P4 10). T5.31: 8 plan changes, the last a task for "the pages of the 20 tickets merged during the run"; 14 runs, 82.87M. T5.27 planned at 14:15 on 2026-12-25, T5.26 merged at 14:37; plan change at 09:18 on 2026-12-28 | 🔁 up to 20 plan changes · 👤 as many approvals · 🪙 part of T5.31's 82.87M | M | [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md), [`planner.md`](../../.claude/agents/planner.md), [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-3, TKT-20, TKT-25 | 🔴 |
| LV-P5-05 | Let the verdict read a pytest failure's own file, never the captured DEBUG lines ([L-95](LESSONS.md#l-95), 🔴 open; LV-P4-04) | T5.09 stopped at 16:19 and 17:35 on 2026-12-22 on "DEBUG hscaffold.core.file.text..."; 7 of its 9 verify rounds failed. #487 closed the folder-named stops (5 before it, none after) | 🔁 2 check stops a phase · ⏱️ T5.09's runs 3 and 4 | S | `.claude/scripts/bootstrap_harness/checks/verdicts/`, TKT-19 | 🔴 |
| LV-P5-06 | Fix the collector: a step row written twice counts once, a ticket's merge is its own ticket commit (never an earlier harness pull request whose title starts with its ID), no file name or task ID as an agent kind (LV-P4-14) | 8 tickets hold a duplicated step row; the four stalled rows add 33h24m58s twice to the kinds. T5.31 is read against #339 (merged 09:10 on 2026-12-17, before its plan of 2026-12-22); its own commit `7907f8edf` of 2026-12-23 merged by #484. K09, `DOC-PLAN.md`, `DOC-TICKET.md` as kinds | 📊 the next report's figures | S | [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), [`progress.py`](../../.claude/scripts/reports/progress.py) `timings`, TKT-10, TKT-30 | 🟡 |
| LV-P5-07 | Write `HARNESS-WORK-P<n>.md` before the analyst starts, in the main session, so a report written in its own worktree finds it (LV-P4-06) | `HARNESS-WORK-P5.md` missing: the coordinator's work is **not known** for the second phase running | 📊 the phase's whole cost becomes known | S | [`harness-efficiency`](../../.claude/skills/harness-efficiency/SKILL.md) step 1, [`issue-run`](../../.claude/skills/issue-run/SKILL.md), TKT-30 | 🟡 |
| LV-P5-08 | Record the person's code review: the run that writes `Awaiting code review` names the `progress-review` skill, the next run writes its end (LV-P4-09) | Code review time **not known** for 31 of 31; waits 43h14m00s | 👤 the person's load becomes measured | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`progress.py`](../../.claude/scripts/reports/progress.py), TKT-18, TKT-10 | 🟡 |
| LV-P5-09 | Write why an approved ticket does not start (the start rule's refusal, as an event), and have the collector measure approval to first run | T5.28 about 74h38m, T5.27 about 65h04m, T5.30 about 42h00m between approval and first build run, no event | ⏱️ **not known** until measured · 📊 | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py) `next`, `check`, [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-16 | 🟡 |
| LV-P5-10 | Finish a safe `adopt`: refuse a `blocked_by` that is not one path, drop a block another task already fixed ([L-85](LESSONS.md#l-85), [L-88](LESSONS.md#l-88), 🔴 open; LV-P4-08) | No P5 event names them; #426, #511, #525, #538, #543 closed six other adopt and claim lessons | 🔁 **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) `adopt`, TKT-19 | 🟡 |
| LV-P5-11 | Give the tests that use a real adapter as "one not built" to the ticket that builds it ([L-100](LESSONS.md#l-100), 🔴 open; LV-P4-05) | No P5 event cites it | 🔁 **not known** | S | [`planner.md`](../../.claude/agents/planner.md), [`test-writer.md`](../../.claude/agents/test-writer.md), TKT-3 | 🟢 |
| LV-P5-12 | Run more fixed commands in one runner step, and cut the haiku cache writes (LV-P4-11) | 1,206 of 2,837 steps, 81.76M, cache hit 46 % to 52 %; haiku cache write 72.40M (P4 37.00M); outline 345 steps | 🪙 up to 81.76M, **not known** how much · ⏱️ small | M | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`runner.md`](../../.claude/agents/runner.md), `.claude/harness.json`, TKT-7 | 🟡 |
| LV-P5-13 | Let `plan.py` write `PLAN.md` from the planner's graph (LV-P4-12) | scribe 47 steps, 54m01s, 14.09M; Write 1h42m33s | ⏱️ up to 1h42m33s · 🪙 up to 14.09M | M | [`scribe.md`](../../.claude/agents/scribe.md), [`ticket-plan.js`](../../.claude/workflows/ticket-plan.js), TKT-3 | 🟢 |
| LV-P5-14 | Count a ticket's commit and publication in its saved times ([L-97](LESSONS.md#l-97), 🔴 open; LV-P4-13) | Finish 19h05m02s may miss them | 📊 the next report's figures | S | [`progress.py`](../../.claude/scripts/reports/progress.py) `timings`, TKT-10 | 🟡 |
| LV-P5-15 | After a pull request is merged by hand, update the other open pull requests' branches ([L-104](LESSONS.md#l-104), 🟡 worked around; LV-P4-15) | 3 pull requests left to a person (#306, #355, #463); #359 open 13h39m00s, merged 31 minutes after #360 | ⏱️ part of 32h44m00s open to merge | S | `.github/workflows/automerge.yml`, TKT-25 | 🟡 |
| LV-P5-16 | `tickets.py approve` names every ticket it skips with its reason ([L-83](LESSONS.md#l-83), [L-84](LESSONS.md#l-84), 🟡; LV-P4-16) | Plan approval not recorded for T5.18, T5.20, T5.21 and T5.23 (plan wait not known) | 👤 **not known** | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-20 | 🟢 |
| LV-P5-17 | The stale-path gate leaves a `tmp_path` path unread ([L-86](LESSONS.md#l-86), 🟡; LV-P4-17) | Five kin lessons closed in the window (L-102, L-116, L-122, L-127, L-151); T5.22 forced past the gate twice | 🔁 **not known** | S | [`stale_plan_paths.py`](../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py), TKT-3 | 🟢 |
| LV-P5-18 | Calibrate the ticket graph's estimates from the measured phases (LV-P4-18) | 17h40m12s estimated against 147h45m40s (8.4 times) | ⏱️ better schedules | S | `phases/gantt/ticket-graph.json`, [`roadmap_gantt.py`](../../.claude/scripts/reports/roadmap_gantt.py) | 🟢 |
| LV-P5-19 | Measure what the instruction files cost the agents that write no code (LV-P4-19) | 62,992 bytes, `AGENT.md` 46,400; first call 29k to 166k | 🪙 **not known** | M | `CLAUDE.md`, `.claude/agents/*.md`, TKT-7 | 🟢 |
| LV-P5-20 | Track a coordinator's edit outside the plan by itself ([L-80](LESSONS.md#l-80), 🟡; LV-P4-20) | T5.28 at 11:01 on 2026-12-18: the coordinator tracked moved templates "which adopt had given to K31 without recording them"; hand fixes in T5.09 and T5.14 | 🔁 **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-5 | 🟡 |
| LV-P5-21 | Start CI on `develop` after an automerge merge ([L-54](LESSONS.md#l-54), 🔴 open; LV-P4-21) | No P5 event cites it | 🔁 **not known** | M | `.github/workflows/automerge.yml`, TKT-15 | 🟢 |
| LV-P5-22 | Bring `develop` into `feature/tickets` as soon as a harness merge lands ([L-49](LESSONS.md#l-49), 🟡; LV-P4-22) | T5.22 started twice with `--force` because the main checkout lagged develop (17:58 and 19:41 on 2026-12-18); 106 merges in the window | 🔁 2 forced starts · 👤 2 decisions | M | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-25 | 🟡 |
| LV-P5-23 | A scratch sub-folder of its own for each agent ([L-48](LESSONS.md#l-48), 🟡; LV-P4-23) | #540 closed L-192 (workers wrote into the coordinator's scratchpad) | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-27 | 🟢 |
| LV-P5-24 | Tell a resumed session that its older process still runs ([L-50](LESSONS.md#l-50), 🟡; LV-P4-24) | No P5 event cites it | 🔁 **not known** | M | `.claude/hooks/`, TKT-9 | 🟢 |
| LV-P5-25 | Launch runs by `scriptPath` after a workflow change ([L-51](LESSONS.md#l-51), 🟡; LV-P4-25) | 101 harness merges in the window; whether runs loaded the merged copies is **not known** | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-11 | 🟢 |
| LV-P5-26 | Draw graphs with develop's drawer ([L-57](LESSONS.md#l-57), 🟡; LV-P4-26) | #442 draws the README graphs only when a milestone ends (L-144) | 🔁 **not known** | M | [`readmes.py`](../../.claude/scripts/docs/readmes.py), TKT-29 | 🟢 |
| LV-P5-27 | Run the generated projects on the latest pnpm in CI ([L-87](LESSONS.md#l-87), 🟡; LV-P4-27) | No P5 event cites it | 🔁 **not known** | S | `.github/workflows/ci.yml`, TKT-6 | 🟢 |
| LV-P5-28 | Give Verify an environment verdict for a missing tool, and a variable for "CI's tools are here" ([L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79), 🔴 open; LV-P4-10) | The 8 environment stops of P5 are all the Bash timeout, none a missing tool | 🔁 **not known** | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), TKT-6 | 🟢 |
| LV-P5-29 | Closed by #487 ([L-165](LESSONS.md#l-165)): a failed test the ticket did not change goes to its own file, not the folder `tests` | 5 check stops named the folder `tests` before 14:15 on 2026-12-23, none after | 🔁 to measure in the next report | S | TKT-19 | 🟢 |

**LV-P5-01 comes first** because Verify grew with the code, not with the tickets, for the second phase running: the
suite went from 59.46s to 1001.75s within P5, and raising the caps (#469, #481) did not stop the 8 environment stops of
2026-12-23. The next report should show no environment stop on the Bash timeout and Verify under a quarter of the agent
time.

**LV-P5-02** hides more than a quarter of the phase's agent time: four runs that stood still for a night look like four
slow tickets, and nothing told the coordinator. The next report should show no step longer than an hour without an
event, and a stopped run's time out of the agent time.

**LV-P5-03** carries a lever for the third report running, and its rework grew again: test-writer fixes from 83 to 133,
blocked rounds from 24 to 48. The next report should show fewer test-writer fix steps per ticket than P5's 4.3 (133
over 31).

**LV-P5-04** doubled its plan changes (10 to 20), most in T5.31, whose subject was every page other tickets were
merging. The next report should show no plan written before its prerequisites merged, and no ticket with more than two
plan changes.

**LV-P5-05** is small and still stops runs: two stops in T5.09 on captured DEBUG lines. The next report should show
none.

## 📎 Data sources

- **Command:** `python3 .claude/scripts/reports/efficiency.py collect --phase P5`, on 2026-12-28 with `origin/develop`
  at `7d106f7f9` (#544); GitHub **known**.
- **Coordinator:** not recorded (`docs/tickets/HARNESS-WORK-P5.md` does not exist).
- **Lessons:** `python3 .claude/scripts/reports/lessons.py list` and the summary of `docs/tickets/LESSONS.md` (L-94 to
  L-195 dated in the window, read only; L-161 read in full).
- **Files read for causes:** `docs/tickets/T5.01/` to `docs/tickets/T5.31/` (`PROGRESS.md`: events, run headings, step
  rows; `tests-evidences/pytest.txt` of T5.01, T5.06, T5.11, T5.24 and T5.27; `reused-verdict.txt`);
  [`HARNESS-EFFICIENCY-P4.md`](HARNESS-EFFICIENCY-P4.md); the ticket graph (`deps` of T5.27);
  `git log origin/develop` for T5.31's commits and #339, #484.
- **Figures computed here,** each naming its terms: the ratios of busy to wall time, of time between runs to agent
  time, of the critical path to busy time, of each phase to the agent time; agent time and tokens per ticket, and the
  agent time without the four stalled runs; the stalled runs' sum; the verifier's time without its duplicated rows and
  per row; integrate per step; the phases' sum; the estimates' sum and ratio; the fixed-command kinds' steps and tokens;
  the planner's and reviewer's tokens per step; the merges' files and lines; the waits from approval to first run (from
  the events and run headings, to the minute); the check stops by what they named.
- **Limits:** times are local (UTC+1). Token figures are rounded (k, M) by the collector. The sums of overall ticket
  time and of time between runs add tickets that overlap; the kinds' times add steps that run side by side and count a
  duplicated row twice. T5.31's overall time, its time between runs and its CI row are #339's, not its own merge's.
  Money is **not known** (no price list). Every timing of P5 was written after 2026-11-28, so the earlier double
  counting of tokens does not apply, and P4's figures compare. The saved times leave out each ticket's commit and
  publication ([L-97](LESSONS.md#l-97)).

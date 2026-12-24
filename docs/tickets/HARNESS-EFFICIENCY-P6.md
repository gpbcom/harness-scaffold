<div align="center">

# 🎛️ Harness efficiency: P6 Board, GitFlow and release

**How well the ticket harness delivered phase P6, where its time and tokens went, and the levers that would make
the next phase cheaper and faster.**

![Phase](https://img.shields.io/badge/phase-P6-475569) ![Tickets](https://img.shields.io/badge/tickets-16%2F16%20merged-15803d) ![Tokens](https://img.shields.io/badge/tokens-447.87M-6d28d9) ![Rule](https://img.shields.io/badge/rule-TKT--30-1d4ed8)

</div>

> [!NOTE]
> 🟡 All 16 tickets of P6 are merged, at 27.99M tokens a ticket (447.87M over 16, P7 41.69M), 4.3 runs a ticket (P7
> 5.6) and a time between runs of 3.7 times the agent time (P7 5.9): no ticket grew as T7.05 did, the largest (T6.13)
> holding 11 % of the phase. But Verify is still a third of the agent time (18h17m20s of 56h57m26s), every ticket
> verified the whole suite again after its push approval (19 runs, 5h17m47s), eight waves stopped (P7 6), all on blocked
> files and six of them, with one Verify stop, on a file the task did not own and a plan change, three runs stopped on the environment, two
> of them again on "checks.py did not end within the Bash timeout", and 4 of 16 pull requests had a failing check run
> (P7 1 of 11). Of the 83 lessons dated in the window, 80 are closed, 2 still 🔴 open and 1 🟡 worked around.
> Written on 2026-12-24 by the `harness-efficiency` skill from
> `python3 .claude/scripts/reports/efficiency.py collect --phase P6` (TKT-30). Every number below comes from that
> output; what it could not know is written as **not known** (TKT-8). The last report written before this one is
> [P7's](HARNESS-EFFICIENCY-P7.md), merged at 22:19 on 2026-12-24 (#528), 24 minutes before P6's last merge; its window
> began one second before P6's: P6 is compared with it, lever by lever.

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

P6 has 16 tickets: the board created from the roadmap (T6.01), its cards moved as tickets progress (T6.02), the board
in the terminal (T6.03), a branch published with its automerge pull request (T6.04), the branch verdicts and prune
(T6.05), the release with its changelog and notes (T6.06), the customer issue forms and the approval label (T6.07), the
people and their approval roles (T6.08), the claim of a ticket (T6.09), the start rule across every person's tickets
(T6.10), the approvals by the people named for them (T6.11), everyone's work in progress (T6.12), every harness command
a skill of each AI coding tool (T6.13), the tickets a card move frees (T6.14), the efficiency report of an epic (T6.15)
and the open pull requests rebased after a merge (T6.16). The harness ran all 16. Its window overlapped the tickets of
other phases run by the same harness (the first-parent subjects of `origin/develop` in the window name 77 tickets, 15 of
P6, as #457 was merged under GitHub's default subject); the figures below are P6's only, but for the coordinator's.

| Measure | P6 | P7 | Verdict |
| --- | --- | --- | --- |
| Tickets in the graph · merged | 16 · 16 | 11 · 11 | 🟢 the phase is done |
| First ticket started | 2026-12-17 20:23:47 | 2026-12-17 20:23:46 | 🟢 |
| Last ticket merged | 2026-12-24 22:43:56 | 2026-12-24 22:01:38 | 🟢 T6.13, #529 |
| ⏱️ Wall time (first start to last merge) | 170h20m09s | 169h37m52s | 🟡 for 16 tickets with a chain of 4 (the critical path below) |
| Most tickets in flight at once (start to merge) | 3 | 5 | 🟡 |
| Most workflow runs at once (plan or run) | 3 | 5 | 🟡 |
| Most ticket-run workflows at once | 3 | 4 | 🟢 |
| ⏱️ Wall time with at least one run working | 42h17m24s | 37h34m41s | 🔴 25 % of the wall time (42h17m24s of 170h20m09s), P7 22 % |
| ⏱️ Sum of overall ticket times | 267h38m49s | 366h47m55s | 🟡 summed over tickets that overlap; T6.08 alone 114h43m25s |
| 🤖 Sum of agent time (runs) | 56h57m26s | 53h05m51s | 🟡 3h33m35s per ticket (56h57m26s over 16), P7 4h49m37s |
| ⏸️ Sum of time between runs (approvals, reviews, fixes) | 210h41m14s | 313h41m58s | 🟡 3.7 times the agent time (210h41m14s against 56h57m26s), P7 5.9. T6.08 holds 111h02m21s of it |
| 🔁 Workflow runs | 69 (16 ticket-plan, 53 ticket-run) | 62 (12, 50) | 🟢 one plan run per ticket |
| 🔁 Runs per ticket | 4.3 | 5.6 | 🟡 T6.06 8 runs, T6.03 and T6.13 7 each |
| 🪙 Tokens | 447.87M | 458.54M | 🟡 27.99M per ticket (447.87M over 16), P7 41.69M (31.86M without T7.05) |
| Critical path by agent time | T6.01 → T6.02 → T6.03 → T6.13 = 15h21m06s | 19h47m11s | 🟢 36 % of the busy wall time (15h21m06s of 42h17m24s), P7 53 % |

```mermaid
pie showData title 🪙 Tokens by model, P6 (millions)
    "🔵 sonnet (workers)" : 234.95
    "🟣 opus (planner, reviewer)" : 108.58
    "🟢 haiku (documents, fixed commands)" : 104.36
```

## ⏱️ Where the time went

**By workflow phase** (sum over runs, from the collector):

| Workflow · phase | ⏱️ Time | P7 | Verdict |
| --- | --- | --- | --- |
| ticket-run · Waves | 24h43m36s | 20h46m18s | 🟡 43 % of the agent time (24h43m36s of 56h57m26s); T6.09 run 2 2h29m56s, T6.13 run 4 2h13m41s and T6.07 run 2 2h06m10s the longest (each `PROGRESS.md`) |
| ticket-run · Verify | 18h17m20s | 16h33m52s | 🔴 32 % of the agent time, P7 31 %: one verifier step takes 17m10s on average (21h45m23s over 76 steps), P7 20m26s (LV-P6-01) |
| ticket-run · Review | 6h35m19s | 6h38m10s | 🟡 17 full and 15 confirming rounds; reviewer steps 1h03m36s in all |
| ticket-plan · Plan | 3h07m02s | 2h41m54s | 🟢 5 % of the agent time |
| ticket-run · Gate | 1h23m21s | 1h46m34s | 🟢 one run ended at its gate (T6.03 run 4, 4m21s); T6.05's gates took 8m05s to 8m44s in runs 3 to 5 |
| ticket-run · Finish | 57m22s | 3h07m32s | 🟢 T6.15 run 2 11m00s the longest |
| ticket-plan · Ticket | 52m33s | 38m28s | 🟢 |
| ticket-plan · Write | 36m16s | 19m03s | 🟢 2m16s per ticket (36m16s over 16), P7 1m44s |
| ticket-plan · Check | 21m40s | 31m43s | 🟢 |

The run workflows add up to 51h56m58s (Waves + Verify + Review + Gate + Finish) and the plan workflows to 4h57m31s
(Plan + Ticket + Write + Check). The nine phases sum to 56h54m29s, 2m57s under the collector's agent time; why is
**not known**.

```mermaid
pie showData title ⏱️ Agent time by workflow phase, P6 (seconds)
    "ticket-run · Waves" : 89016
    "ticket-run · Verify" : 65840
    "ticket-run · Review" : 23719
    "ticket-plan · Plan" : 11222
    "ticket-run · Gate" : 5001
    "ticket-run · Finish" : 3442
    "ticket-plan · Ticket" : 3153
    "ticket-plan · Write" : 2176
    "ticket-plan · Check" : 1300
```

**By agent kind** (the collector's agent-kind table): 🔵 implementer 22h53m06s, 🟢 verifier 21h45m23s, 🔵 test-writer
15h12m16s, 🟣 planner 3h51m58s, 🟢 integrate 1h42m50s, 🟢 runner 1h36m34s, 🟢 doc-writer 1h30m19s, 🟣 reviewer
1h03m36s, 🟢 outline 49m22s, 🔵 explainer 35m17s, 🔵 ticket-writer 24m50s, 🟢 verdict 21m53s, 🟢 claim 20m44s, 🟢 scribe
18m27s, 🟢 events 7m51s, 🟢 `plan.py` 7m03s, 🔵 integrator 3m46s, 🟢 adopt 3m15s, 🟢 blocker 1m56s, 🟢 timings 1m13s,
🟢 follow 0m38s, 🟢 `DOC-PLAN.md` 0m23s.

- 🔴 **The verifier waits on the whole suite.** It is the second kind by time and spends 5.95M tokens (17k output). The
  whole suite in each ticket's `tests-evidences/pytest.txt` took 475.75s with 17,531 tests in
  [T6.05](T6.05/tests-evidences/pytest.txt) (merged 2026-12-18), 629.54s with 27,275 in
  [T6.06](T6.06/tests-evidences/pytest.txt) (2026-12-22), 789.90s with 31,320 in [T6.09](T6.09/tests-evidences/pytest.txt)
  (2026-12-23), 932.71s with 37,709 in [T6.03](T6.03/tests-evidences/pytest.txt), 992.47s with 38,941 in
  [T6.12](T6.12/tests-evidences/pytest.txt) and 940.79s with 42,851 in [T6.13](T6.13/tests-evidences/pytest.txt)
  (2026-12-24). P7 ended at 999.16s; L-163's fix (#481) said growth past 1200 s needs the suite split (LV-P6-01).
- 🔴 **Every push run re-verifies.** The 19 runs after a push approval spent 5h17m47s in Verify (T6.01 run 3 14m43s,
  T6.02 run 4 24m17s, T6.03 run 7 16m37s, T6.04 run 3 18m49s, T6.05 run 5 8m31s, T6.06 run 8 11m16s, T6.07 run 3
  14m12s, T6.08 run 3 14m49s, T6.09 runs 4 to 6 56m35s, T6.10 runs 3 and 4 31m00s, T6.11 run 4 13m49s, T6.12 run 3
  17m49s, T6.13 run 7 16m32s, T6.14 run 3 16m08s, T6.15 run 3 21m32s, T6.16 run 3 21m08s; each `PROGRESS.md`'s Verify
  rows), 29 % of Verify (P7 25 %). No P6 ticket has a `reused-verdict.txt` in its `tests-evidences/`.
- 🟢 **integrate: 186 steps, 1h42m50s**, 33s a step (P7 164 steps, 51s a step). 🟢 The sonnet integrator took 3m46s
  over 23 steps (P7 2h35m14s over 21).
- 🟡 **claim: 17 steps, 20m44s**, 1m13s a step (P7 12 steps, 3m47s); why it rose is **not known**.
- 🟡 **The implementer is the largest kind by time** (22h53m06s over 191 steps), and 48 of its steps failed (below).

**The tickets**, slowest first by agent time, against the ticket graph's estimate (every P6 ticket is size M,
estimated at 34m12s):

| Ticket | 🤖 Agent time | Ratio to estimate | ⏱️ Overall | ⏸️ Between runs | 🔁 Runs | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| [T6.06](T6.06/PROGRESS.md) Release with its changelog and notes | 6h42m47s | 11.8 | 48h19m59s | 41h37m12s | 8 | 🔴 3 wave stops ([L-134](LESSONS.md#l-134), [L-135](LESSONS.md#l-135)), 2 check stops on `test_language_name.py`, 3 hand-offs refused as a whole, 7 retries, 5 blocking findings; plan approved at 18:39 on 2026-12-19, first run at 10:05 on 2026-12-21, no event between |
| [T6.13](T6.13/PROGRESS.md) Every harness command a skill of each AI coding tool | 5h59m19s | 10.5 | 7h20m05s | 1h20m45s | 7 | 🔴 2 wave stops and a Verify stop on files no task owned (its own `PLAN.md`, `stand_in_tool.py`, `approval.py`), 20 adoptions, 2 full reviews, 13 follow-ups; no "Plan approved" event |
| [T6.09](T6.09/PROGRESS.md) Claim a ticket | 5h18m53s | 9.3 | 7h06m11s | 1h47m17s | 6 | 🔴 8 blocked rounds (16 files), a wave stop, 2 plan changes; its push runs stopped on the 900 s cap ([L-157](LESSONS.md#l-157)) then on pytest's shared folder ([L-158](LESSONS.md#l-158)); 3 push approvals |
| [T6.03](T6.03/PROGRESS.md) Board in the terminal | 4h21m28s | 7.6 | 17h21m52s | 13h00m23s | 7 | 🟡 a plan change asked by the person (10:05 on 2026-12-24), a gate-only run, a check stop on mypy; runs 2 and 3 end with no event |
| [T6.05](T6.05/PROGRESS.md) Branch verdicts and prune | 4h15m01s | 7.5 | 17h12m43s | 12h57m41s | 5 | 🟡 a wave stop ([L-107](LESSONS.md#l-107)) and 3 check rounds on a README that did not merge onto develop ([L-111](LESSONS.md#l-111)); plan wait 12h22m00s overnight |
| [T6.08](T6.08/PROGRESS.md) People and their approval roles | 3h41m03s | 6.5 | 114h43m25s | 111h02m21s | 3 | 🔴 98h31m from its plan approval (09:10 on 2026-12-18) to its first run (11:41 on 2026-12-22), no event between; 8 retries; [L-148](LESSONS.md#l-148) |
| [T6.07](T6.07/PROGRESS.md) Customer issue forms and the approval label | 3h36m31s | 6.3 | 4h06m00s | 29m28s | 3 | 🟡 4 blocked rounds (9 files), 2 of K14; its pull request failed the `rules` check |
| [T6.11](T6.11/PROGRESS.md) Approvals by the people named for them | 3h15m33s | 5.7 | 5h46m53s | 2h31m19s | 4 | 🟡 a wave stop and a plan change for K13 (`PlanApprovalGate.check` made async, kin of [L-162](LESSONS.md#l-162)) |
| [T6.10](T6.10/PROGRESS.md) Start rule across every person's tickets | 3h12m18s | 5.6 | 3h28m30s | 16m12s | 4 | 🟡 6 retries; its push run stopped on the Bash timeout (19:23 on 2026-12-23) |
| [T6.02](T6.02/PROGRESS.md) Cards moved as tickets progress | 2h58m01s | 5.2 | 8h43m18s | 5h45m16s | 4 | 🟡 run 2 stopped on the Bash timeout at 16:47 on 2026-12-23, the minute T7.09 stopped on it too; run 3's Verify 54m24s |
| [T6.04](T6.04/PROGRESS.md) Publish a branch with its automerge pull request | 2h38m03s | 4.6 | 2h44m44s | 6m41s | 3 | 🟢 |
| [T6.16](T6.16/PROGRESS.md) Open pull requests rebased after a merge | 2h24m38s | 4.2 | 2h31m07s | 6m29s | 3 | 🟢 run 2's Verify 1h05m06s |
| [T6.14](T6.14/PROGRESS.md) A card move updates the tickets that waited on it | 2h19m07s | 4.1 | 20h05m01s | 17h45m53s | 3 | 🟡 plan grown K08 to K16 before its first run; no "Plan approved" event; 16h56m from that change (19:58 on 2026-12-23) to its first run |
| [T6.15](T6.15/PROGRESS.md) The efficiency report of an epic | 2h15m43s | 4.0 | 2h45m23s | 29m40s | 3 | 🟢 |
| [T6.01](T6.01/PROGRESS.md) Board created from the roadmap | 2h02m18s | 3.6 | 2h34m49s | 32m31s | 3 | 🟢 |
| [T6.12](T6.12/PROGRESS.md) Everyone's work in progress | 1h56m43s | 3.4 | 2h48m49s | 52m06s | 3 | 🟢 10 assumptions |

- **Estimates against measures:** 16 × 34m12s = 9h07m12s estimated against 56h57m26s measured, 6.2 times more (P7
  8.5). The graph's estimates are still the copied ones (LV-P7-15 not done, LV-P6-15).
- **Critical path against wall time:** 15h21m06s of agent time against 42h17m24s with a run working and 170h20m09s of
  wall time. The phase's longest stretch was T6.08's, off the critical path: approved at 09:10 on 2026-12-18 with T6.05,
  its first run started at 11:41 on 2026-12-22; no event says why (LV-P6-09).

## 🪙 Where the tokens went

**By model**, with the TKT-7 tier (balanced: opus for the planner and the reviewer, sonnet for the coding agents, haiku
for documents and fixed commands):

| Model | Tier | Output | Cache write | Cache read | 🪙 Total | Share (P7) | Cache hit (P7) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔵 sonnet | workers | 3.64M | 30.67M | 200.60M | 234.95M | 52 % (59 %) | 87 % (87 %) | 🟡 implementer 108.79M over 191 steps, test-writer 93.70M over 214 |
| 🟣 opus | planner, reviewer | 1.99M | 7.24M | 99.33M | 108.58M | 24 % (19 %) | 93 % (94 %) | 🟡 planner 2.75M a step (60.42M over 22, P7 3.66M), reviewer 1.50M (48.15M over 32, P7 1.64M) |
| 🟢 haiku | documents, fixed commands | 1.67M | 32.70M | 69.97M | 104.36M | 23 % (23 %) | 68 % (70 %) | 🔴 writes more cache than sonnet (32.70M against 30.67M) |

Input tokens are 0k for every model (rounded). Cost in money is **not known**: the repository holds no price list.

**By agent kind** (steps · ❌ failed · 🔁 fixes · tokens · share · cache hit · smallest step):

| Kind | Model | Steps | ❌ | 🔁 | 🪙 Tokens | Share | Cache hit | Smallest step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| implementer | 🔵 sonnet | 191 | 48 | 27 | 108.79M | 24 % | 88 % | 153k |
| test-writer | 🔵 sonnet | 214 | 14 | 70 | 93.70M | 21 % | 87 % | 34k |
| planner | 🟣 opus | 22 | 0 | 5 | 60.42M | 13 % | 93 % | 96k |
| reviewer | 🟣 opus | 32 | 0 | 0 | 48.15M | 11 % | 93 % | 127k |
| doc-writer | 🟢 haiku | 54 | 2 | 19 | 45.81M | 10 % | 91 % | 151k |
| explainer | 🔵 sonnet | 24 | 0 | 0 | 16.85M | 4 % | 85 % | 72k |
| integrate | 🟢 haiku | 186 | 0 | 0 | 12.47M | 3 % | 50 % | 65k |
| ticket-writer | 🔵 sonnet | 22 | 0 | 6 | 12.28M | 3 % | 85 % | 117k |
| runner | 🟢 haiku | 153 | 0 | 0 | 10.74M | 2 % | 53 % | 64k |
| outline | 🟢 haiku | 140 | 0 | 0 | 9.68M | 2 % | 51 % | 66k |
| verifier | 🟢 haiku | 76 | 0 | 0 | 5.95M | 1 % | 17 % | 33k |
| verdict | 🟢 haiku | 73 | 0 | 0 | 5.35M | 1 % | 49 % | 66k |
| scribe | 🟢 haiku | 20 | 0 | 0 | 4.66M | 1 % | 78 % | 165k |
| events | 🟢 haiku | 50 | 0 | 0 | 3.56M | 1 % | 51 % | 65k |
| integrator | 🔵 sonnet | 23 | 0 | 0 | 3.12M | 1 % | 69 % | 34k |
| `plan.py` | 🟢 haiku | 21 | 0 | 5 | 1.41M | 0 % | 54 % | 65k |
| adopt | 🟢 haiku | 18 | 0 | 0 | 1.22M | 0 % | 52 % | 66k |
| timings | 🟢 haiku | 17 | 0 | 0 | 1.15M | 0 % | 52 % | 65k |
| claim | 🟢 haiku | 17 | 0 | 0 | 1.07M | 0 % | 52 % | 64k |
| blocker | 🟢 haiku | 9 | 0 | 0 | 639k | 0 % | 49 % | 67k |
| `DOC-PLAN.md` | 🟢 haiku | 2 | 0 | 0 | 146k | 0 % | 48 % | 72k |
| follow | 🟢 haiku | 1 | 0 | 0 | 82k | 0 % | 47 % | 82k |

- 🔴 **The implementers** failed 48 of 191 steps (25 %, P7 26 %). 🟡 **The test-writers** made 70 fix steps over 16
  tickets, 4.4 a ticket (P7 7.7): [L-90](LESSONS.md#l-90) (tests handed off that break the convention rules) is still
  open (LV-P6-03).
- 🟡 **The planner** made 5 fix steps over 22 (P7 1 over 13) and `plan.py` 5 over 21: four plans were fixed after
  they were written (T6.01, T6.06, T6.09, T6.10, the "Plan fixed" events).
- 🟡 **The doc-writers** spent 45.81M over 54 steps (P7 50.79M over 48), with 19 fix steps (P7 13).
- 🟡 **Fixed commands:** the six haiku kinds that only run a command (outline, runner, integrate, events, timings, adopt)
  made 564 of the 1,365 steps (41 %) and spent 38.82M (9.68M + 10.74M + 12.47M + 3.56M + 1.15M + 1.22M), 9 % of
  447.87M (P7 527 of 1,307 steps, 36.76M, 8 %). The outline made 140 steps for 53 ticket-runs (LV-P6-10).
- 🟡 Two "kinds" are not agent kinds: `DOC-PLAN.md` (a file name) and `follow` (LV-P6-20).

**By ticket:** T6.13 49.97M, T6.06 48.83M, T6.09 44.78M, T6.03 38.18M, T6.08 37.95M, T6.05 36.00M, T6.07 26.36M,
T6.11 25.88M, T6.12 21.40M, T6.02 20.18M, T6.10 18.42M, T6.04 18.25M, T6.14 16.87M, T6.01 16.49M, T6.15 14.39M,
T6.16 13.92M. 🟢 The largest, T6.13, holds 11 % of the phase (49.97M of 447.87M), P7's T7.05 31 %. 🟡 The five
tickets that met a wave stop (T6.05, T6.06, T6.09, T6.11, T6.13) spent 205.46M, 46 % of the phase.

**The fixed cost of a step:** every session loads `CLAUDE.md` (4,323 bytes), `AGENT.md` (46,400 bytes) and
`.claude/rules/tickets.md` (12,269 bytes): 62,992 bytes in all (P7 62,992), 74 % of it `AGENT.md`. A step's first call
costs 30k tokens at the smallest, 33k at the median of the tickets' medians and 83k at the largest, over 16 tickets (P7:
30k, 33k, 81k over 11) (LV-P6-23).

**The coordinator** (`docs/tickets/HARNESS-WORK-P6.md`, written by step 1 of the skill): from 2026-12-17 20:23:47 to
2026-12-24 22:45:04, 2 main sessions and 106 helper agents, 134h38m42s active and 2927.91M tokens.

| Work | ⏱️ Active time | 🪙 Tokens | Of which cache read | Share of P6's ticket tokens (collector) | Verdict |
| --- | --- | --- | --- | --- | --- |
| 🧰 harness and fix branches | 1h12m48s | 29.99M | 29.02M | 7 % | 🟡 the same figures as P8's and P7's reports, the third time running |
| 🎫 `feature/tickets` | 117h57m31s | 2612.49M | 2500.92M | 583 % | 🔴 96 % cache read (2500.92M of 2612.49M); 19.10M and 52m32s more than P7's 2593.39M and 117h04m59s |
| ⚪ other branches | 15h28m22s | 285.44M | 271.30M | 64 % | 🟡 the same 285.44M as P7's; almost every row is a `worktree-wf_*` branch |

- 🔴 **These figures are the window's, not P6's.** The window's first-parent subjects name 77 tickets (15 of P6), and
  it covers P7's whole window and 40m29s more, so P6's and P7's coordinator figures overlap and cannot be added. P6's own
  share of the coordinator is **not known** (LV-P6-04).
- 🟡 **Where the harness merges' work was counted is not known.** 77 harness merges landed in the window, yet the
  harness row has stayed at 29.99M since P8's report (open point, LV-P6-04).

## 🔁 Rework

| Measure | P6 | P7 | Verdict |
| --- | --- | --- | --- |
| ❌ Verify rounds failed / all | 21 / 59 | 20 / 47 | 🟢 36 % failed (P7 43 %): T6.09 4/7, T6.05 3/5, T6.02 and T6.06 2 each. All converged |
| ❌ Check stops · environment stops | 5 · 3 | 3 · 2 | 🔴 check stops T6.03, T6.05, T6.06 (2) and T6.09; environment stops T6.02 and T6.10 on "checks.py did not end within the Bash timeout", T6.09 on pytest's shared folder ([L-158](LESSONS.md#l-158)) (LV-P6-02) |
| 🔁 Blocked rounds (files sent back, TKT-19) | 32 (64 files) | 31 (55) | 🔴 T6.09 8 (16), T6.05 5 (9), T6.06 5 (7), T6.07 4 (9), T6.08 3 (12) |
| ❌ Wave stops | 8 | 6 | 🔴 T6.06 3, T6.13 2, T6.05, T6.09 and T6.11 1 each; none on a guard test of `tests/convention/` (P7 4) |
| 🔁 Retries | 49 | 44 | 🔴 T6.08 8, T6.05 and T6.06 7 each, T6.10 6, T6.09 5 |
| ❌ Failed steps | 64 of 1,365 | 69 of 1,307 | 🟡 implementer 48, test-writer 14, doc-writer 2 |
| 🔁 Fix steps | 132 | 131 | 🟡 test-writer 70, implementer 27, doc-writer 19, ticket-writer 6, planner 5, `plan.py` 5 |
| Review rounds full / confirm | 17 / 15 | 12 / 11 | 🟢 one full review per ticket, T6.13 two |
| Blocking findings | 25 | 14 | 🟡 1.6 per ticket (25 over 16, P7 1.3). T6.06 5, T6.03, T6.13 and T6.14 3 each |
| ❌ Review stops | 0 | 0 | 🟢 |
| 🔁 Plan changes | 5 | 8 | 🟡 T6.09 2, T6.03, T6.11 and T6.13 1 each; and the person's decisions on T6.06's K07 (2) and T6.14's K08 to K16 (LV-P6-05, LV-P6-06) |
| 🔜 Follow-ups (harness) | 106 (0) | 72 (0) | 🟢 none holds a merge (TKT-12) |
| Assumptions | 50 | 27 | 🟡 T6.02 10, T6.12 10, T6.13 7, T6.15 6, T6.16 6 |
| Evidence files | 191 | 133 | 🟢 |
| ❌ Pull requests with a failing check run | 4 of 16 (#448, #465, #471, #512) | 1 of 11 | 🔴 #448 (T6.06) open 17h22m00s, failing Binary · macos-latest and windows-latest; #465 (T6.07) `rules`; #471 (T6.09) Binary and Homebrew on macOS cancelled; #512 (T6.03 with T7.10) three cancelled. Why #448 waited 17h22m00s is **not known** (LV-P6-12) |

**What the events say:**

- **Blocked files stopped all eight waves, six of them on a file the task did not own.** Two stopped on how a
  blocked worker is retried: T6.05's wave 6 (10:36 on 2026-12-18), K21 blocked by a second file after its one retry,
  [L-107](LESSONS.md#l-107), closed by #364 at 11:00, and T6.06's wave 1 (10:23 on 2026-12-21), a worker retried
  before its blocker's owner was integrated, [L-134](LESSONS.md#l-134) (#423). Six needed a plan change: T6.06's wave 2
  twice (10:48 and 12:36), `verdict.py` given to K07 on a false claim left `PLAN.md` failing `check_plan.py`,
  [L-135](LESSONS.md#l-135) (#426), then the person's two decisions (12:20, 12:56). T6.09's wave 5 (19:47 on 2026-12-22):
  `claim/claim/__init__.py` refused as out of K06's scope, "plan change needed", approved at 20:07. T6.13's wave 1
  (16:27 on 2026-12-24): its own `docs/tickets/T6.13/PLAN.md` blocked K04 and K05, the problem
  [L-178](LESSONS.md#l-178) records, closed by #525 at 20:13; its wave 4 (17:20): `stand_in_tool.py` blocked K10, no
  task owned it; then Verify (20:00): `approval.py` blocked K06, a file #526 had fixed on develop at 19:51, taken back
  out of K06 by the person at 20:08. T6.11's wave 6 (22:54 on 2026-12-22): K13 needed `test_resume.py`, granted by a
  plan change at 23:11. In all, 38 events gave a worker a file no task owned (T6.13 20, T6.06 7) and 6 hand-offs were
  refused as a whole (LV-P6-05).
- **The Bash timeout stopped two more runs.** T6.02 run 2 at 16:47 on 2026-12-23, the same minute as T7.09's stop on
  it, and T6.10's push run at 19:23, both with "checks.py did not end within the Bash timeout" while
  [`verifier.md`](../../.claude/agents/verifier.md) gives that call 7,200 s. With P7's two and P8's three, that is seven
  such stops in the three reports' windows, none with a lesson; why the call ended is **not known** (LV-P6-02).
- **T6.09's push runs met two lessons in a row.** Run 4 stopped at 22:02 on 2026-12-22 on "pytest tests: timed out
  after 900 s", [L-157](LESSONS.md#l-157) (seen in T3.11 that day), whose cap #469 raised at 22:23; run 5 stopped at
  22:41 on an `ERROR` of `tests/telemetry/test_silence.py`, [L-158](LESSONS.md#l-158) (seen in T6.09's Verify), closed
  by #470 at 23:09; run 6 passed at 23:35. Its pull request #471 then met [L-159](LESSONS.md#l-159) and
  [L-160](LESSONS.md#l-160), closed by #472.
- **A README that did not merge onto develop.** T6.05's three check rounds from 11:54 on 2026-12-18 kept the same
  conflict on `src/hscaffold/command/README.md`; the main session merged it by hand: [L-111](LESSONS.md#l-111), closed by
  #375 at 12:22.
- **Two check stops on one failing test.** T6.06's runs 5 and 6 (15:49 and 17:29 on 2026-12-21) stopped on
  `test_language_name.py` failing on `render.py`; at 17:29 the hand-offs of K11 and of FIX-K11+K05 were refused as a
  whole, out of their scope (pipeline templates). No lesson names it (open point, LV-P6-05).
- **Runs with no event.** T6.03's run 2 (2m23s from 19:43 on 2026-12-23, its Waves 1m42s) and run 3 (1h38m17s from
  08:25 on 2026-12-24, Waves and Verify, no Review) end with no event of their own; the next event is the person's plan
  change at 10:05. Its run 4 ended at its gate in 4m21s, between that change and the plan correction for
  `check_plan.py` at 10:12 (LV-P6-07).

## 🧱 Harness gaps met during the phase

**Merges during the phase's window** (the collector's table): 81 merges, 77 harness and 4 fixes (#360, #399, #432,
#526), 678 files and 23,771 lines; none came after the phase, before this report. The collector lists **no ticket
waiting** for any of them. They are P7's 80 and P7's report (#528, 2 files, 690 lines). The largest: #442 (71 files,
2,576 lines, the README graphs drawn only when a milestone ends), #375 (12 files, 617 lines), #401 (11 files, 611
lines). #360 (Windows CI) took 13h03m00s from first commit to merge, the longest; then #461 1h18m00s, #487 1h17m00s,
#480 1h11m00s, #489 1h09m00s.

**Lessons of `docs/tickets/LESSONS.md` dated in the phase's window** (`lessons.py list`, 2026-12-17 to 2026-12-24), the
same 83 as P7's window:

| Lesson | Problem | Status | Closed by (merge of the window) or lever |
| --- | --- | --- | --- |
| [L-96](LESSONS.md#l-96) to [L-178](LESSONS.md#l-178), but L-97, L-100 and L-104 | 80 lessons, listed in [P7's report](HARNESS-EFFICIENCY-P7.md#-harness-gaps-met-during-the-phase) and [P8's](HARNESS-EFFICIENCY-P8.md#-harness-gaps-met-during-the-phase); the ones P6 met are repeated below | 🟢 Closed | #361 to #525 |
| [L-97](LESSONS.md#l-97) | The saved times of a ticket leave out its commit and its publication | 🔴 Open | LV-P6-13 |
| [L-100](LESSONS.md#l-100) | A test that takes a real adapter as its example of one not built yet breaks when it is built | 🔴 Open | LV-P6-18 |
| [L-104](LESSONS.md#l-104) | A pull request merged by hand leaves the other open pull requests behind develop | 🟡 Worked around | LV-P6-14 |
| [L-107](LESSONS.md#l-107), [L-111](LESSONS.md#l-111) | A wave task blocked by a second file stopped the run; the onto-develop check kept one README conflict for three rounds (both T6.05) | 🟢 Closed | #364, #375 |
| [L-115](LESSONS.md#l-115) | `next` held back tickets behind a large set that named T6.08 | 🟢 Closed | #384 |
| [L-134](LESSONS.md#l-134), [L-135](LESSONS.md#l-135) | A blocked worker retried before its blocker's owner was integrated; a false claim on a file no task owns stopped the run (both T6.06) | 🟢 Closed | #423, #426 |
| [L-147](LESSONS.md#l-147) | The report showed T6.06 with T7.03's pull request | 🟢 Closed | #449 |
| [L-148](LESSONS.md#l-148) | The stop hook refused a worker for mypy errors only in another task's tests (T6.08's K12) | 🟢 Closed | #450 |
| [L-157](LESSONS.md#l-157), [L-158](LESSONS.md#l-158) | The 900 s check cap ran out on a loaded machine; pytest's shared folder was deleted under a long check (T6.09's push runs) | 🟢 Closed | #469, #470 |
| [L-159](LESSONS.md#l-159), [L-160](LESSONS.md#l-160) | A script develop added lost its executable bit; fixup refused a ticket with its own home (T6.09's #471) | 🟢 Closed | #472 |
| [L-162](LESSONS.md#l-162) | An unawaited coroutine used as a condition passed mypy (T6.11's #475) | 🟢 Closed | #480 |
| [L-178](LESSONS.md#l-178) | adopt gave a worker the approved plan (seen in T7.07; T6.13's wave 1 met it at 16:27 on 2026-12-24) | 🟢 Closed | #525 |

Of the 83 lessons of the window, 80 are closed with a test, 1 worked around and 2 open (P7: the same 83). No lesson was
recorded after P7's report. Still 🔴 open or 🟡 worked around from earlier windows, and ranked below:
[L-48](LESSONS.md#l-48), [L-49](LESSONS.md#l-49), [L-50](LESSONS.md#l-50), [L-51](LESSONS.md#l-51),
[L-54](LESSONS.md#l-54), [L-57](LESSONS.md#l-57), [L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79),
[L-80](LESSONS.md#l-80), [L-81](LESSONS.md#l-81), [L-82](LESSONS.md#l-82), [L-83](LESSONS.md#l-83),
[L-84](LESSONS.md#l-84), [L-85](LESSONS.md#l-85), [L-86](LESSONS.md#l-86), [L-87](LESSONS.md#l-87),
[L-88](LESSONS.md#l-88), [L-89](LESSONS.md#l-89), [L-90](LESSONS.md#l-90), [L-91](LESSONS.md#l-91),
[L-94](LESSONS.md#l-94) and [L-95](LESSONS.md#l-95).

Gaps met in P6 with no lesson: the verifier's Bash call that ended early (T6.02, T6.10); T6.13's `stand_in_tool.py`
that no task owned (wave 4); T6.06's two check stops on one test with fixers refused out of their scope; T6.03's runs 2
and 3 with no event; the missing "Plan approved" events of T6.13 and T6.14; #448 open 17h22m00s with failing Binary
checks (open points).

**What each P7 lever changed:** P7's report was merged at 22:19 on 2026-12-24 (#528), 24 minutes before P6 ended, so
none of its levers could act on P6: each row is P6's measure of the same evidence.

| P7 lever | Done by | Measured in P6 | Verdict |
| --- | --- | --- | --- |
| LV-P7-01 Split the suite before 1200 s | not done | Verify 32 % of the agent time; a verifier step 17m10s (P7 20m26s); the suite 475.75s to 992.47s; push runs' Verify 5h17m47s over 19 | 🔴 carried as LV-P6-01 |
| LV-P7-02 Keep a ticket's size | not done | the largest ticket 11 % of the phase (T6.13); the largest plan 25 tasks (T6.09) | 🟢 no P6 ticket grew; carried as LV-P6-16 |
| LV-P7-03 Conventions before a worker's hand-off | not done; L-90, L-91, L-94 open | test-writer 4.4 fixes a ticket (P7 7.7); implementer 25 % failed; 32 blocked rounds; no guard-test wave stop | 🔴 carried as LV-P6-03 |
| LV-P7-04 The verifier's cut Bash call | not done | 2 environment stops on it (T6.02, T6.10) | 🔴 carried as LV-P6-02 |
| LV-P7-05 The coordinator by phase and activity | not done | 2927.91M over a window naming 77 tickets; harness and other rows unchanged | 🔴 carried as LV-P6-04 |
| LV-P7-06 Interfaces, siblings, prerequisites | not done; L-82, L-89 open, L-84 worked around | 5 plan changes; T6.11's K13 met an interface made async | 🟡 carried as LV-P6-06 |
| LV-P7-07 A safe `adopt` | not done; L-85, L-88 open | 6 of 8 wave stops and a Verify stop on a file the task did not own; 38 adoptions, 6 refused as a whole | 🔴 raised, carried as LV-P6-05 |
| LV-P7-08 Every gate stop writes its event | not done | 1 gate-only run, with its cause in the next event; T6.03 runs 2 and 3 with no event | 🟡 carried as LV-P6-07 |
| LV-P7-09 Record the person's code review | not done | **not known** for 16 of 16 | 🟡 carried as LV-P6-08 |
| LV-P7-10 Plan approvals and waits as events | not done | T6.13, T6.14 no "Plan approved"; T6.08 98h31m and T6.06 39h26m from approval to first run | 🟡 carried as LV-P6-09 |
| LV-P7-11 Fixed commands in one step | not done | 564 of 1,365 steps (41 %), 38.82M (9 %) | 🟡 carried as LV-P6-10 |
| LV-P7-12 Environment verdict, follow develop | not done; L-78, L-79, L-81 open | 3 environment stops; T6.09 3 and T6.10 2 push approvals | 🟡 carried as LV-P6-11 |
| LV-P7-13 Commit and publication in the saved times | not done | L-97 open; Finish 57m22s | 🟡 carried as LV-P6-13 |
| LV-P7-14 Update open pull requests after a hand merge | not done | L-104 worked around; #457 merged by a person under GitHub's default subject | 🟡 carried as LV-P6-14 |
| LV-P7-15 Calibrate estimates | not done | 6.2 times the estimate (P7 8.5) | 🟡 carried as LV-P6-15 |
| LV-P7-16 The verdict and DEBUG lines | not done | no P6 stop on DEBUG lines; L-95 open | 🟢 carried as LV-P6-17 |
| LV-P7-17 Real adapter as one not built | not done | no P6 event; L-100 open | 🟢 carried as LV-P6-18 |
| LV-P7-18 Closed by #504 to #525 | done | T6.13's wave 1 stop on its own `PLAN.md` came before #525 (L-178); no P6 event after #525 cites those lessons | 🟢 kept with P6's closed lessons as LV-P6-19 |
| LV-P7-19 Collector fixes | not done | verifier 21h45m23s above Verify 18h17m20s; `DOC-PLAN.md` and `follow` as kinds; coordinator share 583 % | 🟢 carried as LV-P6-20 |
| LV-P7-20 `approve` names what it skips | not done | no P6 event cites L-83 | 🟢 carried as LV-P6-21 |
| LV-P7-21 The stale-path gate and `tmp_path` | not done | no P6 gate stop on stale paths | 🟢 carried as LV-P6-22 |
| LV-P7-22 Instruction files | not done | 62,992 bytes; first call 30k to 83k | 🟢 carried as LV-P6-23 |
| LV-P7-23 to LV-P7-30 (L-80, L-54, L-49, L-48, L-50, L-51, L-57, L-87) | not done | no P6 event cites them | 🟢 carried as LV-P6-24 to LV-P6-31 |

## 👤 The person's load

| Measure | Value | Verdict |
| --- | --- | --- |
| Plan approvals | 14 "Plan approved" events, each a group approval: T6.05 and T6.08 at 09:10 on 2026-12-18, T6.06 at 18:39 on 2026-12-19, T6.01 at 12:58, T6.07 at 15:52, T6.09 at 17:16, T6.11 at 21:33 and T6.15 at 21:56 on 2026-12-22, T6.02 and T6.04 at 10:19, T6.16 at 15:29, T6.10 at 16:38 and T6.03 at 19:42 on 2026-12-23, T6.12 at 15:18 on 2026-12-24; T6.13 and T6.14 none | 🟡 two approvals not recorded (LV-P6-09) |
| Plan waits | 28h39m00s over 14 tickets | 🟡 24h38m00s of it is T6.05 (12h22m00s) and T6.08 (12h16m00s), planned on the evening of 2026-12-17 and approved at 09:10 the next day; T6.11 2h01m00s; the others 2m00s to 29m00s |
| Code-review waits | 8h02m00s over 16 reviews | 🟢 6m00s (T6.06) to 52m00s (T6.15), 30m08s a review; P7 7h27m00s over 12 |
| Code review time (the person's) | **not known** | 🟡 no `Code review started` or `ended` event for any ticket (LV-P6-08) |
| Person actions (collector) | 6 | 🟡 T6.05's code review written as an event, T6.06's two decisions on K07, T6.13's two plan entries written by hand (K06's `approval.py`, `tickets-approve` as a confirming command), T6.14's plan change K08 to K16 |
| Push approvals | 21 events for 16 tickets | 🟡 three for T6.09, two each for T6.05, T6.06 and T6.10 |
| Plan changes approved during runs | 5 | 🟡 T6.09 2, T6.03, T6.11, T6.13 1 each (LV-P6-05, LV-P6-06) |
| Environment stops to restart | 3 | 🔴 T6.02 and T6.10 on 2026-12-23, T6.09 on 2026-12-22 (LV-P6-02) |
| Runs to start again after a stop | 8 wave stops, 5 check stops, 1 gate stop, 1 Verify stop for a plan change | 🔴 T6.06 and T6.13 three each (LV-P6-05) |
| Pull requests left to a person (`needs-person`) | 1 of 16 (#457) | 🟢 by design: the shared pull request of T9.06 and T6.08 changes `.github/workflows/` (`README.md`, `package-checksums.yml`), which GitHub lets only a person merge (automerge's comment); open 1h43m00s |
| Waits for the ticket or the harness | 0 / 0 | 🟢 |

## 🎛️ Levers to improve the harness

Ranked by priority, then by the size of their evidence. Every lesson still 🔴 open or 🟡 worked around has its lever,
by ID. LV-P6-19 is already closed by merges of the window and stays so the next report can measure it.

| ID | Lever | Evidence (numbers and files) | Expected gain | Cost | Rule or file to change | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| LV-P6-01 | Split the suite before it passes 1200 s, as L-163's fix asks: the tests of the touched packages and the convention tests in fix rounds and push runs, the whole suite once per run, and a push run that reuses the verdict of an unchanged tree (LV-P7-01) | Verify 18h17m20s, 32 % of the agent time; verifier 76 steps, 21h45m23s, 17m10s a step. Suite in `tests-evidences/pytest.txt`: 475.75s (T6.05, 17,531 tests) to 992.47s (T6.12, 38,941). Push runs' Verify 5h17m47s over 19 runs, 29 % of Verify, no verdict reused | ⏱️ up to 5h17m47s from the push runs and part of 18h17m20s · 🪙 small (5.95M) | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`check_commands.py`](../../.claude/scripts/bootstrap_harness/checks/check_commands.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js) Verify, [`verifier.md`](../../.claude/agents/verifier.md), TKT-6 | 🔴 |
| LV-P6-02 | Tell a verifier whose Bash call was cut from a real timeout: `checks.py` writes its verdict to a file the verifier reads back, the run resumes that verdict instead of stopping, and the gap gets its lesson (LV-P7-04) | T6.02 run 2 (16:47 on 2026-12-23, the minute T7.09 stopped too) and T6.10's push run (19:23) stopped on "checks.py did not end within the Bash timeout", against a 7,200 s call; 7 such stops in the P6, P7 and P8 windows, none with a lesson | ⏱️ 2 runs' restarts · 👤 2 restarts · 🔁 2 environment stops | S | [`verifier.md`](../../.claude/agents/verifier.md), [`ticket_verifier.py`](../../.claude/scripts/bootstrap_harness/checks/ticket_verifier.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-6, TKT-22 | 🔴 |
| LV-P6-03 | Run the convention rules and strict mypy on a worker's files before its hand-off, the test-writer's first, refuse a scanner of `tests/convention/` in a worker's files, and give the entity-folder scanner a tested "-es" plural ([L-90](LESSONS.md#l-90), [L-94](LESSONS.md#l-94), [L-91](LESSONS.md#l-91) 🔴; LV-P7-03) | Test-writer 70 fix steps over 16 tickets, 4.4 a ticket (P7 7.7); implementer 48 of 191 steps failed (25 %); blocked rounds 32 (64 files); T6.03's check stop on a mypy `var-annotated` error in a test helper (11:26 on 2026-12-24) | 🔁 part of 70 fixes and 32 blocked rounds · ⏱️ part of Waves' 24h43m36s | S | [`check_touched.py`](../../.claude/hooks/check_touched.py), [`test-writer.md`](../../.claude/agents/test-writer.md), [`implementer.md`](../../.claude/agents/implementer.md), TKT-13, TKT-33 | 🔴 |
| LV-P6-04 | Measure the coordinator by phase and by activity: share its work by the ticket it served, tell the workflow agents' worktrees (`worktree-wf_*`) from its own helpers, and find where the harness branches' work went (LV-P7-05) | 2927.91M and 134h38m42s over a window naming 77 tickets, 15 of P6; `feature/tickets` 2612.49M, 96 % cache read; "other" 285.44M and harness 29.99M, both unchanged since P7's and P8's reports after 77 harness merges | 📊 the phase's whole cost becomes known · 🪙 **not known** until measured | M | [`progress.py`](../../.claude/scripts/reports/progress.py) `coordinator`, [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-10, TKT-30 | 🔴 |
| LV-P6-05 | Finish a safe `adopt` and keep a file no task owns from stopping a wave: refuse a `blocked_by` that is not one path, drop a block another task or develop already fixed, give a fixer the templates its fix needs, and size a task's files from the code it changes ([L-85](LESSONS.md#l-85), [L-88](LESSONS.md#l-88) 🔴; LV-P7-07) | 6 of 8 wave stops and T6.13's Verify stop on a file the task did not own, each needing a plan change (T6.06 2, T6.09, T6.11, T6.13 2), the other 2 on retries of blocked workers (L-107, L-134); 38 adoptions (T6.13 20, T6.06 7); 6 hand-offs refused as a whole; T6.06's two check stops with K11's fixers refused out of scope; T6.13's `approval.py` already fixed by #526 | 🔁 part of 8 wave stops and 49 retries · 👤 part of 5 plan changes · ⏱️ **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) `adopt`, [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-19, TKT-11 | 🔴 |
| LV-P6-06 | Have `check_plan.py` judge the names a plan's interfaces give by the naming rules, show the planner its siblings' interfaces, and plan once the prerequisites are merged ([L-82](LESSONS.md#l-82), [L-89](LESSONS.md#l-89) 🔴; [L-84](LESSONS.md#l-84) 🟡; LV-P7-06) | 5 plan changes; T6.11's K13 needed a test of another ticket's code once `PlanApprovalGate.check` became async (23:11 on 2026-12-22); T6.09's People merge asked before approval (17:01); T6.14 grown K08 to K16 before its first run; 4 plans fixed after they were written | 🔁 part of 5 plan changes | M | [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), [`planner.md`](../../.claude/agents/planner.md), [`issue-plan`](../../.claude/skills/issue-plan/SKILL.md), TKT-3, TKT-20 | 🟡 |
| LV-P6-07 | Every run's end writes its event, with the step that stopped it (LV-P7-08) | T6.03 run 2 (2m23s, 19:43 on 2026-12-23) and run 3 (1h38m17s, 08:25 on 2026-12-24) end with no event; run 4's gate stop is explained only by the next event | 👤 restarts explained · 📊 the next report's causes | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`progress.py`](../../.claude/scripts/reports/progress.py) `event`, TKT-10 | 🟡 |
| LV-P6-08 | Record the person's code review: the run that writes `Awaiting code review` names the `progress-review` skill, the next run writes its end (LV-P7-09) | Code review time **not known** for 16 of 16; waits 8h02m00s over 16 | 👤 the person's load becomes measured | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`progress-review`](../../.claude/skills/progress-review/SKILL.md), TKT-18, TKT-10 | 🟡 |
| LV-P6-09 | Write every plan approval as its event, and the start rule's refusal of an approved ticket as an event (LV-P7-10) | T6.13 and T6.14 have no "Plan approved" event (plan waits **not known**); T6.08 98h31m from approval to first run and T6.06 39h26m, no event; T6.08's 111h02m21s between runs, 53 % of the phase's 210h41m14s | ⏱️ **not known** · 📊 the waits explained | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py) `approve` and `check`, [`progress.py`](../../.claude/scripts/reports/progress.py) `event`, TKT-16, TKT-10 | 🟡 |
| LV-P6-10 | Run more fixed commands in one runner step, the outline's parts in one call (LV-P7-11) | 564 of 1,365 steps (41 %), 38.82M (9 %), cache hit 50 % to 53 %; outline 140 steps for 53 ticket-runs; haiku writes 32.70M of cache, more than sonnet's 30.67M | 🪙 up to 38.82M, **not known** how much · ⏱️ small | M | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`runner.md`](../../.claude/agents/runner.md), TKT-7 | 🟡 |
| LV-P6-11 | Give Verify an environment verdict and follow develop when it moves under a run ([L-78](LESSONS.md#l-78), [L-79](LESSONS.md#l-79), [L-81](LESSONS.md#l-81) 🔴; LV-P7-12) | 3 environment stops; T6.09's push runs stopped twice (L-157, L-158) and T6.10's once, so 3 and 2 push approvals; T6.06's README merged onto a moved develop at 18:17 on 2026-12-21 (L-126) | ⏱️ part of T6.09's runs 4 and 5 (34m29s of Verify) · 👤 3 push approvals | M | [`checks.py`](../../.claude/scripts/tickets/checks.py), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-6, TKT-25 | 🟡 |
| LV-P6-12 | Report a ticket's pull request that a failing or cancelled check holds, in the progress report and on its board card, so the person sees it the same hour | 4 of 16 pull requests with a failing check run (P7 1 of 11); #448 (T6.06) open 17h22m00s of the phase's 23h49m00s open to merge, failing Binary on macOS and Windows; why it waited is **not known** | ⏱️ part of 17h22m00s | S | [`progress.py`](../../.claude/scripts/reports/progress.py), [`automerge.yml`](../../.github/workflows/automerge.yml), TKT-15, TKT-9 | 🟡 |
| LV-P6-13 | Count a ticket's commit and publication in its saved times ([L-97](LESSONS.md#l-97) 🔴; LV-P7-13) | Finish 57m22s may miss them; open to merge 23h49m00s over 16 pull requests | 📊 the next report's figures | S | [`progress.py`](../../.claude/scripts/reports/progress.py) `timings`, TKT-10 | 🟡 |
| LV-P6-14 | After a pull request is merged by hand, update the other open pull requests' branches ([L-104](LESSONS.md#l-104) 🟡; LV-P7-14) | #457 (T9.06, T6.08) merged by a person under GitHub's default subject after 1h43m00s open | ⏱️ **not known** | S | [`automerge.yml`](../../.github/workflows/automerge.yml), [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-25 | 🟡 |
| LV-P6-15 | Calibrate the ticket graph's estimates from the measured phases (LV-P7-15) | 9h07m12s estimated against 56h57m26s (6.2 times, P7 8.5); T6.06 11.8 times, T6.12 3.4 | ⏱️ better schedules | S | `phases/gantt/ticket-graph.json`, [`roadmap_gantt.py`](../../.claude/scripts/reports/roadmap_gantt.py) | 🟡 |
| LV-P6-16 | Keep a ticket's size within what the harness was built for: past a set number of tasks, `tickets-approve` asks whether the added work becomes a ticket of its own (LV-P7-02) | P6's largest ticket holds 11 % of the phase (T6.13, 49.97M); plans of 10 to 25 tasks; T6.14 grew from 7 tasks before its first run | 🪙 to measure in the next report | M | [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), [`tickets-approve`](../../.claude/skills/tickets-approve/SKILL.md), TKT-3, TKT-4 | 🟢 |
| LV-P6-17 | Let the verdict read a pytest failure's own file, never the captured DEBUG lines ([L-95](LESSONS.md#l-95) 🔴; LV-P7-16) | No P6 stop on DEBUG lines | 🔁 **not known** | S | `.claude/scripts/bootstrap_harness/checks/verdicts/`, TKT-19 | 🟢 |
| LV-P6-18 | Give the tests that use a real adapter as "one not built" to the ticket that builds it ([L-100](LESSONS.md#l-100) 🔴; LV-P7-17) | No P6 event names it | 🔁 **not known** | S | [`planner.md`](../../.claude/agents/planner.md), [`test-writer.md`](../../.claude/agents/test-writer.md), TKT-3 | 🟢 |
| LV-P6-19 | Closed by #364, #375, #384, #423, #426, #449, #450, #469, #470, #472, #480 and #525 (L-107, L-111, L-115, L-134, L-135, L-147, L-148, L-157 to L-160, L-162, L-178), the gaps P6 met | T6.05's wave and check stops, T6.06's three wave stops, T6.09's two push-run stops and #471, T6.11's async gate, T6.13's wave 1 stop on its own `PLAN.md` | 🔁 to measure in the next report | S | TKT-11, TKT-19, TKT-6 | 🟢 |
| LV-P6-20 | Fix the collector: no file name or `follow` as an agent kind, a verifier row counted once, the coordinator's share against the same window's tickets (LV-P7-19) | `DOC-PLAN.md` and `follow` as kinds; verifier 21h45m23s above Verify 18h17m20s; coordinator shares of 583 % and 64 %; the nine phases 2m57s under the agent time | 📊 the next report's figures | S | [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-30 | 🟢 |
| LV-P6-21 | `tickets.py approve` names every ticket it skips with its reason ([L-83](LESSONS.md#l-83) 🟡; LV-P7-20) | No P6 event cites it; T6.13 and T6.14 have no "Plan approved" event | 👤 **not known** | S | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-20 | 🟢 |
| LV-P6-22 | The stale-path gate leaves a `tmp_path` path unread ([L-86](LESSONS.md#l-86) 🟡; LV-P7-21) | No P6 gate stop on stale paths | 🔁 **not known** | S | [`stale_plan_paths.py`](../../.claude/scripts/bootstrap_harness/plans/paths/stale_plan_paths.py), TKT-3 | 🟢 |
| LV-P6-23 | Measure what the instruction files cost the agents that write no code (LV-P7-22) | 62,992 bytes, `AGENT.md` 46,400; first call 30k to 83k | 🪙 **not known** | M | `CLAUDE.md`, `.claude/agents/*.md`, TKT-7 | 🟢 |
| LV-P6-24 | Track a coordinator's edit outside the plan by itself ([L-80](LESSONS.md#l-80) 🟡; LV-P7-23) | T6.05's README merged by the main session (11:54 on 2026-12-18); T6.13's two plan entries written by hand (20:08, 21:33 on 2026-12-24) | 🔁 **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-5 | 🟢 |
| LV-P6-25 | Start CI on `develop` after an automerge merge ([L-54](LESSONS.md#l-54) 🔴; LV-P7-24) | No P6 event cites it | 🔁 **not known** | M | [`automerge.yml`](../../.github/workflows/automerge.yml), TKT-15 | 🟢 |
| LV-P6-26 | Bring `develop` into `feature/tickets` as soon as a harness merge lands ([L-49](LESSONS.md#l-49) 🟡; LV-P7-25) | 81 merges in the window | 🔁 **not known** | M | [`tickets.py`](../../.claude/scripts/tickets/tickets.py), TKT-25 | 🟢 |
| LV-P6-27 | A scratch sub-folder of its own for each agent ([L-48](LESSONS.md#l-48) 🟡; LV-P7-26) | No P6 event cites it | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-27 | 🟢 |
| LV-P6-28 | Tell a resumed session that its older process still runs ([L-50](LESSONS.md#l-50) 🟡; LV-P7-27) | 2 main sessions in the window | 🔁 **not known** | M | `.claude/hooks/`, TKT-9 | 🟢 |
| LV-P6-29 | Launch runs by `scriptPath` after a workflow change ([L-51](LESSONS.md#l-51) 🟡; LV-P7-28) | 77 harness merges in the window, several to `ticket-run.js`; no P6 event names a stale workflow | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-11 | 🟢 |
| LV-P6-30 | Draw graphs with develop's drawer ([L-57](LESSONS.md#l-57) 🟡; LV-P7-29) | No P6 event cites it; #442 draws the README graphs only when a milestone ends | 🔁 **not known** | M | [`readmes.py`](../../.claude/scripts/docs/readmes.py), TKT-29 | 🟢 |
| LV-P6-31 | Run the generated projects on the latest pnpm in CI ([L-87](LESSONS.md#l-87) 🟡; LV-P7-30) | No P6 event cites it | 🔁 **not known** | S | [`ci.yml`](../../.github/workflows/ci.yml), TKT-6 | 🟢 |

**LV-P6-01 comes first** for the third report running: Verify grows with the code, not with the tickets. The suite
went from 475.75s to 992.47s within P6, and every one of the 16 tickets ran it again after its push approval, 5h17m47s
in all. The next report should show a verifier step well under 17m10s and the push runs' Verify well under 5h17m47s,
or verdicts reused.

**LV-P6-02** is small and stopped two runs, after two in P7 and three in P8: a verifier that cannot hand back a verdict
makes the person restart the run, and still no lesson records why. The next report should show no environment stop on
the Bash timeout, or each one with its lesson.

**LV-P6-03** carries LV-P7-03 for the fifth report: the test-writers' fixes per ticket fell (7.7 to 4.4), but a
quarter of the implementers' steps still fail and the blocked rounds did not fall (32). The next report should show
fewer blocked rounds per ticket and no check stop on a type or convention error of a test file.

**LV-P6-04** comes before the next phase because the coordinator's 2927.91M is still the largest token figure, and its
harness and other rows have not moved in three reports. The next report should give the coordinator's share of its own
phase.

**LV-P6-05** is raised from 🟡: in P6 a file the task did not own, and the plan change it forced, stopped six of the eight
waves and one Verify, three of them in T6.13 alone, and each stop waited for the person. The next report should show
fewer wave stops than tickets, and none on a file another task or develop had already fixed.

## 📎 Data sources

- **Command:** `python3 .claude/scripts/reports/efficiency.py collect --phase P6`, on 2026-12-24 with `origin/develop`
  at `e41adf397` (#529); GitHub **known**.
- **Coordinator:** [`HARNESS-WORK-P6.md`](HARNESS-WORK-P6.md), written by
  `python3 .claude/scripts/reports/progress.py coordinator --phase P6 --write` (step 1).
- **Lessons:** `python3 .claude/scripts/reports/lessons.py list` and `docs/tickets/LESSONS.md` (L-96 to L-178 dated in
  the window, their **Seen** lines; read only).
- **Files read for causes:** `docs/tickets/T6.01/` to `docs/tickets/T6.16/` (`PROGRESS.md`: events, run headings, phase
  rows; `tests-evidences/pytest.txt` of each); [`HARNESS-EFFICIENCY-P7.md`](HARNESS-EFFICIENCY-P7.md) and
  [`HARNESS-EFFICIENCY-P8.md`](HARNESS-EFFICIENCY-P8.md); `docs/tickets/T7.09/PROGRESS.md` (its stop at 16:47 on
  2026-12-23); [`verifier.md`](../../.claude/agents/verifier.md) (its Bash call); `git log --first-parent origin/develop`
  for the tickets named in the window; `gh pr view` of #448, #457, #465 and #471 for their titles, labels, files and
  automerge's comment.
- **Figures computed here,** each naming its terms: the ratios of busy to wall time, of time between runs to agent
  time, of the critical path to busy time, of each workflow phase to the agent time; agent time and tokens per ticket;
  the verifier's, integrate's and claim's time per step; the push runs' Verify sum (from each `PROGRESS.md`); the plan
  and run workflows' sums; the estimates' sum and ratios; the fixed-command kinds' steps and tokens; the planner's and
  reviewer's tokens per step; the test-writer fixes per ticket; the implementer's failure rate; the tokens of the
  tickets with a wave stop; the merges' files and lines; the time from approval to first run of T6.06, T6.08 and T6.14;
  the adoption, refusal and push-approval events.
- **Limits:** times are local (UTC+1; git and GitHub dates converted). Token figures are rounded (k, M) by the collector.
  The sums of overall ticket time and of time between runs add tickets that overlap. The coordinator's figures cover
  the whole window, every phase's tickets included, and overlap P7's and P8's. Money is **not known** (no price list).
  Every timing of P6 was written after 2026-11-28, so the earlier double counting of tokens does not apply, and P7's
  figures compare. The saved times leave out each ticket's commit and publication ([L-97](LESSONS.md#l-97)).

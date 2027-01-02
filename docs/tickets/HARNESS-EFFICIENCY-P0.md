<div align="center">

# 🎛️ Harness efficiency: P0 Foundations

**How well the ticket harness delivered phase P0, where its time and tokens went, and the levers that would make
the next phase cheaper and faster.**

![Phase](https://img.shields.io/badge/phase-P0-475569) ![Tickets](https://img.shields.io/badge/tickets-11%2F11%20merged-15803d) ![Tokens](https://img.shields.io/badge/tokens-113.14M-6d28d9) ![Rule](https://img.shields.io/badge/rule-TKT--30-1d4ed8)

</div>

> [!NOTE]
> 🟡 Every ticket of P0 is merged and every review converged in one confirm round, but the time between runs
> (11h29m35s) is more than twice the agent time (5h10m56s), eight stops came from files no task owned, and T0.06 and
> T0.07 were planned three times because the conventions changed under them. Written on 2026-12-04 by the
> `harness-efficiency` skill from `python3 .claude/scripts/reports/efficiency.py collect --phase P0` (TKT-30). Every
> number below comes from that output; what it could not know is written as **not known** (TKT-8). This is the first
> phase report: there is no previous one to compare with.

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

P0 has 11 tickets. T0.01 to T0.04 were delivered before the harness ran tickets (pull requests #160 and #164, no
`PROGRESS.md`): every time and token figure below is about the seven tickets T0.05 to T0.11, which the harness ran.

| Measure | Value | Verdict |
| --- | --- | --- |
| Tickets in the graph · merged | 11 · 11 | 🟢 the phase is done |
| First ticket started | 2026-12-04 00:40:32 | 🟢 |
| Last ticket merged | **not known** | 🟡 the collector needs a start and a merge for every ticket, and T0.01 to T0.04 have no timings ([`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), LV-P0-11); its tickets table shows the last merge, #182, at 2026-12-04 17:34 |
| ⏱️ Wall time (first start to last merge) | **not known** | 🟡 same cause; the coordinator's window of `HARNESS-WORK-P0.md` runs from 2026-12-04 00:40:32 to 17:35:32 |
| Most tickets in flight at once (start to merge) | 4 | 🟢 |
| Most workflow runs at once (plan or run) | 3 | 🟡 well under TKT-4's 8 agents: sprints S02 and S03 held 4 and 3 tickets |
| Most ticket-run workflows at once | 2 | 🟡 T0.09, T0.10 and T0.11 (S03) were approved together at 13:41 and ran one after the other: all three change `pyproject.toml` and `uv.lock`, so the start rule's file lock let one hold them at a time. T0.10 started at 14:50, after T0.09 merged at 14:48 (#179), and T0.11 at 16:06, when T0.10 merged (#181) |
| ⏱️ Wall time with at least one run working | 3h44m52s | 🟢 |
| ⏱️ Sum of overall ticket times | 16h40m31s | 🟡 summed over tickets that overlap |
| 🤖 Sum of agent time (runs) | 5h10m56s | 🟢 |
| ⏸️ Sum of time between runs (approvals, reviews, fixes) | 11h29m35s | 🔴 2.2 times the agent time (11h29m35s against 5h10m56s) |
| 🔁 Workflow runs | 38 (11 ticket-plan, 27 ticket-run) | 🟡 |
| 🔁 Runs per ticket | 3.5 | 🟡 the collector divides 38 runs by 11 tickets; the 7 tickets the harness ran had 38 runs, 5.4 each, against 3 for a plan, a run and a push run |
| 🪙 Tokens | 113.14M | 🟡 T0.06, T0.07 and T0.09 hold 77.33M of them (27.90M + 20.26M + 29.17M) |
| Critical path by agent time | T0.01 → T0.06 → T0.09 = 2h33m50s | 🟢 below the 3h44m52s of busy wall time |

```mermaid
pie showData title 🪙 Tokens by model, P0 (millions)
    "🔵 sonnet (workers)" : 54.12
    "🟢 haiku (documents, fixed commands)" : 36.38
    "🟣 opus (planner, reviewer)" : 22.62
```

## ⏱️ Where the time went

**By workflow phase** (sum over runs, from the collector):

| Workflow · phase | ⏱️ Time | Verdict |
| --- | --- | --- |
| ticket-plan · Plan | 1h43m12s | 🔴 a third of the agent time (1h43m12s of 5h10m56s); 11 planner steps for 7 tickets: T0.06 and T0.07 were planned three times each |
| ticket-run · Waves | 1h23m02s | 🟡 T0.09's 12 failed implementer steps sit here |
| ticket-run · Review | 34m54s | 🟢 7 full reviews and 6 confirm rounds |
| ticket-run · Verify | 29m22s | 🟢 the verifier waits on `checks.py` (34m14s for 26 steps, 9k output tokens) |
| ticket-plan · Write | 28m35s | 🟡 the scribe writes `PLAN.md` from the planner's graph (T0.06: 3m29s, 3m52s) |
| ticket-run · Finish | 12m22s | 🟢 |
| ticket-run · Gate | 10m19s | 🟢 |
| ticket-plan · Ticket | 6m58s | 🟢 |
| ticket-plan · Check | 0m44s | 🟢 |

```mermaid
pie showData title ⏱️ Agent time by workflow phase, P0 (seconds)
    "ticket-plan · Plan" : 6192
    "ticket-run · Waves" : 4982
    "ticket-run · Review" : 2094
    "ticket-run · Verify" : 1762
    "ticket-plan · Write" : 1715
    "ticket-run · Finish" : 742
    "ticket-run · Gate" : 619
    "ticket-plan · Ticket" : 418
    "ticket-plan · Check" : 44
```

**By agent kind** (the collector's agent-kind table): 🟣 planner 1h43m12s, 🔵 implementer 1h03m09s, 🔵 test-writer
47m10s, 🟢 verifier 34m14s, 🟢 scribe 28m48s, 🟣 reviewer 21m59s, 🟢 doc-writer 17m37s, 🟢 runner 12m15s, 🟢
integrate 7m57s, 🔵 explainer 7m28s, 🟢 outline 6m38s, 🔵 ticket-writer 5m33s, 🟢 events 3m06s, 🟢 timings 0m24s,
🔵 integrator 0m21s, 🟢 event 0m12s.

**The tickets**, slowest first by agent time, against the ticket graph's estimate (every P0 ticket is size M, estimated
at 34m12s of agent time):

| Ticket | 🤖 Agent time | Estimate | Ratio | ⏱️ Overall | ⏸️ Between runs | 🔁 Runs | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [T0.06](T0.06/PROGRESS.md) `harness.yaml` model | 1h28m41s | 34m12s | 2.6 | 3h04m54s | 1h36m13s | 7 | 🔴 three plans: runs 1 to 3 superseded (below) |
| [T0.09](T0.09/PROGRESS.md) Terminal kit | 1h05m09s | 34m12s | 1.9 | 1h20m49s | 15m40s | 6 | 🔴 12 ❌ implementer steps, 3 wave stops |
| [T0.07](T0.07/PROGRESS.md) Registry | 58m30s | 34m12s | 1.7 | 3h06m39s | 2h08m09s | 7 | 🔴 three plans, as T0.06 |
| [T0.11](T0.11/PROGRESS.md) README and MkDocs skeleton | 27m16s | 34m12s | 0.8 | 3h55m55s | 3h28m39s | 6 | 🟡 agent time fine; 2h45m between plan approval (13:41) and its run (16:26): it waited for T0.10's file lock on `pyproject.toml` and `uv.lock` until #181 merged at 16:06, and its first run died with the main session's restart at about 16:10 |
| [T0.10](T0.10/PROGRESS.md) First frozen binary | 24m22s | 34m12s | 0.7 | 2h30m51s | 2h06m29s | 3 | 🟡 agent time fine; run at 15:01 after a 13:41 approval: it waited for T0.09's file lock on `pyproject.toml` and `uv.lock` until T0.09 merged at 14:48 (#179, which fixed #178's red CI) |
| [T0.08](T0.08/PROGRESS.md) Logging and errors | 24m08s | 34m12s | 0.7 | 45m17s | 21m09s | 4 | 🟢 |
| [T0.05](T0.05/PROGRESS.md) Package and `--version` | 22m50s | 34m12s | 0.7 | 1h56m06s | 1h33m16s | 5 | 🟡 two wave stops on files no task owned |

- **Estimates against measures:** the seven estimates add up to 3h59m24s (7 × 34m12s) against 5h10m56s measured,
  1.3 times more; the spread runs from 0.7 to 2.6, so one size for all seven tickets told little (LV-P0-12).
- **Critical path against wall time:** T0.01 → T0.06 → T0.09 = 2h33m50s of agent time, against 3h44m52s with at least
  one run working: the wall time was not bound by the agents but by the time between runs.
- **Superseded runs of T0.06 and T0.07** (sums of the run headings and step rows of their `PROGRESS.md`): runs 1 to 3
  of each were replaced. Runs 2 and 3 were discarded at 11:27 by the owner's choice of D37 ("Code and plan discarded
  by the owner's choice: models become Pydantic ... Re-plan after the conventions PR"): T0.06 14m56s + 11m37s and
  2.34M + 6.04M tokens, T0.07 10m17s + 8m56s and 1.39M + 4.70M, so 45m46s and 14.47M tokens in all. Run 1 of each
  (T0.06 16m15s and 2.89M, T0.07 9m26s and 1.56M) was planned again at 10:45 with no event saying why (open point).

## 🪙 Where the tokens went

**By model**, with the TKT-7 tier (balanced: opus for the planner and the reviewer, sonnet for the coding agents, haiku
for documents and fixed commands):

| Model | Tier | Output | Cache write | Cache read | 🪙 Total | Share | Cache hit | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔵 sonnet | workers | 945k | 7.15M | 46.04M | 54.12M | 48 % | 87 % | 🟢 |
| 🟢 haiku | documents, fixed commands | 1.05M | 11.27M | 24.07M | 36.38M | 32 % | 68 % | 🟡 the cheapest tier writes the most cache (11.27M): each short step writes its context again |
| 🟣 opus | planner, reviewer | 872k | 2.10M | 19.64M | 22.62M | 20 % | 90 % | 🟢 |

Input tokens are 0k for every model (rounded). Cost in money is **not known**: the repository holds no price list.

**By agent kind** (the collector's table, steps · ❌ failed · 🔁 fixes · tokens · share · cache hit · smallest step):

| Kind | Model | Steps | ❌ | 🔁 | 🪙 Tokens | Share | Cache hit | Smallest step |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| implementer | 🔵 sonnet | 66 | 19 | 9 | 27.48M | 24 % | 89 % | 141k |
| test-writer | 🔵 sonnet | 64 | 2 | 18 | 19.97M | 18 % | 86 % | 105k |
| planner | 🟣 opus | 11 | 0 | 0 | 12.20M | 11 % | 91 % | 455k |
| doc-writer | 🟢 haiku | 24 | 3 | 9 | 10.77M | 10 % | 88 % | 152k |
| reviewer | 🟣 opus | 13 | 0 | 0 | 10.41M | 9 % | 90 % | 121k |
| scribe | 🟢 haiku | 20 | 0 | 0 | 7.36M | 7 % | 73 % | 146k |
| outline | 🟢 haiku | 78 | 0 | 0 | 4.79M | 4 % | 52 % | 60k |
| runner | 🟢 haiku | 75 | 0 | 0 | 4.65M | 4 % | 52 % | 31k |
| integrate | 🟢 haiku | 67 | 0 | 0 | 4.13M | 4 % | 52 % | 60k |
| ticket-writer | 🔵 sonnet | 11 | 0 | 0 | 3.30M | 3 % | 80 % | 110k |
| explainer | 🔵 sonnet | 8 | 0 | 0 | 2.93M | 3 % | 84 % | 66k |
| verifier | 🟢 haiku | 26 | 0 | 0 | 2.16M | 2 % | 69 % | 64k |
| events | 🟢 haiku | 26 | 0 | 0 | 1.71M | 2 % | 54 % | 60k |
| timings | 🟢 haiku | 7 | 0 | 0 | 425k | 0 % | 53 % | 60k |
| integrator | 🔵 sonnet | 8 | 0 | 0 | 377k | 0 % | 50 % | 31k |
| event | 🟢 haiku | 4 | 0 | 0 | 241k | 0 % | 53 % | 60k |

- 🟡 **Fixed commands:** the six haiku kinds that only run a command (outline, runner, integrate, events, timings,
  event) made 257 of the 508 steps and spent 15.95M tokens (4.79M + 4.65M + 4.13M + 1.71M + 425k + 241k), 14 % of
  113.14M, at a cache hit of 52 % to 54 %. The outline alone is 78 steps: three per run, since
  [`ticket-run.js`](../../.claude/workflows/ticket-run.js) always reads the plan's outline in `OUTLINE_PARTS` slices,
  a split made for the source project's T1.44 and its 83 tasks, while P0's largest plan had 18 tasks (LV-P0-05, LV-P0-06).
- 🔵 The `integrator` kind runs on sonnet (8 steps, 377k) for `finish`, a fixed command TKT-7 gives to haiku; its
  share is too small to rank.

**By ticket:**

| Ticket | 🪙 Tokens | Tasks · waves | Verdict |
| --- | --- | --- | --- |
| T0.09 | 29.17M | 18 · 7 | 🔴 its 12 ❌ implementer steps add up to 7.88M (sum of their rows in `PROGRESS.md`) |
| T0.06 | 27.90M | 15 · 6 | 🔴 runs 1 to 3 superseded: 11.27M (2.89M + 2.34M + 6.04M) |
| T0.07 | 20.26M | 15 · 6 | 🔴 runs 1 to 3 superseded: 7.65M (1.56M + 1.39M + 4.70M) |
| T0.11 | 9.68M | 5 · 3 | 🟢 |
| T0.08 | 9.52M | 14 · 5 | 🟢 |
| T0.05 | 8.68M | 8 · 4 | 🟢 |
| T0.10 | 7.93M | 9 · 4 | 🟢 |

**The fixed cost of a step:** every session loads `CLAUDE.md` (4,496 bytes), `AGENT.md` (44,649 bytes) and
`.claude/rules/tickets.md` (11,291 bytes), 60,436 bytes in all, of which `AGENT.md` is 74 %; much of it is the source project's
text that its own header lists as not applying here (D21 keeps the copy verbatim). The first call of a step costs 28k
tokens at the smallest, 30k at the median of the tickets' medians and 113k at the largest, over 7 tickets. The
smallest step of a fixed-command kind is 60k (outline, integrate, events, timings, event) or 31k (runner,
integrator): a step that runs one command costs about two of those first calls (LV-P0-13).

**The coordinator** (`HARNESS-WORK-P0.md`): 28 main sessions and 1 helper agent, 4h15m33s active and 48.13M tokens,
of which the tickets' branch took 4h05m30s and 45.48M, 40 % of the phase's ticket tokens; harness branches 3m46s and
2.15M, the rest 6m16s and 503k. With the workflows' 113.14M, the phase cost 161.27M tokens. 🟡 What the coordinator's
45.48M went to (progress reports, hand fixes, re-plans) is **not known**: the report splits it by branch only
(LV-P0-08). The conventions pull requests #170 to #175 add up to 13,060 changed lines and only 3m46s of harness-branch
work is recorded: they were made by the main session in worktrees beside the main checkout, from a session started in
the source project's folder, whose transcripts sit under the source project's project, where the collector does not look.

## 🔁 Rework

| Measure | Value | Verdict |
| --- | --- | --- |
| ❌ Verify rounds failed / all | 6 / 22 | 🟡 T0.06 2/5, T0.07 2/5, T0.08 1/3, T0.11 1/3 |
| ❌ Check stops · environment stops | 0 · 0 | 🟢 |
| 🔁 Blocked rounds (files sent back, TKT-19) | 9 (11 files) | 🔴 T0.09 alone 7 (9 files) |
| ❌ Wave stops | 6 | 🔴 T0.05 2 and T0.08 1 on files no task owns, T0.09 3 on blocked and refused hand-offs |
| ❌ Stops on a file no task of the plan owns, outside the waves | 5 events (no collector column) | 🔴 T0.06 at 11:23 and 12:25, T0.07 at 11:20 and 12:18, T0.11 at 16:26 |
| 🔁 Retries | 8 | 🟡 T0.09 6, T0.06 1, T0.07 1 |
| ❌ Failed steps | 24 of 508 | 🟡 implementer 19 of 66, doc-writer 3 of 24, test-writer 2 of 64 |
| 🔁 Fix steps | 36 | 🟡 test-writer 18, implementer 9, doc-writer 9 |
| Review rounds full / confirm | 7 / 6 | 🟢 every ticket converged in one confirm round at most (TKT-12) |
| Blocking findings | 10 | 🟡 T0.08 3, T0.07 2, T0.09 2, T0.06 1, T0.10 1, T0.11 1 |
| Review stops | 0 | 🟢 |
| 🔁 Plan changes | 4 | 🟡 T0.06 2, T0.07 1, T0.09 1; plus the discard of T0.06's and T0.07's plans and code at 11:27 (D37) |
| 🔜 Follow-ups (harness) | 51 (1) | 🟢 none holds a merge (TKT-12) |
| Assumptions | 6 | 🟢 T0.06 3, T0.07 2, T0.05 1 |
| Evidence files | 81 | 🟢 |
| ❌ Pull requests with a failing check run | 4 of 8 (#160, #168, #177, #179) | 🔴 #168 and #179 needed fix commits after the push |

**What the events say:**

- **Files no task owns (eight stops).** Three of the six wave stops (T0.05 2, T0.08 1) and the five other stops read "... blocks K<nn> and
  no task of the plan owns it, plan change needed" or "Stopped: a fixer blocked, or a hand-off refused as a whole, by
  a file no task of the approved plan owns". The files: `pyproject.toml` (T0.05 K07, T0.06 K01, T0.07 K02),
  `uv.lock` (T0.05 K07), `tests/conventions/scanners/logs/logger_argument_scanner.py` (T0.05 K06, fixed by PR #167,
  L-60), the `.graphify` graphs of `src/hscaffold` and `terminal` (T0.08 K13), `src/hscaffold/registry/` and
  `src/hscaffold/models/registry/` (T0.06 review), `src/hscaffold/README.md` (T0.07 review), `README.md` (T0.11
  verify, three fixers). In T0.10 the same kind of file did not stop the run: "Fixer added
  .github/workflows/.graphify/graph.svg to K09" (LV-P0-02).
- **T0.09's refused hand-off.** Wave 4 and 5 sent the test-writers' `conftest.py` files back to their owners (K14
  failed three times); in wave 6, "hand-off of K16 refused as a whole, out of its scope", twice, for 42 snapshot files
  that were K17's, which dropped K16's fix of `progress_tracker.py` with them. The main session applied that part by
  hand at 14:16 (`002-K16.patch`) (LV-P0-03).
- **Verify failures.** T0.06 and T0.07 met two `test_enums.py` files that pytest could not both collect (L-62, PR
  #172); T0.07's first verify had 5 failures and T0.06's 6, ending on mypy errors in their tests; T0.11's 4 failures
  ended on `pytest harness docs/manual/README.md`.
- **CI after the push.** #168 (T0.05) failed on 4 checks (macOS, Ubuntu and Windows, Python 3.11 and 3.14) and took
  a second commit, "T0.05: help tests read plain text on GitHub Actions too"; it stayed open 7h11m00s, the longest of
  the phase. #179 (T0.09) failed on 5 checks and took two more commits, "T0.09: plain help under GitHub Actions" and
  "T0.09: the byte test of the console pins its line ending". The same cause, help text under GitHub Actions, came
  back from T0.05 to T0.09, and no lesson records it (LV-P0-04). #177's failing check is a cancelled run
  (cancelled=1), and #160 predates the harness.

## 🧱 Harness gaps met during the phase

**Harness, CI and fix merges** of the phase's window (none after it: `git log --first-parent origin/develop` ends
with #182, T0.11). The collector lists no ticket waiting for any of them.

| PR | Merged | Files · lines | First commit to merge | What it closed | Rule · lesson |
| --- | --- | --- | --- | --- | --- |
| [#166](https://github.com/gpbcom/harness-scaffold/pull/166) | 2026-12-04 00:46 | 4 · 38 | 4m00s | A prerequisite whose issue is closed lets its ticket start | TKT-23 · [L-59](LESSONS.md#l-59) |
| [#167](https://github.com/gpbcom/harness-scaffold/pull/167) | 2026-12-04 01:18 | 5 · 64 | 5m00s | A command class may take its logger as `AGENT.md` says (stopped T0.05's K06) | TKT-33 · [L-60](LESSONS.md#l-60) |
| [#170](https://github.com/gpbcom/harness-scaffold/pull/170) | 2026-12-04 10:43 | 34 · 6727 | 3m00s | The source project's runnables, generic bases and boxed banners (D36), after the owner's review of T0.08 | TKT-33 · [L-61](LESSONS.md#l-61) |
| [#171](https://github.com/gpbcom/harness-scaffold/pull/171) | 2026-12-04 11:10 | 5 · 15 | 3m00s | A domain's `exceptions/` folder is exempt from the entity-folder rule | TKT-33 · no lesson |
| [#172](https://github.com/gpbcom/harness-scaffold/pull/172) | 2026-12-04 11:28 | 5 · 40 | 4m00s | pytest imports test files by path, as in the source project | TKT-22 · [L-62](LESSONS.md#l-62) |
| [#173](https://github.com/gpbcom/harness-scaffold/pull/173) | 2026-12-04 11:39 | 43 · 6160 | 3m00s | Pydantic models in `src/hscaffold/models/`, in layers, no class methods (D37) | TKT-33 · no lesson (a decision) |
| [#174](https://github.com/gpbcom/harness-scaffold/pull/174) | 2026-12-04 12:04 | 5 · 39 | 3m00s | ruff lets a model validator take `cls` without `@classmethod` | TKT-22 · [L-63](LESSONS.md#l-63) |
| [#175](https://github.com/gpbcom/harness-scaffold/pull/175) | 2026-12-04 12:20 | 6 · 79 | 4m00s | The two method banners are the only banners | TKT-33 · [L-64](LESSONS.md#l-64) |
| [#180](https://github.com/gpbcom/harness-scaffold/pull/180) | 2026-12-04 14:59 | 7 · 110 | 3m00s | Pilots use the one definition of done | TKT-23 · [L-65](LESSONS.md#l-65) |

Each merged 3 to 5 minutes after its first commit, and the collector counts no ticket waiting for one. What they cost
the tickets is in the runs: #170 to #175 changed the conventions while T0.06 and T0.07 were being planned and run, and
their superseded runs (45m46s and 14.47M tokens for the D37 discard alone) are the price. Six of the nine are
conventions changes, 13,084 changed lines in all (64 + 6727 + 15 + 6160 + 39 + 79), the ones a phase of
code shaped like the source project's meets first (LV-P0-01). D38, kebab-case data names, came by a specifications pull request,
#176, and was applied to T0.06 and T0.07 by hand at 12:33.

**Lessons of `docs/tickets/LESSONS.md` dated in the phase's window** (2026-12-04, `lessons.py list`):

| Lesson | Problem | Status | Seen |
| --- | --- | --- | --- |
| [L-59](LESSONS.md#l-59) | The start rule ignored a prerequisite closed on GitHub | 🟢 Closed (#166) | T0.05 |
| [L-60](LESSONS.md#l-60) | Two convention rules refused every command class that logs | 🟢 Closed (#167) | T0.05 |
| [L-61](LESSONS.md#l-61) | Agents wrote dashed banners and passed loggers down | 🟢 Closed (#170) | T0.08 |
| [L-62](LESSONS.md#l-62) | Two `test_enums.py` files could not both be collected | 🟢 Closed (#172) | T0.06, T0.07 verify |
| [L-63](LESSONS.md#l-63) | A model validator without `@classmethod` failed ruff | 🟢 Closed (#174) | T0.06 re-plan |
| [L-64](LESSONS.md#l-64) | A Validators banner spread into every model of T0.06 | 🟢 Closed (#175) | T0.06 run |
| [L-65](LESSONS.md#l-65) | `roadmap_gantt.py pilots` lists pilots that are already merged | 🟢 Closed (#180) | `/issue-run T0.09 T0.10 T0.11` |

Every lesson of the window is closed with a test. Still 🔴 open or 🟡 worked around from earlier windows, and ranked
below: [L-48](LESSONS.md#l-48), [L-49](LESSONS.md#l-49), [L-50](LESSONS.md#l-50), [L-51](LESSONS.md#l-51),
[L-54](LESSONS.md#l-54) and [L-57](LESSONS.md#l-57). Two gaps met in P0 have no lesson yet: the files no task owns
(eight stops) and the help text that differs under GitHub Actions (#168, #179).

## 👤 The person's load

| Measure | Value | Verdict |
| --- | --- | --- |
| Plan waits | 3h45m00s over 7 tickets | 🟡 T0.07 1h24m00s and T0.06 1h16m00s, while the conventions PRs and the re-plans ran; the others 6m00s to 19m00s |
| Code-review waits | 2h50m00s over 7 tickets | 🟡 T0.05 1h00m00s, T0.10 43m00s, T0.11 38m00s; the others 4m00s to 10m00s |
| Code review time (the person's) | **not known** | 🟡 no `Code review started` or `ended` event (`progress.py review`, TKT-18) was written for any ticket (LV-P0-09) |
| Person actions (events by 👤 or the coordinator) | 5 | 🟡 T0.05 2, T0.08 3 |
| Plan changes | 4 | 🟡 |
| Hand fixes by the main session | 3 events | 🟡 T0.06 and T0.07 at 12:33 (banners, kebab-case per D38, the shared README), T0.09 at 14:16 (the refused hand-off's fix) |
| Decisions taken during the phase | D37, D38 | 🟡 D37 discarded T0.06's and T0.07's first code; D38 led to a hand fix |
| Waits for the ticket or the harness | 0 / 0 | 🟢 |
| Pull requests merged outside `automerge.yml` | 1 harness-era: #181 (T0.10), labelled `needs-person` | 🟢 by design: it changes `.github/workflows/`, which GitHub lets only a person merge (TKT-15); #160 and #164 predate the harness |
| Pushes approved | 7 of 7 | 🟢 |

The person's review found what no check did: in T0.08's code review (10:17) the dashed banners and the loggers passed
down (L-61), and in T0.06's and T0.07's runs the third banner (L-64) and the data names (D38). Each became a
convention test during the phase.

## 🎛️ Levers to improve the harness

Ranked by priority, then by the size of their evidence. No harness merge came after the phase (#182 is the last
first-parent merge of `origin/develop`), so no lever below is closed yet; the gaps closed during the phase are listed
above with their pull requests.

| ID | Lever | Evidence (numbers and files) | Expected gain | Cost | Rule or file to change | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| LV-P0-01 | Before P1, go through the rules `AGENT.md` keeps "by review" and the clean fixture: give each rule that applies here its scanner and broken fixture, or say it does not apply, so that conventions stop changing under running tickets | Six conventions PRs during the phase (#167, #170, #171, #173, #174, #175); lessons L-60, L-61, L-63, L-64 all "no convention test checked ..."; T0.06 and T0.07 planned three times, 11 planner steps for 7 tickets, Plan = 1h43m12s, a third of agent time; D37 discard 45m46s and 14.47M tokens ([T0.06](T0.06/PROGRESS.md), [T0.07](T0.07/PROGRESS.md)) | 🔁 up to 2 re-plans per affected ticket · ⏱️ up to 45m46s · 🪙 up to 14.47M per phase like P0 | M | `AGENT.md` header list, `tests/conventions/`, TKT-33 | 🔴 |
| LV-P0-02 | Give every plan an owner for the shared files a ticket touches (`pyproject.toml`, `uv.lock`, the READMEs and their graphs): the planner names one task for them, `check_plan.py` refuses a plan that adds a dependency or a package with no owner, and a fixer may take an unowned shared file as T0.10's K09 did | 3 wave stops (T0.05 2, T0.08 1) + 5 "no task of the approved plan owns" stops (T0.06 2, T0.07 2, T0.11 1); 38 runs for 7 tickets (5.4 each); 11h29m35s between runs | 🔁 up to 8 stops and their re-runs · ⏱️ part of the 11h29m35s between runs, **not known** how much | M | [`planner.md`](../../.claude/agents/planner.md), [`check_plan.py`](../../.claude/skills/ticket/scripts/check_plan.py), [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-4, TKT-19 | 🔴 |
| LV-P0-03 | `ticket_tree.py integrate` keeps the in-scope part of a hand-off and drops only the files out of its scope, with an event, instead of refusing the whole hand-off | T0.09: K16 refused as a whole twice for 42 snapshots of K17, its `progress_tracker.py` fix lost and applied by hand at 14:16; 7 blocked rounds (9 files), 6 retries, 3 wave stops, 12 ❌ implementer steps = 7.88M of its 29.17M | 🔁 2 wave stops · 🪙 up to 7.88M · ⏱️ **not known** | S | [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-5, TKT-19 | 🔴 |
| LV-P0-04 | Run the ticket checks under CI's conditions for terminal output (the `GITHUB_ACTIONS` environment, no terminal, the line endings of Windows) and record the gap as a lesson | #168: 4 failing checks, a fix commit, open 7h11m00s; #179: 5 failing checks, 2 fix commits; the same cause (help text under GitHub Actions) in T0.05 and T0.09; no lesson in `LESSONS.md` | 🔁 3 fix commits · ⏱️ up to 7h11m00s of an open pull request | S | [`checks.py`](../../.claude/scripts/tickets/checks.py), `tests/` fixtures, TKT-6, TKT-22 | 🟡 |
| LV-P0-05 | Size the outline's slices by the plan: one `plan.py outline` call below a task count, `OUTLINE_PARTS` only for large plans | outline: 78 steps, 4.79M tokens, 52 % cache hit; three per run; P0's largest plan 18 tasks against T1.44's 83 that set the split | 🪙 about 3.19M per phase like P0 (52 of 78 steps at 61k) · ⏱️ small | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js) `OUTLINE_PARTS`, `plan.py outline`, TKT-7 | 🟡 |
| LV-P0-06 | Run more fixed commands in one runner step, as TKT-7 asks of each gate: `integrate` and `events` of a wave together, `timings` and `event` with the finish | runner 75, integrate 67, events 26, timings 7, event 4 steps = 11.16M tokens; smallest step 60k against a 28k first call | 🪙 up to 11.16M, **not known** how much · ⏱️ small | M | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`ticket-plan.js`](../../.claude/workflows/ticket-plan.js), [`runner.md`](../../.claude/agents/runner.md), TKT-7 | 🟡 |
| LV-P0-07 | Bring `develop` into `feature/tickets` as soon as a harness or specification merge lands, so planners and workers see it (L-49, 🟡 worked around) | [L-49](LESSONS.md#l-49); T0.05 01:19 "the shared branch follows develop" after #167; T0.06 and T0.07 re-planned "after the conventions PR"; 9 harness merges and #176 during the phase | 🔁 **not known** · ⏱️ part of the 3h45m00s of plan waits | M | [`tickets.py`](../../.claude/scripts/tickets/tickets.py) `sync`, [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py), TKT-25 | 🟡 |
| LV-P0-08 | Split the coordinator's tokens by activity (progress relays, hand fixes, plan changes, re-runs), not only by branch | 4h05m30s and 45.48M tokens on the tickets' branch, 40 % of the phase's ticket tokens; 28 main sessions; cause **not known** ([`HARNESS-WORK-P0.md`](HARNESS-WORK-P0.md)) | 🪙 **not known** until measured | M | [`progress.py`](../../.claude/scripts/reports/progress.py) `coordinator`, TKT-9, TKT-30 | 🟡 |
| LV-P0-09 | Record the person's code review: the run that writes `Awaiting code review` prints the `progress.py review` command, and the next run writes its end | Code review (person) **not known** for 7 of 7; code-review waits 2h50m00s over 7 | 👤 the person's load becomes measured | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), [`progress.py`](../../.claude/scripts/reports/progress.py), TKT-18, TKT-10 | 🟡 |
| LV-P0-10 | Let a plan's PLAN.md be written by `plan.py` from the planner's graph rather than copied by the scribe | scribe: 20 steps, 28m48s, 7.36M tokens, 563k output; Write = 28m35s; T0.06's two scribe steps 3m29s and 3m52s, 1.15M and 1.09M | ⏱️ up to 28m35s · 🪙 up to 7.36M, **not known** how much | M | [`scribe.md`](../../.claude/agents/scribe.md), [`ticket-plan.js`](../../.claude/workflows/ticket-plan.js), `plan.py`, TKT-3 | 🟢 |
| LV-P0-11 | Let the collector close the window with the merges of tickets that have no timings, count runs per ticket over the tickets that ran, count the "no task owns" stops and tell a cancelled check from a failed one | Wall time and last merge **not known** (T0.01 to T0.04 have no `PROGRESS.md`); runs per ticket 3.5 against 5.4 for the 7 that ran; 5 stops in no column; #177 listed as failing with cancelled=1 | 📊 the next report's figures | S | [`phase_collector.py`](../../.claude/scripts/bootstrap_harness/reports/efficiency/collect/phase_collector.py), TKT-30 | 🟢 |
| LV-P0-12 | Calibrate the ticket graph's estimates from P0's measures | 7 × 34m12s = 3h59m24s estimated against 5h10m56s; ratios 0.7 to 2.6 | ⏱️ better schedules, no direct gain | S | `phases/gantt/ticket-graph.json`, [`roadmap_gantt.py`](../../.claude/scripts/reports/roadmap_gantt.py) | 🟢 |
| LV-P0-13 | Measure what the instruction files cost the agents that write no code, and see whether they can start without `AGENT.md` (D21 keeps it verbatim) | 60,436 bytes loaded by every session, `AGENT.md` 44,649; first call 28k at the smallest; fixed-command steps 31k to 60k | 🪙 **not known** | M | `CLAUDE.md`, `.claude/agents/*.md`, TKT-7 | 🟢 |
| LV-P0-14 | Start CI on `develop` after an automerge merge (`workflow_run` or another token) (L-54, 🔴 open) | [L-54](LESSONS.md#l-54); no P0 event cites it; Harness-Scaffold has no images or Playwright yet, so nothing missed is known | 🔁 **not known** | M | `.github/workflows/automerge.yml`, TKT-15, TKT-26 | 🟢 |
| LV-P0-15 | Redraw every graph when the drawer changes, in the same change (L-57, 🟡 worked around) | [L-57](LESSONS.md#l-57); T0.08 K13 stopped on the `.graphify` graphs of `src/hscaffold` and `terminal`, redrawn at 10:01 | 🔁 up to 1 stop | S | `readmes.py`, TKT-29 | 🟢 |
| LV-P0-16 | Give each agent a scratch sub-folder of its own in its brief, by the workflow rather than by habit (L-48, 🟡 worked around) | [L-48](LESSONS.md#l-48); no P0 event cites it | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-27 | 🟢 |
| LV-P0-17 | Tell a resumed session that its older process still runs (L-50, 🟡 worked around) | [L-50](LESSONS.md#l-50); 28 main sessions in P0; no P0 event cites it | 🔁 **not known** | M | `.claude/hooks/`, TKT-9 | 🟢 |
| LV-P0-18 | After a change to `.claude/workflows/` lands, launch runs by `scriptPath` without relying on habit (L-51, 🟡 worked around) | [L-51](LESSONS.md#l-51); no P0 event cites it | 🔁 **not known** | S | [`ticket-run.js`](../../.claude/workflows/ticket-run.js), TKT-11 | 🟢 |

**LV-P0-01 comes first** because P1 is the first phase of engine code beyond the skeleton, and every convention that
changed during P0 cost a ticket a plan or a run: six conventions PRs, four of the seven lessons of the window, three
plans each for T0.06 and T0.07. The next report should show no conventions PR during the phase, one planner step per
ticket, and a smaller Plan share of the agent time than 1h43m12s of 5h10m56s.

**LV-P0-02 comes next** because it stopped five of the seven tickets: eight stops, each needing the coordinator and a
new run, on files every ticket touches (`pyproject.toml`, `uv.lock`, READMEs). The next report should count no stop on
a file no task owns, and fewer than 5.4 runs per ticket that ran.

**LV-P0-03** fixes a loss, not only a cost: a refused hand-off dropped a correct fix with the files it should not have
held, and the main session had to apply it by hand. The next report should show no hand-off refused as a whole and no
hand fix of a refused patch.

## 📎 Data sources

- **Command:** `python3 .claude/scripts/reports/efficiency.py collect --phase P0` (and `--json`), run on 2026-12-04
  with `origin/develop` fetched; GitHub **known** (`gh` logged in). Run twice, with the same output.
- **Lessons:** `python3 .claude/scripts/reports/lessons.py list` and `docs/tickets/LESSONS.md` (read only).
- **Files read for causes:** `docs/tickets/T0.05/` to `docs/tickets/T0.11/` (`PROGRESS.md`: events, run headings and
  step rows; `REVIEW.md`), [`HARNESS-WORK-P0.md`](HARNESS-WORK-P0.md) (written by `progress.py coordinator --phase P0
  --write`), `.claude/workflows/ticket-run.js` (`OUTLINE_PARTS`), `.claude/agents/scribe.md`, the ticket graph
  `docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json` (sprints), the pull requests #168, #177, #179 and #181
  (`gh pr view`: commits, labels, merged by) and `git log --first-parent origin/develop`.
- **Figures computed here,** each naming its terms: the ratio of time between runs to agent time, the estimates' sum
  and ratios, the superseded runs of T0.06 and T0.07 (sums of their run headings and step rows), T0.09's 12 failed
  implementer steps (7.88M, the sum of their rows), the fixed-command kinds' steps and tokens, and the outline's
  saving (52 steps at the 61k average of 4.79M over 78).
- **Limits:** times are local; token figures are rounded (k, M) by the collector; the sum of overall ticket times and
  of time between runs adds tickets that overlap; T0.01 to T0.04 have no timings, so the phase's wall time is **not
  known**; money is **not known** (no price list). Every timing of P0 was written on 2026-12-04, after 2026-11-28, so
  the earlier double counting of tokens does not apply.

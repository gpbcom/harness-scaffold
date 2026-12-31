<div align="center">

# 🎛️ Harness efficiency: {{P<n>}} {{phase name}}

**How well the ticket harness delivered phase {{P<n>}}, where its time and tokens went, and the levers that would make
the next phase cheaper and faster.**

![Phase](https://img.shields.io/badge/phase-{{P<n>}}-475569) ![Tickets](https://img.shields.io/badge/tickets-{{merged}}%2F{{total}}%20merged-15803d) ![Tokens](https://img.shields.io/badge/tokens-{{tokens}}-6d28d9) ![Rule](https://img.shields.io/badge/rule-TKT--30-1d4ed8)

</div>

> [!NOTE]
> {{🟢, 🟡 or 🔴 verdict in one sentence.}} Written on {{date}} by the `harness-efficiency` skill from
> `python3 .claude/scripts/reports/efficiency.py collect --phase {{P<n>}}` (TKT-30). Every number below comes from
> that output; what it could not know is written as **not known** (TKT-8).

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

{{The phase table of the collector: tickets, wall time, busy time, agent time, time between runs, runs per ticket,
tokens, most tickets and runs at once, critical path; each row with a 🟢🟡🔴 verdict and why.}}

{{A Mermaid pie of the tokens by model.}}

## ⏱️ Where the time went

{{Per workflow phase, per agent kind, the slowest tickets, the critical path against the wall time, the estimates of
the ticket graph against the measured agent time.}}

### 🚦 Queues

{{The collector's Queues section: the time of each check over the timed verify runs, the waits for a heavy-work slot,
the hand-back hooks that gave up, the API throttle's waits, and the time from each plan's approval to its first build
run with what the start rule held it for.}}

## 🪙 Where the tokens went

{{Per model (with the cost tier of TKT-7), per agent kind, per ticket; the cache hit ratio; the fixed cost of a step
(the smallest step of each kind) against the instruction files every session loads.}}

## 🔁 Rework

{{Verify rounds and their failures, check and environment stops, blocked files sent back (TKT-19), retries, fix
steps, review rounds and blocking findings (TKT-12), review stops, plan changes, CI failures after the push.}}

## 🧱 Harness gaps met during the phase

{{Every harness, CI and fix merge of the phase's window and after it, with what it cost (files, lines, first commit to
merge, tickets that waited for it) and the rule it closed, and every lesson of `docs/tickets/LESSONS.md` dated in the
window (`lessons.py list`), with its ID and status.}}

## 👤 The person's load

{{Approvals, code reviews and their waits, plan changes, decisions and hand fixes, pull requests merged outside
automerge.yml.}}

## 🎛️ Levers to improve the harness

| ID | Lever | Evidence (numbers and files) | Expected gain | Cost | Rule or file to change | Priority |
| --- | --- | --- | --- | --- | --- | --- |
| {{LV-P<n>-01}} | {{what to change}} | {{numbers from the collector, with the files}} | {{⏱️ time · 🪙 tokens · 🔁 rework}} | {{S, M or L}} | {{TKT rule, script, agent}} | {{🔴, 🟡 or 🟢}} |

{{One short paragraph per 🔴 lever: why it comes first, and what to measure in the next phase's report.}}

## 📎 Data sources

{{The command run, the files read, the git reference, whether GitHub was known, and the limits: local times,
rounded token figures, the time between runs summed over tickets that overlap.}}

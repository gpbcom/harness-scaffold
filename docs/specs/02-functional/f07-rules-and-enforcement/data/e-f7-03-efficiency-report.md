🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F7-03 Efficiency report

# 🗃️ E-F7-03 Efficiency report

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

The efficiency report of one finished phase: where the harness spent time and tokens, the rework, the harness gaps met, the person's load and a ranked list of levers. The team needs it to improve the harness with evidence, and to measure the next phase against it.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `phase` | string | yes | The finished phase | `P3` |
| `status` | callout | yes | The report's status line | `Written from the facts of 2026-12-03` |
| `at-a-glance` | section | yes | Tickets, runs, time and tokens of the phase | 8 tickets |
| `time` | section | yes | Where the time went: agent time, waiting time, by workflow step | |
| `tokens` | section | yes | Tokens by model and agent kind, each call counted once | |
| `rework` | section | yes | Verify rounds, review rounds, blocking findings, stops | |
| `gaps` | section | yes | The harness gaps met during the phase, with the change that closed each | |
| `person-load` | section | yes | The person's review and decision time | |
| `levers` | table | yes | One row for each lever: `LV-P<n>-<nn>`, evidence, expected gain, cost (S, M or L), the rule or file to change, priority | `LV-P3-01` |
| `sources` | section | yes | The files and queries the figures come from | |

The sections are in this order (Proposed, from SimpleERP's report). Money is not computed: cost is given in tokens by model and tier, as the repository holds no price list.

## 🧬 Relations

Built from the ticket progress files and run journals ([E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)). Its levers become harness changes ([UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)). Each lever may name a rule ([E-F7-01](../../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)).

## ♻️ Lifecycle

Collected, written, checked, published. A lever is open until a harness change closes it. It then stays in the table, so that the next report can measure what it changed.

## 📍 Where it is stored

`<rules.efficiency.dir>/EFFICIENCY-P<n>.md` (Proposed), one for each phase, in the project scope. The collected facts are printed, and kept only as a `--json` output on request.

## 🛂 Format and validation

- Markdown, with the sections above in order, a status callout and at least one Mermaid chart (Proposed).
- Every number is found in the collected facts; what the facts do not hold is written "not known"; no placeholder is left.
- Every lever has an ID of its phase and a priority: before the next phase, during it, or when convenient.
- `hscaffold rule efficiency check --phase <P>` prints each finding with its section and line.

## 🔗 Used by

[UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), [UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md), [BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md).

## ❓ Open questions

[Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (cost limits of agent runs).

---

⬅️ [E-F7-02 Enforcer](e-f7-02-enforcer.md) · ⬆️ [Up](README.md) · ➡️ [E-F7-04 Rule pack](e-f7-04-rule-pack.md)

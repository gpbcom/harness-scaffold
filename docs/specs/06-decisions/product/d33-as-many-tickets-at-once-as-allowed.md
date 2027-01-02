🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D33 As many tickets at once as allowed, the cap set by the team

# 📜 D33 As many tickets at once as allowed, the cap set by the team

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

[Q2](../../07-questions/q2-dates-and-pace-of-the-roadmap.md) asked when the roadmap starts, how long a sprint is and how many tickets run at once. The phase pages held two-week sprints waiting for dates.

## ⚖️ Options

- Two-week sprints from the day the specifications are approved, at the pace the source project's harness reached.
- Phases without dates, ordered only.

## 🔑 Choice

The owner answered: "As many ticket as possible, customizable." As many tickets run at once as the start rule ([BR-F5-08](../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)) and the machine's limits ([BR-F5-09](../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)) allow, and the team can cap it. This holds for Harness-Scaffold's own roadmap and for every project that uses it.

## 🖋️ Decided by

The owner, on 2026-12-03, answering Q2.

## 🌱 Consequences

- Amended by [D48](d48-each-ticket-names-its-real-prerequisites.md) on 2026-12-11: a sprint groups tickets for reading, and a ticket's prerequisites are the tickets that build what it uses, not the sprint before.
- Amended by [D52](d52-tickets-that-share-only-mergeable-files-run-at-once.md) on 2026-12-15: two tickets that share only mergeable files run at once.
- A sprint is an ordering group of tickets, with no fixed length and no dates: a ticket starts as soon as the start rule allows it, whatever its sprint, and a phase ends when its last ticket is merged (Proposed reading of the answer).
- A new key, `tickets.max_running` (Proposed), caps the tickets running at once in a project; by default it is unset, so only the start rule and the limits `orchestrator.max_agents`, `orchestrator.max_cpu_percent`, `orchestrator.max_memory_percent` and `orchestrator.heavy_slots` hold ([REQ-T06-08](../../03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)). Each can be set in `harness.yaml`, and narrowed in a person's own settings ([E-F9-05](../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)).
- The phase pages say so in place of the two-week sprints.

## 🔗 Related

[F5 Tickets](../../02-functional/f05-tickets/README.md), [T6 Orchestrator](../../03-technical/t06-orchestrator/README.md), [the roadmap](../../00-vision/roadmap/README.md)

---

⬅️ [D32 A colourised terminal with icons](d32-colourised-terminal-with-icons.md) · ⬆️ [Up](README.md) · ➡️ [D39 The toolchain of each language pack is chosen in the wizard](d39-toolchain-chosen-per-pack-in-the-wizard.md)

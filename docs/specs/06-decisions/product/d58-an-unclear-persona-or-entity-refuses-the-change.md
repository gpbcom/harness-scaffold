🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D58 An unclear persona or entity refuses the change

# 📜 D58 An unclear persona or entity refuses the change

**Status:** ✅ decided by the owner on 2026-12-22

**Built:** ⬜ not yet: `specs.checks`.

## 🗺️ Context

The owner asked, on 2026-12-22, for two checks of the specifications: every persona and every entity is used by a use case or a business rule ([BR-F4-13](../../02-functional/f04-specifications/business-rules/br-f4-13-every-persona-and-every-entity-is-used.md)), and two pages never describe one persona or one entity ([BR-F4-14](../../02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md)). Under [D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), a new check only asks and never changes an exit code, so a finding nobody answers would pass. Asked whether these two checks should refuse the change or only ask, the owner answered: "Do both, if the answer is not clear, refuse the change."

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Ask first, and refuse the change while the answer is not clear** | A persona or an entity nobody uses, or two names for one thing, never reaches the development branch unanswered. A project that upgrades can see `spec check` fail on pages that passed before, until each finding is answered once |
| Only ask, as the other semantic checks do ([BR-F4-08](../../02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)) | No surprise after an upgrade, but a finding nobody answers is never enforced |
| Refuse at once, with no question | Strict, but the person never gets the options, and "keep it as it is" can never be chosen |

## 🔑 Choice

**The persona and entity usage check and the duplicate check ask first, and refuse the change while the answer is not clear.** It is the second deliberate exception to [D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), after [D44](d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md).

1. **Each finding is first a clarification question**, the engine's usual one ([BR-F11-04](../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)): its options, the recommended one first, and the answer recorded ([E-F4-06](../../02-functional/f04-specifications/data/e-f4-06-clarification-question.md)).
2. **An answer is clear when it picks one of the options**: cite the page where it is used, remove it, or keep it as it is; merge the two pages, keep both and say how they differ, or record one name as an alias. "Keep it as it is" and "they differ" are clear answers. An answer is applied only with the person's approval ([BR-F3-08](../../02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
3. **An answer is not clear when no option is picked**: the question is skipped, the free answer picks none of the options, or there is no terminal and no answer was recorded by an earlier run. That finding **refuses the change**: it is a failure of the report, not a warning, and `hscaffold spec check` exits `1`, as for a structural failure.
4. **With no terminal (CI, a hook, a script), nothing waits**: an answer recorded earlier is used, and a finding with none fails the check. The failure line names the page, the question and the command that asks it in a terminal.
5. **An agent never answers for the person.** An agent may clear a candidate pair of [BR-F4-14](../../02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md) before it becomes a question, but it never picks an option.

## 🖋️ Decided by

The owner, on 2026-12-22, answering "Do both, if the answer is not clear, refuse the change." when asked whether the two checks should refuse the change or only ask.

## 🌱 Consequences

- A project whose pages passed `spec check` before can see it fail after an upgrade, once per page or pair nobody has answered about. Each recorded answer ends that finding until a page concerned changes.
- The two checks can still be switched off in `specs.checks` (Proposed), which is today's behaviour.
- The other semantic checks are unchanged: they only ask ([BR-F4-08](../../02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## 🔗 Related

[BR-F4-13](../../02-functional/f04-specifications/business-rules/br-f4-13-every-persona-and-every-entity-is-used.md), [BR-F4-14](../../02-functional/f04-specifications/business-rules/br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md), [UC-F4-12](../../02-functional/f04-specifications/use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md), [BR-F4-08](../../02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

---

⬅️ [D57 Code graphs are drawn only when a phase ends](d57-code-graphs-are-drawn-only-when-a-phase-ends.md) · ⬆️ [Up](README.md) · ➡️ [D60 Claude Desktop and ChatGPT Desktop](d60-claude-desktop-and-chatgpt-desktop.md)

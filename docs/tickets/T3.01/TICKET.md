# 🎫 T3.01: Rule index, rule pages and enforcement registry

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.01](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.1 Rules and enforcement](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the rule index, pages and enforcement registry, the rules rendered for each tool, the hooks and the byte budget, rules in any language with their proofs, rule packs, the common layer for any AI coding tool

## 🔭 What it delivers

- The rule of E-F7-01 as an index entry and a page with its Rule, Why and Check parts, written by `hscaffold rule new` (name Proposed), as [UC-F7-01](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md) states, in `src/hscaffold/modules/rules/indexes/`.
- The enforcer of E-F7-02 in a registry, written by `hscaffold rule enforce` (name Proposed), as [UC-F7-02](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md) states, in `src/hscaffold/modules/rules/registries/`.
- `hscaffold rule check` and its rules check report, as [S-F7-01](../../specs/02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md) shows it, in `src/hscaffold/modules/rules/checks/`: it exits non-zero on a rule with no enforcer, on one whose only enforcer is an agent's reading, on an index entry with no page and on a page not in the index, and each case names the rule.
- The steps that close a harness gap (the fix, a test that fails without it, the rule with its enforcers), as [UC-F7-05](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md) and [FL-F7-01](../../specs/02-functional/f07-rules-and-enforcement/flows/fl-f7-01-from-a-gap-to-an-enforced-rule.md) state.
- The Pydantic models of the rule and the enforcer in `src/hscaffold/models/rules/`, and the Typer command class `src/hscaffold/commands/rule.py` that calls the modules, as the [repository layout](../../specs/03-technical/repository-layout.md) places them.
- The tests in `tests/modules/rules/indexes/`, `tests/modules/rules/registries/` and `tests/modules/rules/checks/`.

## 📚 Features, use cases and business rules

- [📝 UC-F7-01 Write a rule with its page and index entry](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)
- [📝 UC-F7-02 Name the enforcers of a rule](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md)
- [📝 UC-F7-05 Close a harness gap](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)
- [🔀 FL-F7-01 From a gap to an enforced rule](../../specs/02-functional/f07-rules-and-enforcement/flows/fl-f7-01-from-a-gap-to-an-enforced-rule.md)
- [📏 BR-F7-01 Every rule has an enforcer that is not only an agent's reading](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)
- [🗃️ E-F7-01 Rule](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)
- [🗃️ E-F7-02 Enforcer](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)
- [📜 D21 Harness-Scaffold's own code follows the source project's AGENT.md](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md): the index, the pages and the registry take the shape of the source project's rules index, pages and `enforcement.json`.
- [📜 D37 Pydantic models in one models package, in layers, with no class methods](../../specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): the rule and enforcer models.

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/modules/rules/` holds the rules and enforcement (F7), `commands/` holds one Typer command class per command, `rule` among them, and the command classes hold no logic.
- [📌 REQ-T01-06 The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md): one class per file, at most five Python files per folder, models in `src/hscaffold/models/`.
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md): a `rule` command run again on the same input changes nothing.

## 🖥️ Screens touched

- ➖ No screen: the rules check report S-F7-01 is the text `hscaffold rule check` prints in the terminal, not a screen page this ticket builds.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): the rule registry check of 200 rules takes under 2 seconds (NFR-PERF-02, Proposed).
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a write of the index, a page or the registry is whole or not at all, and a second run changes nothing (NFR-REL-01, NFR-REL-03).

## ☑️ Acceptance criteria

1. **Given** a rule with no registry entry, **when** `hscaffold rule check` runs, **then** it exits non-zero and names the rule as unenforced. ([📏 BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [📝 UC-F7-02](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md))
2. **Given** a rule whose only enforcer is of kind `agent`, **when** the check runs, **then** it exits non-zero and names the rule as "reading only". ([📏 BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [📝 UC-F7-02](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md))
3. **Given** an index entry with no page, and a page that no entry lists, **when** the check runs, **then** it exits non-zero and names each rule. ([📏 BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [📝 UC-F7-01](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md))
4. **Given** an enforcer whose path was deleted, or a registry entry for a rule that is not in the index, **when** the check runs, **then** it exits non-zero and names the rule and the path or the entry. ([📏 BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [📝 UC-F7-02](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md))
5. **Given** a rule `RULE-3` and a `test` enforcer whose file exists, **when** the person registers it with `hscaffold rule enforce`, **then** `hscaffold rule check` passes for `RULE-3`. ([📏 BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [📝 UC-F7-02](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md))
6. **Given** an index of 12 rules, **when** the person runs `hscaffold rule new` with a one-line statement, **then** the index holds a thirteenth entry with the next free ID, a page with the headings Rule, Why and Check exists, and the ID of a retired rule is not reused. ([📏 BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [📝 UC-F7-01](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md))
7. **Given** a statement longer than the limit, or a page that already exists for the next ID, **when** `hscaffold rule new` runs, **then** it exits non-zero, names the limit or the page and writes no file. ([📏 BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [📝 UC-F7-01](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md))
8. **Given** a change that holds a fix and a rule but no test, or a new test that passes before the fix, **when** the gap-to-rule steps are checked, **then** the change is refused and the missing or non-proving test is named. ([📏 BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [📝 UC-F7-05](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md))
9. **Given** a project whose rules are all enforced, **when** `hscaffold rule check` runs, **then** it prints the report of S-F7-01 and exits 0, and a second run changes no file. ([📏 BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [📝 UC-F7-02](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md))

## 🚫 Out of scope

- Rules rendered into each AI coding tool's instruction file, see [T3.02](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- Hooks that format and check edited files, see [T3.03](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The byte budget and its measure, see [T3.04](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The enforcer kinds `command`, `pattern`, `review` and their examples, see [T3.23](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), and `structure`, see [T3.24](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- A rule added from the chat, see [T3.25](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), and rule packs, see [T3.26](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The efficiency report of a phase, see [T5.12](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 🧐 Assumptions

- The names `hscaffold rule new`, `hscaffold rule enforce`, `hscaffold rule check`, the registry file and the `rules.*` keys of `harness.yaml` are Proposed in the specifications and in the roadmap row; this ticket fixes them as written there, to be confirmed by the owner.
- Only the six enforcer kinds of UC-F7-02 (`test`, `script`, `hook`, `workflow`, `ci`, `agent`) are built; the four other kinds of E-F7-02 are T3.23 and T3.24.
- The byte budget lines of S-F7-01 and the `ASK`, `WARN` verdicts of rules with examples or a warning severity belong to T3.04, T3.23 and T3.26; this ticket prints the rules, index and enforcer findings only.
- The step "the test fails without the fix" of UC-F7-05 is Proposed there; it is built as a check the person or the done check can call, not run on its own.
- The roadmap row gives no exit code for an unreadable registry; S-F7-01 gives 2 (Proposed) and that is taken.
- The screen page S-F7-01 has an ID the screen check cannot read (`s-f7-01` under `f07`), so it is linked in "What it delivers" and the screens section says no screen is built, as the report is terminal output.
- The performance and reliability figures are Proposed in their pages and are kept as targets only.

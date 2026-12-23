# 🎫 T3.23: Rules in any language: rule files, enforcer kinds and their examples

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.23](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.1 Rules and enforcement](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the rule index, pages and enforcement registry, the rules rendered for each tool, the hooks and the byte budget, rules in any language with their proofs, rule packs, the common layer for any AI coding tool

## 🔭 What it delivers

- Rules as data in any language, with the enforcer kinds `command`, `pattern`, `test` and `review` beside today's, in `src/hscaffold/module/rule/enforcer/` and `src/hscaffold/model/rule/enforcer/`, as [D45](../../specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md) decides and [BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md) states.
- The rule's `scope` and `severity` and the enforcer's fields, as [E-F7-01](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) and [E-F7-02](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) list them.
- The proof of each rule on its examples: its enforcer fails on its broken example, naming the file, and passes on its clean one, as [BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md) states.
- A `review` enforcer never alone, as [BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md) states.
- A rule with no examples reported by `hscaffold rule check` as a clarification question, its exit code unchanged ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The tests in `tests/module/rule/enforcer/`.

## 📚 Features, use cases and business rules

- [📏 BR-F7-07 A project's own rules come in any language](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)
- [📏 BR-F7-06 Every rule proves itself on its examples](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)
- [📏 BR-F7-01 Every rule has an enforcer that is not only an agent's reading](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)
- [🗃️ E-F7-01 Rule](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)
- [🗃️ E-F7-02 Enforcer](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)
- [📝 UC-F7-03 Run the convention tests of the language packs](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md)
- [📜 D45 Rules in any language, and rule packs](../../specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places `module/rule/` for rules, enforcement and hooks.
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): the pack's tools, which the `command` and `test` kinds run.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds modules and models, and the rules check report screen is built by T3.01.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** a rule of each kind `command`, `pattern`, `test` and `review` with its examples, **when** its enforcer runs on the broken example, **then** it fails and names the file. ([📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [📝 UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md))
2. **Given** the same rules, **when** each enforcer runs on its clean example, **then** it passes. ([📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [📝 UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md))
3. **Given** an enforcer that passes on its broken example or fails on its clean one, **when** the rules are checked, **then** the rule is listed as not proving itself, naming the file wrongly flagged where there is one. ([📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [📝 UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md))
4. **Given** a rule of today's format with no examples, **when** `hscaffold rule check` runs, **then** it asks the person whether to add examples as a clarification question and its exit code is unchanged. ([📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [📝 UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md))
5. **Given** a rule whose only enforcer is a `review`, **when** the rules are checked, **then** it is not a rule on its own. ([📏 BR-F7-01](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [📝 UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md))
6. **Given** the rules and enforcers of T3.01, **when** the new enforcer kinds are in place, **then** they give the same results as before. ([📏 BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md), [📝 UC-F7-03](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md))

## 🚫 Out of scope

- The enforcer kind `structure` and its syntax-tree engine, see [T3.24](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- A rule added from the chat, see [T3.25](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Rule packs, rules turned off with their reason and adoption backlogs, see [T3.26](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The rule index, pages and enforcement registry, see [T3.01](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).

## 🧐 Assumptions

- The format of a rule file (for example `rules/<name>.yaml`) and the registry keys are Proposed in E-F7-01 and E-F7-02, taken as written; none is invented here.
- How a `command` enforcer reads its findings (SARIF, JSON or a line pattern) is stated by BR-F7-07; the exact option names are not, and are left to the plan.
- A `review` enforcer has nothing to run, so it is proved only by its being accompanied by another enforcer (BR-F7-06 exceptions).
- The roadmap row names no use case; UC-F7-03 is linked because BR-F7-07 lists it under "Applies to".
- The BR-F7-06 and BR-F7-07 pages are still Proposed and wait for the owner's confirmation of their "(Proposed)" items.

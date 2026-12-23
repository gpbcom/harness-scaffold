# 🎫 T3.24: Structural rules through a multi-language syntax-tree engine

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.24](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates: checks, retro-specs, mock-ups and screenshots
- **Epic:** [E3.1 Rules and enforcement](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the rule index, pages and enforcement registry, the rules rendered for each tool, the hooks and the byte budget, rules in any language with their proofs, rule packs, the common layer for any AI coding tool

## 🔭 What it delivers

- The enforcer kind `structure`: rules written against the syntax tree of a language, run by a multi-language syntax-tree engine, in `src/hscaffold/module/rule/structure/` with its tests in `tests/module/rule/structure/`, as [BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md) states.
- The engine sits behind one interface, since its choice waits for [Q15](../../specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md), and the choice made is recorded as an assumption.
- A `structure` rule fails naming the file on its broken example and passes on its clean one, in two languages, as [BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md) asks.

## 📚 Features, use cases and business rules

- [📏 BR-F7-07: A project's own rules come in any language](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)
- [📏 BR-F7-06: Every rule proves itself on its examples](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)
- [🗃️ E-F7-02: Enforcer](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)
- [🗃️ E-F7-01: Rule](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)
- [📜 D45: Rules in any language, and rule packs](../../specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T02-01: Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): `tree_languages()` (Proposed) lists the languages whose syntax trees the pack lets the `structure` rules query.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `module/rule/` holds rules and enforcement.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an engine module and its tests, no front end.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** a broken and a clean example in two languages, **when** a `structure` rule is run on each, **then** it fails on the broken one naming the file and passes on the clean one. ([📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [📏 BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md))
2. **Given** that [Q15](../../specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md) is unanswered, **when** the engine is used, **then** it is reached only through one interface and the choice made is recorded as an assumption. ([📏 BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md))
3. **Given** the other enforcer kinds and the rules of T3.01 and T3.23, **when** the tests run, **then** the existing tests pass as they are and today's behaviour is unchanged. ([📏 BR-F7-07](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md))

## 🚫 Out of scope

- The enforcer kinds `command`, `pattern`, `test` and `review` and the proof of each rule on its examples, see [T3.23](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- A rule added from the chat, see [T3.25](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Rule packs and backlogs, see [T3.26](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The generic language pack, see [T3.28](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).

## 🧐 Assumptions

- [❓ Q15](../../specs/07-questions/q15-syntax-tree-engine-of-structural-rules.md) is open: no engine is chosen by the specifications. The ticket puts the engine behind one interface and records the engine it picks as an assumption for the owner to confirm.
- The "two languages" of the broken and clean examples are not named by the roadmap. The most conservative choice is the two languages of the first packs, Python and TypeScript.
- The `structure` rule's query file format is not specified beyond "the query file" in E-F7-02. It is taken as defined by the chosen engine behind the interface, and recorded as Proposed.
- Prerequisite from the ticket graph: T3.23, which delivers the other enforcer kinds.

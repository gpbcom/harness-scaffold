# 🎫 T3.25: A rule added from the chat

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.25](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed length or dates: checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.1 Rules and enforcement](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the rule index, pages and enforcement registry, the rules rendered for each tool, the hooks and the byte budget, rules in any language with their proofs, rule packs, the common layer for any AI coding tool

## 🔭 What it delivers

- A skill, rendered for each AI coding tool, that drafts a rule with its enforcer and its examples from the person's words, as [📝 UC-F7-08: Add a rule from the chat](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md) describes (the skill `rule-add`).
- `hscaffold rule add` (Proposed name), which saves the drafted rule only once it proves itself on its broken and clean examples, as [📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md) states.
- The saved rule comes with its page and its index entry, and nothing is written before the person approves it.
- The code lives in `src/hscaffold/module/rule/draft/`, `src/hscaffold/command/rule.py` and `tests/module/rule/draft/`, in the layers of the [🏗️ repository layout](../../specs/03-technical/repository-layout.md).

## 📚 Features, use cases and business rules

- [📝 UC-F7-08: Add a rule from the chat](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md)
- [📏 BR-F7-01: Every rule has an enforcer that is not only an agent's reading](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)
- [📏 BR-F7-04: Rules are rendered for each AI coding tool](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)
- [📏 BR-F7-06: Every rule proves itself on its examples](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)
- [📏 BR-F7-07: A project's own rules come in any language](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)
- [📏 BR-F7-08: A new rule on existing code starts as a warning](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)
- [📜 D45: Rules in any language, and rule packs](../../specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)
- [📜 D40: Every harness command is a skill called from the chat](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md)

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the engine's layers, with the rules module in `module/rule/` (rules, enforcement, hooks, efficiency) and its command in `command/`.

## 🖥️ Screens touched

- ➖ No screen: the ticket adds a skill and a command, and the use case names only the terminal screen S-F7-01, built by T3.01.

## 📊 Budgets touched

- The ticket touches no budget: the roadmap row and the specifications give it no measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** a drafted rule that fails to prove itself on its examples, **when** `hscaffold rule add` runs, **then** the rule is not saved and the person is told why, naming the example and the file. ([📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [📝 UC-F7-08](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md))
2. **Given** a proved rule the person approved, **when** it is written, **then** it is saved with its page and its index entry, its enforcer is registered and `hscaffold rule check` passes. ([📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [📝 UC-F7-08](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md))
3. **Given** a draft the person has not approved, or no terminal and no `--yes`, **when** the preview has been shown, **then** nothing is written and the exit code is 1. ([📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [📝 UC-F7-08](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md))
4. **Given** an agent that passes `--yes`, **when** the command runs, **then** it is refused. ([📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [📝 UC-F7-08](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md))
5. **Given** a project whose code already breaks the new rule, **when** the rule is added, **then** it starts as a warning and its backlog lists the files. ([📏 BR-F7-08](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), [📝 UC-F7-08](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md))
6. **Given** the existing commands and tests, **when** this ticket is merged, **then** today's behaviour is unchanged and the existing tests pass as they are. ([📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [📝 UC-F7-08](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md))

## 🚫 Out of scope

- The enforcer kinds and the proof on examples inside `hscaffold rule check`, see [T3.23](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The kind `structure` and its syntax-tree engine, see [T3.24](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Rule packs, rules turned off with their reason and adoption backlogs, see [T3.26](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The rules rendered for each tool and the byte budget check, see [T3.02](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) and [T3.04](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).

## 🧐 Assumptions

- The name `hscaffold rule add`, the rule file format and the example folders are "(Proposed)" in UC-F7-08, still waiting for the owner's confirmation: they are taken as proposed.
- The ticket graph gives T2.11 and T3.23 as prerequisites; this ticket builds on the enforcer kinds of T3.23 and states nothing more about them.
- The roadmap gives no design page of `docs/technical/` for this ticket, so the repository layout stands as its technical page.
- The roadmap row gives no budget and no screen, so none is claimed.
- The attempts limit (three) comes from UC-F7-08's alternative flow 2 and is taken as the limit of the redraft loop.

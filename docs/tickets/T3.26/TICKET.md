# 🎫 T3.26: Rule packs, rules turned off with their reason, and adoption backlogs

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.26](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.1 Rules and enforcement](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the rule index, pages and enforcement registry, the rules rendered for each tool, the hooks and the byte budget, rules in any language with their proofs, rule packs, the common layer for any AI coding tool

## 🔭 What it delivers

- The rule packs a project chooses, kept in `rules.packs` (Proposed), in `src/hscaffold/module/rule/pack/` and `src/hscaffold/model/module/rule/pack/`, as [UC-F7-09](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md) describes and [E-F7-04](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md) lists.
- The language packs' rules staying on by default, with nothing asked of a project that chooses nothing, as [BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md) states.
- A pack rule turned off only with its reason: its page, entry and enforcer removed together and the reason recorded in the pack's `off` list, as [E-F7-04](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md) lists. Without a reason it is asked about, not refused.
- A new rule on existing code starting as a warning with a backlog of the files that break it, which only shrinks, the team turning the rule into an error when it chooses, as [BR-F7-08](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md) states.
- A pack added only after each of its rules proves itself on its examples, as [BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md) states, and pinned in the lock through the Git pack mechanism of [REQ-T01-07](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md).
- The tests in `tests/module/rule/pack/`.

## 📚 Features, use cases and business rules

- [📝 UC-F7-09 Choose the rule packs of a project](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md)
- [📏 BR-F7-08 A new rule on existing code starts as a warning](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)
- [🗃️ E-F7-04 Rule pack](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md)
- [📏 BR-F7-05 Language rules come from the language packs](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)
- [📏 BR-F7-06 Every rule proves itself on its examples](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)
- [🗃️ E-F7-01 Rule](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)
- [🗃️ E-F3-04 Pack pin and lock](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)
- [📜 D45 Rules in any language, and rule packs](../../specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places `module/rule/` for rules, enforcement and hooks.
- [🔌 I-T01-02 harness.yaml schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): lists `rules.packs` (the rule packs and the rules turned off with their reason, Proposed).
- [📌 REQ-T01-07 Packs from a Git repository, versioned, signed and pinned](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md): the mechanism that fetches, checks and pins a rule pack, built by T3.27.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds modules and models, and the rules check report screen S-F7-01 is built by T3.01.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** a project that chooses no rule pack, **when** it is set up, **then** the language packs' rules and tests are on at today's severity and nothing is asked. ([📏 BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [📝 UC-F7-09](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md))
2. **Given** a pack whose rule passes on its broken example, **when** the pack is added, **then** it is refused with the rule named and nothing is written. ([📏 BR-F7-06](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md), [📝 UC-F7-09](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md))
3. **Given** a pack rule turned off without a reason, **when** the command runs, **then** the person is asked for the reason and nothing is turned off before. ([📏 BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [📝 UC-F7-09](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md))
4. **Given** a pack rule turned off with its reason, **when** `hscaffold rule check` runs, **then** its page, entry and enforcer are all absent and its reason is recorded. ([📏 BR-F7-05](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [📝 UC-F7-09](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md))
5. **Given** an approved pack, **when** it is added, **then** its rules are written as warnings with their backlogs and its version, hash and signature are pinned in the lock. ([📏 BR-F7-08](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), [📝 UC-F7-09](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md))
6. **Given** a new rule that 14 old files break, **when** one file is fixed, **then** the backlog holds 13 files, and a new break of that file or a break by a new file is an error. ([📏 BR-F7-08](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), [📝 UC-F7-09](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md))
7. **Given** a rule with files left in its backlog, **when** the team turns it into an error, **then** it is allowed and the files are listed as failing. ([📏 BR-F7-08](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), [📝 UC-F7-09](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md))
8. **Given** a rule a project already enforces or a language pack's rule, **when** the new code is in place, **then** it keeps its severity. ([📏 BR-F7-08](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), [📝 UC-F7-09](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md))

## 🚫 Out of scope

- Fetching, signing and pinning packs from a Git repository, see [T3.27](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The enforcer kinds and the proof of a rule on its examples, see [T3.23](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- A rule added from the chat, see [T3.25](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Rules extracted from an existing project, see [P7](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md).

## 🧐 Assumptions

- The ticket graph names T3.02, T3.23 and T3.27 as prerequisites, so the pack fetch, the lock and the enforcer proof are used as those tickets deliver them, not rebuilt here.
- The command names `hscaffold rule pack add|off|update|remove` and the keys `rules.packs`, `rules.dir` and `rules.start-severity` are Proposed in the specifications, taken as written.
- A pack rule turned off without a reason is asked about, not refused, as the roadmap row says; UC-F7-09 also states that nothing is turned off before the reason is given, so nothing is written meanwhile.
- The roadmap row names UC-F7-09, BR-F7-08 and E-F7-04; BR-F7-05, BR-F7-06, E-F7-01 and E-F3-04 are linked because those pages cite them for this use case.
- The `update` and `remove` alternative flows of UC-F7-09 are taken as in scope, as the use case lists them; the roadmap row does not name them.
- The pages UC-F7-09, BR-F7-08 and E-F7-04 are still Proposed and wait for the owner's confirmation of their "(Proposed)" items.

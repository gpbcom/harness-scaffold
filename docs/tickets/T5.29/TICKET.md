# 🎫 T5.29: The data model drafted from the personas and entities, and enforced

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.29](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): review, push, groups, efficiency, specifications from the interview, workflows as data and parity
- **Epic:** [E5.3 Specifications from the interview](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the specifications of a project generated from `INTERVIEW.md` by writer and reviewer agents, through the page creation and the checks of P3

## 🔭 What it delivers

- An agent that drafts the entities, fields, relations, states and invariants as pages the person approves, as [UC-F11-09](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md) states.
- The storage topics of the interview (TT-34 and TT-35) that wait until the personas and entities are confirmed, as [BR-F11-09](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md) states.
- The data model pages checked against each other, each language pack checking the code's models and migrations against them, and the data model tests run when only an entity page changes, as [BR-F4-12](../../specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) states.
- The code is in `src/hscaffold/module/spec/data/model/`, with its tests in `tests/module/spec/data/model/`, as the roadmap row says and the [repository layout](../../specs/03-technical/repository-layout.md) places specifications under `module/spec/`.

## 📚 Features, use cases and business rules

- [📝 UC-F11-09: Draft the data model from the personas and entities](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)
- [📏 BR-F11-09: Storage is asked once personas and entities are confirmed](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)
- [📏 BR-F4-12: The data model is enforced](../../specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md)
- [📏 BR-F4-08: The semantic checks ask and never change the behaviour](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): the engine is one package, `src/hscaffold/`, and `module/spec/` holds specifications.
- [📌 REQ-T02-01: A language is added by a pack, never by changing the engine](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md): each language pack checks the code's models and migrations, as BR-F4-12 states.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds data model logic in the terminal and no front end. The drafts are shown through the existing question screen S-F11-01, which UC-F11-09 names and the roadmap row does not build.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** a sample record whose personas and entities are not confirmed complete, **when** the draft is asked for, **then** it is not made, the missing part is named and no page is written. ([📏 BR-F11-09](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md), [📝 UC-F11-09](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md))
2. **Given** a sample record with confirmed personas and entities and a stand-in agent, **when** the draft is made, **then** each entity has its fields, relations, states and invariants, and the draft pages exist only after the person approves them. ([📝 UC-F11-09](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md), [📏 BR-F11-09](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md))
3. **Given** a draft entity the person rejects, **when** the interview ends, **then** it is not in the record, and the agent changed no persona and no entity. ([📝 UC-F11-09](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md), [📏 BR-F11-09](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md))
4. **Given** the personas and entities are confirmed, **when** the storage topics are reached, **then** they are asked after the entities are confirmed, and the person who asks for storage earlier is never refused. ([📏 BR-F11-09](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md), [📝 UC-F11-09](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md))
5. **Given** two entity pages that give a field two types, **when** the data model pages are checked, **then** one question names both pages and nothing is refused. ([📏 BR-F4-12](../../specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), [📝 UC-F11-09](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md))
6. **Given** a model in the code with a field the data model page lacks, **when** the language pack checks the code against the pages, **then** it is a clarification question and the exit code is unchanged. ([📏 BR-F4-12](../../specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), [📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md))
7. **Given** only an entity page changed, **when** the tests are chosen, **then** the data model tests run for that page. ([📏 BR-F4-12](../../specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), [📝 UC-F11-09](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md))
8. **Given** a project with no data model pages, **when** the checks run, **then** it sees no change and is not asked. ([📏 BR-F4-12](../../specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- Specifications generated from `INTERVIEW.md`, see [T5.13](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The plan check question for a storage change with no data model page, see [T5.22](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The interview facilitation, see [T5.28](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).

## 🧐 Assumptions

- UC-F11-09, BR-F11-09 and BR-F4-12 are Proposed, so the ticket keeps their wording as it stands until the owner confirms them, including `hscaffold interview --topic TT-35` and `specs.checks`, which it builds only as far as the roadmap row says.
- BR-F4-08, D47 and REQ-T02-01 are linked because BR-F4-12 and the row's "Done when" state them for this ticket; the roadmap row names no technical page, and the repository layout settles where the code sits.
- The roadmap row's "Done when" says the `default` pack reproduces today's flow; that pack is built by T5.15 and not here, so the criteria only require a project with no data model pages to see no change.
- How each language pack reads its models and migrations is not settled by the specifications beyond BR-F4-12, so the criteria state the observable question only.
- The ticket builds no screen and no front end, so TKT-21 does not apply.

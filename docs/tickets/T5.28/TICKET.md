# 🎫 T5.28: Interview facilitation: panel, elicitation, PRFAQ and three bands

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.28](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S15](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15), no fixed dates (sprints are ordering groups): A ticket from planning to a passing done check, with no provider overloaded, and the interview facilitated
- **Epic:** [E5.3 Specifications from the interview](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the specifications of a project generated from `INTERVIEW.md` by writer and reviewer agents, through the page creation and the checks of P3

## 🔭 What it delivers

- Opt-in facilitation of the requirements interview: a panel of role agents (analyst, product manager, UX, architect, product owner) reading the record with fresh eyes, each alone, as [UC-F11-08](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md) states.
- Techniques on request: advanced elicitation, brainstorming, a PRFAQ, and probes of edge cases and prohibitions, as the same use case states.
- Objectives asked in three bands, Passable, Good and Excellent: one value given is kept and the bands are asked about, never refused, as [BR-F11-08](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md) states.
- Proposals that stay proposals until the person chooses them, as [BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) states.
- The code is in `src/hscaffold/module/setup/interview/facilitation/`, with its tests in `tests/module/setup/interview/facilitation/`, as the roadmap row says and the [repository layout](../../specs/03-technical/repository-layout.md) places the interview under `module/setup/`.

## 📚 Features, use cases and business rules

- [📝 UC-F11-08 Facilitate the interview](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md)
- [📏 BR-F11-08 Objectives are stated in three bands](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md)
- [📏 BR-F11-03 Only the person answers: a proposal stays a proposal until chosen](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)
- [📏 BR-F11-04 One question at a time, with its options and the recommended one first](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [🗃️ E-F11-04 Answer](../../specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): the interview is a folder of `module/setup/`, and the engine is one package, `src/hscaffold/`.
- [📌 REQ-T06-02 Agents started through the AI coding tool adapter](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md): the panel agents are started through the AI coding tool adapter's headless mode (T5.02, the ticket's prerequisite in the ticket graph).

## 🖥️ Screens touched

- ➖ No screen: the ticket builds interview logic in the terminal and no front end. The proposals are shown through the existing question screen [🖥️ S-F11-01 Interview question](../../specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md), which UC-F11-08 names and the roadmap row does not build.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** facilitation is off, **when** the interview runs, **then** it gives the same questions and the same `INTERVIEW.md` as the interview of P2, no panel agent starts, and the existing tests pass unchanged. ([📏 BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [📝 UC-F11-08](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md))
2. **Given** facilitation is on and stand-in agents, **when** the panel reads the record, **then** each role returns its proposals without seeing another's notes, and each proposal says which role made it. ([📏 BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [📝 UC-F11-08](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md))
3. **Given** proposals from the panel, **when** the person accepts or refuses each, **then** only an accepted one enters the record, as the person's answer, and nothing enters unchosen. ([📏 BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [📝 UC-F11-08](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md))
4. **Given** an objective with one value, **when** the interview asks for its bands, **then** the value is kept and the other bands are asked about, never refused, and a person who declines leaves them open with a question. ([📏 BR-F11-08](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md), [📝 UC-F11-08](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md))
5. **Given** the person asks for a technique (advanced elicitation, brainstorming, a PRFAQ or probes of edge cases and prohibitions), **when** it runs and the person stops it, **then** what was kept stays and the rest is dropped. ([📏 BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [📝 UC-F11-08](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md))
6. **Given** the panel call fails or no AI coding tool is set up, **when** the interview goes on, **then** the error is printed, the interview runs as today and no file is changed by the failure. ([📏 BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [📝 UC-F11-08](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md))

## 🚫 Out of scope

- Specifications generated from `INTERVIEW.md`, see [T5.13](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The data model drafted from the personas and entities, see [T5.29](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The interview of P2 itself, which stays unchanged when facilitation is off.

## 🧐 Assumptions

- The roadmap row names UC-F11-08, BR-F11-08 and BR-F11-03; BR-F11-04, E-F11-04 and D47 are linked because UC-F11-08 and the row's "Done when" state them for this ticket.
- UC-F11-08 and BR-F11-08 are Proposed, so the ticket keeps their wording as it stands until the owner confirms them, including `hscaffold interview --facilitate`, `interview.facilitation` and `interview.panel`, which it does not build beyond what the row says.
- The roadmap row's "Done when" says the `default` pack reproduces today's flow; that pack is built by T5.15 and not here, so the criteria only require the interview to be unchanged with facilitation off.
- The roadmap row names no technical page for the panel agents; REQ-T06-02 and the repository layout are linked because they settle how agents start and where the code sits.
- The ticket builds no screen and no front end, so TKT-21 does not apply.

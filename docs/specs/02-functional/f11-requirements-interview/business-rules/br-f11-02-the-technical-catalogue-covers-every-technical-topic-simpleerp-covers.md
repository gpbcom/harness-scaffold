🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F11-02 The technical catalogue covers every technical topic the source project covers

# 📏 BR-F11-02 The technical catalogue covers every technical topic the source project covers

**Status:** ✅ specified

**Built:** ⬜ not yet: `specs.interview.topics`.

## 🗣️ Statement

Every technical topic the project the engine was extracted from covers maps to at least one topic of the technical part of the question catalogue, and
a test of the tool fails when one maps to none.

## 💭 Why

The owner decided that the interview's technical requirements must cover everything the source project covers
([D30](../../../06-decisions/product/d30-requirements-interview-skill.md)): the source project is the project the tool
generalises and the first one to move onto it, so a topic it covers and the catalogue misses is a question the
interview would never ask, and a requirement the generated specifications would never hold. A coverage written once
would rot as the catalogue changes, so it is data the tests check at every change
([E-F11-05](../../../02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md), [technical coverage](../technical-coverage.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| `REQ-T01-01 A database, bucket and vector collection per company` maps to `TT-29` and `TT-34` | Passes |
| The source project's "companies and data isolation" generalised as `TT-29 Multi-tenancy and data isolation` | Passes: a topic is generalised, never copied with its ERP wording |
| The design page topic "Storage: vectors" maps to `TT-55` | Passes |
| A row maps to `TT-80`, which the catalogue does not hold | Fails: unknown topic |
| A change deprecates `TT-42 Maps and geodata` while `REQ-T13-01 Self-hosted map tiles` maps only to it | Fails: the row would map to no released topic |
| A new decision of the source project on a technical topic has no row when P10 re-checks the list | Fails the re-check: a row is added before the phase is done |
| A topic judged out of a generic tool's scope, with its reason, confirmed by the owner | Passes, listed under Gaps of the [technical coverage](../technical-coverage.md) |
| A gap with no reason | Fails |

## 📍 Applies to

[E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md),
[E-F11-05](../../../02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md),
[UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md),
the [question catalogue](../question-catalogue.md) and the [technical coverage](../technical-coverage.md).

## 🚧 Exceptions

A topic of the source project judged out of a generic tool's scope is a gap, kept as a row with its reason instead of a catalogue
topic; only the owner confirms a gap. The current list has none.

## 🎛️ Configurable

No. A project cannot change the catalogue's coverage: it may skip topics in its own interview
(`specs.interview.topics`), each then left open or not applicable with its reason
([BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)),
but the catalogue it is asked from still covers every topic.

## ❓ Open questions

None.

---

⬅️ [BR-F11-01 Every topic is answered, left open or not applicable with its reason](br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md) · ⬆️ [Up](README.md) · ➡️ [BR-F11-03 Only the person answers: a proposal stays a proposal until chosen](br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)

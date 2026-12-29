🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F6-10 A release is optional, and reached when its step is reached

# 📏 BR-F6-10 A release is optional, and reached when its step is reached

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A project's roadmap defines none, one or several releases, each reached when every ticket of its step (a phase, an
epic or a list of tickets) is merged on the development branch. A reached release is proposed to the person, who
starts it; the engine never starts, merges, tags or publishes it by itself. A project that defines no release keeps
today's behaviour.

## 💭 Why

The owner asked on 2026-12-29 that releases may be defined in the roadmap, optionally, each reached at a step
([D62](../../../06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md)). Starting a release is the
person's decision ([UC-F6-06](../use-cases/uc-f6-06-release-a-version.md),
[REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)),
and what a release publishes cannot be taken back, so being reached only proposes it. A step is reached only by merged
work, since a release branch is cut from the development branch and holds nothing else.

## 🔎 Examples

| Case | Result |
|---|---|
| No `releases.md` page in the roadmap | No release is defined: `hscaffold release` works as today, the next minor by default |
| `1.0.0` reached when `P9`, and the last ticket of P9 merged | Reached: the report, the board view and `hscaffold release --list` say so, and nothing starts |
| `1.1.0` reached when `E10.1`, one of its tickets still open | Pending, with the tickets left |
| `1.2.0` reached when `T10.03, T10.05`, the first merged and the second finished with its pull request open | Pending: a finished ticket is not merged |
| A ticket of the step closed without anything merged | Does not hold the step |
| Two releases reached at once, `1.1.0` and `1.2.0` | `1.1.0` is proposed first; `hscaffold release 1.2.0` is refused until `1.1.0` is released or removed from the page (Proposed) |
| `hscaffold release` with no version, a release reached | The first reached release is the one proposed, its version and artefacts shown before the confirmation |
| `hscaffold release 1.0.1`, a version no row defines | Allowed, as today, and the confirmation says it is not in the roadmap |
| An agent asked to release a reached version | It may explain it and run the command, which asks the person to confirm, as today |
| A ticket of a released step reopened | The release stays released |

## 📍 Applies to

- [📝 UC-F6-10](../use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md)
- [📝 UC-F6-11](../use-cases/uc-f6-11-make-a-release-when-its-step-is-reached.md)
- [📝 UC-F6-06](../use-cases/uc-f6-06-release-a-version.md)
- [🗃️ E-F6-05](../data/e-f6-05-release-definition.md)
- [🔀 FL-F6-03](../flows/fl-f6-03-from-a-reached-step-to-a-published-release.md)

## 🚧 Exceptions

A hotfix and a release by hand with a version no row defines go through [UC-F6-06](../use-cases/uc-f6-06-release-a-version.md)
as today. Who may start a release is a role ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).

## 🎛️ Configurable

Whether a project defines releases, and which, is its own: the page is optional. The kinds of step and the rule that a
reached release waits for the person are not configurable.

## ❓ Open questions

None.

---

⬅️ [BR-F6-09 Every fix goes through the ticket flow, its tests and the QA fleet](br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md) · ⬆️ [Up](README.md) · ➡️ [BR-F6-11 Every release produces its artefacts and its release note](br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)

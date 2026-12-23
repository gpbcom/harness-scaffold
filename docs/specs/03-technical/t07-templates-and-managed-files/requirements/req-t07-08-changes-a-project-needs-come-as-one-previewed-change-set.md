🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T07-08 Changes a project needs come as one previewed change set

# 📌 REQ-T07-08 Changes a project needs come as one previewed change set

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

When a project's requirements call for a change to its `.claude`, `.github` or Git hooks (a hook for a new rule, a CI job for a new pack), the engine must propose it as one change set with its preview, and never apply it on its own.

## 💭 Why

[D49](../../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md): the engine may change these files to fit a project's requirements, never without the person's approval. One set, shown once, lets the person judge the whole effect of a rule or a pack, not file by file.

## ☑️ Acceptance criteria

1. Given a new rule or a new pack whose requirements need a hook or a CI job, when the engine finds it, then it builds one change set that lists each file, what it adds or changes, and the rule or the pack that calls for it.
2. Given the change set, when it is shown, then it is the preview of [REQ-T07-06](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md), and the files written are the files listed.
3. Given the person confirms the set, when it is written, then each file is a managed file with its manifest entry, and nothing outside `.claude`, `.github`, the Git hooks and the manifest is touched.
4. Given no confirmation, when the command ends, then nothing is written, and an agent never gives the confirmation ([REQ-T08-07](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)).
5. Given the engine's own repository, when a change set is built for it, then none is written unless dogfooding is on ([BR-F3-09](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md)).
6. Given a project that sets none of the new keys, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Files written by a change set that were not in its preview: 0. Change sets applied without the person's approval: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

`tests/module/lifecycle/approval/` builds a change set for a new rule and for a new pack and compares the preview with the tree written, confirmed and declined, on the three systems ([P3](../../../00-vision/roadmap/phases/04-p3-rules-and-specifications.md), ticket T3.30).

## ❓ Open questions

None.

---

⬅️ [REQ-T07-07 Three-way merge of an overridden managed file](req-t07-07-three-way-merge-of-an-overridden-managed-file.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T07-09 Every generated document takes its icons from one list](req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)

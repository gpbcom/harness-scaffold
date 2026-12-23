🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F3-08 Nothing is written without the person's approval

# 📏 BR-F3-08 Nothing is written without the person's approval

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

No command writes a file of a project beyond what the person approved: a write follows the person's confirmation, typed (`--yes`) or given in the chat. With no terminal and no `--yes`, a command prints its preview, writes nothing and exits with `1`. An agent never confirms for the person, and the changes a project's requirements call for come as one change set with its preview.

## 💭 Why

The owner decided it on 2026-12-11 ([D49](../../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)). Files the tool owns can change a team's agents, rules, hooks and pipelines, so the person must see and approve every change. Two pages disagreed: [REQ-T07-06](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md) let the absence of a terminal write without a question, and [BR-F3-07](br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) said it writes nothing. This rule settles it for BR-F3-07, which is also what the built `upgrade` does ("Nothing written: no terminal to confirm"), so the built behaviour does not change.

## 🔎 Examples

| Case | Result |
| --- | --- |
| `hscaffold upgrade --yes` typed by the person | Preview printed, then written without a question |
| No terminal and no `--yes` | Preview printed, naming `--yes`, nothing written, exit `1` |
| An agent runs `hscaffold upgrade --yes` | A hook refuses the command ([REQ-T08-07](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)) and the person is asked |
| The person answers "yes" in the chat after the preview | The command is run with the person's approval, and written |
| A new rule needs a Git hook the project lacks | The hook and the rule come as one change set with one preview, never applied on their own |
| `hscaffold pack add` on a pack with a network hook | The finding is shown in the preview, and written only after the confirmation |

## 📍 Applies to

[UC-F3-01](../use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-03](../use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md), [UC-F3-07](../use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md), [UC-F3-08](../use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [UC-F3-09](../use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md), [UC-F2-07](../../f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md), [UC-F2-08](../../f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md), [S-F3-01](../screens/s-f3-01-upgrade-preview.md), [REQ-T07-06](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md), [REQ-T07-08](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md), [REQ-T08-07](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md).

## 🚧 Exceptions

None. The first generation of a project by `init` is a creation, and shows its summary before it runs ([BR-F3-07](br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)). The checks of the specifications write nothing and ask only clarification questions ([BR-F4-08](../../f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## 🎛️ Configurable

No. The preview cannot be turned off, and no key lets an agent confirm.

## ❓ Open questions

None.

---

⬅️ [BR-F3-07 An upgrade shows its changes before it writes](br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md) · ⬆️ [Up](README.md) · ➡️ [BR-F3-09 The engine never manages its own repository unless told to](br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md)

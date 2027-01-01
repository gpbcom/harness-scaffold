🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F9-05 Personal settings

# 🗃️ E-F9-05 Personal settings

**Status:** ✅ specified

**Built:** ⬜ not yet: `gui.theme`, `hscaffold config`.

## 🧭 Purpose

Personal settings are what one person sets for themselves on their machine: who they are in the team, their colours and their machine's limits. The engine needs them so that no personal choice goes into the shared configuration ([BR-F9-06](../../../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)). Credentials are apart, in the keyring.

## 🏷️ Fields

Key names are Proposed.

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `team.me` | person `id` | no | The person this machine's user is. When unset, found from the Git host account of the credential | `ana` |
| `orchestrator.max-agents` | integer | no | At most the project's value. Never above | `4` |
| `orchestrator.max-cpu-percent` | integer | no | The machine's own limit, at most the project's | `70` |
| `orchestrator.max-memory-percent` | integer | no | The machine's own limit, at most the project's | `70` |
| `gui.theme` | `auto`, `light`, `dark` | no | Terminal colours, if the project has a gui | `auto` |
| `colour` | `auto`, `always`, `never` | no | Personal only, not a `harness.yaml` key; same as `NO_COLOR` when `never` | `auto` |
| `ai-tools.<tool>.scope` | `project` or `global` | no | Where this person installs the AI coding tool files ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)) | `global` |
| `method.workflow` | pack name | no | A personal workflow pack or pin, applied only to the tickets this person claimed ([REQ-T01-14](../../../03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md)) | `default-ana` |
| `method.overrides-dir` | path | no | Personal overrides of the neutral agent pack and the agents' briefs, outside the repository, same limit | `~/.hscaffold/method/` |
| `method.rules` | list of paths | no | Personal rules that only add checks, same limit | `[~/.hscaffold/method/rules/]` |

Any other key is refused. Credentials are not fields: they are `hscaffold credentials` entries in the keyring, or environment variables in CI ([D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md)).

## 🧬 Relations

- Belongs to one person ([E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md)).
- Narrows, never widens, the project's `orchestrator.*` limits of [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).
- Complements the global scope of the AI coding tool files ([UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)).

## ♻️ Lifecycle

Created by the first `hscaffold doctor` or `hscaffold credentials set`, changed by `hscaffold config set --personal` (Proposed), deleted by `hscaffold uninstall --scope global`. It never changes with the project.

## 📍 Where it is stored

Personal scope only, outside the repository: `~/.config/hscaffold/settings.yaml` on Linux, `~/Library/Application Support/hscaffold/settings.yaml` on macOS, `%APPDATA%\hscaffold\settings.yaml` on Windows. Credentials: the operating system's keyring.

## 🛂 Format and validation

YAML, validated when read. An unknown key, a shared key such as `team.approvers`, or a limit above the project's is reported with the key and the file, and the file is not used until it is fixed. A file holding a secret-like value is refused ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 🔗 Used by

[UC-F9-02](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), [UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [UC-F9-05](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), [FL-F9-02](../../../02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md).

## ❓ Open questions

None.

---

⬅️ [E-F9-04 Approval](e-f9-04-approval.md) · ⬆️ [Up](README.md)

🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F1-06 No credential is ever written to `harness.yaml`

# 📏 BR-F1-06 No credential is ever written to `harness.yaml`

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

No credential is ever written to `harness.yaml`, to the setup state, or to a log: no token, password or key. The wizard never asks for one, and the model of `harness.yaml` refuses a field that would hold one.

## 💭 Why

Credentials live in the operating system's keyring, overridden by environment variables in CI, and never in a configuration file or a log ([D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md), [REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)). `harness.yaml` is committed and shared, so a secret in it would be published. Platform engineers name this as a pain with other tools ([U04](../../../01-users/personas/u04-platform-engineer.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| `project-management.site: https://example.atlassian.net` | Passes: an address is not a secret |
| `project-management.project: PRJ` | Passes: a project key of the tool is not a secret |
| A `harness.yaml` with `project-management.token: ...` | Refused: unknown key, exit code 2 |
| A site field whose value looks like a token | Refused at the prompt: the field is named and the value is not echoed |
| A key ending `-key` that names a keyring entry | Allowed: it holds a name, never the secret (Proposed) |
| A log line at the debug level prints the typed answers | Fails: logs show field names and exception type names, not typed values (Proposed) |

## 📍 Applies to

[UC-F1-03](../../../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md), [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [FL-F1-02](../../../02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md). It governs [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) and [E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md).

## 🚧 Exceptions

None.

## 🎛️ Configurable

No.

## ❓ Open questions

None.

---

⬅️ [BR-F1-05 Each step can run again and skips what is done](br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) · ⬆️ [Up](README.md)

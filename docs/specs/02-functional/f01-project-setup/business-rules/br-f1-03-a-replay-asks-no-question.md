🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F1-03 A replay asks no question

# 📏 BR-F1-03 A replay asks no question

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## <a id="statement"></a>🗣️ Statement

`hscaffold init --config <file>` asks no question, whether a terminal is attached or not. A missing or invalid key is an error that names it, never a prompt.

## 💭 Why

A prompt in CI hangs the job until its timeout. A replay must give the same project every time ([D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md), [REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)). Platform engineers rely on it ([U04](../../../01-users/personas/u04-platform-engineer.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| `--config harness.yaml` in a terminal | Passes: no question, the summary is printed |
| `--config harness.yaml` in CI with no TTY | Passes: no question, plain output |
| The file lacks `languages` | Fails with exit code 2: "Missing `languages`." and the expected values |
| The file has an unknown Git host | Fails with exit code 2: the field, the value, the allowed values |
| An option sets an answer next to `--config` | Refused: the file is the only source of answers (Proposed) |
| The file came from the interview ([UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)) | Passes: replayed as it is, with no question ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)) |
| An interrupted setup is found | Resumes with no question ([UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)) |

## 📍 Applies to

[UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), [FL-F1-02](../../../02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md). It governs [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).

## 🚧 Exceptions

None. Even a folder that needs a decision is a refusal with an exit code, not a question ([BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)).

## 🎛️ Configurable

No.

## ❓ Open questions

None.

---

⬅️ [BR-F1-02 Every answer is saved in `harness.yaml`](br-f1-02-every-answer-is-saved-in-harness-yaml.md) · ⬆️ [Up](README.md) · ➡️ [BR-F1-04 `init` refuses a folder that holds a project](br-f1-04-init-refuses-a-folder-that-holds-a-project.md)

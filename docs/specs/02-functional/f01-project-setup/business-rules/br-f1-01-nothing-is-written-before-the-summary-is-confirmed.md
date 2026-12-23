🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F1-01 Nothing is written before the summary is confirmed

# 📏 BR-F1-01 Nothing is written before the summary is confirmed

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

`hscaffold init` writes no file, creates no folder and runs no command that changes the project until the person has confirmed the summary of everything it will write.

## 💭 Why

A tool that starts writing while it still asks leaves a half-made project when the person changes their mind or cancels. The summary, shown first, is the person's last chance to see every file ([D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md)). In a replay, the saved file is the confirmation ([BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| The persona presses Ctrl+C at the modules step | Passes: the folder is as it was |
| The persona answers no at the summary | Passes: "Nothing was written", exit code 0 |
| The persona answers yes | Passes: `harness.yaml` is written first, then the steps |
| `init` writes `harness.yaml` after the languages step | Fails: it is written only after the confirmation |
| `init` runs `git init` while the wizard is asking | Fails: the `git-init` step runs after the confirmation |
| `--dry-run` prints the summary | Passes: it never writes |
| `init --config file` runs | Passes: the summary is printed, and the file is the confirmation |

## 📍 Applies to

[UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md), [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [FL-F1-01](../../../02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md). It governs [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) (written only after the confirmation).

## 🚧 Exceptions

- The machine and folder checks read only and are allowed before the confirmation.
- A replay with `--config` has no question to confirm. The summary is printed, and the file stands for the confirmation ([BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)).
- A resume continues a setup that was already confirmed ([UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)).

## 🎛️ Configurable

No. A project cannot turn this rule off.

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [BR-F1-02 Every answer is saved in `harness.yaml`](br-f1-02-every-answer-is-saved-in-harness-yaml.md)

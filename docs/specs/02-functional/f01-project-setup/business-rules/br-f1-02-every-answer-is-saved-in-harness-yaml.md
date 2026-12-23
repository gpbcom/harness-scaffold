🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F1-02 Every answer is saved in `harness.yaml`

# 📏 BR-F1-02 Every answer is saved in `harness.yaml`

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every answer of the wizard is saved in `harness.yaml`, so that the file alone replays the setup. A question with no key in `harness.yaml` does not exist.

## 💭 Why

The owner chose the wizard and the configuration file as equal paths: the wizard writes the file, and `init --config` reads it ([D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md)). An answer kept elsewhere cannot be replayed in CI.

## 🔎 Examples

| Case | Result |
| --- | --- |
| The persona picks Python and TypeScript | Passes: `languages: [python, typescript]` |
| The persona picks Claude Code at the global scope | Passes: `ai-tools` holds `claude-code` with scope `global` |
| The persona turns the QA module off | Passes: `modules.qa: false`, written explicitly |
| A default is accepted | Passes: the default value is written too, so a new engine default cannot change the replay |
| A question whose answer is stored only in the setup state | Fails: the answer needs a key |
| The answer was written to `harness.yaml` by the interview ([UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)) | Passes: it is in the file, so the wizard does not ask it again ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)) |
| An answer holds a token | Fails: refused ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)) |

## 📍 Applies to

[UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md), [UC-F1-03](../../../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md), [UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md), [UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md), [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md). It governs [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).

## 🚧 Exceptions

- Credentials are never saved ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
- Choices about the machine only, such as a terminal width, are not part of the project and are not saved.

## 🎛️ Configurable

No.

## ❓ Open questions

None.

---

⬅️ [BR-F1-01 Nothing is written before the summary is confirmed](br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md) · ⬆️ [Up](README.md) · ➡️ [BR-F1-03 A replay asks no question](br-f1-03-a-replay-asks-no-question.md)

🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F11-07 A technical answer already given is not asked again by the setup wizard

# 📏 BR-F11-07 A technical answer already given is not asked again by the setup wizard

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## <a id="statement"></a>🗣️ Statement

A technical answer already given is not asked again by the setup wizard. A key of `harness.yaml` that the interview wrote is used as the wizard's answer, and the summary still shows it for the person to confirm.

## 💭 Why

Asking the languages, the Git host or the AI tools twice wastes the person's time and can give two different answers ([D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md), [D30](../../../06-decisions/product/d30-requirements-interview-skill.md)). `harness.yaml` is where every answer of the setup lives ([BR-F1-02](../../../02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)), so the interview writes there and the wizard reads from there.

## 🔎 Examples

| Case | Passes | Result |
| --- | --- | --- |
| `git.host: gitlab` written by the interview | Yes | The wizard skips the host step and shows "from the interview" |
| The key is absent because the topic was left open | Yes | The wizard asks the step |
| The key holds an invalid value | No | The wizard prints the field and exits with code 2 ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)) |
| The summary shows the answered values and the person refuses it | Yes | Nothing is written ([BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)) |
| The record and `harness.yaml` differ | No | The interview asks which value stands |
| An answer that is a token | No | Refused ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)) |
| `hscaffold init --config harness.yaml` | Yes | Asks nothing ([BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)) |

## 📍 Applies to

[UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md), [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md), [FL-F11-02](../../../02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md), [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).

## 🚧 Exceptions

A credential is never taken from the interview, because none is ever written to `harness.yaml` ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).

## 🎛️ Configurable

No.

## ❓ Open questions

None: no choice of this page is waiting for an answer, apart from its "(Proposed)" items.

---

⬅️ [BR-F11-06 The interview record is the only input of the generated specifications](br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md) · ⬆️ [Up](README.md) · ➡️ [BR-F11-08 Objectives are stated in three bands](br-f11-08-objectives-are-stated-in-three-bands.md)

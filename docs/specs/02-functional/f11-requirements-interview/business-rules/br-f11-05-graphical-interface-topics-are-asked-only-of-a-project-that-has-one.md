🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F11-05 Graphical-interface topics are asked only of a project that has one

# 📏 BR-F11-05 Graphical-interface topics are asked only of a project that has one

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The topics about screens, devices, themes and mock-ups are asked only of a project that has a graphical interface. For any other project they are `not-applicable`, with the reason "no graphical interface".

## 💭 Why

A command-line tool, a library or a back-end service has no screens to specify, and asking would produce empty or invented pages ([D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md), [BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).

## 🔎 Examples

| Case | Passes | Result |
| --- | --- | --- |
| `gui.interfaces` with one `kind: web` | Yes | Screen topics asked |
| `gui.interfaces` with `kind: web` and `kind: mobile` | Yes | Screen topics asked, with the device topics of both |
| No `gui.interfaces` | Yes | Screen topics `not-applicable` |
| The person answers "no interface", then asks a screen question | No | The question is not asked |
| The project gains a web interface later | Yes | The screen topics become `pending` ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)) |
| A native desktop interface | Yes | Asked, the capture of such interfaces being open ([Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md)) |

## 📍 Applies to

[UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md), [E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md), [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md).

## 🚧 Exceptions

None. A person may still answer a screens topic by choosing to declare an interface.

## 🎛️ Configurable

The answer is the project's: the kinds of `gui.interfaces[]` (Proposed key, defined by [E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md)) in `harness.yaml`. The rule itself is not configurable.

## ❓ Open questions

[Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md) (the capture of native desktop applications, for the screens of a desktop interface).

---

⬅️ [BR-F11-04 One question at a time, with its options and the recommended one first](br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) · ⬆️ [Up](README.md) · ➡️ [BR-F11-06 The interview record is the only input of the generated specifications](br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)

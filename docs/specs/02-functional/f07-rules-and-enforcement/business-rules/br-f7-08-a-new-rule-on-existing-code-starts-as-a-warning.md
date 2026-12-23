🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F7-08 A new rule on existing code starts as a warning

# 📏 BR-F7-08 A new rule on existing code starts as a warning

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A new rule added to a project that already has code starts with the severity `warning` and a backlog: the list of the files that break it. The backlog only shrinks. The team turns the rule into an `error` when it chooses. The rules a project has today keep their severity.

## 💭 Why

A rule that fails at once on a hundred old files blocks every ticket until they are fixed. A backlog that only shrinks, like this repository's docstring backlog, lets the team improve at its pace ([D45](../../../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)). Today's rules are not touched, so nothing changes for a project that adds none ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 🔎 Examples

| Case | Result |
|---|---|
| A new rule that 14 old files break | A warning, with a backlog of 14 files |
| A file of the backlog is fixed | It leaves the backlog, and cannot come back: a new break of that file is an error |
| A new file that breaks the rule | An error, since it is not in the backlog |
| The backlog is empty | The team may turn the rule into an `error` |
| The team turns the rule into an `error` with files left in the backlog | Allowed, and the files are listed as failing |
| A rule a project already enforces, or a language pack's rule | Keeps its severity |
| A new rule added by a pack ([UC-F7-09](../use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md)) | The same: a warning with a backlog |

## 📍 Applies to

- [📝 UC-F7-08](../use-cases/uc-f7-08-add-a-rule-from-the-chat.md)
- [📝 UC-F7-09](../use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md)
- [🗃️ E-F7-01](../data/e-f7-01-rule.md)
- [🖥️ S-F7-01](../screens/s-f7-01-rules-check-report.md)

## 🚧 Exceptions

A project with no code yet: its first rules start as errors.

## 🎛️ Configurable

Yes. The severity of each rule is the team's, and `rules.start-severity` (Proposed, default `warning` for a rule added to existing code) sets the starting one.

## ❓ Open questions

None.

---

⬅️ [BR-F7-07 A project's own rules come in any language](br-f7-07-a-project-s-own-rules-come-in-any-language.md) · ⬆️ [Up](README.md)

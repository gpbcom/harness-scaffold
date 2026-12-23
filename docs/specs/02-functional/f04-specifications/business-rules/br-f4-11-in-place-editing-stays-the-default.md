🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-11 In-place editing stays the default

# 📏 BR-F4-11 In-place editing stays the default

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A project edits its specification pages in place unless it sets `specs.change-format: delta` (Proposed). The delta commands do nothing, and ask nothing, in a project that did not choose them.

## 💭 Why

The owner stated on 2026-12-11 that V2 never changes today's behaviour ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Deltas help teams that review a change apart from the pages, and cost teams that do not.

## 🔎 Examples

| Case | Result |
| --- | --- |
| `specs.change-format` unset | In-place editing, as today. `hscaffold spec change new` refuses and names the key |
| `specs.change-format: delta` | The delta commands work ([UC-F4-11](../use-cases/uc-f4-11-propose-a-change-as-a-delta.md)) |
| A delta project edits a page in place | `spec check` passes it as it does today. No refusal |
| The key is changed back to `in-place` | Open proposals stay on disk, unmerged |

## 📍 Applies to

[UC-F4-11](../use-cases/uc-f4-11-propose-a-change-as-a-delta.md), [E-F4-05](../data/e-f4-05-change-proposal.md).

## 🚧 Exceptions

None.

## 🎛️ Configurable

Yes: `specs.change-format` (Proposed), default `in-place`.

## ❓ Open questions

None.

---

⬅️ [BR-F4-10 One term, one word](br-f4-10-one-term-one-word.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-12 The data model is enforced](br-f4-12-the-data-model-is-enforced.md)

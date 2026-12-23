🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F11-09 Storage is asked once personas and entities are confirmed

# 📏 BR-F11-09 Storage is asked once personas and entities are confirmed

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The storage topics, TT-34 Data storage and TT-35 Data model and schema migrations of the [question catalogue](../question-catalogue.md), wait until the person confirms that the personas and the entities are complete. Until then the interview asks the other topics.

## 💭 Why

Storage chosen before the personas and entities are known is chosen blind, and the data model drafted later must follow what the person said ([UC-F11-09](../use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)). The functional part already comes first. This rule makes the order a gate for storage.

## 🔎 Examples

| Case | Result |
|---|---|
| FT-06 and FT-11 answered, and the person says they are complete | TT-34 and TT-35 are asked |
| FT-06 and FT-11 answered, the person not yet sure | The tool asks "Are the personas and the entities complete?", with the recommended option first, and waits |
| The person wants to answer storage now | An option "Ask storage now" lifts the gate, and the interview never refuses |
| A project with no personas or entities of its own to define | The two topics are `not-applicable` with their reason, and the gate is open ([BR-F11-01](br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)) |
| A topic other than TT-34 and TT-35 | Not held by this rule |

## 📍 Applies to

- [📝 UC-F11-03](../use-cases/uc-f11-03-define-the-technical-requirements.md)
- [📝 UC-F11-09](../use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)
- [🗃️ E-F11-03](../data/e-f11-03-topic.md)

## 🚧 Exceptions

The person lifts the gate for their project, as the table says. The tool asks and never refuses.

## 🎛️ Configurable

No for the gate. The person's answer decides when it opens.

## ❓ Open questions

None.

---

⬅️ [BR-F11-08 Objectives are stated in three bands](br-f11-08-objectives-are-stated-in-three-bands.md) · ⬆️ [Up](README.md)

🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-05 Every item the code adds is specified

# 📏 BR-F4-05 Every item the code adds is specified

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every item the code of a change adds is specified: each added route, job, event, state or screen cites a specification ID that exists, or has its coverage row with a valid **Covered by** cell. The gate judges the added items only, never the legacy code.

## 💭 Why

Specifications are written first and a ticket states nothing they do not state, yet code gets written beyond them, and nobody can then tell which items are specified. The gate keeps new code from drifting again, and the coverage file brings the old code back under the specifications at its own pace.

## 🔎 Examples

| Case | Result |
| --- | --- |
| A change adds a route citing `UC-F3-04` in its docstring | Passes |
| A change adds a route with no ID and no coverage row | Fails with the route, its file and line |
| A change adds a job and its coverage row `🛠️ technical: [page](link#anchor)` | Passes |
| A change adds a state and its row `🚫 not specified: D9` naming a decision that leaves it out | Passes |
| A change leaves an old unspecified route alone | Passes |
| A change moves a file whose routes are unspecified | Fails: the items count as added in the new place |
| A kind no pack scans | Not judged, and the report says it is not scanned |

## 📍 Applies to

[UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [UC-F4-06](../../../02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md), [UC-F4-07](../../../02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md), [FL-F4-02](../../../02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md), [E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md).

## 🚧 Exceptions

- Items of a kind no installed pack scans are not judged, and the coverage file lists them as not scanned.
- A project may turn the gate off (`specs.retro.gate`, Proposed); the done check of a project that does so does not run it.

## 🎛️ Configurable

Yes, in part: `specs.retro.gate` switches the gate on or off (on by default, Proposed), and the language packs choose the scanners. The meaning of "specified" is not configurable.

## ❓ Open questions

None.

---

⬅️ [BR-F4-04 Nothing is invented](br-f4-04-nothing-is-invented.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-06 A project may override the templates](br-f4-06-a-project-may-override-the-templates.md)

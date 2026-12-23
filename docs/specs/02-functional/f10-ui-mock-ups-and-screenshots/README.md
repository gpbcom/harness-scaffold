🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 🖼️ F10 UI mock-ups and screenshots

# 🧩 F10 UI mock-ups and screenshots

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P3 and P7 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

For a project with a graphical interface only (web, mobile or desktop), every state of every screen gets a mock-up generated from its screen specification, the entities it shows and the persona who looks at it, and a screenshot of that mock-up per device and theme, kept in step with the specifications. On an existing application, the tool reverse engineers its screens: it runs the application, finds its screens, takes their screenshots with test data, and draws their screen specifications from the code and the screenshots, as "(Proposed)".

## 🧺 Scope

- **Graphical interfaces:** the project declares its kinds (web, mobile, desktop), devices and themes in `harness.yaml`; a project without one has none of this capability.
- **Screen specifications:** the GUI screen and list-view templates of the specifications module, one page per screen, each state listed.
- **Mock-ups:** HTML mock-ups of every screen state, filled with fictional data drawn from the entities, as each persona sees it (role, language, device), in the project's design tokens.
- **Screenshots:** the mock-ups rendered by a headless browser per device size and theme, redrawn when a specification they come from changes, checked for freshness.
- **Reverse engineering:** the screens of a running application found from the routes the language packs scan, captured with test accounts and test data, and turned into screen specifications "(Proposed)" and coverage rows.

## 👤 Personas

[U08 Product designer](../../01-users/personas/u08-product-designer.md), [U05 Product owner](../../01-users/personas/u05-product-owner.md), [U03 Maintainer of an existing project](../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🚫 Out of scope

- Command-line and back-end-only projects: they have no graphical interface (BR-F10-01).
- End-to-end tests of the built screens: the language packs and F5.
- The terminal screens of Harness-Scaffold itself, specified as text mock-ups.

## ⚙️ Technical capabilities used

- [⚙️ T2 Language packs](../../03-technical/t02-language-packs/README.md)
- [⚙️ T6 Orchestrator](../../03-technical/t06-orchestrator/README.md)
- [⚙️ T12 Rendering and capture](../../03-technical/t12-rendering-and-capture/README.md)

## 📜 Decisions

[D28](../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md), [D29](../../06-decisions/product/d29-flowcharts-are-mandatory.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📝 |  | [Use cases](use-cases/README.md) | 🔄 |
| 🔀 |  | [Flows](flows/README.md) | 🔄 |
| 📏 |  | [Business rules](business-rules/README.md) | 🔄 |
| 🗃️ |  | [Data](data/README.md) | 🔄 |
| 🖥️ |  | [Terminal screens](screens/README.md) | 🔄 |

---

⬅️ [F9 Team collaboration](../f09-team-collaboration/README.md) · ⬆️ [Up](../README.md) · ➡️ [F11 Requirements interview](../f11-requirements-interview/README.md)

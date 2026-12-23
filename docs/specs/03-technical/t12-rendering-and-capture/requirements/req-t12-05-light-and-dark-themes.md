🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📸 [T12 Rendering and capture](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T12-05 Light and dark themes

# 📌 REQ-T12-05 Light and dark themes

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must take every screenshot in each theme that the project declares, light and dark by default, by emulating the colour scheme preference of the browser, so that both themes are shown from the same mock-up or the same running application.

## 💭 Why

[D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md) asks for screenshots per device and theme. SimpleERP's Playwright configuration already runs each end-to-end test in a light and a dark project with `colorScheme`, so the technique is proven. A theme that is wrong in one scheme is found only if it is drawn.

## ☑️ Acceptance criteria

1. Given `gui` with no theme list, when a capture runs, then the themes are `light` and `dark` (Proposed default).
2. Given a project that declares themes (Proposed key `gui.interfaces[].themes`, default `light` and `dark`), when a capture runs, then each declared theme is captured, and a project that declares only `light` gets light only.
3. Given a theme, when a screen is captured, then the browser is set to the matching `prefers-color-scheme` value, and the screen's own theme switch is used where the application has one that does not follow the preference (the steps are in the screen specification).
4. Given the light and the dark screenshots of one state, when they are compared, then they are not identical, or the report flags the pair as "no visible theme difference" (Proposed warning).
5. Given the file name of [REQ-T12-02](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md), when a theme is captured, then the theme is in the name.
6. Given a locale in the persona of a screen ([BR-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md)), when it is captured, then the browser locale is the persona's language (Proposed), and a project with one language has the same name for every file.
7. Given a mock-up or an application that has no dark theme, when the dark capture runs, then it still writes the image, and the report flags the pair as above.

## 📊 Measure

Screenshots per theme: every declared theme for each state and device, 100 %. Pairs flagged for no visible difference are listed in the report.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T12 Rendering and capture](../../../03-technical/t12-rendering-and-capture/README.md) is the capability. It is used by [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) ([UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)) and by the product designer ([U08](../../../01-users/personas/u08-product-designer.md)).

## 🧪 Tests

- A test with a sample page that styles `prefers-color-scheme`, which expects two different images and the right names.
- A test with a one-theme project that expects one file.

## ❓ Open questions

None.

---

⬅️ [REQ-T12-04 Desktop screenshots](req-t12-04-desktop-screenshots.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T12-06 Stable screenshots](req-t12-06-stable-screenshots.md)

🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📸 [T12 Rendering and capture](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T12-06 Stable screenshots

# 📌 REQ-T12-06 Stable screenshots

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must take stable screenshots: with the fonts, the animations, the clock and the data fixed, a screenshot taken twice on the same system with the same browser is byte-identical, so that a screenshot changes only when its screen does.

## 💭 Why

[BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md) redraws a screenshot when a specification it comes from changes, and [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md) checks that each screenshot is fresh. If a screenshot changed on every run, every pull request would hold noise, and a person could not see a real change. The P3 phase page names the risk and the test: take each screenshot twice and compare the bytes.

## ☑️ Acceptance criteria

1. Given a capture, when it runs, then web fonts are not fetched, the fonts are the ones of the pinned set the project declares or the tool's fallback (Proposed: a bundled open font), and font smoothing and the hinting setting are fixed.
2. Given a capture, when it runs, then CSS animations and transitions are turned off, the browser is set to `prefers-reduced-motion: reduce`, the text caret is hidden and videos and carousels are paused at their first frame.
3. Given a capture, when it runs, then the clock of the page is fixed at a date and time the project sets (Proposed key `gui.capture.clock`, default `2026-01-15T09:00:00Z`), the time zone is UTC, and `Math.random` is seeded (Proposed).
4. Given a mock-up, when it is rendered, then its data is the fictional data of the entities ([BR-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md)); given a running application, when it is captured, then it is started with a fixed data set (a seed or a snapshot), and a screen whose data changes between two runs is reported ([REQ-T12-07](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)).
5. Given a capture, when it runs, then the device scale factor, the scrollbars (hidden or overlaid), the locale and the viewport are fixed by the device and theme.
6. Given a screen state, when it is captured twice in a row on the same system, then the two files are byte-identical.
7. Given the report, when it is written, then it records the browser name and version and the operating system for each screenshot, and the freshness check of [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md) compares the digests of the specifications and the mock-up it came from, not the pixels, so that another machine does not turn every screenshot stale (Proposed).
8. Given an image, when it is written, then it holds no metadata that changes between runs (no date, no host name).
9. Given real-looking personal data in a source, when a capture runs, then it is refused as [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md) says.

## 📊 Measure

Pairs of captures that differ in a byte: 0 out of all states of the sample project, on each of the 3 systems. Screenshots marked stale when nothing changed: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T12 Rendering and capture](../../../03-technical/t12-rendering-and-capture/README.md) is the capability. It is used by [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) ([BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)) and by the capture of an existing application ([UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)).

## 🧪 Tests

- A test that captures every state of the sample project twice and compares the bytes, on each system (T3.11).
- A test with a sample page that has an animation, a web font and a displayed clock, which expects the fixed look.
- A test that changes a specification and expects only its screenshots to be redrawn.

## ❓ Open questions

None. Identity across different systems is not promised, as criterion 7 explains.

---

⬅️ [REQ-T12-05 Light and dark themes](req-t12-05-light-and-dark-themes.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T12-07 A running application driven to each screen and state](req-t12-07-a-running-application-driven-to-each-screen-and-state.md)

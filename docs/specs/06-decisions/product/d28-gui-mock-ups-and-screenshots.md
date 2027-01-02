🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D28 Mock-ups and screenshots of graphical interfaces, and their reverse engineering

# 📜 D28 Mock-ups and screenshots of graphical interfaces, and their reverse engineering

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The project the engine was extracted from specifies every screen state with an HTML mock-up. Projects with a graphical interface need the same, and existing applications need their screens specified too.

## ⚖️ Options

The owner asked, on 2026-12-03, that screenshots of the user interface be generated from the entity and persona specifications, and reverse engineered from an existing project, for projects with a graphical interface (web, mobile or desktop) only.

## 🔑 Choice

For a project with a web, mobile or desktop interface, the tool generates a mock-up and screenshots of every screen state from the screen, entity and persona specifications, and reverse engineers the screens of an existing application into screenshots and screen specifications; a project without a graphical interface has none of this.

## 🖋️ Decided by

The owner, on 2026-12-03, after reading the first specifications.

## 🌱 Consequences

- A new capability, [F10 UI mock-ups and screenshots](../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), and a technical one, [T12 Rendering and capture](../../03-technical/t12-rendering-and-capture/README.md).
- Generation in P3, reverse engineering in P7.
- Native desktop toolkits are open: [Q13](../../07-questions/q13-capture-of-native-desktop-applications.md).

## 🔗 Related

[F10 UI mock-ups and screenshots](../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)

---

⬅️ [D27 Several people work on one project with the tool](d27-several-people-work-with-the-tool.md) · ⬆️ [Up](README.md) · ➡️ [D29 Flowcharts are mandatory](d29-flowcharts-are-mandatory.md)

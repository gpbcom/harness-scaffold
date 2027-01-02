🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D32 A colourised terminal with icons

# 📜 D32 A colourised terminal with icons

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

`hscaffold` is a command line used by people every day (D2: rich for the terminal graphics). The source project's harness reports with icons (✅ 🔄 ⬜ ❓, one per agent and state) and its owner reads colourised progress reports.

## ⚖️ Options

The owner asked, on 2026-12-03, that the command-line terminal be colourised with icons.

## 🔑 Choice

Every command's output is colourised and carries icons: one icon per command and per kind of line (success, warning, error, information, waiting, running), and colours by meaning, from one theme. Colour and icons never carry a meaning alone: each icon goes with a word, so the output stays readable without colour, without emoji and by a screen reader. Plain output (no TTY, `NO_COLOR`, `--plain`, a terminal that cannot show emoji) swaps icons for ASCII markers and drops colour.

## 🖋️ Decided by

The owner, on 2026-12-03, after reading the specifications.

## 🌱 Consequences

- [📌 REQ-T09-07](../../03-technical/t09-terminal-experience/README.md) specifies the theme, the icons and their fallbacks, and every terminal screen's mock-up shows them.
- The terminal kit of ticket T0.09 in [P0](../../00-vision/roadmap/phases/01-p0-foundations.md) holds the theme and the icon set, so every command uses the same.
- Accessibility: [NFR accessibility](../../05-non-functional/accessibility.md).

## 🔗 Related

[T9 Terminal experience](../../03-technical/t09-terminal-experience/README.md)

---

⬅️ [D30 A requirements interview skill whose record generates the specifications](d30-requirements-interview-skill.md) · ⬆️ [Up](README.md) · ➡️ [D33 As many tickets at once as allowed, the cap set by the team](d33-as-many-tickets-at-once-as-allowed.md)

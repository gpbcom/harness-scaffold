🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D30 A requirements interview skill whose record generates the specifications

# 📜 D30 A requirements interview skill whose record generates the specifications

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

Harness-Scaffold's own specifications were written from an interview of the owner, recorded in `INTERVIEW.md`, as the source project's were from interview rounds. [Q6](../../07-questions/q6-specification-interview-module.md) asked whether the tool ships such an interview.

## ⚖️ Options

The owner asked, on 2026-12-03, for an interview skill that helps the user define both the functional and the technical requirements, whose technical part must cover everything the project the engine was extracted from covers, and whose output, an `INTERVIEW.md` file, is the input used to generate the specifications.

## 🔑 Choice

The tool ships a requirements interview skill, rendered for each AI coding tool. It asks the person one question at a time, with proposed options, on the functional requirements and on the technical requirements. Its technical question catalogue covers every technical topic the source project's specifications, design pages and rules cover, a coverage the tool's tests keep. It writes `INTERVIEW.md`, the interview record, from which the specifications are generated: each answer becomes a decision, and each topic left open becomes an open question.

## 🖋️ Decided by

The owner, on 2026-12-03, after reading the first specifications.

## 🌱 Consequences

- A new capability, [F11 Requirements interview](../../02-functional/f11-requirements-interview/README.md), with its question catalogue and its coverage of the source project's technical topics.
- [📝 UC-F4-04](../../02-functional/f04-specifications/README.md) generates the specifications from the interview record.
- An epic of P2 and a ticket of P5 on the [roadmap](../../00-vision/roadmap/README.md).
- [❓ Q6](../../07-questions/q6-specification-interview-module.md) is answered.

## 🔗 Related

[F11 Requirements interview](../../02-functional/f11-requirements-interview/README.md)

---

⬅️ [D29 Flowcharts are mandatory](d29-flowcharts-are-mandatory.md) · ⬆️ [Up](README.md) · ➡️ [D32 A colourised terminal with icons](d32-colourised-terminal-with-icons.md)

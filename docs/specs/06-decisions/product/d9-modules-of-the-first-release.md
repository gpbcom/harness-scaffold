🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D9 Modules of the first release

# 📜 D9 Modules of the first release

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The source project's harness has many parts; the first release could hold some of them and leave the rest for later.

## ⚖️ Options

The owner could pick tickets (plan and run), specifications and retro-specs, board with GitFlow and release, and rules and enforcement, and added the QA persona fleet.

## 🔑 Choice

The first release holds five modules: tickets, specifications and retro-specs, board with GitFlow and release, rules and enforcement, and the QA persona fleet.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- Each module is a functional capability: F4 to F8.
- A project switches modules on or off in `harness.yaml`.

## 🔗 Related

[F4](../../02-functional/f04-specifications/README.md), [F5](../../02-functional/f05-tickets/README.md), [F6](../../02-functional/f06-board-gitflow-and-release/README.md), [F7](../../02-functional/f07-rules-and-enforcement/README.md), [F8](../../02-functional/f08-qa-persona-fleet/README.md)

---

⬅️ [D7 AI coding tools of the first release](d7-ai-coding-tools-of-the-first-release.md) · ⬆️ [Up](README.md) · ➡️ [D10 `init` creates the harness and the project skeleton](d10-init-creates-the-harness-and-the-skeleton.md)

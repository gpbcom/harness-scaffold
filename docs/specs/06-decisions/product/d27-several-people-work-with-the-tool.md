🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D27 Several people work on one project with the tool

# 📜 D27 Several people work on one project with the tool

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The source project's harness runs every ticket in one shared checkout on one machine, with one person approving. Harness-Scaffold serves teams.

## ⚖️ Options

The owner asked, on 2026-12-03, that it be possible to work with multiple people with the tool.

## 🔑 Choice

Several people work on one project at the same time, each from their own machine: people and their approval roles are named in the shared configuration, a ticket is claimed by one person through the board, the start rule holds across every person's open tickets, every approval records who gave it, and each person keeps their own credentials and personal settings.

## 🖋️ Decided by

The owner, on 2026-12-03, after reading the first specifications.

## 🌱 Consequences

- A new capability, [F9 Team collaboration](../../02-functional/f09-team-collaboration/README.md), and an epic of P6.
- The Git host and project-management adapters know the person behind each account and the assignee of each item ([REQ-T03-07](../../03-technical/t03-git-host-adapters/README.md), [REQ-T04-07](../../03-technical/t04-project-management-adapters/README.md)).

## 🔗 Related

[F9 Team collaboration](../../02-functional/f09-team-collaboration/README.md)

---

⬅️ [D25 Specification templates adapted to a developer tool](d25-spec-templates-adapted-to-a-developer-tool.md) · ⬆️ [Up](README.md) · ➡️ [D28 Mock-ups and screenshots of graphical interfaces, and their reverse engineering](d28-gui-mock-ups-and-screenshots.md)

🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D40 Every harness command is a skill called from the chat

# 📜 D40 Every harness command is a skill called from the chat

**Status:** ✅ decided by the owner on 2026-12-08

## 🗺️ Context

The ticket harness is worked from the chat of an AI coding tool, but some of its steps ask the person to type a command in a terminal: `python3 .claude/scripts/tickets/tickets.py approve <refs>` to approve a group of plans, `tickets.py list`, `prune` or `sync` to tidy the tickets and branches. The owner asked for none: "No Python command run from the terminal. All MUST be skills called from the chat window (example: `python3 .claude/scripts/tickets/tickets.py approve <refs>` BECOMES: `tickets-approve <refs>`)."

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **A skill for every command the person runs, in every chosen AI coding tool, and in the bootstrap harness now** | The person never leaves the chat. Each skill is a managed file that calls `hscaffold` (or, in the bootstrap harness, its script), so the command line stays for CI and for the skills themselves |
| Skills for the engine's generated harness only | The bootstrap harness keeps its terminal commands until P5 is done |
| Keep the terminal commands, documented | Nothing to build, but the owner's request is not met |

## 🔑 Choice

Every command the person runs while working with the harness is a skill called from the chat of each chosen AI coding tool, named after the command and its action in kebab-case (`tickets-approve <refs>`, `tickets-list`, `tickets-prune`). A skill calls the engine's command and shows its output in the chat; a command that asks a confirmation asks it in the chat. The engine renders these skills for every chosen AI coding tool at its scope, as managed files ([REQ-T13-10](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)). The command line stays: CI, hooks and the skills themselves call it, and the documentation names the skill first.

The bootstrap harness of this repository ([D34](../technical/d34-bootstrap-harness-copied-from-simpleerp.md)) gets the same skills now, for its own commands, so that its person does not use the terminal either.

`hscaffold init`, `hscaffold adopt` and the install of `hscaffold` itself run before the project has its skills: the setup skill of the plugin reaches them from the chat, and they stay terminal commands for CI, scripts and closed networks ([D60](d60-claude-desktop-and-chatgpt-desktop.md)).

## 🖋️ Decided by

The owner, on 2026-12-08, in their notes and in the answer "Both" to the question of whether the engine, the bootstrap harness or both get the skills.

## 🌱 Consequences

- [📌 REQ-T13-10](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) requires a skill for every harness command, in each chosen AI coding tool, checked by a test that lists the commands without a skill.
- T6.13 of [P6](../../00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md) renders them, once the ticket, board and release commands of P5 and P6 exist.
- The bootstrap harness wraps each command of `.claude/scripts/` that the person runs in a skill of `.claude/skills/`, on a `feature/harness-*` branch with its test and its rule (TKT-22).

## 🔗 Related

[D30 A requirements interview skill whose record generates the specifications](d30-requirements-interview-skill.md), [D35 AI tool settings and hooks are managed files, specified as T13](../technical/d35-ai-tool-settings-and-hooks-are-managed-files.md), [T13 AI tool settings and hooks](../../03-technical/t13-ai-tool-settings-and-hooks/README.md)

---

⬅️ [D39 The toolchain of each language pack is chosen in the wizard](d39-toolchain-chosen-per-pack-in-the-wizard.md) · ⬆️ [Up](README.md) · ➡️ [D44 A verified assignee before a ticket is planned or run](d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)

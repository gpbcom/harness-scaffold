🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-14 A conversation per ticket in the desktop apps

# 📌 REQ-T05-14 A conversation per ticket in the desktop apps

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Where an AI coding tool documents how a tool creates, names, opens and archives a conversation that its desktop app lists, its adapter must give each open ticket its own conversation, named after the ticket, archived and never deleted once the ticket is done; where it does not, the adapter must list the lack `conversation`, and the engine must keep every ticket reachable by its ID from any conversation instead (Proposed).

## 💭 Why

Following several tickets at once is easier with one conversation each ([D60](../../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)). The vendors document only parts of it, read on 2026-12-29:

- **Claude Code:** `--name` sets "a display name for the session, shown in `/resume` and the terminal title", `--desktop` with `--resume` opens a session in the desktop app, and `--from-pr` opens "the session picker filtered to sessions linked to a specific pull request" ([CLI reference](https://code.claude.com/docs/en/cli-reference.md)). Creating, from a script, a session that the desktop app lists is not documented, and the engine's own agents run headless.
- **Codex:** the App Server has `thread/start`, `thread/name/set` and `thread/archive`, but its page does not say whether such a thread shows in the ChatGPT desktop app's list ([App Server](https://learn.chatgpt.com/docs/app-server)).

So the capability is degraded on both until a documented route exists, and nothing the person needs depends on the apps' lists.

## ☑️ Acceptance criteria

1. Given the Claude Code and Codex adapters on 2026-12-29, when their lacks are read, then each lists `conversation`, with its replacement and the words "not documented" ([REQ-T05-13](req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)).
2. Given the lack, when a ticket's moment is reported (a progress report, a notification, a babysitting table), then the report names the ticket's ID, its pull request's address when it has one, and the skill to call with the ID in any conversation ([REQ-T06-25](../../t06-orchestrator/requirements/req-t06-25-the-notification-sink.md), [UC-F6-08](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md)).
3. Given Claude Code, when a ticket has a pull request, then the report also gives `claude --from-pr <number>` to find the sessions the tool linked to it, as a hint the person may use.
4. Given an adapter that does not lack `conversation`, when a ticket opens, then the conversation is named `<ID> <title>` (`T6.03 Board in the terminal`); when the ticket is done, it is archived, never deleted; the map from ticket to conversation is kept on the machine, outside the tracked files (Proposed: `.git/hscaffold/conversations.json`).
5. Given an adapter that lacks `conversation`, when any command runs, then no session or thread is created by the engine for it, and nothing else changes ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
6. Given a vendor documents a route later, when the capability is turned on in an adapter, then a trial on the real app records that the conversation shows in its list, under its name, after a restart, and the adapter's tests cite that record.

## 📊 Measure

Reports of a ticket's moment without its ID and its next skill: 0. Conversations created by the engine through an undocumented route: 0.

## 🚦 Priority

Could.

## 🔗 Capabilities served

[T5 AI coding tool adapters](../README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md).

## 🧪 Tests

The contract suite checks that each adapter lacks `conversation` or implements its profile. The reports and notifications of a sample run are checked for the ticket's ID, the address and the skill. On Windows, macOS and Linux.

## ❓ Open questions

None. Criterion 4 waits for a vendor's documented route.

---

⬅️ [REQ-T05-13 The desktop capabilities of the adapters, each lack reported](req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-15 The neutral agent pack is rendered into every adapter](req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)

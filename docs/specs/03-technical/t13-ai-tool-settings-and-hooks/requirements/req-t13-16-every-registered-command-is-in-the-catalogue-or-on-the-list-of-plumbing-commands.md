🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-16 Every registered command is in the catalogue or on the list of plumbing commands

# 📌 REQ-T13-16 Every registered command is in the catalogue or on the list of plumbing commands

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every command registered on `hscaffold`'s command line must be in the catalogue of harness commands, of the kind
`person` or `terminal`, or on a short, named list of plumbing commands that a tool, a hook or CI runs and never a
person, and a test must fail, naming the command, when one is in neither
([D68](../../../06-decisions/product/d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md)).

## 💭 Why

A command a person runs is a skill of each chosen AI coding tool
([REQ-T13-10](req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md),
[D40](../../../06-decisions/product/d40-every-harness-command-is-a-skill.md)), but the check of its skills judges only
the commands the catalogue lists. On 2027-01-01 the catalogue held 23 entries while 62 registered commands were in
neither the catalogue nor any list, so a person was sent to a terminal for them and no check said so
([D68](../../../06-decisions/product/d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md)).

## ☑️ Acceptance criteria

1. Given the engine's command line, when the test walks every registered command, a command with an action and a group that runs something of its own alike, then each one is found in the catalogue `harness-commands` by its words, or on the list of plumbing commands, and any other fails the test, named by its words.
2. Given the list of plumbing commands, when it is read, then it holds only `hook <name>` (the hooks of each AI coding tool, [REQ-T13-01](req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)), `git-hook <name>` (the Git hooks), `status-line` ([REQ-T13-06](req-t13-06-the-status-line.md)), `mcp serve` (started by the apps, [REQ-T06-24](../../t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md)), and (Proposed) `spec retro gate`, run by the done check, and `spec retro findings`, run by the retro-spec workflow; each entry says who runs it. (Proposed) The list is a section of its own of `src/hscaffold/conf/app.yaml`, `plumbing-commands`, since data is never written in the code.
3. Given a catalogue entry or a plumbing entry whose words name no registered command, when the test runs, then it fails and names the entry. `install`, which is not a command of `hscaffold`, is the one entry with no words, and is not judged.
4. Given the commands registered on 2027-01-01 that were in neither list, when the ticket that brings this requirement is done, then each one that is not plumbing is in the catalogue of the kind `person`, with its template in `src/hscaffold/conf/templates/adapter/ai/command/` and its skill in each chosen tool ([REQ-T13-10](req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) criteria 1 and 4): `ticket diff`, `fixup`, `review`, `setup` and `status`; `board gantt`, `refresh` and `sync`; `credentials set`, `show` and `remove`; `own add` and `remove`; `company update`; `pack add`, `update` and `remove`; `rule new`, `enforce`, `check`, `budget` and `add`; `rule pack add`, `off`, `update` and `remove`; the 16 `spec` commands that are not plumbing (`spec init`, `new`, `check`, `generate`, `impact`, `spec change new`, `check`, `merge` and `archive`, `spec gui check`, `mockups` and `screenshots`, `spec retro new`, `check`, `inventory` and `skeleton`) (Proposed); `workflow new`, `update`, `check` and `explain`; `qa doctor`, `personas` and `replay`; `telemetry on` and `off`; `doctor`, `upgrade`, `uninstall`, `whoami` and `interview`.
5. Given a command that asks the person to confirm before it writes, when its entry is read, then it has `confirms: true` and its skill asks in the chat ([REQ-T13-10](req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) criterion 3). (Proposed) `spec change merge` is one of them; the others follow what each command does today, never a guess.
6. Given a new entry, when it is named, then (Proposed) its skill's name follows the entries already there: the group as the catalogue writes it (`tickets-` for `ticket`, as `tickets-approve`), then the action, in kebab-case, such as `tickets-fixup`, `spec-check` and `spec-change-merge`.
7. Given `release`, which a person runs through `board-release` and the generated pipelines run too, when the test runs, then its catalogue entry covers both, and it needs no plumbing entry.
8. Given a command that one of the engine's other skills already runs (`interview` by the interview skill, `rule add` by `rule-add`), when its entry is rendered, then (Proposed) it names that skill and no second skill is written for the same command.

## 📊 Measure

Registered commands in neither the catalogue nor the list of plumbing commands: 0. Entries that name no registered
command, `install` apart: 0. Plumbing entries: 6 at most (Proposed), each with who runs it.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F4 Specifications](../../../02-functional/f04-specifications/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T5 AI coding tool adapters](../../t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

`tests/core/skill/catalog/` walks the real command line against the real catalogue and list; a stand-in command line
with one command added to neither, one catalogue entry and one plumbing entry that name nothing, each fails the test and
is named. A sample project generated with every tool chosen has one skill per person's command. On Windows, macOS and
Linux ([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), ticket T9.77).

## ❓ Open questions

- `rule lesson add`, `update` and `list` are of the kind `terminal`, though `CommandKind.TERMINAL` means a command that
  runs before any skill exists, and a person runs them once the harness is set up. (Proposed) They become of the kind
  `person`; the owner has not ruled on it, and the ticket leaves them as they are until the owner does.
- `credentials set` asks for its secret at a hidden prompt of the terminal, and a secret must never pass through a
  chat or a log ([REQ-T08-03](../../t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
  (Proposed) Its skill never takes the secret as an argument and tells the person to type it at the prompt the command
  opens; where the tool runs the skill with no terminal, the skill reports that the secret must be set from a terminal,
  and the command stays of the kind `person` unless the owner rules otherwise.

---

⬅️ [REQ-T13-15 Writing Claude Code runs go through the tool's sandbox](req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) · ⬆️ [Up](README.md)

🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F6-01 Board in the terminal

# 🖥️ S-F6-01 Board in the terminal

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U05 Product owner](../../../01-users/personas/u05-product-owner.md), [U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U02 Developer](../../../01-users/personas/u02-developer.md).

## 🧭 Purpose

Show, per phase, what is ready to start, planned, running, in review and done, with each open ticket's worktree and pull request, and say in at most three lines what the person can do next.

## 📍 Entry points

`hscaffold board`, `hscaffold board --sync` (after recomputing the columns), and the `board` skill of the AI coding tool, which prints the same screen ([UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md)).

## 🖼️ Mock-up

```text
🗂️ Board  PROJECT roadmap on GitHub Projects        synced 2 min ago        3 running  1 in review
------------------------------------------------------------------------------------------------
P5 Orchestrator and tickets                                                            [done 9/11]
  🏁 Done (9)       T5.01 T5.02 T5.03 T5.04 T5.05 T5.06 T5.07 T5.08 T5.09
  🔄 Running (1)    T5.10 Progress reports        ana     worktree ../p-tickets/T5.10
  👀 In review (1)  T5.11 Resume a stopped run    ben     PR #212  checks: 1 failed

P6 Board, GitFlow and release                                                          [done 2/7]
  🏁 Done (2)       T6.01 T6.02
  🔄 Running (1)    T6.03 Board in the terminal   ana     worktree ../p-tickets/T6.03
  📋 Planned (1)    T6.04 Publish with automerge  ben     plan awaits approval
  🟢 Ready (2)      T6.05 T6.06
  📥 Backlog (1)    T6.07 waits for T6.06

💡 Next
  Ready now: T6.05 (start rule accepts it). Plan with: hscaffold ticket plan T6.05
  In review, checks failed: T5.11, PR #212
  Merged, worktree still there: 2. Free them with: hscaffold board prune
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Header | Text | Project name, tool, age of the data | The age is the cache's, or "live" with `--sync` |
| Phase line | Text | Title, done count | One line per phase |
| Column line | Group | Symbol, name, count, tickets | A column with no ticket is left out |
| Ticket line | Text | ID, title, assignee, worktree or pull request | The assignee shows when a person claimed it ([UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md)) |
| Next | Text | At most three lines | Ready tickets the start rule accepts, failed reviews, merged worktrees |
| `--phase <id>` | Option | All phases | Proposed |
| `--plain`, `--json` | Options | Off | Proposed |

## 🕹️ Actions

The screen takes no key: it prints and ends. The options are `--sync`, `--plain`, `--phase <id>` and `--json`. It never moves a card or changes a ticket ([BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)).

## ♻️ States

- **Loading.** With `--sync`, one progress line: `Syncing the board...` with the tool's name.
- **Empty.** `The roadmap has no phase page yet. Add one under the roadmap folder, then run hscaffold board create.`
- **Partial.** The tool or the host is unreachable: `Warning: GitHub Projects could not be read. Showing the cache, 2 days old.` The pull request cells show `?`.
- **Error.** No data at all: `The board cannot be read: no cache, no tool and no roadmap.` and a non-zero exit code.
- **Done.** The screen above, then the exit code zero.
- **No tool.** `No project-management tool is configured. Columns are computed from the files.`
- **Plain Git.** `PR none (plain Git), branch feature/x`.

## ⌨️ Non-interactive mode

The screen is the same, as plain text, with no colour or cursor control. `--json` prints the board as JSON, and the `harness.yaml` keys `project-management.tool` and `project-management.columns` replace any question ([UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)).

## 📟 Narrow terminals and plain output

Under 80 columns the worktree and pull request move to a second line under each ticket, and long titles are cut with an ellipsis. With `NO_COLOR` or no TTY, the column icons are replaced by the ASCII markers of REQ-T09-07 with the words `done`, `running`, `review`, `planned`, `ready` and `backlog` at the start of each line, and no box drawing is printed. In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

Every column carries its name and count beside its symbol, so colour is never the only signal. A failed check says `failed` in words. The plain form reads in order from left to right, one ticket per line, for a screen reader. Symbols are never the only text on a line.

## 🔗 Shown in

[UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md), [FL-F6-01](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md), [UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) (after a move).

## ❓ Open questions

None.

---

⬆️ [Up](README.md)

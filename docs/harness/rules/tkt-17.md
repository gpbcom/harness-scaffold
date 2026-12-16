# <a id="tkt-17"></a>TKT-17: The board

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-17).

**Rule:**

- The GitHub project **Harness-Scaffold roadmap** (`.claude/harness.json`) mirrors the roadmap: one issue per phase (P0
  to P11), epic and ticket, the tickets as sub-issues of their epic and the epics of their phase, one milestone per
  phase, a **Blocked by** link per prerequisite of the ticket graph, the labels `phase:P0` to `phase:P11`. `python3
  .claude/scripts/github/board.py bootstrap` (the `board-bootstrap` skill, TKT-34) creates them once (resumable) and
  records them in `.claude/github.json`; it finds the phases from the phase pages, however many there are, and stops
  with a clear message while the roadmap has none.
- Every ticket sits in one column: 📥 Backlog (a prerequisite is open), ✅ Ready, 📝 Planned (`/ticket-plan`),
  🔄 Running (`/ticket-run`), 👀 In review (pull request open), 🏁 Done (merged). The workflows move the card;
  `board.py sync` recomputes every column from the repository. A move to 🏁 Done also moves to ✅ Ready each ticket
  that waited on it and can now start, in the same command, with its epic and phase. The extra moves are spaced by the
  board's pause and wait when GitHub throttles. A refused write is reported once and kept pending in the local cache
  `.git/erp/board-items.json`, replayed by the next move or by `board.py sync`. A card in any column but 📥 Backlog
  (a hand move) is left as it is until `board.py sync`, which still repairs every missed or hand-moved card. An epic or
  a phase takes its column from its children: 🏁 Done when all are, 🔄 Running while one is planned, running or in
  review or once some are done, ✅ Ready when one can start, 📥 Backlog otherwise; a parent whose children only wait
  never shows as Running.
- **The board follows each merge by itself** (L-93). `automerge.yml` cannot move a card: its token never writes on a
  project that belongs to a user. So `tickets.py watch`, after each report, and `tickets.py sync`, which every session
  start runs (TKT-25), start `board.py sync` as soon as a done ticket is missing from the last complete sync, and print
  one 📌 line. The sync runs in the background, its log in `.git/erp/board-sync.log`, so that a report never waits for
  GitHub; one cut off half-way is started again, and none is started once the board is up to date. One `board.py`
  writes at a time (`.git/erp/locks/board.lock`), and each file is replaced in one step, so that a command reading it
  during a sync never finds it empty. The local cache shows each card where GitHub holds it: a move never
  records a column for a card it did not move.
- **What is done is closed on GitHub**, so that a phase never looks open once its work is merged: a merged ticket's
  issue, an epic whose tickets are all done, a phase whose epics are all done, and the milestone of a done phase.
  `automerge.yml` closes them at the merge (TKT-15); `board.py sync` closes whatever is still open, the milestones
  included, and closes each once.
- **Moving a card never changes a tracked file.** `.claude/github.json` records only what exists on GitHub (the
  project, the issues, the links, the milestones, the cards' ids); each card's column and the closed issues change at
  every run, so they live in the local cache `.git/erp/board-items.json`. Otherwise every run would leave the tracked
  state changed, and `ticket_tree.py prepare` would refuse to start the next ticket.
- **The board follows the specifications.** Whenever the roadmap pages, the ticket graph or the specifications they cite
  change on `develop`, `python3 .claude/scripts/github/board.py refresh` is run, by the `board-refresh` skill
  (`--dry-run` first): it creates the new issues and links, and updates every issue whose title, body or roadmap labels
  differ from the pages, and every milestone's dates, keeping the labels a person added.
- The board shows in three places: the project's board view on GitHub, `/board` in the chat (which runs `python3
  .claude/scripts/github/board.py show`), and the Claude Code status line (`.claude/scripts/reports/statusline.py`),
  which reads the local cache `.git/erp/board.json` and never waits for GitHub.

**Why:** with several tickets running, the person needs one place that says what runs, what waits for review and what
can start next, from GitHub, from VS Code and from the terminal alike.

**Check:** the tests of `tests/harness/statusline/`, `tests/harness/board/test_board_sync.py` (the milestone of a
done phase is closed, once), `tests/harness/board/merges/` (a merge is followed by the watch and by the sync of the
branches, again after a cut, never twice, one write at a time), `tests/harness/board/state/` (a reader never sees a
file half written) and `tests/harness/board/unblocking/` (the Done move's
extra moves, their pacing, the pending writes, no card shown in a column GitHub does not hold) pass; `board.py bootstrap --dry-run` counts every phase, epic and ticket of the roadmap,
on a fixture roadmap of eleven phases.

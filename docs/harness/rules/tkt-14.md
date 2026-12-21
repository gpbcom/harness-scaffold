# <a id="tkt-14"></a>TKT-14: EXPLAIN.md and IMPLEMENTATION.md

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-14).

**Rule:** when the ticket is done, before its single commit (TKT-5), the **explainer** writes two documents in
`docs/tickets/<ID>/`, from the templates of `.claude/skills/ticket/templates/`:

- **`EXPLAIN.md`: how it works.** What the ticket delivers; how the mechanism works, step by step in the order it runs,
  each step linked to the file and line that does it; the files and lines changed; how to test it; the evidence; the
  assumptions accepted and the follow-ups. The table of files and line ranges is written between the
  `<!-- changes -->` markers by `python3 .claude/scripts/tickets/ticket_tree.py changes --ticket <ID> --write`, never by
  hand, and leaves out the ticket's own folder and every file of a `.graphify/` folder, which `finish` never commits
  (TKT-29). **A generated file gets one link to the file and `🔄 generated`, never its line ranges**: a lock file
  (`uv.lock`, `pnpm-lock.yaml`, `package-lock.json`, `.terraform.lock.hcl`). Any other file shows at most 20 line
  links, then `… and <n> more`.
- **`IMPLEMENTATION.md`: why this way.** The constraints any solution had to respect, then one section per decision:
  the option chosen, its real alternatives, what speaks for and against each in this repository (a rule, a budget, an
  acceptance criterion, the existing code), the trade-off accepted and when to revisit it.
- **Every file and every line they mention is a clickable link**, relative to `docs/tickets/<ID>/`:
  `[`path/file.py:42`](../../../path/file.py#L42)` for a line, `#L42-L50` for a range, no fragment for a whole file.
  A path in plain text or in backticks alone is refused; paths in fenced command blocks are commands and stay as they
  are. A deleted file, which has no line left to open, is the one exception.
- The decisions come from the workers, who report each choice where a reasonable alternative existed (choice,
  alternatives, trade-off, file and line), from `PLAN.md`, and from the explainer's reading of the diff. The reviewer
  checks them with the assumptions. Nothing is invented: an unknown reason is written as an open point (TKT-8).

**Why:** the person reviews in under an hour, the pace the roadmap counts on, and the next developer, person or agent,
inherits the code: one needs to know where things are and how they work, the other why
they are this way and what changing them would cost. A line of a graph or of a lock file is nothing a reader
opens: listing every hunk of T1.11's `backend/.graphify/graph.svg` made one row of its `EXPLAIN.md` 1.1 million
characters long, and the document 2.4 MB.

**Check:** `python3 .claude/scripts/tickets/ticket_tree.py docs --ticket <ID>` prints nothing before the commit (the
changes table is up to date, no placeholder is left, every file and line is a link, and every link opens an existing
file at a line inside it); `ticket_tree.py finish` refuses to commit otherwise, and the workflow sends its problems back
to the explainer once. `tests/harness/ticket_tree/changes/test_ticket_tree_changes_generated.py` proves that a
generated file gets one link and `🔄 generated`, that a graph is left out, and that a long lines cell is cut after 20 links. Both files have every section of their template, and
`grep -n 'tkt-14' .claude/rules/tickets.md docs/harness/rules/tkt-14.md` finds the index entry and the heading.

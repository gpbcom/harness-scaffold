# <a id="tkt-22"></a>TKT-22: Every rule names what enforces it

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-22).

**Rule:**

- Every rule (TKT) has an entry in `.claude/rules/enforcement.json`: the tests, scripts, hooks,
  workflows, CI jobs and agents that enforce it, each with what it checks, and every file it names exists.
- At least one enforcer of each rule is not an agent's reading: a test, a script, a hook, a workflow or a CI job. A
  rule checked by reading only is a wish.
- An obligation a specification puts on the code is enforced where the code is built: in the ticket harness. The
  screens of a front-end ticket are checked by the ticket check, the plan check and the reviewer (TKT-21).
- A new rule, or a gap closed, adds its entry in the same change.
- **Every gap met is a lesson** of `docs/tickets/LESSONS.md`, the record of what happened, which only
  `python3 .claude/scripts/reports/lessons.py` writes. Whoever meets a problem the harness caused or let through (the
  coordinator, an agent's report, a failed CI job) records it the day it is met with `lessons.py add`: its ID
  (`L-<nn>`, never reused), what was seen, what happened, the cause and the fix if there is one. The branch that closes
  it runs `lessons.py update <ID> --status closed --fix ... --test ... --rule ...`, which refuses unless the test exists
  and the rule lists it among its enforcers here. A lesson handled by a habit of the session stays 🟡 worked around
  until a test and a rule hold it. The harness cites a lesson by its ID, and the efficiency report of each phase ranks
  the open ones (`lessons.py list --open`, TKT-30).
- **No check counts the rules by hand.** The rules are numbered TKT-1 to TKT-n without a gap or a repeat, each with its
  page, and the tests read that from the files: a ticket that adds a rule (with the next free ID) changes no test.
- **The rules are a short index and one page per rule** (LV-P0-08). The index `.claude/rules/tickets.md`, which every
  session loads, holds one entry per rule: its anchor `tkt-<n>`, its ID linked to its page, its title and a statement
  of at most three lines. The full text, **Rule**, **Why** and **Check**, is the page `docs/harness/rules/tkt-<n>.md`,
  under the heading `# <a id="tkt-<n>"></a>TKT-<n>: <title>`, read when the rule is applied;
  `docs/harness/rules/README.md` says what the rules work on and how they change. A rule that changes changes its
  page, and its statement when the change is one the statement says.
- **What every session loads stays under a byte budget:** `CLAUDE.md`, `AGENT.md` and every `.claude/rules/*.md`
  together at most **48,500 bytes**, and the index at most **12,000**. The budget was set at about a tenth above their
  size when the index was made (42,436 bytes, the index 10,291), at 47,000, and raised to 48,500 on 2026-11-29 by
  T1.38 for the D576 rules of `AGENT.md` (one `enums.py` per folder, grouped exceptions, `test_enums.py`), once their
  transition text was trimmed. A change that would pass it shortens what it adds to those files, or raises the budget
  here with its reason.

**Why:** a rule without an enforcer is found missing only when it has already failed: a front-end ticket would merge
with its screens untested, and nobody would see it before the next phase. Every session, the main one and each of the
1,647 agent steps of P0, loaded the whole text of the rules: 100,814 bytes of instructions during P0, 66,216 of them
the rules, and 128,758 (93,659) once the levers of P0 were merged, read whether or not a rule applied
([the P0 report](../../tickets/HARNESS-EFFICIENCY-P0.md), LV-P0-08). The reasons behind the checks were
lost too: the runner agent and a dozen harness files cited lessons of a page that only existed in the harness this
one was copied from, and two of them (L-44, L-45) were recorded nowhere, so a problem met twice was fixed twice.

**Check:** `tests/harness/wiring/test_enforcement.py` fails when a rule has no entry, an entry names a rule that does
not exist or a file that does not exist, a rule has only agents as enforcers, or the rules are not numbered TKT-1 to
TKT-n with their pages; it passes, unchanged, on an index with one more rule. `tests/harness/rules/test_rules_index.py`
fails when the files every session loads pass their byte budget, an index entry links no page or a page of another
rule, a page has no entry, a page lacks its heading, its Rule, its Why or its Check, or a statement is longer than
three lines. `tests/harness/lessons/` fails when `LESSONS.md` is not in the shape `lessons.py` writes, an ID appears
twice, a closed lesson lacks its fix, its test or the rule that lists it, or the harness cites a lesson the page does
not hold, and checks the repository's own page (`lessons.py check` prints nothing).

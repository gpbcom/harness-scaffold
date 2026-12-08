# <a id="tkt-34"></a>TKT-34: Every command the person runs is a skill

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-34).

**Rule:**

- **Every harness command the person runs is a skill called from the chat**
  ([D40](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md)): its folder is
  `.claude/skills/<command>-<action>/`, in kebab-case, named after the script and its action (`tickets.py approve`
  is `tickets-approve`, `ticket_tree.py diff` is `ticket-tree-diff`). A script without an action is named after what
  it acts on: `publish.py` pushes a branch, so its skill is `publish-branch`.
- **The commands and their skills are data**, in
  [`.claude/rules/command-skills.json`](../../../.claude/rules/command-skills.json): for each one its skill, the
  command it runs, the arguments the person gives and whether a hook asks the person to confirm it. A command the
  person is told to run is added there, with its skill, in the change that tells them; a command only workflows,
  agents, hooks or CI run is not.
- **A skill only runs its command.** It passes the person's arguments through unchanged, runs the command from the
  repository root (the top of the checkout the session works in), relays its output in full, says what failed when
  the exit code is not 0, and adds no behaviour of its own. Its `description` says when to use it. **A command that
  asks a confirmation asks it in the chat**: `tickets-approve` says that the PreToolUse hook asks the person first,
  and the approval stays theirs (TKT-3, TKT-20).
- **The person is told to call the skill, never to type the command.** `CLAUDE.md`, `README.md`,
  `.claude/rules/tickets.md` and every other skill name the skill (`the tickets-approve <refs> skill`); only the
  skill that wraps a command names it. The rule pages of `docs/harness/` name the skill where they tell the person to
  act, and may still describe the script behind it.
- The command line stays: workflows, agents, hooks, CI and the skills themselves call the scripts, unchanged
  (TKT-33).

**Why:** the owner asked on 2026-12-08: "No Python command run from the terminal. All MUST be skills called from the
chat window (example: `python3 .claude/scripts/tickets/tickets.py approve <refs>` BECOMES: `tickets-approve
<refs>`)", for the engine and for this bootstrap harness alike (D40). Twelve commands of the harness were documented
for the person to type, `tickets.py approve`, `list`, `prune`, `branches`, `sync`, `setup` and `check`, `publish.py`,
`board.py bootstrap` and `refresh`, `ticket_tree.py diff` and `progress.py review`, in `CLAUDE.md`, the README, the
index and five skills, so the person left the chat for a terminal at the approval of every group, at every cleanup
and at every code review (L-76).

**Check:** `tests/harness/command_skills/test_command_skills.py` fails when a command of
`.claude/rules/command-skills.json` has no skill, a skill's front matter does not name its folder or does not parse,
a skill does not name its exact command, does not say what failed on an exit code other than 0, or does not ask a
confirmation in the chat when its command is confirmed, and when `CLAUDE.md`, `README.md`, `.claude/rules/tickets.md`
or a skill other than the command's own names a command of the catalogue; it passes, unchanged, on a catalogue with one
more command and its skill. `grep -n 'tkt-34' .claude/rules/tickets.md docs/harness/rules/tkt-34.md` finds the index
entry and the heading.

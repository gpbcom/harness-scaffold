# 🎫 T9.37: The skills for the apps' scheduled tasks, and the scheduled mark

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md)
- [📌 REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📌 REQ-T08-07: An agent never confirms a write for the person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)
- [📝 UC-F6-08: Babysit the open pull requests on a schedule](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md)
- [📏 BR-F5-04: Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📌 REQ-T05-13: The desktop capabilities of the adapters, each lack reported](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)
- [📌 REQ-T05-07: What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T13-10: Every harness command is a skill of each AI coding tool](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)
- [📜 D60: Claude Desktop and ChatGPT Desktop](../../specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)
- [AI tool adapter interface, command skills](../../technical/interfaces/ai-tool.md#command-skills)
- [AI tool adapter interface, desktop capabilities](../../technical/interfaces/ai-tool.md#desktop-capabilities)
- [📌 REQ-T13-01: One catalogue of hooks run through hscaffold](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)
- [Architecture](../../technical/architecture.md#the-six-layers)
- [Security](../../specs/05-non-functional/security.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
<!-- /ticket:specs -->

## 📑 Summary

T9.37 adds three skills, `board-watch`, `board-babysit` and `board-schedule`, rendered for Claude Code and Codex. `board-schedule` is rendered only for adapters whose desktop profile names a scheduler, and it backs a new `hscaffold board schedule` command. That command prints the task (name, prompt, folder, schedule) and each app's form steps from the adapter profile. It refuses cloud tasks and writes no scheduler file. The ticket also adds the scheduled mark `HSCAFFOLD_SCHEDULED`. The root command turns it into the agent mark, so every existing agent refusal (approvals, push gate, release, `rule add`, `adopt --yes`) applies under it. guard-git refuses the person-only operations under the mark, and the git hooks ignore the bypass under it. Wave 1 is eight test-writer tasks. The implementers come next, in order: models, the mark, hooks, adapter rendering, adapter profiles, catalogue and templates, the schedule module, the command. Two doc-writer tasks finish the READMEs. Several README files the plan must update are held by the open ticket T9.42, so this ticket starts once T9.42 lets them go.

## 🧐 Assumptions

- REQ-T13-12, REQ-T08-08, UC-F6-08 and D60's details are proposed, waiting for the owner. Their Proposed names and values are taken as written: `board-schedule`, `hscaffold-babysit`, `HSCAFFOLD_SCHEDULED=1`, hourly on weekdays, the advice on the app's worktree and the report of the cloud lack.
- No page names the command behind `board-schedule`. The roadmap row's paths (`command/board/schedule.py`, `module/board/schedule/`) suggest `hscaffold board schedule`, and the plan says so for the person to approve.
- REQ-T05-13 lists `scheduled-run` as a lack of Claude Code and Codex (no creation by file or API), while REQ-T13-12 renders `board-schedule` for tools that have a desktop scheduler. "Has a desktop scheduler" is read as the two apps whose profile gives a scheduler's name and form steps, not as having the capability `scheduled-run`.
- The skills need entries in the catalogue of harness commands, and the desktop profiles may need the scheduler's steps completed. The row's paths name neither file, so the plan lists any file it changes outside them.
- No page says how the engine recognises a scheduled session without the mark. The conservative side of REQ-T08-08 criterion 3 is taken: a gate always waits for an answer typed in the session.
- T9.49, in the same sprint and not a prerequisite, also reads the scheduled mark. This ticket defines the mark, and T9.49 follows it.
- No page says which values of `HSCAFFOLD_SCHEDULED` other than `1` count as set. The plan takes the conservative side and records it.
- The plan's code areas sit under READMEs that the open ticket T9.42 holds: src/hscaffold/module/rule/README.md, src/hscaffold/conf/README.md, the claude and codex adapter READMEs, and tests/contract/README.md. TKT-29 requires the plan to update them, so K18 and K19 own them, and the ticket starts only once T9.42 lets them go (TKT-16). That breaks the rule that no task gets a file another ticket holds. The alternative was a plan that leaves a README with no owner.
- The planner facts say no folder of the ticket's areas is near the five-file limit. Yet src/hscaffold/command/board/ already holds five Python files (board, branches, create, publish, release), so the command is planned as command/board/schedule/schedule.py, like babysit/ and watch/, not as the row's command/board/schedule.py. tests/command/board/ and tests/extension/adapter/ai/tool/ are also at the limit and get sub-folders.
- TICKET.md reads 'has a desktop scheduler' as 'the profile names a scheduler and its form steps'. DesktopProfile today counts a named scheduler as having scheduled-run, which conflicts with the scheduled-run lack of REQ-T05-13. So has() lists scheduled-run only when a scheduler is named and it is not lacked: Claude Code and Codex name their app's scheduler and still lack scheduled-run.
- A new catalogue field `needs-scheduler` on HarnessCommand marks board-schedule. AiToolAdapter.rendered_commands() leaves it out for a tool whose profile names no scheduler, so doctor's skill check stops asking for it there.
- The command behind board-schedule is `hscaffold board schedule [--tool <id>] [--cloud]`, as TICKET.md suggests from the roadmap row's paths. Its fixed data (the task name, prompt, schedule, permission prompts, always-allow list and the reason a cloud task is refused) is a `board-schedule` section of conf/app.yaml, since AGENT.md puts data in YAML catalogues.
- Any non-empty value of HSCAFFOLD_SCHEDULED, '0' and 'false' included, counts as set: the conservative side.
- The mark makes the engine act as for an agent: the root command sets HSCAFFOLD_AGENT=scheduled in its own process environment. Every existing agent check then refuses under the mark, and module/ticket and the other modules stay unchanged.
- In the hooks, guard-git (wired locally) carries the refusals under the mark: it reads the mark from its environment or from a leading HSCAFFOLD_SCHEDULED=... setting of a simple command. guard-role is left unchanged, because the local settings do not wire it and its settings templates and mappings are T9.42's. The reserved operations listed are those the code already names (gh and glab merge, gh pr ready, workflow run, release create, project item-edit, label delete, removing needs-maintainer-approval) plus `hscaffold release` and `hscaffold ticket approve`. The push and issue approvals rely on the engine's existing HSCAFFOLD_AGENT checks.
- Where the engine cannot tell that a session is scheduled (no mark), it keeps today's behaviour: a gate waits for an answer typed in the session (REQ-T08-08 criterion 3).
- board-babysit and board-schedule are catalogued with confirms true and side-effects true, so Claude Code does not invoke them on its own initiative. A scheduled task's prompt or the person still calls them by name. board-watch is read-only: confirms false, side-effects false.
- The board-babysit skill gives the POSIX form `HSCAFFOLD_SCHEDULED=1 hscaffold board babysit` and the PowerShell form for Windows. The skill check of doctor still finds `hscaffold board babysit` in its body.
- The form steps of each app are worded only from the vendor pages REQ-T13-12 quotes. No menu name those quotes do not give is invented.
- No page names the folder of a Codex scheduler. The no-scheduler test checks that no file appears under ~/.claude/scheduled-tasks/, that no new file appears under ~/.codex/, and that no network connection is attempted.
- docs/technical/interfaces/ai-tool.md, held by T9.42, is not updated by this plan. Its command-skills section may need a line on needs-scheduler once T9.42 is done.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K11](#k11) | 3 of 3 |
| 3 | [K12](#k12), [K13](#k13), [K14](#k14) | 3 of 3 |
| 4 | [K15](#k15), [K19](#k19) | 2 of 2 |
| 5 | [K16](#k16) | 1 of 1 |
| 6 | [K17](#k17) | 1 of 1 |
| 7 | [K18](#k18), [K20](#k20) | 2 of 2 |
| 8 | [K21](#k21) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the scheduled mark and its effect on the engine's agent refusals | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K02](#k02) Tests: the hooks refuse the reserved operations and the bypass under the mark | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K03](#k03) Tests: the needs-scheduler field of a harness command and the scheduler of a desktop profile | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests: the models of the schedule catalogue and of an app's schedule guide | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K05](#k05) Tests: the three skills rendered for Claude Code and Codex, and board-schedule only where a scheduler is | 🧪 test-writer | none | [K13](#k13), [K14](#k14), [K15](#k15) |
| 1 | [K06](#k06) Tests: the contract tests of the command skills follow rendered_commands | 🧪 test-writer | none | [K13](#k13), [K19](#k19) |
| 1 | [K07](#k07) Tests: the board-schedule module, its catalogue section and its errors | 🧪 test-writer | none | [K15](#k15), [K16](#k16) |
| 1 | [K08](#k08) Tests: the board schedule command, and no scheduler file or network call from any command | 🧪 test-writer | none | [K17](#k17) |
| 2 | [K09](#k09) Models: needs-scheduler on HarnessCommand, and the person's scheduler in DesktopProfile | 🐍 implementer | [K03](#k03) | [K13](#k13), [K14](#k14), [K15](#k15), [K19](#k19) |
| 2 | [K10](#k10) Models: BoardScheduleCatalog and ScheduleGuide | 🐍 implementer | [K04](#k04) | [K15](#k15), [K16](#k16), [K19](#k19) |
| 2 | [K11](#k11) The scheduled mark, applied by the root command | 🐍 implementer | [K01](#k01) | [K12](#k12), [K16](#k16), [K18](#k18) |
| 3 | [K12](#k12) Hooks: guard-git refuses the reserved operations under the mark, the git hooks ignore the bypass | 🐍 implementer | [K02](#k02), [K11](#k11) | [K18](#k18) |
| 3 | [K13](#k13) Adapters: render the scheduler-only skills only where a scheduler is | 🐍 implementer | [K05](#k05), [K06](#k06), [K09](#k09) | [K15](#k15), [K19](#k19), [K21](#k21) |
| 3 | [K14](#k14) Adapters: the scheduler and form steps of the Claude and ChatGPT desktop apps | 🐍 implementer | [K05](#k05), [K09](#k09) | [K16](#k16), [K19](#k19) |
| 4 | [K15](#k15) Configuration: the three command entries, the board-schedule catalogue and the three skill templates | 🐍 implementer | [K05](#k05), [K07](#k07), [K09](#k09), [K10](#k10), [K13](#k13) | [K16](#k16), [K18](#k18) |
| 5 | [K16](#k16) Module: BoardSchedule, its catalogue section and its errors | 🐍 implementer | [K07](#k07), [K10](#k10), [K11](#k11), [K14](#k14), [K15](#k15) | [K17](#k17), [K18](#k18) |
| 4 | [K19](#k19) READMEs: skill and board models, the AI adapters, and the contract tests | 📝 doc-writer | [K06](#k06), [K09](#k09), [K10](#k10), [K13](#k13), [K14](#k14) | none |
| 6 | [K17](#k17) Command: hscaffold board schedule | 🐍 implementer | [K08](#k08), [K16](#k16) | [K18](#k18), [K20](#k20), [K21](#k21) |
| 7 | [K18](#k18) READMEs: board, rule hooks, command and configuration | 📝 doc-writer | [K11](#k11), [K12](#k12), [K15](#k15), [K16](#k16), [K17](#k17) | none |
| 7 | [K20](#k20) Manual: the schedule sub-command in the board page | 📝 doc-writer | [K17](#k17) | [K21](#k21) |
| 8 | [K21](#k21) Manual and AI-tool interface: the schedule sub-command and rendered_commands | 📝 doc-writer | [K13](#k13), [K17](#k17), [K20](#k20) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the scheduled mark and its effect on the engine's agent refusals"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the hooks refuse the reserved operations and the bypass under the mark"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the needs-scheduler field of a harness command and the scheduler of a desktop profile"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the models of the schedule catalogue and of an app's schedule guide"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the three skills rendered for Claude Code and Codex, and board-schedule only where a scheduler is"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: the contract tests of the command skills follow rendered_commands"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the board-schedule module, its catalogue section and its errors"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the board schedule command, and no scheduler file or network call from any command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Models: needs-scheduler on HarnessCommand, and the person's scheduler in DesktopProfile"]:::implementer
    K10["K10 · 🐍 implementer<br/>Models: BoardScheduleCatalog and ScheduleGuide"]:::implementer
    K11["K11 · 🐍 implementer<br/>The scheduled mark, applied by the root command"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Hooks: guard-git refuses the reserved operations under the mark, the git hooks ignore the bypass"]:::implementer
    K13["K13 · 🐍 implementer<br/>Adapters: render the scheduler-only skills only where a scheduler is"]:::implementer
    K14["K14 · 🐍 implementer<br/>Adapters: the scheduler and form steps of the Claude and ChatGPT desktop apps"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K15["K15 · 🐍 implementer<br/>Configuration: the three command entries, the board-schedule catalogue and the three skill templates"]:::implementer
    K19["K19 · 📝 doc-writer<br/>READMEs: skill and board models, the AI adapters, and the contract tests"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Module: BoardSchedule, its catalogue section and its errors"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Command: hscaffold board schedule"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>READMEs: board, rule hooks, command and configuration"]:::doc_writer
    K20["K20 · 📝 doc-writer<br/>Manual: the schedule sub-command in the board page"]:::doc_writer
  end
  subgraph W8["Wave 8"]
    direction TB
    K21["K21 · 📝 doc-writer<br/>Manual and AI-tool interface: the schedule sub-command and rendered_commands"]:::doc_writer
  end
  K03 --> K09
  K04 --> K10
  K01 --> K11
  K02 --> K12
  K11 --> K12
  K05 --> K13
  K06 --> K13
  K09 --> K13
  K05 --> K14
  K09 --> K14
  K05 --> K15
  K07 --> K15
  K09 --> K15
  K10 --> K15
  K13 --> K15
  K07 --> K16
  K10 --> K16
  K11 --> K16
  K14 --> K16
  K15 --> K16
  K06 --> K19
  K09 --> K19
  K10 --> K19
  K13 --> K19
  K14 --> K19
  K08 --> K17
  K16 --> K17
  K11 --> K18
  K12 --> K18
  K15 --> K18
  K16 --> K18
  K17 --> K18
  K17 --> K20
  K13 --> K21
  K17 --> K21
  K20 --> K21
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the scheduled mark and its effect on the engine's agent refusals

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/board/schedule/mark/test_mark.py`
- `tests/module/board/schedule/mark/test_refusal.py`
- `tests/command/hscaffold/test_mark.py`

**Done when:** `uv run pytest tests/module/board/schedule/mark tests/command/hscaffold -n 2` is collected and fails only on the missing ScheduledMark and root call; `uv run ruff check` on the three files passes.

**Brief:**

Write the tests of the scheduled mark (REQ-T08-08 criteria 1 to 3 and 8, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md; REQ-T08-04, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md; REQ-T08-07, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md; D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- tests/module/board/schedule/mark/test_mark.py, class TestScheduledMark: `is_set` is true for '1', ' 1 ', '0', 'false' and 'yes', and false for an absent or blank variable. `in_command` is true for ['HSCAFFOLD_SCHEDULED=1', 'hscaffold', 'board', 'babysit'] and for a mark after another setting. It is false when the setting comes after the program, when it is blank, and for words without settings. `apply` with a dict target writes HSCAFFOLD_AGENT='scheduled' and returns True. It keeps an HSCAFFOLD_AGENT that is already set. Without the mark it changes nothing and returns False. Use plain dicts for the environment, never os.environ.
- tests/module/board/schedule/mark/test_refusal.py, class TestScheduledRefusal: with monkeypatch.setenv('HSCAFFOLD_SCHEDULED', '1') and HSCAFFOLD_AGENT removed, `ScheduledMark().apply()` then makes `ApprovalGuard.refuse_agent()` (hscaffold.module.ticket.approval.guard) raise SEApprovalByAgent (hscaffold.module.ticket.approval.exception). Without the mark it raises nothing, which is D47's unchanged behaviour. Build the ApprovalGuard as tests/module/ticket/approval/guard/helpers.py does.
- tests/command/hscaffold/test_mark.py, class TestRootMark: invoke `HscaffoldCommand().application()` (hscaffold.command.hscaffold) with typer.testing.CliRunner, a sub-command that exists today and needs neither network nor a project, and HSCAFFOLD_SCHEDULED=1 set by monkeypatch. After the call, os.environ['HSCAFFOLD_AGENT'] == 'scheduled'. Without the mark HSCAFFOLD_AGENT stays unset.

Follow AGENT.md's Tests section: one Test class per file, no __init__.py, sentence names, no unittest.mock. The tests must fail until K11 lands and pass on Linux, macOS and Windows.

Interface (the tests and the code meet on it): Module `hscaffold.module.board.schedule.mark.mark` (file src/hscaffold/module/board/schedule/mark/mark.py):
class ScheduledMark (no base class):
  VARIABLE: ClassVar[str] = "HSCAFFOLD_SCHEDULED"
  AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"
  AGENT_VALUE: ClassVar[str] = "scheduled"
  SETTING: ClassVar[str] = "HSCAFFOLD_SCHEDULED=1"
  def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ
  def is_set(self) -> bool  # True when VARIABLE holds any value that is not empty once stripped, '0' and 'false' included (the conservative side)
  def in_command(self, words: Sequence[str]) -> bool  # True when one of the leading NAME=value words of a simple command sets VARIABLE to a value not empty once stripped; words from the first word that is no setting on are ignored
  def apply(self, target: Optional[MutableMapping[str, str]] = None) -> bool  # when is_set(): writes AGENT_VALUE to AGENT_VARIABLE of target (os.environ by default) unless it already holds a non-empty value, logs at INFO, returns True; otherwise changes nothing and returns False
  Raises nothing.
Root command: `hscaffold.command.hscaffold.HscaffoldCommand` calls `ScheduledMark().apply()` at the start of every invocation, in its root Typer callback, before any sub-command runs. Every engine check of HSCAFFOLD_AGENT then refuses under the mark as under an agent's mark: ApprovalGuard.refuse_agent of hscaffold.module.ticket.approval.guard raising SEApprovalByAgent, the push gate, the release, `rule add`, and `adopt --yes` raising SEInstallAgentConfirmationError.

### <a id="k02"></a>K02: Tests: the hooks refuse the reserved operations and the bypass under the mark

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/guard/reserved/test_reserved.py`
- `tests/module/rule/hook/guard/git/test_scheduled.py`
- `tests/module/rule/hook/git/test_bypass.py`

**Done when:** `uv run pytest tests/module/rule/hook/guard/reserved tests/module/rule/hook/guard/git/test_scheduled.py tests/module/rule/hook/git/test_bypass.py -n 2` is collected and fails only on the missing behaviour; ruff check passes on the three files.

**Brief:**

Write the tests of the hook side of the scheduled mark: REQ-T08-08 criteria 1, 3 and 8 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md), REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) and the catalogue of the refusing hooks of REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).

- tests/module/rule/hook/guard/reserved/test_reserved.py, class TestReservedOperationReader: `find` returns each RESERVED_COMMANDS entry joined by spaces (parametrize). Each is also found after leading settings, with a valued option such as `-R owner/repo` before the verb, as `gh.exe` and in a second simple command. `gh pr edit 3 --remove-label needs-maintainer-approval`, the `=` form, a comma list and upper case each give 'remove the label needs-maintainer-approval'. `gh pr view`, `git status`, `hscaffold board watch` and the removal of another label give None.
- tests/module/rule/hook/guard/git/test_scheduled.py, class TestScheduledGuardGit: build HookEvent values as tests/module/rule/hook/guard/git/test_git.py does and run `asyncio.run(GuardGitHook(environment=...).decide(event, settings))`. With {'HSCAFFOLD_SCHEDULED': '1'} as environment, each reserved operation (gh pr ready, gh workflow run, gh label delete, the label removal, gh pr merge, hscaffold ticket approve, hscaffold release) is refused. The refusal's messages[1] is 'Rule: ' + GuardGitHook.SCHEDULED_RULE. With an empty environment and the command prefixed by `HSCAFFOLD_SCHEDULED=1`, it is refused the same way. With an empty environment and no prefix, `gh pr ready 3` is allowed as today (D47). Under the mark `hscaffold board watch` is allowed.
- tests/module/rule/hook/git/test_bypass.py, class TestScheduledBypass: build the GitHook subclass as tests/module/rule/hook/git/test_git.py does, with environment {'HSCAFFOLD_GITFLOW_BYPASS': '1'}: `bypassed()` is True. With {'HSCAFFOLD_GITFLOW_BYPASS': '1', 'HSCAFFOLD_SCHEDULED': '1'}: False.

AGENT.md Tests rules apply; coroutines run through asyncio.run. The tests fail until K12 lands.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.hook.guard.reserved.reserved` (file src/hscaffold/module/rule/hook/guard/reserved/reserved.py):
class ReservedOperationReader (no base class):
  RESERVED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]] = (('gh','pr','merge'), ('gh','pr','ready'), ('gh','project','item-edit'), ('gh','label','delete'), ('gh','workflow','run'), ('gh','release','create'), ('glab','mr','merge'), ('hscaffold','release'), ('hscaffold','ticket','approve'))
  VALUED_OPTIONS: ClassVar[Tuple[str, ...]]  # the same options as GuardRoleHook.VALUED_OPTIONS
  PROTECTED_LABELS: ClassVar[Tuple[str, ...]] = ('needs-maintainer-approval',)
  LABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = (('gh','pr'), ('gh','issue'))
  def __init__(self, logger: Optional[Logger] = None) -> None
  def find(self, commands: List[List[str]]) -> Optional[str]  # takes the simple commands as ShellCommandReader.commands gives them and returns the first reserved operation, or None when there is none. A RESERVED_COMMANDS entry is returned as its words joined by one space, such as 'gh pr merge'. A `gh pr edit` or `gh issue edit` whose --remove-label names a protected label returns 'remove the label needs-maintainer-approval': `--remove-label x` or `--remove-label=x`, comma lists, any case. Leading NAME=value settings are skipped, the program is matched by its lower-case base name without .exe, and options and their values are skipped.
Module `hscaffold.module.rule.hook.guard.git.git`, class GuardGitHook(GuardHook):
  new ClassVar SCHEDULED_RULE: ClassVar[str] = 'REQ-T08-08, a scheduled run takes no action reserved to a person.'
  def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ, stored as self.environment
  async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision  # signature unchanged. The scheduled check runs first: when ScheduledMark(self.environment).is_set(), or ScheduledMark().in_command(words) is True for one simple command of event.command, and ReservedOperationReader().find(commands) returns an operation, it returns a refusal (HookVerdict.REFUSE) and logs it. The refusal's messages are [f'Refused: a scheduled run cannot run {operation}.', f'Rule: {SCHEDULED_RULE}', 'Allowed: A person runs it in their own session.']. Without the mark every decision is the one of today.
Module `hscaffold.module.rule.hook.git.git`, class GitHook: def bypassed(self) -> bool  # False, with a WARNING log, when ScheduledMark(self.environment).is_set(); otherwise True when HSCAFFOLD_GITFLOW_BYPASS is non-empty, as today.
Both use hscaffold.module.board.schedule.mark.mark.ScheduledMark: ScheduledMark(environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None), with .is_set() -> bool and .in_command(words: Sequence[str]) -> bool. Its VARIABLE is 'HSCAFFOLD_SCHEDULED', and any non-empty value counts.

### <a id="k03"></a>K03: Tests: the needs-scheduler field of a harness command and the scheduler of a desktop profile

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/core/skill/command/test_command.py`
- `tests/model/extension/adapter/ai/desktop/test_desktop.py`

**Done when:** `uv run pytest tests/model/core/skill/command/test_command.py tests/model/extension/adapter/ai/desktop/test_desktop.py -n 2` fails only on the new field and the new has() rule; ruff check passes.

**Brief:**

Extend the model tests for the two model changes. They serve REQ-T13-12 criterion 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), REQ-T05-13 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md) and REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md).

- tests/model/core/skill/command/test_command.py (TestHarnessCommand): keep its six model tests and extend them for `needs_scheduler`. The default is False. 'needs-scheduler': True is accepted by alias and by name. None becomes False. A non-bool such as 'yes' or 1 raises SEHarnessCommandInvalidNeedsScheduler. The round trip serialises as 'needs-scheduler'.
- tests/model/extension/adapter/ai/desktop/test_desktop.py (its existing class): add tests for three profiles. With scheduler, scheduler_steps and a SCHEDULED_RUN lack, the profile validates, has() holds no SCHEDULED_RUN and lacking() holds it. With a scheduler and no lack, has() holds SCHEDULED_RUN, as today. scheduler_steps without a scheduler still raises SEDesktopProfileMissingParent. Keep every existing test passing.

The tests fail until K09 lands.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.skill.command.command`, class HarnessCommand(BaseModel): new field `needs_scheduler: bool = Field(default=False, alias='needs-scheduler', description='Whether the skill is rendered only for a tool whose desktop profile names a scheduler.')`, checked by `@field_validator('needs_scheduler', mode='before') def validate_needs_scheduler(cls, value: JsonValue) -> bool`. None becomes False, and a value that is no bool raises SEHarnessCommandInvalidNeedsScheduler. New exception `SEHarnessCommandInvalidNeedsScheduler(SEInvalidHarnessCommandException)` in hscaffold.model.core.skill.command.exception.harness_command_exceptions, re-exported in the sorted __all__ of hscaffold.model.core.skill.command.exception. The field serialises by alias as 'needs-scheduler'.
Module `hscaffold.model.extension.adapter.ai.desktop.desktop`, class DesktopProfile: `def has(self) -> List[AdapterCapability]` lists AdapterCapability.SCHEDULED_RUN only when `scheduler` is set and `lacks` holds no lack of SCHEDULED_RUN. A profile may therefore name a scheduler and its scheduler_steps (the person's own form in the app) while it lacks SCHEDULED_RUN (creating a run by file or API), with no SEDesktopProfileCapabilityConflict. Every other capability, `lacking()` and the other validators are unchanged; scheduler_steps without a scheduler still raises SEDesktopProfileMissingParent.

### <a id="k04"></a>K04: Tests: the models of the schedule catalogue and of an app's schedule guide

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/module/board/schedule/catalog/test_catalog.py`
- `tests/model/module/board/schedule/guide/test_guide.py`

**Done when:** `uv run pytest tests/model/module/board/schedule -n 2` is collected and fails only on the missing modules; ruff check passes.

**Brief:**

Write a Test&lt;Model> class with the six tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip) for BoardScheduleCatalog and ScheduleGuide. They serve REQ-T13-12 criteria 3, 5 and 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), UC-F6-08 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md) and BR-F5-04 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md).

- BoardScheduleCatalog: test the kebab-case aliases. Parametrize the bad values: an empty or multi-line prompt, a task name that is not kebab-case, empty permissions, a blank always-allow entry, and a bool where a string is expected. The always-allow entries 'hscaffold', 'hscaffold *' and 'Bash(hscaffold:*)' each raise SEBoardScheduleCatalogWideAllow.
- ScheduleGuide: each blank string raises its own exception. Empty steps raise SEScheduleGuideInvalidSteps, and an extra key is refused.

The defaults test checks that every field is required: building with no field raises the model's base exception or a pydantic ValidationError, as tests of other required-field models in tests/model/ do. The tests fail until K10 lands.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.board.schedule.catalog.catalog`, class BoardScheduleCatalog(BaseModel), model_config extra='forbid', frozen=True, validate_by_alias and validate_by_name, serialize_by_alias. All fields are required, and each has its `validate_<field>` (mode='before'):
  task_name: str (alias 'task-name')  # kebab-case, such as 'hscaffold-babysit'
  prompt: str  # one non-empty line, no line break
  schedule: str  # non-empty, such as 'hourly on weekdays'
  permissions: List[str]  # at least one non-empty string: the permission prompts the first run asks
  always_allow: List[str] (alias 'always-allow')  # non-empty strings; an entry that is 'hscaffold', or ends with '*', raises SEBoardScheduleCatalogWideAllow
  cloud_reason: str (alias 'cloud-reason')  # non-empty
Exceptions in hscaffold.model.module.board.schedule.catalog.exception (file board_schedule_catalog_exceptions.py), re-exported in a sorted __all__: SEInvalidBoardScheduleCatalogException(SEInvalidModelException), then its subclasses SEBoardScheduleCatalogInvalidAlwaysAllow, SEBoardScheduleCatalogInvalidCloudReason, SEBoardScheduleCatalogInvalidPermissions, SEBoardScheduleCatalogInvalidPrompt, SEBoardScheduleCatalogInvalidSchedule, SEBoardScheduleCatalogInvalidTaskName, SEBoardScheduleCatalogWideAllow.
Module `hscaffold.model.module.board.schedule.guide.guide`, class ScheduleGuide(BaseModel), extra='forbid', frozen=True, the same alias settings. All fields are required, and each non-empty string is stripped:
  tool: str  # the adapter id, such as 'claude-code'
  display_name: str (alias 'display-name')
  scheduler: str
  steps: List[str]  # at least one
  task_name: str (alias 'task-name')
  prompt: str
  folder: str
  schedule: str
  permissions: List[str]
  always_allow: List[str] (alias 'always-allow')
Exceptions in hscaffold.model.module.board.schedule.guide.exception (file schedule_guide_exceptions.py), re-exported in a sorted __all__: SEInvalidScheduleGuideException(SEInvalidModelException), then its subclasses SEScheduleGuideInvalidAlwaysAllow, SEScheduleGuideInvalidDisplayName, SEScheduleGuideInvalidFolder, SEScheduleGuideInvalidPermissions, SEScheduleGuideInvalidPrompt, SEScheduleGuideInvalidSchedule, SEScheduleGuideInvalidScheduler, SEScheduleGuideInvalidSteps, SEScheduleGuideInvalidTaskName, SEScheduleGuideInvalidTool.
SEInvalidModelException comes from hscaffold.core.exception.

### <a id="k05"></a>K05: Tests: the three skills rendered for Claude Code and Codex, and board-schedule only where a scheduler is

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13), [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/tool/command/test_scheduler.py`
- `tests/extension/adapter/ai/tool/command/test_template.py`
- `tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py`
- `tests/extension/adapter/ai/codex/desktop/test_desktop.py`
- `tests/core/skill/catalog/test_catalog.py`

**Done when:** `uv run pytest tests/extension/adapter/ai/tool/command tests/extension/adapter/ai/claude/claude/desktop tests/extension/adapter/ai/codex/desktop tests/core/skill/catalog/test_catalog.py -n 2` fails only on the missing behaviour, templates and catalogue entries; ruff check passes.

**Brief:**

Write the tests of the rendering of the scheduled-task skills. They serve REQ-T13-12 criteria 1 to 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), REQ-T05-13 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) and UC-F6-08 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md).

- tests/extension/adapter/ai/tool/command/test_scheduler.py, class TestSchedulerCommands. ClaudeCodeAdapter().rendered_commands() and CodexAdapter().rendered_commands() hold board-watch, board-babysit and board-schedule. Their command_files(AiToolScope.PROJECT) hold a file for each, at the tool's skills folder. GeminiAdapter() (or any adapter whose profile names no scheduler) holds board-watch and board-babysit but no board-schedule, and command_paths(board-schedule, PROJECT) == [] for it. Its desktop_profile().lacking() holds SCHEDULED_RUN with a replacement. The folder tests/extension/adapter/ai/tool/ is at the five-file limit, hence the command/ sub-folder.
- tests/extension/adapter/ai/tool/command/test_template.py, class TestScheduleTemplates. Read src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. Their front matter names them, and board-watch runs `hscaffold board watch`. board-babysit holds `HSCAFFOLD_SCHEDULED=1 hscaffold board babysit` and the PowerShell form setting `$env:HSCAFFOLD_SCHEDULED`. It says to show the output as it is and that a gate waits for the person's answer typed in the session. It contains no instruction to approve, merge or push: search for the words approve, merge, push outside a sentence that forbids them, the way the test sees fit. board-schedule runs `hscaffold board schedule` and says that nothing is created without the person's yes. It says to ask the app's chat to create exactly that task, local to the project's folder, and to show what the app answered. It says the task runs in the project's folder, not in an app worktree. It says a cloud task is refused through `hscaffold board schedule --cloud`. It never recommends always allowing `hscaffold *`.
- tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py and tests/extension/adapter/ai/codex/desktop/test_desktop.py: replace the tests asserting `scheduler is None` and `scheduler_steps == []`. The profile now names ClaudeCodeAdapter.SCHEDULER (CodexAdapter.SCHEDULER) with SCHEDULER_STEPS as its steps, at least one. It still lacks SCHEDULED_RUN, has() holds no SCHEDULED_RUN, and desktop_gaps() is empty.
- tests/core/skill/catalog/test_catalog.py: the ordered list of person commands gains board-watch, board-babysit and board-schedule after board-release and before claim-take. board-schedule has needs_scheduler True and the other two False.

The tests fail until K13, K14 and K15 land.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.ai.tool`, class AiToolAdapter: new `def rendered_commands(self) -> List[HarnessCommand]` gives the person commands of `self.commands()` in catalogue order. It leaves out each command whose `needs_scheduler` is True when `self.desktop_profile().scheduler` is None. `command_templates(self) -> List[Template]`, `command_files(self, scope: AiToolScope) -> List[FileSpec]` and the side-effect lookup of a command file use it. `command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]` returns [] for a command that rendered_commands leaves out. Every signature is unchanged.
Module `hscaffold.extension.adapter.ai.claude.claude`, class ClaudeCodeAdapter: new `SCHEDULER: ClassVar[str]` (the name of the Claude desktop app's scheduled tasks) and `SCHEDULER_STEPS: ClassVar[Tuple[str, ...]]` (the steps of its form, at least one). `desktop_profile()` gives them as `scheduler` and `scheduler_steps`. The profile still lacks SCHEDULED_RUN (DESKTOP_LACKS unchanged), so `desktop_profile().has()` holds no SCHEDULED_RUN and `desktop_gaps()` is empty.
Module `hscaffold.extension.adapter.ai.codex.codex`, class CodexAdapter: the same two ClassVars for the automations of the ChatGPT desktop app, given by `desktop_profile()`, which still lacks SCHEDULED_RUN.
Every other adapter keeps `scheduler` None, so board-schedule is not rendered for it.
The `harness-commands` catalogue of src/hscaffold/conf/app.yaml gains three entries, after board-release and before claim-take:
- board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.
- board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.
- board-schedule: words [board, schedule], arguments '[--tool &lt;id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.
Their templates are src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. HarnessCommand (hscaffold.model.core.skill.command.command) has the field `needs_scheduler: bool` (alias 'needs-scheduler', default False).

### <a id="k06"></a>K06: Tests: the contract tests of the command skills follow rendered_commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/contract/ai/common/test_md.py`
- `tests/contract/ai/opencode/test_scopes.py`
- `tests/contract/ai/skill/test_form.py`
- `tests/contract/ai/skill/test_generation.py`
- `tests/contract/ai/skill/test_lack.py`

**Done when:** `uv run pytest tests/contract/ai -n 2` passes once K13, K14 and K15 land; before, only the new test and the rendered_commands calls fail; ruff check passes on the five files.

**Brief:**

Under REQ-T13-12 criterion 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md) and REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), a skill with needs_scheduler is rendered only for a tool whose desktop profile names a scheduler. Some contract tests expect a skill file for every person command of the catalogue on every tool. Each of the five files listed uses `commands().person_commands()` or `HarnessCommandCatalogFile().read().person_commands()` as the list of skills a tool renders. Change each such use to `adapter.rendered_commands()`, per adapter. Keep the tests that are about the catalogue itself, rather than about what a tool renders, on person_commands. Add one test to tests/contract/ai/skill/test_generation.py: for every adapter, rendered_commands() holds a command with needs_scheduler only when desktop_profile().scheduler is set. Change nothing else.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.ai.tool`, class AiToolAdapter: new `def rendered_commands(self) -> List[HarnessCommand]` gives the person commands of `self.commands()` in catalogue order. It leaves out each command whose `needs_scheduler` is True when `self.desktop_profile().scheduler` is None. `command_templates(self) -> List[Template]`, `command_files(self, scope: AiToolScope) -> List[FileSpec]` and the side-effect lookup of a command file use it. `command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]` returns [] for a command that rendered_commands leaves out. Every signature is unchanged.
Module `hscaffold.extension.adapter.ai.claude.claude`, class ClaudeCodeAdapter: new `SCHEDULER: ClassVar[str]` (the name of the Claude desktop app's scheduled tasks) and `SCHEDULER_STEPS: ClassVar[Tuple[str, ...]]` (the steps of its form, at least one). `desktop_profile()` gives them as `scheduler` and `scheduler_steps`. The profile still lacks SCHEDULED_RUN (DESKTOP_LACKS unchanged), so `desktop_profile().has()` holds no SCHEDULED_RUN and `desktop_gaps()` is empty.
Module `hscaffold.extension.adapter.ai.codex.codex`, class CodexAdapter: the same two ClassVars for the automations of the ChatGPT desktop app, given by `desktop_profile()`, which still lacks SCHEDULED_RUN.
Every other adapter keeps `scheduler` None, so board-schedule is not rendered for it.
The `harness-commands` catalogue of src/hscaffold/conf/app.yaml gains three entries, after board-release and before claim-take:
- board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.
- board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.
- board-schedule: words [board, schedule], arguments '[--tool &lt;id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.
Their templates are src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. HarnessCommand (hscaffold.model.core.skill.command.command) has the field `needs_scheduler: bool` (alias 'needs-scheduler', default False).

### <a id="k07"></a>K07: Tests: the board-schedule module, its catalogue section and its errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/board/schedule/schedule/helpers.py`
- `tests/module/board/schedule/schedule/test_guide.py`
- `tests/module/board/schedule/schedule/test_cloud.py`
- `tests/module/board/schedule/catalog/test_catalog.py`
- `tests/module/board/schedule/exception/test_schedule_errors.py`

**Done when:** `uv run pytest tests/module/board/schedule/schedule tests/module/board/schedule/catalog tests/module/board/schedule/exception -n 2` is collected and fails only on the missing modules; ruff check passes.

**Brief:**

Write the tests of BoardSchedule, the module behind `hscaffold board schedule`. They serve REQ-T13-12 criteria 3 to 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), REQ-T05-13 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), BR-F5-04 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) and D60 (docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).

- helpers.py: a function building a BoardScheduleCatalog and the real adapters ClaudeCodeAdapter(), CodexAdapter() and GeminiAdapter().
- test_guide.py, class TestScheduleGuides:
  - With all three adapters, guides() gives two guides, claude-code then codex, in the order given. Each guide's steps are its adapter's SCHEDULER_STEPS and its folder is the resolved project root. The task name 'hscaffold-babysit', a one-line prompt naming board-babysit, and 'hourly on weekdays' come from the shipped catalogue (BoardScheduleCatalogSection().read()).
  - guides('codex') gives only Codex's guide.
  - guides('gemini') and a list with only GeminiAdapter() raise SEScheduleNoSchedulerError, whose message names board-babysit called by hand.
  - lines(guide) holds the name, the prompt, the folder, the schedule, every step, a line saying to run the task in the project's folder and not in an app worktree, and the permission prompts. It recommends always allowing only `hscaffold board watch` and `hscaffold doctor`, and never `hscaffold *`.
  - show() prints through a TerminalConsole built as the other module tests build one, and returns 0.
  - Nothing is written under tmp_path, apart from the files the test made.
- test_cloud.py, class TestCloudRefusal: show(cloud=True) and refuse_cloud() raise SEScheduleCloudRefusedError. Its message holds the catalogue's cloud_reason (a fresh clone, without the person's credentials or the engine installed) and names the lack scheduled-run.
- catalog/test_catalog.py, class TestBoardScheduleCatalogSection: the shipped app.yaml section reads into a BoardScheduleCatalog. An AppConfigFile on a tmp app.yaml without the section, or with a bad value, raises SEScheduleCatalogUnreadableError. Build the AppConfigFile the way tests/module/board/watch/catalog/test_catalog.py does.
- exception/test_schedule_errors.py, class TestScheduleErrors: each error subclasses SEScheduleError, which subclasses SEError, and is re-exported by hscaffold.module.board.schedule.exception in a sorted __all__.

No unittest.mock. Paths go through pathlib, so the tests pass on all three systems. They fail until K16 lands.

Interface (the tests and the code meet on it): Module `hscaffold.module.board.schedule.exception` (file schedule_errors.py), re-exported in a sorted __all__: SEScheduleError(SEError), the family base, with subclasses SEScheduleCatalogUnreadableError, SEScheduleCloudRefusedError and SEScheduleNoSchedulerError. SEError comes from hscaffold.core.exception.
Module `hscaffold.module.board.schedule.catalog.catalog`, class BoardScheduleCatalogSection:
  SECTION: ClassVar[str] = 'board-schedule'
  def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None  # AppConfigFile is the one BoardWatchCatalogSection of src/hscaffold/module/board/watch/catalog/catalog.py takes
  def read(self) -> BoardScheduleCatalog  # raises SEScheduleCatalogUnreadableError, logged at ERROR, when the section is missing or invalid
Module `hscaffold.module.board.schedule.schedule`, class BoardSchedule:
  def __init__(self, root: Path, adapters: Optional[Sequence[AiToolAdapter]] = None, catalog: Optional[BoardScheduleCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None  # by default, adapters are the AI tools chosen at the project scope of root's harness.yaml (through AdapterLookup) and catalog is BoardScheduleCatalogSection().read(), both read on first use
  def guides(self, tool: Optional[str] = None) -> List[ScheduleGuide]  # one guide per adapter whose desktop_profile().scheduler is set, in adapter order, keeping only the adapter whose ID is tool when tool is given. A guide's fields: tool=adapter.ID, display_name=adapter.DISPLAY_NAME, scheduler and steps from the profile, task_name, prompt, schedule, permissions and always_allow from the catalogue, folder=str(root.resolve()). Raises SEScheduleNoSchedulerError, logged at ERROR, when no guide is left; its message names the lack scheduled-run and its replacement, the person calling board-babysit by hand.
  def lines(self, guide: ScheduleGuide) -> List[str]  # the text shown: the task's name, its prompt, its folder, its schedule, the sentence 'Run it in the project's folder, not in an app worktree: the engine makes its own worktrees.', the numbered steps, the permission prompts, and the always-allow advice naming only the catalogue's always_allow entries
  def refuse_cloud(self) -> None  # raises SEScheduleCloudRefusedError, logged at ERROR, whose message is the catalogue's cloud_reason and names the lack scheduled-run
  def show(self, tool: Optional[str] = None, cloud: bool = False) -> int  # with cloud, calls refuse_cloud(). Otherwise it prints lines(guide) of every guide through the console, logs at INFO and returns 0.
  BoardSchedule writes no file, starts no process and opens no network connection.
Models used: hscaffold.model.module.board.schedule.catalog.catalog.BoardScheduleCatalog (fields task_name, prompt, schedule, permissions, always_allow, cloud_reason; aliases task-name, always-allow, cloud-reason) and hscaffold.model.module.board.schedule.guide.guide.ScheduleGuide (fields tool, display_name, scheduler, steps, task_name, prompt, folder, schedule, permissions, always_allow).
The shipped app.yaml section `board-schedule` holds task-name 'hscaffold-babysit', a one-line prompt calling the board-babysit skill, schedule 'hourly on weekdays', the permission prompts of the first run, always-allow ['hscaffold board watch', 'hscaffold doctor'], and cloud-reason.

### <a id="k08"></a>K08: Tests: the board schedule command, and no scheduler file or network call from any command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/command/board/schedule/test_schedule.py`
- `tests/command/board/schedule/test_untouched.py`
- `tests/command/board/test_board.py`

**Done when:** `uv run pytest tests/command/board/schedule tests/command/board/test_board.py -n 2` is collected and fails only on the missing command; ruff check passes.

**Brief:**

Write the command tests of `hscaffold board schedule`. They serve REQ-T13-12 criteria 3, 6 and 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md) and D60 (docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).

- tests/command/board/schedule/test_schedule.py, class TestScheduleCommand. Use typer.testing.CliRunner on `HscaffoldCommand().application()`, or a Typer app holding the board group, the way tests/command/board/babysit/test_babysit.py does, in a project made with the fixtures of tests/command/board/conftest.py that has Claude Code and Codex chosen. `board schedule` exits 0 and prints 'hscaffold-babysit', the project folder and each app's steps. `board schedule --tool codex` prints only Codex's guide. `board schedule --cloud` exits 1 and names the cloud refusal. ScheduleCommand.NAME == 'schedule'.
- tests/command/board/schedule/test_untouched.py, class TestNoSchedulerTouched: watch the file system and the network. Set HOME and USERPROFILE to a tmp folder and make socket.socket.connect raise, both with monkeypatch. Then run `board schedule`, `board schedule --cloud` and `upgrade --yes`, or the non-interactive upgrade of tests/command/ if `--yes` is not how it runs. Afterwards no file exists under &lt;home>/.claude/scheduled-tasks/, no new file exists under &lt;home>/.codex/, and no connect was attempted.
- tests/command/board/test_board.py: if it lists the sub-commands of the board group, add 'schedule'. Otherwise add one test that `board --help` lists schedule.

The folder tests/command/board/ is at the five-file limit, hence schedule/. The tests fail until K17 lands.

Interface (the tests and the code meet on it): Module `hscaffold.command.board.schedule.schedule` (file src/hscaffold/command/board/schedule/schedule.py), class ScheduleCommand(LifecycleCommand) of hscaffold.command.lifecycle.lifecycle, holding no logic:
  NAME: ClassVar[str] = 'schedule'
  HELP: ClassVar[str]
  TOOL_HELP: ClassVar[str]
  CLOUD_HELP: ClassVar[str]
  def __init__(self, logger: Optional[Logger] = None) -> None
  def callback(self) -> Callable[..., None]  # the bound schedule method
  def register(self, app: typer.Typer) -> None  # adds 'schedule' to the board group
  def schedule(self, ctx: typer.Context, tool: Annotated[Optional[str], typer.Option('--tool', help=ScheduleCommand.TOOL_HELP)] = None, cloud: Annotated[bool, typer.Option('--cloud', help=ScheduleCommand.CLOUD_HELP)] = False) -> None  # self._leave(ctx, BoardSchedule(self._roots().project).show(tool, cloud))
Module `hscaffold.command.board.board`, class BoardCommand: new attribute `schedule: ScheduleCommand`, registered in the board group after babysit.
Module called: hscaffold.module.board.schedule.schedule.BoardSchedule(root: Path, adapters: Optional[Sequence[AiToolAdapter]] = None, catalog: Optional[BoardScheduleCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None), with show(tool: Optional[str] = None, cloud: bool = False) -> int. show prints each app's guide and returns 0. With cloud it raises SEScheduleCloudRefusedError (hscaffold.module.board.schedule.exception), which ErrorReport turns into exit code 1. It raises SEScheduleNoSchedulerError when no chosen tool names a scheduler. It writes no file and opens no connection.

### <a id="k09"></a>K09: Models: needs-scheduler on HarnessCommand, and the person's scheduler in DesktopProfile

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K13](#k13), [K14](#k14), [K15](#k15), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/skill/command/command.py`
- `src/hscaffold/model/core/skill/command/exception/harness_command_exceptions.py`
- `src/hscaffold/model/core/skill/command/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/desktop/desktop.py`

**Done when:** `uv run pytest tests/model/core/skill/command tests/model/extension/adapter/ai/desktop -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/model` passes.

**Brief:**

Add the `needs_scheduler` field to HarnessCommand, with its validator and exception, following AGENT.md's Pydantic models and Exceptions sections. Change DesktopProfile.has() so that a profile can name the app's scheduler and the steps of its form while it still lacks scheduled-run, the creation of a run by file or API. This is the reading of 'has a desktop scheduler' in REQ-T13-12 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md) and REQ-T05-13 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md). Update the docstrings: Attributes, and a Notes bullet on has(). Models never log.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.skill.command.command`, class HarnessCommand(BaseModel): new field `needs_scheduler: bool = Field(default=False, alias='needs-scheduler', description='Whether the skill is rendered only for a tool whose desktop profile names a scheduler.')`, checked by `@field_validator('needs_scheduler', mode='before') def validate_needs_scheduler(cls, value: JsonValue) -> bool`. None becomes False, and a value that is no bool raises SEHarnessCommandInvalidNeedsScheduler. New exception `SEHarnessCommandInvalidNeedsScheduler(SEInvalidHarnessCommandException)` in hscaffold.model.core.skill.command.exception.harness_command_exceptions, re-exported in the sorted __all__ of hscaffold.model.core.skill.command.exception. The field serialises by alias as 'needs-scheduler'.
Module `hscaffold.model.extension.adapter.ai.desktop.desktop`, class DesktopProfile: `def has(self) -> List[AdapterCapability]` lists AdapterCapability.SCHEDULED_RUN only when `scheduler` is set and `lacks` holds no lack of SCHEDULED_RUN. A profile may therefore name a scheduler and its scheduler_steps (the person's own form in the app) while it lacks SCHEDULED_RUN (creating a run by file or API), with no SEDesktopProfileCapabilityConflict. Every other capability, `lacking()` and the other validators are unchanged; scheduler_steps without a scheduler still raises SEDesktopProfileMissingParent.

### <a id="k10"></a>K10: Models: BoardScheduleCatalog and ScheduleGuide

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K15](#k15), [K16](#k16), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/schedule/__init__.py`
- `src/hscaffold/model/module/board/schedule/catalog/__init__.py`
- `src/hscaffold/model/module/board/schedule/catalog/catalog.py`
- `src/hscaffold/model/module/board/schedule/catalog/exception/__init__.py`
- `src/hscaffold/model/module/board/schedule/catalog/exception/board_schedule_catalog_exceptions.py`
- `src/hscaffold/model/module/board/schedule/guide/__init__.py`
- `src/hscaffold/model/module/board/schedule/guide/guide.py`
- `src/hscaffold/model/module/board/schedule/guide/exception/__init__.py`
- `src/hscaffold/model/module/board/schedule/guide/exception/schedule_guide_exceptions.py`

**Done when:** `uv run pytest tests/model/module/board/schedule -n 2` and `uv run pytest tests/convention -n 2` pass; mypy passes on the new package.

**Brief:**

Create the two Pydantic models of the schedule (D37, AGENT.md's Pydantic models, Exceptions and Messages sections): the catalogue of the scheduled task and the guide shown for one app. They serve REQ-T13-12 criteria 3, 5 and 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md) and UC-F6-08 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md). Model them on hscaffold.model.module.board.watch.catalog.catalog.BoardWatchCatalog for the aliases, validators and exception layout. The models import only hscaffold.model and hscaffold.core.exception, and never log.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.board.schedule.catalog.catalog`, class BoardScheduleCatalog(BaseModel), model_config extra='forbid', frozen=True, validate_by_alias and validate_by_name, serialize_by_alias. All fields are required, and each has its `validate_<field>` (mode='before'):
  task_name: str (alias 'task-name')  # kebab-case, such as 'hscaffold-babysit'
  prompt: str  # one non-empty line, no line break
  schedule: str  # non-empty, such as 'hourly on weekdays'
  permissions: List[str]  # at least one non-empty string: the permission prompts the first run asks
  always_allow: List[str] (alias 'always-allow')  # non-empty strings; an entry that is 'hscaffold', or ends with '*', raises SEBoardScheduleCatalogWideAllow
  cloud_reason: str (alias 'cloud-reason')  # non-empty
Exceptions in hscaffold.model.module.board.schedule.catalog.exception (file board_schedule_catalog_exceptions.py), re-exported in a sorted __all__: SEInvalidBoardScheduleCatalogException(SEInvalidModelException), then its subclasses SEBoardScheduleCatalogInvalidAlwaysAllow, SEBoardScheduleCatalogInvalidCloudReason, SEBoardScheduleCatalogInvalidPermissions, SEBoardScheduleCatalogInvalidPrompt, SEBoardScheduleCatalogInvalidSchedule, SEBoardScheduleCatalogInvalidTaskName, SEBoardScheduleCatalogWideAllow.
Module `hscaffold.model.module.board.schedule.guide.guide`, class ScheduleGuide(BaseModel), extra='forbid', frozen=True, the same alias settings. All fields are required, and each non-empty string is stripped:
  tool: str  # the adapter id, such as 'claude-code'
  display_name: str (alias 'display-name')
  scheduler: str
  steps: List[str]  # at least one
  task_name: str (alias 'task-name')
  prompt: str
  folder: str
  schedule: str
  permissions: List[str]
  always_allow: List[str] (alias 'always-allow')
Exceptions in hscaffold.model.module.board.schedule.guide.exception (file schedule_guide_exceptions.py), re-exported in a sorted __all__: SEInvalidScheduleGuideException(SEInvalidModelException), then its subclasses SEScheduleGuideInvalidAlwaysAllow, SEScheduleGuideInvalidDisplayName, SEScheduleGuideInvalidFolder, SEScheduleGuideInvalidPermissions, SEScheduleGuideInvalidPrompt, SEScheduleGuideInvalidSchedule, SEScheduleGuideInvalidScheduler, SEScheduleGuideInvalidSteps, SEScheduleGuideInvalidTaskName, SEScheduleGuideInvalidTool.
SEInvalidModelException comes from hscaffold.core.exception.

### <a id="k11"></a>K11: The scheduled mark, applied by the root command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K12](#k12), [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/schedule/__init__.py`
- `src/hscaffold/module/board/schedule/mark/__init__.py`
- `src/hscaffold/module/board/schedule/mark/mark.py`
- `src/hscaffold/command/hscaffold.py`

**Done when:** `uv run pytest tests/module/board/schedule/mark tests/command/hscaffold -n 2` and `uv run pytest tests/convention -n 2` pass; mypy passes on the changed files.

**Brief:**

Create ScheduledMark and call `ScheduledMark().apply()` from the root Typer callback of HscaffoldCommand. That makes a command run under HSCAFFOLD_SCHEDULED carry the agent mark, so the reserved operations and `--yes` are refused under it as under an agent's mark. Without the mark nothing changes. This applies REQ-T08-08 criteria 1 to 3 and 8 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md), REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). The command stays free of logic: one call, no branch. ScheduledMark logs at DEBUG for its decisions and at INFO when it marks the run, and it never logs a value of the environment. Any non-empty value of HSCAFFOLD_SCHEDULED counts, which is the conservative side and a recorded assumption.

Interface (the tests and the code meet on it): Module `hscaffold.module.board.schedule.mark.mark` (file src/hscaffold/module/board/schedule/mark/mark.py):
class ScheduledMark (no base class):
  VARIABLE: ClassVar[str] = "HSCAFFOLD_SCHEDULED"
  AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"
  AGENT_VALUE: ClassVar[str] = "scheduled"
  SETTING: ClassVar[str] = "HSCAFFOLD_SCHEDULED=1"
  def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ
  def is_set(self) -> bool  # True when VARIABLE holds any value that is not empty once stripped, '0' and 'false' included (the conservative side)
  def in_command(self, words: Sequence[str]) -> bool  # True when one of the leading NAME=value words of a simple command sets VARIABLE to a value not empty once stripped; words from the first word that is no setting on are ignored
  def apply(self, target: Optional[MutableMapping[str, str]] = None) -> bool  # when is_set(): writes AGENT_VALUE to AGENT_VARIABLE of target (os.environ by default) unless it already holds a non-empty value, logs at INFO, returns True; otherwise changes nothing and returns False
  Raises nothing.
Root command: `hscaffold.command.hscaffold.HscaffoldCommand` calls `ScheduledMark().apply()` at the start of every invocation, in its root Typer callback, before any sub-command runs. Every engine check of HSCAFFOLD_AGENT then refuses under the mark as under an agent's mark: ApprovalGuard.refuse_agent of hscaffold.module.ticket.approval.guard raising SEApprovalByAgent, the push gate, the release, `rule add`, and `adopt --yes` raising SEInstallAgentConfirmationError.

### <a id="k12"></a>K12: Hooks: guard-git refuses the reserved operations under the mark, the git hooks ignore the bypass

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K11](#k11) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/guard/reserved/__init__.py`
- `src/hscaffold/module/rule/hook/guard/reserved/reserved.py`
- `src/hscaffold/module/rule/hook/guard/git/git.py`
- `src/hscaffold/module/rule/hook/git/git.py`

**Done when:** `uv run pytest tests/module/rule/hook -n 2` and `uv run pytest tests/convention -n 2` pass; mypy passes on the changed files.

**Brief:**

Create ReservedOperationReader. Make GuardGitHook (the PreToolUse guard wired locally, a refusing hook of REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) refuse each reserved operation when the run carries the scheduled mark, read from its environment or as a leading setting of a simple command. Make GitHook.bypassed() ignore HSCAFFOLD_GITFLOW_BYPASS under the mark. This applies REQ-T08-08 criteria 1 and 3 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md) and REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md). Without the mark every decision stays as today (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Reuse ShellCommandReader for the words and its SETTING pattern. Write the reader's parsing once, not copied from GuardRoleHook: leave GuardRoleHook unchanged. A refusal is logged through GuardHook._refusal, and no command text is logged. The new environment parameter of GuardGitHook is optional, so the existing callers (src/hscaffold/module/rule/hook/flow.py and the tests) are unchanged.

Interface (the tests and the code meet on it): Module `hscaffold.module.rule.hook.guard.reserved.reserved` (file src/hscaffold/module/rule/hook/guard/reserved/reserved.py):
class ReservedOperationReader (no base class):
  RESERVED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]] = (('gh','pr','merge'), ('gh','pr','ready'), ('gh','project','item-edit'), ('gh','label','delete'), ('gh','workflow','run'), ('gh','release','create'), ('glab','mr','merge'), ('hscaffold','release'), ('hscaffold','ticket','approve'))
  VALUED_OPTIONS: ClassVar[Tuple[str, ...]]  # the same options as GuardRoleHook.VALUED_OPTIONS
  PROTECTED_LABELS: ClassVar[Tuple[str, ...]] = ('needs-maintainer-approval',)
  LABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = (('gh','pr'), ('gh','issue'))
  def __init__(self, logger: Optional[Logger] = None) -> None
  def find(self, commands: List[List[str]]) -> Optional[str]  # takes the simple commands as ShellCommandReader.commands gives them and returns the first reserved operation, or None when there is none. A RESERVED_COMMANDS entry is returned as its words joined by one space, such as 'gh pr merge'. A `gh pr edit` or `gh issue edit` whose --remove-label names a protected label returns 'remove the label needs-maintainer-approval': `--remove-label x` or `--remove-label=x`, comma lists, any case. Leading NAME=value settings are skipped, the program is matched by its lower-case base name without .exe, and options and their values are skipped.
Module `hscaffold.module.rule.hook.guard.git.git`, class GuardGitHook(GuardHook):
  new ClassVar SCHEDULED_RULE: ClassVar[str] = 'REQ-T08-08, a scheduled run takes no action reserved to a person.'
  def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ, stored as self.environment
  async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision  # signature unchanged. The scheduled check runs first: when ScheduledMark(self.environment).is_set(), or ScheduledMark().in_command(words) is True for one simple command of event.command, and ReservedOperationReader().find(commands) returns an operation, it returns a refusal (HookVerdict.REFUSE) and logs it. The refusal's messages are [f'Refused: a scheduled run cannot run {operation}.', f'Rule: {SCHEDULED_RULE}', 'Allowed: A person runs it in their own session.']. Without the mark every decision is the one of today.
Module `hscaffold.module.rule.hook.git.git`, class GitHook: def bypassed(self) -> bool  # False, with a WARNING log, when ScheduledMark(self.environment).is_set(); otherwise True when HSCAFFOLD_GITFLOW_BYPASS is non-empty, as today.
Both use hscaffold.module.board.schedule.mark.mark.ScheduledMark: ScheduledMark(environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None), with .is_set() -> bool and .in_command(words: Sequence[str]) -> bool. Its VARIABLE is 'HSCAFFOLD_SCHEDULED', and any non-empty value counts.

### <a id="k13"></a>K13: Adapters: render the scheduler-only skills only where a scheduler is

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K06](#k06), [K09](#k09) | [K15](#k15), [K19](#k19), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/tool.py`
- `tests/contract/ai/common/test_upgrade.py`
- `tests/contract/ai/pack/neutral/test_skill.py`
- `tests/contract/ai/skill/run/test_confirmation.py`
- `tests/contract/ai/skill/run/test_run.py`
- `tests/contract/ai/skill/run/test_missing.py`

**Done when:** `uv run pytest tests/extension/adapter/ai/tool tests/contract/ai tests/engine/skill -n 2` passes once K14 and K15 land; `uv run pytest tests/convention -n 2` and mypy pass.

**Brief:**

Add AiToolAdapter.rendered_commands() and use it in command_templates, command_files, command_paths and the side-effect lookup of a command file. A command with needs_scheduler is then rendered only for an adapter whose desktop profile names a scheduler, and doctor's skill check (src/hscaffold/engine/skill/check.py, which goes through command_paths) stops asking for board-schedule elsewhere. This applies REQ-T13-12 criteria 1 and 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) and REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): a tool without a scheduler already lists the lack scheduled-run in its DESKTOP_LACKS. Log at DEBUG how many commands are left out. Keep every signature.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.ai.tool`, class AiToolAdapter: new `def rendered_commands(self) -> List[HarnessCommand]` gives the person commands of `self.commands()` in catalogue order. It leaves out each command whose `needs_scheduler` is True when `self.desktop_profile().scheduler` is None. `command_templates(self) -> List[Template]`, `command_files(self, scope: AiToolScope) -> List[FileSpec]` and the side-effect lookup of a command file use it. `command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]` returns [] for a command that rendered_commands leaves out. Every signature is unchanged.
Module `hscaffold.extension.adapter.ai.claude.claude`, class ClaudeCodeAdapter: new `SCHEDULER: ClassVar[str]` (the name of the Claude desktop app's scheduled tasks) and `SCHEDULER_STEPS: ClassVar[Tuple[str, ...]]` (the steps of its form, at least one). `desktop_profile()` gives them as `scheduler` and `scheduler_steps`. The profile still lacks SCHEDULED_RUN (DESKTOP_LACKS unchanged), so `desktop_profile().has()` holds no SCHEDULED_RUN and `desktop_gaps()` is empty.
Module `hscaffold.extension.adapter.ai.codex.codex`, class CodexAdapter: the same two ClassVars for the automations of the ChatGPT desktop app, given by `desktop_profile()`, which still lacks SCHEDULED_RUN.
Every other adapter keeps `scheduler` None, so board-schedule is not rendered for it.
The `harness-commands` catalogue of src/hscaffold/conf/app.yaml gains three entries, after board-release and before claim-take:
- board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.
- board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.
- board-schedule: words [board, schedule], arguments '[--tool &lt;id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.
Their templates are src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. HarnessCommand (hscaffold.model.core.skill.command.command) has the field `needs_scheduler: bool` (alias 'needs-scheduler', default False).

Plan change (approved by the person): this task also owns tests/contract/ai/skill/run/test_missing.py, tests/contract/ai/skill/run/test_run.py, tests/contract/ai/skill/run/test_confirmation.py, tests/contract/ai/pack/neutral/test_skill.py and tests/contract/ai/common/test_upgrade.py. Add the three new catalogue entries to their hard-coded lists, in catalogue order after board-release: board-watch and board-babysit everywhere, board-schedule only where the tool names a scheduler (not in COMMAND_SKILLS of test_upgrade.py, since agents-md has none). In test_run.py keep WITH_ARGUMENTS (every command but board-babysit, whose line starts with HSCAFFOLD_SCHEDULED=1). In test_missing.py, parametrise only test_the_paragraph_lies_outside_the_shell_block_and_leaves_its_command_line on test_run.TestRun.WITH_ARGUMENTS; the other tests of the file keep COMMANDS.

### <a id="k14"></a>K14: Adapters: the scheduler and form steps of the Claude and ChatGPT desktop apps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K09](#k09) | [K16](#k16), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/claude.py`
- `src/hscaffold/extension/adapter/ai/codex/codex.py`

**Done when:** `uv run pytest tests/extension/adapter/ai/claude/claude/desktop tests/extension/adapter/ai/codex/desktop -n 2` and `uv run pytest tests/convention -n 2` pass; mypy passes on the two files.

**Brief:**

Give ClaudeCodeAdapter and CodexAdapter the SCHEDULER and SCHEDULER_STEPS ClassVars, and pass them to DesktopProfile in desktop_profile(). DESKTOP_LACKS stays unchanged, so the profile still lacks scheduled-run, creating a run by file or API (REQ-T05-13, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md). Word the steps only from what REQ-T13-12 quotes of the vendors' pages (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md, Why; D60, docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md), and invent no menu name the page does not give.
- Claude desktop app: the Scheduled page's form, or describing the task in a local Desktop session. A local task runs only while the app is open and the computer is awake, and the forms run it at most once an hour. Its schedule, folder and enabled state are changed through the Edit form or by asking Claude.
- ChatGPT desktop app: a scheduled task is created and updated from a ChatGPT or Codex chat. It works with local projects and runs in the project directory: choose that over an isolated worktree. The Codex command line has no Scheduled management interface.
Update the class docstrings' Attributes and Notes.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.ai.tool`, class AiToolAdapter: new `def rendered_commands(self) -> List[HarnessCommand]` gives the person commands of `self.commands()` in catalogue order. It leaves out each command whose `needs_scheduler` is True when `self.desktop_profile().scheduler` is None. `command_templates(self) -> List[Template]`, `command_files(self, scope: AiToolScope) -> List[FileSpec]` and the side-effect lookup of a command file use it. `command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]` returns [] for a command that rendered_commands leaves out. Every signature is unchanged.
Module `hscaffold.extension.adapter.ai.claude.claude`, class ClaudeCodeAdapter: new `SCHEDULER: ClassVar[str]` (the name of the Claude desktop app's scheduled tasks) and `SCHEDULER_STEPS: ClassVar[Tuple[str, ...]]` (the steps of its form, at least one). `desktop_profile()` gives them as `scheduler` and `scheduler_steps`. The profile still lacks SCHEDULED_RUN (DESKTOP_LACKS unchanged), so `desktop_profile().has()` holds no SCHEDULED_RUN and `desktop_gaps()` is empty.
Module `hscaffold.extension.adapter.ai.codex.codex`, class CodexAdapter: the same two ClassVars for the automations of the ChatGPT desktop app, given by `desktop_profile()`, which still lacks SCHEDULED_RUN.
Every other adapter keeps `scheduler` None, so board-schedule is not rendered for it.
The `harness-commands` catalogue of src/hscaffold/conf/app.yaml gains three entries, after board-release and before claim-take:
- board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.
- board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.
- board-schedule: words [board, schedule], arguments '[--tool &lt;id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.
Their templates are src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. HarnessCommand (hscaffold.model.core.skill.command.command) has the field `needs_scheduler: bool` (alias 'needs-scheduler', default False).

### <a id="k15"></a>K15: Configuration: the three command entries, the board-schedule catalogue and the three skill templates

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K07](#k07), [K09](#k09), [K10](#k10), [K13](#k13) | [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`
- `src/hscaffold/conf/templates/adapter/ai/command/board-watch.md`
- `src/hscaffold/conf/templates/adapter/ai/command/board-babysit.md`
- `src/hscaffold/conf/templates/adapter/ai/command/board-schedule.md`

**Done when:** `uv run pytest tests/extension/adapter/ai/tool/command tests/core/skill/catalog tests/module/board/schedule/catalog -n 2` passes once K13 and K16 land, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add the data and the neutral skill templates. They apply REQ-T13-12 criteria 1 to 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), UC-F6-08 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md), BR-F5-04 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), REQ-T08-08 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md) and D60 (docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).

1. In `harness-commands` of src/hscaffold/conf/app.yaml, after board-release and before claim-take, add three entries, each with a one-sentence summary:
   - board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.
   - board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.
   - board-schedule: words [board, schedule], arguments '[--tool &lt;id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.
2. Add a section `board-schedule:`, with a comment line naming REQ-T13-12, read by BoardScheduleCatalogSection into BoardScheduleCatalog:
   - task-name: hscaffold-babysit.
   - prompt: one line that calls the board-babysit skill.
   - schedule: hourly on weekdays.
   - permissions: the permission prompts the first run asks, one for each command the babysit round runs (hscaffold board babysit, hscaffold board watch, hscaffold doctor).
   - always-allow: ['hscaffold board watch', 'hscaffold doctor'].
   - cloud-reason: a cloud scheduled task starts from a fresh clone, without the person's credentials or the engine installed, so the engine refuses it, and this is the lack scheduled-run.
3. Write the three templates in the shape of board-release.md: front matter with name and description using {{ project.name }}, then the check that hscaffold is on the path.
   - board-watch.md runs `hscaffold board watch <arguments>` and shows the output as it is.
   - board-babysit.md runs `HSCAFFOLD_SCHEDULED=1 hscaffold board babysit`, with the PowerShell form `$env:HSCAFFOLD_SCHEDULED = "1"; hscaffold board babysit` for Windows. It shows the table as it is and says that a gate waits for the person's answer typed in the session: the schedule, the task's prompt and an earlier answer never count. It holds no instruction to approve, merge or push.
   - board-schedule.md runs `hscaffold board schedule <arguments>` and shows the task and the steps of the app it runs in. It asks the person in the chat whether the app should create the task. Only after their yes, it asks the app's chat to create exactly that task, local to the project's folder, and shows what the app answered. Without a yes it creates nothing. It says to run the task in the project's folder, not in an app worktree. It lists the permission prompts and recommends 'always allow' only for hscaffold board watch and hscaffold doctor, never for hscaffold * as a whole. For a cloud task it runs `hscaffold board schedule --cloud`, which refuses and says why.
   Markdown files only, no Python. data-placement and kebab-case-files hold.

### <a id="k16"></a>K16: Module: BoardSchedule, its catalogue section and its errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K10](#k10), [K11](#k11), [K14](#k14), [K15](#k15) | [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/schedule/schedule.py`
- `src/hscaffold/module/board/schedule/catalog/__init__.py`
- `src/hscaffold/module/board/schedule/catalog/catalog.py`
- `src/hscaffold/module/board/schedule/exception/__init__.py`
- `src/hscaffold/module/board/schedule/exception/schedule_errors.py`

**Done when:** `uv run pytest tests/module/board/schedule -n 2` and `uv run pytest tests/convention -n 2` pass; mypy passes on src/hscaffold/module/board/schedule.

**Brief:**

Write the module behind `hscaffold board schedule`. It builds one ScheduleGuide per chosen AI tool whose desktop profile names a scheduler, prints the guides, and refuses a cloud task. It never writes a scheduler's file, never starts a process and never calls a scheduler's API. This applies REQ-T13-12 criteria 3 to 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), REQ-T05-13 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), BR-F5-04 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) and D60 (docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md). Model BoardScheduleCatalogSection on hscaffold.module.board.watch.catalog.catalog.BoardWatchCatalogSection. Read harness.yaml and choose the adapters as src/hscaffold/engine/skill/check.py does with AdapterLookup. Follow AGENT.md: Logging (ERROR just before each raise), Messages (one sentence per line, `# noqa: E501`), and Exceptions (SEScheduleError family in schedule_errors.py, re-exported). The file module/board/schedule/__init__.py belongs to K11; leave it as K11 wrote it.

Interface (the tests and the code meet on it): Module `hscaffold.module.board.schedule.exception` (file schedule_errors.py), re-exported in a sorted __all__: SEScheduleError(SEError), the family base, with subclasses SEScheduleCatalogUnreadableError, SEScheduleCloudRefusedError and SEScheduleNoSchedulerError. SEError comes from hscaffold.core.exception.
Module `hscaffold.module.board.schedule.catalog.catalog`, class BoardScheduleCatalogSection:
  SECTION: ClassVar[str] = 'board-schedule'
  def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None  # AppConfigFile is the one BoardWatchCatalogSection of src/hscaffold/module/board/watch/catalog/catalog.py takes
  def read(self) -> BoardScheduleCatalog  # raises SEScheduleCatalogUnreadableError, logged at ERROR, when the section is missing or invalid
Module `hscaffold.module.board.schedule.schedule`, class BoardSchedule:
  def __init__(self, root: Path, adapters: Optional[Sequence[AiToolAdapter]] = None, catalog: Optional[BoardScheduleCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None  # by default, adapters are the AI tools chosen at the project scope of root's harness.yaml (through AdapterLookup) and catalog is BoardScheduleCatalogSection().read(), both read on first use
  def guides(self, tool: Optional[str] = None) -> List[ScheduleGuide]  # one guide per adapter whose desktop_profile().scheduler is set, in adapter order, keeping only the adapter whose ID is tool when tool is given. A guide's fields: tool=adapter.ID, display_name=adapter.DISPLAY_NAME, scheduler and steps from the profile, task_name, prompt, schedule, permissions and always_allow from the catalogue, folder=str(root.resolve()). Raises SEScheduleNoSchedulerError, logged at ERROR, when no guide is left; its message names the lack scheduled-run and its replacement, the person calling board-babysit by hand.
  def lines(self, guide: ScheduleGuide) -> List[str]  # the text shown: the task's name, its prompt, its folder, its schedule, the sentence 'Run it in the project's folder, not in an app worktree: the engine makes its own worktrees.', the numbered steps, the permission prompts, and the always-allow advice naming only the catalogue's always_allow entries
  def refuse_cloud(self) -> None  # raises SEScheduleCloudRefusedError, logged at ERROR, whose message is the catalogue's cloud_reason and names the lack scheduled-run
  def show(self, tool: Optional[str] = None, cloud: bool = False) -> int  # with cloud, calls refuse_cloud(). Otherwise it prints lines(guide) of every guide through the console, logs at INFO and returns 0.
  BoardSchedule writes no file, starts no process and opens no network connection.
Models used: hscaffold.model.module.board.schedule.catalog.catalog.BoardScheduleCatalog (fields task_name, prompt, schedule, permissions, always_allow, cloud_reason; aliases task-name, always-allow, cloud-reason) and hscaffold.model.module.board.schedule.guide.guide.ScheduleGuide (fields tool, display_name, scheduler, steps, task_name, prompt, folder, schedule, permissions, always_allow).
The shipped app.yaml section `board-schedule` holds task-name 'hscaffold-babysit', a one-line prompt calling the board-babysit skill, schedule 'hourly on weekdays', the permission prompts of the first run, always-allow ['hscaffold board watch', 'hscaffold doctor'], and cloud-reason.

### <a id="k19"></a>K19: READMEs: skill and board models, the AI adapters, and the contract tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K06](#k06), [K09](#k09), [K10](#k10), [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/skill/README.md`
- `src/hscaffold/model/module/board/README.md`
- `src/hscaffold/extension/adapter/ai/README.md`
- `src/hscaffold/extension/adapter/ai/claude/README.md`
- `src/hscaffold/extension/adapter/ai/codex/README.md`
- `tests/contract/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/skill`, `--folder src/hscaffold/model/module/board`, `--folder src/hscaffold/extension/adapter/ai`, `--folder src/hscaffold/extension/adapter/ai/claude`, `--folder src/hscaffold/extension/adapter/ai/codex` and `--folder tests/contract` each print nothing.

**Brief:**

Update six READMEs with the readme skill's shape (TKT-29): prose on how it works, the Mermaid diagram updated, and no graph drawn. Write in British English.
- src/hscaffold/model/core/skill/README.md: the needs-scheduler field of HarnessCommand (REQ-T13-10, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md).
- src/hscaffold/model/module/board/README.md: the schedule/ models BoardScheduleCatalog and ScheduleGuide (REQ-T13-12, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md).
- src/hscaffold/extension/adapter/ai/README.md: rendered_commands, board-schedule rendered only where a profile names a scheduler, and the lack scheduled-run with its replacement (REQ-T05-07, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md; REQ-T05-13, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md).
- src/hscaffold/extension/adapter/ai/claude/README.md and src/hscaffold/extension/adapter/ai/codex/README.md: each app's scheduler and form steps in the desktop profile, alongside the lack of scheduled-run.
- tests/contract/README.md: the contract tests now follow rendered_commands.
The planner facts list src/hscaffold/extension/adapter/ai/claude/README.md, src/hscaffold/extension/adapter/ai/codex/README.md and tests/contract/README.md as held by the open ticket T9.42. Edit them only once the start rule lets this ticket run.

### <a id="k17"></a>K17: Command: hscaffold board schedule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K16](#k16) | [K18](#k18), [K20](#k20), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/board/schedule/__init__.py`
- `src/hscaffold/command/board/schedule/schedule.py`
- `src/hscaffold/command/board/board.py`

**Done when:** `uv run pytest tests/command/board -n 2` and `uv run pytest tests/convention -n 2` pass; mypy passes on src/hscaffold/command/board.

**Brief:**

Add ScheduleCommand in the sub-folder command/board/schedule/, because command/board/ already holds five Python files, and register it in BoardCommand after babysit. Follow BabysitCommand (src/hscaffold/command/board/babysit/babysit.py): a command class holds no logic and calls BoardSchedule (AGENT.md, Harness-Scaffold section: Typer only in command/, no branch, loop, try or with). This is the command named by the assumption of TICKET.md for REQ-T13-12 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md) and D60 (docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md). Help texts are full sentences in British English.

Interface (the tests and the code meet on it): Module `hscaffold.command.board.schedule.schedule` (file src/hscaffold/command/board/schedule/schedule.py), class ScheduleCommand(LifecycleCommand) of hscaffold.command.lifecycle.lifecycle, holding no logic:
  NAME: ClassVar[str] = 'schedule'
  HELP: ClassVar[str]
  TOOL_HELP: ClassVar[str]
  CLOUD_HELP: ClassVar[str]
  def __init__(self, logger: Optional[Logger] = None) -> None
  def callback(self) -> Callable[..., None]  # the bound schedule method
  def register(self, app: typer.Typer) -> None  # adds 'schedule' to the board group
  def schedule(self, ctx: typer.Context, tool: Annotated[Optional[str], typer.Option('--tool', help=ScheduleCommand.TOOL_HELP)] = None, cloud: Annotated[bool, typer.Option('--cloud', help=ScheduleCommand.CLOUD_HELP)] = False) -> None  # self._leave(ctx, BoardSchedule(self._roots().project).show(tool, cloud))
Module `hscaffold.command.board.board`, class BoardCommand: new attribute `schedule: ScheduleCommand`, registered in the board group after babysit.
Module called: hscaffold.module.board.schedule.schedule.BoardSchedule(root: Path, adapters: Optional[Sequence[AiToolAdapter]] = None, catalog: Optional[BoardScheduleCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None), with show(tool: Optional[str] = None, cloud: bool = False) -> int. show prints each app's guide and returns 0. With cloud it raises SEScheduleCloudRefusedError (hscaffold.module.board.schedule.exception), which ErrorReport turns into exit code 1. It raises SEScheduleNoSchedulerError when no chosen tool names a scheduler. It writes no file and opens no connection.

### <a id="k18"></a>K18: READMEs: board, rule hooks, command and configuration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K11](#k11), [K12](#k12), [K15](#k15), [K16](#k16), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`
- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/command/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board`, `--folder src/hscaffold/module/rule`, `--folder src/hscaffold/command` and `--folder src/hscaffold/conf` each print nothing.

**Brief:**

Update four READMEs with the readme skill's shape (TKT-29): prose on how it works, the Mermaid diagram updated, and no graph drawn. Write in British English.
- src/hscaffold/module/board/README.md: the new schedule/ package. Cover BoardSchedule, its guides and lines, the cloud refusal, and ScheduledMark with its apply. Say that no scheduler file is written and no scheduler API is called (REQ-T13-12, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md).
- src/hscaffold/module/rule/README.md: ReservedOperationReader, guard-git under the scheduled mark, and the bypass the git hooks ignore under it (REQ-T08-08, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md; REQ-T08-04, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).
- src/hscaffold/command/README.md: `hscaffold board schedule [--tool <id>] [--cloud]`, and the root callback applying the mark.
- src/hscaffold/conf/README.md: the three harness-commands entries with needs-scheduler, the board-schedule section, and the three templates (UC-F6-08, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md; D60, docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).
Edit src/hscaffold/module/rule/README.md and src/hscaffold/conf/README.md as they are on the development branch now.

### <a id="k20"></a>K20: Manual: the schedule sub-command in the board page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K17](#k17) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `docs/manual/f06-board-gitflow-and-release.md`

**Done when:** The help block of the page matches `hscaffold board --help`, and tests/layout/documentation/manual/run/test_run.py passes for f06-board-gitflow-and-release.

**Brief:**

Update the user manual page docs/manual/f06-board-gitflow-and-release.md for the new `hscaffold board schedule` sub-command (REQ-T13-12, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md). In the `hscaffold board --help` console block, after the line `  babysit   Run one round that watches the open pull requests, and plan...`, add the `schedule` line exactly as `uv run hscaffold board --help` prints it (today `  schedule  Show how to create the scheduled babysit task in each app...`). Change nothing else on the page. Done when `uv run pytest tests/layout/documentation/manual -n 2` passes. Write in British English.

### <a id="k21"></a>K21: Manual and AI-tool interface: the schedule sub-command and rendered_commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K13](#k13), [K17](#k17), [K20](#k20) | none |

**Files** (only this task may change them in its wave):

- `docs/manual/f06-board-gitflow-and-release.md`
- `docs/technical/interfaces/ai-tool.md`

**Done when:** uv run pytest tests/layout/documentation/manual tests/layout/documentation/technical/test_interface.py -n 2 passes, test_every_command_appears_in_the_manual[hscaffold-board-schedule], test_every_option_appears_beside_its_command[hscaffold-board-schedule] and test_the_signatures_match_the_class[ai-tool.md] included.

**Brief:**

Document the new `hscaffold board schedule` sub-command and the new `rendered_commands` method, so that the two documentation tests the verifier found failing pass (REQ-T13-12, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md).

1. docs/manual/f06-board-gitflow-and-release.md: in the console block of the section on watching and babysitting the pull requests, after the `$ hscaffold board babysit --help` output and before the closing fence, add `$ hscaffold board schedule --help` and its output exactly as `uv run hscaffold board schedule --help` prints it (Usage line, the summary 'Show how to create the scheduled babysit task in each app that has a scheduler.', and the options `--tool <str>`, `--cloud` and `--help`). After the paragraph that follows the block, add one paragraph: `hscaffold board schedule` shows, for each AI coding tool whose app has a scheduler, how to create the scheduled babysit task there; `--tool` shows the guide of one tool only, by its id; `--cloud` asks for a task that runs in the cloud, which is refused with the reason. Keep the help line K20 added. Change nothing else on the page.
2. docs/technical/interfaces/ai-tool.md: add a row `| `rendered_commands` | Lists the person commands the tool gets a skill or command file for, without those that need a scheduler when the desktop profile names none. |` to the method table, right after the `commands` row, and the line `    def rendered_commands(self) -> List[HarnessCommand]: ...` to the signature block, right after `    def commands(self) -> HarnessCommandCatalog: ...`. Read src/hscaffold/extension/adapter/ai/tool.py for the exact signature. Change nothing else.

Write in British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the scheduled mark and its effect on the engine's agent refusals",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/schedule/mark/test_mark.py",
      "tests/module/board/schedule/mark/test_refusal.py",
      "tests/command/hscaffold/test_mark.py"
    ],
    "brief": "Write the tests of the scheduled mark (REQ-T08-08 criteria 1 to 3 and 8, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md; REQ-T08-04, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md; REQ-T08-07, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md; D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- tests/module/board/schedule/mark/test_mark.py, class TestScheduledMark: `is_set` is true for '1', ' 1 ', '0', 'false' and 'yes', and false for an absent or blank variable. `in_command` is true for ['HSCAFFOLD_SCHEDULED=1', 'hscaffold', 'board', 'babysit'] and for a mark after another setting. It is false when the setting comes after the program, when it is blank, and for words without settings. `apply` with a dict target writes HSCAFFOLD_AGENT='scheduled' and returns True. It keeps an HSCAFFOLD_AGENT that is already set. Without the mark it changes nothing and returns False. Use plain dicts for the environment, never os.environ.\n- tests/module/board/schedule/mark/test_refusal.py, class TestScheduledRefusal: with monkeypatch.setenv('HSCAFFOLD_SCHEDULED', '1') and HSCAFFOLD_AGENT removed, `ScheduledMark().apply()` then makes `ApprovalGuard.refuse_agent()` (hscaffold.module.ticket.approval.guard) raise SEApprovalByAgent (hscaffold.module.ticket.approval.exception). Without the mark it raises nothing, which is D47's unchanged behaviour. Build the ApprovalGuard as tests/module/ticket/approval/guard/helpers.py does.\n- tests/command/hscaffold/test_mark.py, class TestRootMark: invoke `HscaffoldCommand().application()` (hscaffold.command.hscaffold) with typer.testing.CliRunner, a sub-command that exists today and needs neither network nor a project, and HSCAFFOLD_SCHEDULED=1 set by monkeypatch. After the call, os.environ['HSCAFFOLD_AGENT'] == 'scheduled'. Without the mark HSCAFFOLD_AGENT stays unset.\n\nFollow AGENT.md's Tests section: one Test class per file, no __init__.py, sentence names, no unittest.mock. The tests must fail until K11 lands and pass on Linux, macOS and Windows.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.board.schedule.mark.mark` (file src/hscaffold/module/board/schedule/mark/mark.py):\nclass ScheduledMark (no base class):\n  VARIABLE: ClassVar[str] = \"HSCAFFOLD_SCHEDULED\"\n  AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"\n  AGENT_VALUE: ClassVar[str] = \"scheduled\"\n  SETTING: ClassVar[str] = \"HSCAFFOLD_SCHEDULED=1\"\n  def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ\n  def is_set(self) -> bool  # True when VARIABLE holds any value that is not empty once stripped, '0' and 'false' included (the conservative side)\n  def in_command(self, words: Sequence[str]) -> bool  # True when one of the leading NAME=value words of a simple command sets VARIABLE to a value not empty once stripped; words from the first word that is no setting on are ignored\n  def apply(self, target: Optional[MutableMapping[str, str]] = None) -> bool  # when is_set(): writes AGENT_VALUE to AGENT_VARIABLE of target (os.environ by default) unless it already holds a non-empty value, logs at INFO, returns True; otherwise changes nothing and returns False\n  Raises nothing.\nRoot command: `hscaffold.command.hscaffold.HscaffoldCommand` calls `ScheduledMark().apply()` at the start of every invocation, in its root Typer callback, before any sub-command runs. Every engine check of HSCAFFOLD_AGENT then refuses under the mark as under an agent's mark: ApprovalGuard.refuse_agent of hscaffold.module.ticket.approval.guard raising SEApprovalByAgent, the push gate, the release, `rule add`, and `adopt --yes` raising SEInstallAgentConfirmationError.",
    "done_when": "`uv run pytest tests/module/board/schedule/mark tests/command/hscaffold -n 2` is collected and fails only on the missing ScheduledMark and root call; `uv run ruff check` on the three files passes.",
    "interface": "Module `hscaffold.module.board.schedule.mark.mark` (file src/hscaffold/module/board/schedule/mark/mark.py):\nclass ScheduledMark (no base class):\n  VARIABLE: ClassVar[str] = \"HSCAFFOLD_SCHEDULED\"\n  AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"\n  AGENT_VALUE: ClassVar[str] = \"scheduled\"\n  SETTING: ClassVar[str] = \"HSCAFFOLD_SCHEDULED=1\"\n  def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ\n  def is_set(self) -> bool  # True when VARIABLE holds any value that is not empty once stripped, '0' and 'false' included (the conservative side)\n  def in_command(self, words: Sequence[str]) -> bool  # True when one of the leading NAME=value words of a simple command sets VARIABLE to a value not empty once stripped; words from the first word that is no setting on are ignored\n  def apply(self, target: Optional[MutableMapping[str, str]] = None) -> bool  # when is_set(): writes AGENT_VALUE to AGENT_VARIABLE of target (os.environ by default) unless it already holds a non-empty value, logs at INFO, returns True; otherwise changes nothing and returns False\n  Raises nothing.\nRoot command: `hscaffold.command.hscaffold.HscaffoldCommand` calls `ScheduledMark().apply()` at the start of every invocation, in its root Typer callback, before any sub-command runs. Every engine check of HSCAFFOLD_AGENT then refuses under the mark as under an agent's mark: ApprovalGuard.refuse_agent of hscaffold.module.ticket.approval.guard raising SEApprovalByAgent, the push gate, the release, `rule add`, and `adopt --yes` raising SEInstallAgentConfirmationError.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the hooks refuse the reserved operations and the bypass under the mark",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/guard/reserved/test_reserved.py",
      "tests/module/rule/hook/guard/git/test_scheduled.py",
      "tests/module/rule/hook/git/test_bypass.py"
    ],
    "brief": "Write the tests of the hook side of the scheduled mark: REQ-T08-08 criteria 1, 3 and 8 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md), REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) and the catalogue of the refusing hooks of REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).\n\n- tests/module/rule/hook/guard/reserved/test_reserved.py, class TestReservedOperationReader: `find` returns each RESERVED_COMMANDS entry joined by spaces (parametrize). Each is also found after leading settings, with a valued option such as `-R owner/repo` before the verb, as `gh.exe` and in a second simple command. `gh pr edit 3 --remove-label needs-maintainer-approval`, the `=` form, a comma list and upper case each give 'remove the label needs-maintainer-approval'. `gh pr view`, `git status`, `hscaffold board watch` and the removal of another label give None.\n- tests/module/rule/hook/guard/git/test_scheduled.py, class TestScheduledGuardGit: build HookEvent values as tests/module/rule/hook/guard/git/test_git.py does and run `asyncio.run(GuardGitHook(environment=...).decide(event, settings))`. With {'HSCAFFOLD_SCHEDULED': '1'} as environment, each reserved operation (gh pr ready, gh workflow run, gh label delete, the label removal, gh pr merge, hscaffold ticket approve, hscaffold release) is refused. The refusal's messages[1] is 'Rule: ' + GuardGitHook.SCHEDULED_RULE. With an empty environment and the command prefixed by `HSCAFFOLD_SCHEDULED=1`, it is refused the same way. With an empty environment and no prefix, `gh pr ready 3` is allowed as today (D47). Under the mark `hscaffold board watch` is allowed.\n- tests/module/rule/hook/git/test_bypass.py, class TestScheduledBypass: build the GitHook subclass as tests/module/rule/hook/git/test_git.py does, with environment {'HSCAFFOLD_GITFLOW_BYPASS': '1'}: `bypassed()` is True. With {'HSCAFFOLD_GITFLOW_BYPASS': '1', 'HSCAFFOLD_SCHEDULED': '1'}: False.\n\nAGENT.md Tests rules apply; coroutines run through asyncio.run. The tests fail until K12 lands.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.hook.guard.reserved.reserved` (file src/hscaffold/module/rule/hook/guard/reserved/reserved.py):\nclass ReservedOperationReader (no base class):\n  RESERVED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]] = (('gh','pr','merge'), ('gh','pr','ready'), ('gh','project','item-edit'), ('gh','label','delete'), ('gh','workflow','run'), ('gh','release','create'), ('glab','mr','merge'), ('hscaffold','release'), ('hscaffold','ticket','approve'))\n  VALUED_OPTIONS: ClassVar[Tuple[str, ...]]  # the same options as GuardRoleHook.VALUED_OPTIONS\n  PROTECTED_LABELS: ClassVar[Tuple[str, ...]] = ('needs-maintainer-approval',)\n  LABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = (('gh','pr'), ('gh','issue'))\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def find(self, commands: List[List[str]]) -> Optional[str]  # takes the simple commands as ShellCommandReader.commands gives them and returns the first reserved operation, or None when there is none. A RESERVED_COMMANDS entry is returned as its words joined by one space, such as 'gh pr merge'. A `gh pr edit` or `gh issue edit` whose --remove-label names a protected label returns 'remove the label needs-maintainer-approval': `--remove-label x` or `--remove-label=x`, comma lists, any case. Leading NAME=value settings are skipped, the program is matched by its lower-case base name without .exe, and options and their values are skipped.\nModule `hscaffold.module.rule.hook.guard.git.git`, class GuardGitHook(GuardHook):\n  new ClassVar SCHEDULED_RULE: ClassVar[str] = 'REQ-T08-08, a scheduled run takes no action reserved to a person.'\n  def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ, stored as self.environment\n  async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision  # signature unchanged. The scheduled check runs first: when ScheduledMark(self.environment).is_set(), or ScheduledMark().in_command(words) is True for one simple command of event.command, and ReservedOperationReader().find(commands) returns an operation, it returns a refusal (HookVerdict.REFUSE) and logs it. The refusal's messages are [f'Refused: a scheduled run cannot run {operation}.', f'Rule: {SCHEDULED_RULE}', 'Allowed: A person runs it in their own session.']. Without the mark every decision is the one of today.\nModule `hscaffold.module.rule.hook.git.git`, class GitHook: def bypassed(self) -> bool  # False, with a WARNING log, when ScheduledMark(self.environment).is_set(); otherwise True when HSCAFFOLD_GITFLOW_BYPASS is non-empty, as today.\nBoth use hscaffold.module.board.schedule.mark.mark.ScheduledMark: ScheduledMark(environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None), with .is_set() -> bool and .in_command(words: Sequence[str]) -> bool. Its VARIABLE is 'HSCAFFOLD_SCHEDULED', and any non-empty value counts.",
    "done_when": "`uv run pytest tests/module/rule/hook/guard/reserved tests/module/rule/hook/guard/git/test_scheduled.py tests/module/rule/hook/git/test_bypass.py -n 2` is collected and fails only on the missing behaviour; ruff check passes on the three files.",
    "interface": "Module `hscaffold.module.rule.hook.guard.reserved.reserved` (file src/hscaffold/module/rule/hook/guard/reserved/reserved.py):\nclass ReservedOperationReader (no base class):\n  RESERVED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]] = (('gh','pr','merge'), ('gh','pr','ready'), ('gh','project','item-edit'), ('gh','label','delete'), ('gh','workflow','run'), ('gh','release','create'), ('glab','mr','merge'), ('hscaffold','release'), ('hscaffold','ticket','approve'))\n  VALUED_OPTIONS: ClassVar[Tuple[str, ...]]  # the same options as GuardRoleHook.VALUED_OPTIONS\n  PROTECTED_LABELS: ClassVar[Tuple[str, ...]] = ('needs-maintainer-approval',)\n  LABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = (('gh','pr'), ('gh','issue'))\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def find(self, commands: List[List[str]]) -> Optional[str]  # takes the simple commands as ShellCommandReader.commands gives them and returns the first reserved operation, or None when there is none. A RESERVED_COMMANDS entry is returned as its words joined by one space, such as 'gh pr merge'. A `gh pr edit` or `gh issue edit` whose --remove-label names a protected label returns 'remove the label needs-maintainer-approval': `--remove-label x` or `--remove-label=x`, comma lists, any case. Leading NAME=value settings are skipped, the program is matched by its lower-case base name without .exe, and options and their values are skipped.\nModule `hscaffold.module.rule.hook.guard.git.git`, class GuardGitHook(GuardHook):\n  new ClassVar SCHEDULED_RULE: ClassVar[str] = 'REQ-T08-08, a scheduled run takes no action reserved to a person.'\n  def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ, stored as self.environment\n  async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision  # signature unchanged. The scheduled check runs first: when ScheduledMark(self.environment).is_set(), or ScheduledMark().in_command(words) is True for one simple command of event.command, and ReservedOperationReader().find(commands) returns an operation, it returns a refusal (HookVerdict.REFUSE) and logs it. The refusal's messages are [f'Refused: a scheduled run cannot run {operation}.', f'Rule: {SCHEDULED_RULE}', 'Allowed: A person runs it in their own session.']. Without the mark every decision is the one of today.\nModule `hscaffold.module.rule.hook.git.git`, class GitHook: def bypassed(self) -> bool  # False, with a WARNING log, when ScheduledMark(self.environment).is_set(); otherwise True when HSCAFFOLD_GITFLOW_BYPASS is non-empty, as today.\nBoth use hscaffold.module.board.schedule.mark.mark.ScheduledMark: ScheduledMark(environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None), with .is_set() -> bool and .in_command(words: Sequence[str]) -> bool. Its VARIABLE is 'HSCAFFOLD_SCHEDULED', and any non-empty value counts.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the needs-scheduler field of a harness command and the scheduler of a desktop profile",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/skill/command/test_command.py",
      "tests/model/extension/adapter/ai/desktop/test_desktop.py"
    ],
    "brief": "Extend the model tests for the two model changes. They serve REQ-T13-12 criterion 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), REQ-T05-13 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md) and REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md).\n\n- tests/model/core/skill/command/test_command.py (TestHarnessCommand): keep its six model tests and extend them for `needs_scheduler`. The default is False. 'needs-scheduler': True is accepted by alias and by name. None becomes False. A non-bool such as 'yes' or 1 raises SEHarnessCommandInvalidNeedsScheduler. The round trip serialises as 'needs-scheduler'.\n- tests/model/extension/adapter/ai/desktop/test_desktop.py (its existing class): add tests for three profiles. With scheduler, scheduler_steps and a SCHEDULED_RUN lack, the profile validates, has() holds no SCHEDULED_RUN and lacking() holds it. With a scheduler and no lack, has() holds SCHEDULED_RUN, as today. scheduler_steps without a scheduler still raises SEDesktopProfileMissingParent. Keep every existing test passing.\n\nThe tests fail until K09 lands.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.skill.command.command`, class HarnessCommand(BaseModel): new field `needs_scheduler: bool = Field(default=False, alias='needs-scheduler', description='Whether the skill is rendered only for a tool whose desktop profile names a scheduler.')`, checked by `@field_validator('needs_scheduler', mode='before') def validate_needs_scheduler(cls, value: JsonValue) -> bool`. None becomes False, and a value that is no bool raises SEHarnessCommandInvalidNeedsScheduler. New exception `SEHarnessCommandInvalidNeedsScheduler(SEInvalidHarnessCommandException)` in hscaffold.model.core.skill.command.exception.harness_command_exceptions, re-exported in the sorted __all__ of hscaffold.model.core.skill.command.exception. The field serialises by alias as 'needs-scheduler'.\nModule `hscaffold.model.extension.adapter.ai.desktop.desktop`, class DesktopProfile: `def has(self) -> List[AdapterCapability]` lists AdapterCapability.SCHEDULED_RUN only when `scheduler` is set and `lacks` holds no lack of SCHEDULED_RUN. A profile may therefore name a scheduler and its scheduler_steps (the person's own form in the app) while it lacks SCHEDULED_RUN (creating a run by file or API), with no SEDesktopProfileCapabilityConflict. Every other capability, `lacking()` and the other validators are unchanged; scheduler_steps without a scheduler still raises SEDesktopProfileMissingParent.",
    "done_when": "`uv run pytest tests/model/core/skill/command/test_command.py tests/model/extension/adapter/ai/desktop/test_desktop.py -n 2` fails only on the new field and the new has() rule; ruff check passes.",
    "interface": "Module `hscaffold.model.core.skill.command.command`, class HarnessCommand(BaseModel): new field `needs_scheduler: bool = Field(default=False, alias='needs-scheduler', description='Whether the skill is rendered only for a tool whose desktop profile names a scheduler.')`, checked by `@field_validator('needs_scheduler', mode='before') def validate_needs_scheduler(cls, value: JsonValue) -> bool`. None becomes False, and a value that is no bool raises SEHarnessCommandInvalidNeedsScheduler. New exception `SEHarnessCommandInvalidNeedsScheduler(SEInvalidHarnessCommandException)` in hscaffold.model.core.skill.command.exception.harness_command_exceptions, re-exported in the sorted __all__ of hscaffold.model.core.skill.command.exception. The field serialises by alias as 'needs-scheduler'.\nModule `hscaffold.model.extension.adapter.ai.desktop.desktop`, class DesktopProfile: `def has(self) -> List[AdapterCapability]` lists AdapterCapability.SCHEDULED_RUN only when `scheduler` is set and `lacks` holds no lack of SCHEDULED_RUN. A profile may therefore name a scheduler and its scheduler_steps (the person's own form in the app) while it lacks SCHEDULED_RUN (creating a run by file or API), with no SEDesktopProfileCapabilityConflict. Every other capability, `lacking()` and the other validators are unchanged; scheduler_steps without a scheduler still raises SEDesktopProfileMissingParent.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the models of the schedule catalogue and of an app's schedule guide",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/board/schedule/catalog/test_catalog.py",
      "tests/model/module/board/schedule/guide/test_guide.py"
    ],
    "brief": "Write a Test<Model> class with the six tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip) for BoardScheduleCatalog and ScheduleGuide. They serve REQ-T13-12 criteria 3, 5 and 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), UC-F6-08 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md) and BR-F5-04 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md).\n\n- BoardScheduleCatalog: test the kebab-case aliases. Parametrize the bad values: an empty or multi-line prompt, a task name that is not kebab-case, empty permissions, a blank always-allow entry, and a bool where a string is expected. The always-allow entries 'hscaffold', 'hscaffold *' and 'Bash(hscaffold:*)' each raise SEBoardScheduleCatalogWideAllow.\n- ScheduleGuide: each blank string raises its own exception. Empty steps raise SEScheduleGuideInvalidSteps, and an extra key is refused.\n\nThe defaults test checks that every field is required: building with no field raises the model's base exception or a pydantic ValidationError, as tests of other required-field models in tests/model/ do. The tests fail until K10 lands.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.board.schedule.catalog.catalog`, class BoardScheduleCatalog(BaseModel), model_config extra='forbid', frozen=True, validate_by_alias and validate_by_name, serialize_by_alias. All fields are required, and each has its `validate_<field>` (mode='before'):\n  task_name: str (alias 'task-name')  # kebab-case, such as 'hscaffold-babysit'\n  prompt: str  # one non-empty line, no line break\n  schedule: str  # non-empty, such as 'hourly on weekdays'\n  permissions: List[str]  # at least one non-empty string: the permission prompts the first run asks\n  always_allow: List[str] (alias 'always-allow')  # non-empty strings; an entry that is 'hscaffold', or ends with '*', raises SEBoardScheduleCatalogWideAllow\n  cloud_reason: str (alias 'cloud-reason')  # non-empty\nExceptions in hscaffold.model.module.board.schedule.catalog.exception (file board_schedule_catalog_exceptions.py), re-exported in a sorted __all__: SEInvalidBoardScheduleCatalogException(SEInvalidModelException), then its subclasses SEBoardScheduleCatalogInvalidAlwaysAllow, SEBoardScheduleCatalogInvalidCloudReason, SEBoardScheduleCatalogInvalidPermissions, SEBoardScheduleCatalogInvalidPrompt, SEBoardScheduleCatalogInvalidSchedule, SEBoardScheduleCatalogInvalidTaskName, SEBoardScheduleCatalogWideAllow.\nModule `hscaffold.model.module.board.schedule.guide.guide`, class ScheduleGuide(BaseModel), extra='forbid', frozen=True, the same alias settings. All fields are required, and each non-empty string is stripped:\n  tool: str  # the adapter id, such as 'claude-code'\n  display_name: str (alias 'display-name')\n  scheduler: str\n  steps: List[str]  # at least one\n  task_name: str (alias 'task-name')\n  prompt: str\n  folder: str\n  schedule: str\n  permissions: List[str]\n  always_allow: List[str] (alias 'always-allow')\nExceptions in hscaffold.model.module.board.schedule.guide.exception (file schedule_guide_exceptions.py), re-exported in a sorted __all__: SEInvalidScheduleGuideException(SEInvalidModelException), then its subclasses SEScheduleGuideInvalidAlwaysAllow, SEScheduleGuideInvalidDisplayName, SEScheduleGuideInvalidFolder, SEScheduleGuideInvalidPermissions, SEScheduleGuideInvalidPrompt, SEScheduleGuideInvalidSchedule, SEScheduleGuideInvalidScheduler, SEScheduleGuideInvalidSteps, SEScheduleGuideInvalidTaskName, SEScheduleGuideInvalidTool.\nSEInvalidModelException comes from hscaffold.core.exception.",
    "done_when": "`uv run pytest tests/model/module/board/schedule -n 2` is collected and fails only on the missing modules; ruff check passes.",
    "interface": "Module `hscaffold.model.module.board.schedule.catalog.catalog`, class BoardScheduleCatalog(BaseModel), model_config extra='forbid', frozen=True, validate_by_alias and validate_by_name, serialize_by_alias. All fields are required, and each has its `validate_<field>` (mode='before'):\n  task_name: str (alias 'task-name')  # kebab-case, such as 'hscaffold-babysit'\n  prompt: str  # one non-empty line, no line break\n  schedule: str  # non-empty, such as 'hourly on weekdays'\n  permissions: List[str]  # at least one non-empty string: the permission prompts the first run asks\n  always_allow: List[str] (alias 'always-allow')  # non-empty strings; an entry that is 'hscaffold', or ends with '*', raises SEBoardScheduleCatalogWideAllow\n  cloud_reason: str (alias 'cloud-reason')  # non-empty\nExceptions in hscaffold.model.module.board.schedule.catalog.exception (file board_schedule_catalog_exceptions.py), re-exported in a sorted __all__: SEInvalidBoardScheduleCatalogException(SEInvalidModelException), then its subclasses SEBoardScheduleCatalogInvalidAlwaysAllow, SEBoardScheduleCatalogInvalidCloudReason, SEBoardScheduleCatalogInvalidPermissions, SEBoardScheduleCatalogInvalidPrompt, SEBoardScheduleCatalogInvalidSchedule, SEBoardScheduleCatalogInvalidTaskName, SEBoardScheduleCatalogWideAllow.\nModule `hscaffold.model.module.board.schedule.guide.guide`, class ScheduleGuide(BaseModel), extra='forbid', frozen=True, the same alias settings. All fields are required, and each non-empty string is stripped:\n  tool: str  # the adapter id, such as 'claude-code'\n  display_name: str (alias 'display-name')\n  scheduler: str\n  steps: List[str]  # at least one\n  task_name: str (alias 'task-name')\n  prompt: str\n  folder: str\n  schedule: str\n  permissions: List[str]\n  always_allow: List[str] (alias 'always-allow')\nExceptions in hscaffold.model.module.board.schedule.guide.exception (file schedule_guide_exceptions.py), re-exported in a sorted __all__: SEInvalidScheduleGuideException(SEInvalidModelException), then its subclasses SEScheduleGuideInvalidAlwaysAllow, SEScheduleGuideInvalidDisplayName, SEScheduleGuideInvalidFolder, SEScheduleGuideInvalidPermissions, SEScheduleGuideInvalidPrompt, SEScheduleGuideInvalidSchedule, SEScheduleGuideInvalidScheduler, SEScheduleGuideInvalidSteps, SEScheduleGuideInvalidTaskName, SEScheduleGuideInvalidTool.\nSEInvalidModelException comes from hscaffold.core.exception.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the three skills rendered for Claude Code and Codex, and board-schedule only where a scheduler is",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/tool/command/test_scheduler.py",
      "tests/extension/adapter/ai/tool/command/test_template.py",
      "tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py",
      "tests/extension/adapter/ai/codex/desktop/test_desktop.py",
      "tests/core/skill/catalog/test_catalog.py"
    ],
    "brief": "Write the tests of the rendering of the scheduled-task skills. They serve REQ-T13-12 criteria 1 to 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), REQ-T05-13 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) and UC-F6-08 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md).\n\n- tests/extension/adapter/ai/tool/command/test_scheduler.py, class TestSchedulerCommands. ClaudeCodeAdapter().rendered_commands() and CodexAdapter().rendered_commands() hold board-watch, board-babysit and board-schedule. Their command_files(AiToolScope.PROJECT) hold a file for each, at the tool's skills folder. GeminiAdapter() (or any adapter whose profile names no scheduler) holds board-watch and board-babysit but no board-schedule, and command_paths(board-schedule, PROJECT) == [] for it. Its desktop_profile().lacking() holds SCHEDULED_RUN with a replacement. The folder tests/extension/adapter/ai/tool/ is at the five-file limit, hence the command/ sub-folder.\n- tests/extension/adapter/ai/tool/command/test_template.py, class TestScheduleTemplates. Read src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. Their front matter names them, and board-watch runs `hscaffold board watch`. board-babysit holds `HSCAFFOLD_SCHEDULED=1 hscaffold board babysit` and the PowerShell form setting `$env:HSCAFFOLD_SCHEDULED`. It says to show the output as it is and that a gate waits for the person's answer typed in the session. It contains no instruction to approve, merge or push: search for the words approve, merge, push outside a sentence that forbids them, the way the test sees fit. board-schedule runs `hscaffold board schedule` and says that nothing is created without the person's yes. It says to ask the app's chat to create exactly that task, local to the project's folder, and to show what the app answered. It says the task runs in the project's folder, not in an app worktree. It says a cloud task is refused through `hscaffold board schedule --cloud`. It never recommends always allowing `hscaffold *`.\n- tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py and tests/extension/adapter/ai/codex/desktop/test_desktop.py: replace the tests asserting `scheduler is None` and `scheduler_steps == []`. The profile now names ClaudeCodeAdapter.SCHEDULER (CodexAdapter.SCHEDULER) with SCHEDULER_STEPS as its steps, at least one. It still lacks SCHEDULED_RUN, has() holds no SCHEDULED_RUN, and desktop_gaps() is empty.\n- tests/core/skill/catalog/test_catalog.py: the ordered list of person commands gains board-watch, board-babysit and board-schedule after board-release and before claim-take. board-schedule has needs_scheduler True and the other two False.\n\nThe tests fail until K13, K14 and K15 land.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.ai.tool`, class AiToolAdapter: new `def rendered_commands(self) -> List[HarnessCommand]` gives the person commands of `self.commands()` in catalogue order. It leaves out each command whose `needs_scheduler` is True when `self.desktop_profile().scheduler` is None. `command_templates(self) -> List[Template]`, `command_files(self, scope: AiToolScope) -> List[FileSpec]` and the side-effect lookup of a command file use it. `command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]` returns [] for a command that rendered_commands leaves out. Every signature is unchanged.\nModule `hscaffold.extension.adapter.ai.claude.claude`, class ClaudeCodeAdapter: new `SCHEDULER: ClassVar[str]` (the name of the Claude desktop app's scheduled tasks) and `SCHEDULER_STEPS: ClassVar[Tuple[str, ...]]` (the steps of its form, at least one). `desktop_profile()` gives them as `scheduler` and `scheduler_steps`. The profile still lacks SCHEDULED_RUN (DESKTOP_LACKS unchanged), so `desktop_profile().has()` holds no SCHEDULED_RUN and `desktop_gaps()` is empty.\nModule `hscaffold.extension.adapter.ai.codex.codex`, class CodexAdapter: the same two ClassVars for the automations of the ChatGPT desktop app, given by `desktop_profile()`, which still lacks SCHEDULED_RUN.\nEvery other adapter keeps `scheduler` None, so board-schedule is not rendered for it.\nThe `harness-commands` catalogue of src/hscaffold/conf/app.yaml gains three entries, after board-release and before claim-take:\n- board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.\n- board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.\n- board-schedule: words [board, schedule], arguments '[--tool <id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.\nTheir templates are src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. HarnessCommand (hscaffold.model.core.skill.command.command) has the field `needs_scheduler: bool` (alias 'needs-scheduler', default False).",
    "done_when": "`uv run pytest tests/extension/adapter/ai/tool/command tests/extension/adapter/ai/claude/claude/desktop tests/extension/adapter/ai/codex/desktop tests/core/skill/catalog/test_catalog.py -n 2` fails only on the missing behaviour, templates and catalogue entries; ruff check passes.",
    "interface": "Module `hscaffold.extension.adapter.ai.tool`, class AiToolAdapter: new `def rendered_commands(self) -> List[HarnessCommand]` gives the person commands of `self.commands()` in catalogue order. It leaves out each command whose `needs_scheduler` is True when `self.desktop_profile().scheduler` is None. `command_templates(self) -> List[Template]`, `command_files(self, scope: AiToolScope) -> List[FileSpec]` and the side-effect lookup of a command file use it. `command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]` returns [] for a command that rendered_commands leaves out. Every signature is unchanged.\nModule `hscaffold.extension.adapter.ai.claude.claude`, class ClaudeCodeAdapter: new `SCHEDULER: ClassVar[str]` (the name of the Claude desktop app's scheduled tasks) and `SCHEDULER_STEPS: ClassVar[Tuple[str, ...]]` (the steps of its form, at least one). `desktop_profile()` gives them as `scheduler` and `scheduler_steps`. The profile still lacks SCHEDULED_RUN (DESKTOP_LACKS unchanged), so `desktop_profile().has()` holds no SCHEDULED_RUN and `desktop_gaps()` is empty.\nModule `hscaffold.extension.adapter.ai.codex.codex`, class CodexAdapter: the same two ClassVars for the automations of the ChatGPT desktop app, given by `desktop_profile()`, which still lacks SCHEDULED_RUN.\nEvery other adapter keeps `scheduler` None, so board-schedule is not rendered for it.\nThe `harness-commands` catalogue of src/hscaffold/conf/app.yaml gains three entries, after board-release and before claim-take:\n- board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.\n- board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.\n- board-schedule: words [board, schedule], arguments '[--tool <id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.\nTheir templates are src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. HarnessCommand (hscaffold.model.core.skill.command.command) has the field `needs_scheduler: bool` (alias 'needs-scheduler', default False).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: the contract tests of the command skills follow rendered_commands",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/ai/common/test_md.py",
      "tests/contract/ai/opencode/test_scopes.py",
      "tests/contract/ai/skill/test_form.py",
      "tests/contract/ai/skill/test_generation.py",
      "tests/contract/ai/skill/test_lack.py"
    ],
    "brief": "Under REQ-T13-12 criterion 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md) and REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), a skill with needs_scheduler is rendered only for a tool whose desktop profile names a scheduler. Some contract tests expect a skill file for every person command of the catalogue on every tool. Each of the five files listed uses `commands().person_commands()` or `HarnessCommandCatalogFile().read().person_commands()` as the list of skills a tool renders. Change each such use to `adapter.rendered_commands()`, per adapter. Keep the tests that are about the catalogue itself, rather than about what a tool renders, on person_commands. Add one test to tests/contract/ai/skill/test_generation.py: for every adapter, rendered_commands() holds a command with needs_scheduler only when desktop_profile().scheduler is set. Change nothing else.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.ai.tool`, class AiToolAdapter: new `def rendered_commands(self) -> List[HarnessCommand]` gives the person commands of `self.commands()` in catalogue order. It leaves out each command whose `needs_scheduler` is True when `self.desktop_profile().scheduler` is None. `command_templates(self) -> List[Template]`, `command_files(self, scope: AiToolScope) -> List[FileSpec]` and the side-effect lookup of a command file use it. `command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]` returns [] for a command that rendered_commands leaves out. Every signature is unchanged.\nModule `hscaffold.extension.adapter.ai.claude.claude`, class ClaudeCodeAdapter: new `SCHEDULER: ClassVar[str]` (the name of the Claude desktop app's scheduled tasks) and `SCHEDULER_STEPS: ClassVar[Tuple[str, ...]]` (the steps of its form, at least one). `desktop_profile()` gives them as `scheduler` and `scheduler_steps`. The profile still lacks SCHEDULED_RUN (DESKTOP_LACKS unchanged), so `desktop_profile().has()` holds no SCHEDULED_RUN and `desktop_gaps()` is empty.\nModule `hscaffold.extension.adapter.ai.codex.codex`, class CodexAdapter: the same two ClassVars for the automations of the ChatGPT desktop app, given by `desktop_profile()`, which still lacks SCHEDULED_RUN.\nEvery other adapter keeps `scheduler` None, so board-schedule is not rendered for it.\nThe `harness-commands` catalogue of src/hscaffold/conf/app.yaml gains three entries, after board-release and before claim-take:\n- board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.\n- board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.\n- board-schedule: words [board, schedule], arguments '[--tool <id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.\nTheir templates are src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. HarnessCommand (hscaffold.model.core.skill.command.command) has the field `needs_scheduler: bool` (alias 'needs-scheduler', default False).",
    "done_when": "`uv run pytest tests/contract/ai -n 2` passes once K13, K14 and K15 land; before, only the new test and the rendered_commands calls fail; ruff check passes on the five files.",
    "interface": "Module `hscaffold.extension.adapter.ai.tool`, class AiToolAdapter: new `def rendered_commands(self) -> List[HarnessCommand]` gives the person commands of `self.commands()` in catalogue order. It leaves out each command whose `needs_scheduler` is True when `self.desktop_profile().scheduler` is None. `command_templates(self) -> List[Template]`, `command_files(self, scope: AiToolScope) -> List[FileSpec]` and the side-effect lookup of a command file use it. `command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]` returns [] for a command that rendered_commands leaves out. Every signature is unchanged.\nModule `hscaffold.extension.adapter.ai.claude.claude`, class ClaudeCodeAdapter: new `SCHEDULER: ClassVar[str]` (the name of the Claude desktop app's scheduled tasks) and `SCHEDULER_STEPS: ClassVar[Tuple[str, ...]]` (the steps of its form, at least one). `desktop_profile()` gives them as `scheduler` and `scheduler_steps`. The profile still lacks SCHEDULED_RUN (DESKTOP_LACKS unchanged), so `desktop_profile().has()` holds no SCHEDULED_RUN and `desktop_gaps()` is empty.\nModule `hscaffold.extension.adapter.ai.codex.codex`, class CodexAdapter: the same two ClassVars for the automations of the ChatGPT desktop app, given by `desktop_profile()`, which still lacks SCHEDULED_RUN.\nEvery other adapter keeps `scheduler` None, so board-schedule is not rendered for it.\nThe `harness-commands` catalogue of src/hscaffold/conf/app.yaml gains three entries, after board-release and before claim-take:\n- board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.\n- board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.\n- board-schedule: words [board, schedule], arguments '[--tool <id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.\nTheir templates are src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. HarnessCommand (hscaffold.model.core.skill.command.command) has the field `needs_scheduler: bool` (alias 'needs-scheduler', default False).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the board-schedule module, its catalogue section and its errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/schedule/schedule/helpers.py",
      "tests/module/board/schedule/schedule/test_guide.py",
      "tests/module/board/schedule/schedule/test_cloud.py",
      "tests/module/board/schedule/catalog/test_catalog.py",
      "tests/module/board/schedule/exception/test_schedule_errors.py"
    ],
    "brief": "Write the tests of BoardSchedule, the module behind `hscaffold board schedule`. They serve REQ-T13-12 criteria 3 to 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), REQ-T05-13 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), BR-F5-04 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) and D60 (docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).\n\n- helpers.py: a function building a BoardScheduleCatalog and the real adapters ClaudeCodeAdapter(), CodexAdapter() and GeminiAdapter().\n- test_guide.py, class TestScheduleGuides:\n  - With all three adapters, guides() gives two guides, claude-code then codex, in the order given. Each guide's steps are its adapter's SCHEDULER_STEPS and its folder is the resolved project root. The task name 'hscaffold-babysit', a one-line prompt naming board-babysit, and 'hourly on weekdays' come from the shipped catalogue (BoardScheduleCatalogSection().read()).\n  - guides('codex') gives only Codex's guide.\n  - guides('gemini') and a list with only GeminiAdapter() raise SEScheduleNoSchedulerError, whose message names board-babysit called by hand.\n  - lines(guide) holds the name, the prompt, the folder, the schedule, every step, a line saying to run the task in the project's folder and not in an app worktree, and the permission prompts. It recommends always allowing only `hscaffold board watch` and `hscaffold doctor`, and never `hscaffold *`.\n  - show() prints through a TerminalConsole built as the other module tests build one, and returns 0.\n  - Nothing is written under tmp_path, apart from the files the test made.\n- test_cloud.py, class TestCloudRefusal: show(cloud=True) and refuse_cloud() raise SEScheduleCloudRefusedError. Its message holds the catalogue's cloud_reason (a fresh clone, without the person's credentials or the engine installed) and names the lack scheduled-run.\n- catalog/test_catalog.py, class TestBoardScheduleCatalogSection: the shipped app.yaml section reads into a BoardScheduleCatalog. An AppConfigFile on a tmp app.yaml without the section, or with a bad value, raises SEScheduleCatalogUnreadableError. Build the AppConfigFile the way tests/module/board/watch/catalog/test_catalog.py does.\n- exception/test_schedule_errors.py, class TestScheduleErrors: each error subclasses SEScheduleError, which subclasses SEError, and is re-exported by hscaffold.module.board.schedule.exception in a sorted __all__.\n\nNo unittest.mock. Paths go through pathlib, so the tests pass on all three systems. They fail until K16 lands.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.board.schedule.exception` (file schedule_errors.py), re-exported in a sorted __all__: SEScheduleError(SEError), the family base, with subclasses SEScheduleCatalogUnreadableError, SEScheduleCloudRefusedError and SEScheduleNoSchedulerError. SEError comes from hscaffold.core.exception.\nModule `hscaffold.module.board.schedule.catalog.catalog`, class BoardScheduleCatalogSection:\n  SECTION: ClassVar[str] = 'board-schedule'\n  def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None  # AppConfigFile is the one BoardWatchCatalogSection of src/hscaffold/module/board/watch/catalog/catalog.py takes\n  def read(self) -> BoardScheduleCatalog  # raises SEScheduleCatalogUnreadableError, logged at ERROR, when the section is missing or invalid\nModule `hscaffold.module.board.schedule.schedule`, class BoardSchedule:\n  def __init__(self, root: Path, adapters: Optional[Sequence[AiToolAdapter]] = None, catalog: Optional[BoardScheduleCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None  # by default, adapters are the AI tools chosen at the project scope of root's harness.yaml (through AdapterLookup) and catalog is BoardScheduleCatalogSection().read(), both read on first use\n  def guides(self, tool: Optional[str] = None) -> List[ScheduleGuide]  # one guide per adapter whose desktop_profile().scheduler is set, in adapter order, keeping only the adapter whose ID is tool when tool is given. A guide's fields: tool=adapter.ID, display_name=adapter.DISPLAY_NAME, scheduler and steps from the profile, task_name, prompt, schedule, permissions and always_allow from the catalogue, folder=str(root.resolve()). Raises SEScheduleNoSchedulerError, logged at ERROR, when no guide is left; its message names the lack scheduled-run and its replacement, the person calling board-babysit by hand.\n  def lines(self, guide: ScheduleGuide) -> List[str]  # the text shown: the task's name, its prompt, its folder, its schedule, the sentence 'Run it in the project's folder, not in an app worktree: the engine makes its own worktrees.', the numbered steps, the permission prompts, and the always-allow advice naming only the catalogue's always_allow entries\n  def refuse_cloud(self) -> None  # raises SEScheduleCloudRefusedError, logged at ERROR, whose message is the catalogue's cloud_reason and names the lack scheduled-run\n  def show(self, tool: Optional[str] = None, cloud: bool = False) -> int  # with cloud, calls refuse_cloud(). Otherwise it prints lines(guide) of every guide through the console, logs at INFO and returns 0.\n  BoardSchedule writes no file, starts no process and opens no network connection.\nModels used: hscaffold.model.module.board.schedule.catalog.catalog.BoardScheduleCatalog (fields task_name, prompt, schedule, permissions, always_allow, cloud_reason; aliases task-name, always-allow, cloud-reason) and hscaffold.model.module.board.schedule.guide.guide.ScheduleGuide (fields tool, display_name, scheduler, steps, task_name, prompt, folder, schedule, permissions, always_allow).\nThe shipped app.yaml section `board-schedule` holds task-name 'hscaffold-babysit', a one-line prompt calling the board-babysit skill, schedule 'hourly on weekdays', the permission prompts of the first run, always-allow ['hscaffold board watch', 'hscaffold doctor'], and cloud-reason.",
    "done_when": "`uv run pytest tests/module/board/schedule/schedule tests/module/board/schedule/catalog tests/module/board/schedule/exception -n 2` is collected and fails only on the missing modules; ruff check passes.",
    "interface": "Module `hscaffold.module.board.schedule.exception` (file schedule_errors.py), re-exported in a sorted __all__: SEScheduleError(SEError), the family base, with subclasses SEScheduleCatalogUnreadableError, SEScheduleCloudRefusedError and SEScheduleNoSchedulerError. SEError comes from hscaffold.core.exception.\nModule `hscaffold.module.board.schedule.catalog.catalog`, class BoardScheduleCatalogSection:\n  SECTION: ClassVar[str] = 'board-schedule'\n  def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None  # AppConfigFile is the one BoardWatchCatalogSection of src/hscaffold/module/board/watch/catalog/catalog.py takes\n  def read(self) -> BoardScheduleCatalog  # raises SEScheduleCatalogUnreadableError, logged at ERROR, when the section is missing or invalid\nModule `hscaffold.module.board.schedule.schedule`, class BoardSchedule:\n  def __init__(self, root: Path, adapters: Optional[Sequence[AiToolAdapter]] = None, catalog: Optional[BoardScheduleCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None  # by default, adapters are the AI tools chosen at the project scope of root's harness.yaml (through AdapterLookup) and catalog is BoardScheduleCatalogSection().read(), both read on first use\n  def guides(self, tool: Optional[str] = None) -> List[ScheduleGuide]  # one guide per adapter whose desktop_profile().scheduler is set, in adapter order, keeping only the adapter whose ID is tool when tool is given. A guide's fields: tool=adapter.ID, display_name=adapter.DISPLAY_NAME, scheduler and steps from the profile, task_name, prompt, schedule, permissions and always_allow from the catalogue, folder=str(root.resolve()). Raises SEScheduleNoSchedulerError, logged at ERROR, when no guide is left; its message names the lack scheduled-run and its replacement, the person calling board-babysit by hand.\n  def lines(self, guide: ScheduleGuide) -> List[str]  # the text shown: the task's name, its prompt, its folder, its schedule, the sentence 'Run it in the project's folder, not in an app worktree: the engine makes its own worktrees.', the numbered steps, the permission prompts, and the always-allow advice naming only the catalogue's always_allow entries\n  def refuse_cloud(self) -> None  # raises SEScheduleCloudRefusedError, logged at ERROR, whose message is the catalogue's cloud_reason and names the lack scheduled-run\n  def show(self, tool: Optional[str] = None, cloud: bool = False) -> int  # with cloud, calls refuse_cloud(). Otherwise it prints lines(guide) of every guide through the console, logs at INFO and returns 0.\n  BoardSchedule writes no file, starts no process and opens no network connection.\nModels used: hscaffold.model.module.board.schedule.catalog.catalog.BoardScheduleCatalog (fields task_name, prompt, schedule, permissions, always_allow, cloud_reason; aliases task-name, always-allow, cloud-reason) and hscaffold.model.module.board.schedule.guide.guide.ScheduleGuide (fields tool, display_name, scheduler, steps, task_name, prompt, folder, schedule, permissions, always_allow).\nThe shipped app.yaml section `board-schedule` holds task-name 'hscaffold-babysit', a one-line prompt calling the board-babysit skill, schedule 'hourly on weekdays', the permission prompts of the first run, always-allow ['hscaffold board watch', 'hscaffold doctor'], and cloud-reason.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the board schedule command, and no scheduler file or network call from any command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/board/schedule/test_schedule.py",
      "tests/command/board/schedule/test_untouched.py",
      "tests/command/board/test_board.py"
    ],
    "brief": "Write the command tests of `hscaffold board schedule`. They serve REQ-T13-12 criteria 3, 6 and 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md) and D60 (docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).\n\n- tests/command/board/schedule/test_schedule.py, class TestScheduleCommand. Use typer.testing.CliRunner on `HscaffoldCommand().application()`, or a Typer app holding the board group, the way tests/command/board/babysit/test_babysit.py does, in a project made with the fixtures of tests/command/board/conftest.py that has Claude Code and Codex chosen. `board schedule` exits 0 and prints 'hscaffold-babysit', the project folder and each app's steps. `board schedule --tool codex` prints only Codex's guide. `board schedule --cloud` exits 1 and names the cloud refusal. ScheduleCommand.NAME == 'schedule'.\n- tests/command/board/schedule/test_untouched.py, class TestNoSchedulerTouched: watch the file system and the network. Set HOME and USERPROFILE to a tmp folder and make socket.socket.connect raise, both with monkeypatch. Then run `board schedule`, `board schedule --cloud` and `upgrade --yes`, or the non-interactive upgrade of tests/command/ if `--yes` is not how it runs. Afterwards no file exists under <home>/.claude/scheduled-tasks/, no new file exists under <home>/.codex/, and no connect was attempted.\n- tests/command/board/test_board.py: if it lists the sub-commands of the board group, add 'schedule'. Otherwise add one test that `board --help` lists schedule.\n\nThe folder tests/command/board/ is at the five-file limit, hence schedule/. The tests fail until K17 lands.\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.board.schedule.schedule` (file src/hscaffold/command/board/schedule/schedule.py), class ScheduleCommand(LifecycleCommand) of hscaffold.command.lifecycle.lifecycle, holding no logic:\n  NAME: ClassVar[str] = 'schedule'\n  HELP: ClassVar[str]\n  TOOL_HELP: ClassVar[str]\n  CLOUD_HELP: ClassVar[str]\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def callback(self) -> Callable[..., None]  # the bound schedule method\n  def register(self, app: typer.Typer) -> None  # adds 'schedule' to the board group\n  def schedule(self, ctx: typer.Context, tool: Annotated[Optional[str], typer.Option('--tool', help=ScheduleCommand.TOOL_HELP)] = None, cloud: Annotated[bool, typer.Option('--cloud', help=ScheduleCommand.CLOUD_HELP)] = False) -> None  # self._leave(ctx, BoardSchedule(self._roots().project).show(tool, cloud))\nModule `hscaffold.command.board.board`, class BoardCommand: new attribute `schedule: ScheduleCommand`, registered in the board group after babysit.\nModule called: hscaffold.module.board.schedule.schedule.BoardSchedule(root: Path, adapters: Optional[Sequence[AiToolAdapter]] = None, catalog: Optional[BoardScheduleCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None), with show(tool: Optional[str] = None, cloud: bool = False) -> int. show prints each app's guide and returns 0. With cloud it raises SEScheduleCloudRefusedError (hscaffold.module.board.schedule.exception), which ErrorReport turns into exit code 1. It raises SEScheduleNoSchedulerError when no chosen tool names a scheduler. It writes no file and opens no connection.",
    "done_when": "`uv run pytest tests/command/board/schedule tests/command/board/test_board.py -n 2` is collected and fails only on the missing command; ruff check passes.",
    "interface": "Module `hscaffold.command.board.schedule.schedule` (file src/hscaffold/command/board/schedule/schedule.py), class ScheduleCommand(LifecycleCommand) of hscaffold.command.lifecycle.lifecycle, holding no logic:\n  NAME: ClassVar[str] = 'schedule'\n  HELP: ClassVar[str]\n  TOOL_HELP: ClassVar[str]\n  CLOUD_HELP: ClassVar[str]\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def callback(self) -> Callable[..., None]  # the bound schedule method\n  def register(self, app: typer.Typer) -> None  # adds 'schedule' to the board group\n  def schedule(self, ctx: typer.Context, tool: Annotated[Optional[str], typer.Option('--tool', help=ScheduleCommand.TOOL_HELP)] = None, cloud: Annotated[bool, typer.Option('--cloud', help=ScheduleCommand.CLOUD_HELP)] = False) -> None  # self._leave(ctx, BoardSchedule(self._roots().project).show(tool, cloud))\nModule `hscaffold.command.board.board`, class BoardCommand: new attribute `schedule: ScheduleCommand`, registered in the board group after babysit.\nModule called: hscaffold.module.board.schedule.schedule.BoardSchedule(root: Path, adapters: Optional[Sequence[AiToolAdapter]] = None, catalog: Optional[BoardScheduleCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None), with show(tool: Optional[str] = None, cloud: bool = False) -> int. show prints each app's guide and returns 0. With cloud it raises SEScheduleCloudRefusedError (hscaffold.module.board.schedule.exception), which ErrorReport turns into exit code 1. It raises SEScheduleNoSchedulerError when no chosen tool names a scheduler. It writes no file and opens no connection.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Models: needs-scheduler on HarnessCommand, and the person's scheduler in DesktopProfile",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/core/skill/command/command.py",
      "src/hscaffold/model/core/skill/command/exception/harness_command_exceptions.py",
      "src/hscaffold/model/core/skill/command/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/desktop/desktop.py"
    ],
    "brief": "Add the `needs_scheduler` field to HarnessCommand, with its validator and exception, following AGENT.md's Pydantic models and Exceptions sections. Change DesktopProfile.has() so that a profile can name the app's scheduler and the steps of its form while it still lacks scheduled-run, the creation of a run by file or API. This is the reading of 'has a desktop scheduler' in REQ-T13-12 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md) and REQ-T05-13 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md). Update the docstrings: Attributes, and a Notes bullet on has(). Models never log.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.skill.command.command`, class HarnessCommand(BaseModel): new field `needs_scheduler: bool = Field(default=False, alias='needs-scheduler', description='Whether the skill is rendered only for a tool whose desktop profile names a scheduler.')`, checked by `@field_validator('needs_scheduler', mode='before') def validate_needs_scheduler(cls, value: JsonValue) -> bool`. None becomes False, and a value that is no bool raises SEHarnessCommandInvalidNeedsScheduler. New exception `SEHarnessCommandInvalidNeedsScheduler(SEInvalidHarnessCommandException)` in hscaffold.model.core.skill.command.exception.harness_command_exceptions, re-exported in the sorted __all__ of hscaffold.model.core.skill.command.exception. The field serialises by alias as 'needs-scheduler'.\nModule `hscaffold.model.extension.adapter.ai.desktop.desktop`, class DesktopProfile: `def has(self) -> List[AdapterCapability]` lists AdapterCapability.SCHEDULED_RUN only when `scheduler` is set and `lacks` holds no lack of SCHEDULED_RUN. A profile may therefore name a scheduler and its scheduler_steps (the person's own form in the app) while it lacks SCHEDULED_RUN (creating a run by file or API), with no SEDesktopProfileCapabilityConflict. Every other capability, `lacking()` and the other validators are unchanged; scheduler_steps without a scheduler still raises SEDesktopProfileMissingParent.",
    "done_when": "`uv run pytest tests/model/core/skill/command tests/model/extension/adapter/ai/desktop -n 2` and `uv run pytest tests/convention -n 2` pass; `uv run mypy src/hscaffold/model` passes.",
    "interface": "Module `hscaffold.model.core.skill.command.command`, class HarnessCommand(BaseModel): new field `needs_scheduler: bool = Field(default=False, alias='needs-scheduler', description='Whether the skill is rendered only for a tool whose desktop profile names a scheduler.')`, checked by `@field_validator('needs_scheduler', mode='before') def validate_needs_scheduler(cls, value: JsonValue) -> bool`. None becomes False, and a value that is no bool raises SEHarnessCommandInvalidNeedsScheduler. New exception `SEHarnessCommandInvalidNeedsScheduler(SEInvalidHarnessCommandException)` in hscaffold.model.core.skill.command.exception.harness_command_exceptions, re-exported in the sorted __all__ of hscaffold.model.core.skill.command.exception. The field serialises by alias as 'needs-scheduler'.\nModule `hscaffold.model.extension.adapter.ai.desktop.desktop`, class DesktopProfile: `def has(self) -> List[AdapterCapability]` lists AdapterCapability.SCHEDULED_RUN only when `scheduler` is set and `lacks` holds no lack of SCHEDULED_RUN. A profile may therefore name a scheduler and its scheduler_steps (the person's own form in the app) while it lacks SCHEDULED_RUN (creating a run by file or API), with no SEDesktopProfileCapabilityConflict. Every other capability, `lacking()` and the other validators are unchanged; scheduler_steps without a scheduler still raises SEDesktopProfileMissingParent.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Models: BoardScheduleCatalog and ScheduleGuide",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/model/module/board/schedule/__init__.py",
      "src/hscaffold/model/module/board/schedule/catalog/__init__.py",
      "src/hscaffold/model/module/board/schedule/catalog/catalog.py",
      "src/hscaffold/model/module/board/schedule/catalog/exception/__init__.py",
      "src/hscaffold/model/module/board/schedule/catalog/exception/board_schedule_catalog_exceptions.py",
      "src/hscaffold/model/module/board/schedule/guide/__init__.py",
      "src/hscaffold/model/module/board/schedule/guide/guide.py",
      "src/hscaffold/model/module/board/schedule/guide/exception/__init__.py",
      "src/hscaffold/model/module/board/schedule/guide/exception/schedule_guide_exceptions.py"
    ],
    "brief": "Create the two Pydantic models of the schedule (D37, AGENT.md's Pydantic models, Exceptions and Messages sections): the catalogue of the scheduled task and the guide shown for one app. They serve REQ-T13-12 criteria 3, 5 and 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md) and UC-F6-08 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md). Model them on hscaffold.model.module.board.watch.catalog.catalog.BoardWatchCatalog for the aliases, validators and exception layout. The models import only hscaffold.model and hscaffold.core.exception, and never log.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.board.schedule.catalog.catalog`, class BoardScheduleCatalog(BaseModel), model_config extra='forbid', frozen=True, validate_by_alias and validate_by_name, serialize_by_alias. All fields are required, and each has its `validate_<field>` (mode='before'):\n  task_name: str (alias 'task-name')  # kebab-case, such as 'hscaffold-babysit'\n  prompt: str  # one non-empty line, no line break\n  schedule: str  # non-empty, such as 'hourly on weekdays'\n  permissions: List[str]  # at least one non-empty string: the permission prompts the first run asks\n  always_allow: List[str] (alias 'always-allow')  # non-empty strings; an entry that is 'hscaffold', or ends with '*', raises SEBoardScheduleCatalogWideAllow\n  cloud_reason: str (alias 'cloud-reason')  # non-empty\nExceptions in hscaffold.model.module.board.schedule.catalog.exception (file board_schedule_catalog_exceptions.py), re-exported in a sorted __all__: SEInvalidBoardScheduleCatalogException(SEInvalidModelException), then its subclasses SEBoardScheduleCatalogInvalidAlwaysAllow, SEBoardScheduleCatalogInvalidCloudReason, SEBoardScheduleCatalogInvalidPermissions, SEBoardScheduleCatalogInvalidPrompt, SEBoardScheduleCatalogInvalidSchedule, SEBoardScheduleCatalogInvalidTaskName, SEBoardScheduleCatalogWideAllow.\nModule `hscaffold.model.module.board.schedule.guide.guide`, class ScheduleGuide(BaseModel), extra='forbid', frozen=True, the same alias settings. All fields are required, and each non-empty string is stripped:\n  tool: str  # the adapter id, such as 'claude-code'\n  display_name: str (alias 'display-name')\n  scheduler: str\n  steps: List[str]  # at least one\n  task_name: str (alias 'task-name')\n  prompt: str\n  folder: str\n  schedule: str\n  permissions: List[str]\n  always_allow: List[str] (alias 'always-allow')\nExceptions in hscaffold.model.module.board.schedule.guide.exception (file schedule_guide_exceptions.py), re-exported in a sorted __all__: SEInvalidScheduleGuideException(SEInvalidModelException), then its subclasses SEScheduleGuideInvalidAlwaysAllow, SEScheduleGuideInvalidDisplayName, SEScheduleGuideInvalidFolder, SEScheduleGuideInvalidPermissions, SEScheduleGuideInvalidPrompt, SEScheduleGuideInvalidSchedule, SEScheduleGuideInvalidScheduler, SEScheduleGuideInvalidSteps, SEScheduleGuideInvalidTaskName, SEScheduleGuideInvalidTool.\nSEInvalidModelException comes from hscaffold.core.exception.",
    "done_when": "`uv run pytest tests/model/module/board/schedule -n 2` and `uv run pytest tests/convention -n 2` pass; mypy passes on the new package.",
    "interface": "Module `hscaffold.model.module.board.schedule.catalog.catalog`, class BoardScheduleCatalog(BaseModel), model_config extra='forbid', frozen=True, validate_by_alias and validate_by_name, serialize_by_alias. All fields are required, and each has its `validate_<field>` (mode='before'):\n  task_name: str (alias 'task-name')  # kebab-case, such as 'hscaffold-babysit'\n  prompt: str  # one non-empty line, no line break\n  schedule: str  # non-empty, such as 'hourly on weekdays'\n  permissions: List[str]  # at least one non-empty string: the permission prompts the first run asks\n  always_allow: List[str] (alias 'always-allow')  # non-empty strings; an entry that is 'hscaffold', or ends with '*', raises SEBoardScheduleCatalogWideAllow\n  cloud_reason: str (alias 'cloud-reason')  # non-empty\nExceptions in hscaffold.model.module.board.schedule.catalog.exception (file board_schedule_catalog_exceptions.py), re-exported in a sorted __all__: SEInvalidBoardScheduleCatalogException(SEInvalidModelException), then its subclasses SEBoardScheduleCatalogInvalidAlwaysAllow, SEBoardScheduleCatalogInvalidCloudReason, SEBoardScheduleCatalogInvalidPermissions, SEBoardScheduleCatalogInvalidPrompt, SEBoardScheduleCatalogInvalidSchedule, SEBoardScheduleCatalogInvalidTaskName, SEBoardScheduleCatalogWideAllow.\nModule `hscaffold.model.module.board.schedule.guide.guide`, class ScheduleGuide(BaseModel), extra='forbid', frozen=True, the same alias settings. All fields are required, and each non-empty string is stripped:\n  tool: str  # the adapter id, such as 'claude-code'\n  display_name: str (alias 'display-name')\n  scheduler: str\n  steps: List[str]  # at least one\n  task_name: str (alias 'task-name')\n  prompt: str\n  folder: str\n  schedule: str\n  permissions: List[str]\n  always_allow: List[str] (alias 'always-allow')\nExceptions in hscaffold.model.module.board.schedule.guide.exception (file schedule_guide_exceptions.py), re-exported in a sorted __all__: SEInvalidScheduleGuideException(SEInvalidModelException), then its subclasses SEScheduleGuideInvalidAlwaysAllow, SEScheduleGuideInvalidDisplayName, SEScheduleGuideInvalidFolder, SEScheduleGuideInvalidPermissions, SEScheduleGuideInvalidPrompt, SEScheduleGuideInvalidSchedule, SEScheduleGuideInvalidScheduler, SEScheduleGuideInvalidSteps, SEScheduleGuideInvalidTaskName, SEScheduleGuideInvalidTool.\nSEInvalidModelException comes from hscaffold.core.exception.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K11",
    "title": "The scheduled mark, applied by the root command",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/module/board/schedule/__init__.py",
      "src/hscaffold/module/board/schedule/mark/__init__.py",
      "src/hscaffold/module/board/schedule/mark/mark.py",
      "src/hscaffold/command/hscaffold.py"
    ],
    "brief": "Create ScheduledMark and call `ScheduledMark().apply()` from the root Typer callback of HscaffoldCommand. That makes a command run under HSCAFFOLD_SCHEDULED carry the agent mark, so the reserved operations and `--yes` are refused under it as under an agent's mark. Without the mark nothing changes. This applies REQ-T08-08 criteria 1 to 3 and 8 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md), REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). The command stays free of logic: one call, no branch. ScheduledMark logs at DEBUG for its decisions and at INFO when it marks the run, and it never logs a value of the environment. Any non-empty value of HSCAFFOLD_SCHEDULED counts, which is the conservative side and a recorded assumption.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.board.schedule.mark.mark` (file src/hscaffold/module/board/schedule/mark/mark.py):\nclass ScheduledMark (no base class):\n  VARIABLE: ClassVar[str] = \"HSCAFFOLD_SCHEDULED\"\n  AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"\n  AGENT_VALUE: ClassVar[str] = \"scheduled\"\n  SETTING: ClassVar[str] = \"HSCAFFOLD_SCHEDULED=1\"\n  def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ\n  def is_set(self) -> bool  # True when VARIABLE holds any value that is not empty once stripped, '0' and 'false' included (the conservative side)\n  def in_command(self, words: Sequence[str]) -> bool  # True when one of the leading NAME=value words of a simple command sets VARIABLE to a value not empty once stripped; words from the first word that is no setting on are ignored\n  def apply(self, target: Optional[MutableMapping[str, str]] = None) -> bool  # when is_set(): writes AGENT_VALUE to AGENT_VARIABLE of target (os.environ by default) unless it already holds a non-empty value, logs at INFO, returns True; otherwise changes nothing and returns False\n  Raises nothing.\nRoot command: `hscaffold.command.hscaffold.HscaffoldCommand` calls `ScheduledMark().apply()` at the start of every invocation, in its root Typer callback, before any sub-command runs. Every engine check of HSCAFFOLD_AGENT then refuses under the mark as under an agent's mark: ApprovalGuard.refuse_agent of hscaffold.module.ticket.approval.guard raising SEApprovalByAgent, the push gate, the release, `rule add`, and `adopt --yes` raising SEInstallAgentConfirmationError.",
    "done_when": "`uv run pytest tests/module/board/schedule/mark tests/command/hscaffold -n 2` and `uv run pytest tests/convention -n 2` pass; mypy passes on the changed files.",
    "interface": "Module `hscaffold.module.board.schedule.mark.mark` (file src/hscaffold/module/board/schedule/mark/mark.py):\nclass ScheduledMark (no base class):\n  VARIABLE: ClassVar[str] = \"HSCAFFOLD_SCHEDULED\"\n  AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"\n  AGENT_VALUE: ClassVar[str] = \"scheduled\"\n  SETTING: ClassVar[str] = \"HSCAFFOLD_SCHEDULED=1\"\n  def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ\n  def is_set(self) -> bool  # True when VARIABLE holds any value that is not empty once stripped, '0' and 'false' included (the conservative side)\n  def in_command(self, words: Sequence[str]) -> bool  # True when one of the leading NAME=value words of a simple command sets VARIABLE to a value not empty once stripped; words from the first word that is no setting on are ignored\n  def apply(self, target: Optional[MutableMapping[str, str]] = None) -> bool  # when is_set(): writes AGENT_VALUE to AGENT_VARIABLE of target (os.environ by default) unless it already holds a non-empty value, logs at INFO, returns True; otherwise changes nothing and returns False\n  Raises nothing.\nRoot command: `hscaffold.command.hscaffold.HscaffoldCommand` calls `ScheduledMark().apply()` at the start of every invocation, in its root Typer callback, before any sub-command runs. Every engine check of HSCAFFOLD_AGENT then refuses under the mark as under an agent's mark: ApprovalGuard.refuse_agent of hscaffold.module.ticket.approval.guard raising SEApprovalByAgent, the push gate, the release, `rule add`, and `adopt --yes` raising SEInstallAgentConfirmationError.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Hooks: guard-git refuses the reserved operations under the mark, the git hooks ignore the bypass",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/guard/reserved/__init__.py",
      "src/hscaffold/module/rule/hook/guard/reserved/reserved.py",
      "src/hscaffold/module/rule/hook/guard/git/git.py",
      "src/hscaffold/module/rule/hook/git/git.py"
    ],
    "brief": "Create ReservedOperationReader. Make GuardGitHook (the PreToolUse guard wired locally, a refusing hook of REQ-T13-01, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) refuse each reserved operation when the run carries the scheduled mark, read from its environment or as a leading setting of a simple command. Make GitHook.bypassed() ignore HSCAFFOLD_GITFLOW_BYPASS under the mark. This applies REQ-T08-08 criteria 1 and 3 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md) and REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md). Without the mark every decision stays as today (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Reuse ShellCommandReader for the words and its SETTING pattern. Write the reader's parsing once, not copied from GuardRoleHook: leave GuardRoleHook unchanged. A refusal is logged through GuardHook._refusal, and no command text is logged. The new environment parameter of GuardGitHook is optional, so the existing callers (src/hscaffold/module/rule/hook/flow.py and the tests) are unchanged.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.rule.hook.guard.reserved.reserved` (file src/hscaffold/module/rule/hook/guard/reserved/reserved.py):\nclass ReservedOperationReader (no base class):\n  RESERVED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]] = (('gh','pr','merge'), ('gh','pr','ready'), ('gh','project','item-edit'), ('gh','label','delete'), ('gh','workflow','run'), ('gh','release','create'), ('glab','mr','merge'), ('hscaffold','release'), ('hscaffold','ticket','approve'))\n  VALUED_OPTIONS: ClassVar[Tuple[str, ...]]  # the same options as GuardRoleHook.VALUED_OPTIONS\n  PROTECTED_LABELS: ClassVar[Tuple[str, ...]] = ('needs-maintainer-approval',)\n  LABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = (('gh','pr'), ('gh','issue'))\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def find(self, commands: List[List[str]]) -> Optional[str]  # takes the simple commands as ShellCommandReader.commands gives them and returns the first reserved operation, or None when there is none. A RESERVED_COMMANDS entry is returned as its words joined by one space, such as 'gh pr merge'. A `gh pr edit` or `gh issue edit` whose --remove-label names a protected label returns 'remove the label needs-maintainer-approval': `--remove-label x` or `--remove-label=x`, comma lists, any case. Leading NAME=value settings are skipped, the program is matched by its lower-case base name without .exe, and options and their values are skipped.\nModule `hscaffold.module.rule.hook.guard.git.git`, class GuardGitHook(GuardHook):\n  new ClassVar SCHEDULED_RULE: ClassVar[str] = 'REQ-T08-08, a scheduled run takes no action reserved to a person.'\n  def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ, stored as self.environment\n  async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision  # signature unchanged. The scheduled check runs first: when ScheduledMark(self.environment).is_set(), or ScheduledMark().in_command(words) is True for one simple command of event.command, and ReservedOperationReader().find(commands) returns an operation, it returns a refusal (HookVerdict.REFUSE) and logs it. The refusal's messages are [f'Refused: a scheduled run cannot run {operation}.', f'Rule: {SCHEDULED_RULE}', 'Allowed: A person runs it in their own session.']. Without the mark every decision is the one of today.\nModule `hscaffold.module.rule.hook.git.git`, class GitHook: def bypassed(self) -> bool  # False, with a WARNING log, when ScheduledMark(self.environment).is_set(); otherwise True when HSCAFFOLD_GITFLOW_BYPASS is non-empty, as today.\nBoth use hscaffold.module.board.schedule.mark.mark.ScheduledMark: ScheduledMark(environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None), with .is_set() -> bool and .in_command(words: Sequence[str]) -> bool. Its VARIABLE is 'HSCAFFOLD_SCHEDULED', and any non-empty value counts.",
    "done_when": "`uv run pytest tests/module/rule/hook -n 2` and `uv run pytest tests/convention -n 2` pass; mypy passes on the changed files.",
    "interface": "Module `hscaffold.module.rule.hook.guard.reserved.reserved` (file src/hscaffold/module/rule/hook/guard/reserved/reserved.py):\nclass ReservedOperationReader (no base class):\n  RESERVED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]] = (('gh','pr','merge'), ('gh','pr','ready'), ('gh','project','item-edit'), ('gh','label','delete'), ('gh','workflow','run'), ('gh','release','create'), ('glab','mr','merge'), ('hscaffold','release'), ('hscaffold','ticket','approve'))\n  VALUED_OPTIONS: ClassVar[Tuple[str, ...]]  # the same options as GuardRoleHook.VALUED_OPTIONS\n  PROTECTED_LABELS: ClassVar[Tuple[str, ...]] = ('needs-maintainer-approval',)\n  LABEL_TARGETS: ClassVar[Tuple[Tuple[str, str], ...]] = (('gh','pr'), ('gh','issue'))\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def find(self, commands: List[List[str]]) -> Optional[str]  # takes the simple commands as ShellCommandReader.commands gives them and returns the first reserved operation, or None when there is none. A RESERVED_COMMANDS entry is returned as its words joined by one space, such as 'gh pr merge'. A `gh pr edit` or `gh issue edit` whose --remove-label names a protected label returns 'remove the label needs-maintainer-approval': `--remove-label x` or `--remove-label=x`, comma lists, any case. Leading NAME=value settings are skipped, the program is matched by its lower-case base name without .exe, and options and their values are skipped.\nModule `hscaffold.module.rule.hook.guard.git.git`, class GuardGitHook(GuardHook):\n  new ClassVar SCHEDULED_RULE: ClassVar[str] = 'REQ-T08-08, a scheduled run takes no action reserved to a person.'\n  def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None  # environment defaults to os.environ, stored as self.environment\n  async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision  # signature unchanged. The scheduled check runs first: when ScheduledMark(self.environment).is_set(), or ScheduledMark().in_command(words) is True for one simple command of event.command, and ReservedOperationReader().find(commands) returns an operation, it returns a refusal (HookVerdict.REFUSE) and logs it. The refusal's messages are [f'Refused: a scheduled run cannot run {operation}.', f'Rule: {SCHEDULED_RULE}', 'Allowed: A person runs it in their own session.']. Without the mark every decision is the one of today.\nModule `hscaffold.module.rule.hook.git.git`, class GitHook: def bypassed(self) -> bool  # False, with a WARNING log, when ScheduledMark(self.environment).is_set(); otherwise True when HSCAFFOLD_GITFLOW_BYPASS is non-empty, as today.\nBoth use hscaffold.module.board.schedule.mark.mark.ScheduledMark: ScheduledMark(environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None), with .is_set() -> bool and .in_command(words: Sequence[str]) -> bool. Its VARIABLE is 'HSCAFFOLD_SCHEDULED', and any non-empty value counts.",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K13",
    "title": "Adapters: render the scheduler-only skills only where a scheduler is",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K06",
      "K09"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/tool.py",
      "tests/contract/ai/common/test_upgrade.py",
      "tests/contract/ai/pack/neutral/test_skill.py",
      "tests/contract/ai/skill/run/test_confirmation.py",
      "tests/contract/ai/skill/run/test_run.py",
      "tests/contract/ai/skill/run/test_missing.py"
    ],
    "brief": "Add AiToolAdapter.rendered_commands() and use it in command_templates, command_files, command_paths and the side-effect lookup of a command file. A command with needs_scheduler is then rendered only for an adapter whose desktop profile names a scheduler, and doctor's skill check (src/hscaffold/engine/skill/check.py, which goes through command_paths) stops asking for board-schedule elsewhere. This applies REQ-T13-12 criteria 1 and 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) and REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): a tool without a scheduler already lists the lack scheduled-run in its DESKTOP_LACKS. Log at DEBUG how many commands are left out. Keep every signature.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.ai.tool`, class AiToolAdapter: new `def rendered_commands(self) -> List[HarnessCommand]` gives the person commands of `self.commands()` in catalogue order. It leaves out each command whose `needs_scheduler` is True when `self.desktop_profile().scheduler` is None. `command_templates(self) -> List[Template]`, `command_files(self, scope: AiToolScope) -> List[FileSpec]` and the side-effect lookup of a command file use it. `command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]` returns [] for a command that rendered_commands leaves out. Every signature is unchanged.\nModule `hscaffold.extension.adapter.ai.claude.claude`, class ClaudeCodeAdapter: new `SCHEDULER: ClassVar[str]` (the name of the Claude desktop app's scheduled tasks) and `SCHEDULER_STEPS: ClassVar[Tuple[str, ...]]` (the steps of its form, at least one). `desktop_profile()` gives them as `scheduler` and `scheduler_steps`. The profile still lacks SCHEDULED_RUN (DESKTOP_LACKS unchanged), so `desktop_profile().has()` holds no SCHEDULED_RUN and `desktop_gaps()` is empty.\nModule `hscaffold.extension.adapter.ai.codex.codex`, class CodexAdapter: the same two ClassVars for the automations of the ChatGPT desktop app, given by `desktop_profile()`, which still lacks SCHEDULED_RUN.\nEvery other adapter keeps `scheduler` None, so board-schedule is not rendered for it.\nThe `harness-commands` catalogue of src/hscaffold/conf/app.yaml gains three entries, after board-release and before claim-take:\n- board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.\n- board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.\n- board-schedule: words [board, schedule], arguments '[--tool <id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.\nTheir templates are src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. HarnessCommand (hscaffold.model.core.skill.command.command) has the field `needs_scheduler: bool` (alias 'needs-scheduler', default False).\n\nPlan change (approved by the person): this task also owns tests/contract/ai/skill/run/test_missing.py, tests/contract/ai/skill/run/test_run.py, tests/contract/ai/skill/run/test_confirmation.py, tests/contract/ai/pack/neutral/test_skill.py and tests/contract/ai/common/test_upgrade.py. Add the three new catalogue entries to their hard-coded lists, in catalogue order after board-release: board-watch and board-babysit everywhere, board-schedule only where the tool names a scheduler (not in COMMAND_SKILLS of test_upgrade.py, since agents-md has none). In test_run.py keep WITH_ARGUMENTS (every command but board-babysit, whose line starts with HSCAFFOLD_SCHEDULED=1). In test_missing.py, parametrise only test_the_paragraph_lies_outside_the_shell_block_and_leaves_its_command_line on test_run.TestRun.WITH_ARGUMENTS; the other tests of the file keep COMMANDS.",
    "done_when": "`uv run pytest tests/extension/adapter/ai/tool tests/contract/ai tests/engine/skill -n 2` passes once K14 and K15 land; `uv run pytest tests/convention -n 2` and mypy pass.",
    "interface": "Module `hscaffold.extension.adapter.ai.tool`, class AiToolAdapter: new `def rendered_commands(self) -> List[HarnessCommand]` gives the person commands of `self.commands()` in catalogue order. It leaves out each command whose `needs_scheduler` is True when `self.desktop_profile().scheduler` is None. `command_templates(self) -> List[Template]`, `command_files(self, scope: AiToolScope) -> List[FileSpec]` and the side-effect lookup of a command file use it. `command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]` returns [] for a command that rendered_commands leaves out. Every signature is unchanged.\nModule `hscaffold.extension.adapter.ai.claude.claude`, class ClaudeCodeAdapter: new `SCHEDULER: ClassVar[str]` (the name of the Claude desktop app's scheduled tasks) and `SCHEDULER_STEPS: ClassVar[Tuple[str, ...]]` (the steps of its form, at least one). `desktop_profile()` gives them as `scheduler` and `scheduler_steps`. The profile still lacks SCHEDULED_RUN (DESKTOP_LACKS unchanged), so `desktop_profile().has()` holds no SCHEDULED_RUN and `desktop_gaps()` is empty.\nModule `hscaffold.extension.adapter.ai.codex.codex`, class CodexAdapter: the same two ClassVars for the automations of the ChatGPT desktop app, given by `desktop_profile()`, which still lacks SCHEDULED_RUN.\nEvery other adapter keeps `scheduler` None, so board-schedule is not rendered for it.\nThe `harness-commands` catalogue of src/hscaffold/conf/app.yaml gains three entries, after board-release and before claim-take:\n- board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.\n- board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.\n- board-schedule: words [board, schedule], arguments '[--tool <id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.\nTheir templates are src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. HarnessCommand (hscaffold.model.core.skill.command.command) has the field `needs_scheduler: bool` (alias 'needs-scheduler', default False).",
    "changes": [],
    "wave": 3,
    "adopted": [
      "tests/contract/ai/common/test_upgrade.py",
      "tests/contract/ai/pack/neutral/test_skill.py",
      "tests/contract/ai/skill/run/test_confirmation.py",
      "tests/contract/ai/skill/run/test_run.py"
    ]
  },
  {
    "id": "K14",
    "title": "Adapters: the scheduler and form steps of the Claude and ChatGPT desktop apps",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/claude.py",
      "src/hscaffold/extension/adapter/ai/codex/codex.py"
    ],
    "brief": "Give ClaudeCodeAdapter and CodexAdapter the SCHEDULER and SCHEDULER_STEPS ClassVars, and pass them to DesktopProfile in desktop_profile(). DESKTOP_LACKS stays unchanged, so the profile still lacks scheduled-run, creating a run by file or API (REQ-T05-13, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md). Word the steps only from what REQ-T13-12 quotes of the vendors' pages (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md, Why; D60, docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md), and invent no menu name the page does not give.\n- Claude desktop app: the Scheduled page's form, or describing the task in a local Desktop session. A local task runs only while the app is open and the computer is awake, and the forms run it at most once an hour. Its schedule, folder and enabled state are changed through the Edit form or by asking Claude.\n- ChatGPT desktop app: a scheduled task is created and updated from a ChatGPT or Codex chat. It works with local projects and runs in the project directory: choose that over an isolated worktree. The Codex command line has no Scheduled management interface.\nUpdate the class docstrings' Attributes and Notes.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.ai.tool`, class AiToolAdapter: new `def rendered_commands(self) -> List[HarnessCommand]` gives the person commands of `self.commands()` in catalogue order. It leaves out each command whose `needs_scheduler` is True when `self.desktop_profile().scheduler` is None. `command_templates(self) -> List[Template]`, `command_files(self, scope: AiToolScope) -> List[FileSpec]` and the side-effect lookup of a command file use it. `command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]` returns [] for a command that rendered_commands leaves out. Every signature is unchanged.\nModule `hscaffold.extension.adapter.ai.claude.claude`, class ClaudeCodeAdapter: new `SCHEDULER: ClassVar[str]` (the name of the Claude desktop app's scheduled tasks) and `SCHEDULER_STEPS: ClassVar[Tuple[str, ...]]` (the steps of its form, at least one). `desktop_profile()` gives them as `scheduler` and `scheduler_steps`. The profile still lacks SCHEDULED_RUN (DESKTOP_LACKS unchanged), so `desktop_profile().has()` holds no SCHEDULED_RUN and `desktop_gaps()` is empty.\nModule `hscaffold.extension.adapter.ai.codex.codex`, class CodexAdapter: the same two ClassVars for the automations of the ChatGPT desktop app, given by `desktop_profile()`, which still lacks SCHEDULED_RUN.\nEvery other adapter keeps `scheduler` None, so board-schedule is not rendered for it.\nThe `harness-commands` catalogue of src/hscaffold/conf/app.yaml gains three entries, after board-release and before claim-take:\n- board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.\n- board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.\n- board-schedule: words [board, schedule], arguments '[--tool <id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.\nTheir templates are src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. HarnessCommand (hscaffold.model.core.skill.command.command) has the field `needs_scheduler: bool` (alias 'needs-scheduler', default False).",
    "done_when": "`uv run pytest tests/extension/adapter/ai/claude/claude/desktop tests/extension/adapter/ai/codex/desktop -n 2` and `uv run pytest tests/convention -n 2` pass; mypy passes on the two files.",
    "interface": "Module `hscaffold.extension.adapter.ai.tool`, class AiToolAdapter: new `def rendered_commands(self) -> List[HarnessCommand]` gives the person commands of `self.commands()` in catalogue order. It leaves out each command whose `needs_scheduler` is True when `self.desktop_profile().scheduler` is None. `command_templates(self) -> List[Template]`, `command_files(self, scope: AiToolScope) -> List[FileSpec]` and the side-effect lookup of a command file use it. `command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]` returns [] for a command that rendered_commands leaves out. Every signature is unchanged.\nModule `hscaffold.extension.adapter.ai.claude.claude`, class ClaudeCodeAdapter: new `SCHEDULER: ClassVar[str]` (the name of the Claude desktop app's scheduled tasks) and `SCHEDULER_STEPS: ClassVar[Tuple[str, ...]]` (the steps of its form, at least one). `desktop_profile()` gives them as `scheduler` and `scheduler_steps`. The profile still lacks SCHEDULED_RUN (DESKTOP_LACKS unchanged), so `desktop_profile().has()` holds no SCHEDULED_RUN and `desktop_gaps()` is empty.\nModule `hscaffold.extension.adapter.ai.codex.codex`, class CodexAdapter: the same two ClassVars for the automations of the ChatGPT desktop app, given by `desktop_profile()`, which still lacks SCHEDULED_RUN.\nEvery other adapter keeps `scheduler` None, so board-schedule is not rendered for it.\nThe `harness-commands` catalogue of src/hscaffold/conf/app.yaml gains three entries, after board-release and before claim-take:\n- board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.\n- board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.\n- board-schedule: words [board, schedule], arguments '[--tool <id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.\nTheir templates are src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, board-babysit.md and board-schedule.md. HarnessCommand (hscaffold.model.core.skill.command.command) has the field `needs_scheduler: bool` (alias 'needs-scheduler', default False).",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Configuration: the three command entries, the board-schedule catalogue and the three skill templates",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K07",
      "K09",
      "K10",
      "K13"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml",
      "src/hscaffold/conf/templates/adapter/ai/command/board-watch.md",
      "src/hscaffold/conf/templates/adapter/ai/command/board-babysit.md",
      "src/hscaffold/conf/templates/adapter/ai/command/board-schedule.md"
    ],
    "brief": "Add the data and the neutral skill templates. They apply REQ-T13-12 criteria 1 to 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), UC-F6-08 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md), BR-F5-04 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), REQ-T08-08 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md) and D60 (docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).\n\n1. In `harness-commands` of src/hscaffold/conf/app.yaml, after board-release and before claim-take, add three entries, each with a one-sentence summary:\n   - board-watch: words [board, watch], arguments '[--json]', kind person, confirms false, side-effects false.\n   - board-babysit: words [board, babysit], arguments '', kind person, confirms true, side-effects true.\n   - board-schedule: words [board, schedule], arguments '[--tool <id>] [--cloud]', kind person, confirms true, side-effects true, needs-scheduler true.\n2. Add a section `board-schedule:`, with a comment line naming REQ-T13-12, read by BoardScheduleCatalogSection into BoardScheduleCatalog:\n   - task-name: hscaffold-babysit.\n   - prompt: one line that calls the board-babysit skill.\n   - schedule: hourly on weekdays.\n   - permissions: the permission prompts the first run asks, one for each command the babysit round runs (hscaffold board babysit, hscaffold board watch, hscaffold doctor).\n   - always-allow: ['hscaffold board watch', 'hscaffold doctor'].\n   - cloud-reason: a cloud scheduled task starts from a fresh clone, without the person's credentials or the engine installed, so the engine refuses it, and this is the lack scheduled-run.\n3. Write the three templates in the shape of board-release.md: front matter with name and description using {{ project.name }}, then the check that hscaffold is on the path.\n   - board-watch.md runs `hscaffold board watch <arguments>` and shows the output as it is.\n   - board-babysit.md runs `HSCAFFOLD_SCHEDULED=1 hscaffold board babysit`, with the PowerShell form `$env:HSCAFFOLD_SCHEDULED = \"1\"; hscaffold board babysit` for Windows. It shows the table as it is and says that a gate waits for the person's answer typed in the session: the schedule, the task's prompt and an earlier answer never count. It holds no instruction to approve, merge or push.\n   - board-schedule.md runs `hscaffold board schedule <arguments>` and shows the task and the steps of the app it runs in. It asks the person in the chat whether the app should create the task. Only after their yes, it asks the app's chat to create exactly that task, local to the project's folder, and shows what the app answered. Without a yes it creates nothing. It says to run the task in the project's folder, not in an app worktree. It lists the permission prompts and recommends 'always allow' only for hscaffold board watch and hscaffold doctor, never for hscaffold * as a whole. For a cloud task it runs `hscaffold board schedule --cloud`, which refuses and says why.\n   Markdown files only, no Python. data-placement and kebab-case-files hold.",
    "done_when": "`uv run pytest tests/extension/adapter/ai/tool/command tests/core/skill/catalog tests/module/board/schedule/catalog -n 2` passes once K13 and K16 land, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K16",
    "title": "Module: BoardSchedule, its catalogue section and its errors",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K10",
      "K11",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/board/schedule/schedule.py",
      "src/hscaffold/module/board/schedule/catalog/__init__.py",
      "src/hscaffold/module/board/schedule/catalog/catalog.py",
      "src/hscaffold/module/board/schedule/exception/__init__.py",
      "src/hscaffold/module/board/schedule/exception/schedule_errors.py"
    ],
    "brief": "Write the module behind `hscaffold board schedule`. It builds one ScheduleGuide per chosen AI tool whose desktop profile names a scheduler, prints the guides, and refuses a cloud task. It never writes a scheduler's file, never starts a process and never calls a scheduler's API. This applies REQ-T13-12 criteria 3 to 8 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), REQ-T05-13 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), BR-F5-04 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) and D60 (docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md). Model BoardScheduleCatalogSection on hscaffold.module.board.watch.catalog.catalog.BoardWatchCatalogSection. Read harness.yaml and choose the adapters as src/hscaffold/engine/skill/check.py does with AdapterLookup. Follow AGENT.md: Logging (ERROR just before each raise), Messages (one sentence per line, `# noqa: E501`), and Exceptions (SEScheduleError family in schedule_errors.py, re-exported). The file module/board/schedule/__init__.py belongs to K11; leave it as K11 wrote it.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.board.schedule.exception` (file schedule_errors.py), re-exported in a sorted __all__: SEScheduleError(SEError), the family base, with subclasses SEScheduleCatalogUnreadableError, SEScheduleCloudRefusedError and SEScheduleNoSchedulerError. SEError comes from hscaffold.core.exception.\nModule `hscaffold.module.board.schedule.catalog.catalog`, class BoardScheduleCatalogSection:\n  SECTION: ClassVar[str] = 'board-schedule'\n  def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None  # AppConfigFile is the one BoardWatchCatalogSection of src/hscaffold/module/board/watch/catalog/catalog.py takes\n  def read(self) -> BoardScheduleCatalog  # raises SEScheduleCatalogUnreadableError, logged at ERROR, when the section is missing or invalid\nModule `hscaffold.module.board.schedule.schedule`, class BoardSchedule:\n  def __init__(self, root: Path, adapters: Optional[Sequence[AiToolAdapter]] = None, catalog: Optional[BoardScheduleCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None  # by default, adapters are the AI tools chosen at the project scope of root's harness.yaml (through AdapterLookup) and catalog is BoardScheduleCatalogSection().read(), both read on first use\n  def guides(self, tool: Optional[str] = None) -> List[ScheduleGuide]  # one guide per adapter whose desktop_profile().scheduler is set, in adapter order, keeping only the adapter whose ID is tool when tool is given. A guide's fields: tool=adapter.ID, display_name=adapter.DISPLAY_NAME, scheduler and steps from the profile, task_name, prompt, schedule, permissions and always_allow from the catalogue, folder=str(root.resolve()). Raises SEScheduleNoSchedulerError, logged at ERROR, when no guide is left; its message names the lack scheduled-run and its replacement, the person calling board-babysit by hand.\n  def lines(self, guide: ScheduleGuide) -> List[str]  # the text shown: the task's name, its prompt, its folder, its schedule, the sentence 'Run it in the project's folder, not in an app worktree: the engine makes its own worktrees.', the numbered steps, the permission prompts, and the always-allow advice naming only the catalogue's always_allow entries\n  def refuse_cloud(self) -> None  # raises SEScheduleCloudRefusedError, logged at ERROR, whose message is the catalogue's cloud_reason and names the lack scheduled-run\n  def show(self, tool: Optional[str] = None, cloud: bool = False) -> int  # with cloud, calls refuse_cloud(). Otherwise it prints lines(guide) of every guide through the console, logs at INFO and returns 0.\n  BoardSchedule writes no file, starts no process and opens no network connection.\nModels used: hscaffold.model.module.board.schedule.catalog.catalog.BoardScheduleCatalog (fields task_name, prompt, schedule, permissions, always_allow, cloud_reason; aliases task-name, always-allow, cloud-reason) and hscaffold.model.module.board.schedule.guide.guide.ScheduleGuide (fields tool, display_name, scheduler, steps, task_name, prompt, folder, schedule, permissions, always_allow).\nThe shipped app.yaml section `board-schedule` holds task-name 'hscaffold-babysit', a one-line prompt calling the board-babysit skill, schedule 'hourly on weekdays', the permission prompts of the first run, always-allow ['hscaffold board watch', 'hscaffold doctor'], and cloud-reason.",
    "done_when": "`uv run pytest tests/module/board/schedule -n 2` and `uv run pytest tests/convention -n 2` pass; mypy passes on src/hscaffold/module/board/schedule.",
    "interface": "Module `hscaffold.module.board.schedule.exception` (file schedule_errors.py), re-exported in a sorted __all__: SEScheduleError(SEError), the family base, with subclasses SEScheduleCatalogUnreadableError, SEScheduleCloudRefusedError and SEScheduleNoSchedulerError. SEError comes from hscaffold.core.exception.\nModule `hscaffold.module.board.schedule.catalog.catalog`, class BoardScheduleCatalogSection:\n  SECTION: ClassVar[str] = 'board-schedule'\n  def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None  # AppConfigFile is the one BoardWatchCatalogSection of src/hscaffold/module/board/watch/catalog/catalog.py takes\n  def read(self) -> BoardScheduleCatalog  # raises SEScheduleCatalogUnreadableError, logged at ERROR, when the section is missing or invalid\nModule `hscaffold.module.board.schedule.schedule`, class BoardSchedule:\n  def __init__(self, root: Path, adapters: Optional[Sequence[AiToolAdapter]] = None, catalog: Optional[BoardScheduleCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None  # by default, adapters are the AI tools chosen at the project scope of root's harness.yaml (through AdapterLookup) and catalog is BoardScheduleCatalogSection().read(), both read on first use\n  def guides(self, tool: Optional[str] = None) -> List[ScheduleGuide]  # one guide per adapter whose desktop_profile().scheduler is set, in adapter order, keeping only the adapter whose ID is tool when tool is given. A guide's fields: tool=adapter.ID, display_name=adapter.DISPLAY_NAME, scheduler and steps from the profile, task_name, prompt, schedule, permissions and always_allow from the catalogue, folder=str(root.resolve()). Raises SEScheduleNoSchedulerError, logged at ERROR, when no guide is left; its message names the lack scheduled-run and its replacement, the person calling board-babysit by hand.\n  def lines(self, guide: ScheduleGuide) -> List[str]  # the text shown: the task's name, its prompt, its folder, its schedule, the sentence 'Run it in the project's folder, not in an app worktree: the engine makes its own worktrees.', the numbered steps, the permission prompts, and the always-allow advice naming only the catalogue's always_allow entries\n  def refuse_cloud(self) -> None  # raises SEScheduleCloudRefusedError, logged at ERROR, whose message is the catalogue's cloud_reason and names the lack scheduled-run\n  def show(self, tool: Optional[str] = None, cloud: bool = False) -> int  # with cloud, calls refuse_cloud(). Otherwise it prints lines(guide) of every guide through the console, logs at INFO and returns 0.\n  BoardSchedule writes no file, starts no process and opens no network connection.\nModels used: hscaffold.model.module.board.schedule.catalog.catalog.BoardScheduleCatalog (fields task_name, prompt, schedule, permissions, always_allow, cloud_reason; aliases task-name, always-allow, cloud-reason) and hscaffold.model.module.board.schedule.guide.guide.ScheduleGuide (fields tool, display_name, scheduler, steps, task_name, prompt, folder, schedule, permissions, always_allow).\nThe shipped app.yaml section `board-schedule` holds task-name 'hscaffold-babysit', a one-line prompt calling the board-babysit skill, schedule 'hourly on weekdays', the permission prompts of the first run, always-allow ['hscaffold board watch', 'hscaffold doctor'], and cloud-reason.",
    "changes": [],
    "wave": 5
  },
  {
    "id": "K19",
    "title": "READMEs: skill and board models, the AI adapters, and the contract tests",
    "agent": "doc-writer",
    "depends_on": [
      "K06",
      "K09",
      "K10",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/model/core/skill/README.md",
      "src/hscaffold/model/module/board/README.md",
      "src/hscaffold/extension/adapter/ai/README.md",
      "src/hscaffold/extension/adapter/ai/claude/README.md",
      "src/hscaffold/extension/adapter/ai/codex/README.md",
      "tests/contract/README.md"
    ],
    "brief": "Update six READMEs with the readme skill's shape (TKT-29): prose on how it works, the Mermaid diagram updated, and no graph drawn. Write in British English.\n- src/hscaffold/model/core/skill/README.md: the needs-scheduler field of HarnessCommand (REQ-T13-10, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md).\n- src/hscaffold/model/module/board/README.md: the schedule/ models BoardScheduleCatalog and ScheduleGuide (REQ-T13-12, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md).\n- src/hscaffold/extension/adapter/ai/README.md: rendered_commands, board-schedule rendered only where a profile names a scheduler, and the lack scheduled-run with its replacement (REQ-T05-07, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md; REQ-T05-13, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md).\n- src/hscaffold/extension/adapter/ai/claude/README.md and src/hscaffold/extension/adapter/ai/codex/README.md: each app's scheduler and form steps in the desktop profile, alongside the lack of scheduled-run.\n- tests/contract/README.md: the contract tests now follow rendered_commands.\nThe planner facts list src/hscaffold/extension/adapter/ai/claude/README.md, src/hscaffold/extension/adapter/ai/codex/README.md and tests/contract/README.md as held by the open ticket T9.42. Edit them only once the start rule lets this ticket run.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/skill`, `--folder src/hscaffold/model/module/board`, `--folder src/hscaffold/extension/adapter/ai`, `--folder src/hscaffold/extension/adapter/ai/claude`, `--folder src/hscaffold/extension/adapter/ai/codex` and `--folder tests/contract` each print nothing.",
    "interface": "",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K17",
    "title": "Command: hscaffold board schedule",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K16"
    ],
    "files": [
      "src/hscaffold/command/board/schedule/__init__.py",
      "src/hscaffold/command/board/schedule/schedule.py",
      "src/hscaffold/command/board/board.py"
    ],
    "brief": "Add ScheduleCommand in the sub-folder command/board/schedule/, because command/board/ already holds five Python files, and register it in BoardCommand after babysit. Follow BabysitCommand (src/hscaffold/command/board/babysit/babysit.py): a command class holds no logic and calls BoardSchedule (AGENT.md, Harness-Scaffold section: Typer only in command/, no branch, loop, try or with). This is the command named by the assumption of TICKET.md for REQ-T13-12 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md) and D60 (docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md). Help texts are full sentences in British English.\n\nInterface (the tests and the code meet on it): Module `hscaffold.command.board.schedule.schedule` (file src/hscaffold/command/board/schedule/schedule.py), class ScheduleCommand(LifecycleCommand) of hscaffold.command.lifecycle.lifecycle, holding no logic:\n  NAME: ClassVar[str] = 'schedule'\n  HELP: ClassVar[str]\n  TOOL_HELP: ClassVar[str]\n  CLOUD_HELP: ClassVar[str]\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def callback(self) -> Callable[..., None]  # the bound schedule method\n  def register(self, app: typer.Typer) -> None  # adds 'schedule' to the board group\n  def schedule(self, ctx: typer.Context, tool: Annotated[Optional[str], typer.Option('--tool', help=ScheduleCommand.TOOL_HELP)] = None, cloud: Annotated[bool, typer.Option('--cloud', help=ScheduleCommand.CLOUD_HELP)] = False) -> None  # self._leave(ctx, BoardSchedule(self._roots().project).show(tool, cloud))\nModule `hscaffold.command.board.board`, class BoardCommand: new attribute `schedule: ScheduleCommand`, registered in the board group after babysit.\nModule called: hscaffold.module.board.schedule.schedule.BoardSchedule(root: Path, adapters: Optional[Sequence[AiToolAdapter]] = None, catalog: Optional[BoardScheduleCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None), with show(tool: Optional[str] = None, cloud: bool = False) -> int. show prints each app's guide and returns 0. With cloud it raises SEScheduleCloudRefusedError (hscaffold.module.board.schedule.exception), which ErrorReport turns into exit code 1. It raises SEScheduleNoSchedulerError when no chosen tool names a scheduler. It writes no file and opens no connection.",
    "done_when": "`uv run pytest tests/command/board -n 2` and `uv run pytest tests/convention -n 2` pass; mypy passes on src/hscaffold/command/board.",
    "interface": "Module `hscaffold.command.board.schedule.schedule` (file src/hscaffold/command/board/schedule/schedule.py), class ScheduleCommand(LifecycleCommand) of hscaffold.command.lifecycle.lifecycle, holding no logic:\n  NAME: ClassVar[str] = 'schedule'\n  HELP: ClassVar[str]\n  TOOL_HELP: ClassVar[str]\n  CLOUD_HELP: ClassVar[str]\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def callback(self) -> Callable[..., None]  # the bound schedule method\n  def register(self, app: typer.Typer) -> None  # adds 'schedule' to the board group\n  def schedule(self, ctx: typer.Context, tool: Annotated[Optional[str], typer.Option('--tool', help=ScheduleCommand.TOOL_HELP)] = None, cloud: Annotated[bool, typer.Option('--cloud', help=ScheduleCommand.CLOUD_HELP)] = False) -> None  # self._leave(ctx, BoardSchedule(self._roots().project).show(tool, cloud))\nModule `hscaffold.command.board.board`, class BoardCommand: new attribute `schedule: ScheduleCommand`, registered in the board group after babysit.\nModule called: hscaffold.module.board.schedule.schedule.BoardSchedule(root: Path, adapters: Optional[Sequence[AiToolAdapter]] = None, catalog: Optional[BoardScheduleCatalog] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None), with show(tool: Optional[str] = None, cloud: bool = False) -> int. show prints each app's guide and returns 0. With cloud it raises SEScheduleCloudRefusedError (hscaffold.module.board.schedule.exception), which ErrorReport turns into exit code 1. It raises SEScheduleNoSchedulerError when no chosen tool names a scheduler. It writes no file and opens no connection.",
    "changes": [],
    "wave": 6
  },
  {
    "id": "K18",
    "title": "READMEs: board, rule hooks, command and configuration",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12",
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/command/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update four READMEs with the readme skill's shape (TKT-29): prose on how it works, the Mermaid diagram updated, and no graph drawn. Write in British English.\n- src/hscaffold/module/board/README.md: the new schedule/ package. Cover BoardSchedule, its guides and lines, the cloud refusal, and ScheduledMark with its apply. Say that no scheduler file is written and no scheduler API is called (REQ-T13-12, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md).\n- src/hscaffold/module/rule/README.md: ReservedOperationReader, guard-git under the scheduled mark, and the bypass the git hooks ignore under it (REQ-T08-08, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md; REQ-T08-04, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n- src/hscaffold/command/README.md: `hscaffold board schedule [--tool <id>] [--cloud]`, and the root callback applying the mark.\n- src/hscaffold/conf/README.md: the three harness-commands entries with needs-scheduler, the board-schedule section, and the three templates (UC-F6-08, docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md; D60, docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).\nEdit src/hscaffold/module/rule/README.md and src/hscaffold/conf/README.md as they are on the development branch now.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board`, `--folder src/hscaffold/module/rule`, `--folder src/hscaffold/command` and `--folder src/hscaffold/conf` each print nothing.",
    "interface": "",
    "changes": [],
    "wave": 7
  },
  {
    "id": "K20",
    "title": "Manual: the schedule sub-command in the board page",
    "agent": "doc-writer",
    "depends_on": [
      "K17"
    ],
    "files": [
      "docs/manual/f06-board-gitflow-and-release.md"
    ],
    "brief": "Update the user manual page docs/manual/f06-board-gitflow-and-release.md for the new `hscaffold board schedule` sub-command (REQ-T13-12, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md). In the `hscaffold board --help` console block, after the line `  babysit   Run one round that watches the open pull requests, and plan...`, add the `schedule` line exactly as `uv run hscaffold board --help` prints it (today `  schedule  Show how to create the scheduled babysit task in each app...`). Change nothing else on the page. Done when `uv run pytest tests/layout/documentation/manual -n 2` passes. Write in British English.",
    "done_when": "The help block of the page matches `hscaffold board --help`, and tests/layout/documentation/manual/run/test_run.py passes for f06-board-gitflow-and-release.",
    "interface": "No code interface: one console block of a manual page.",
    "wave": 7
  },
  {
    "id": "K21",
    "title": "Manual and AI-tool interface: the schedule sub-command and rendered_commands",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K17",
      "K20"
    ],
    "files": [
      "docs/manual/f06-board-gitflow-and-release.md",
      "docs/technical/interfaces/ai-tool.md"
    ],
    "brief": "Document the new `hscaffold board schedule` sub-command and the new `rendered_commands` method, so that the two documentation tests the verifier found failing pass (REQ-T13-12, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md).\n\n1. docs/manual/f06-board-gitflow-and-release.md: in the console block of the section on watching and babysitting the pull requests, after the `$ hscaffold board babysit --help` output and before the closing fence, add `$ hscaffold board schedule --help` and its output exactly as `uv run hscaffold board schedule --help` prints it (Usage line, the summary 'Show how to create the scheduled babysit task in each app that has a scheduler.', and the options `--tool <str>`, `--cloud` and `--help`). After the paragraph that follows the block, add one paragraph: `hscaffold board schedule` shows, for each AI coding tool whose app has a scheduler, how to create the scheduled babysit task there; `--tool` shows the guide of one tool only, by its id; `--cloud` asks for a task that runs in the cloud, which is refused with the reason. Keep the help line K20 added. Change nothing else on the page.\n2. docs/technical/interfaces/ai-tool.md: add a row `| `rendered_commands` | Lists the person commands the tool gets a skill or command file for, without those that need a scheduler when the desktop profile names none. |` to the method table, right after the `commands` row, and the line `    def rendered_commands(self) -> List[HarnessCommand]: ...` to the signature block, right after `    def commands(self) -> HarnessCommandCatalog: ...`. Read src/hscaffold/extension/adapter/ai/tool.py for the exact signature. Change nothing else.\n\nWrite in British English, with no em dash.",
    "done_when": "uv run pytest tests/layout/documentation/manual tests/layout/documentation/technical/test_interface.py -n 2 passes, test_every_command_appears_in_the_manual[hscaffold-board-schedule], test_every_option_appears_beside_its_command[hscaffold-board-schedule] and test_the_signatures_match_the_class[ai-tool.md] included.",
    "interface": "No code interface: a console block and a paragraph of a manual page, and one row and one signature of an interface page.",
    "wave": 8
  }
]
```

</details>

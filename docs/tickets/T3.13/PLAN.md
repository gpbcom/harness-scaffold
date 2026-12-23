# 🎫 T3.13: Hook catalogue: Git and ownership guards, session sync, CI role guard and status line

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)
- [📌 REQ-T13-02](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md)
- [🔌 I-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)
- [📌 REQ-T13-05](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)
- [📌 REQ-T13-06](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md)
- [📏 BR-F6-01 Long-lived branches change only through pull requests](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)
- [📏 BR-F5-03 A file is owned by one task per wave](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)
- [📝 UC-F6-05 Give each branch its verdict and prune](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [⚙️ T13 AI tool settings and hooks](../../specs/03-technical/t13-ai-tool-settings-and-hooks/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.13 is planned as 34 tasks: 13 test-writer tasks in wave 1, 15 implementer tasks and 6 doc-writer tasks. The four missing hooks (guard-git, guard-ownership, guard-role, sync-branches) are one class each under src/hscaffold/module/rule/hook/guard/. A guard fails closed and the other hooks fail open. A HookMapping per adapter (Claude Code, Codex, Gemini CLI, Cursor) wires each hook to the tool's own event or reports a lack. HookFlow runs all six hooks through that mapping, and the status line is a new offline command. Three things to check at approval: (1) the run must wait for T5.28, T5.07 and T4.11, which hold README, template and test files this ticket has to change; (2) Antigravity also declares the hooks capability but is not wired, because TICKET.md lists four adapter folders and no specification gives its JSON answer, so acceptance criterion 8 is met for four adapters only; (3) sync-branches has the background job built and tested, but no command to start until the P6 verdicts exist, so until then it allows and says so.

## 🧐 Assumptions

- Q10 (hooks on Windows) is still open: `hscaffold hook <name>` and the frozen binary are its Proposed answer, taken as written.
- The hook names and `hscaffold status-line` are Proposed in REQ-T13-01 and REQ-T13-06, taken as written.
- The roadmap row lists `guard-git`, `guard-ownership`, `sync-branches`, `guard-role` and the status line; `guard-confirm` of REQ-T13-01 is not named in it and is not built here.
- The acceptance criteria give the business rules and use cases the hooks serve, since the roadmap row names no use case of its own: `guard-git` and `sync-branches` serve BR-F6-01 and UC-F6-05, `guard-ownership` BR-F5-03.
- The failing mode of each guard (refuse on a broken event) and the time limits are Proposed in REQ-T13-02, taken as written.
- Held files: this ticket cannot avoid files that T5.28 holds (the templates and README of conf, the READMEs of the adapters and of module/rule, extension/adapter/ai/tool.py, and the template tests of Codex, Gemini CLI and Cursor), that T5.07 holds (the README and graph of command) and that T4.11 holds (the README and graph of tests/contract). The plan gives them to one task each, and the run waits under the start rule (TKT-16) until those three tickets are merged.
- Antigravity is not wired. TICKET.md lists four adapter folders (claude, codex, gemini, cursor), and no specification gives the JSON answer REQ-T13-09 says Antigravity refuses with. Yet its adapter declares the hooks capability and I-T13-01 lists it, so acceptance criterion 8 is read as 'every adapter that gives a hook mapping', which is these four. Its template still calls 'hscaffold hook guard', a name that is not in the catalogue, so that command exits 2 as an unknown hook, as it does today. The person may add an Antigravity task at approval.
- The command stays in src/hscaffold/command/rule/hook.py, where T3.03 built it, and not in command/hook.py as TICKET.md writes.
- Only the events already in each tool's shipped template are used (TKT-8). Any other hook is reported as a lack with its replacement, even if the tool may have such an event: guard-ownership, guard-role, check-touched and sync-branches for Codex; guard-role, check-touched and sync-branches for Gemini CLI; guard-ownership, guard-role and sync-branches for Cursor.
- The shapes of the events of Codex, Gemini CLI and Cursor are not in the specifications. Codex and Gemini CLI are read in Claude Code's shape (cwd, tool_name, tool_input), and Cursor with command, file_path and cwd at the top level and workspace_roots when there is no cwd. The contract recordings are written from these shapes and not captured from the real tools.
- All four tools are answered by exit code 2 with the message on the standard error. I-T13-01 states it for Claude Code only; it is taken as the conservative answer for the others.
- The tools of each CI agent role are read from a new key, orchestrator.ci-roles of harness.yaml, and HarnessConfig gains the optional orchestrator section to read it. The role comes from the environment setting HSCAFFOLD_AGENT_ROLE. REQ-T13-05 names neither the key, the setting nor the form of an entry (a tool name, or a tool name with a command prefix).
- guard-git refuses every git commit, merge, rebase, reset, push and stash (but stash list and show) by an agent, as the Git writes reserved to a person, not only those on a long-lived branch. HSCAFFOLD_GITFLOW_BYPASS is the proposed name of the setting it refuses to see set.
- sync-branches has no command to start until P6 builds the branch verdicts, so it allows and says so. The background start of acceptance criterion 4 is built and tested with a stand-in command; the real pruning and rebasing in the background is seen only once P6 supplies the command.
- The worker worktree that guard-ownership recognises is the engine's, <parent>/.<checkout>-hscaffold/<ticket>-<task>, and the plan is read from the main checkout. Outside such a worktree it allows and says so. A write outside both the worktree and the main checkout is allowed.
- The hooks follow the module of REQ-T13-01's table at run time (guard-git and sync-branches with board, guard-ownership and guard-role with tickets, the others with rules): a hook of a module that is off exits 0. Leaving the hook out of the installed settings when its module is off is not in TICKET.md and is not built.
- The time limits are written in Claude Code's settings only (10 s for the guards and sync-branches, 300 s for check-touched), since the specifications give no timeout key for the other tools. The engine stops a guard at 9 s, just before the tool's limit.
- The lacks of the hooks are reported by 'hscaffold hook --list' and by hook_lacks() of each mapping. They stay out of lacks(), because the adapter contract refuses a capability both declared and lacking. The doctor and the wizard are outside the ticket's areas and do not show them.
- The rule broken and the allowed way are carried in the messages of HookDecision, whose fields do not change.
- The status line is placed in src/hscaffold/module/rule/status/. A ticket counts as running when its journal has a task running or handed off. The board's counts are read from hscaffold/board-items.json in the Git common folder, as a JSON object with an items list. E-F6-01 names the file but not its exact shape, so P6 may have to adjust one class.
- --tool now defaults to claude-code, the adapter's id. The older value claude is still accepted.
- guard-confirm of REQ-T13-01 is not built, as TICKET.md says.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | 8 of 13 |
| 2 | [K14](#k14), [K15](#k15), [K16](#k16), [K28](#k28) | 4 of 4 |
| 3 | [K17](#k17), [K22](#k22) | 2 of 2 |
| 4 | [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26) | 8 of 8 |
| 5 | [K27](#k27), [K31](#k31), [K32](#k32), [K33](#k33) | 4 of 4 |
| 6 | [K29](#k29), [K30](#k30), [K34](#k34) | 3 of 3 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the hook event model and its enums | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K02](#k02) Tests of the hook wiring and answer models and the adapter error | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K03](#k03) Tests of the tools of each CI agent role in harness.yaml | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K04](#k04) Tests of the hook base, the guard base and the shell command reader | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K05](#k05) Tests of guard-git | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K06](#k06) Tests of guard-ownership | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K07](#k07) Tests of guard-role | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K08](#k08) Tests of sync-branches and its background job | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K09](#k09) Tests of the hook mapping base of the adapters | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K10](#k10) Contract tests of the hooks for every adapter | 🧪 test-writer | none | [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) |
| 1 | [K11](#k11) Tests of the hooks in each tool's shipped templates | 🧪 test-writer | none | [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26) |
| 1 | [K12](#k12) Tests of the hook flow, the tool lookup, the errors and the command | 🧪 test-writer | none | [K27](#k27) |
| 1 | [K13](#k13) Tests of the status line | 🧪 test-writer | none | [K28](#k28) |
| 2 | [K14](#k14) Hook event model and its enums | 🐍 implementer | [K01](#k01) | [K17](#k17), [K22](#k22) |
| 2 | [K15](#k15) Hook wiring and answer models, and the adapter error | 🐍 implementer | [K02](#k02) | [K22](#k22) |
| 2 | [K16](#k16) Tools of each CI agent role in the configuration | 🐍 implementer | [K03](#k03) | [K20](#k20), [K33](#k33) |
| 2 | [K28](#k28) Status line and its command | 🐍 implementer | [K13](#k13) | [K29](#k29), [K30](#k30) |
| 3 | [K17](#k17) Hook base, guard base and shell command reader | 🐍 implementer | [K04](#k04), [K14](#k14) | [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21) |
| 3 | [K22](#k22) Hook mapping base of the adapters | 🐍 implementer | [K09](#k09), [K14](#k14), [K15](#k15) | [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26) |
| 4 | [K18](#k18) guard-git | 🐍 implementer | [K05](#k05), [K17](#k17) | [K27](#k27) |
| 4 | [K19](#k19) guard-ownership | 🐍 implementer | [K06](#k06), [K17](#k17) | [K27](#k27) |
| 4 | [K20](#k20) guard-role | 🐍 implementer | [K07](#k07), [K16](#k16), [K17](#k17) | [K27](#k27) |
| 4 | [K21](#k21) sync-branches and its background job | 🐍 implementer | [K08](#k08), [K17](#k17) | [K27](#k27) |
| 4 | [K23](#k23) Hooks of the Claude Code adapter | 🐍 implementer | [K10](#k10), [K11](#k11), [K22](#k22) | [K27](#k27), [K31](#k31), [K33](#k33) |
| 4 | [K24](#k24) Hooks of the Codex adapter | 🐍 implementer | [K10](#k10), [K11](#k11), [K22](#k22) | [K27](#k27), [K31](#k31), [K33](#k33) |
| 4 | [K25](#k25) Hooks of the Gemini CLI adapter | 🐍 implementer | [K10](#k10), [K11](#k11), [K22](#k22) | [K27](#k27), [K32](#k32), [K33](#k33) |
| 4 | [K26](#k26) Hooks of the Cursor adapter | 🐍 implementer | [K10](#k10), [K11](#k11), [K22](#k22) | [K27](#k27), [K32](#k32), [K33](#k33) |
| 5 | [K27](#k27) Hook flow over the whole catalogue, tool lookup and command | 🐍 implementer | [K10](#k10), [K12](#k12), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26) | [K29](#k29), [K30](#k30), [K34](#k34) |
| 5 | [K31](#k31) READMEs of the Claude Code and Codex adapters | 📝 doc-writer | [K23](#k23), [K24](#k24) | none |
| 5 | [K32](#k32) READMEs of the Gemini CLI and Cursor adapters | 📝 doc-writer | [K25](#k25), [K26](#k26) | none |
| 5 | [K33](#k33) READMEs of the configuration models and of conf | 📝 doc-writer | [K16](#k16), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26) | none |
| 6 | [K29](#k29) READMEs of the rule module and of its models | 📝 doc-writer | [K27](#k27), [K28](#k28) | none |
| 6 | [K30](#k30) README of the commands | 📝 doc-writer | [K27](#k27), [K28](#k28) | none |
| 6 | [K34](#k34) README of the contract tests | 📝 doc-writer | [K27](#k27) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the hook event model and its enums"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the hook wiring and answer models and the adapter error"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the tools of each CI agent role in harness.yaml"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the hook base, the guard base and the shell command reader"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of guard-git"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of guard-ownership"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of guard-role"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of sync-branches and its background job"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the hook mapping base of the adapters"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Contract tests of the hooks for every adapter"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests of the hooks in each tool's shipped templates"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests of the hook flow, the tool lookup, the errors and the command"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Tests of the status line"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Hook event model and its enums"]:::implementer
    K15["K15 · 🐍 implementer<br/>Hook wiring and answer models, and the adapter error"]:::implementer
    K16["K16 · 🐍 implementer<br/>Tools of each CI agent role in the configuration"]:::implementer
    K28["K28 · 🐍 implementer<br/>Status line and its command"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Hook base, guard base and shell command reader"]:::implementer
    K22["K22 · 🐍 implementer<br/>Hook mapping base of the adapters"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K18["K18 · 🐍 implementer<br/>guard-git"]:::implementer
    K19["K19 · 🐍 implementer<br/>guard-ownership"]:::implementer
    K20["K20 · 🐍 implementer<br/>guard-role"]:::implementer
    K21["K21 · 🐍 implementer<br/>sync-branches and its background job"]:::implementer
    K23["K23 · 🐍 implementer<br/>Hooks of the Claude Code adapter"]:::implementer
    K24["K24 · 🐍 implementer<br/>Hooks of the Codex adapter"]:::implementer
    K25["K25 · 🐍 implementer<br/>Hooks of the Gemini CLI adapter"]:::implementer
    K26["K26 · 🐍 implementer<br/>Hooks of the Cursor adapter"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K27["K27 · 🐍 implementer<br/>Hook flow over the whole catalogue, tool lookup and command"]:::implementer
    K31["K31 · 📝 doc-writer<br/>READMEs of the Claude Code and Codex adapters"]:::doc_writer
    K32["K32 · 📝 doc-writer<br/>READMEs of the Gemini CLI and Cursor adapters"]:::doc_writer
    K33["K33 · 📝 doc-writer<br/>READMEs of the configuration models and of conf"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K29["K29 · 📝 doc-writer<br/>READMEs of the rule module and of its models"]:::doc_writer
    K30["K30 · 📝 doc-writer<br/>README of the commands"]:::doc_writer
    K34["K34 · 📝 doc-writer<br/>README of the contract tests"]:::doc_writer
  end
  K01 --> K14
  K02 --> K15
  K03 --> K16
  K13 --> K28
  K04 --> K17
  K14 --> K17
  K09 --> K22
  K14 --> K22
  K15 --> K22
  K05 --> K18
  K17 --> K18
  K06 --> K19
  K17 --> K19
  K07 --> K20
  K16 --> K20
  K17 --> K20
  K08 --> K21
  K17 --> K21
  K10 --> K23
  K11 --> K23
  K22 --> K23
  K10 --> K24
  K11 --> K24
  K22 --> K24
  K10 --> K25
  K11 --> K25
  K22 --> K25
  K10 --> K26
  K11 --> K26
  K22 --> K26
  K10 --> K27
  K12 --> K27
  K18 --> K27
  K19 --> K27
  K20 --> K27
  K21 --> K27
  K23 --> K27
  K24 --> K27
  K25 --> K27
  K26 --> K27
  K23 --> K31
  K24 --> K31
  K25 --> K32
  K26 --> K32
  K16 --> K33
  K23 --> K33
  K24 --> K33
  K25 --> K33
  K26 --> K33
  K27 --> K29
  K28 --> K29
  K27 --> K30
  K28 --> K30
  K27 --> K34
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the hook event model and its enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/hook/test_enums.py`
- `tests/model/module/rule/hook/event/test_event.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the two files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the new cases fail only because the new members and fields do not exist yet.

**Brief:**

Update the two existing test files for the wider hook event of [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md) and the hook names of [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md). Read both files first and keep every case that still holds.

Cover: the exact members and values of HookKind, HookMode, HookName and HookVerdict; the defaults of the new fields (mode local, command None, tool_name None); a full valid construction; None giving the default of each new field; each bad value (wrong type, empty or blank string, unknown mode) raising its own exception; the kind of each of the six hook names (parametrised); the name error text listing the six names; unknown keys refused; a round trip through the kebab-case aliases (tool-name, agent-id).

Rules: AGENT.md (Tests, Typing, Imports), one Test class per file, no unittest.mock, no __init__.py in tests. The tests are written before the code (TKT-4).

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.hook.enums (each enum a @unique StrEnum, enums sorted by name):
- class HookKind: AFTER_WRITE = "after-write", AGENT_STOP = "agent-stop", BEFORE_SHELL = "before-shell", BEFORE_TOOL = "before-tool", BEFORE_WRITE = "before-write", SESSION_START = "session-start"
- class HookMode: CI = "ci", LOCAL = "local"
- class HookName: CHECK_TOUCHED = "check-touched", FORMAT_EDITED = "format-edited", GUARD_GIT = "guard-git", GUARD_OWNERSHIP = "guard-ownership", GUARD_ROLE = "guard-role", SYNC_BRANCHES = "sync-branches"
- class HookVerdict: unchanged (ALLOW, REFUSE, REPORT)

Module hscaffold.model.module.rule.hook.event.event, class HookEvent(BaseModel), frozen, kebab-case aliases, extra forbidden. Existing fields unchanged: name: HookName, tool: str, cwd: str, paths: List[str] = [], agent_id: Optional[str] = None. New fields:
- mode: HookMode = HookMode.LOCAL (None gives LOCAL; a HookMode or its value; else SEHookEventInvalidMode)
- command: Optional[str] = None (None or a non-blank string, kept unstripped; else SEHookEventInvalidCommand)
- tool_name: Optional[str] = None (None or a non-blank string, stripped; else SEHookEventInvalidToolName)
- @property kind(self) -> HookKind: guard-git BEFORE_SHELL, guard-ownership BEFORE_WRITE, format-edited AFTER_WRITE, check-touched AGENT_STOP, sync-branches SESSION_START, guard-role BEFORE_TOOL
- the second argument of SEHookEventInvalidName reads "Must be one of check-touched, format-edited, guard-git, guard-ownership, guard-role or sync-branches."

Module hscaffold.model.module.rule.hook.event.exception re-exports, besides the existing ones, SEHookEventInvalidCommand, SEHookEventInvalidMode and SEHookEventInvalidToolName, each with the base and the (cause, action) arguments of the existing exceptions of hook_event_exceptions.py.

### <a id="k02"></a>K02: Tests of the hook wiring and answer models and the adapter error

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/adapter/ai/hook/wiring/test_wiring.py`
- `tests/model/extension/adapter/ai/hook/answer/test_answer.py`
- `tests/model/extension/adapter/ai/exception/test_adapter_errors.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the three files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the new tests fail only because the modules do not exist yet.

**Brief:**

Write the tests of the two models an adapter exchanges in [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): the event and matcher a hook is wired to, and the exit code, standard output and standard error the tool expects. Extend the existing tests/model/extension/adapter/ai/exception/test_adapter_errors.py with the new adapter error, as the existing errors are tested there.

Each model has the six tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Bad values include a blank event, a number, a bool as exit code, and an exit code outside 0 to 255.

Rules: AGENT.md (Tests, Pydantic models), one Test class per file, specific exceptions asserted. The tests are written before the code (TKT-4).

Interface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.ai.hook.wiring.wiring, class HookWiring(BaseModel), frozen, extra forbidden, defaults validated:
- event: str (required, stripped, not blank; else SEHookWiringInvalidEvent)
- matcher: Optional[str] = None (None or a non-blank string, stripped; else SEHookWiringInvalidMatcher)
Module hscaffold.model.extension.adapter.ai.hook.wiring.exception re-exports SEInvalidHookWiringException (base, a SEInvalidModelException), SEHookWiringInvalidEvent and SEHookWiringInvalidMatcher, from hook_wiring_exceptions.py.

Module hscaffold.model.extension.adapter.ai.hook.answer.answer, class HookAnswer(BaseModel), frozen, extra forbidden, defaults validated, ClassVars EXIT_CODE_MIN = 0 and EXIT_CODE_MAX = 255:
- exit_code: int = 0 (None gives 0; a bool, another type or a value out of bounds raises SEHookAnswerInvalidExitCode)
- stdout: str = "" (None gives ""; another type raises SEHookAnswerInvalidStdout)
- stderr: str = "" (None gives ""; another type raises SEHookAnswerInvalidStderr)
Module hscaffold.model.extension.adapter.ai.hook.answer.exception re-exports SEInvalidHookAnswerException (base, a SEInvalidModelException), SEHookAnswerInvalidExitCode, SEHookAnswerInvalidStderr and SEHookAnswerInvalidStdout, from hook_answer_exceptions.py.
Every exception takes (cause: str, action: str), as the other model exceptions of hscaffold.model do.

Module hscaffold.model.extension.adapter.ai.exception also re-exports class SEAdapterHookEventUnreadable(SEAdapterError), constructed as SEAdapterHookEventUnreadable(adapter_id: str, cause: str, action: str), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.

### <a id="k03"></a>K03: Tests of the tools of each CI agent role in harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/orchestrator/test_config.py`
- `tests/model/core/config/harness/config/test_config.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the two files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the new cases fail only because the field, the section and the exception do not exist yet.

**Brief:**

guard-role needs the list of tools of each agent role ([REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)). It is read from the orchestrator section of harness.yaml, under the key ci-roles. Update the two existing test files, keeping every case that still holds.

In the orchestrator tests: ci-roles absent or null gives None; a valid mapping is kept in order; an entry may be a tool name (Read) or a tool name with a command prefix, such as Bash(git status); each bad value raises SEOrchestratorConfigInvalidCiRoles (a list, a blank role, a role that is not kebab-case, an empty list of tools, a blank or non-string tool, an unclosed bracket); a round trip through the alias.

In the harness tests: the orchestrator section is optional and absent by default; a null section stays None; a mapping becomes an OrchestratorConfig; an error of the section goes through unchanged; a dump without the section and with exclude_none holds no orchestrator key; test_the_fields_follow_the_order_of_the_file lists orchestrator last.

Rules: AGENT.md (Tests), specific exceptions asserted. The tests are written before the code (TKT-4).

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.orchestrator.config, class OrchestratorConfig(HarnessSection), existing fields unchanged, plus:
- ci_roles: Optional[Dict[str, List[str]]] = None, key ci-roles in the file. None stays None. Otherwise a non-empty mapping of a role to its list of tools. A role is kebab-case (lower-case letters, digits and single hyphens). A list holds at least one entry. An entry, stripped, is either a tool name as the AI coding tool sends it (Read), or Tool(command prefix), such as Bash(git status), with a non-blank prefix and a closing bracket. Anything else raises SEOrchestratorConfigInvalidCiRoles.
Module hscaffold.model.core.config.orchestrator.exception also re-exports SEOrchestratorConfigInvalidCiRoles, with the base and the (cause: str, action: str) arguments of the section's other exceptions.

Module hscaffold.model.core.config.harness.config.config, class HarnessConfig(HarnessSection), existing fields unchanged, plus as its last field:
- orchestrator: Optional[OrchestratorConfig] = None, with a validator validate_orchestrator that leaves None as None and leaves the section to OrchestratorConfig, as validate_rules does for the rules.

### <a id="k04"></a>K04: Tests of the hook base, the guard base and the shell command reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/guard/test_guard.py`
- `tests/module/rule/hook/guard/stand_in_guard.py`
- `tests/module/rule/hook/guard/shell/test_shell.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the three files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the tests fail only because the modules do not exist yet.

**Brief:**

Write the tests of what the three guards share ([REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)).

Guard base, through a small StandInGuard in its own file: a guard is a Hook that fails closed with a time limit under the 10 s of the settings; FormatEditedHook and CheckTouchedHook fail open and keep the rules module; a refusal has the REFUSE verdict and its messages hold what was refused, the rule and the allowed way; an allowance carries its messages; the project root is the nearest folder upwards holding harness.yaml, else the given folder.

Shell reader (parametrised): one command; commands joined by ; && || | & and new lines; a continued line; a comment; quotes; a here-document whose body is not read as commands; leading environment settings kept as words; bash -c, bash -lc and sh -c opened so that their commands are read; env and command prefixes dropped; a command substitution and a sub-shell read too; an unbalanced quote gives None; an empty text gives an empty list; a Windows path in quotes is kept.

For behaviour to compare with, the bootstrap harness has .claude/scripts/bootstrap_harness/hooks/shell/bash_command_reader.py. Rules: AGENT.md (Tests); a coroutine runs through asyncio.run; no unittest.mock. The tests are written before the code (TKT-4).

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.hook, class Hook(ABC), existing members unchanged (NAME: ClassVar[HookName], __init__(self, logger: Optional[Logger] = None), async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision), plus:
- MODULE: ClassVar[str] = "rules" (the key of ModulesConfig that switches the hook: rules, tickets or board)
- FAILS_CLOSED: ClassVar[bool] = False (whether an unreadable event or a timeout refuses)
- TIME_LIMIT_S: ClassVar[Optional[float]] = None

Module hscaffold.module.rule.hook.guard.guard, class GuardHook(Hook), abstract (decide stays abstract):
- CONFIG_FILE: ClassVar[str] = "harness.yaml"; FAILS_CLOSED = True; TIME_LIMIT_S = 9.0
- __init__(self, logger: Optional[Logger] = None) -> None
- _refusal(self, what: str, rule: str, allowed: str) -> HookDecision: verdict REFUSE, messages [what, f"Rule: {rule}", f"Allowed: {allowed}"], logged at INFO without the command or a path's content
- _allowed(self, messages: Optional[List[str]] = None) -> HookDecision: verdict ALLOW with the messages
- _project_root(self, cwd: str) -> Path: the nearest folder from cwd upwards that holds harness.yaml, else Path(cwd)

Module hscaffold.module.rule.hook.guard.shell.shell, class ShellCommandReader:
- __init__(self, logger: Optional[Logger] = None) -> None
- commands(self, text: str) -> Optional[List[List[str]]]: each simple command as its list of words, in order; None when the text cannot be read (an unbalanced quote, an unclosed here-document or substitution). Leading NAME=value settings stay as the first words of their command. The text given to bash, sh or zsh with -c (or -lc) is read in turn, in place of the wrapper. The wrappers env, command, exec, nohup, time and sudo are dropped, the settings given to env kept. Commands inside $( ), backquotes and ( ) are read too. The text of a command is never logged.

### <a id="k05"></a>K05: Tests of guard-git

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/guard/git/test_git.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the file, python -m py_compile accepts it, uv run pytest tests/convention -n 2 passes, and the tests fail only because the module does not exist yet.

**Brief:**

Write the tests of guard-git: it refuses the Git commands that change a long-lived branch or skip its checks, and the Git writes reserved to a person ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)). This is acceptance criterion 1.

Parametrise every refused form and every allowed form of the interface, including a refused command hidden behind cd, &&, git -C, git -c, bash -c, an environment setting and a full path to git. Check that each refusal names its rule (BR-F6-01 or REQ-T08-04) and an allowed way. Check the branch names taken from a harness.yaml written in tmp_path (main-branch, development-branch), the defaults without one, and that a feature branch may be deleted or created. An unreadable command is refused, and an event without a command is allowed.

Rules: AGENT.md (Tests); asyncio.run for decide; no unittest.mock; no real push or repository is needed. The tests are written before the code (TKT-4).

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.git.git, class GuardGitHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, "Rule: &lt;rule>", "Allowed: &lt;allowed way>"]):
- NAME: ClassVar[HookName] = HookName.GUARD_GIT; MODULE: ClassVar[str] = "board"
- BYPASS_SETTING: ClassVar[str] = "HSCAFFOLD_GITFLOW_BYPASS"
- __init__(self, logger: Optional[Logger] = None) -> None
- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.command and event.cwd only

The event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_GIT, tool="claude-code", cwd=&lt;folder>, command=&lt;text>).

Refused, naming REQ-T08-04: git commit, merge, rebase, reset, push, and stash but for stash list and stash show; gh pr merge, glab mr merge, gh release create.
Refused, naming BR-F6-01: --no-verify on any git command, git commit -n, git -c core.hooksPath=&lt;value> and git config core.hooksPath, a command that sets HSCAFFOLD_GITFLOW_BYPASS (as a prefix, through env or export); and a change of a long-lived branch: git branch -d, -D, -f, -m or -M naming it, git checkout -B, git switch -C or --force-create naming it, git update-ref on its refs/heads reference, git push naming it. When both rules apply, BR-F6-01 is named.
The long-lived branches are git.main_branch and git.development_branch of the harness.yaml of the project root, main and develop when it is absent or unusable.
Refused as unreadable: a command the shell reader cannot read.
Allowed, with no message: an event whose command is None; every other git command (status, diff, log, show, fetch, add, merge-base, stash list, stash show, branch, checkout or switch to a branch, worktree list); a command that is not git, gh or glab; a refused word inside a quoted argument of another command, such as an echo.
The options git takes before its verb (-C, -c, --git-dir, --work-tree, --no-pager) are seen through, and git is known by its base name, with or without .exe.

### <a id="k06"></a>K06: Tests of guard-ownership

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/guard/ownership/test_ownership.py`
- `tests/module/rule/hook/guard/ownership/helpers.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the two files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the tests fail only because the module does not exist yet.

**Brief:**

Write the tests of guard-ownership: it refuses a write to a file another task of the same wave owns ([BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)). This is acceptance criteria 2 and 3.

In helpers.py, build in tmp_path a main checkout, its worker worktree folder and the PLAN.md of a ticket with two waves, in the form hscaffold.module.ticket.plan.document.document.TicketPlanFile reads (see its own tests in tests/module/ticket/plan/document/).

Cover: a file of another task of the wave is refused, the message naming the file, the owner, BR-F5-03 and the allowed way; a file of the task itself is allowed; a file under a folder another task owns is refused; a file of a task of another wave and a file no task owns are allowed; a working folder below the worktree's root; a path that leaves the working folder but stays in the worktree; a path into the main checkout, judged the same way; a path outside both, allowed; several paths, one of them refused. Outside a worker worktree, and with no plan, the hook allows and says so. A plan that cannot be read is refused.

Rules: AGENT.md (Tests); asyncio.run for decide; no unittest.mock; paths that work on Windows. The tests are written before the code (TKT-4).

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.ownership.ownership, class GuardOwnershipHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, "Rule: &lt;rule>", "Allowed: &lt;allowed way>"]):
- NAME: ClassVar[HookName] = HookName.GUARD_OWNERSHIP; MODULE: ClassVar[str] = "tickets"
- __init__(self, logger: Optional[Logger] = None) -> None
- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.cwd and event.paths only

The event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_OWNERSHIP, tool="claude-code", cwd=&lt;folder>, paths=&lt;POSIX paths relative to cwd, which may start with a parent folder, or absolute ones>).

The worker worktree of a task is &lt;parent>/.&lt;checkout>-hscaffold/&lt;ticket>-&lt;task> (WorktreeFolder.SUFFIX of hscaffold.engine.orchestrator.worktree.worktree), such as T1.01-K02: the ticket and the task are the two sides of the last hyphen. The main checkout is &lt;parent>/&lt;checkout>, and the plan is the PLAN.md of the folder docs/tickets/&lt;ticket> of that checkout, read with TicketPlanFile(folder).exists() and .waves() -> List[List[PlanTask]] (PlanTask.id, PlanTask.files) of hscaffold.module.ticket.plan.document.document.
- Each path is resolved against cwd, then made relative to the worktree or to the main checkout. A path in neither is allowed.
- A path is owned by a task when an entry of its files is the path or a folder above it.
- A path owned by another task of the task's wave, and not by the task itself, is refused: the first message names the path and the owner's id, the rule names BR-F5-03, and the allowed way says to report the file as blocked to its owner.
- Allowed with one message that says why: cwd in no worker worktree, no PLAN.md ("the wave plan does not exist yet"), a task that is not in the plan.
- Refused: a plan that raises SETicketPlanUnreadable (hscaffold.module.ticket.exception) or SEGraphError (hscaffold.engine.orchestrator.run.graph.exception), naming BR-F5-03.

### <a id="k07"></a>K07: Tests of guard-role

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/guard/role/test_role.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the file, python -m py_compile accepts it, uv run pytest tests/convention -n 2 passes, and the tests fail only because the module does not exist yet.

**Brief:**

Write the tests of guard-role: in CI only, it refuses a tool or a command outside the agent role's list ([REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md), [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)). This is acceptance criterion 6.

Write a harness.yaml in tmp_path with an orchestrator section holding ci-roles, and give the environment as a plain mapping to the constructor, never through the real one.

Cover: local mode allows everything, silently; a listed tool is allowed; an unlisted tool is refused, the message naming the role and the tool; a listed command prefix is allowed only when every simple command of the line starts with it; a command outside the prefixes is refused; each of the denied commands is refused for every role, even one with the whole shell tool; no role, an unknown role, no ci-roles and an unreadable harness.yaml are refused, each saying why; an unreadable command is refused.

Rules: AGENT.md (Tests); asyncio.run for decide; no unittest.mock. The tests are written before the code (TKT-4).

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.role.role, class GuardRoleHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, "Rule: &lt;rule>", "Allowed: &lt;allowed way>"]):
- NAME: ClassVar[HookName] = HookName.GUARD_ROLE; MODULE: ClassVar[str] = "tickets"
- ROLE_SETTING: ClassVar[str] = "HSCAFFOLD_AGENT_ROLE"
- DENIED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]]: gh pr merge, gh pr ready, gh project item-edit, gh label delete, gh workflow run, gh release create, kubectl apply, kubectl delete, helm upgrade, helm uninstall, terraform apply, terraform destroy, each as its words
- __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None, os.environ when None
- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.mode, event.tool_name, event.command and event.cwd

The event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_ROLE, tool="claude-code", cwd=&lt;folder>, mode=HookMode.CI, tool_name="Bash", command=&lt;text or None>).

- mode LOCAL: allowed, with no message.
- The role is the value of ROLE_SETTING. Its tools are orchestrator.ci_roles[role] of the harness.yaml of the project root, in which orchestrator is Optional[OrchestratorConfig] and ci_roles is Optional[Dict[str, List[str]]].
- An entry is a tool name (Read), which allows every use of that tool, or Tool(prefix), such as Bash(git status), which allows the tool only when every simple command of the event starts with the words of one of that tool's prefixes.
- Every refusal names REQ-T13-05 as its rule, the role, and the tool. A denied command names REQ-T08-04 and is refused whatever the role's list.
- Refused too: no role set, a role that is not in ci-roles, no ci-roles, a harness.yaml that is absent or unusable, no tool_name, a command the shell reader cannot read. The command's text is never in a message or a log, only its first words that match a denied command.

### <a id="k08"></a>K08: Tests of sync-branches and its background job

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/guard/branch/test_branch.py`
- `tests/module/rule/hook/guard/branch/job/test_job.py`
- `tests/module/rule/hook/guard/branch/job/factory/test_factory.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the three files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the tests fail only because the modules do not exist yet.

**Brief:**

Write the tests of sync-branches: when a session starts it prunes and rebases the local branches in the background and returns at once ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)). This is acceptance criteria 3 and 4. The command that gives each branch its verdict belongs to P6, so the hook takes it as a constructor argument and has none by default.

Cover: without a command the hook allows and says the branch verdicts do not exist yet, and starts nothing; with a command (sys.executable and a small script written in tmp_path that sleeps, then writes a marker file) decide returns well before the script ends, the process outlives the event loop, and the marker appears in the working folder later; the child's output reaches neither stdout nor stderr; a command that cannot be started gives an allowance with a warning message, never an error. Test the job's lifecycle (close is safe after a failed or partial initialize) and that the factory builds a new job each time.

Rules: AGENT.md (Tests, Lifecycle); asyncio.run; no unittest.mock; wait with a bounded loop, not a fixed sleep; Windows, macOS and Linux. The tests are written before the code (TKT-4).

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.branch.branch, class SyncBranchesHook(Hook), where Hook is of hscaffold.module.rule.hook.hook (MODULE, FAILS_CLOSED False, TIME_LIMIT_S):
- NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = "board"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0
- __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision: always ALLOW. command None: one message holding "the branch verdicts do not exist yet", nothing started. Else a BranchSyncJob built by BranchSyncJobFactory is executed and the hook returns with no message; when job.started is False, one message says the branches could not be synchronised.

Module hscaffold.module.rule.hook.guard.branch.job.job, class BranchSyncJob(AsyncRunnable), where AsyncRunnable is of hscaffold.core.runnable.asynchronous:
- __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None; attribute started: bool = False
- async initialize(self) -> None: checks nothing and starts nothing
- async run(self) -> None: starts the command in cwd with subprocess.Popen, detached (start_new_session on POSIX, DETACHED_PROCESS and CREATE_NEW_PROCESS_GROUP on Windows), the three standard streams on DEVNULL, sets started to True and does not wait. An OSError is logged as a WARNING with its type name and leaves started False.
- async close(self) -> None: never stops the child

Module hscaffold.module.rule.hook.guard.branch.job.factory.factory, class BranchSyncJobFactory(RunnableFactory[BranchSyncJob]), where RunnableFactory is of hscaffold.core.runnable.factory.factory:
- __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None
- create(self) -> BranchSyncJob

### <a id="k09"></a>K09: Tests of the hook mapping base of the adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/hook/stand_in_mapping.py`
- `tests/extension/adapter/ai/hook/test_mapping.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the two files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the tests fail only because the module does not exist yet.

**Brief:**

Write the tests of the base class that translates between an AI coding tool and the hooks ([I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). Use a StandInHookMapping in its own file, with some hooks wired and the others lacking; the four real mappings are tested elsewhere.

Cover: hook_events covers every hook name; a hook neither wired nor lacking is an error of the class, shown by a KeyError-free test of the stand-in only; hook_lacks lists the lacks and the status line's; read_event for each kind; the paths (relative to cwd, POSIX, one outside cwd dropped after a write and kept before a write); a command given as a list of words; each unreadable text, object and missing key raising SEAdapterHookEventUnreadable; SHELL_EVENTS_ONLY False giving a command of None; no value of the event in the logs (caplog); write_decision for the three verdicts; hook_mapping() of the existing StubAiToolAdapter is None.

Rules: AGENT.md (Tests); no unittest.mock. The tests are written before the code (TKT-4).

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.hook (the file src/hscaffold/extension/adapter/ai/hook.py), which imports hscaffold.core and hscaffold.model only, class HookMapping(ABC):
- CONTRACT_VERSION: ClassVar[str] = "1"; REFUSAL_CODE: ClassVar[int] = 2
- TOOL_ID: ClassVar[str], set by each mapping
- WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]], the tool's event and matcher of each hook
- LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] = {}, the replacement and message of each hook the tool has no event for
- STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = None, the replacement and message when the tool has no status line
- SHELL_EVENTS_ONLY: ClassVar[bool] = True, False when the event of guard-git also comes for tools that are no shell
- __init__(self, logger: Optional[Logger] = None) -> None
- _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]: the object under tool_input, {} when absent
- _cwd(self, data: Dict[str, JsonValue]) -> Optional[str]: the string under cwd
- hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]]: one entry per HookName, in the order of the enum
- hook_lacks(self) -> List[Lack]: the lacks of hook_events, then the status line's, each with capability AdapterCapability.HOOKS
- read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent
- write_decision(self, decision: HookDecision) -> HookAnswer: exit_code 0 for ALLOW and REFUSAL_CODE for REFUSE and REPORT, stderr the messages each ended by a new line, stdout empty

read_event sets tool to TOOL_ID, agent_id from agent_id, tool_name from tool_name, command from command of _input (a list of strings joined with shlex.join), paths from file_path or notebook_path of _input, relative to cwd in POSIX form. A path outside cwd is dropped for format-edited, and kept for guard-ownership with its parent folders, or absolute when it is on another drive. It raises SEAdapterHookEventUnreadable (hscaffold.model.extension.adapter.ai.exception) after an ERROR log that names no value, when the text is not JSON or not an object, when there is no cwd, when guard-git has no command and SHELL_EVENTS_ONLY is True, when guard-ownership has no path, and when guard-role has no tool_name.

Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter, plus: hook_mapping(self) -> Optional[HookMapping], returning None by default.

Imported models: HookWiring(event, matcher) of hscaffold.model.extension.adapter.ai.hook.wiring.wiring, HookAnswer(exit_code, stdout, stderr) of hscaffold.model.extension.adapter.ai.hook.answer.answer, Lack(capability, replacement, message) of hscaffold.model.extension.adapter.ai.lack.lack, HookEvent, HookDecision(verdict, messages) and the enums of hscaffold.model.module.rule.hook.

### <a id="k10"></a>K10: Contract tests of the hooks for every adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `tests/contract/hook/contract.py`
- `tests/contract/hook/conftest.py`
- `tests/contract/hook/recording/claude-code.json`
- `tests/contract/hook/recording/codex.json`
- `tests/contract/hook/recording/gemini.json`
- `tests/contract/hook/recording/cursor.json`
- `tests/contract/hook/test_event.py`
- `tests/contract/hook/test_answer.py`
- `tests/contract/hook/test_wiring.py`
- `tests/contract/hook/flow/test_broken.py`
- `tests/contract/hook/flow/test_secret.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the Python files, python -m py_compile accepts them, each recording is valid JSON, uv run pytest tests/convention -n 2 passes, and the tests fail only because the modules do not exist yet.

**Brief:**

Write the five contract tests of [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), which every adapter with a hook mapping passes on Windows, macOS and Linux ([platforms](docs/specs/05-non-functional/platforms.md), [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md)). This is acceptance criteria 5 and 8.

Discover the adapters through hscaffold.extension.registry.registry.Registry and RegistryKind.AI_TOOL, keep those whose hook_mapping() is not None, parametrise with the adapter's id as the test id (so that -k gemini runs one tool), and check that claude-code, codex, gemini and cursor are all among them. Put the shared checks in contract.py, as tests/contract/ai/contract.py does.

1. test_event.py: each recorded event is read into the same HookEvent whatever the tool, but for the tool's id. A recording maps each wired hook name to the event in the tool's own shape, with a placeholder the test replaces by the real working folder. Record only the shapes the interface below states.
2. test_answer.py: a refusal gives the blocking answer with the rule and the allowed way in the message; an allowance exits 0.
3. flow/test_broken.py: through HookFlow, a broken event (not JSON, not an object, no cwd) is refused by each guard, which says the event could not be read, and allowed with a warning by the other hooks.
4. test_wiring.py: every hook of the catalogue is wired or lacking with a replacement; each wired hook is in the tool's shipped template under src/hscaffold/conf/templates/adapter/ai/ at the event and matcher it names, with its command; no template calls a hook the mapping lacks; no template calls a name outside the catalogue.
5. flow/test_secret.py: a credential planted in the environment and in the event is in no output and no log.

Rules: AGENT.md (Tests), at most five Python files per folder but conftest.py, kebab-case recordings, no unittest.mock. The tests are written before the code (TKT-4).

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.hook, class HookMapping(ABC):
- CONTRACT_VERSION: ClassVar[str] = "1"; REFUSAL_CODE: ClassVar[int] = 2; TOOL_ID: ClassVar[str]
- WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]] (event, matcher); LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] (replacement, message); STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = None; SHELL_EVENTS_ONLY: ClassVar[bool] = True
- __init__(self, logger: Optional[Logger] = None) -> None
- _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]; _cwd(self, data: Dict[str, JsonValue]) -> Optional[str]
- hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]]; hook_lacks(self) -> List[Lack]
- read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable
- write_decision(self, decision: HookDecision) -> HookAnswer: exit_code 0 for ALLOW, 2 for REFUSE and REPORT; stderr the messages, each ended by a new line; stdout empty
AiToolAdapter.hook_mapping(self) -> Optional[HookMapping], None by default.

The four mappings, each returned by hook_mapping() of its adapter. The base event is a JSON object with cwd, tool_name, tool_input (command, file_path or notebook_path) and an optional agent_id.
- hscaffold.extension.adapter.ai.claude.hook.mapping.ClaudeCodeHookMapping, TOOL_ID claude-code: guard-git (PreToolUse, Bash); guard-ownership (PreToolUse, Edit|Write|MultiEdit|NotebookEdit); format-edited (PostToolUse, Write|Edit); check-touched (SubagentStop, None); sync-branches (SessionStart, None); guard-role (PreToolUse, *), in the CI settings only. No lack.
- hscaffold.extension.adapter.ai.codex.hook.mapping.CodexHookMapping, TOOL_ID codex, SHELL_EVENTS_ONLY False: guard-git (PreToolUse, None); format-edited (PostToolUse, None). The other four hooks and the status line are lacks.
- hscaffold.extension.adapter.ai.gemini.hook.mapping.GeminiHookMapping, TOOL_ID gemini: guard-git (BeforeTool, run_shell_command); guard-ownership (BeforeTool, write_file|replace); format-edited (AfterTool, write_file|replace). The other three hooks and the status line are lacks.
- hscaffold.extension.adapter.ai.cursor.hook.mapping.CursorHookMapping, TOOL_ID cursor: guard-git (beforeShellExecution, None); format-edited (afterFileEdit, None); check-touched (stop, None). The other three hooks and the status line are lacks. Its event holds command, file_path and cwd at the top level; without cwd, the first of workspace_roots is the working folder.
The commands of the templates are hscaffold hook &lt;name>, followed by --tool codex, --tool gemini or --tool cursor for those three tools and by --mode ci for guard-role.

Module hscaffold.module.rule.hook.flow, class HookFlow: __init__(self, hooks: Optional[List[Hook]] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, tools: Optional[HookToolLookup] = None, logger: Optional[Logger] = None); answer(self, name: Optional[str], show_list: bool, tool: str, mode: HookMode) -> ExitCode. Given an unreadable event, a guard writes a message holding "could not be read" on err and returns ExitCode.USAGE (2); another hook logs a WARNING and returns ExitCode.SUCCESS.

### <a id="k11"></a>K11: Tests of the hooks in each tool's shipped templates

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/claude/claude/settings/test_settings.py`
- `tests/extension/adapter/ai/claude/claude/settings/test_surfaces.py`
- `tests/extension/adapter/ai/codex/test_files.py`
- `tests/extension/adapter/ai/gemini/templates/test_catalog.py`
- `tests/extension/adapter/ai/cursor/templates/test_rendering.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the five files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and only the changed expectations fail, because the templates are not changed yet.

**Brief:**

Update the five existing test files for the hooks each adapter now wires ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md), [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)). Read each file first, change only the expectations about hooks, and keep every other case.

- test_settings.py: the local commands keep their exact text; each guard and sync-branches has a timeout of 10 and check-touched one of 300; guard-ownership has the matcher of four tools; the CI entry is the exact object of the interface; settings_problems accepts a known hook followed by options and still reports an unknown one.
- test_surfaces.py: near line 58, the entry of guard-git is compared with its whole object, which now holds a timeout.
- test_files.py of Codex, near line 181: guard-git and format-edited, each with its tool option, and the bare name guard gone.
- test_catalog.py of Gemini, near line 112: the three commands with their matchers.
- test_rendering.py of Cursor, near line 27: the exact HOOKS dictionary, for both hooks files.

Rules: AGENT.md (Tests). The tests are written before the templates change (TKT-4).

Interface (the tests and the code meet on it): The content of the shipped templates, under src/hscaffold/conf/templates/adapter/ai/:
- claude/settings.json: PreToolUse matcher Bash with {"type": "command", "command": "hscaffold hook guard-git", "timeout": 10}; PreToolUse matcher Edit|Write|MultiEdit|NotebookEdit with {"type": "command", "command": "hscaffold hook guard-ownership", "timeout": 10}; PostToolUse matcher Write|Edit with hscaffold hook format-edited, unchanged; SubagentStop with hscaffold hook check-touched and timeout 300; SessionStart with hscaffold hook sync-branches and timeout 10; the statusLine unchanged, command hscaffold status-line
- claude/ci/settings.json: the only PreToolUse entry is {"matcher": "*", "hooks": [{"type": "command", "command": "hscaffold hook guard-role --mode ci", "timeout": 10}]}; the deny list unchanged
- codex/hooks.json: {"hooks": {"PreToolUse": [{"command": "hscaffold hook guard-git --tool codex"}], "PostToolUse": [{"command": "hscaffold hook format-edited --tool codex"}]}}
- gemini/settings.json: BeforeTool matcher run_shell_command with hscaffold hook guard-git --tool gemini; BeforeTool matcher write_file|replace with hscaffold hook guard-ownership --tool gemini; AfterTool matcher write_file|replace with hscaffold hook format-edited --tool gemini
- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution [{"command": "hscaffold hook guard-git --tool cursor", "failClosed": true}], afterFileEdit [{"command": "hscaffold hook format-edited --tool cursor"}], stop [{"command": "hscaffold hook check-touched --tool cursor"}]

hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.settings_problems(self, settings: Dict[str, JsonValue]) -> List[str] compares only the first word after the prefix "hscaffold hook " with the known hooks; the text of a problem stays "hook command not in the catalogue: &lt;command>".

### <a id="k12"></a>K12: Tests of the hook flow, the tool lookup, the errors and the command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/test_flow.py`
- `tests/module/rule/hook/test_event.py`
- `tests/module/rule/hook/stand_in_hook.py`
- `tests/module/rule/hook/tool/test_tool.py`
- `tests/module/rule/hook/exception/test_hook_errors.py`
- `tests/command/rule/test_hook.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the six files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the changed cases fail only because the code is not written yet.

**Brief:**

Update the tests of hscaffold hook for the whole catalogue and for one mapping per tool ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [BR-F7-03](docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)). Read the existing files first and keep every case that still holds. Acceptance criteria 1, 5 and 6 are seen here from the command.

Cover: the six names; an unreadable event with a hook that fails closed (code 2, the message says the event could not be read) and with one that fails open (code 0, a WARNING); the same two cases for a hook that runs past its time limit, with a short limit on the stand-in; each hook switched off by its own module (rules, tickets, board), also on an unreadable event; an unusable harness.yaml giving the defaults; the answer written as the tool's mapping gives it; the list with no harness.yaml, then with one naming claude-code, codex and antigravity; the lookup of each id, of the older name claude and of an unknown tool; the new timeout error. From the command: guard-git refusing a push with exit code 2 and the rule in the output, guard-role refusing with --mode ci, --mode refusing another value, and the default tool.

Extend StandInHook with keyword arguments fails_closed, time_limit_s, delay_s and module, kept compatible with its present use. Run the command in tmp_path with monkeypatch.chdir.

Rules: AGENT.md (Tests); no unittest.mock. The tests are written before the code (TKT-4).

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.flow, class HookFlow:
- CONFIG_FILE: ClassVar[str] = "harness.yaml"
- __init__(self, hooks: Optional[List[Hook]] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, tools: Optional[HookToolLookup] = None, logger: Optional[Logger] = None) -> None; the default hooks are FormatEditedHook, CheckTouchedHook, GuardGitHook, GuardOwnershipHook, GuardRoleHook and SyncBranchesHook
- names(self) -> List[str], sorted
- read_event(self, name: HookName, raw: str, tool: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: the mapping's read_event, its SEAdapterHookEventUnreadable turned into SEHookEventUnreadableError(cause, action) with the cause kept
- answer(self, name: Optional[str], show_list: bool, tool: str, mode: HookMode) -> ExitCode

answer: an unknown or missing name raises SEHookUnknownError naming the known hooks. The module of the hook (Hook.MODULE: rules, tickets or board) is looked up in modules of the harness.yaml of the event's cwd, or of the current folder when the event is unreadable; a module that is off gives SUCCESS and runs nothing; an unusable file gives the defaults. decide runs under Hook.TIME_LIMIT_S when it is set; past it, SEHookTimeoutError is handled like an unreadable event. For these two errors, a hook with FAILS_CLOSED True refuses with REFUSE and a message holding "could not be read" or "ran past its limit", naming the hook and REQ-T13-02; another hook logs a WARNING and returns SUCCESS. The decision goes through the mapping's write_decision: its stderr is written to err, its stdout to out, and its exit code is returned.

The list writes one line per hook, sorted: "&lt;name>  &lt;module>", followed, when the current folder has a readable harness.yaml, for each tool of ai-tools in order, by "  &lt;tool id>: &lt;event>", or "  &lt;tool id>: not available, &lt;replacement>" for a lack, or "  &lt;tool id>: not available" for a tool with no mapping. Then one line "status-line  &lt;tool id>: not available, &lt;replacement>" for each tool with a STATUS_LINE_LACK.

Module hscaffold.module.rule.hook.tool.tool, class HookToolLookup:
- DEFAULT_TOOL: ClassVar[str] = "claude-code"; ALIASES: ClassVar[Dict[str, str]] = {"claude": "claude-code"}
- __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None
- find(self, tool_id: str) -> Optional[HookMapping]: the mapping of the tool, None for an unknown tool or one with no mapping
- mapping(self, tool_id: str) -> HookMapping: find, else Claude Code's with a WARNING

Module hscaffold.module.rule.hook.exception also re-exports SEHookTimeoutError(SEHookError), taking (cause: str, action: str), EXIT_CODE ExitCode.USAGE.

Module hscaffold.command.rule.hook, class HookCommand(LifecycleCommand): hook(self, ctx: typer.Context, name: Optional[HookName] = None, show_list: bool = False, tool: str = "claude-code", mode: HookMode = HookMode.LOCAL) -> None, with the options --list, --tool and --mode (local or ci, another value refused by Typer with exit code 2).

### <a id="k13"></a>K13: Tests of the status line

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K28](#k28) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/status/test_line.py`
- `tests/module/rule/status/board/test_board.py`
- `tests/command/rule/test_status.py`

**Done when:** uv run ruff check and uv run ruff format --check pass on the three files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the tests fail only because the modules do not exist yet.

**Brief:**

Write the tests of hscaffold status-line, which shows the branch, the tickets running and the board's counts from the local state, never from the network ([REQ-T13-06](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md)). This is acceptance criterion 7. The board's counts come from the cache of the clone that [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) describes.

Cover: the branch of a real repository made in tmp_path with git, a detached head, a folder outside Git; two tickets running and one finished, with journals written through hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder; a damaged journal skipped; the counts of a cache with epics, phases and tickets; no cache, a damaged cache, an empty board; the state read from a linked worktree; exactly one line on the output; plain output holding ASCII only, and rich output holding the same words; the exit code always 0. For the network being cut, monkeypatch socket.socket so that any connection fails the test.

For the command: it is a LifecycleCommand named status-line, registered in hscaffold with its help, it exits 0 in a folder outside Git, and it reads nothing from the standard input.

Rules: AGENT.md (Tests); no unittest.mock. The tests are written before the code (TKT-4).

Interface (the tests and the code meet on it): Module hscaffold.module.rule.status.line, class StatusLine:
- __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None, where TerminalConsole(probe=ModeProbe(environment, stdout, stdin, plain)) is of hscaffold.core.terminal.output.console.console
- draw(self, cwd: Path) -> ExitCode: writes one line with console.write and always returns ExitCode.SUCCESS
- the line has three segments joined by two spaces. Branch: "branch &lt;name>", "branch detached" for a detached head, "branch none" outside Git. Tickets: "running &lt;id>, &lt;id>" sorted, or "running none". Board: "board &lt;state> &lt;count>, &lt;state> &lt;count>" for the states that are not zero, "board empty" when all are zero, "board unknown" when there is no readable cache. When console.probe.is_plain() is False, one icon comes before each segment; plain output is ASCII only.
- a ticket is running when its journal, at &lt;git common folder>/hscaffold/&lt;ticket>/state.json and read with JournalRecorder(git_dir, ticket).journal() -> Optional[RunJournal], has a task whose state is JournalTaskState.RUNNING or HANDED_OFF. A journal that raises SEJournalUnreadable is skipped with a WARNING.
- the branch and the common folder come from GitProcess of hscaffold.core.git.process.process (symbolic-ref and rev-parse --git-common-dir), never from the network. A failure of Git gives "branch none".

Module hscaffold.module.rule.status.board.board, class BoardCountFile:
- RELATIVE_PATH: ClassVar[str] = "hscaffold/board-items.json"
- __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None
- counts(self) -> Optional[Dict[str, int]]: the number of tickets in each state, with the keys backlog, ready, planned, running, in-review, done in this order, zeros included. The file is a JSON object whose items is a list of objects with kind and column; only kind ticket counts, and a column outside the six states is left out. None when the file does not exist, and None with a WARNING when it cannot be read.

Module hscaffold.command.rule.status, class StatusLineCommand(LifecycleCommand): NAME: ClassVar[str] = "status-line"; HELP: ClassVar[str]; __init__(self, logger: Optional[Logger] = None) -> None; callback(self) -> Callable[..., None] returning the bound status_line; status_line(self, ctx: typer.Context) -> None, which leaves with StatusLine().draw(Path.cwd()). It is registered by HscaffoldCommand in hscaffold.command.hscaffold.

### <a id="k14"></a>K14: Hook event model and its enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K17](#k17), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/hook/enums.py`
- `src/hscaffold/model/module/rule/hook/event/event.py`
- `src/hscaffold/model/module/rule/hook/event/exception/__init__.py`
- `src/hscaffold/model/module/rule/hook/event/exception/hook_event_exceptions.py`

**Done when:** uv run pytest tests/model/module/rule/hook -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the four files pass.

**Brief:**

Extend the hook event model and its enums as [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md) (Data exchanged) and [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) define them, following the interface below. guard-confirm is not built by this ticket and gets no name. Keep every existing field and validator.

Rules: AGENT.md (Pydantic models, Data and enums, Exceptions): one before-validator per field with its own exception, no @classmethod, no logging, match/case on the enum for kind, kebab-case values, enums sorted by name with their members listed under Attributes.

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.hook.enums (each enum a @unique StrEnum, enums sorted by name):
- class HookKind: AFTER_WRITE = "after-write", AGENT_STOP = "agent-stop", BEFORE_SHELL = "before-shell", BEFORE_TOOL = "before-tool", BEFORE_WRITE = "before-write", SESSION_START = "session-start"
- class HookMode: CI = "ci", LOCAL = "local"
- class HookName: CHECK_TOUCHED = "check-touched", FORMAT_EDITED = "format-edited", GUARD_GIT = "guard-git", GUARD_OWNERSHIP = "guard-ownership", GUARD_ROLE = "guard-role", SYNC_BRANCHES = "sync-branches"
- class HookVerdict: unchanged (ALLOW, REFUSE, REPORT)

Module hscaffold.model.module.rule.hook.event.event, class HookEvent(BaseModel), frozen, kebab-case aliases, extra forbidden. Existing fields unchanged: name: HookName, tool: str, cwd: str, paths: List[str] = [], agent_id: Optional[str] = None. New fields:
- mode: HookMode = HookMode.LOCAL (None gives LOCAL; a HookMode or its value; else SEHookEventInvalidMode)
- command: Optional[str] = None (None or a non-blank string, kept unstripped; else SEHookEventInvalidCommand)
- tool_name: Optional[str] = None (None or a non-blank string, stripped; else SEHookEventInvalidToolName)
- @property kind(self) -> HookKind: guard-git BEFORE_SHELL, guard-ownership BEFORE_WRITE, format-edited AFTER_WRITE, check-touched AGENT_STOP, sync-branches SESSION_START, guard-role BEFORE_TOOL
- the second argument of SEHookEventInvalidName reads "Must be one of check-touched, format-edited, guard-git, guard-ownership, guard-role or sync-branches."

Module hscaffold.model.module.rule.hook.event.exception re-exports, besides the existing ones, SEHookEventInvalidCommand, SEHookEventInvalidMode and SEHookEventInvalidToolName, each with the base and the (cause, action) arguments of the existing exceptions of hook_event_exceptions.py.

### <a id="k15"></a>K15: Hook wiring and answer models, and the adapter error

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/adapter/ai/hook/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/hook/wiring/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/hook/wiring/wiring.py`
- `src/hscaffold/model/extension/adapter/ai/hook/wiring/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/hook/wiring/exception/hook_wiring_exceptions.py`
- `src/hscaffold/model/extension/adapter/ai/hook/answer/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/hook/answer/answer.py`
- `src/hscaffold/model/extension/adapter/ai/hook/answer/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/hook/answer/exception/hook_answer_exceptions.py`
- `src/hscaffold/model/extension/adapter/ai/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/exception/adapter_errors.py`

**Done when:** uv run pytest tests/model/extension/adapter/ai/hook tests/model/extension/adapter/ai/exception -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.

**Brief:**

Write the two models an adapter exchanges in [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md) (hook_events and write_decision), and the error of an event an adapter cannot read, following the interface below. Take src/hscaffold/model/extension/adapter/ai/lack/lack.py and its exception folder as the pattern. The new error goes in adapter_errors.py in alphabetical order and in the sorted __all__.

Rules: AGENT.md (Pydantic models, Exceptions, File shape): one before-validator per field with its own exception, a bool refused where a number is expected, no @classmethod, no logging, each new folder with its __init__.py.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.ai.hook.wiring.wiring, class HookWiring(BaseModel), frozen, extra forbidden, defaults validated:
- event: str (required, stripped, not blank; else SEHookWiringInvalidEvent)
- matcher: Optional[str] = None (None or a non-blank string, stripped; else SEHookWiringInvalidMatcher)
Module hscaffold.model.extension.adapter.ai.hook.wiring.exception re-exports SEInvalidHookWiringException (base, a SEInvalidModelException), SEHookWiringInvalidEvent and SEHookWiringInvalidMatcher, from hook_wiring_exceptions.py.

Module hscaffold.model.extension.adapter.ai.hook.answer.answer, class HookAnswer(BaseModel), frozen, extra forbidden, defaults validated, ClassVars EXIT_CODE_MIN = 0 and EXIT_CODE_MAX = 255:
- exit_code: int = 0 (None gives 0; a bool, another type or a value out of bounds raises SEHookAnswerInvalidExitCode)
- stdout: str = "" (None gives ""; another type raises SEHookAnswerInvalidStdout)
- stderr: str = "" (None gives ""; another type raises SEHookAnswerInvalidStderr)
Module hscaffold.model.extension.adapter.ai.hook.answer.exception re-exports SEInvalidHookAnswerException (base, a SEInvalidModelException), SEHookAnswerInvalidExitCode, SEHookAnswerInvalidStderr and SEHookAnswerInvalidStdout, from hook_answer_exceptions.py.
Every exception takes (cause: str, action: str), as the other model exceptions of hscaffold.model do.

Module hscaffold.model.extension.adapter.ai.exception also re-exports class SEAdapterHookEventUnreadable(SEAdapterError), constructed as SEAdapterHookEventUnreadable(adapter_id: str, cause: str, action: str), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.

### <a id="k16"></a>K16: Tools of each CI agent role in the configuration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K20](#k20), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/orchestrator/config.py`
- `src/hscaffold/model/core/config/orchestrator/exception/__init__.py`
- `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`
- `src/hscaffold/model/core/config/harness/config/config.py`

**Done when:** uv run pytest tests/model/core/config -n 2, uv run pytest tests/core/config -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the four files pass.

**Brief:**

Add the tools of each CI agent role to the orchestrator section, and let harness.yaml hold that section, which guard-role reads ([REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)), following the interface below. HarnessConfig does not read the orchestrator section today: add it as validate_rules and the rules field do, as the last field, absent unless the file writes it. Change nothing else: the limits of the section keep their present use.

Rules: AGENT.md (Pydantic models, Exceptions): one before-validator per field with its own exception, None giving the default, no @classmethod, no logging, the Attributes of both docstrings updated.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.orchestrator.config, class OrchestratorConfig(HarnessSection), existing fields unchanged, plus:
- ci_roles: Optional[Dict[str, List[str]]] = None, key ci-roles in the file. None stays None. Otherwise a non-empty mapping of a role to its list of tools. A role is kebab-case (lower-case letters, digits and single hyphens). A list holds at least one entry. An entry, stripped, is either a tool name as the AI coding tool sends it (Read), or Tool(command prefix), such as Bash(git status), with a non-blank prefix and a closing bracket. Anything else raises SEOrchestratorConfigInvalidCiRoles.
Module hscaffold.model.core.config.orchestrator.exception also re-exports SEOrchestratorConfigInvalidCiRoles, with the base and the (cause: str, action: str) arguments of the section's other exceptions.

Module hscaffold.model.core.config.harness.config.config, class HarnessConfig(HarnessSection), existing fields unchanged, plus as its last field:
- orchestrator: Optional[OrchestratorConfig] = None, with a validator validate_orchestrator that leaves None as None and leaves the section to OrchestratorConfig, as validate_rules does for the rules.

### <a id="k28"></a>K28: Status line and its command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K13](#k13) | [K29](#k29), [K30](#k30) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/status/__init__.py`
- `src/hscaffold/module/rule/status/line.py`
- `src/hscaffold/module/rule/status/board/__init__.py`
- `src/hscaffold/module/rule/status/board/board.py`
- `src/hscaffold/command/rule/status.py`
- `src/hscaffold/command/hscaffold.py`

**Done when:** uv run pytest tests/module/rule/status tests/command/rule/test_status.py -n 2, uv run pytest tests/command/test_hscaffold.py -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.

**Brief:**

Write hscaffold status-line, following the interface below: one line with the branch, the tickets running and the board's counts, from the local state and never from the network ([REQ-T13-06](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md), [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)). The board's cache is written by P6 and may be absent: the line then says the board is unknown.

Register the command in hscaffold.py as HookCommand().register(app) is. Read the states from TicketState and BoardItemKind of hscaffold.model.extension.adapter.pm.enums. Run the Git calls with asyncio.run inside draw. The status line never fails: every failure is a WARNING and a word on the line. It does not read the standard input.

Rules: AGENT.md (Logging, Docstrings, the command rules at the top): a command class holds no logic, nothing uses print, own loggers, files opened with encoding utf-8.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.status.line, class StatusLine:
- __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None, where TerminalConsole(probe=ModeProbe(environment, stdout, stdin, plain)) is of hscaffold.core.terminal.output.console.console
- draw(self, cwd: Path) -> ExitCode: writes one line with console.write and always returns ExitCode.SUCCESS
- the line has three segments joined by two spaces. Branch: "branch &lt;name>", "branch detached" for a detached head, "branch none" outside Git. Tickets: "running &lt;id>, &lt;id>" sorted, or "running none". Board: "board &lt;state> &lt;count>, &lt;state> &lt;count>" for the states that are not zero, "board empty" when all are zero, "board unknown" when there is no readable cache. When console.probe.is_plain() is False, one icon comes before each segment; plain output is ASCII only.
- a ticket is running when its journal, at &lt;git common folder>/hscaffold/&lt;ticket>/state.json and read with JournalRecorder(git_dir, ticket).journal() -> Optional[RunJournal], has a task whose state is JournalTaskState.RUNNING or HANDED_OFF. A journal that raises SEJournalUnreadable is skipped with a WARNING.
- the branch and the common folder come from GitProcess of hscaffold.core.git.process.process (symbolic-ref and rev-parse --git-common-dir), never from the network. A failure of Git gives "branch none".

Module hscaffold.module.rule.status.board.board, class BoardCountFile:
- RELATIVE_PATH: ClassVar[str] = "hscaffold/board-items.json"
- __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None
- counts(self) -> Optional[Dict[str, int]]: the number of tickets in each state, with the keys backlog, ready, planned, running, in-review, done in this order, zeros included. The file is a JSON object whose items is a list of objects with kind and column; only kind ticket counts, and a column outside the six states is left out. None when the file does not exist, and None with a WARNING when it cannot be read.

Module hscaffold.command.rule.status, class StatusLineCommand(LifecycleCommand): NAME: ClassVar[str] = "status-line"; HELP: ClassVar[str]; __init__(self, logger: Optional[Logger] = None) -> None; callback(self) -> Callable[..., None] returning the bound status_line; status_line(self, ctx: typer.Context) -> None, which leaves with StatusLine().draw(Path.cwd()). It is registered by HscaffoldCommand in hscaffold.command.hscaffold.

### <a id="k17"></a>K17: Hook base, guard base and shell command reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K14](#k14) | [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/hook.py`
- `src/hscaffold/module/rule/hook/guard/__init__.py`
- `src/hscaffold/module/rule/hook/guard/guard.py`
- `src/hscaffold/module/rule/hook/guard/shell/__init__.py`
- `src/hscaffold/module/rule/hook/guard/shell/shell.py`

**Done when:** uv run pytest tests/module/rule/hook/guard/test_guard.py tests/module/rule/hook/guard/shell -n 2, uv run pytest tests/module/rule/hook/format tests/module/rule/hook/check -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.

**Brief:**

Write what the guards share, following the interface below: the three class attributes on Hook, the GuardHook base, and the reader of a shell command ([REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)). The format-edited and check-touched hooks keep the defaults of Hook and are not changed.

The bootstrap harness has a working reader to port from, .claude/scripts/bootstrap_harness/hooks/shell/bash_command_reader.py: logical lines, here-documents, shlex segments. Use the standard library only. A text the reader is unsure of gives None, so that a guard refuses it.

Rules: AGENT.md (Logging, Docstrings, File shape): own logger and super().__init__() without it, no value of a command in a log, each new folder with its __init__.py.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.hook, class Hook(ABC), existing members unchanged (NAME: ClassVar[HookName], __init__(self, logger: Optional[Logger] = None), async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision), plus:
- MODULE: ClassVar[str] = "rules" (the key of ModulesConfig that switches the hook: rules, tickets or board)
- FAILS_CLOSED: ClassVar[bool] = False (whether an unreadable event or a timeout refuses)
- TIME_LIMIT_S: ClassVar[Optional[float]] = None

Module hscaffold.module.rule.hook.guard.guard, class GuardHook(Hook), abstract (decide stays abstract):
- CONFIG_FILE: ClassVar[str] = "harness.yaml"; FAILS_CLOSED = True; TIME_LIMIT_S = 9.0
- __init__(self, logger: Optional[Logger] = None) -> None
- _refusal(self, what: str, rule: str, allowed: str) -> HookDecision: verdict REFUSE, messages [what, f"Rule: {rule}", f"Allowed: {allowed}"], logged at INFO without the command or a path's content
- _allowed(self, messages: Optional[List[str]] = None) -> HookDecision: verdict ALLOW with the messages
- _project_root(self, cwd: str) -> Path: the nearest folder from cwd upwards that holds harness.yaml, else Path(cwd)

Module hscaffold.module.rule.hook.guard.shell.shell, class ShellCommandReader:
- __init__(self, logger: Optional[Logger] = None) -> None
- commands(self, text: str) -> Optional[List[List[str]]]: each simple command as its list of words, in order; None when the text cannot be read (an unbalanced quote, an unclosed here-document or substitution). Leading NAME=value settings stay as the first words of their command. The text given to bash, sh or zsh with -c (or -lc) is read in turn, in place of the wrapper. The wrappers env, command, exec, nohup, time and sudo are dropped, the settings given to env kept. Commands inside $( ), backquotes and ( ) are read too. The text of a command is never logged.

### <a id="k22"></a>K22: Hook mapping base of the adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K14](#k14), [K15](#k15) | [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/hook.py`
- `src/hscaffold/extension/adapter/ai/tool.py`

**Done when:** uv run pytest tests/extension/adapter/ai/hook tests/extension/adapter/ai/test_tool.py -n 2, uv run pytest tests/contract/ai -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the two files pass.

**Brief:**

Write the base class that translates between an AI coding tool and the hooks, and give the adapter interface its hook_mapping method, following the interface below ([I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

hook_mapping goes beside rule_layout in tool.py and follows its pattern. The lacks of the hooks stay out of lacks(), because the adapter contract refuses a capability that is both declared and lacking. The reading of the edited path is today in HookFlow._edited_paths of src/hscaffold/module/rule/hook/flow.py: write the same behaviour here, without importing the module layer; the flow is changed by another task. The folder holds five Python files with hook.py, which is the limit: add no other file.

Rules: AGENT.md (Logging, Exceptions, Docstrings): log ERROR before each raise, only the keys of an event and never a value, own logger.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.hook (the file src/hscaffold/extension/adapter/ai/hook.py), which imports hscaffold.core and hscaffold.model only, class HookMapping(ABC):
- CONTRACT_VERSION: ClassVar[str] = "1"; REFUSAL_CODE: ClassVar[int] = 2
- TOOL_ID: ClassVar[str], set by each mapping
- WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]], the tool's event and matcher of each hook
- LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] = {}, the replacement and message of each hook the tool has no event for
- STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = None, the replacement and message when the tool has no status line
- SHELL_EVENTS_ONLY: ClassVar[bool] = True, False when the event of guard-git also comes for tools that are no shell
- __init__(self, logger: Optional[Logger] = None) -> None
- _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]: the object under tool_input, {} when absent
- _cwd(self, data: Dict[str, JsonValue]) -> Optional[str]: the string under cwd
- hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]]: one entry per HookName, in the order of the enum
- hook_lacks(self) -> List[Lack]: the lacks of hook_events, then the status line's, each with capability AdapterCapability.HOOKS
- read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent
- write_decision(self, decision: HookDecision) -> HookAnswer: exit_code 0 for ALLOW and REFUSAL_CODE for REFUSE and REPORT, stderr the messages each ended by a new line, stdout empty

read_event sets tool to TOOL_ID, agent_id from agent_id, tool_name from tool_name, command from command of _input (a list of strings joined with shlex.join), paths from file_path or notebook_path of _input, relative to cwd in POSIX form. A path outside cwd is dropped for format-edited, and kept for guard-ownership with its parent folders, or absolute when it is on another drive. It raises SEAdapterHookEventUnreadable (hscaffold.model.extension.adapter.ai.exception) after an ERROR log that names no value, when the text is not JSON or not an object, when there is no cwd, when guard-git has no command and SHELL_EVENTS_ONLY is True, when guard-ownership has no path, and when guard-role has no tool_name.

Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter, plus: hook_mapping(self) -> Optional[HookMapping], returning None by default.

Imported models: HookWiring(event, matcher) of hscaffold.model.extension.adapter.ai.hook.wiring.wiring, HookAnswer(exit_code, stdout, stderr) of hscaffold.model.extension.adapter.ai.hook.answer.answer, Lack(capability, replacement, message) of hscaffold.model.extension.adapter.ai.lack.lack, HookEvent, HookDecision(verdict, messages) and the enums of hscaffold.model.module.rule.hook.

### <a id="k18"></a>K18: guard-git

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K17](#k17) | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/guard/git/__init__.py`
- `src/hscaffold/module/rule/hook/guard/git/git.py`

**Done when:** uv run pytest tests/module/rule/hook/guard/git -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.

**Brief:**

Write guard-git, following the interface below: it refuses the Git commands that change a long-lived branch or skip its checks, and the Git writes reserved to a person ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)).

Read the command with ShellCommandReader of hscaffold.module.rule.hook.guard.shell.shell, whose commands(text) gives each simple command as words, or None when unreadable. Read the branches with HarnessConfigFile().load of hscaffold.core.config.file from the project root, the defaults main and develop on SEHarnessFileError or SEInvalidHarnessConfigException, with a WARNING. The bootstrap harness has the same guard to compare with, .claude/scripts/bootstrap_harness/hooks/git_guard/git_guard.py. The guard starts no process.

Rules: AGENT.md (Logging, Messages, Docstrings): never log or repeat the command's text, only the verb refused; own logger. Use the exception-and-log-messages skill for the messages.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.git.git, class GuardGitHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, "Rule: &lt;rule>", "Allowed: &lt;allowed way>"]):
- NAME: ClassVar[HookName] = HookName.GUARD_GIT; MODULE: ClassVar[str] = "board"
- BYPASS_SETTING: ClassVar[str] = "HSCAFFOLD_GITFLOW_BYPASS"
- __init__(self, logger: Optional[Logger] = None) -> None
- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.command and event.cwd only

The event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_GIT, tool="claude-code", cwd=&lt;folder>, command=&lt;text>).

Refused, naming REQ-T08-04: git commit, merge, rebase, reset, push, and stash but for stash list and stash show; gh pr merge, glab mr merge, gh release create.
Refused, naming BR-F6-01: --no-verify on any git command, git commit -n, git -c core.hooksPath=&lt;value> and git config core.hooksPath, a command that sets HSCAFFOLD_GITFLOW_BYPASS (as a prefix, through env or export); and a change of a long-lived branch: git branch -d, -D, -f, -m or -M naming it, git checkout -B, git switch -C or --force-create naming it, git update-ref on its refs/heads reference, git push naming it. When both rules apply, BR-F6-01 is named.
The long-lived branches are git.main_branch and git.development_branch of the harness.yaml of the project root, main and develop when it is absent or unusable.
Refused as unreadable: a command the shell reader cannot read.
Allowed, with no message: an event whose command is None; every other git command (status, diff, log, show, fetch, add, merge-base, stash list, stash show, branch, checkout or switch to a branch, worktree list); a command that is not git, gh or glab; a refused word inside a quoted argument of another command, such as an echo.
The options git takes before its verb (-C, -c, --git-dir, --work-tree, --no-pager) are seen through, and git is known by its base name, with or without .exe.

### <a id="k19"></a>K19: guard-ownership

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K17](#k17) | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/guard/ownership/__init__.py`
- `src/hscaffold/module/rule/hook/guard/ownership/ownership.py`

**Done when:** uv run pytest tests/module/rule/hook/guard/ownership -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.

**Brief:**

Write guard-ownership, following the interface below: it refuses a write to a file another task of the wave owns, and allows, saying so, when there is no wave plan ([BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).

Read the plan only through TicketPlanFile, and change nothing in the ticket module, which other tickets hold. Resolve the paths without following a path that does not exist yet (the file may be about to be created), and compare them in POSIX form, whatever the case rules of the disk.

Rules: AGENT.md (Logging, Messages, Docstrings): own logger, DEBUG for the task found, INFO for a refusal; no process started. Use the exception-and-log-messages skill for the messages.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.ownership.ownership, class GuardOwnershipHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, "Rule: &lt;rule>", "Allowed: &lt;allowed way>"]):
- NAME: ClassVar[HookName] = HookName.GUARD_OWNERSHIP; MODULE: ClassVar[str] = "tickets"
- __init__(self, logger: Optional[Logger] = None) -> None
- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.cwd and event.paths only

The event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_OWNERSHIP, tool="claude-code", cwd=&lt;folder>, paths=&lt;POSIX paths relative to cwd, which may start with a parent folder, or absolute ones>).

The worker worktree of a task is &lt;parent>/.&lt;checkout>-hscaffold/&lt;ticket>-&lt;task> (WorktreeFolder.SUFFIX of hscaffold.engine.orchestrator.worktree.worktree), such as T1.01-K02: the ticket and the task are the two sides of the last hyphen. The main checkout is &lt;parent>/&lt;checkout>, and the plan is the PLAN.md of the folder docs/tickets/&lt;ticket> of that checkout, read with TicketPlanFile(folder).exists() and .waves() -> List[List[PlanTask]] (PlanTask.id, PlanTask.files) of hscaffold.module.ticket.plan.document.document.
- Each path is resolved against cwd, then made relative to the worktree or to the main checkout. A path in neither is allowed.
- A path is owned by a task when an entry of its files is the path or a folder above it.
- A path owned by another task of the task's wave, and not by the task itself, is refused: the first message names the path and the owner's id, the rule names BR-F5-03, and the allowed way says to report the file as blocked to its owner.
- Allowed with one message that says why: cwd in no worker worktree, no PLAN.md ("the wave plan does not exist yet"), a task that is not in the plan.
- Refused: a plan that raises SETicketPlanUnreadable (hscaffold.module.ticket.exception) or SEGraphError (hscaffold.engine.orchestrator.run.graph.exception), naming BR-F5-03.

### <a id="k20"></a>K20: guard-role

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K16](#k16), [K17](#k17) | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/guard/role/__init__.py`
- `src/hscaffold/module/rule/hook/guard/role/role.py`

**Done when:** uv run pytest tests/module/rule/hook/guard/role -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.

**Brief:**

Write guard-role, following the interface below: in CI only, it refuses a tool or a command outside the agent role's list, and names the role and the tool ([REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md), [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

Read the command with ShellCommandReader of hscaffold.module.rule.hook.guard.shell.shell (commands(text) -> Optional[List[List[str]]]) and the roles with HarnessConfigFile().load of hscaffold.core.config.file from the project root; a SEHarnessFileError or a SEInvalidHarnessConfigException refuses. The denied commands are those of the deny list of the CI settings, which stays as it is. The bootstrap harness has the same guard to compare with, .claude/scripts/bootstrap_harness/hooks/role_guard/role_guard.py.

Rules: AGENT.md (Logging, Messages, Docstrings): own logger, the logger last in the constructor, no text of a command and no value of the environment but the role in a message or a log. Use the exception-and-log-messages skill for the messages.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.role.role, class GuardRoleHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, "Rule: &lt;rule>", "Allowed: &lt;allowed way>"]):
- NAME: ClassVar[HookName] = HookName.GUARD_ROLE; MODULE: ClassVar[str] = "tickets"
- ROLE_SETTING: ClassVar[str] = "HSCAFFOLD_AGENT_ROLE"
- DENIED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]]: gh pr merge, gh pr ready, gh project item-edit, gh label delete, gh workflow run, gh release create, kubectl apply, kubectl delete, helm upgrade, helm uninstall, terraform apply, terraform destroy, each as its words
- __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None, os.environ when None
- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.mode, event.tool_name, event.command and event.cwd

The event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_ROLE, tool="claude-code", cwd=&lt;folder>, mode=HookMode.CI, tool_name="Bash", command=&lt;text or None>).

- mode LOCAL: allowed, with no message.
- The role is the value of ROLE_SETTING. Its tools are orchestrator.ci_roles[role] of the harness.yaml of the project root, in which orchestrator is Optional[OrchestratorConfig] and ci_roles is Optional[Dict[str, List[str]]].
- An entry is a tool name (Read), which allows every use of that tool, or Tool(prefix), such as Bash(git status), which allows the tool only when every simple command of the event starts with the words of one of that tool's prefixes.
- Every refusal names REQ-T13-05 as its rule, the role, and the tool. A denied command names REQ-T08-04 and is refused whatever the role's list.
- Refused too: no role set, a role that is not in ci-roles, no ci-roles, a harness.yaml that is absent or unusable, no tool_name, a command the shell reader cannot read. The command's text is never in a message or a log, only its first words that match a denied command.

### <a id="k21"></a>K21: sync-branches and its background job

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K08](#k08), [K17](#k17) | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/guard/branch/__init__.py`
- `src/hscaffold/module/rule/hook/guard/branch/branch.py`
- `src/hscaffold/module/rule/hook/guard/branch/job/__init__.py`
- `src/hscaffold/module/rule/hook/guard/branch/job/job.py`
- `src/hscaffold/module/rule/hook/guard/branch/job/factory/__init__.py`
- `src/hscaffold/module/rule/hook/guard/branch/job/factory/factory.py`

**Done when:** uv run pytest tests/module/rule/hook/guard/branch -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.

**Brief:**

Write sync-branches and the job it starts, following the interface below: when a session starts it prunes and rebases the local branches in the background and returns at once ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).

The command that prunes and rebases is built by P6, so the hook has none by default, allows, and says the branch verdicts do not exist yet. Do not write any pruning or rebasing here.

Start the process with subprocess.Popen, not with asyncio's subprocess: closing the event loop would stop the child. The Windows flags exist only on Windows, so read them with getattr and a default of 0.

Rules: AGENT.md (Lifecycle and factories, Logging): the job is an AsyncRunnable, one per run, built only by its factory; own loggers; no argument of the command in a log but its program's name.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.branch.branch, class SyncBranchesHook(Hook), where Hook is of hscaffold.module.rule.hook.hook (MODULE, FAILS_CLOSED False, TIME_LIMIT_S):
- NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = "board"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0
- __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision: always ALLOW. command None: one message holding "the branch verdicts do not exist yet", nothing started. Else a BranchSyncJob built by BranchSyncJobFactory is executed and the hook returns with no message; when job.started is False, one message says the branches could not be synchronised.

Module hscaffold.module.rule.hook.guard.branch.job.job, class BranchSyncJob(AsyncRunnable), where AsyncRunnable is of hscaffold.core.runnable.asynchronous:
- __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None; attribute started: bool = False
- async initialize(self) -> None: checks nothing and starts nothing
- async run(self) -> None: starts the command in cwd with subprocess.Popen, detached (start_new_session on POSIX, DETACHED_PROCESS and CREATE_NEW_PROCESS_GROUP on Windows), the three standard streams on DEVNULL, sets started to True and does not wait. An OSError is logged as a WARNING with its type name and leaves started False.
- async close(self) -> None: never stops the child

Module hscaffold.module.rule.hook.guard.branch.job.factory.factory, class BranchSyncJobFactory(RunnableFactory[BranchSyncJob]), where RunnableFactory is of hscaffold.core.runnable.factory.factory:
- __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None
- create(self) -> BranchSyncJob

### <a id="k23"></a>K23: Hooks of the Claude Code adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K10](#k10), [K11](#k11), [K22](#k22) | [K27](#k27), [K31](#k31), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/claude.py`
- `src/hscaffold/extension/adapter/ai/claude/hook/__init__.py`
- `src/hscaffold/extension/adapter/ai/claude/hook/mapping.py`
- `src/hscaffold/conf/templates/adapter/ai/claude/settings.json`
- `src/hscaffold/conf/templates/adapter/ai/claude/ci/settings.json`

**Done when:** uv run pytest tests/extension/adapter/ai/claude -n 2, uv run pytest tests/contract/hook/test_event.py tests/contract/hook/test_answer.py tests/contract/hook/test_wiring.py -k claude-code -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the Python files pass.

**Brief:**

Wire the six hooks in the Claude Code adapter, as [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md) lists them for this tool, following the interface below ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md), [REQ-T13-06](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md)).

- mapping.py: the mapping, with nothing but its class variables unless the tool needs more.
- claude.py: hook_mapping returns it, and settings_problems compares only the first word after the prefix with the known hooks, so that options are accepted.
- The two templates: the matcher of four tools for guard-ownership, the timeouts, and --mode ci for guard-role. The local commands take no option, the status line is already there, and the deny lists stay as they are.

Rules: AGENT.md (layout rule: an adapter never imports another one; Docstrings; Logging).

Interface (the tests and the code meet on it): Base, existing: hscaffold.extension.adapter.ai.hook.HookMapping(ABC), with the ClassVars TOOL_ID: str, WIRINGS: Dict[HookName, Tuple[str, Optional[str]]] (event, matcher), LACKS: Dict[HookName, Tuple[str, str]] = {} (replacement, message), STATUS_LINE_LACK: Optional[Tuple[str, str]] = None and SHELL_EVENTS_ONLY: bool = True, and the methods hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]], hook_lacks(self) -> List[Lack], read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable, and write_decision(self, decision: HookDecision) -> HookAnswer.

Module hscaffold.extension.adapter.ai.claude.hook.mapping, class ClaudeCodeHookMapping(HookMapping):
- TOOL_ID = "claude-code"
- WIRINGS: guard-git (PreToolUse, Bash); guard-ownership (PreToolUse, Edit|Write|MultiEdit|NotebookEdit); format-edited (PostToolUse, Write|Edit); check-touched (SubagentStop, None); sync-branches (SessionStart, None); guard-role (PreToolUse, *), in the CI settings only
- no LACKS, no STATUS_LINE_LACK. Its event is a JSON object with cwd, tool_name, tool_input (command, file_path or notebook_path) and an optional agent_id.

Module hscaffold.extension.adapter.ai.claude.claude, class ClaudeCodeAdapter:
- hook_mapping(self) -> Optional[HookMapping], returning a ClaudeCodeHookMapping
- settings_problems(self, settings: Dict[str, JsonValue]) -> List[str] compares only the first word after the prefix "hscaffold hook " with the known hooks; the text of a problem stays "hook command not in the catalogue: &lt;command>"

Templates: claude/settings.json holds hscaffold hook guard-git, guard-ownership and sync-branches with timeout 10, check-touched with timeout 300, format-edited unchanged; claude/ci/settings.json holds the one PreToolUse entry {"matcher": "*", "hooks": [{"type": "command", "command": "hscaffold hook guard-role --mode ci", "timeout": 10}]}.

### <a id="k24"></a>K24: Hooks of the Codex adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K10](#k10), [K11](#k11), [K22](#k22) | [K27](#k27), [K31](#k31), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/codex/codex.py`
- `src/hscaffold/extension/adapter/ai/codex/hook/__init__.py`
- `src/hscaffold/extension/adapter/ai/codex/hook/mapping.py`
- `src/hscaffold/conf/templates/adapter/ai/codex/hooks.json`

**Done when:** uv run pytest tests/extension/adapter/ai/codex -n 2, uv run pytest tests/contract/hook/test_event.py tests/contract/hook/test_answer.py tests/contract/hook/test_wiring.py -k codex -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the Python files pass.

**Brief:**

Wire the hooks in the Codex adapter, following the interface below ([I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). The template calls today a hook named guard, which is not in the catalogue: it becomes guard-git. Keep the present shape of the file, and use no event it does not already use: a hook without one is a lack (TKT-8).

Rules: AGENT.md (layout rule: an adapter never imports another one; Docstrings; Logging; British English in the lacks).

Interface (the tests and the code meet on it): Base, existing: hscaffold.extension.adapter.ai.hook.HookMapping(ABC), with the ClassVars TOOL_ID: str, WIRINGS: Dict[HookName, Tuple[str, Optional[str]]] (event, matcher), LACKS: Dict[HookName, Tuple[str, str]] = {} (replacement, message), STATUS_LINE_LACK: Optional[Tuple[str, str]] = None and SHELL_EVENTS_ONLY: bool = True, and the methods hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]], hook_lacks(self) -> List[Lack], read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable, and write_decision(self, decision: HookDecision) -> HookAnswer.

Module hscaffold.extension.adapter.ai.codex.hook.mapping, class CodexHookMapping(HookMapping):
- TOOL_ID = "codex"; SHELL_EVENTS_ONLY = False, since its PreToolUse has no matcher and comes for every tool
- WIRINGS: guard-git (PreToolUse, None); format-edited (PostToolUse, None)
- LACKS, as (replacement, message): guard-ownership, the integration refuses a patch outside the task's files (BR-F5-03); guard-role, the role's limits are passed on the command line where Codex allows it; check-touched, the orchestrator runs the checks at hand-back; sync-branches, the person prunes the branches by command
- STATUS_LINE_LACK: the person runs hscaffold status-line
Its event is a JSON object with cwd, tool_name, tool_input (command, a string or a list of words, or file_path) and an optional agent_id.

Module hscaffold.extension.adapter.ai.codex.codex, class CodexAdapter: hook_mapping(self) -> Optional[HookMapping], returning a CodexHookMapping.

Template codex/hooks.json: {"hooks": {"PreToolUse": [{"command": "hscaffold hook guard-git --tool codex"}], "PostToolUse": [{"command": "hscaffold hook format-edited --tool codex"}]}}.

### <a id="k25"></a>K25: Hooks of the Gemini CLI adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K10](#k10), [K11](#k11), [K22](#k22) | [K27](#k27), [K32](#k32), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/gemini/gemini.py`
- `src/hscaffold/extension/adapter/ai/gemini/hook/__init__.py`
- `src/hscaffold/extension/adapter/ai/gemini/hook/mapping.py`
- `src/hscaffold/conf/templates/adapter/ai/gemini/settings.json`

**Done when:** uv run pytest tests/extension/adapter/ai/gemini -n 2, uv run pytest tests/contract/hook/test_event.py tests/contract/hook/test_answer.py tests/contract/hook/test_wiring.py -k gemini -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the Python files pass.

**Brief:**

Wire the hooks in the Gemini CLI adapter, following the interface below ([I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). The template calls today a hook named guard, which is not in the catalogue, for the shell and the write tools at once: split it into guard-git and guard-ownership. Keep the other keys of the file, and use no event it does not already use: a hook without one is a lack (TKT-8).

Rules: AGENT.md (layout rule: an adapter never imports another one; Docstrings; Logging; British English in the lacks).

Interface (the tests and the code meet on it): Base, existing: hscaffold.extension.adapter.ai.hook.HookMapping(ABC), with the ClassVars TOOL_ID: str, WIRINGS: Dict[HookName, Tuple[str, Optional[str]]] (event, matcher), LACKS: Dict[HookName, Tuple[str, str]] = {} (replacement, message), STATUS_LINE_LACK: Optional[Tuple[str, str]] = None and SHELL_EVENTS_ONLY: bool = True, and the methods hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]], hook_lacks(self) -> List[Lack], read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable, and write_decision(self, decision: HookDecision) -> HookAnswer.

Module hscaffold.extension.adapter.ai.gemini.hook.mapping, class GeminiHookMapping(HookMapping):
- TOOL_ID = "gemini"
- WIRINGS: guard-git (BeforeTool, run_shell_command); guard-ownership (BeforeTool, write_file|replace); format-edited (AfterTool, write_file|replace)
- LACKS, as (replacement, message): guard-role, the role's limits are passed on the command line where Gemini CLI allows it; check-touched, the orchestrator runs the checks at hand-back; sync-branches, the person prunes the branches by command
- STATUS_LINE_LACK: the person runs hscaffold status-line
Its event is a JSON object with cwd, tool_name and tool_input (command or file_path).

Module hscaffold.extension.adapter.ai.gemini.gemini, the adapter class: hook_mapping(self) -> Optional[HookMapping], returning a GeminiHookMapping.

Template gemini/settings.json: BeforeTool matcher run_shell_command with hscaffold hook guard-git --tool gemini; BeforeTool matcher write_file|replace with hscaffold hook guard-ownership --tool gemini; AfterTool matcher write_file|replace with hscaffold hook format-edited --tool gemini, each entry in the file's present shape.

### <a id="k26"></a>K26: Hooks of the Cursor adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K10](#k10), [K11](#k11), [K22](#k22) | [K27](#k27), [K32](#k32), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/cursor/cursor.py`
- `src/hscaffold/extension/adapter/ai/cursor/hook/__init__.py`
- `src/hscaffold/extension/adapter/ai/cursor/hook/mapping.py`
- `src/hscaffold/conf/templates/adapter/ai/cursor/cursor/hooks.json`
- `src/hscaffold/conf/templates/adapter/ai/cursor/grok/hooks/hscaffold.json`

**Done when:** uv run pytest tests/extension/adapter/ai/cursor -n 2, uv run pytest tests/contract/hook/test_event.py tests/contract/hook/test_answer.py tests/contract/hook/test_wiring.py -k cursor -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the Python files pass.

**Brief:**

Wire the hooks in the Cursor adapter, following the interface below ([I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). Both hooks files keep their present events and get the tool's option on each command. Use no event they do not already use: a hook without one is a lack (TKT-8). The event of this tool holds its values at the top level, so the mapping overrides _input and _cwd.

Rules: AGENT.md (layout rule: an adapter never imports another one; Docstrings; Logging; British English in the lacks).

Interface (the tests and the code meet on it): Base, existing: hscaffold.extension.adapter.ai.hook.HookMapping(ABC), with the ClassVars TOOL_ID: str, WIRINGS: Dict[HookName, Tuple[str, Optional[str]]] (event, matcher), LACKS: Dict[HookName, Tuple[str, str]] = {} (replacement, message), STATUS_LINE_LACK: Optional[Tuple[str, str]] = None and SHELL_EVENTS_ONLY: bool = True, the overridable _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue] and _cwd(self, data: Dict[str, JsonValue]) -> Optional[str], and the methods hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]], hook_lacks(self) -> List[Lack], read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable, and write_decision(self, decision: HookDecision) -> HookAnswer.

Module hscaffold.extension.adapter.ai.cursor.hook.mapping, class CursorHookMapping(HookMapping):
- TOOL_ID = "cursor"
- WIRINGS: guard-git (beforeShellExecution, None); format-edited (afterFileEdit, None); check-touched (stop, None)
- LACKS, as (replacement, message): guard-ownership, the integration refuses a patch outside the task's files (BR-F5-03); guard-role, the role's limits are passed on the command line where the tool allows it; sync-branches, the person prunes the branches by command
- STATUS_LINE_LACK: the person runs hscaffold status-line
- _input gives the event itself, whose command and file_path are at the top level; _cwd gives cwd, else the first string of workspace_roots

Module hscaffold.extension.adapter.ai.cursor.cursor, the adapter class: hook_mapping(self) -> Optional[HookMapping], returning a CursorHookMapping.

Templates cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution [{"command": "hscaffold hook guard-git --tool cursor", "failClosed": true}], afterFileEdit [{"command": "hscaffold hook format-edited --tool cursor"}], stop [{"command": "hscaffold hook check-touched --tool cursor"}].

### <a id="k27"></a>K27: Hook flow over the whole catalogue, tool lookup and command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K10](#k10), [K12](#k12), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26) | [K29](#k29), [K30](#k30), [K34](#k34) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/flow.py`
- `src/hscaffold/module/rule/hook/tool/__init__.py`
- `src/hscaffold/module/rule/hook/tool/tool.py`
- `src/hscaffold/module/rule/hook/exception/__init__.py`
- `src/hscaffold/module/rule/hook/exception/hook_errors.py`
- `src/hscaffold/command/rule/hook.py`

**Done when:** uv run pytest tests/module/rule/hook -n 2, uv run pytest tests/command/rule/test_hook.py -n 2, uv run pytest tests/contract/hook -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.

**Brief:**

Make hscaffold hook run the six hooks of the catalogue through each tool's mapping, following the interface below ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [BR-F7-03](docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).

The flow no longer reads the event itself: remove _edited_paths and the JSON reading, and use the mapping (read_event, write_decision, hook_events, STATUS_LINE_LACK) that HookToolLookup finds through Registry().get(RegistryKind.AI_TOOL, id) of hscaffold.extension.registry.registry, whose SERegistryError is caught. Use asyncio.wait_for for the time limit. The command class holds no logic: it passes its options on.

Update the Notes of HookFlow: a guard refuses what it cannot read, the other hooks allow it.

Rules: AGENT.md (Logging, Exceptions, Messages; the command rules at the top): ERROR before each raise, WARNING for a degraded result, no value of an event logged, the cause kept. Use the exception-and-log-messages skill.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.hook.flow, class HookFlow:
- CONFIG_FILE: ClassVar[str] = "harness.yaml"
- __init__(self, hooks: Optional[List[Hook]] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, tools: Optional[HookToolLookup] = None, logger: Optional[Logger] = None) -> None; the default hooks are FormatEditedHook, CheckTouchedHook, GuardGitHook, GuardOwnershipHook, GuardRoleHook and SyncBranchesHook
- names(self) -> List[str], sorted
- read_event(self, name: HookName, raw: str, tool: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: the mapping's read_event, its SEAdapterHookEventUnreadable turned into SEHookEventUnreadableError(cause, action) with the cause kept
- answer(self, name: Optional[str], show_list: bool, tool: str, mode: HookMode) -> ExitCode

answer: an unknown or missing name raises SEHookUnknownError naming the known hooks. The module of the hook (Hook.MODULE: rules, tickets or board) is looked up in modules of the harness.yaml of the event's cwd, or of the current folder when the event is unreadable; a module that is off gives SUCCESS and runs nothing; an unusable file gives the defaults. decide runs under Hook.TIME_LIMIT_S when it is set; past it, SEHookTimeoutError is handled like an unreadable event. For these two errors, a hook with FAILS_CLOSED True refuses with REFUSE and a message holding "could not be read" or "ran past its limit", naming the hook and REQ-T13-02; another hook logs a WARNING and returns SUCCESS. The decision goes through the mapping's write_decision: its stderr is written to err, its stdout to out, and its exit code is returned.

The list writes one line per hook, sorted: "&lt;name>  &lt;module>", followed, when the current folder has a readable harness.yaml, for each tool of ai-tools in order, by "  &lt;tool id>: &lt;event>", or "  &lt;tool id>: not available, &lt;replacement>" for a lack, or "  &lt;tool id>: not available" for a tool with no mapping. Then one line "status-line  &lt;tool id>: not available, &lt;replacement>" for each tool with a STATUS_LINE_LACK.

Module hscaffold.module.rule.hook.tool.tool, class HookToolLookup:
- DEFAULT_TOOL: ClassVar[str] = "claude-code"; ALIASES: ClassVar[Dict[str, str]] = {"claude": "claude-code"}
- __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None
- find(self, tool_id: str) -> Optional[HookMapping]: the mapping of the tool, None for an unknown tool or one with no mapping
- mapping(self, tool_id: str) -> HookMapping: find, else Claude Code's with a WARNING

Module hscaffold.module.rule.hook.exception also re-exports SEHookTimeoutError(SEHookError), taking (cause: str, action: str), EXIT_CODE ExitCode.USAGE.

Module hscaffold.command.rule.hook, class HookCommand(LifecycleCommand): hook(self, ctx: typer.Context, name: Optional[HookName] = None, show_list: bool = False, tool: str = "claude-code", mode: HookMode = HookMode.LOCAL) -> None, with the options --list, --tool and --mode (local or ci, another value refused by Typer with exit code 2).

### <a id="k31"></a>K31: READMEs of the Claude Code and Codex adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K23](#k23), [K24](#k24) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/README.md`
- `src/hscaffold/extension/adapter/ai/claude/.graphify/`
- `src/hscaffold/extension/adapter/ai/codex/README.md`
- `src/hscaffold/extension/adapter/ai/codex/.graphify/`

**Done when:** python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/claude and python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/codex print nothing.

**Brief:**

Update the READMEs of the two adapters for their hook mapping, with the readme skill, and redraw their graphs (TKT-29). Read the adapter's hook/mapping.py, its adapter class and its templates under src/hscaffold/conf/templates/adapter/ai/, and state nothing they do not do.

Explain for each tool: the event and matcher of each hook it wires, each hook it lacks with what replaces it, how a refusal is answered (exit code 2 and the message on the standard error), the time limits and the CI settings of Claude Code, and whether the tool shows the status line. Link [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md) and [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).

Plain British English, no em dash.

### <a id="k32"></a>K32: READMEs of the Gemini CLI and Cursor adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K25](#k25), [K26](#k26) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/gemini/README.md`
- `src/hscaffold/extension/adapter/ai/gemini/.graphify/`
- `src/hscaffold/extension/adapter/ai/cursor/README.md`
- `src/hscaffold/extension/adapter/ai/cursor/.graphify/`

**Done when:** python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/gemini and python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/cursor print nothing.

**Brief:**

Update the READMEs of the two adapters for their hook mapping, with the readme skill, and redraw their graphs (TKT-29). Read the adapter's hook/mapping.py, its adapter class and its templates under src/hscaffold/conf/templates/adapter/ai/, and state nothing they do not do.

Explain for each tool: the event and matcher of each hook it wires, each hook it lacks with what replaces it, how a refusal is answered (exit code 2 and the message on the standard error), the two hooks files of Cursor and the shape of its event, and that neither tool shows the status line. Link [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) and [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).

Plain British English, no em dash.

### <a id="k33"></a>K33: READMEs of the configuration models and of conf

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K16](#k16), [K23](#k23), [K24](#k24), [K25](#k25), [K26](#k26) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/core/config/.graphify/`
- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`

**Done when:** python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config and python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf print nothing.

**Brief:**

Update the two READMEs with the readme skill, and redraw their graphs (TKT-29).

Configuration models: HarnessConfig now reads the optional orchestrator section, which the README says in several places it does not read yet (the note near its top, the diagram, the validation steps): correct each of them. Add the key orchestrator.ci-roles with its form (a role, its tools, an entry being a tool name or a tool name with a command prefix), its default and SEOrchestratorConfigInvalidCiRoles. Say plainly that guard-role reads ci-roles, and check in the code whether anything reads the section's limits from harness.yaml before writing so.

conf: the hooks the templates of Claude Code, Codex, Gemini CLI and Cursor now call, with their options and the time limits of Claude Code.

Link [REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md) and [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md). Plain British English, no em dash.

### <a id="k29"></a>K29: READMEs of the rule module and of its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K27](#k27), [K28](#k28) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/module/rule/.graphify/`
- `src/hscaffold/model/module/rule/README.md`
- `src/hscaffold/model/module/rule/.graphify/`

**Done when:** python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule and python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule print nothing.

**Brief:**

Update the two READMEs for the hook catalogue and the status line, with the readme skill, and redraw their graphs (TKT-29). Read the code as it is now, under src/hscaffold/module/rule/hook/, src/hscaffold/module/rule/status/ and src/hscaffold/model/module/rule/hook/, and state nothing it does not do.

Explain: the six hooks, what each refuses or does and its module; that a guard refuses an event it cannot read while the other hooks allow it; the messages of a refusal (what, the rule, the allowed way); how the tool's mapping reads the event and writes the answer; what guard-ownership and sync-branches do until the wave plan and the branch verdicts exist; the HSCAFFOLD_AGENT_ROLE setting; the three parts of the status line and where they are read. Link [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [REQ-T13-06](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md), [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md).

Plain British English, no em dash.

### <a id="k30"></a>K30: README of the commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K27](#k27), [K28](#k28) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command prints nothing.

**Brief:**

Update the README of the commands for hscaffold hook and the new hscaffold status-line, with the readme skill, and redraw its graph (TKT-29). Read src/hscaffold/command/rule/hook.py, src/hscaffold/command/rule/status.py and src/hscaffold/command/hscaffold.py, and state nothing they do not do.

Explain: the six hook names, --list and what it prints for each configured tool, --tool with its default claude-code, --mode (local or ci), the exit codes (0 allowed, 2 refused or reported); the status line, its three parts, that it never uses the network and always exits 0. Link [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-06](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md) and [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md).

Plain British English, no em dash.

### <a id="k34"></a>K34: README of the contract tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K27](#k27) | none |

**Files** (only this task may change them in its wave):

- `tests/contract/README.md`
- `tests/contract/.graphify/`

**Done when:** python3 .claude/scripts/docs/readmes.py check --folder tests/contract prints nothing.

**Brief:**

Update the README of the contract tests for the new folder tests/contract/hook/, with the readme skill, and redraw its graph (TKT-29). Read the files of that folder and state nothing they do not do.

Explain: the five contract tests of [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), how the adapters are found, the recordings of each tool and how to add one for a new adapter, how to run one tool's tests with -k, and that an adapter without a hook mapping (Antigravity today) is not judged. Link [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md) and [platforms](docs/specs/05-non-functional/platforms.md).

Plain British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the hook event model and its enums",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/hook/test_enums.py",
      "tests/model/module/rule/hook/event/test_event.py"
    ],
    "brief": "Update the two existing test files for the wider hook event of [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md) and the hook names of [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md). Read both files first and keep every case that still holds.\n\nCover: the exact members and values of HookKind, HookMode, HookName and HookVerdict; the defaults of the new fields (mode local, command None, tool_name None); a full valid construction; None giving the default of each new field; each bad value (wrong type, empty or blank string, unknown mode) raising its own exception; the kind of each of the six hook names (parametrised); the name error text listing the six names; unknown keys refused; a round trip through the kebab-case aliases (tool-name, agent-id).\n\nRules: AGENT.md (Tests, Typing, Imports), one Test class per file, no unittest.mock, no __init__.py in tests. The tests are written before the code (TKT-4).\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.hook.enums (each enum a @unique StrEnum, enums sorted by name):\n- class HookKind: AFTER_WRITE = \"after-write\", AGENT_STOP = \"agent-stop\", BEFORE_SHELL = \"before-shell\", BEFORE_TOOL = \"before-tool\", BEFORE_WRITE = \"before-write\", SESSION_START = \"session-start\"\n- class HookMode: CI = \"ci\", LOCAL = \"local\"\n- class HookName: CHECK_TOUCHED = \"check-touched\", FORMAT_EDITED = \"format-edited\", GUARD_GIT = \"guard-git\", GUARD_OWNERSHIP = \"guard-ownership\", GUARD_ROLE = \"guard-role\", SYNC_BRANCHES = \"sync-branches\"\n- class HookVerdict: unchanged (ALLOW, REFUSE, REPORT)\n\nModule hscaffold.model.module.rule.hook.event.event, class HookEvent(BaseModel), frozen, kebab-case aliases, extra forbidden. Existing fields unchanged: name: HookName, tool: str, cwd: str, paths: List[str] = [], agent_id: Optional[str] = None. New fields:\n- mode: HookMode = HookMode.LOCAL (None gives LOCAL; a HookMode or its value; else SEHookEventInvalidMode)\n- command: Optional[str] = None (None or a non-blank string, kept unstripped; else SEHookEventInvalidCommand)\n- tool_name: Optional[str] = None (None or a non-blank string, stripped; else SEHookEventInvalidToolName)\n- @property kind(self) -> HookKind: guard-git BEFORE_SHELL, guard-ownership BEFORE_WRITE, format-edited AFTER_WRITE, check-touched AGENT_STOP, sync-branches SESSION_START, guard-role BEFORE_TOOL\n- the second argument of SEHookEventInvalidName reads \"Must be one of check-touched, format-edited, guard-git, guard-ownership, guard-role or sync-branches.\"\n\nModule hscaffold.model.module.rule.hook.event.exception re-exports, besides the existing ones, SEHookEventInvalidCommand, SEHookEventInvalidMode and SEHookEventInvalidToolName, each with the base and the (cause, action) arguments of the existing exceptions of hook_event_exceptions.py.",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the two files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the new cases fail only because the new members and fields do not exist yet.",
    "interface": "Module hscaffold.model.module.rule.hook.enums (each enum a @unique StrEnum, enums sorted by name):\n- class HookKind: AFTER_WRITE = \"after-write\", AGENT_STOP = \"agent-stop\", BEFORE_SHELL = \"before-shell\", BEFORE_TOOL = \"before-tool\", BEFORE_WRITE = \"before-write\", SESSION_START = \"session-start\"\n- class HookMode: CI = \"ci\", LOCAL = \"local\"\n- class HookName: CHECK_TOUCHED = \"check-touched\", FORMAT_EDITED = \"format-edited\", GUARD_GIT = \"guard-git\", GUARD_OWNERSHIP = \"guard-ownership\", GUARD_ROLE = \"guard-role\", SYNC_BRANCHES = \"sync-branches\"\n- class HookVerdict: unchanged (ALLOW, REFUSE, REPORT)\n\nModule hscaffold.model.module.rule.hook.event.event, class HookEvent(BaseModel), frozen, kebab-case aliases, extra forbidden. Existing fields unchanged: name: HookName, tool: str, cwd: str, paths: List[str] = [], agent_id: Optional[str] = None. New fields:\n- mode: HookMode = HookMode.LOCAL (None gives LOCAL; a HookMode or its value; else SEHookEventInvalidMode)\n- command: Optional[str] = None (None or a non-blank string, kept unstripped; else SEHookEventInvalidCommand)\n- tool_name: Optional[str] = None (None or a non-blank string, stripped; else SEHookEventInvalidToolName)\n- @property kind(self) -> HookKind: guard-git BEFORE_SHELL, guard-ownership BEFORE_WRITE, format-edited AFTER_WRITE, check-touched AGENT_STOP, sync-branches SESSION_START, guard-role BEFORE_TOOL\n- the second argument of SEHookEventInvalidName reads \"Must be one of check-touched, format-edited, guard-git, guard-ownership, guard-role or sync-branches.\"\n\nModule hscaffold.model.module.rule.hook.event.exception re-exports, besides the existing ones, SEHookEventInvalidCommand, SEHookEventInvalidMode and SEHookEventInvalidToolName, each with the base and the (cause, action) arguments of the existing exceptions of hook_event_exceptions.py.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the hook wiring and answer models and the adapter error",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/adapter/ai/hook/wiring/test_wiring.py",
      "tests/model/extension/adapter/ai/hook/answer/test_answer.py",
      "tests/model/extension/adapter/ai/exception/test_adapter_errors.py"
    ],
    "brief": "Write the tests of the two models an adapter exchanges in [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): the event and matcher a hook is wired to, and the exit code, standard output and standard error the tool expects. Extend the existing tests/model/extension/adapter/ai/exception/test_adapter_errors.py with the new adapter error, as the existing errors are tested there.\n\nEach model has the six tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Bad values include a blank event, a number, a bool as exit code, and an exit code outside 0 to 255.\n\nRules: AGENT.md (Tests, Pydantic models), one Test class per file, specific exceptions asserted. The tests are written before the code (TKT-4).\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.ai.hook.wiring.wiring, class HookWiring(BaseModel), frozen, extra forbidden, defaults validated:\n- event: str (required, stripped, not blank; else SEHookWiringInvalidEvent)\n- matcher: Optional[str] = None (None or a non-blank string, stripped; else SEHookWiringInvalidMatcher)\nModule hscaffold.model.extension.adapter.ai.hook.wiring.exception re-exports SEInvalidHookWiringException (base, a SEInvalidModelException), SEHookWiringInvalidEvent and SEHookWiringInvalidMatcher, from hook_wiring_exceptions.py.\n\nModule hscaffold.model.extension.adapter.ai.hook.answer.answer, class HookAnswer(BaseModel), frozen, extra forbidden, defaults validated, ClassVars EXIT_CODE_MIN = 0 and EXIT_CODE_MAX = 255:\n- exit_code: int = 0 (None gives 0; a bool, another type or a value out of bounds raises SEHookAnswerInvalidExitCode)\n- stdout: str = \"\" (None gives \"\"; another type raises SEHookAnswerInvalidStdout)\n- stderr: str = \"\" (None gives \"\"; another type raises SEHookAnswerInvalidStderr)\nModule hscaffold.model.extension.adapter.ai.hook.answer.exception re-exports SEInvalidHookAnswerException (base, a SEInvalidModelException), SEHookAnswerInvalidExitCode, SEHookAnswerInvalidStderr and SEHookAnswerInvalidStdout, from hook_answer_exceptions.py.\nEvery exception takes (cause: str, action: str), as the other model exceptions of hscaffold.model do.\n\nModule hscaffold.model.extension.adapter.ai.exception also re-exports class SEAdapterHookEventUnreadable(SEAdapterError), constructed as SEAdapterHookEventUnreadable(adapter_id: str, cause: str, action: str), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the three files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the new tests fail only because the modules do not exist yet.",
    "interface": "Module hscaffold.model.extension.adapter.ai.hook.wiring.wiring, class HookWiring(BaseModel), frozen, extra forbidden, defaults validated:\n- event: str (required, stripped, not blank; else SEHookWiringInvalidEvent)\n- matcher: Optional[str] = None (None or a non-blank string, stripped; else SEHookWiringInvalidMatcher)\nModule hscaffold.model.extension.adapter.ai.hook.wiring.exception re-exports SEInvalidHookWiringException (base, a SEInvalidModelException), SEHookWiringInvalidEvent and SEHookWiringInvalidMatcher, from hook_wiring_exceptions.py.\n\nModule hscaffold.model.extension.adapter.ai.hook.answer.answer, class HookAnswer(BaseModel), frozen, extra forbidden, defaults validated, ClassVars EXIT_CODE_MIN = 0 and EXIT_CODE_MAX = 255:\n- exit_code: int = 0 (None gives 0; a bool, another type or a value out of bounds raises SEHookAnswerInvalidExitCode)\n- stdout: str = \"\" (None gives \"\"; another type raises SEHookAnswerInvalidStdout)\n- stderr: str = \"\" (None gives \"\"; another type raises SEHookAnswerInvalidStderr)\nModule hscaffold.model.extension.adapter.ai.hook.answer.exception re-exports SEInvalidHookAnswerException (base, a SEInvalidModelException), SEHookAnswerInvalidExitCode, SEHookAnswerInvalidStderr and SEHookAnswerInvalidStdout, from hook_answer_exceptions.py.\nEvery exception takes (cause: str, action: str), as the other model exceptions of hscaffold.model do.\n\nModule hscaffold.model.extension.adapter.ai.exception also re-exports class SEAdapterHookEventUnreadable(SEAdapterError), constructed as SEAdapterHookEventUnreadable(adapter_id: str, cause: str, action: str), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the tools of each CI agent role in harness.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/orchestrator/test_config.py",
      "tests/model/core/config/harness/config/test_config.py"
    ],
    "brief": "guard-role needs the list of tools of each agent role ([REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)). It is read from the orchestrator section of harness.yaml, under the key ci-roles. Update the two existing test files, keeping every case that still holds.\n\nIn the orchestrator tests: ci-roles absent or null gives None; a valid mapping is kept in order; an entry may be a tool name (Read) or a tool name with a command prefix, such as Bash(git status); each bad value raises SEOrchestratorConfigInvalidCiRoles (a list, a blank role, a role that is not kebab-case, an empty list of tools, a blank or non-string tool, an unclosed bracket); a round trip through the alias.\n\nIn the harness tests: the orchestrator section is optional and absent by default; a null section stays None; a mapping becomes an OrchestratorConfig; an error of the section goes through unchanged; a dump without the section and with exclude_none holds no orchestrator key; test_the_fields_follow_the_order_of_the_file lists orchestrator last.\n\nRules: AGENT.md (Tests), specific exceptions asserted. The tests are written before the code (TKT-4).\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.orchestrator.config, class OrchestratorConfig(HarnessSection), existing fields unchanged, plus:\n- ci_roles: Optional[Dict[str, List[str]]] = None, key ci-roles in the file. None stays None. Otherwise a non-empty mapping of a role to its list of tools. A role is kebab-case (lower-case letters, digits and single hyphens). A list holds at least one entry. An entry, stripped, is either a tool name as the AI coding tool sends it (Read), or Tool(command prefix), such as Bash(git status), with a non-blank prefix and a closing bracket. Anything else raises SEOrchestratorConfigInvalidCiRoles.\nModule hscaffold.model.core.config.orchestrator.exception also re-exports SEOrchestratorConfigInvalidCiRoles, with the base and the (cause: str, action: str) arguments of the section's other exceptions.\n\nModule hscaffold.model.core.config.harness.config.config, class HarnessConfig(HarnessSection), existing fields unchanged, plus as its last field:\n- orchestrator: Optional[OrchestratorConfig] = None, with a validator validate_orchestrator that leaves None as None and leaves the section to OrchestratorConfig, as validate_rules does for the rules.",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the two files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the new cases fail only because the field, the section and the exception do not exist yet.",
    "interface": "Module hscaffold.model.core.config.orchestrator.config, class OrchestratorConfig(HarnessSection), existing fields unchanged, plus:\n- ci_roles: Optional[Dict[str, List[str]]] = None, key ci-roles in the file. None stays None. Otherwise a non-empty mapping of a role to its list of tools. A role is kebab-case (lower-case letters, digits and single hyphens). A list holds at least one entry. An entry, stripped, is either a tool name as the AI coding tool sends it (Read), or Tool(command prefix), such as Bash(git status), with a non-blank prefix and a closing bracket. Anything else raises SEOrchestratorConfigInvalidCiRoles.\nModule hscaffold.model.core.config.orchestrator.exception also re-exports SEOrchestratorConfigInvalidCiRoles, with the base and the (cause: str, action: str) arguments of the section's other exceptions.\n\nModule hscaffold.model.core.config.harness.config.config, class HarnessConfig(HarnessSection), existing fields unchanged, plus as its last field:\n- orchestrator: Optional[OrchestratorConfig] = None, with a validator validate_orchestrator that leaves None as None and leaves the section to OrchestratorConfig, as validate_rules does for the rules.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the hook base, the guard base and the shell command reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/guard/test_guard.py",
      "tests/module/rule/hook/guard/stand_in_guard.py",
      "tests/module/rule/hook/guard/shell/test_shell.py"
    ],
    "brief": "Write the tests of what the three guards share ([REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)).\n\nGuard base, through a small StandInGuard in its own file: a guard is a Hook that fails closed with a time limit under the 10 s of the settings; FormatEditedHook and CheckTouchedHook fail open and keep the rules module; a refusal has the REFUSE verdict and its messages hold what was refused, the rule and the allowed way; an allowance carries its messages; the project root is the nearest folder upwards holding harness.yaml, else the given folder.\n\nShell reader (parametrised): one command; commands joined by ; && || | & and new lines; a continued line; a comment; quotes; a here-document whose body is not read as commands; leading environment settings kept as words; bash -c, bash -lc and sh -c opened so that their commands are read; env and command prefixes dropped; a command substitution and a sub-shell read too; an unbalanced quote gives None; an empty text gives an empty list; a Windows path in quotes is kept.\n\nFor behaviour to compare with, the bootstrap harness has .claude/scripts/bootstrap_harness/hooks/shell/bash_command_reader.py. Rules: AGENT.md (Tests); a coroutine runs through asyncio.run; no unittest.mock. The tests are written before the code (TKT-4).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.hook, class Hook(ABC), existing members unchanged (NAME: ClassVar[HookName], __init__(self, logger: Optional[Logger] = None), async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision), plus:\n- MODULE: ClassVar[str] = \"rules\" (the key of ModulesConfig that switches the hook: rules, tickets or board)\n- FAILS_CLOSED: ClassVar[bool] = False (whether an unreadable event or a timeout refuses)\n- TIME_LIMIT_S: ClassVar[Optional[float]] = None\n\nModule hscaffold.module.rule.hook.guard.guard, class GuardHook(Hook), abstract (decide stays abstract):\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"; FAILS_CLOSED = True; TIME_LIMIT_S = 9.0\n- __init__(self, logger: Optional[Logger] = None) -> None\n- _refusal(self, what: str, rule: str, allowed: str) -> HookDecision: verdict REFUSE, messages [what, f\"Rule: {rule}\", f\"Allowed: {allowed}\"], logged at INFO without the command or a path's content\n- _allowed(self, messages: Optional[List[str]] = None) -> HookDecision: verdict ALLOW with the messages\n- _project_root(self, cwd: str) -> Path: the nearest folder from cwd upwards that holds harness.yaml, else Path(cwd)\n\nModule hscaffold.module.rule.hook.guard.shell.shell, class ShellCommandReader:\n- __init__(self, logger: Optional[Logger] = None) -> None\n- commands(self, text: str) -> Optional[List[List[str]]]: each simple command as its list of words, in order; None when the text cannot be read (an unbalanced quote, an unclosed here-document or substitution). Leading NAME=value settings stay as the first words of their command. The text given to bash, sh or zsh with -c (or -lc) is read in turn, in place of the wrapper. The wrappers env, command, exec, nohup, time and sudo are dropped, the settings given to env kept. Commands inside $( ), backquotes and ( ) are read too. The text of a command is never logged.",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the three files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the tests fail only because the modules do not exist yet.",
    "interface": "Module hscaffold.module.rule.hook.hook, class Hook(ABC), existing members unchanged (NAME: ClassVar[HookName], __init__(self, logger: Optional[Logger] = None), async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision), plus:\n- MODULE: ClassVar[str] = \"rules\" (the key of ModulesConfig that switches the hook: rules, tickets or board)\n- FAILS_CLOSED: ClassVar[bool] = False (whether an unreadable event or a timeout refuses)\n- TIME_LIMIT_S: ClassVar[Optional[float]] = None\n\nModule hscaffold.module.rule.hook.guard.guard, class GuardHook(Hook), abstract (decide stays abstract):\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"; FAILS_CLOSED = True; TIME_LIMIT_S = 9.0\n- __init__(self, logger: Optional[Logger] = None) -> None\n- _refusal(self, what: str, rule: str, allowed: str) -> HookDecision: verdict REFUSE, messages [what, f\"Rule: {rule}\", f\"Allowed: {allowed}\"], logged at INFO without the command or a path's content\n- _allowed(self, messages: Optional[List[str]] = None) -> HookDecision: verdict ALLOW with the messages\n- _project_root(self, cwd: str) -> Path: the nearest folder from cwd upwards that holds harness.yaml, else Path(cwd)\n\nModule hscaffold.module.rule.hook.guard.shell.shell, class ShellCommandReader:\n- __init__(self, logger: Optional[Logger] = None) -> None\n- commands(self, text: str) -> Optional[List[List[str]]]: each simple command as its list of words, in order; None when the text cannot be read (an unbalanced quote, an unclosed here-document or substitution). Leading NAME=value settings stay as the first words of their command. The text given to bash, sh or zsh with -c (or -lc) is read in turn, in place of the wrapper. The wrappers env, command, exec, nohup, time and sudo are dropped, the settings given to env kept. Commands inside $( ), backquotes and ( ) are read too. The text of a command is never logged.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of guard-git",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/guard/git/test_git.py"
    ],
    "brief": "Write the tests of guard-git: it refuses the Git commands that change a long-lived branch or skip its checks, and the Git writes reserved to a person ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)). This is acceptance criterion 1.\n\nParametrise every refused form and every allowed form of the interface, including a refused command hidden behind cd, &&, git -C, git -c, bash -c, an environment setting and a full path to git. Check that each refusal names its rule (BR-F6-01 or REQ-T08-04) and an allowed way. Check the branch names taken from a harness.yaml written in tmp_path (main-branch, development-branch), the defaults without one, and that a feature branch may be deleted or created. An unreadable command is refused, and an event without a command is allowed.\n\nRules: AGENT.md (Tests); asyncio.run for decide; no unittest.mock; no real push or repository is needed. The tests are written before the code (TKT-4).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.git.git, class GuardGitHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, \"Rule: <rule>\", \"Allowed: <allowed way>\"]):\n- NAME: ClassVar[HookName] = HookName.GUARD_GIT; MODULE: ClassVar[str] = \"board\"\n- BYPASS_SETTING: ClassVar[str] = \"HSCAFFOLD_GITFLOW_BYPASS\"\n- __init__(self, logger: Optional[Logger] = None) -> None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.command and event.cwd only\n\nThe event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_GIT, tool=\"claude-code\", cwd=<folder>, command=<text>).\n\nRefused, naming REQ-T08-04: git commit, merge, rebase, reset, push, and stash but for stash list and stash show; gh pr merge, glab mr merge, gh release create.\nRefused, naming BR-F6-01: --no-verify on any git command, git commit -n, git -c core.hooksPath=<value> and git config core.hooksPath, a command that sets HSCAFFOLD_GITFLOW_BYPASS (as a prefix, through env or export); and a change of a long-lived branch: git branch -d, -D, -f, -m or -M naming it, git checkout -B, git switch -C or --force-create naming it, git update-ref on its refs/heads reference, git push naming it. When both rules apply, BR-F6-01 is named.\nThe long-lived branches are git.main_branch and git.development_branch of the harness.yaml of the project root, main and develop when it is absent or unusable.\nRefused as unreadable: a command the shell reader cannot read.\nAllowed, with no message: an event whose command is None; every other git command (status, diff, log, show, fetch, add, merge-base, stash list, stash show, branch, checkout or switch to a branch, worktree list); a command that is not git, gh or glab; a refused word inside a quoted argument of another command, such as an echo.\nThe options git takes before its verb (-C, -c, --git-dir, --work-tree, --no-pager) are seen through, and git is known by its base name, with or without .exe.",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the file, python -m py_compile accepts it, uv run pytest tests/convention -n 2 passes, and the tests fail only because the module does not exist yet.",
    "interface": "Module hscaffold.module.rule.hook.guard.git.git, class GuardGitHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, \"Rule: <rule>\", \"Allowed: <allowed way>\"]):\n- NAME: ClassVar[HookName] = HookName.GUARD_GIT; MODULE: ClassVar[str] = \"board\"\n- BYPASS_SETTING: ClassVar[str] = \"HSCAFFOLD_GITFLOW_BYPASS\"\n- __init__(self, logger: Optional[Logger] = None) -> None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.command and event.cwd only\n\nThe event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_GIT, tool=\"claude-code\", cwd=<folder>, command=<text>).\n\nRefused, naming REQ-T08-04: git commit, merge, rebase, reset, push, and stash but for stash list and stash show; gh pr merge, glab mr merge, gh release create.\nRefused, naming BR-F6-01: --no-verify on any git command, git commit -n, git -c core.hooksPath=<value> and git config core.hooksPath, a command that sets HSCAFFOLD_GITFLOW_BYPASS (as a prefix, through env or export); and a change of a long-lived branch: git branch -d, -D, -f, -m or -M naming it, git checkout -B, git switch -C or --force-create naming it, git update-ref on its refs/heads reference, git push naming it. When both rules apply, BR-F6-01 is named.\nThe long-lived branches are git.main_branch and git.development_branch of the harness.yaml of the project root, main and develop when it is absent or unusable.\nRefused as unreadable: a command the shell reader cannot read.\nAllowed, with no message: an event whose command is None; every other git command (status, diff, log, show, fetch, add, merge-base, stash list, stash show, branch, checkout or switch to a branch, worktree list); a command that is not git, gh or glab; a refused word inside a quoted argument of another command, such as an echo.\nThe options git takes before its verb (-C, -c, --git-dir, --work-tree, --no-pager) are seen through, and git is known by its base name, with or without .exe.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of guard-ownership",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/guard/ownership/test_ownership.py",
      "tests/module/rule/hook/guard/ownership/helpers.py"
    ],
    "brief": "Write the tests of guard-ownership: it refuses a write to a file another task of the same wave owns ([BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)). This is acceptance criteria 2 and 3.\n\nIn helpers.py, build in tmp_path a main checkout, its worker worktree folder and the PLAN.md of a ticket with two waves, in the form hscaffold.module.ticket.plan.document.document.TicketPlanFile reads (see its own tests in tests/module/ticket/plan/document/).\n\nCover: a file of another task of the wave is refused, the message naming the file, the owner, BR-F5-03 and the allowed way; a file of the task itself is allowed; a file under a folder another task owns is refused; a file of a task of another wave and a file no task owns are allowed; a working folder below the worktree's root; a path that leaves the working folder but stays in the worktree; a path into the main checkout, judged the same way; a path outside both, allowed; several paths, one of them refused. Outside a worker worktree, and with no plan, the hook allows and says so. A plan that cannot be read is refused.\n\nRules: AGENT.md (Tests); asyncio.run for decide; no unittest.mock; paths that work on Windows. The tests are written before the code (TKT-4).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.ownership.ownership, class GuardOwnershipHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, \"Rule: <rule>\", \"Allowed: <allowed way>\"]):\n- NAME: ClassVar[HookName] = HookName.GUARD_OWNERSHIP; MODULE: ClassVar[str] = \"tickets\"\n- __init__(self, logger: Optional[Logger] = None) -> None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.cwd and event.paths only\n\nThe event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_OWNERSHIP, tool=\"claude-code\", cwd=<folder>, paths=<POSIX paths relative to cwd, which may start with a parent folder, or absolute ones>).\n\nThe worker worktree of a task is <parent>/.<checkout>-hscaffold/<ticket>-<task> (WorktreeFolder.SUFFIX of hscaffold.engine.orchestrator.worktree.worktree), such as T1.01-K02: the ticket and the task are the two sides of the last hyphen. The main checkout is <parent>/<checkout>, and the plan is the PLAN.md of the folder docs/tickets/<ticket> of that checkout, read with TicketPlanFile(folder).exists() and .waves() -> List[List[PlanTask]] (PlanTask.id, PlanTask.files) of hscaffold.module.ticket.plan.document.document.\n- Each path is resolved against cwd, then made relative to the worktree or to the main checkout. A path in neither is allowed.\n- A path is owned by a task when an entry of its files is the path or a folder above it.\n- A path owned by another task of the task's wave, and not by the task itself, is refused: the first message names the path and the owner's id, the rule names BR-F5-03, and the allowed way says to report the file as blocked to its owner.\n- Allowed with one message that says why: cwd in no worker worktree, no PLAN.md (\"the wave plan does not exist yet\"), a task that is not in the plan.\n- Refused: a plan that raises SETicketPlanUnreadable (hscaffold.module.ticket.exception) or SEGraphError (hscaffold.engine.orchestrator.run.graph.exception), naming BR-F5-03.",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the two files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the tests fail only because the module does not exist yet.",
    "interface": "Module hscaffold.module.rule.hook.guard.ownership.ownership, class GuardOwnershipHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, \"Rule: <rule>\", \"Allowed: <allowed way>\"]):\n- NAME: ClassVar[HookName] = HookName.GUARD_OWNERSHIP; MODULE: ClassVar[str] = \"tickets\"\n- __init__(self, logger: Optional[Logger] = None) -> None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.cwd and event.paths only\n\nThe event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_OWNERSHIP, tool=\"claude-code\", cwd=<folder>, paths=<POSIX paths relative to cwd, which may start with a parent folder, or absolute ones>).\n\nThe worker worktree of a task is <parent>/.<checkout>-hscaffold/<ticket>-<task> (WorktreeFolder.SUFFIX of hscaffold.engine.orchestrator.worktree.worktree), such as T1.01-K02: the ticket and the task are the two sides of the last hyphen. The main checkout is <parent>/<checkout>, and the plan is the PLAN.md of the folder docs/tickets/<ticket> of that checkout, read with TicketPlanFile(folder).exists() and .waves() -> List[List[PlanTask]] (PlanTask.id, PlanTask.files) of hscaffold.module.ticket.plan.document.document.\n- Each path is resolved against cwd, then made relative to the worktree or to the main checkout. A path in neither is allowed.\n- A path is owned by a task when an entry of its files is the path or a folder above it.\n- A path owned by another task of the task's wave, and not by the task itself, is refused: the first message names the path and the owner's id, the rule names BR-F5-03, and the allowed way says to report the file as blocked to its owner.\n- Allowed with one message that says why: cwd in no worker worktree, no PLAN.md (\"the wave plan does not exist yet\"), a task that is not in the plan.\n- Refused: a plan that raises SETicketPlanUnreadable (hscaffold.module.ticket.exception) or SEGraphError (hscaffold.engine.orchestrator.run.graph.exception), naming BR-F5-03.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of guard-role",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/guard/role/test_role.py"
    ],
    "brief": "Write the tests of guard-role: in CI only, it refuses a tool or a command outside the agent role's list ([REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md), [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)). This is acceptance criterion 6.\n\nWrite a harness.yaml in tmp_path with an orchestrator section holding ci-roles, and give the environment as a plain mapping to the constructor, never through the real one.\n\nCover: local mode allows everything, silently; a listed tool is allowed; an unlisted tool is refused, the message naming the role and the tool; a listed command prefix is allowed only when every simple command of the line starts with it; a command outside the prefixes is refused; each of the denied commands is refused for every role, even one with the whole shell tool; no role, an unknown role, no ci-roles and an unreadable harness.yaml are refused, each saying why; an unreadable command is refused.\n\nRules: AGENT.md (Tests); asyncio.run for decide; no unittest.mock. The tests are written before the code (TKT-4).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.role.role, class GuardRoleHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, \"Rule: <rule>\", \"Allowed: <allowed way>\"]):\n- NAME: ClassVar[HookName] = HookName.GUARD_ROLE; MODULE: ClassVar[str] = \"tickets\"\n- ROLE_SETTING: ClassVar[str] = \"HSCAFFOLD_AGENT_ROLE\"\n- DENIED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]]: gh pr merge, gh pr ready, gh project item-edit, gh label delete, gh workflow run, gh release create, kubectl apply, kubectl delete, helm upgrade, helm uninstall, terraform apply, terraform destroy, each as its words\n- __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None, os.environ when None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.mode, event.tool_name, event.command and event.cwd\n\nThe event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_ROLE, tool=\"claude-code\", cwd=<folder>, mode=HookMode.CI, tool_name=\"Bash\", command=<text or None>).\n\n- mode LOCAL: allowed, with no message.\n- The role is the value of ROLE_SETTING. Its tools are orchestrator.ci_roles[role] of the harness.yaml of the project root, in which orchestrator is Optional[OrchestratorConfig] and ci_roles is Optional[Dict[str, List[str]]].\n- An entry is a tool name (Read), which allows every use of that tool, or Tool(prefix), such as Bash(git status), which allows the tool only when every simple command of the event starts with the words of one of that tool's prefixes.\n- Every refusal names REQ-T13-05 as its rule, the role, and the tool. A denied command names REQ-T08-04 and is refused whatever the role's list.\n- Refused too: no role set, a role that is not in ci-roles, no ci-roles, a harness.yaml that is absent or unusable, no tool_name, a command the shell reader cannot read. The command's text is never in a message or a log, only its first words that match a denied command.",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the file, python -m py_compile accepts it, uv run pytest tests/convention -n 2 passes, and the tests fail only because the module does not exist yet.",
    "interface": "Module hscaffold.module.rule.hook.guard.role.role, class GuardRoleHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, \"Rule: <rule>\", \"Allowed: <allowed way>\"]):\n- NAME: ClassVar[HookName] = HookName.GUARD_ROLE; MODULE: ClassVar[str] = \"tickets\"\n- ROLE_SETTING: ClassVar[str] = \"HSCAFFOLD_AGENT_ROLE\"\n- DENIED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]]: gh pr merge, gh pr ready, gh project item-edit, gh label delete, gh workflow run, gh release create, kubectl apply, kubectl delete, helm upgrade, helm uninstall, terraform apply, terraform destroy, each as its words\n- __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None, os.environ when None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.mode, event.tool_name, event.command and event.cwd\n\nThe event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_ROLE, tool=\"claude-code\", cwd=<folder>, mode=HookMode.CI, tool_name=\"Bash\", command=<text or None>).\n\n- mode LOCAL: allowed, with no message.\n- The role is the value of ROLE_SETTING. Its tools are orchestrator.ci_roles[role] of the harness.yaml of the project root, in which orchestrator is Optional[OrchestratorConfig] and ci_roles is Optional[Dict[str, List[str]]].\n- An entry is a tool name (Read), which allows every use of that tool, or Tool(prefix), such as Bash(git status), which allows the tool only when every simple command of the event starts with the words of one of that tool's prefixes.\n- Every refusal names REQ-T13-05 as its rule, the role, and the tool. A denied command names REQ-T08-04 and is refused whatever the role's list.\n- Refused too: no role set, a role that is not in ci-roles, no ci-roles, a harness.yaml that is absent or unusable, no tool_name, a command the shell reader cannot read. The command's text is never in a message or a log, only its first words that match a denied command.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of sync-branches and its background job",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/guard/branch/test_branch.py",
      "tests/module/rule/hook/guard/branch/job/test_job.py",
      "tests/module/rule/hook/guard/branch/job/factory/test_factory.py"
    ],
    "brief": "Write the tests of sync-branches: when a session starts it prunes and rebases the local branches in the background and returns at once ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)). This is acceptance criteria 3 and 4. The command that gives each branch its verdict belongs to P6, so the hook takes it as a constructor argument and has none by default.\n\nCover: without a command the hook allows and says the branch verdicts do not exist yet, and starts nothing; with a command (sys.executable and a small script written in tmp_path that sleeps, then writes a marker file) decide returns well before the script ends, the process outlives the event loop, and the marker appears in the working folder later; the child's output reaches neither stdout nor stderr; a command that cannot be started gives an allowance with a warning message, never an error. Test the job's lifecycle (close is safe after a failed or partial initialize) and that the factory builds a new job each time.\n\nRules: AGENT.md (Tests, Lifecycle); asyncio.run; no unittest.mock; wait with a bounded loop, not a fixed sleep; Windows, macOS and Linux. The tests are written before the code (TKT-4).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.branch.branch, class SyncBranchesHook(Hook), where Hook is of hscaffold.module.rule.hook.hook (MODULE, FAILS_CLOSED False, TIME_LIMIT_S):\n- NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0\n- __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision: always ALLOW. command None: one message holding \"the branch verdicts do not exist yet\", nothing started. Else a BranchSyncJob built by BranchSyncJobFactory is executed and the hook returns with no message; when job.started is False, one message says the branches could not be synchronised.\n\nModule hscaffold.module.rule.hook.guard.branch.job.job, class BranchSyncJob(AsyncRunnable), where AsyncRunnable is of hscaffold.core.runnable.asynchronous:\n- __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None; attribute started: bool = False\n- async initialize(self) -> None: checks nothing and starts nothing\n- async run(self) -> None: starts the command in cwd with subprocess.Popen, detached (start_new_session on POSIX, DETACHED_PROCESS and CREATE_NEW_PROCESS_GROUP on Windows), the three standard streams on DEVNULL, sets started to True and does not wait. An OSError is logged as a WARNING with its type name and leaves started False.\n- async close(self) -> None: never stops the child\n\nModule hscaffold.module.rule.hook.guard.branch.job.factory.factory, class BranchSyncJobFactory(RunnableFactory[BranchSyncJob]), where RunnableFactory is of hscaffold.core.runnable.factory.factory:\n- __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None\n- create(self) -> BranchSyncJob",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the three files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the tests fail only because the modules do not exist yet.",
    "interface": "Module hscaffold.module.rule.hook.guard.branch.branch, class SyncBranchesHook(Hook), where Hook is of hscaffold.module.rule.hook.hook (MODULE, FAILS_CLOSED False, TIME_LIMIT_S):\n- NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0\n- __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision: always ALLOW. command None: one message holding \"the branch verdicts do not exist yet\", nothing started. Else a BranchSyncJob built by BranchSyncJobFactory is executed and the hook returns with no message; when job.started is False, one message says the branches could not be synchronised.\n\nModule hscaffold.module.rule.hook.guard.branch.job.job, class BranchSyncJob(AsyncRunnable), where AsyncRunnable is of hscaffold.core.runnable.asynchronous:\n- __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None; attribute started: bool = False\n- async initialize(self) -> None: checks nothing and starts nothing\n- async run(self) -> None: starts the command in cwd with subprocess.Popen, detached (start_new_session on POSIX, DETACHED_PROCESS and CREATE_NEW_PROCESS_GROUP on Windows), the three standard streams on DEVNULL, sets started to True and does not wait. An OSError is logged as a WARNING with its type name and leaves started False.\n- async close(self) -> None: never stops the child\n\nModule hscaffold.module.rule.hook.guard.branch.job.factory.factory, class BranchSyncJobFactory(RunnableFactory[BranchSyncJob]), where RunnableFactory is of hscaffold.core.runnable.factory.factory:\n- __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None\n- create(self) -> BranchSyncJob",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the hook mapping base of the adapters",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/hook/stand_in_mapping.py",
      "tests/extension/adapter/ai/hook/test_mapping.py"
    ],
    "brief": "Write the tests of the base class that translates between an AI coding tool and the hooks ([I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). Use a StandInHookMapping in its own file, with some hooks wired and the others lacking; the four real mappings are tested elsewhere.\n\nCover: hook_events covers every hook name; a hook neither wired nor lacking is an error of the class, shown by a KeyError-free test of the stand-in only; hook_lacks lists the lacks and the status line's; read_event for each kind; the paths (relative to cwd, POSIX, one outside cwd dropped after a write and kept before a write); a command given as a list of words; each unreadable text, object and missing key raising SEAdapterHookEventUnreadable; SHELL_EVENTS_ONLY False giving a command of None; no value of the event in the logs (caplog); write_decision for the three verdicts; hook_mapping() of the existing StubAiToolAdapter is None.\n\nRules: AGENT.md (Tests); no unittest.mock. The tests are written before the code (TKT-4).\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.hook (the file src/hscaffold/extension/adapter/ai/hook.py), which imports hscaffold.core and hscaffold.model only, class HookMapping(ABC):\n- CONTRACT_VERSION: ClassVar[str] = \"1\"; REFUSAL_CODE: ClassVar[int] = 2\n- TOOL_ID: ClassVar[str], set by each mapping\n- WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]], the tool's event and matcher of each hook\n- LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] = {}, the replacement and message of each hook the tool has no event for\n- STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = None, the replacement and message when the tool has no status line\n- SHELL_EVENTS_ONLY: ClassVar[bool] = True, False when the event of guard-git also comes for tools that are no shell\n- __init__(self, logger: Optional[Logger] = None) -> None\n- _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]: the object under tool_input, {} when absent\n- _cwd(self, data: Dict[str, JsonValue]) -> Optional[str]: the string under cwd\n- hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]]: one entry per HookName, in the order of the enum\n- hook_lacks(self) -> List[Lack]: the lacks of hook_events, then the status line's, each with capability AdapterCapability.HOOKS\n- read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent\n- write_decision(self, decision: HookDecision) -> HookAnswer: exit_code 0 for ALLOW and REFUSAL_CODE for REFUSE and REPORT, stderr the messages each ended by a new line, stdout empty\n\nread_event sets tool to TOOL_ID, agent_id from agent_id, tool_name from tool_name, command from command of _input (a list of strings joined with shlex.join), paths from file_path or notebook_path of _input, relative to cwd in POSIX form. A path outside cwd is dropped for format-edited, and kept for guard-ownership with its parent folders, or absolute when it is on another drive. It raises SEAdapterHookEventUnreadable (hscaffold.model.extension.adapter.ai.exception) after an ERROR log that names no value, when the text is not JSON or not an object, when there is no cwd, when guard-git has no command and SHELL_EVENTS_ONLY is True, when guard-ownership has no path, and when guard-role has no tool_name.\n\nModule hscaffold.extension.adapter.ai.tool, class AiToolAdapter, plus: hook_mapping(self) -> Optional[HookMapping], returning None by default.\n\nImported models: HookWiring(event, matcher) of hscaffold.model.extension.adapter.ai.hook.wiring.wiring, HookAnswer(exit_code, stdout, stderr) of hscaffold.model.extension.adapter.ai.hook.answer.answer, Lack(capability, replacement, message) of hscaffold.model.extension.adapter.ai.lack.lack, HookEvent, HookDecision(verdict, messages) and the enums of hscaffold.model.module.rule.hook.",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the two files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the tests fail only because the module does not exist yet.",
    "interface": "Module hscaffold.extension.adapter.ai.hook (the file src/hscaffold/extension/adapter/ai/hook.py), which imports hscaffold.core and hscaffold.model only, class HookMapping(ABC):\n- CONTRACT_VERSION: ClassVar[str] = \"1\"; REFUSAL_CODE: ClassVar[int] = 2\n- TOOL_ID: ClassVar[str], set by each mapping\n- WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]], the tool's event and matcher of each hook\n- LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] = {}, the replacement and message of each hook the tool has no event for\n- STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = None, the replacement and message when the tool has no status line\n- SHELL_EVENTS_ONLY: ClassVar[bool] = True, False when the event of guard-git also comes for tools that are no shell\n- __init__(self, logger: Optional[Logger] = None) -> None\n- _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]: the object under tool_input, {} when absent\n- _cwd(self, data: Dict[str, JsonValue]) -> Optional[str]: the string under cwd\n- hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]]: one entry per HookName, in the order of the enum\n- hook_lacks(self) -> List[Lack]: the lacks of hook_events, then the status line's, each with capability AdapterCapability.HOOKS\n- read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent\n- write_decision(self, decision: HookDecision) -> HookAnswer: exit_code 0 for ALLOW and REFUSAL_CODE for REFUSE and REPORT, stderr the messages each ended by a new line, stdout empty\n\nread_event sets tool to TOOL_ID, agent_id from agent_id, tool_name from tool_name, command from command of _input (a list of strings joined with shlex.join), paths from file_path or notebook_path of _input, relative to cwd in POSIX form. A path outside cwd is dropped for format-edited, and kept for guard-ownership with its parent folders, or absolute when it is on another drive. It raises SEAdapterHookEventUnreadable (hscaffold.model.extension.adapter.ai.exception) after an ERROR log that names no value, when the text is not JSON or not an object, when there is no cwd, when guard-git has no command and SHELL_EVENTS_ONLY is True, when guard-ownership has no path, and when guard-role has no tool_name.\n\nModule hscaffold.extension.adapter.ai.tool, class AiToolAdapter, plus: hook_mapping(self) -> Optional[HookMapping], returning None by default.\n\nImported models: HookWiring(event, matcher) of hscaffold.model.extension.adapter.ai.hook.wiring.wiring, HookAnswer(exit_code, stdout, stderr) of hscaffold.model.extension.adapter.ai.hook.answer.answer, Lack(capability, replacement, message) of hscaffold.model.extension.adapter.ai.lack.lack, HookEvent, HookDecision(verdict, messages) and the enums of hscaffold.model.module.rule.hook.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Contract tests of the hooks for every adapter",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/hook/contract.py",
      "tests/contract/hook/conftest.py",
      "tests/contract/hook/recording/claude-code.json",
      "tests/contract/hook/recording/codex.json",
      "tests/contract/hook/recording/gemini.json",
      "tests/contract/hook/recording/cursor.json",
      "tests/contract/hook/test_event.py",
      "tests/contract/hook/test_answer.py",
      "tests/contract/hook/test_wiring.py",
      "tests/contract/hook/flow/test_broken.py",
      "tests/contract/hook/flow/test_secret.py"
    ],
    "brief": "Write the five contract tests of [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), which every adapter with a hook mapping passes on Windows, macOS and Linux ([platforms](docs/specs/05-non-functional/platforms.md), [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md)). This is acceptance criteria 5 and 8.\n\nDiscover the adapters through hscaffold.extension.registry.registry.Registry and RegistryKind.AI_TOOL, keep those whose hook_mapping() is not None, parametrise with the adapter's id as the test id (so that -k gemini runs one tool), and check that claude-code, codex, gemini and cursor are all among them. Put the shared checks in contract.py, as tests/contract/ai/contract.py does.\n\n1. test_event.py: each recorded event is read into the same HookEvent whatever the tool, but for the tool's id. A recording maps each wired hook name to the event in the tool's own shape, with a placeholder the test replaces by the real working folder. Record only the shapes the interface below states.\n2. test_answer.py: a refusal gives the blocking answer with the rule and the allowed way in the message; an allowance exits 0.\n3. flow/test_broken.py: through HookFlow, a broken event (not JSON, not an object, no cwd) is refused by each guard, which says the event could not be read, and allowed with a warning by the other hooks.\n4. test_wiring.py: every hook of the catalogue is wired or lacking with a replacement; each wired hook is in the tool's shipped template under src/hscaffold/conf/templates/adapter/ai/ at the event and matcher it names, with its command; no template calls a hook the mapping lacks; no template calls a name outside the catalogue.\n5. flow/test_secret.py: a credential planted in the environment and in the event is in no output and no log.\n\nRules: AGENT.md (Tests), at most five Python files per folder but conftest.py, kebab-case recordings, no unittest.mock. The tests are written before the code (TKT-4).\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.hook, class HookMapping(ABC):\n- CONTRACT_VERSION: ClassVar[str] = \"1\"; REFUSAL_CODE: ClassVar[int] = 2; TOOL_ID: ClassVar[str]\n- WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]] (event, matcher); LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] (replacement, message); STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = None; SHELL_EVENTS_ONLY: ClassVar[bool] = True\n- __init__(self, logger: Optional[Logger] = None) -> None\n- _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]; _cwd(self, data: Dict[str, JsonValue]) -> Optional[str]\n- hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]]; hook_lacks(self) -> List[Lack]\n- read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable\n- write_decision(self, decision: HookDecision) -> HookAnswer: exit_code 0 for ALLOW, 2 for REFUSE and REPORT; stderr the messages, each ended by a new line; stdout empty\nAiToolAdapter.hook_mapping(self) -> Optional[HookMapping], None by default.\n\nThe four mappings, each returned by hook_mapping() of its adapter. The base event is a JSON object with cwd, tool_name, tool_input (command, file_path or notebook_path) and an optional agent_id.\n- hscaffold.extension.adapter.ai.claude.hook.mapping.ClaudeCodeHookMapping, TOOL_ID claude-code: guard-git (PreToolUse, Bash); guard-ownership (PreToolUse, Edit|Write|MultiEdit|NotebookEdit); format-edited (PostToolUse, Write|Edit); check-touched (SubagentStop, None); sync-branches (SessionStart, None); guard-role (PreToolUse, *), in the CI settings only. No lack.\n- hscaffold.extension.adapter.ai.codex.hook.mapping.CodexHookMapping, TOOL_ID codex, SHELL_EVENTS_ONLY False: guard-git (PreToolUse, None); format-edited (PostToolUse, None). The other four hooks and the status line are lacks.\n- hscaffold.extension.adapter.ai.gemini.hook.mapping.GeminiHookMapping, TOOL_ID gemini: guard-git (BeforeTool, run_shell_command); guard-ownership (BeforeTool, write_file|replace); format-edited (AfterTool, write_file|replace). The other three hooks and the status line are lacks.\n- hscaffold.extension.adapter.ai.cursor.hook.mapping.CursorHookMapping, TOOL_ID cursor: guard-git (beforeShellExecution, None); format-edited (afterFileEdit, None); check-touched (stop, None). The other three hooks and the status line are lacks. Its event holds command, file_path and cwd at the top level; without cwd, the first of workspace_roots is the working folder.\nThe commands of the templates are hscaffold hook <name>, followed by --tool codex, --tool gemini or --tool cursor for those three tools and by --mode ci for guard-role.\n\nModule hscaffold.module.rule.hook.flow, class HookFlow: __init__(self, hooks: Optional[List[Hook]] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, tools: Optional[HookToolLookup] = None, logger: Optional[Logger] = None); answer(self, name: Optional[str], show_list: bool, tool: str, mode: HookMode) -> ExitCode. Given an unreadable event, a guard writes a message holding \"could not be read\" on err and returns ExitCode.USAGE (2); another hook logs a WARNING and returns ExitCode.SUCCESS.",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the Python files, python -m py_compile accepts them, each recording is valid JSON, uv run pytest tests/convention -n 2 passes, and the tests fail only because the modules do not exist yet.",
    "interface": "Module hscaffold.extension.adapter.ai.hook, class HookMapping(ABC):\n- CONTRACT_VERSION: ClassVar[str] = \"1\"; REFUSAL_CODE: ClassVar[int] = 2; TOOL_ID: ClassVar[str]\n- WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]] (event, matcher); LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] (replacement, message); STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = None; SHELL_EVENTS_ONLY: ClassVar[bool] = True\n- __init__(self, logger: Optional[Logger] = None) -> None\n- _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]; _cwd(self, data: Dict[str, JsonValue]) -> Optional[str]\n- hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]]; hook_lacks(self) -> List[Lack]\n- read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable\n- write_decision(self, decision: HookDecision) -> HookAnswer: exit_code 0 for ALLOW, 2 for REFUSE and REPORT; stderr the messages, each ended by a new line; stdout empty\nAiToolAdapter.hook_mapping(self) -> Optional[HookMapping], None by default.\n\nThe four mappings, each returned by hook_mapping() of its adapter. The base event is a JSON object with cwd, tool_name, tool_input (command, file_path or notebook_path) and an optional agent_id.\n- hscaffold.extension.adapter.ai.claude.hook.mapping.ClaudeCodeHookMapping, TOOL_ID claude-code: guard-git (PreToolUse, Bash); guard-ownership (PreToolUse, Edit|Write|MultiEdit|NotebookEdit); format-edited (PostToolUse, Write|Edit); check-touched (SubagentStop, None); sync-branches (SessionStart, None); guard-role (PreToolUse, *), in the CI settings only. No lack.\n- hscaffold.extension.adapter.ai.codex.hook.mapping.CodexHookMapping, TOOL_ID codex, SHELL_EVENTS_ONLY False: guard-git (PreToolUse, None); format-edited (PostToolUse, None). The other four hooks and the status line are lacks.\n- hscaffold.extension.adapter.ai.gemini.hook.mapping.GeminiHookMapping, TOOL_ID gemini: guard-git (BeforeTool, run_shell_command); guard-ownership (BeforeTool, write_file|replace); format-edited (AfterTool, write_file|replace). The other three hooks and the status line are lacks.\n- hscaffold.extension.adapter.ai.cursor.hook.mapping.CursorHookMapping, TOOL_ID cursor: guard-git (beforeShellExecution, None); format-edited (afterFileEdit, None); check-touched (stop, None). The other three hooks and the status line are lacks. Its event holds command, file_path and cwd at the top level; without cwd, the first of workspace_roots is the working folder.\nThe commands of the templates are hscaffold hook <name>, followed by --tool codex, --tool gemini or --tool cursor for those three tools and by --mode ci for guard-role.\n\nModule hscaffold.module.rule.hook.flow, class HookFlow: __init__(self, hooks: Optional[List[Hook]] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, tools: Optional[HookToolLookup] = None, logger: Optional[Logger] = None); answer(self, name: Optional[str], show_list: bool, tool: str, mode: HookMode) -> ExitCode. Given an unreadable event, a guard writes a message holding \"could not be read\" on err and returns ExitCode.USAGE (2); another hook logs a WARNING and returns ExitCode.SUCCESS.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests of the hooks in each tool's shipped templates",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/claude/claude/settings/test_settings.py",
      "tests/extension/adapter/ai/claude/claude/settings/test_surfaces.py",
      "tests/extension/adapter/ai/codex/test_files.py",
      "tests/extension/adapter/ai/gemini/templates/test_catalog.py",
      "tests/extension/adapter/ai/cursor/templates/test_rendering.py"
    ],
    "brief": "Update the five existing test files for the hooks each adapter now wires ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md), [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)). Read each file first, change only the expectations about hooks, and keep every other case.\n\n- test_settings.py: the local commands keep their exact text; each guard and sync-branches has a timeout of 10 and check-touched one of 300; guard-ownership has the matcher of four tools; the CI entry is the exact object of the interface; settings_problems accepts a known hook followed by options and still reports an unknown one.\n- test_surfaces.py: near line 58, the entry of guard-git is compared with its whole object, which now holds a timeout.\n- test_files.py of Codex, near line 181: guard-git and format-edited, each with its tool option, and the bare name guard gone.\n- test_catalog.py of Gemini, near line 112: the three commands with their matchers.\n- test_rendering.py of Cursor, near line 27: the exact HOOKS dictionary, for both hooks files.\n\nRules: AGENT.md (Tests). The tests are written before the templates change (TKT-4).\n\nInterface (the tests and the code meet on it): The content of the shipped templates, under src/hscaffold/conf/templates/adapter/ai/:\n- claude/settings.json: PreToolUse matcher Bash with {\"type\": \"command\", \"command\": \"hscaffold hook guard-git\", \"timeout\": 10}; PreToolUse matcher Edit|Write|MultiEdit|NotebookEdit with {\"type\": \"command\", \"command\": \"hscaffold hook guard-ownership\", \"timeout\": 10}; PostToolUse matcher Write|Edit with hscaffold hook format-edited, unchanged; SubagentStop with hscaffold hook check-touched and timeout 300; SessionStart with hscaffold hook sync-branches and timeout 10; the statusLine unchanged, command hscaffold status-line\n- claude/ci/settings.json: the only PreToolUse entry is {\"matcher\": \"*\", \"hooks\": [{\"type\": \"command\", \"command\": \"hscaffold hook guard-role --mode ci\", \"timeout\": 10}]}; the deny list unchanged\n- codex/hooks.json: {\"hooks\": {\"PreToolUse\": [{\"command\": \"hscaffold hook guard-git --tool codex\"}], \"PostToolUse\": [{\"command\": \"hscaffold hook format-edited --tool codex\"}]}}\n- gemini/settings.json: BeforeTool matcher run_shell_command with hscaffold hook guard-git --tool gemini; BeforeTool matcher write_file|replace with hscaffold hook guard-ownership --tool gemini; AfterTool matcher write_file|replace with hscaffold hook format-edited --tool gemini\n- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution [{\"command\": \"hscaffold hook guard-git --tool cursor\", \"failClosed\": true}], afterFileEdit [{\"command\": \"hscaffold hook format-edited --tool cursor\"}], stop [{\"command\": \"hscaffold hook check-touched --tool cursor\"}]\n\nhscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.settings_problems(self, settings: Dict[str, JsonValue]) -> List[str] compares only the first word after the prefix \"hscaffold hook \" with the known hooks; the text of a problem stays \"hook command not in the catalogue: <command>\".",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the five files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and only the changed expectations fail, because the templates are not changed yet.",
    "interface": "The content of the shipped templates, under src/hscaffold/conf/templates/adapter/ai/:\n- claude/settings.json: PreToolUse matcher Bash with {\"type\": \"command\", \"command\": \"hscaffold hook guard-git\", \"timeout\": 10}; PreToolUse matcher Edit|Write|MultiEdit|NotebookEdit with {\"type\": \"command\", \"command\": \"hscaffold hook guard-ownership\", \"timeout\": 10}; PostToolUse matcher Write|Edit with hscaffold hook format-edited, unchanged; SubagentStop with hscaffold hook check-touched and timeout 300; SessionStart with hscaffold hook sync-branches and timeout 10; the statusLine unchanged, command hscaffold status-line\n- claude/ci/settings.json: the only PreToolUse entry is {\"matcher\": \"*\", \"hooks\": [{\"type\": \"command\", \"command\": \"hscaffold hook guard-role --mode ci\", \"timeout\": 10}]}; the deny list unchanged\n- codex/hooks.json: {\"hooks\": {\"PreToolUse\": [{\"command\": \"hscaffold hook guard-git --tool codex\"}], \"PostToolUse\": [{\"command\": \"hscaffold hook format-edited --tool codex\"}]}}\n- gemini/settings.json: BeforeTool matcher run_shell_command with hscaffold hook guard-git --tool gemini; BeforeTool matcher write_file|replace with hscaffold hook guard-ownership --tool gemini; AfterTool matcher write_file|replace with hscaffold hook format-edited --tool gemini\n- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution [{\"command\": \"hscaffold hook guard-git --tool cursor\", \"failClosed\": true}], afterFileEdit [{\"command\": \"hscaffold hook format-edited --tool cursor\"}], stop [{\"command\": \"hscaffold hook check-touched --tool cursor\"}]\n\nhscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.settings_problems(self, settings: Dict[str, JsonValue]) -> List[str] compares only the first word after the prefix \"hscaffold hook \" with the known hooks; the text of a problem stays \"hook command not in the catalogue: <command>\".",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests of the hook flow, the tool lookup, the errors and the command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/test_flow.py",
      "tests/module/rule/hook/test_event.py",
      "tests/module/rule/hook/stand_in_hook.py",
      "tests/module/rule/hook/tool/test_tool.py",
      "tests/module/rule/hook/exception/test_hook_errors.py",
      "tests/command/rule/test_hook.py"
    ],
    "brief": "Update the tests of hscaffold hook for the whole catalogue and for one mapping per tool ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [BR-F7-03](docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)). Read the existing files first and keep every case that still holds. Acceptance criteria 1, 5 and 6 are seen here from the command.\n\nCover: the six names; an unreadable event with a hook that fails closed (code 2, the message says the event could not be read) and with one that fails open (code 0, a WARNING); the same two cases for a hook that runs past its time limit, with a short limit on the stand-in; each hook switched off by its own module (rules, tickets, board), also on an unreadable event; an unusable harness.yaml giving the defaults; the answer written as the tool's mapping gives it; the list with no harness.yaml, then with one naming claude-code, codex and antigravity; the lookup of each id, of the older name claude and of an unknown tool; the new timeout error. From the command: guard-git refusing a push with exit code 2 and the rule in the output, guard-role refusing with --mode ci, --mode refusing another value, and the default tool.\n\nExtend StandInHook with keyword arguments fails_closed, time_limit_s, delay_s and module, kept compatible with its present use. Run the command in tmp_path with monkeypatch.chdir.\n\nRules: AGENT.md (Tests); no unittest.mock. The tests are written before the code (TKT-4).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.flow, class HookFlow:\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- __init__(self, hooks: Optional[List[Hook]] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, tools: Optional[HookToolLookup] = None, logger: Optional[Logger] = None) -> None; the default hooks are FormatEditedHook, CheckTouchedHook, GuardGitHook, GuardOwnershipHook, GuardRoleHook and SyncBranchesHook\n- names(self) -> List[str], sorted\n- read_event(self, name: HookName, raw: str, tool: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: the mapping's read_event, its SEAdapterHookEventUnreadable turned into SEHookEventUnreadableError(cause, action) with the cause kept\n- answer(self, name: Optional[str], show_list: bool, tool: str, mode: HookMode) -> ExitCode\n\nanswer: an unknown or missing name raises SEHookUnknownError naming the known hooks. The module of the hook (Hook.MODULE: rules, tickets or board) is looked up in modules of the harness.yaml of the event's cwd, or of the current folder when the event is unreadable; a module that is off gives SUCCESS and runs nothing; an unusable file gives the defaults. decide runs under Hook.TIME_LIMIT_S when it is set; past it, SEHookTimeoutError is handled like an unreadable event. For these two errors, a hook with FAILS_CLOSED True refuses with REFUSE and a message holding \"could not be read\" or \"ran past its limit\", naming the hook and REQ-T13-02; another hook logs a WARNING and returns SUCCESS. The decision goes through the mapping's write_decision: its stderr is written to err, its stdout to out, and its exit code is returned.\n\nThe list writes one line per hook, sorted: \"<name>  <module>\", followed, when the current folder has a readable harness.yaml, for each tool of ai-tools in order, by \"  <tool id>: <event>\", or \"  <tool id>: not available, <replacement>\" for a lack, or \"  <tool id>: not available\" for a tool with no mapping. Then one line \"status-line  <tool id>: not available, <replacement>\" for each tool with a STATUS_LINE_LACK.\n\nModule hscaffold.module.rule.hook.tool.tool, class HookToolLookup:\n- DEFAULT_TOOL: ClassVar[str] = \"claude-code\"; ALIASES: ClassVar[Dict[str, str]] = {\"claude\": \"claude-code\"}\n- __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None\n- find(self, tool_id: str) -> Optional[HookMapping]: the mapping of the tool, None for an unknown tool or one with no mapping\n- mapping(self, tool_id: str) -> HookMapping: find, else Claude Code's with a WARNING\n\nModule hscaffold.module.rule.hook.exception also re-exports SEHookTimeoutError(SEHookError), taking (cause: str, action: str), EXIT_CODE ExitCode.USAGE.\n\nModule hscaffold.command.rule.hook, class HookCommand(LifecycleCommand): hook(self, ctx: typer.Context, name: Optional[HookName] = None, show_list: bool = False, tool: str = \"claude-code\", mode: HookMode = HookMode.LOCAL) -> None, with the options --list, --tool and --mode (local or ci, another value refused by Typer with exit code 2).",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the six files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the changed cases fail only because the code is not written yet.",
    "interface": "Module hscaffold.module.rule.hook.flow, class HookFlow:\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- __init__(self, hooks: Optional[List[Hook]] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, tools: Optional[HookToolLookup] = None, logger: Optional[Logger] = None) -> None; the default hooks are FormatEditedHook, CheckTouchedHook, GuardGitHook, GuardOwnershipHook, GuardRoleHook and SyncBranchesHook\n- names(self) -> List[str], sorted\n- read_event(self, name: HookName, raw: str, tool: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: the mapping's read_event, its SEAdapterHookEventUnreadable turned into SEHookEventUnreadableError(cause, action) with the cause kept\n- answer(self, name: Optional[str], show_list: bool, tool: str, mode: HookMode) -> ExitCode\n\nanswer: an unknown or missing name raises SEHookUnknownError naming the known hooks. The module of the hook (Hook.MODULE: rules, tickets or board) is looked up in modules of the harness.yaml of the event's cwd, or of the current folder when the event is unreadable; a module that is off gives SUCCESS and runs nothing; an unusable file gives the defaults. decide runs under Hook.TIME_LIMIT_S when it is set; past it, SEHookTimeoutError is handled like an unreadable event. For these two errors, a hook with FAILS_CLOSED True refuses with REFUSE and a message holding \"could not be read\" or \"ran past its limit\", naming the hook and REQ-T13-02; another hook logs a WARNING and returns SUCCESS. The decision goes through the mapping's write_decision: its stderr is written to err, its stdout to out, and its exit code is returned.\n\nThe list writes one line per hook, sorted: \"<name>  <module>\", followed, when the current folder has a readable harness.yaml, for each tool of ai-tools in order, by \"  <tool id>: <event>\", or \"  <tool id>: not available, <replacement>\" for a lack, or \"  <tool id>: not available\" for a tool with no mapping. Then one line \"status-line  <tool id>: not available, <replacement>\" for each tool with a STATUS_LINE_LACK.\n\nModule hscaffold.module.rule.hook.tool.tool, class HookToolLookup:\n- DEFAULT_TOOL: ClassVar[str] = \"claude-code\"; ALIASES: ClassVar[Dict[str, str]] = {\"claude\": \"claude-code\"}\n- __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None\n- find(self, tool_id: str) -> Optional[HookMapping]: the mapping of the tool, None for an unknown tool or one with no mapping\n- mapping(self, tool_id: str) -> HookMapping: find, else Claude Code's with a WARNING\n\nModule hscaffold.module.rule.hook.exception also re-exports SEHookTimeoutError(SEHookError), taking (cause: str, action: str), EXIT_CODE ExitCode.USAGE.\n\nModule hscaffold.command.rule.hook, class HookCommand(LifecycleCommand): hook(self, ctx: typer.Context, name: Optional[HookName] = None, show_list: bool = False, tool: str = \"claude-code\", mode: HookMode = HookMode.LOCAL) -> None, with the options --list, --tool and --mode (local or ci, another value refused by Typer with exit code 2).",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Tests of the status line",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/status/test_line.py",
      "tests/module/rule/status/board/test_board.py",
      "tests/command/rule/test_status.py"
    ],
    "brief": "Write the tests of hscaffold status-line, which shows the branch, the tickets running and the board's counts from the local state, never from the network ([REQ-T13-06](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md)). This is acceptance criterion 7. The board's counts come from the cache of the clone that [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) describes.\n\nCover: the branch of a real repository made in tmp_path with git, a detached head, a folder outside Git; two tickets running and one finished, with journals written through hscaffold.engine.orchestrator.run.journal.journal.JournalRecorder; a damaged journal skipped; the counts of a cache with epics, phases and tickets; no cache, a damaged cache, an empty board; the state read from a linked worktree; exactly one line on the output; plain output holding ASCII only, and rich output holding the same words; the exit code always 0. For the network being cut, monkeypatch socket.socket so that any connection fails the test.\n\nFor the command: it is a LifecycleCommand named status-line, registered in hscaffold with its help, it exits 0 in a folder outside Git, and it reads nothing from the standard input.\n\nRules: AGENT.md (Tests); no unittest.mock. The tests are written before the code (TKT-4).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.status.line, class StatusLine:\n- __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None, where TerminalConsole(probe=ModeProbe(environment, stdout, stdin, plain)) is of hscaffold.core.terminal.output.console.console\n- draw(self, cwd: Path) -> ExitCode: writes one line with console.write and always returns ExitCode.SUCCESS\n- the line has three segments joined by two spaces. Branch: \"branch <name>\", \"branch detached\" for a detached head, \"branch none\" outside Git. Tickets: \"running <id>, <id>\" sorted, or \"running none\". Board: \"board <state> <count>, <state> <count>\" for the states that are not zero, \"board empty\" when all are zero, \"board unknown\" when there is no readable cache. When console.probe.is_plain() is False, one icon comes before each segment; plain output is ASCII only.\n- a ticket is running when its journal, at <git common folder>/hscaffold/<ticket>/state.json and read with JournalRecorder(git_dir, ticket).journal() -> Optional[RunJournal], has a task whose state is JournalTaskState.RUNNING or HANDED_OFF. A journal that raises SEJournalUnreadable is skipped with a WARNING.\n- the branch and the common folder come from GitProcess of hscaffold.core.git.process.process (symbolic-ref and rev-parse --git-common-dir), never from the network. A failure of Git gives \"branch none\".\n\nModule hscaffold.module.rule.status.board.board, class BoardCountFile:\n- RELATIVE_PATH: ClassVar[str] = \"hscaffold/board-items.json\"\n- __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None\n- counts(self) -> Optional[Dict[str, int]]: the number of tickets in each state, with the keys backlog, ready, planned, running, in-review, done in this order, zeros included. The file is a JSON object whose items is a list of objects with kind and column; only kind ticket counts, and a column outside the six states is left out. None when the file does not exist, and None with a WARNING when it cannot be read.\n\nModule hscaffold.command.rule.status, class StatusLineCommand(LifecycleCommand): NAME: ClassVar[str] = \"status-line\"; HELP: ClassVar[str]; __init__(self, logger: Optional[Logger] = None) -> None; callback(self) -> Callable[..., None] returning the bound status_line; status_line(self, ctx: typer.Context) -> None, which leaves with StatusLine().draw(Path.cwd()). It is registered by HscaffoldCommand in hscaffold.command.hscaffold.",
    "done_when": "uv run ruff check and uv run ruff format --check pass on the three files, python -m py_compile accepts them, uv run pytest tests/convention -n 2 passes, and the tests fail only because the modules do not exist yet.",
    "interface": "Module hscaffold.module.rule.status.line, class StatusLine:\n- __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None, where TerminalConsole(probe=ModeProbe(environment, stdout, stdin, plain)) is of hscaffold.core.terminal.output.console.console\n- draw(self, cwd: Path) -> ExitCode: writes one line with console.write and always returns ExitCode.SUCCESS\n- the line has three segments joined by two spaces. Branch: \"branch <name>\", \"branch detached\" for a detached head, \"branch none\" outside Git. Tickets: \"running <id>, <id>\" sorted, or \"running none\". Board: \"board <state> <count>, <state> <count>\" for the states that are not zero, \"board empty\" when all are zero, \"board unknown\" when there is no readable cache. When console.probe.is_plain() is False, one icon comes before each segment; plain output is ASCII only.\n- a ticket is running when its journal, at <git common folder>/hscaffold/<ticket>/state.json and read with JournalRecorder(git_dir, ticket).journal() -> Optional[RunJournal], has a task whose state is JournalTaskState.RUNNING or HANDED_OFF. A journal that raises SEJournalUnreadable is skipped with a WARNING.\n- the branch and the common folder come from GitProcess of hscaffold.core.git.process.process (symbolic-ref and rev-parse --git-common-dir), never from the network. A failure of Git gives \"branch none\".\n\nModule hscaffold.module.rule.status.board.board, class BoardCountFile:\n- RELATIVE_PATH: ClassVar[str] = \"hscaffold/board-items.json\"\n- __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None\n- counts(self) -> Optional[Dict[str, int]]: the number of tickets in each state, with the keys backlog, ready, planned, running, in-review, done in this order, zeros included. The file is a JSON object whose items is a list of objects with kind and column; only kind ticket counts, and a column outside the six states is left out. None when the file does not exist, and None with a WARNING when it cannot be read.\n\nModule hscaffold.command.rule.status, class StatusLineCommand(LifecycleCommand): NAME: ClassVar[str] = \"status-line\"; HELP: ClassVar[str]; __init__(self, logger: Optional[Logger] = None) -> None; callback(self) -> Callable[..., None] returning the bound status_line; status_line(self, ctx: typer.Context) -> None, which leaves with StatusLine().draw(Path.cwd()). It is registered by HscaffoldCommand in hscaffold.command.hscaffold.",
    "wave": 1
  },
  {
    "id": "K14",
    "title": "Hook event model and its enums",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/rule/hook/enums.py",
      "src/hscaffold/model/module/rule/hook/event/event.py",
      "src/hscaffold/model/module/rule/hook/event/exception/__init__.py",
      "src/hscaffold/model/module/rule/hook/event/exception/hook_event_exceptions.py"
    ],
    "brief": "Extend the hook event model and its enums as [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md) (Data exchanged) and [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) define them, following the interface below. guard-confirm is not built by this ticket and gets no name. Keep every existing field and validator.\n\nRules: AGENT.md (Pydantic models, Data and enums, Exceptions): one before-validator per field with its own exception, no @classmethod, no logging, match/case on the enum for kind, kebab-case values, enums sorted by name with their members listed under Attributes.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.hook.enums (each enum a @unique StrEnum, enums sorted by name):\n- class HookKind: AFTER_WRITE = \"after-write\", AGENT_STOP = \"agent-stop\", BEFORE_SHELL = \"before-shell\", BEFORE_TOOL = \"before-tool\", BEFORE_WRITE = \"before-write\", SESSION_START = \"session-start\"\n- class HookMode: CI = \"ci\", LOCAL = \"local\"\n- class HookName: CHECK_TOUCHED = \"check-touched\", FORMAT_EDITED = \"format-edited\", GUARD_GIT = \"guard-git\", GUARD_OWNERSHIP = \"guard-ownership\", GUARD_ROLE = \"guard-role\", SYNC_BRANCHES = \"sync-branches\"\n- class HookVerdict: unchanged (ALLOW, REFUSE, REPORT)\n\nModule hscaffold.model.module.rule.hook.event.event, class HookEvent(BaseModel), frozen, kebab-case aliases, extra forbidden. Existing fields unchanged: name: HookName, tool: str, cwd: str, paths: List[str] = [], agent_id: Optional[str] = None. New fields:\n- mode: HookMode = HookMode.LOCAL (None gives LOCAL; a HookMode or its value; else SEHookEventInvalidMode)\n- command: Optional[str] = None (None or a non-blank string, kept unstripped; else SEHookEventInvalidCommand)\n- tool_name: Optional[str] = None (None or a non-blank string, stripped; else SEHookEventInvalidToolName)\n- @property kind(self) -> HookKind: guard-git BEFORE_SHELL, guard-ownership BEFORE_WRITE, format-edited AFTER_WRITE, check-touched AGENT_STOP, sync-branches SESSION_START, guard-role BEFORE_TOOL\n- the second argument of SEHookEventInvalidName reads \"Must be one of check-touched, format-edited, guard-git, guard-ownership, guard-role or sync-branches.\"\n\nModule hscaffold.model.module.rule.hook.event.exception re-exports, besides the existing ones, SEHookEventInvalidCommand, SEHookEventInvalidMode and SEHookEventInvalidToolName, each with the base and the (cause, action) arguments of the existing exceptions of hook_event_exceptions.py.",
    "done_when": "uv run pytest tests/model/module/rule/hook -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the four files pass.",
    "interface": "Module hscaffold.model.module.rule.hook.enums (each enum a @unique StrEnum, enums sorted by name):\n- class HookKind: AFTER_WRITE = \"after-write\", AGENT_STOP = \"agent-stop\", BEFORE_SHELL = \"before-shell\", BEFORE_TOOL = \"before-tool\", BEFORE_WRITE = \"before-write\", SESSION_START = \"session-start\"\n- class HookMode: CI = \"ci\", LOCAL = \"local\"\n- class HookName: CHECK_TOUCHED = \"check-touched\", FORMAT_EDITED = \"format-edited\", GUARD_GIT = \"guard-git\", GUARD_OWNERSHIP = \"guard-ownership\", GUARD_ROLE = \"guard-role\", SYNC_BRANCHES = \"sync-branches\"\n- class HookVerdict: unchanged (ALLOW, REFUSE, REPORT)\n\nModule hscaffold.model.module.rule.hook.event.event, class HookEvent(BaseModel), frozen, kebab-case aliases, extra forbidden. Existing fields unchanged: name: HookName, tool: str, cwd: str, paths: List[str] = [], agent_id: Optional[str] = None. New fields:\n- mode: HookMode = HookMode.LOCAL (None gives LOCAL; a HookMode or its value; else SEHookEventInvalidMode)\n- command: Optional[str] = None (None or a non-blank string, kept unstripped; else SEHookEventInvalidCommand)\n- tool_name: Optional[str] = None (None or a non-blank string, stripped; else SEHookEventInvalidToolName)\n- @property kind(self) -> HookKind: guard-git BEFORE_SHELL, guard-ownership BEFORE_WRITE, format-edited AFTER_WRITE, check-touched AGENT_STOP, sync-branches SESSION_START, guard-role BEFORE_TOOL\n- the second argument of SEHookEventInvalidName reads \"Must be one of check-touched, format-edited, guard-git, guard-ownership, guard-role or sync-branches.\"\n\nModule hscaffold.model.module.rule.hook.event.exception re-exports, besides the existing ones, SEHookEventInvalidCommand, SEHookEventInvalidMode and SEHookEventInvalidToolName, each with the base and the (cause, action) arguments of the existing exceptions of hook_event_exceptions.py.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Hook wiring and answer models, and the adapter error",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/extension/adapter/ai/hook/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/hook/wiring/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/hook/wiring/wiring.py",
      "src/hscaffold/model/extension/adapter/ai/hook/wiring/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/hook/wiring/exception/hook_wiring_exceptions.py",
      "src/hscaffold/model/extension/adapter/ai/hook/answer/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/hook/answer/answer.py",
      "src/hscaffold/model/extension/adapter/ai/hook/answer/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/hook/answer/exception/hook_answer_exceptions.py",
      "src/hscaffold/model/extension/adapter/ai/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/exception/adapter_errors.py"
    ],
    "brief": "Write the two models an adapter exchanges in [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md) (hook_events and write_decision), and the error of an event an adapter cannot read, following the interface below. Take src/hscaffold/model/extension/adapter/ai/lack/lack.py and its exception folder as the pattern. The new error goes in adapter_errors.py in alphabetical order and in the sorted __all__.\n\nRules: AGENT.md (Pydantic models, Exceptions, File shape): one before-validator per field with its own exception, a bool refused where a number is expected, no @classmethod, no logging, each new folder with its __init__.py.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.adapter.ai.hook.wiring.wiring, class HookWiring(BaseModel), frozen, extra forbidden, defaults validated:\n- event: str (required, stripped, not blank; else SEHookWiringInvalidEvent)\n- matcher: Optional[str] = None (None or a non-blank string, stripped; else SEHookWiringInvalidMatcher)\nModule hscaffold.model.extension.adapter.ai.hook.wiring.exception re-exports SEInvalidHookWiringException (base, a SEInvalidModelException), SEHookWiringInvalidEvent and SEHookWiringInvalidMatcher, from hook_wiring_exceptions.py.\n\nModule hscaffold.model.extension.adapter.ai.hook.answer.answer, class HookAnswer(BaseModel), frozen, extra forbidden, defaults validated, ClassVars EXIT_CODE_MIN = 0 and EXIT_CODE_MAX = 255:\n- exit_code: int = 0 (None gives 0; a bool, another type or a value out of bounds raises SEHookAnswerInvalidExitCode)\n- stdout: str = \"\" (None gives \"\"; another type raises SEHookAnswerInvalidStdout)\n- stderr: str = \"\" (None gives \"\"; another type raises SEHookAnswerInvalidStderr)\nModule hscaffold.model.extension.adapter.ai.hook.answer.exception re-exports SEInvalidHookAnswerException (base, a SEInvalidModelException), SEHookAnswerInvalidExitCode, SEHookAnswerInvalidStderr and SEHookAnswerInvalidStdout, from hook_answer_exceptions.py.\nEvery exception takes (cause: str, action: str), as the other model exceptions of hscaffold.model do.\n\nModule hscaffold.model.extension.adapter.ai.exception also re-exports class SEAdapterHookEventUnreadable(SEAdapterError), constructed as SEAdapterHookEventUnreadable(adapter_id: str, cause: str, action: str), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.",
    "done_when": "uv run pytest tests/model/extension/adapter/ai/hook tests/model/extension/adapter/ai/exception -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.",
    "interface": "Module hscaffold.model.extension.adapter.ai.hook.wiring.wiring, class HookWiring(BaseModel), frozen, extra forbidden, defaults validated:\n- event: str (required, stripped, not blank; else SEHookWiringInvalidEvent)\n- matcher: Optional[str] = None (None or a non-blank string, stripped; else SEHookWiringInvalidMatcher)\nModule hscaffold.model.extension.adapter.ai.hook.wiring.exception re-exports SEInvalidHookWiringException (base, a SEInvalidModelException), SEHookWiringInvalidEvent and SEHookWiringInvalidMatcher, from hook_wiring_exceptions.py.\n\nModule hscaffold.model.extension.adapter.ai.hook.answer.answer, class HookAnswer(BaseModel), frozen, extra forbidden, defaults validated, ClassVars EXIT_CODE_MIN = 0 and EXIT_CODE_MAX = 255:\n- exit_code: int = 0 (None gives 0; a bool, another type or a value out of bounds raises SEHookAnswerInvalidExitCode)\n- stdout: str = \"\" (None gives \"\"; another type raises SEHookAnswerInvalidStdout)\n- stderr: str = \"\" (None gives \"\"; another type raises SEHookAnswerInvalidStderr)\nModule hscaffold.model.extension.adapter.ai.hook.answer.exception re-exports SEInvalidHookAnswerException (base, a SEInvalidModelException), SEHookAnswerInvalidExitCode, SEHookAnswerInvalidStderr and SEHookAnswerInvalidStdout, from hook_answer_exceptions.py.\nEvery exception takes (cause: str, action: str), as the other model exceptions of hscaffold.model do.\n\nModule hscaffold.model.extension.adapter.ai.exception also re-exports class SEAdapterHookEventUnreadable(SEAdapterError), constructed as SEAdapterHookEventUnreadable(adapter_id: str, cause: str, action: str), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "Tools of each CI agent role in the configuration",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/core/config/orchestrator/config.py",
      "src/hscaffold/model/core/config/orchestrator/exception/__init__.py",
      "src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py",
      "src/hscaffold/model/core/config/harness/config/config.py"
    ],
    "brief": "Add the tools of each CI agent role to the orchestrator section, and let harness.yaml hold that section, which guard-role reads ([REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)), following the interface below. HarnessConfig does not read the orchestrator section today: add it as validate_rules and the rules field do, as the last field, absent unless the file writes it. Change nothing else: the limits of the section keep their present use.\n\nRules: AGENT.md (Pydantic models, Exceptions): one before-validator per field with its own exception, None giving the default, no @classmethod, no logging, the Attributes of both docstrings updated.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.orchestrator.config, class OrchestratorConfig(HarnessSection), existing fields unchanged, plus:\n- ci_roles: Optional[Dict[str, List[str]]] = None, key ci-roles in the file. None stays None. Otherwise a non-empty mapping of a role to its list of tools. A role is kebab-case (lower-case letters, digits and single hyphens). A list holds at least one entry. An entry, stripped, is either a tool name as the AI coding tool sends it (Read), or Tool(command prefix), such as Bash(git status), with a non-blank prefix and a closing bracket. Anything else raises SEOrchestratorConfigInvalidCiRoles.\nModule hscaffold.model.core.config.orchestrator.exception also re-exports SEOrchestratorConfigInvalidCiRoles, with the base and the (cause: str, action: str) arguments of the section's other exceptions.\n\nModule hscaffold.model.core.config.harness.config.config, class HarnessConfig(HarnessSection), existing fields unchanged, plus as its last field:\n- orchestrator: Optional[OrchestratorConfig] = None, with a validator validate_orchestrator that leaves None as None and leaves the section to OrchestratorConfig, as validate_rules does for the rules.",
    "done_when": "uv run pytest tests/model/core/config -n 2, uv run pytest tests/core/config -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the four files pass.",
    "interface": "Module hscaffold.model.core.config.orchestrator.config, class OrchestratorConfig(HarnessSection), existing fields unchanged, plus:\n- ci_roles: Optional[Dict[str, List[str]]] = None, key ci-roles in the file. None stays None. Otherwise a non-empty mapping of a role to its list of tools. A role is kebab-case (lower-case letters, digits and single hyphens). A list holds at least one entry. An entry, stripped, is either a tool name as the AI coding tool sends it (Read), or Tool(command prefix), such as Bash(git status), with a non-blank prefix and a closing bracket. Anything else raises SEOrchestratorConfigInvalidCiRoles.\nModule hscaffold.model.core.config.orchestrator.exception also re-exports SEOrchestratorConfigInvalidCiRoles, with the base and the (cause: str, action: str) arguments of the section's other exceptions.\n\nModule hscaffold.model.core.config.harness.config.config, class HarnessConfig(HarnessSection), existing fields unchanged, plus as its last field:\n- orchestrator: Optional[OrchestratorConfig] = None, with a validator validate_orchestrator that leaves None as None and leaves the section to OrchestratorConfig, as validate_rules does for the rules.",
    "wave": 2
  },
  {
    "id": "K28",
    "title": "Status line and its command",
    "agent": "implementer",
    "depends_on": [
      "K13"
    ],
    "files": [
      "src/hscaffold/module/rule/status/__init__.py",
      "src/hscaffold/module/rule/status/line.py",
      "src/hscaffold/module/rule/status/board/__init__.py",
      "src/hscaffold/module/rule/status/board/board.py",
      "src/hscaffold/command/rule/status.py",
      "src/hscaffold/command/hscaffold.py"
    ],
    "brief": "Write hscaffold status-line, following the interface below: one line with the branch, the tickets running and the board's counts, from the local state and never from the network ([REQ-T13-06](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md), [E-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)). The board's cache is written by P6 and may be absent: the line then says the board is unknown.\n\nRegister the command in hscaffold.py as HookCommand().register(app) is. Read the states from TicketState and BoardItemKind of hscaffold.model.extension.adapter.pm.enums. Run the Git calls with asyncio.run inside draw. The status line never fails: every failure is a WARNING and a word on the line. It does not read the standard input.\n\nRules: AGENT.md (Logging, Docstrings, the command rules at the top): a command class holds no logic, nothing uses print, own loggers, files opened with encoding utf-8.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.status.line, class StatusLine:\n- __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None, where TerminalConsole(probe=ModeProbe(environment, stdout, stdin, plain)) is of hscaffold.core.terminal.output.console.console\n- draw(self, cwd: Path) -> ExitCode: writes one line with console.write and always returns ExitCode.SUCCESS\n- the line has three segments joined by two spaces. Branch: \"branch <name>\", \"branch detached\" for a detached head, \"branch none\" outside Git. Tickets: \"running <id>, <id>\" sorted, or \"running none\". Board: \"board <state> <count>, <state> <count>\" for the states that are not zero, \"board empty\" when all are zero, \"board unknown\" when there is no readable cache. When console.probe.is_plain() is False, one icon comes before each segment; plain output is ASCII only.\n- a ticket is running when its journal, at <git common folder>/hscaffold/<ticket>/state.json and read with JournalRecorder(git_dir, ticket).journal() -> Optional[RunJournal], has a task whose state is JournalTaskState.RUNNING or HANDED_OFF. A journal that raises SEJournalUnreadable is skipped with a WARNING.\n- the branch and the common folder come from GitProcess of hscaffold.core.git.process.process (symbolic-ref and rev-parse --git-common-dir), never from the network. A failure of Git gives \"branch none\".\n\nModule hscaffold.module.rule.status.board.board, class BoardCountFile:\n- RELATIVE_PATH: ClassVar[str] = \"hscaffold/board-items.json\"\n- __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None\n- counts(self) -> Optional[Dict[str, int]]: the number of tickets in each state, with the keys backlog, ready, planned, running, in-review, done in this order, zeros included. The file is a JSON object whose items is a list of objects with kind and column; only kind ticket counts, and a column outside the six states is left out. None when the file does not exist, and None with a WARNING when it cannot be read.\n\nModule hscaffold.command.rule.status, class StatusLineCommand(LifecycleCommand): NAME: ClassVar[str] = \"status-line\"; HELP: ClassVar[str]; __init__(self, logger: Optional[Logger] = None) -> None; callback(self) -> Callable[..., None] returning the bound status_line; status_line(self, ctx: typer.Context) -> None, which leaves with StatusLine().draw(Path.cwd()). It is registered by HscaffoldCommand in hscaffold.command.hscaffold.",
    "done_when": "uv run pytest tests/module/rule/status tests/command/rule/test_status.py -n 2, uv run pytest tests/command/test_hscaffold.py -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.",
    "interface": "Module hscaffold.module.rule.status.line, class StatusLine:\n- __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None, where TerminalConsole(probe=ModeProbe(environment, stdout, stdin, plain)) is of hscaffold.core.terminal.output.console.console\n- draw(self, cwd: Path) -> ExitCode: writes one line with console.write and always returns ExitCode.SUCCESS\n- the line has three segments joined by two spaces. Branch: \"branch <name>\", \"branch detached\" for a detached head, \"branch none\" outside Git. Tickets: \"running <id>, <id>\" sorted, or \"running none\". Board: \"board <state> <count>, <state> <count>\" for the states that are not zero, \"board empty\" when all are zero, \"board unknown\" when there is no readable cache. When console.probe.is_plain() is False, one icon comes before each segment; plain output is ASCII only.\n- a ticket is running when its journal, at <git common folder>/hscaffold/<ticket>/state.json and read with JournalRecorder(git_dir, ticket).journal() -> Optional[RunJournal], has a task whose state is JournalTaskState.RUNNING or HANDED_OFF. A journal that raises SEJournalUnreadable is skipped with a WARNING.\n- the branch and the common folder come from GitProcess of hscaffold.core.git.process.process (symbolic-ref and rev-parse --git-common-dir), never from the network. A failure of Git gives \"branch none\".\n\nModule hscaffold.module.rule.status.board.board, class BoardCountFile:\n- RELATIVE_PATH: ClassVar[str] = \"hscaffold/board-items.json\"\n- __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None\n- counts(self) -> Optional[Dict[str, int]]: the number of tickets in each state, with the keys backlog, ready, planned, running, in-review, done in this order, zeros included. The file is a JSON object whose items is a list of objects with kind and column; only kind ticket counts, and a column outside the six states is left out. None when the file does not exist, and None with a WARNING when it cannot be read.\n\nModule hscaffold.command.rule.status, class StatusLineCommand(LifecycleCommand): NAME: ClassVar[str] = \"status-line\"; HELP: ClassVar[str]; __init__(self, logger: Optional[Logger] = None) -> None; callback(self) -> Callable[..., None] returning the bound status_line; status_line(self, ctx: typer.Context) -> None, which leaves with StatusLine().draw(Path.cwd()). It is registered by HscaffoldCommand in hscaffold.command.hscaffold.",
    "wave": 2
  },
  {
    "id": "K17",
    "title": "Hook base, guard base and shell command reader",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/hook.py",
      "src/hscaffold/module/rule/hook/guard/__init__.py",
      "src/hscaffold/module/rule/hook/guard/guard.py",
      "src/hscaffold/module/rule/hook/guard/shell/__init__.py",
      "src/hscaffold/module/rule/hook/guard/shell/shell.py"
    ],
    "brief": "Write what the guards share, following the interface below: the three class attributes on Hook, the GuardHook base, and the reader of a shell command ([REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)). The format-edited and check-touched hooks keep the defaults of Hook and are not changed.\n\nThe bootstrap harness has a working reader to port from, .claude/scripts/bootstrap_harness/hooks/shell/bash_command_reader.py: logical lines, here-documents, shlex segments. Use the standard library only. A text the reader is unsure of gives None, so that a guard refuses it.\n\nRules: AGENT.md (Logging, Docstrings, File shape): own logger and super().__init__() without it, no value of a command in a log, each new folder with its __init__.py.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.hook, class Hook(ABC), existing members unchanged (NAME: ClassVar[HookName], __init__(self, logger: Optional[Logger] = None), async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision), plus:\n- MODULE: ClassVar[str] = \"rules\" (the key of ModulesConfig that switches the hook: rules, tickets or board)\n- FAILS_CLOSED: ClassVar[bool] = False (whether an unreadable event or a timeout refuses)\n- TIME_LIMIT_S: ClassVar[Optional[float]] = None\n\nModule hscaffold.module.rule.hook.guard.guard, class GuardHook(Hook), abstract (decide stays abstract):\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"; FAILS_CLOSED = True; TIME_LIMIT_S = 9.0\n- __init__(self, logger: Optional[Logger] = None) -> None\n- _refusal(self, what: str, rule: str, allowed: str) -> HookDecision: verdict REFUSE, messages [what, f\"Rule: {rule}\", f\"Allowed: {allowed}\"], logged at INFO without the command or a path's content\n- _allowed(self, messages: Optional[List[str]] = None) -> HookDecision: verdict ALLOW with the messages\n- _project_root(self, cwd: str) -> Path: the nearest folder from cwd upwards that holds harness.yaml, else Path(cwd)\n\nModule hscaffold.module.rule.hook.guard.shell.shell, class ShellCommandReader:\n- __init__(self, logger: Optional[Logger] = None) -> None\n- commands(self, text: str) -> Optional[List[List[str]]]: each simple command as its list of words, in order; None when the text cannot be read (an unbalanced quote, an unclosed here-document or substitution). Leading NAME=value settings stay as the first words of their command. The text given to bash, sh or zsh with -c (or -lc) is read in turn, in place of the wrapper. The wrappers env, command, exec, nohup, time and sudo are dropped, the settings given to env kept. Commands inside $( ), backquotes and ( ) are read too. The text of a command is never logged.",
    "done_when": "uv run pytest tests/module/rule/hook/guard/test_guard.py tests/module/rule/hook/guard/shell -n 2, uv run pytest tests/module/rule/hook/format tests/module/rule/hook/check -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.",
    "interface": "Module hscaffold.module.rule.hook.hook, class Hook(ABC), existing members unchanged (NAME: ClassVar[HookName], __init__(self, logger: Optional[Logger] = None), async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision), plus:\n- MODULE: ClassVar[str] = \"rules\" (the key of ModulesConfig that switches the hook: rules, tickets or board)\n- FAILS_CLOSED: ClassVar[bool] = False (whether an unreadable event or a timeout refuses)\n- TIME_LIMIT_S: ClassVar[Optional[float]] = None\n\nModule hscaffold.module.rule.hook.guard.guard, class GuardHook(Hook), abstract (decide stays abstract):\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"; FAILS_CLOSED = True; TIME_LIMIT_S = 9.0\n- __init__(self, logger: Optional[Logger] = None) -> None\n- _refusal(self, what: str, rule: str, allowed: str) -> HookDecision: verdict REFUSE, messages [what, f\"Rule: {rule}\", f\"Allowed: {allowed}\"], logged at INFO without the command or a path's content\n- _allowed(self, messages: Optional[List[str]] = None) -> HookDecision: verdict ALLOW with the messages\n- _project_root(self, cwd: str) -> Path: the nearest folder from cwd upwards that holds harness.yaml, else Path(cwd)\n\nModule hscaffold.module.rule.hook.guard.shell.shell, class ShellCommandReader:\n- __init__(self, logger: Optional[Logger] = None) -> None\n- commands(self, text: str) -> Optional[List[List[str]]]: each simple command as its list of words, in order; None when the text cannot be read (an unbalanced quote, an unclosed here-document or substitution). Leading NAME=value settings stay as the first words of their command. The text given to bash, sh or zsh with -c (or -lc) is read in turn, in place of the wrapper. The wrappers env, command, exec, nohup, time and sudo are dropped, the settings given to env kept. Commands inside $( ), backquotes and ( ) are read too. The text of a command is never logged.",
    "wave": 3
  },
  {
    "id": "K22",
    "title": "Hook mapping base of the adapters",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/hook.py",
      "src/hscaffold/extension/adapter/ai/tool.py"
    ],
    "brief": "Write the base class that translates between an AI coding tool and the hooks, and give the adapter interface its hook_mapping method, following the interface below ([I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).\n\nhook_mapping goes beside rule_layout in tool.py and follows its pattern. The lacks of the hooks stay out of lacks(), because the adapter contract refuses a capability that is both declared and lacking. The reading of the edited path is today in HookFlow._edited_paths of src/hscaffold/module/rule/hook/flow.py: write the same behaviour here, without importing the module layer; the flow is changed by another task. The folder holds five Python files with hook.py, which is the limit: add no other file.\n\nRules: AGENT.md (Logging, Exceptions, Docstrings): log ERROR before each raise, only the keys of an event and never a value, own logger.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.hook (the file src/hscaffold/extension/adapter/ai/hook.py), which imports hscaffold.core and hscaffold.model only, class HookMapping(ABC):\n- CONTRACT_VERSION: ClassVar[str] = \"1\"; REFUSAL_CODE: ClassVar[int] = 2\n- TOOL_ID: ClassVar[str], set by each mapping\n- WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]], the tool's event and matcher of each hook\n- LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] = {}, the replacement and message of each hook the tool has no event for\n- STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = None, the replacement and message when the tool has no status line\n- SHELL_EVENTS_ONLY: ClassVar[bool] = True, False when the event of guard-git also comes for tools that are no shell\n- __init__(self, logger: Optional[Logger] = None) -> None\n- _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]: the object under tool_input, {} when absent\n- _cwd(self, data: Dict[str, JsonValue]) -> Optional[str]: the string under cwd\n- hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]]: one entry per HookName, in the order of the enum\n- hook_lacks(self) -> List[Lack]: the lacks of hook_events, then the status line's, each with capability AdapterCapability.HOOKS\n- read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent\n- write_decision(self, decision: HookDecision) -> HookAnswer: exit_code 0 for ALLOW and REFUSAL_CODE for REFUSE and REPORT, stderr the messages each ended by a new line, stdout empty\n\nread_event sets tool to TOOL_ID, agent_id from agent_id, tool_name from tool_name, command from command of _input (a list of strings joined with shlex.join), paths from file_path or notebook_path of _input, relative to cwd in POSIX form. A path outside cwd is dropped for format-edited, and kept for guard-ownership with its parent folders, or absolute when it is on another drive. It raises SEAdapterHookEventUnreadable (hscaffold.model.extension.adapter.ai.exception) after an ERROR log that names no value, when the text is not JSON or not an object, when there is no cwd, when guard-git has no command and SHELL_EVENTS_ONLY is True, when guard-ownership has no path, and when guard-role has no tool_name.\n\nModule hscaffold.extension.adapter.ai.tool, class AiToolAdapter, plus: hook_mapping(self) -> Optional[HookMapping], returning None by default.\n\nImported models: HookWiring(event, matcher) of hscaffold.model.extension.adapter.ai.hook.wiring.wiring, HookAnswer(exit_code, stdout, stderr) of hscaffold.model.extension.adapter.ai.hook.answer.answer, Lack(capability, replacement, message) of hscaffold.model.extension.adapter.ai.lack.lack, HookEvent, HookDecision(verdict, messages) and the enums of hscaffold.model.module.rule.hook.",
    "done_when": "uv run pytest tests/extension/adapter/ai/hook tests/extension/adapter/ai/test_tool.py -n 2, uv run pytest tests/contract/ai -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the two files pass.",
    "interface": "Module hscaffold.extension.adapter.ai.hook (the file src/hscaffold/extension/adapter/ai/hook.py), which imports hscaffold.core and hscaffold.model only, class HookMapping(ABC):\n- CONTRACT_VERSION: ClassVar[str] = \"1\"; REFUSAL_CODE: ClassVar[int] = 2\n- TOOL_ID: ClassVar[str], set by each mapping\n- WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]], the tool's event and matcher of each hook\n- LACKS: ClassVar[Dict[HookName, Tuple[str, str]]] = {}, the replacement and message of each hook the tool has no event for\n- STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]] = None, the replacement and message when the tool has no status line\n- SHELL_EVENTS_ONLY: ClassVar[bool] = True, False when the event of guard-git also comes for tools that are no shell\n- __init__(self, logger: Optional[Logger] = None) -> None\n- _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue]: the object under tool_input, {} when absent\n- _cwd(self, data: Dict[str, JsonValue]) -> Optional[str]: the string under cwd\n- hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]]: one entry per HookName, in the order of the enum\n- hook_lacks(self) -> List[Lack]: the lacks of hook_events, then the status line's, each with capability AdapterCapability.HOOKS\n- read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent\n- write_decision(self, decision: HookDecision) -> HookAnswer: exit_code 0 for ALLOW and REFUSAL_CODE for REFUSE and REPORT, stderr the messages each ended by a new line, stdout empty\n\nread_event sets tool to TOOL_ID, agent_id from agent_id, tool_name from tool_name, command from command of _input (a list of strings joined with shlex.join), paths from file_path or notebook_path of _input, relative to cwd in POSIX form. A path outside cwd is dropped for format-edited, and kept for guard-ownership with its parent folders, or absolute when it is on another drive. It raises SEAdapterHookEventUnreadable (hscaffold.model.extension.adapter.ai.exception) after an ERROR log that names no value, when the text is not JSON or not an object, when there is no cwd, when guard-git has no command and SHELL_EVENTS_ONLY is True, when guard-ownership has no path, and when guard-role has no tool_name.\n\nModule hscaffold.extension.adapter.ai.tool, class AiToolAdapter, plus: hook_mapping(self) -> Optional[HookMapping], returning None by default.\n\nImported models: HookWiring(event, matcher) of hscaffold.model.extension.adapter.ai.hook.wiring.wiring, HookAnswer(exit_code, stdout, stderr) of hscaffold.model.extension.adapter.ai.hook.answer.answer, Lack(capability, replacement, message) of hscaffold.model.extension.adapter.ai.lack.lack, HookEvent, HookDecision(verdict, messages) and the enums of hscaffold.model.module.rule.hook.",
    "wave": 3
  },
  {
    "id": "K18",
    "title": "guard-git",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/guard/git/__init__.py",
      "src/hscaffold/module/rule/hook/guard/git/git.py"
    ],
    "brief": "Write guard-git, following the interface below: it refuses the Git commands that change a long-lived branch or skip its checks, and the Git writes reserved to a person ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)).\n\nRead the command with ShellCommandReader of hscaffold.module.rule.hook.guard.shell.shell, whose commands(text) gives each simple command as words, or None when unreadable. Read the branches with HarnessConfigFile().load of hscaffold.core.config.file from the project root, the defaults main and develop on SEHarnessFileError or SEInvalidHarnessConfigException, with a WARNING. The bootstrap harness has the same guard to compare with, .claude/scripts/bootstrap_harness/hooks/git_guard/git_guard.py. The guard starts no process.\n\nRules: AGENT.md (Logging, Messages, Docstrings): never log or repeat the command's text, only the verb refused; own logger. Use the exception-and-log-messages skill for the messages.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.git.git, class GuardGitHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, \"Rule: <rule>\", \"Allowed: <allowed way>\"]):\n- NAME: ClassVar[HookName] = HookName.GUARD_GIT; MODULE: ClassVar[str] = \"board\"\n- BYPASS_SETTING: ClassVar[str] = \"HSCAFFOLD_GITFLOW_BYPASS\"\n- __init__(self, logger: Optional[Logger] = None) -> None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.command and event.cwd only\n\nThe event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_GIT, tool=\"claude-code\", cwd=<folder>, command=<text>).\n\nRefused, naming REQ-T08-04: git commit, merge, rebase, reset, push, and stash but for stash list and stash show; gh pr merge, glab mr merge, gh release create.\nRefused, naming BR-F6-01: --no-verify on any git command, git commit -n, git -c core.hooksPath=<value> and git config core.hooksPath, a command that sets HSCAFFOLD_GITFLOW_BYPASS (as a prefix, through env or export); and a change of a long-lived branch: git branch -d, -D, -f, -m or -M naming it, git checkout -B, git switch -C or --force-create naming it, git update-ref on its refs/heads reference, git push naming it. When both rules apply, BR-F6-01 is named.\nThe long-lived branches are git.main_branch and git.development_branch of the harness.yaml of the project root, main and develop when it is absent or unusable.\nRefused as unreadable: a command the shell reader cannot read.\nAllowed, with no message: an event whose command is None; every other git command (status, diff, log, show, fetch, add, merge-base, stash list, stash show, branch, checkout or switch to a branch, worktree list); a command that is not git, gh or glab; a refused word inside a quoted argument of another command, such as an echo.\nThe options git takes before its verb (-C, -c, --git-dir, --work-tree, --no-pager) are seen through, and git is known by its base name, with or without .exe.",
    "done_when": "uv run pytest tests/module/rule/hook/guard/git -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.",
    "interface": "Module hscaffold.module.rule.hook.guard.git.git, class GuardGitHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, \"Rule: <rule>\", \"Allowed: <allowed way>\"]):\n- NAME: ClassVar[HookName] = HookName.GUARD_GIT; MODULE: ClassVar[str] = \"board\"\n- BYPASS_SETTING: ClassVar[str] = \"HSCAFFOLD_GITFLOW_BYPASS\"\n- __init__(self, logger: Optional[Logger] = None) -> None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.command and event.cwd only\n\nThe event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_GIT, tool=\"claude-code\", cwd=<folder>, command=<text>).\n\nRefused, naming REQ-T08-04: git commit, merge, rebase, reset, push, and stash but for stash list and stash show; gh pr merge, glab mr merge, gh release create.\nRefused, naming BR-F6-01: --no-verify on any git command, git commit -n, git -c core.hooksPath=<value> and git config core.hooksPath, a command that sets HSCAFFOLD_GITFLOW_BYPASS (as a prefix, through env or export); and a change of a long-lived branch: git branch -d, -D, -f, -m or -M naming it, git checkout -B, git switch -C or --force-create naming it, git update-ref on its refs/heads reference, git push naming it. When both rules apply, BR-F6-01 is named.\nThe long-lived branches are git.main_branch and git.development_branch of the harness.yaml of the project root, main and develop when it is absent or unusable.\nRefused as unreadable: a command the shell reader cannot read.\nAllowed, with no message: an event whose command is None; every other git command (status, diff, log, show, fetch, add, merge-base, stash list, stash show, branch, checkout or switch to a branch, worktree list); a command that is not git, gh or glab; a refused word inside a quoted argument of another command, such as an echo.\nThe options git takes before its verb (-C, -c, --git-dir, --work-tree, --no-pager) are seen through, and git is known by its base name, with or without .exe.",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "guard-ownership",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/guard/ownership/__init__.py",
      "src/hscaffold/module/rule/hook/guard/ownership/ownership.py"
    ],
    "brief": "Write guard-ownership, following the interface below: it refuses a write to a file another task of the wave owns, and allows, saying so, when there is no wave plan ([BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)).\n\nRead the plan only through TicketPlanFile, and change nothing in the ticket module, which other tickets hold. Resolve the paths without following a path that does not exist yet (the file may be about to be created), and compare them in POSIX form, whatever the case rules of the disk.\n\nRules: AGENT.md (Logging, Messages, Docstrings): own logger, DEBUG for the task found, INFO for a refusal; no process started. Use the exception-and-log-messages skill for the messages.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.ownership.ownership, class GuardOwnershipHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, \"Rule: <rule>\", \"Allowed: <allowed way>\"]):\n- NAME: ClassVar[HookName] = HookName.GUARD_OWNERSHIP; MODULE: ClassVar[str] = \"tickets\"\n- __init__(self, logger: Optional[Logger] = None) -> None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.cwd and event.paths only\n\nThe event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_OWNERSHIP, tool=\"claude-code\", cwd=<folder>, paths=<POSIX paths relative to cwd, which may start with a parent folder, or absolute ones>).\n\nThe worker worktree of a task is <parent>/.<checkout>-hscaffold/<ticket>-<task> (WorktreeFolder.SUFFIX of hscaffold.engine.orchestrator.worktree.worktree), such as T1.01-K02: the ticket and the task are the two sides of the last hyphen. The main checkout is <parent>/<checkout>, and the plan is the PLAN.md of the folder docs/tickets/<ticket> of that checkout, read with TicketPlanFile(folder).exists() and .waves() -> List[List[PlanTask]] (PlanTask.id, PlanTask.files) of hscaffold.module.ticket.plan.document.document.\n- Each path is resolved against cwd, then made relative to the worktree or to the main checkout. A path in neither is allowed.\n- A path is owned by a task when an entry of its files is the path or a folder above it.\n- A path owned by another task of the task's wave, and not by the task itself, is refused: the first message names the path and the owner's id, the rule names BR-F5-03, and the allowed way says to report the file as blocked to its owner.\n- Allowed with one message that says why: cwd in no worker worktree, no PLAN.md (\"the wave plan does not exist yet\"), a task that is not in the plan.\n- Refused: a plan that raises SETicketPlanUnreadable (hscaffold.module.ticket.exception) or SEGraphError (hscaffold.engine.orchestrator.run.graph.exception), naming BR-F5-03.",
    "done_when": "uv run pytest tests/module/rule/hook/guard/ownership -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.",
    "interface": "Module hscaffold.module.rule.hook.guard.ownership.ownership, class GuardOwnershipHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, \"Rule: <rule>\", \"Allowed: <allowed way>\"]):\n- NAME: ClassVar[HookName] = HookName.GUARD_OWNERSHIP; MODULE: ClassVar[str] = \"tickets\"\n- __init__(self, logger: Optional[Logger] = None) -> None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.cwd and event.paths only\n\nThe event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_OWNERSHIP, tool=\"claude-code\", cwd=<folder>, paths=<POSIX paths relative to cwd, which may start with a parent folder, or absolute ones>).\n\nThe worker worktree of a task is <parent>/.<checkout>-hscaffold/<ticket>-<task> (WorktreeFolder.SUFFIX of hscaffold.engine.orchestrator.worktree.worktree), such as T1.01-K02: the ticket and the task are the two sides of the last hyphen. The main checkout is <parent>/<checkout>, and the plan is the PLAN.md of the folder docs/tickets/<ticket> of that checkout, read with TicketPlanFile(folder).exists() and .waves() -> List[List[PlanTask]] (PlanTask.id, PlanTask.files) of hscaffold.module.ticket.plan.document.document.\n- Each path is resolved against cwd, then made relative to the worktree or to the main checkout. A path in neither is allowed.\n- A path is owned by a task when an entry of its files is the path or a folder above it.\n- A path owned by another task of the task's wave, and not by the task itself, is refused: the first message names the path and the owner's id, the rule names BR-F5-03, and the allowed way says to report the file as blocked to its owner.\n- Allowed with one message that says why: cwd in no worker worktree, no PLAN.md (\"the wave plan does not exist yet\"), a task that is not in the plan.\n- Refused: a plan that raises SETicketPlanUnreadable (hscaffold.module.ticket.exception) or SEGraphError (hscaffold.engine.orchestrator.run.graph.exception), naming BR-F5-03.",
    "wave": 4
  },
  {
    "id": "K20",
    "title": "guard-role",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/guard/role/__init__.py",
      "src/hscaffold/module/rule/hook/guard/role/role.py"
    ],
    "brief": "Write guard-role, following the interface below: in CI only, it refuses a tool or a command outside the agent role's list, and names the role and the tool ([REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md), [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).\n\nRead the command with ShellCommandReader of hscaffold.module.rule.hook.guard.shell.shell (commands(text) -> Optional[List[List[str]]]) and the roles with HarnessConfigFile().load of hscaffold.core.config.file from the project root; a SEHarnessFileError or a SEInvalidHarnessConfigException refuses. The denied commands are those of the deny list of the CI settings, which stays as it is. The bootstrap harness has the same guard to compare with, .claude/scripts/bootstrap_harness/hooks/role_guard/role_guard.py.\n\nRules: AGENT.md (Logging, Messages, Docstrings): own logger, the logger last in the constructor, no text of a command and no value of the environment but the role in a message or a log. Use the exception-and-log-messages skill for the messages.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.role.role, class GuardRoleHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, \"Rule: <rule>\", \"Allowed: <allowed way>\"]):\n- NAME: ClassVar[HookName] = HookName.GUARD_ROLE; MODULE: ClassVar[str] = \"tickets\"\n- ROLE_SETTING: ClassVar[str] = \"HSCAFFOLD_AGENT_ROLE\"\n- DENIED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]]: gh pr merge, gh pr ready, gh project item-edit, gh label delete, gh workflow run, gh release create, kubectl apply, kubectl delete, helm upgrade, helm uninstall, terraform apply, terraform destroy, each as its words\n- __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None, os.environ when None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.mode, event.tool_name, event.command and event.cwd\n\nThe event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_ROLE, tool=\"claude-code\", cwd=<folder>, mode=HookMode.CI, tool_name=\"Bash\", command=<text or None>).\n\n- mode LOCAL: allowed, with no message.\n- The role is the value of ROLE_SETTING. Its tools are orchestrator.ci_roles[role] of the harness.yaml of the project root, in which orchestrator is Optional[OrchestratorConfig] and ci_roles is Optional[Dict[str, List[str]]].\n- An entry is a tool name (Read), which allows every use of that tool, or Tool(prefix), such as Bash(git status), which allows the tool only when every simple command of the event starts with the words of one of that tool's prefixes.\n- Every refusal names REQ-T13-05 as its rule, the role, and the tool. A denied command names REQ-T08-04 and is refused whatever the role's list.\n- Refused too: no role set, a role that is not in ci-roles, no ci-roles, a harness.yaml that is absent or unusable, no tool_name, a command the shell reader cannot read. The command's text is never in a message or a log, only its first words that match a denied command.",
    "done_when": "uv run pytest tests/module/rule/hook/guard/role -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.",
    "interface": "Module hscaffold.module.rule.hook.guard.role.role, class GuardRoleHook(GuardHook), where GuardHook is of hscaffold.module.rule.hook.guard.guard (FAILS_CLOSED True, TIME_LIMIT_S 9.0, a refusal's messages being [what, \"Rule: <rule>\", \"Allowed: <allowed way>\"]):\n- NAME: ClassVar[HookName] = HookName.GUARD_ROLE; MODULE: ClassVar[str] = \"tickets\"\n- ROLE_SETTING: ClassVar[str] = \"HSCAFFOLD_AGENT_ROLE\"\n- DENIED_COMMANDS: ClassVar[Tuple[Tuple[str, ...], ...]]: gh pr merge, gh pr ready, gh project item-edit, gh label delete, gh workflow run, gh release create, kubectl apply, kubectl delete, helm upgrade, helm uninstall, terraform apply, terraform destroy, each as its words\n- __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None, os.environ when None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision, reading event.mode, event.tool_name, event.command and event.cwd\n\nThe event is hscaffold.model.module.rule.hook.event.event.HookEvent(name=HookName.GUARD_ROLE, tool=\"claude-code\", cwd=<folder>, mode=HookMode.CI, tool_name=\"Bash\", command=<text or None>).\n\n- mode LOCAL: allowed, with no message.\n- The role is the value of ROLE_SETTING. Its tools are orchestrator.ci_roles[role] of the harness.yaml of the project root, in which orchestrator is Optional[OrchestratorConfig] and ci_roles is Optional[Dict[str, List[str]]].\n- An entry is a tool name (Read), which allows every use of that tool, or Tool(prefix), such as Bash(git status), which allows the tool only when every simple command of the event starts with the words of one of that tool's prefixes.\n- Every refusal names REQ-T13-05 as its rule, the role, and the tool. A denied command names REQ-T08-04 and is refused whatever the role's list.\n- Refused too: no role set, a role that is not in ci-roles, no ci-roles, a harness.yaml that is absent or unusable, no tool_name, a command the shell reader cannot read. The command's text is never in a message or a log, only its first words that match a denied command.",
    "wave": 4
  },
  {
    "id": "K21",
    "title": "sync-branches and its background job",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/guard/branch/__init__.py",
      "src/hscaffold/module/rule/hook/guard/branch/branch.py",
      "src/hscaffold/module/rule/hook/guard/branch/job/__init__.py",
      "src/hscaffold/module/rule/hook/guard/branch/job/job.py",
      "src/hscaffold/module/rule/hook/guard/branch/job/factory/__init__.py",
      "src/hscaffold/module/rule/hook/guard/branch/job/factory/factory.py"
    ],
    "brief": "Write sync-branches and the job it starts, following the interface below: when a session starts it prunes and rebases the local branches in the background and returns at once ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [UC-F6-05](docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).\n\nThe command that prunes and rebases is built by P6, so the hook has none by default, allows, and says the branch verdicts do not exist yet. Do not write any pruning or rebasing here.\n\nStart the process with subprocess.Popen, not with asyncio's subprocess: closing the event loop would stop the child. The Windows flags exist only on Windows, so read them with getattr and a default of 0.\n\nRules: AGENT.md (Lifecycle and factories, Logging): the job is an AsyncRunnable, one per run, built only by its factory; own loggers; no argument of the command in a log but its program's name.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.guard.branch.branch, class SyncBranchesHook(Hook), where Hook is of hscaffold.module.rule.hook.hook (MODULE, FAILS_CLOSED False, TIME_LIMIT_S):\n- NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0\n- __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision: always ALLOW. command None: one message holding \"the branch verdicts do not exist yet\", nothing started. Else a BranchSyncJob built by BranchSyncJobFactory is executed and the hook returns with no message; when job.started is False, one message says the branches could not be synchronised.\n\nModule hscaffold.module.rule.hook.guard.branch.job.job, class BranchSyncJob(AsyncRunnable), where AsyncRunnable is of hscaffold.core.runnable.asynchronous:\n- __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None; attribute started: bool = False\n- async initialize(self) -> None: checks nothing and starts nothing\n- async run(self) -> None: starts the command in cwd with subprocess.Popen, detached (start_new_session on POSIX, DETACHED_PROCESS and CREATE_NEW_PROCESS_GROUP on Windows), the three standard streams on DEVNULL, sets started to True and does not wait. An OSError is logged as a WARNING with its type name and leaves started False.\n- async close(self) -> None: never stops the child\n\nModule hscaffold.module.rule.hook.guard.branch.job.factory.factory, class BranchSyncJobFactory(RunnableFactory[BranchSyncJob]), where RunnableFactory is of hscaffold.core.runnable.factory.factory:\n- __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None\n- create(self) -> BranchSyncJob",
    "done_when": "uv run pytest tests/module/rule/hook/guard/branch -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.",
    "interface": "Module hscaffold.module.rule.hook.guard.branch.branch, class SyncBranchesHook(Hook), where Hook is of hscaffold.module.rule.hook.hook (MODULE, FAILS_CLOSED False, TIME_LIMIT_S):\n- NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0\n- __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision: always ALLOW. command None: one message holding \"the branch verdicts do not exist yet\", nothing started. Else a BranchSyncJob built by BranchSyncJobFactory is executed and the hook returns with no message; when job.started is False, one message says the branches could not be synchronised.\n\nModule hscaffold.module.rule.hook.guard.branch.job.job, class BranchSyncJob(AsyncRunnable), where AsyncRunnable is of hscaffold.core.runnable.asynchronous:\n- __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None; attribute started: bool = False\n- async initialize(self) -> None: checks nothing and starts nothing\n- async run(self) -> None: starts the command in cwd with subprocess.Popen, detached (start_new_session on POSIX, DETACHED_PROCESS and CREATE_NEW_PROCESS_GROUP on Windows), the three standard streams on DEVNULL, sets started to True and does not wait. An OSError is logged as a WARNING with its type name and leaves started False.\n- async close(self) -> None: never stops the child\n\nModule hscaffold.module.rule.hook.guard.branch.job.factory.factory, class BranchSyncJobFactory(RunnableFactory[BranchSyncJob]), where RunnableFactory is of hscaffold.core.runnable.factory.factory:\n- __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None\n- create(self) -> BranchSyncJob",
    "wave": 4
  },
  {
    "id": "K23",
    "title": "Hooks of the Claude Code adapter",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K11",
      "K22"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/claude.py",
      "src/hscaffold/extension/adapter/ai/claude/hook/__init__.py",
      "src/hscaffold/extension/adapter/ai/claude/hook/mapping.py",
      "src/hscaffold/conf/templates/adapter/ai/claude/settings.json",
      "src/hscaffold/conf/templates/adapter/ai/claude/ci/settings.json"
    ],
    "brief": "Wire the six hooks in the Claude Code adapter, as [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md) lists them for this tool, following the interface below ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md), [REQ-T13-06](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md)).\n\n- mapping.py: the mapping, with nothing but its class variables unless the tool needs more.\n- claude.py: hook_mapping returns it, and settings_problems compares only the first word after the prefix with the known hooks, so that options are accepted.\n- The two templates: the matcher of four tools for guard-ownership, the timeouts, and --mode ci for guard-role. The local commands take no option, the status line is already there, and the deny lists stay as they are.\n\nRules: AGENT.md (layout rule: an adapter never imports another one; Docstrings; Logging).\n\nInterface (the tests and the code meet on it): Base, existing: hscaffold.extension.adapter.ai.hook.HookMapping(ABC), with the ClassVars TOOL_ID: str, WIRINGS: Dict[HookName, Tuple[str, Optional[str]]] (event, matcher), LACKS: Dict[HookName, Tuple[str, str]] = {} (replacement, message), STATUS_LINE_LACK: Optional[Tuple[str, str]] = None and SHELL_EVENTS_ONLY: bool = True, and the methods hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]], hook_lacks(self) -> List[Lack], read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable, and write_decision(self, decision: HookDecision) -> HookAnswer.\n\nModule hscaffold.extension.adapter.ai.claude.hook.mapping, class ClaudeCodeHookMapping(HookMapping):\n- TOOL_ID = \"claude-code\"\n- WIRINGS: guard-git (PreToolUse, Bash); guard-ownership (PreToolUse, Edit|Write|MultiEdit|NotebookEdit); format-edited (PostToolUse, Write|Edit); check-touched (SubagentStop, None); sync-branches (SessionStart, None); guard-role (PreToolUse, *), in the CI settings only\n- no LACKS, no STATUS_LINE_LACK. Its event is a JSON object with cwd, tool_name, tool_input (command, file_path or notebook_path) and an optional agent_id.\n\nModule hscaffold.extension.adapter.ai.claude.claude, class ClaudeCodeAdapter:\n- hook_mapping(self) -> Optional[HookMapping], returning a ClaudeCodeHookMapping\n- settings_problems(self, settings: Dict[str, JsonValue]) -> List[str] compares only the first word after the prefix \"hscaffold hook \" with the known hooks; the text of a problem stays \"hook command not in the catalogue: <command>\"\n\nTemplates: claude/settings.json holds hscaffold hook guard-git, guard-ownership and sync-branches with timeout 10, check-touched with timeout 300, format-edited unchanged; claude/ci/settings.json holds the one PreToolUse entry {\"matcher\": \"*\", \"hooks\": [{\"type\": \"command\", \"command\": \"hscaffold hook guard-role --mode ci\", \"timeout\": 10}]}.",
    "done_when": "uv run pytest tests/extension/adapter/ai/claude -n 2, uv run pytest tests/contract/hook/test_event.py tests/contract/hook/test_answer.py tests/contract/hook/test_wiring.py -k claude-code -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the Python files pass.",
    "interface": "Base, existing: hscaffold.extension.adapter.ai.hook.HookMapping(ABC), with the ClassVars TOOL_ID: str, WIRINGS: Dict[HookName, Tuple[str, Optional[str]]] (event, matcher), LACKS: Dict[HookName, Tuple[str, str]] = {} (replacement, message), STATUS_LINE_LACK: Optional[Tuple[str, str]] = None and SHELL_EVENTS_ONLY: bool = True, and the methods hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]], hook_lacks(self) -> List[Lack], read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable, and write_decision(self, decision: HookDecision) -> HookAnswer.\n\nModule hscaffold.extension.adapter.ai.claude.hook.mapping, class ClaudeCodeHookMapping(HookMapping):\n- TOOL_ID = \"claude-code\"\n- WIRINGS: guard-git (PreToolUse, Bash); guard-ownership (PreToolUse, Edit|Write|MultiEdit|NotebookEdit); format-edited (PostToolUse, Write|Edit); check-touched (SubagentStop, None); sync-branches (SessionStart, None); guard-role (PreToolUse, *), in the CI settings only\n- no LACKS, no STATUS_LINE_LACK. Its event is a JSON object with cwd, tool_name, tool_input (command, file_path or notebook_path) and an optional agent_id.\n\nModule hscaffold.extension.adapter.ai.claude.claude, class ClaudeCodeAdapter:\n- hook_mapping(self) -> Optional[HookMapping], returning a ClaudeCodeHookMapping\n- settings_problems(self, settings: Dict[str, JsonValue]) -> List[str] compares only the first word after the prefix \"hscaffold hook \" with the known hooks; the text of a problem stays \"hook command not in the catalogue: <command>\"\n\nTemplates: claude/settings.json holds hscaffold hook guard-git, guard-ownership and sync-branches with timeout 10, check-touched with timeout 300, format-edited unchanged; claude/ci/settings.json holds the one PreToolUse entry {\"matcher\": \"*\", \"hooks\": [{\"type\": \"command\", \"command\": \"hscaffold hook guard-role --mode ci\", \"timeout\": 10}]}.",
    "wave": 4
  },
  {
    "id": "K24",
    "title": "Hooks of the Codex adapter",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K11",
      "K22"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/codex/codex.py",
      "src/hscaffold/extension/adapter/ai/codex/hook/__init__.py",
      "src/hscaffold/extension/adapter/ai/codex/hook/mapping.py",
      "src/hscaffold/conf/templates/adapter/ai/codex/hooks.json"
    ],
    "brief": "Wire the hooks in the Codex adapter, following the interface below ([I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). The template calls today a hook named guard, which is not in the catalogue: it becomes guard-git. Keep the present shape of the file, and use no event it does not already use: a hook without one is a lack (TKT-8).\n\nRules: AGENT.md (layout rule: an adapter never imports another one; Docstrings; Logging; British English in the lacks).\n\nInterface (the tests and the code meet on it): Base, existing: hscaffold.extension.adapter.ai.hook.HookMapping(ABC), with the ClassVars TOOL_ID: str, WIRINGS: Dict[HookName, Tuple[str, Optional[str]]] (event, matcher), LACKS: Dict[HookName, Tuple[str, str]] = {} (replacement, message), STATUS_LINE_LACK: Optional[Tuple[str, str]] = None and SHELL_EVENTS_ONLY: bool = True, and the methods hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]], hook_lacks(self) -> List[Lack], read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable, and write_decision(self, decision: HookDecision) -> HookAnswer.\n\nModule hscaffold.extension.adapter.ai.codex.hook.mapping, class CodexHookMapping(HookMapping):\n- TOOL_ID = \"codex\"; SHELL_EVENTS_ONLY = False, since its PreToolUse has no matcher and comes for every tool\n- WIRINGS: guard-git (PreToolUse, None); format-edited (PostToolUse, None)\n- LACKS, as (replacement, message): guard-ownership, the integration refuses a patch outside the task's files (BR-F5-03); guard-role, the role's limits are passed on the command line where Codex allows it; check-touched, the orchestrator runs the checks at hand-back; sync-branches, the person prunes the branches by command\n- STATUS_LINE_LACK: the person runs hscaffold status-line\nIts event is a JSON object with cwd, tool_name, tool_input (command, a string or a list of words, or file_path) and an optional agent_id.\n\nModule hscaffold.extension.adapter.ai.codex.codex, class CodexAdapter: hook_mapping(self) -> Optional[HookMapping], returning a CodexHookMapping.\n\nTemplate codex/hooks.json: {\"hooks\": {\"PreToolUse\": [{\"command\": \"hscaffold hook guard-git --tool codex\"}], \"PostToolUse\": [{\"command\": \"hscaffold hook format-edited --tool codex\"}]}}.",
    "done_when": "uv run pytest tests/extension/adapter/ai/codex -n 2, uv run pytest tests/contract/hook/test_event.py tests/contract/hook/test_answer.py tests/contract/hook/test_wiring.py -k codex -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the Python files pass.",
    "interface": "Base, existing: hscaffold.extension.adapter.ai.hook.HookMapping(ABC), with the ClassVars TOOL_ID: str, WIRINGS: Dict[HookName, Tuple[str, Optional[str]]] (event, matcher), LACKS: Dict[HookName, Tuple[str, str]] = {} (replacement, message), STATUS_LINE_LACK: Optional[Tuple[str, str]] = None and SHELL_EVENTS_ONLY: bool = True, and the methods hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]], hook_lacks(self) -> List[Lack], read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable, and write_decision(self, decision: HookDecision) -> HookAnswer.\n\nModule hscaffold.extension.adapter.ai.codex.hook.mapping, class CodexHookMapping(HookMapping):\n- TOOL_ID = \"codex\"; SHELL_EVENTS_ONLY = False, since its PreToolUse has no matcher and comes for every tool\n- WIRINGS: guard-git (PreToolUse, None); format-edited (PostToolUse, None)\n- LACKS, as (replacement, message): guard-ownership, the integration refuses a patch outside the task's files (BR-F5-03); guard-role, the role's limits are passed on the command line where Codex allows it; check-touched, the orchestrator runs the checks at hand-back; sync-branches, the person prunes the branches by command\n- STATUS_LINE_LACK: the person runs hscaffold status-line\nIts event is a JSON object with cwd, tool_name, tool_input (command, a string or a list of words, or file_path) and an optional agent_id.\n\nModule hscaffold.extension.adapter.ai.codex.codex, class CodexAdapter: hook_mapping(self) -> Optional[HookMapping], returning a CodexHookMapping.\n\nTemplate codex/hooks.json: {\"hooks\": {\"PreToolUse\": [{\"command\": \"hscaffold hook guard-git --tool codex\"}], \"PostToolUse\": [{\"command\": \"hscaffold hook format-edited --tool codex\"}]}}.",
    "wave": 4
  },
  {
    "id": "K25",
    "title": "Hooks of the Gemini CLI adapter",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K11",
      "K22"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/gemini/gemini.py",
      "src/hscaffold/extension/adapter/ai/gemini/hook/__init__.py",
      "src/hscaffold/extension/adapter/ai/gemini/hook/mapping.py",
      "src/hscaffold/conf/templates/adapter/ai/gemini/settings.json"
    ],
    "brief": "Wire the hooks in the Gemini CLI adapter, following the interface below ([I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). The template calls today a hook named guard, which is not in the catalogue, for the shell and the write tools at once: split it into guard-git and guard-ownership. Keep the other keys of the file, and use no event it does not already use: a hook without one is a lack (TKT-8).\n\nRules: AGENT.md (layout rule: an adapter never imports another one; Docstrings; Logging; British English in the lacks).\n\nInterface (the tests and the code meet on it): Base, existing: hscaffold.extension.adapter.ai.hook.HookMapping(ABC), with the ClassVars TOOL_ID: str, WIRINGS: Dict[HookName, Tuple[str, Optional[str]]] (event, matcher), LACKS: Dict[HookName, Tuple[str, str]] = {} (replacement, message), STATUS_LINE_LACK: Optional[Tuple[str, str]] = None and SHELL_EVENTS_ONLY: bool = True, and the methods hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]], hook_lacks(self) -> List[Lack], read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable, and write_decision(self, decision: HookDecision) -> HookAnswer.\n\nModule hscaffold.extension.adapter.ai.gemini.hook.mapping, class GeminiHookMapping(HookMapping):\n- TOOL_ID = \"gemini\"\n- WIRINGS: guard-git (BeforeTool, run_shell_command); guard-ownership (BeforeTool, write_file|replace); format-edited (AfterTool, write_file|replace)\n- LACKS, as (replacement, message): guard-role, the role's limits are passed on the command line where Gemini CLI allows it; check-touched, the orchestrator runs the checks at hand-back; sync-branches, the person prunes the branches by command\n- STATUS_LINE_LACK: the person runs hscaffold status-line\nIts event is a JSON object with cwd, tool_name and tool_input (command or file_path).\n\nModule hscaffold.extension.adapter.ai.gemini.gemini, the adapter class: hook_mapping(self) -> Optional[HookMapping], returning a GeminiHookMapping.\n\nTemplate gemini/settings.json: BeforeTool matcher run_shell_command with hscaffold hook guard-git --tool gemini; BeforeTool matcher write_file|replace with hscaffold hook guard-ownership --tool gemini; AfterTool matcher write_file|replace with hscaffold hook format-edited --tool gemini, each entry in the file's present shape.",
    "done_when": "uv run pytest tests/extension/adapter/ai/gemini -n 2, uv run pytest tests/contract/hook/test_event.py tests/contract/hook/test_answer.py tests/contract/hook/test_wiring.py -k gemini -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the Python files pass.",
    "interface": "Base, existing: hscaffold.extension.adapter.ai.hook.HookMapping(ABC), with the ClassVars TOOL_ID: str, WIRINGS: Dict[HookName, Tuple[str, Optional[str]]] (event, matcher), LACKS: Dict[HookName, Tuple[str, str]] = {} (replacement, message), STATUS_LINE_LACK: Optional[Tuple[str, str]] = None and SHELL_EVENTS_ONLY: bool = True, and the methods hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]], hook_lacks(self) -> List[Lack], read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable, and write_decision(self, decision: HookDecision) -> HookAnswer.\n\nModule hscaffold.extension.adapter.ai.gemini.hook.mapping, class GeminiHookMapping(HookMapping):\n- TOOL_ID = \"gemini\"\n- WIRINGS: guard-git (BeforeTool, run_shell_command); guard-ownership (BeforeTool, write_file|replace); format-edited (AfterTool, write_file|replace)\n- LACKS, as (replacement, message): guard-role, the role's limits are passed on the command line where Gemini CLI allows it; check-touched, the orchestrator runs the checks at hand-back; sync-branches, the person prunes the branches by command\n- STATUS_LINE_LACK: the person runs hscaffold status-line\nIts event is a JSON object with cwd, tool_name and tool_input (command or file_path).\n\nModule hscaffold.extension.adapter.ai.gemini.gemini, the adapter class: hook_mapping(self) -> Optional[HookMapping], returning a GeminiHookMapping.\n\nTemplate gemini/settings.json: BeforeTool matcher run_shell_command with hscaffold hook guard-git --tool gemini; BeforeTool matcher write_file|replace with hscaffold hook guard-ownership --tool gemini; AfterTool matcher write_file|replace with hscaffold hook format-edited --tool gemini, each entry in the file's present shape.",
    "wave": 4
  },
  {
    "id": "K26",
    "title": "Hooks of the Cursor adapter",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K11",
      "K22"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/cursor/cursor.py",
      "src/hscaffold/extension/adapter/ai/cursor/hook/__init__.py",
      "src/hscaffold/extension/adapter/ai/cursor/hook/mapping.py",
      "src/hscaffold/conf/templates/adapter/ai/cursor/cursor/hooks.json",
      "src/hscaffold/conf/templates/adapter/ai/cursor/grok/hooks/hscaffold.json"
    ],
    "brief": "Wire the hooks in the Cursor adapter, following the interface below ([I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)). Both hooks files keep their present events and get the tool's option on each command. Use no event they do not already use: a hook without one is a lack (TKT-8). The event of this tool holds its values at the top level, so the mapping overrides _input and _cwd.\n\nRules: AGENT.md (layout rule: an adapter never imports another one; Docstrings; Logging; British English in the lacks).\n\nInterface (the tests and the code meet on it): Base, existing: hscaffold.extension.adapter.ai.hook.HookMapping(ABC), with the ClassVars TOOL_ID: str, WIRINGS: Dict[HookName, Tuple[str, Optional[str]]] (event, matcher), LACKS: Dict[HookName, Tuple[str, str]] = {} (replacement, message), STATUS_LINE_LACK: Optional[Tuple[str, str]] = None and SHELL_EVENTS_ONLY: bool = True, the overridable _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue] and _cwd(self, data: Dict[str, JsonValue]) -> Optional[str], and the methods hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]], hook_lacks(self) -> List[Lack], read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable, and write_decision(self, decision: HookDecision) -> HookAnswer.\n\nModule hscaffold.extension.adapter.ai.cursor.hook.mapping, class CursorHookMapping(HookMapping):\n- TOOL_ID = \"cursor\"\n- WIRINGS: guard-git (beforeShellExecution, None); format-edited (afterFileEdit, None); check-touched (stop, None)\n- LACKS, as (replacement, message): guard-ownership, the integration refuses a patch outside the task's files (BR-F5-03); guard-role, the role's limits are passed on the command line where the tool allows it; sync-branches, the person prunes the branches by command\n- STATUS_LINE_LACK: the person runs hscaffold status-line\n- _input gives the event itself, whose command and file_path are at the top level; _cwd gives cwd, else the first string of workspace_roots\n\nModule hscaffold.extension.adapter.ai.cursor.cursor, the adapter class: hook_mapping(self) -> Optional[HookMapping], returning a CursorHookMapping.\n\nTemplates cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution [{\"command\": \"hscaffold hook guard-git --tool cursor\", \"failClosed\": true}], afterFileEdit [{\"command\": \"hscaffold hook format-edited --tool cursor\"}], stop [{\"command\": \"hscaffold hook check-touched --tool cursor\"}].",
    "done_when": "uv run pytest tests/extension/adapter/ai/cursor -n 2, uv run pytest tests/contract/hook/test_event.py tests/contract/hook/test_answer.py tests/contract/hook/test_wiring.py -k cursor -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the Python files pass.",
    "interface": "Base, existing: hscaffold.extension.adapter.ai.hook.HookMapping(ABC), with the ClassVars TOOL_ID: str, WIRINGS: Dict[HookName, Tuple[str, Optional[str]]] (event, matcher), LACKS: Dict[HookName, Tuple[str, str]] = {} (replacement, message), STATUS_LINE_LACK: Optional[Tuple[str, str]] = None and SHELL_EVENTS_ONLY: bool = True, the overridable _input(self, data: Dict[str, JsonValue]) -> Dict[str, JsonValue] and _cwd(self, data: Dict[str, JsonValue]) -> Optional[str], and the methods hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]], hook_lacks(self) -> List[Lack], read_event(self, name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent, raising SEAdapterHookEventUnreadable, and write_decision(self, decision: HookDecision) -> HookAnswer.\n\nModule hscaffold.extension.adapter.ai.cursor.hook.mapping, class CursorHookMapping(HookMapping):\n- TOOL_ID = \"cursor\"\n- WIRINGS: guard-git (beforeShellExecution, None); format-edited (afterFileEdit, None); check-touched (stop, None)\n- LACKS, as (replacement, message): guard-ownership, the integration refuses a patch outside the task's files (BR-F5-03); guard-role, the role's limits are passed on the command line where the tool allows it; sync-branches, the person prunes the branches by command\n- STATUS_LINE_LACK: the person runs hscaffold status-line\n- _input gives the event itself, whose command and file_path are at the top level; _cwd gives cwd, else the first string of workspace_roots\n\nModule hscaffold.extension.adapter.ai.cursor.cursor, the adapter class: hook_mapping(self) -> Optional[HookMapping], returning a CursorHookMapping.\n\nTemplates cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution [{\"command\": \"hscaffold hook guard-git --tool cursor\", \"failClosed\": true}], afterFileEdit [{\"command\": \"hscaffold hook format-edited --tool cursor\"}], stop [{\"command\": \"hscaffold hook check-touched --tool cursor\"}].",
    "wave": 4
  },
  {
    "id": "K27",
    "title": "Hook flow over the whole catalogue, tool lookup and command",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K12",
      "K18",
      "K19",
      "K20",
      "K21",
      "K23",
      "K24",
      "K25",
      "K26"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/flow.py",
      "src/hscaffold/module/rule/hook/tool/__init__.py",
      "src/hscaffold/module/rule/hook/tool/tool.py",
      "src/hscaffold/module/rule/hook/exception/__init__.py",
      "src/hscaffold/module/rule/hook/exception/hook_errors.py",
      "src/hscaffold/command/rule/hook.py"
    ],
    "brief": "Make hscaffold hook run the six hooks of the catalogue through each tool's mapping, following the interface below ([REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [BR-F7-03](docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).\n\nThe flow no longer reads the event itself: remove _edited_paths and the JSON reading, and use the mapping (read_event, write_decision, hook_events, STATUS_LINE_LACK) that HookToolLookup finds through Registry().get(RegistryKind.AI_TOOL, id) of hscaffold.extension.registry.registry, whose SERegistryError is caught. Use asyncio.wait_for for the time limit. The command class holds no logic: it passes its options on.\n\nUpdate the Notes of HookFlow: a guard refuses what it cannot read, the other hooks allow it.\n\nRules: AGENT.md (Logging, Exceptions, Messages; the command rules at the top): ERROR before each raise, WARNING for a degraded result, no value of an event logged, the cause kept. Use the exception-and-log-messages skill.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.hook.flow, class HookFlow:\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- __init__(self, hooks: Optional[List[Hook]] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, tools: Optional[HookToolLookup] = None, logger: Optional[Logger] = None) -> None; the default hooks are FormatEditedHook, CheckTouchedHook, GuardGitHook, GuardOwnershipHook, GuardRoleHook and SyncBranchesHook\n- names(self) -> List[str], sorted\n- read_event(self, name: HookName, raw: str, tool: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: the mapping's read_event, its SEAdapterHookEventUnreadable turned into SEHookEventUnreadableError(cause, action) with the cause kept\n- answer(self, name: Optional[str], show_list: bool, tool: str, mode: HookMode) -> ExitCode\n\nanswer: an unknown or missing name raises SEHookUnknownError naming the known hooks. The module of the hook (Hook.MODULE: rules, tickets or board) is looked up in modules of the harness.yaml of the event's cwd, or of the current folder when the event is unreadable; a module that is off gives SUCCESS and runs nothing; an unusable file gives the defaults. decide runs under Hook.TIME_LIMIT_S when it is set; past it, SEHookTimeoutError is handled like an unreadable event. For these two errors, a hook with FAILS_CLOSED True refuses with REFUSE and a message holding \"could not be read\" or \"ran past its limit\", naming the hook and REQ-T13-02; another hook logs a WARNING and returns SUCCESS. The decision goes through the mapping's write_decision: its stderr is written to err, its stdout to out, and its exit code is returned.\n\nThe list writes one line per hook, sorted: \"<name>  <module>\", followed, when the current folder has a readable harness.yaml, for each tool of ai-tools in order, by \"  <tool id>: <event>\", or \"  <tool id>: not available, <replacement>\" for a lack, or \"  <tool id>: not available\" for a tool with no mapping. Then one line \"status-line  <tool id>: not available, <replacement>\" for each tool with a STATUS_LINE_LACK.\n\nModule hscaffold.module.rule.hook.tool.tool, class HookToolLookup:\n- DEFAULT_TOOL: ClassVar[str] = \"claude-code\"; ALIASES: ClassVar[Dict[str, str]] = {\"claude\": \"claude-code\"}\n- __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None\n- find(self, tool_id: str) -> Optional[HookMapping]: the mapping of the tool, None for an unknown tool or one with no mapping\n- mapping(self, tool_id: str) -> HookMapping: find, else Claude Code's with a WARNING\n\nModule hscaffold.module.rule.hook.exception also re-exports SEHookTimeoutError(SEHookError), taking (cause: str, action: str), EXIT_CODE ExitCode.USAGE.\n\nModule hscaffold.command.rule.hook, class HookCommand(LifecycleCommand): hook(self, ctx: typer.Context, name: Optional[HookName] = None, show_list: bool = False, tool: str = \"claude-code\", mode: HookMode = HookMode.LOCAL) -> None, with the options --list, --tool and --mode (local or ci, another value refused by Typer with exit code 2).",
    "done_when": "uv run pytest tests/module/rule/hook -n 2, uv run pytest tests/command/rule/test_hook.py -n 2, uv run pytest tests/contract/hook -n 2, uv run pytest tests/convention -n 2, uv run mypy src and uv run ruff check on the files pass.",
    "interface": "Module hscaffold.module.rule.hook.flow, class HookFlow:\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- __init__(self, hooks: Optional[List[Hook]] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, tools: Optional[HookToolLookup] = None, logger: Optional[Logger] = None) -> None; the default hooks are FormatEditedHook, CheckTouchedHook, GuardGitHook, GuardOwnershipHook, GuardRoleHook and SyncBranchesHook\n- names(self) -> List[str], sorted\n- read_event(self, name: HookName, raw: str, tool: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: the mapping's read_event, its SEAdapterHookEventUnreadable turned into SEHookEventUnreadableError(cause, action) with the cause kept\n- answer(self, name: Optional[str], show_list: bool, tool: str, mode: HookMode) -> ExitCode\n\nanswer: an unknown or missing name raises SEHookUnknownError naming the known hooks. The module of the hook (Hook.MODULE: rules, tickets or board) is looked up in modules of the harness.yaml of the event's cwd, or of the current folder when the event is unreadable; a module that is off gives SUCCESS and runs nothing; an unusable file gives the defaults. decide runs under Hook.TIME_LIMIT_S when it is set; past it, SEHookTimeoutError is handled like an unreadable event. For these two errors, a hook with FAILS_CLOSED True refuses with REFUSE and a message holding \"could not be read\" or \"ran past its limit\", naming the hook and REQ-T13-02; another hook logs a WARNING and returns SUCCESS. The decision goes through the mapping's write_decision: its stderr is written to err, its stdout to out, and its exit code is returned.\n\nThe list writes one line per hook, sorted: \"<name>  <module>\", followed, when the current folder has a readable harness.yaml, for each tool of ai-tools in order, by \"  <tool id>: <event>\", or \"  <tool id>: not available, <replacement>\" for a lack, or \"  <tool id>: not available\" for a tool with no mapping. Then one line \"status-line  <tool id>: not available, <replacement>\" for each tool with a STATUS_LINE_LACK.\n\nModule hscaffold.module.rule.hook.tool.tool, class HookToolLookup:\n- DEFAULT_TOOL: ClassVar[str] = \"claude-code\"; ALIASES: ClassVar[Dict[str, str]] = {\"claude\": \"claude-code\"}\n- __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None\n- find(self, tool_id: str) -> Optional[HookMapping]: the mapping of the tool, None for an unknown tool or one with no mapping\n- mapping(self, tool_id: str) -> HookMapping: find, else Claude Code's with a WARNING\n\nModule hscaffold.module.rule.hook.exception also re-exports SEHookTimeoutError(SEHookError), taking (cause: str, action: str), EXIT_CODE ExitCode.USAGE.\n\nModule hscaffold.command.rule.hook, class HookCommand(LifecycleCommand): hook(self, ctx: typer.Context, name: Optional[HookName] = None, show_list: bool = False, tool: str = \"claude-code\", mode: HookMode = HookMode.LOCAL) -> None, with the options --list, --tool and --mode (local or ci, another value refused by Typer with exit code 2).",
    "wave": 5
  },
  {
    "id": "K31",
    "title": "READMEs of the Claude Code and Codex adapters",
    "agent": "doc-writer",
    "depends_on": [
      "K23",
      "K24"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/README.md",
      "src/hscaffold/extension/adapter/ai/claude/.graphify/",
      "src/hscaffold/extension/adapter/ai/codex/README.md",
      "src/hscaffold/extension/adapter/ai/codex/.graphify/"
    ],
    "brief": "Update the READMEs of the two adapters for their hook mapping, with the readme skill, and redraw their graphs (TKT-29). Read the adapter's hook/mapping.py, its adapter class and its templates under src/hscaffold/conf/templates/adapter/ai/, and state nothing they do not do.\n\nExplain for each tool: the event and matcher of each hook it wires, each hook it lacks with what replaces it, how a refusal is answered (exit code 2 and the message on the standard error), the time limits and the CI settings of Claude Code, and whether the tool shows the status line. Link [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md) and [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n\nPlain British English, no em dash.",
    "done_when": "python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/claude and python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/codex print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K32",
    "title": "READMEs of the Gemini CLI and Cursor adapters",
    "agent": "doc-writer",
    "depends_on": [
      "K25",
      "K26"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/gemini/README.md",
      "src/hscaffold/extension/adapter/ai/gemini/.graphify/",
      "src/hscaffold/extension/adapter/ai/cursor/README.md",
      "src/hscaffold/extension/adapter/ai/cursor/.graphify/"
    ],
    "brief": "Update the READMEs of the two adapters for their hook mapping, with the readme skill, and redraw their graphs (TKT-29). Read the adapter's hook/mapping.py, its adapter class and its templates under src/hscaffold/conf/templates/adapter/ai/, and state nothing they do not do.\n\nExplain for each tool: the event and matcher of each hook it wires, each hook it lacks with what replaces it, how a refusal is answered (exit code 2 and the message on the standard error), the two hooks files of Cursor and the shape of its event, and that neither tool shows the status line. Link [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) and [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n\nPlain British English, no em dash.",
    "done_when": "python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/gemini and python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/cursor print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K33",
    "title": "READMEs of the configuration models and of conf",
    "agent": "doc-writer",
    "depends_on": [
      "K16",
      "K23",
      "K24",
      "K25",
      "K26"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/core/config/.graphify/",
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/"
    ],
    "brief": "Update the two READMEs with the readme skill, and redraw their graphs (TKT-29).\n\nConfiguration models: HarnessConfig now reads the optional orchestrator section, which the README says in several places it does not read yet (the note near its top, the diagram, the validation steps): correct each of them. Add the key orchestrator.ci-roles with its form (a role, its tools, an entry being a tool name or a tool name with a command prefix), its default and SEOrchestratorConfigInvalidCiRoles. Say plainly that guard-role reads ci-roles, and check in the code whether anything reads the section's limits from harness.yaml before writing so.\n\nconf: the hooks the templates of Claude Code, Codex, Gemini CLI and Cursor now call, with their options and the time limits of Claude Code.\n\nLink [REQ-T13-05](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md) and [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md). Plain British English, no em dash.",
    "done_when": "python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config and python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K29",
    "title": "READMEs of the rule module and of its models",
    "agent": "doc-writer",
    "depends_on": [
      "K27",
      "K28"
    ],
    "files": [
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/module/rule/.graphify/",
      "src/hscaffold/model/module/rule/README.md",
      "src/hscaffold/model/module/rule/.graphify/"
    ],
    "brief": "Update the two READMEs for the hook catalogue and the status line, with the readme skill, and redraw their graphs (TKT-29). Read the code as it is now, under src/hscaffold/module/rule/hook/, src/hscaffold/module/rule/status/ and src/hscaffold/model/module/rule/hook/, and state nothing it does not do.\n\nExplain: the six hooks, what each refuses or does and its module; that a guard refuses an event it cannot read while the other hooks allow it; the messages of a refusal (what, the rule, the allowed way); how the tool's mapping reads the event and writes the answer; what guard-ownership and sync-branches do until the wave plan and the branch verdicts exist; the HSCAFFOLD_AGENT_ROLE setting; the three parts of the status line and where they are read. Link [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), [REQ-T13-06](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md), [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), [BR-F6-01](docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) and [BR-F5-03](docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md).\n\nPlain British English, no em dash.",
    "done_when": "python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule and python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K30",
    "title": "README of the commands",
    "agent": "doc-writer",
    "depends_on": [
      "K27",
      "K28"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update the README of the commands for hscaffold hook and the new hscaffold status-line, with the readme skill, and redraw its graph (TKT-29). Read src/hscaffold/command/rule/hook.py, src/hscaffold/command/rule/status.py and src/hscaffold/command/hscaffold.py, and state nothing they do not do.\n\nExplain: the six hook names, --list and what it prints for each configured tool, --tool with its default claude-code, --mode (local or ci), the exit codes (0 allowed, 2 refused or reported); the status line, its three parts, that it never uses the network and always exits 0. Link [REQ-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), [REQ-T13-06](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md) and [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md).\n\nPlain British English, no em dash.",
    "done_when": "python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command prints nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K34",
    "title": "README of the contract tests",
    "agent": "doc-writer",
    "depends_on": [
      "K27"
    ],
    "files": [
      "tests/contract/README.md",
      "tests/contract/.graphify/"
    ],
    "brief": "Update the README of the contract tests for the new folder tests/contract/hook/, with the readme skill, and redraw its graph (TKT-29). Read the files of that folder and state nothing they do not do.\n\nExplain: the five contract tests of [I-T13-01](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md), how the adapters are found, the recordings of each tool and how to add one for a new adapter, how to run one tool's tests with -k, and that an adapter without a hook mapping (Antigravity today) is not judged. Link [REQ-T13-02](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md) and [platforms](docs/specs/05-non-functional/platforms.md).\n\nPlain British English, no em dash.",
    "done_when": "python3 .claude/scripts/docs/readmes.py check --folder tests/contract prints nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>

# 🎫 T3.03: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A command class holds no logic and Typer stays in `command/` ([AGENT.md](../../../AGENT.md)).
- A hook never fails on a missing tool, a failure or a timeout, and exits 0 ([BR-F7-03](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).
- The hook contract is a `HookEvent` in and a `HookDecision` out ([I-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)).
- Every function logs, models never log, and no scanner exemption is added ([AGENT.md](../../../AGENT.md)).
- Every folder README has the root shape (TKT-29).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the command checks the hook name | `Optional[HookName]` enum, Click checks it | Optional[str] as the interface says, checked by HookFlow | The signature differs from the interface, and the unknown-name check of HookFlow is no longer reached through the CLI. |
| [📜 D2](#d2) | How the command is registered | `HookCommand().register(app)`, one command | A group with sub-commands, as RuleCommand does | No room for further sub-commands under hook. |
| [📜 D3](#d3) | How the hook runs its async work | `asyncio.run` inside the synchronous `answer` | Make `answer` async; go through an AsyncRunnable | `answer` cannot be called from a running event loop. |
| [📜 D4](#d4) | How settings are loaded | A private `_settings` helper returning None when the rules module is off | Inline in `answer`; raise an exception when the module is off | None carries a meaning. |
| [📜 D5](#d5) | How the format hook handles several files | A private async `_format_one`; `decide` only loops and collects messages | One long `decide`; a class per step | One extra method. |
| [📜 D6](#d6) | When the hook sets are read | Lazily at the first `decide`, cached on `self.sets` | Read in `__init__`; read on every `decide` | State on the hook between calls. |
| [📜 D7](#d7) | How a formatter failure is told from a timeout | Catch `SEFixedCommandUnstartable` and `TimeoutError`, then read `command.result.exit_code` | Catch a broad `Exception` | An unforeseen exception from `execute` would propagate. |
| [📜 D8](#d8) | How a linked worktree is found | One `git rev-parse --path-format=absolute ...` call, then git dir against common dir | Three git calls; look for a `.git` file | Needs Git 2.31 or later for `--path-format`. |
| [📜 D9](#d9) | How changed files are listed | `status --porcelain -z` parsed by hand | `git diff --name-only` plus `git ls-files --others` | A small parser, with the rename and copy entries to skip. |
| [📜 D10](#d10) | How the verdict is built | Failures as (name, message) pairs and a private `_decision` helper | Build the decision inline in `decide` | One more method. |
| [📜 D11](#d11) | How small helpers satisfy the logging rule | Debug logs in `_command` and `_skip` | Exempt them from the silent-function scanner | Two extra log lines. |
| [📜 D12](#d12) | What the fix-round counter does on a file error | `FixRound` logs and carries on | Raise an exception | The worst case is an extra fix round. |
| [📜 D13](#d13) | How the event's cwd is accepted | `validate_cwd` converts a `PurePath` to str | Change the test to pass a str; make `cwd` a Path field | A path object is accepted as well as a string. |
| [📜 D14](#d14) | How the READMEs describe the hooks | Describe the code as it is, in each README, and name `hscaffold hook` as the caller | Copy BR-F7-03 wording that every missing tool exits 0; keep the old sentence that no command runs the hooks | BR-F7-03 and the code still disagree for a tool that uv cannot start, which is a follow-up. |
| [📜 D15](#d15) | How the tests are typed | `Type[SEHookError]`, a stand-in module class, typed `HookEvent` fields | `type: ignore`, `getattr`, `model_construct` | A stand-in class in a test. |
| [📜 D16](#d16) | What to do with the recorder docstring | One docstring line re-wrapped, the FIX task's change already on HEAD | Merge the state and reason into one cause argument | The ticket's commit would touch the orchestrator. |

## <a id="d1"></a>📜 D1: How the command checks the hook name

**Chosen:** `Optional[HookName]` enum, Click checks it · **Where:** [`src/hscaffold/command/hook/hook.py:57`](../../../src/hscaffold/command/hook/hook.py#L57) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ `Optional[HookName]` enum, Click checks it | Click gives usage exit 2 and lists the two names with no logic in the command (AGENT.md: a command holds no logic). | The signature differs from the interface, and the unknown-name check of HookFlow is no longer reached through the CLI. |
| Optional[str] as the interface says, checked by HookFlow | Named by the worker as the other option. | Not chosen: click gives usage exit 2 and lists the two names with no logic in the command (AGENT.md: a command holds no logic). |

**Trade-off:** The signature differs from the interface, and the unknown-name check of HookFlow is no longer reached through the CLI.

**Revisit when:** The interface is amended to an enum, or a hook is added that is not a plain name.

## <a id="d2"></a>📜 D2: How the command is registered

**Chosen:** `HookCommand().register(app)`, one command · **Where:** [`src/hscaffold/command/hscaffold.py:110`](../../../src/hscaffold/command/hscaffold.py#L110) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ `HookCommand().register(app)`, one command | The interface asks for one command with the inherited register. | No room for further sub-commands under hook. |
| A group with sub-commands, as RuleCommand does | Named by the worker as the other option. | Not chosen: the interface asks for one command with the inherited register. |

**Trade-off:** No room for further sub-commands under hook.

**Revisit when:** T3.13 adds hooks that need sub-commands.

## <a id="d3"></a>📜 D3: How the hook runs its async work

**Chosen:** `asyncio.run` inside the synchronous `answer` · **Where:** [`src/hscaffold/module/rule/hook/flow.py:149`](../../../src/hscaffold/module/rule/hook/flow.py#L149) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `asyncio.run` inside the synchronous `answer` | The signature stays synchronous as the interface asks. | `answer` cannot be called from a running event loop. |
| Make `answer` async; go through an AsyncRunnable | Named by the worker as the other option. | Not chosen: the signature stays synchronous as the interface asks. |

**Trade-off:** `answer` cannot be called from a running event loop.

**Revisit when:** A caller already inside an event loop needs the flow.

## <a id="d4"></a>📜 D4: How settings are loaded

**Chosen:** A private `_settings` helper returning None when the rules module is off · **Where:** [`src/hscaffold/module/rule/hook/flow.py:77`](../../../src/hscaffold/module/rule/hook/flow.py#L77) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ A private `_settings` helper returning None when the rules module is off | Keeps `answer` short, and the module being off is not an error. | None carries a meaning. |
| Inline in `answer`; raise an exception when the module is off | Named by the worker as the other option. | Not chosen: keeps `answer` short, and the module being off is not an error. |

**Trade-off:** None carries a meaning.

**Revisit when:** More than one off-state needs telling apart.

## <a id="d5"></a>📜 D5: How the format hook handles several files

**Chosen:** A private async `_format_one`; `decide` only loops and collects messages · **Where:** [`src/hscaffold/module/rule/hook/format/edited.py:103`](../../../src/hscaffold/module/rule/hook/format/edited.py#L103) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ A private async `_format_one`; `decide` only loops and collects messages | `decide` stays small and each helper logs at its own level (AGENT.md logging rules). | One extra method. |
| One long `decide`; a class per step | Named by the worker as the other option. | Not chosen: `decide` stays small and each helper logs at its own level (AGENT.md logging rules). |

**Trade-off:** One extra method.

**Revisit when:** Steps need to be reused by another hook.

## <a id="d6"></a>📜 D6: When the hook sets are read

**Chosen:** Lazily at the first `decide`, cached on `self.sets` · **Where:** [`src/hscaffold/module/rule/hook/format/edited.py:147`](../../../src/hscaffold/module/rule/hook/format/edited.py#L147) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Lazily at the first `decide`, cached on `self.sets` | No pack is read when formatting is off, and the files are read once. | State on the hook between calls. |
| Read in `__init__`; read on every `decide` | Named by the worker as the other option. | Not chosen: no pack is read when formatting is off, and the files are read once. |

**Trade-off:** State on the hook between calls.

**Revisit when:** A long-lived process needs to see a pack changing.

## <a id="d7"></a>📜 D7: How a formatter failure is told from a timeout

**Chosen:** Catch `SEFixedCommandUnstartable` and `TimeoutError`, then read `command.result.exit_code` · **Where:** [`src/hscaffold/module/rule/hook/format/edited.py:103`](../../../src/hscaffold/module/rule/hook/format/edited.py#L103) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Catch `SEFixedCommandUnstartable` and `TimeoutError`, then read `command.result.exit_code` | AGENT.md asks for specific catches. | An unforeseen exception from `execute` would propagate. |
| Catch a broad `Exception` | Named by the worker as the other option. | Not chosen: aGENT.md asks for specific catches. |

**Trade-off:** An unforeseen exception from `execute` would propagate.

**Revisit when:** A failure mode outside these shows up in use.

## <a id="d8"></a>📜 D8: How a linked worktree is found

**Chosen:** One `git rev-parse --path-format=absolute ...` call, then git dir against common dir · **Where:** [`src/hscaffold/module/rule/hook/check/change.py:53`](../../../src/hscaffold/module/rule/hook/check/change.py#L53) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ One `git rev-parse --path-format=absolute ...` call, then git dir against common dir | One process instead of three. | Needs Git 2.31 or later for `--path-format`. |
| Three git calls; look for a `.git` file | Named by the worker as the other option. | Not chosen: one process instead of three. |

**Trade-off:** Needs Git 2.31 or later for `--path-format`.

**Revisit when:** A supported Git is older than 2.31.

## <a id="d9"></a>📜 D9: How changed files are listed

**Chosen:** `status --porcelain -z` parsed by hand · **Where:** [`src/hscaffold/module/rule/hook/check/change.py:83`](../../../src/hscaffold/module/rule/hook/check/change.py#L83) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `status --porcelain -z` parsed by hand | One call, the same view as the spec. | A small parser, with the rename and copy entries to skip. |
| `git diff --name-only` plus `git ls-files --others` | Named by the worker as the other option. | Not chosen: one call, the same view as the spec. |

**Trade-off:** A small parser, with the rename and copy entries to skip.

**Revisit when:** The parser needs more status codes.

## <a id="d10"></a>📜 D10: How the verdict is built

**Chosen:** Failures as (name, message) pairs and a private `_decision` helper · **Where:** [`src/hscaffold/module/rule/hook/check/touched.py:121`](../../../src/hscaffold/module/rule/hook/check/touched.py#L121) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Failures as (name, message) pairs and a private `_decision` helper | `decide` stays short and the three verdicts sit in one place. | One more method. |
| Build the decision inline in `decide` | Named by the worker as the other option. | Not chosen: `decide` stays short and the three verdicts sit in one place. |

**Trade-off:** One more method.

**Revisit when:** A fourth verdict is added.

## <a id="d11"></a>📜 D11: How small helpers satisfy the logging rule

**Chosen:** Debug logs in `_command` and `_skip` · **Where:** [`src/hscaffold/module/rule/hook/check/touched.py:72`](../../../src/hscaffold/module/rule/hook/check/touched.py#L72) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Debug logs in `_command` and `_skip` | Satisfies the scanner with no exemption (memory: design fixes over exemptions). | Two extra log lines. |
| Exempt them from the silent-function scanner | Named by the worker as the other option. | Not chosen: satisfies the scanner with no exemption (memory: design fixes over exemptions). |

**Trade-off:** Two extra log lines.

**Revisit when:** The scanner's exempt kinds change.

## <a id="d12"></a>📜 D12: What the fix-round counter does on a file error

**Chosen:** `FixRound` logs and carries on · **Where:** [`src/hscaffold/module/rule/hook/check/round.py:53`](../../../src/hscaffold/module/rule/hook/check/round.py#L53) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `FixRound` logs and carries on | A hook must never break the worker. | The worst case is an extra fix round. |
| Raise an exception | Named by the worker as the other option. | Not chosen: a hook must never break the worker. |

**Trade-off:** The worst case is an extra fix round.

**Revisit when:** A failed counter write is seen to hide a loop.

## <a id="d13"></a>📜 D13: How the event's cwd is accepted

**Chosen:** `validate_cwd` converts a `PurePath` to str · **Where:** [`src/hscaffold/model/rule/hook/event/event.py:94-99`](../../../src/hscaffold/model/rule/hook/event/event.py#L94-L99) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `validate_cwd` converts a `PurePath` to str | The tests are not editable, and `cwd` stays a str as I-T13-01 says. | A path object is accepted as well as a string. |
| Change the test to pass a str; make `cwd` a Path field | Named by the worker as the other option. | Not chosen: the tests are not editable, and `cwd` stays a str as I-T13-01 says. |

**Trade-off:** A path object is accepted as well as a string.

**Revisit when:** The contract moves to Path.

## <a id="d14"></a>📜 D14: How the READMEs describe the hooks

**Chosen:** Describe the code as it is, in each README, and name `hscaffold hook` as the caller · **Where:** [`src/hscaffold/module/rule/README.md:295-296`](../../../src/hscaffold/module/rule/README.md#L295-L296) · **Source:** K19, K20, K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe the code as it is, in each README, and name `hscaffold hook` as the caller | TKT-29 wants every folder README in the root shape, and the review checked them against the code. | BR-F7-03 and the code still disagree for a tool that uv cannot start, which is a follow-up. |
| Copy BR-F7-03 wording that every missing tool exits 0; keep the old sentence that no command runs the hooks | Named by the worker as the other option. | Not chosen: tKT-29 wants every folder README in the root shape, and the review checked them against the code. |

**Trade-off:** BR-F7-03 and the code still disagree for a tool that uv cannot start, which is a follow-up.

**Revisit when:** The code changes to match BR-F7-03.

## <a id="d15"></a>📜 D15: How the tests are typed

**Chosen:** `Type[SEHookError]`, a stand-in module class, typed `HookEvent` fields · **Where:** [`tests/module/rule/hook/set/test_file.py:81`](../../../tests/module/rule/hook/set/test_file.py#L81) · **Source:** K03, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `Type[SEHookError]`, a stand-in module class, typed `HookEvent` fields | mypy passes with no suppression. | A stand-in class in a test. |
| `type: ignore`, `getattr`, `model_construct` | Named by the worker as the other option. | Not chosen: mypy passes with no suppression. |

**Trade-off:** A stand-in class in a test.

**Revisit when:** mypy rules change.

## <a id="d16"></a>📜 D16: What to do with the recorder docstring

**Chosen:** One docstring line re-wrapped, the FIX task's change already on HEAD · **Where:** [`src/hscaffold/orchestrator/journal/recorder.py`](../../../src/hscaffold/orchestrator/journal/recorder.py) · **Source:** FIX

| Option | For | Against |
| --- | --- | --- |
| ✅ One docstring line re-wrapped, the FIX task's change already on HEAD | The real fix is already committed, so only a wrap remains. | The ticket's commit would touch the orchestrator. |
| Merge the state and reason into one cause argument | Named by the worker as the other option. | Not chosen: the real fix is already committed, so only a wrap remains. |

**Trade-off:** The ticket's commit would touch the orchestrator.

**Revisit when:** Follow-up: revert the file.

## 🧐 Assumptions behind the choices

None.

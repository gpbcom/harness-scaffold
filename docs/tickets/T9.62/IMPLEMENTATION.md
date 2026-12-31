# 🎫 T9.62: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A worker with a failure only in others' files is let go, and its own failure goes back for at most two rounds (criteria 1 and 2 of [TICKET.md](TICKET.md)).
- The long-lived branches change only through pull requests, on plain Git too, and only a person may bypass the hooks ([BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).
- Hooks run through the `hscaffold` binary and never through a shell script (NFR-PLAT-06 of [platforms](../../specs/05-non-functional/platforms.md), Proposed); Windows is open ([Q10](../../specs/07-questions/q10-hooks-on-windows.md)).
- A command class holds no logic, five Python files per folder at most, and templates live in `conf/templates/<owner>/` ([`AGENT.md`](../../../AGENT.md)).
- A missing tool is a note, never a failure (BR-F7-03).
- Files held by open tickets (T9.39 and T9.54) were each given to one task only ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | What a generated Git hook contains | A shim that runs `hscaffold git-hook` | The logic in a shell script | The hooks need `hscaffold` on the path |
| [📜 D2](#d2) | How to tell whose failure it is | Read the paths the output names | Every failure blocks | An output format the patterns miss blocks |
| [📜 D3](#d3) | How the Git hooks are reached | A `git-hook` command of its own | A name of `hscaffold hook` | A second hook entry point |
| [📜 D4](#d4) | How the hosts get the new jobs | One template part per host, one renderer | Code that branches on the host | Host differences live in three scripts |
| [📜 D5](#d5) | The Python formatter's need of a project file | Removed for every project | A rule of the pre-commit hook alone | A less precise message without ruff |
| [📜 D6](#d6) | How CI settings reach Claude Code | A `settings_file` field of the request | Wire it into a CI run now | No code sets it yet |
| [📜 D7](#d7) | Which branch names the command README gives | Those of the configuration, with defaults | `develop` and `master` | A longer sentence |
| [📜 D8](#d8) | What the README says of the bypass | Git hooks read it, the agent hook refuses it | It also lifts the agent guard | A longer line |
| [📜 D9](#d9) | What the adapter README says of CI | No code sets the file yet | A CI run sends it today | A forward reference to a later ticket |

## <a id="d1"></a>📜 D1: What a generated Git hook contains

**Chosen:** a two-line shim per hook, installed in `.githooks/` with `core.hooksPath` · **Where:** [`src/hscaffold/module/rule/hook/git/setup/setup.py:47-68`](../../../src/hscaffold/module/rule/hook/git/setup/setup.py#L47-L68) · **Source:** plan (K12)

| Option | For | Against |
| --- | --- | --- |
| ✅ A shim that runs `hscaffold git-hook` | All logic is tested Python, as NFR-PLAT-06 proposes; the folder name is one the adoption reader already knows ([`src/hscaffold/module/adoption/pipeline/hook/hook.py:42`](../../../src/hscaffold/module/adoption/pipeline/hook/hook.py#L42)) | The shim is still `#!/bin/sh`, and the hooks fail without `hscaffold` on the path |
| The logic in a shell script | Needs no installed engine | Against NFR-PLAT-06, and untestable by the Python suite |

**Trade-off:** a clone must have the engine installed, which a project using its harness has.

**Revisit when:** [Q10](../../specs/07-questions/q10-hooks-on-windows.md) is answered and Windows needs another form.

## <a id="d2"></a>📜 D2: How to tell whose failure it is

**Chosen:** read the paths a failed check names and compare them with the plan and the open tickets, carrying over the bootstrap's patterns · **Where:** [`src/hscaffold/module/rule/hook/check/failure/failure.py:36-44`](../../../src/hscaffold/module/rule/hook/check/failure/failure.py#L36-L44) · **Source:** plan (K10, K11)

| Option | For | Against |
| --- | --- | --- |
| ✅ Judge the named paths | Meets [UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) criterion 8; the patterns come from [`.claude/scripts/bootstrap_harness/hooks/touched/failure_classifier.py:14`](../../../.claude/scripts/bootstrap_harness/hooks/touched/failure_classifier.py#L14) | Depends on the output formats of mypy, ruff and pytest |
| Keep every failure blocking | No parsing | Sends a worker back for files it must not edit |

**Trade-off:** when no path is named, or the plan cannot be read, the failure blocks, which is the safe side.

**Revisit when:** a language pack adds a check whose output these patterns do not read.

## <a id="d3"></a>📜 D3: How the Git hooks are reached

**Chosen:** `hscaffold git-hook <name>`, in the sub-folder `command/rule/git/` · **Where:** [`src/hscaffold/command/rule/git/git.py:15-66`](../../../src/hscaffold/command/rule/git/git.py#L15-L66) · **Source:** plan (K13)

| Option | For | Against |
| --- | --- | --- |
| ✅ A command of its own | Git gives ref lines or nothing, which this reads | One more command in the help |
| A name of `hscaffold hook` | One entry for all hooks, as [REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) words it | `HookFlow` reads an AI tool's JSON event, which Git does not send |

**Trade-off:** two hook entry points, each with one input format.

**Revisit when:** the hook catalogue must list the Git hooks under one command.

## <a id="d4"></a>📜 D4: How the hosts get the new jobs

**Chosen:** `pull.yml` and `automerge.yml` parts per host, filled by one renderer built like the rebase job · **Where:** [`src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py:73-91`](../../../src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py#L73-L91) · **Source:** plan (K14)

| Option | For | Against |
| --- | --- | --- |
| ✅ One part per host | The code has no branch on a host's name, the existing rule of the pipeline render | The GitLab and Bitbucket parts hold Python scripts inside YAML |
| A branch on the host in the renderer | Shared merge logic in Python | Breaks the rule that hosts differ only by their templates |

**Trade-off:** the hosts do not behave the same: Bitbucket has no labels, so the request is a `[label]` mark in the title ([`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/automerge.yml:71`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/automerge.yml#L71)) and does not pin the merged commit ([`src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/automerge.yml:84`](../../../src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/automerge.yml#L84)); GitLab merges only with its own token ([`src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/automerge.yml:27-30`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/automerge.yml#L27-L30)).

**Revisit when:** the Bitbucket degradations in the follow-ups of [EXPLAIN.md](EXPLAIN.md) are taken up.

## <a id="d5"></a>📜 D5: The Python formatter's need of a project file

**Chosen:** remove the `needs` entry from the Python pack's `ruff format` formatter · **Where:** [`src/hscaffold/conf/app.yaml:6933-6936`](../../../src/hscaffold/conf/app.yaml#L6933-L6936) · **Source:** read from the diff (task K23, raised as a follow-up by the reviewer)

| Option | For | Against |
| --- | --- | --- |
| ✅ Remove the need for every project | The staged files are formatted in a project that is not a uv project, so the parity test of [`tests/e2e/parity/git/test_flow.py:133`](../../../tests/e2e/parity/git/test_flow.py#L133) passes | Also changes `format-edited`; without ruff the message no longer names the missing need |
| A rule of the pre-commit hook alone | Leaves `format-edited` as it was | A second reading of the same hook set |

**Trade-off:** a simpler hook set for a less precise message. No agent reported this choice, so why the second option was not taken is an open point.

**Revisit when:** a project without ruff reports an unclear failure.

## <a id="d6"></a>📜 D6: How CI settings reach Claude Code

**Chosen:** an optional `settings_file` of the request, passed as `--settings`, and a separate report of the tools without a CI file · **Where:** [`src/hscaffold/extension/adapter/ai/claude/claude.py:330-331`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L330-L331) · **Source:** plan (K16 to K18)

| Option | For | Against |
| --- | --- | --- |
| ✅ Field and report only | No agent is started in CI in this repository; T9.39 held the generation step when the plan was made | Criteria 9 and 12 are met by parts that nothing calls yet |
| Wire both into a CI run and the generation | A person would see the lack | Needed a file another ticket held, and an agent start that does not exist |

**Trade-off:** the wiring is left to a later ticket.

**Revisit when:** a ticket starts agents in CI. T9.39 has merged, so the report can be wired into generation.

## <a id="d7"></a>📜 D7: Which branch names the command README gives

**Chosen:** the main and development branches of the configuration, with their defaults · **Where:** [`src/hscaffold/command/README.md:1139-1141`](../../../src/hscaffold/command/README.md#L1139-L1141) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the configured branches | Matches what `GitHook.long_lived` reads ([`src/hscaffold/module/rule/hook/git/git.py:53-77`](../../../src/hscaffold/module/rule/hook/git/git.py#L53-L77)), and stays right if the configuration changes | A longer sentence |
| Keep `develop` and `master` | Short | Wrong for the default, which is `main` |

**Trade-off:** length for accuracy.

**Revisit when:** the long-lived branches are no longer configurable.

## <a id="d8"></a>📜 D8: What the README says of the bypass

**Chosen:** the Git hooks are the only readers of the bypass setting, and the agent hook refuses an agent command that sets it · **Where:** [`src/hscaffold/module/rule/README.md:171-175`](../../../src/hscaffold/module/rule/README.md#L171-L175) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Reword the sentence | Matches [`src/hscaffold/module/rule/hook/guard/git/git.py:283-284`](../../../src/hscaffold/module/rule/hook/guard/git/git.py#L283-L284) | A longer line |
| Say the setting also lifts the agent guard | No edit | The code contradicts it |
| Drop the sentence | Shorter | The person would not learn of the bypass from this page |

**Trade-off:** length for accuracy.

**Revisit when:** the agent guard or the hooks change who reads the setting.

## <a id="d9"></a>📜 D9: What the adapter README says of CI

**Chosen:** the CI settings file is passed through `settings_file`, which no code sets yet · **Where:** [`src/hscaffold/extension/adapter/ai/claude/README.md:342-346`](../../../src/hscaffold/extension/adapter/ai/claude/README.md#L342-L346) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe the current code | Accurate | Refers forward to an unnamed later ticket |
| Say a CI run sends the file | Reads as finished | False today |

**Trade-off:** a forward reference for accuracy.

**Revisit when:** a ticket starts agents in CI (see [D6](#d6)).

## 🧐 Assumptions behind the choices

- Agents are not started in CI yet (TKT-31 and TKT-32 are dormant in this repository), so the CI settings file is declared and generated but no request passes it. The claude adapter README now says exactly this: supports [D6](#d6) and [D9](#d9).

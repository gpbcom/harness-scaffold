# 🎫 T3.30: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- An agent's `--yes` is refused naming the rule, and the person's `--yes` writes with no question (acceptance criteria 1 and 2 of [TICKET.md](TICKET.md), [BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
- The engine's own repository is never managed while dogfooding is off, and any other project is unaffected (criteria 4 and 5, [BR-F3-09](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md)).
- A project that sets no new key behaves as today and its existing tests pass as they are (criterion 7), so Upgrade's messages and exit codes stay.
- The files written are the files previewed ([REQ-T07-06](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md), [REQ-T07-08](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md)).
- The hook is in the catalogue of [REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) and fails closed like the other guards.
- [`AGENT.md`](../../../AGENT.md): one class per file, no nested functions, Pydantic models in `model/`, no mocks in tests, `match` on enums.
- `HarnessConfig` is held by T3.37 and cannot change in this ticket.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How `dogfooding` is read | Raw YAML in `OwnRepositoryGuard` | Add the field to `HarnessConfig` | `dogfooding: true` is then refused by the config loader |
| [📜 D2](#d2) | How the own repository is recognised | [`pyproject.toml`](../../../pyproject.toml) name, plus the `origin` last segment when present | Name only, or origin only | Name alone decides with no origin |
| [📜 D3](#d3) | Where the guard is called | First in `upgrade` and `uninstall`, and in every change set | Inside the per-scope work | Upgrade checks even with no scope given |
| [📜 D4](#d4) | How Upgrade uses the new write question | Only the question goes through `WriteApproval` | `WriteApproval.settle` for exit codes too | The answer match is duplicated |
| [📜 D5](#d5) | What `guard-confirm` detects | First `hscaffold` word, then `--yes`, `-y`, `--yes=` after it | Any word of the command | Clusters such as `-qy` are not caught |
| [📜 D6](#d6) | Where `guard-confirm` sits in the code | A guard of its own beside `guard-git`, sharing its kind | A branch inside `GuardGitHook` | `_program` is copied |
| [📜 D7](#d7) | How each AI tool wires it | Same event and matcher as `guard-git` | A different matcher | A shell guard event with no command is refused |
| [📜 D8](#d8) | How a change set is modelled | Two Pydantic models limited to harness folders | One list of paths | A hard-coded tuple of folders |
| [📜 D9](#d9) | What a change set writes | The preview's pending files only, through `Generation` | Recompute each file before writing | None beyond reading the files once |
| [📜 D10](#d10) | How git is run to read the origin | `GitCommandFactory` on a one-worker thread | `subprocess` | A thread |
| [📜 D11](#d11) | Where the approval code lives | Three classes in `module/lifecycle/approval/` | Inside `Upgrade` | READMEs say more than the code wires |
| [📜 D12](#d12) | How the tests are built | Real git repositories and real files, helpers beside the tests | Mocks, shared fixtures | Some duplication |

## <a id="d1"></a>📜 D1: How `dogfooding` is read

**Chosen:** the guard reads the raw YAML of `harness.yaml` · **Where:** [`src/hscaffold/module/lifecycle/approval/repository/repository.py:125`](../../../src/hscaffold/module/lifecycle/approval/repository/repository.py#L125) · **Source:** PLAN, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Raw YAML | Needs no change to `HarnessConfig`, which T3.37 holds, and an unreadable file counts as off, the conservative answer. | Two readers of one file. |
| A `dogfooding` field in `HarnessConfig` | One typed reader. | The file is held by another ticket and cannot be touched here. |

**Trade-off:** `HarnessConfig` forbids unknown keys, so `dogfooding: true` passes the guard and is then refused by `_load_config` (exit 2). BR-F3-09 keeps dogfooding off until P5, so the refusal is the intended state for now.

**Revisit when:** T3.37 releases `config.py`; add the field with default false.

## <a id="d2"></a>📜 D2: How the own repository is recognised

**Chosen:** the `[project]` name of [`pyproject.toml`](../../../pyproject.toml) must be `harness-scaffold`, and the `origin` remote's last segment too when there is one · **Where:** [`src/hscaffold/module/lifecycle/approval/repository/repository.py:103`](../../../src/hscaffold/module/lifecycle/approval/repository/repository.py#L103) · **Source:** TICKET.md assumptions, K02, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Name, then origin | Both are the recognition BR-F3-09 proposes; a fork or clone with a different origin is not refused. | With no origin the name alone decides. |
| Name only | Needs no Git. | A project that copies the name is refused. |
| Origin only | Identifies the remote. | Needs Git and a remote, and fails on a fresh clone with none. |

**Trade-off:** the comparison is case-insensitive and accepts a URL with or without a git suffix, which leans to refusing. A malformed or missing file means "not own", and a missing Git means the name decides.

**Revisit when:** BR-F3-09 stops being Proposed and fixes another recognition.

## <a id="d3"></a>📜 D3: Where the guard is called

**Chosen:** first in `upgrade()` unless the scope is global, in `uninstall()` for the project scope only, and in `ChangeSetApproval.apply` · **Where:** [`upgrade.py:551-552`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L551-L552), [`uninstall.py:343-344`](../../../src/hscaffold/module/lifecycle/uninstall/uninstall.py#L343-L344), [`change.py:136`](../../../src/hscaffold/module/lifecycle/approval/change/change.py#L136) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One check before anything runs | Nothing is printed or written, dry runs included. | `upgrade` checks even when no scope is given. |
| Check inside `_upgrade_scope` | Checks only scopes that write. | A line could be printed before the refusal. |

**Trade-off:** the guard runs before `harness.yaml` is read. The global scope is exempt, as it holds no project.

**Revisit when:** the guard must also cover `init`, the spec-folder generation and the skill install (a follow-up).

## <a id="d4"></a>📜 D4: How Upgrade uses the new write question

**Chosen:** `Upgrade` keeps its own `match` on the answer and its constants; only the question goes through `WriteApproval.confirm` · **Where:** [`src/hscaffold/module/lifecycle/upgrade/upgrade.py:441-458`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L441-L458) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Own match | Messages and exit codes stay exactly as before, as criterion 7 requires. | Duplicates [`approval.py:65`](../../../src/hscaffold/module/lifecycle/approval/approval.py#L65). |
| `WriteApproval.settle` | One place for the exit codes. | Its texts differ from Upgrade's. |

**Trade-off:** a small duplication to keep Upgrade's tests unchanged.

**Revisit when:** Upgrade's messages may change.

## <a id="d5"></a>📜 D5: What `guard-confirm` detects

**Chosen:** for each simple command, the first word whose base name is `hscaffold`, then `--yes`, `-y` or `--yes=...` in the later words · **Where:** [`src/hscaffold/module/rule/hook/guard/confirm/confirm.py:70`](../../../src/hscaffold/module/rule/hook/guard/confirm/confirm.py#L70) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ After the program | Other programs' `-y` stays allowed, and a wrapper such as `env hscaffold` is caught. | `sudo -y hscaffold` is not caught, nor a cluster like `-qy`. |
| Any word of the command | Catches more. | Refuses `apt -y`, which is not the engine's. |

**Trade-off:** a narrow, predictable rule. The reviewer lists the bypass surface first under "Look at first".

**Revisit when:** a bypass is found; the follow-up already names `-qy`.

## <a id="d6"></a>📜 D6: Where `guard-confirm` sits in the code

**Chosen:** a `GuardHook` of its own with `BEFORE_SHELL`, sharing the case of `guard-git` · **Where:** [`src/hscaffold/model/module/rule/hook/event/event.py:223`](../../../src/hscaffold/model/module/rule/hook/event/event.py#L223), [`src/hscaffold/module/rule/hook/flow.py:88`](../../../src/hscaffold/module/rule/hook/flow.py#L88) · **Source:** K13, K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate class, shared kind | REQ-T13-01 lists one hook per name; the shared case is shorter. | `_program` is copied from `GuardGitHook`; the kinds cannot differ without splitting the case. |
| Branch inside `GuardGitHook` | No copy. | Two rules in one hook, and one name for two refusals. |
| Move `_program` to a base class | No copy. | Those files are outside the brief. |

**Trade-off:** a copy, recorded as a follow-up.

**Revisit when:** the two hooks need different kinds.

## <a id="d7"></a>📜 D7: How each AI tool wires it

**Chosen:** the same event and matcher as `guard-git` in each tool, and a shell guard event with no command refused · **Where:** [`claude/hook/mapping.py:30`](../../../src/hscaffold/extension/adapter/ai/claude/hook/mapping.py#L30), [`hook.py:240`](../../../src/hscaffold/extension/adapter/ai/hook.py#L240) · **Source:** K07, K15, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Beside `guard-git` | Both hooks see every shell command; fails closed. | Claude's check flags a settings object with `guard-git` and no `guard-confirm` ([`claude.py:377`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L377)). |
| Always require it | Simpler check. | Would flag the CI settings, which carry neither. |

**Trade-off:** the CI settings stay clean.

**Revisit when:** a tool gains a different shell event.

## <a id="d8"></a>📜 D8: How a change set is modelled

**Chosen:** `RequiredChange` and `RequiredChangeSet`, limited to `.claude/`, `.github/` and the Git hook folders, no path twice · **Where:** [`src/hscaffold/model/module/lifecycle/approval/change/change.py:36`](../../../src/hscaffold/model/module/lifecycle/approval/change/change.py#L36), [`set.py:50`](../../../src/hscaffold/model/module/lifecycle/approval/change/set/set.py#L50) · **Source:** PLAN, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Two models, a tuple of folders | Names each file and its caller, as REQ-T07-08 asks; refuses a stray path. | The tuple is hard-coded in Python. |
| `conf/` catalogue | Follows the data rule of [`AGENT.md`](../../../AGENT.md). | Not done here. |

**Trade-off:** the validators return the raw value and let Pydantic build the nested models; the duplicate check loops so its message names the first duplicate.

**Revisit when:** other tools' folders belong in the list (follow-up).

## <a id="d9"></a>📜 D9: What a change set writes

**Chosen:** the preview's pending files, matched by path, written through `Generation` · **Where:** [`src/hscaffold/module/lifecycle/approval/change/change.py:136`](../../../src/hscaffold/module/lifecycle/approval/change/change.py#L136) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Pending paths of the preview | The write equals what the person saw, with no second disk read. | None found. |
| Recompute each file's kind | Fresh state. | A file could change between preview and write. |

The preview is sorted by iterating the model's already sorted `paths` over a dict, as a nested sort key function is banned.

**Trade-off:** one extra dict.

**Revisit when:** a caller needs the write to detect a change after the preview.

## <a id="d10"></a>📜 D10: How Git is run to read the origin

**Chosen:** `GitCommandFactory` on a one-worker thread with `asyncio.run`, as `PlainRepository` does · **Where:** [`src/hscaffold/module/lifecycle/approval/repository/repository.py:76`](../../../src/hscaffold/module/lifecycle/approval/repository/repository.py#L76) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Factory and thread | Follows the runnable-factory and process-runnable rules, and works inside a running loop. | A thread. |
| `subprocess` | Simpler. | Breaks the process rule of [`AGENT.md`](../../../AGENT.md). |
| `asyncio.run` directly | No thread. | Fails inside a running event loop. |

**Trade-off:** a thread for a one-off read.

**Revisit when:** the engine gets one shared Git reader.

## <a id="d11"></a>📜 D11: Where the approval code lives, and how it is documented

**Chosen:** three classes in `module/lifecycle/approval/`, one table and one flowchart in the module README, a class diagram in the model README · **Where:** [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) · **Source:** K17, K18, K19

| Option | For | Against |
| --- | --- | --- |
| ✅ One README section | One place to read the write path. | The folder has no README of its own. |
| A README per class | Smaller pages. | The brief did not ask for it. |

**Trade-off:** the README wording "every write goes through it" overstates what is wired, and stale "Hooks that do not exist yet" lines remain. Both are follow-ups.

**Revisit when:** a real caller builds a change set.

## <a id="d12"></a>📜 D12: How the tests are built

**Chosen:** real git repositories in `tmp_path`, a real missing executable for "Git cannot run", real files compared before and after, and local helpers per test file · **Where:** [`tests/module/lifecycle/approval/repository/test_repository.py:22`](../../../tests/module/lifecycle/approval/repository/test_repository.py#L22), [`tests/module/lifecycle/approval/change/helpers.py:67`](../../../tests/module/lifecycle/approval/change/helpers.py#L67) · **Source:** K01 to K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Real things, local helpers | [`AGENT.md`](../../../AGENT.md) prefers them to mocks; the five-files limit holds. | Needs Git installed; some helpers are duplicated. |
| Mocks or a fake git | No dependency. | Not used in this repository. |
| Shared base test class | Less duplication. | Breaks one class per file. |

**Trade-off:** one weak test: the global-scope test catches every exception (follow-up).

**Revisit when:** the global-scope outcome is pinned.

## 🧐 Assumptions behind the choices

- `dogfooding` read raw while `HarnessConfig` refuses it: supports [D1](#d1).
- A root with no [`pyproject.toml`](../../../pyproject.toml) is not own, and the name alone decides with no origin: supports [D2](#d2).
- The guard runs before the config in `upgrade`, global scope exempt: supports [D3](#d3).
- Claude flags `guard-confirm` only when `guard-git` is wired: supports [D7](#d7).
- The written files are the preview's pending ones: supports [D9](#d9).

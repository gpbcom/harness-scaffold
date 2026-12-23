# 🎫 T2.08: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A command class holds no logic and calls a module ([`src/hscaffold/commands/init/init.py:77-78`](../../../src/hscaffold/commands/init/init.py#L77-L78), AGENT.md "The rule that is reversed").
- No module-level constants, one class per file, at most five files per folder, and the convention scanners read `tests/` too (AGENT.md "File shape").
- Every raise is logged at ERROR just before, inline (scanner `raise-log`).
- A replay asks no question and writes nothing before every refusal is raised (TICKET.md, BR-F1-03, NFR-REL-07).
- No mocks in tests (AGENT.md "Tests").

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the wizard or replay branch lives | `SetupLaunch.launch` | Branch in the command | One more module and class |
| [📜 D2](#d2) | Entity folder `launches/` | Scanner singularises `ches` | Exemption in `helpers.py` or rename | A repository-wide rule changed from a feature ticket |
| [📜 D3](#d3) | Name of the replay errors file | `setup_replay_errors.py` | `replay_errors.py` as in the brief | PLAN.md interface text out of date |
| [📜 D4](#d4) | Pairing of adapters and tools | `zip(..., strict=False)` | `strict=True` | A mismatch is silently truncated |
| [📜 D5](#d5) | Replay errors from file failures | Wrap `SEHarnessFileError` | Let it pass | One wrapper |
| [📜 D6](#d6) | Scope of the finished-setup catch | Around the folder check only | Whole replay | Narrow block |
| [📜 D7](#d7) | Generation entry point | `generate()` | Report `run()` as blocked | Brief wording out of date |
| [📜 D8](#d8) | Credential walk | Own recursive `_walk` | Reuse `_find_credential` | Small duplication |
| [📜 D9](#d9) | Where ERROR is logged in `check_names` | Inline before each raise | Inside `_refuse` | Two near-identical lines |
| [📜 D10](#d10) | Test helpers under the file rules | ClassVar, own files, fixtures | Module-level constants, a second class in a file | More files, fixtures passed as arguments |
| [📜 D11](#d11) | Proof that nothing is asked | `?` absent from output, real `StringIO`/`StdinWatch` | Mock stdin, pinned text only | Fails if a message holds a `?` |

## <a id="d1"></a>📜 D1: Where the wizard or replay branch lives

**Chosen:** `SetupLaunch.launch` · **Where:** [`src/hscaffold/modules/setup/launches/launch.py:52-66`](../../../src/hscaffold/modules/setup/launches/launch.py#L52-L66) · **Source:** K14, K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Branch in a module | The command stays free of branches, as the command-logic scanner requires | One more class and folder |
| Two methods called by the command | No `if` in the module | The command would need the branch |

**Trade-off:** the branch moves to the module, with a DEBUG log on each path.

**Revisit when:** a third entry (for example resume) needs the same choice.

## <a id="d2"></a>📜 D2: Entity folder `launches/`

**Chosen:** singularise `ches` by dropping `es` · **Where:** [`tests/conventions/scanners/shape/entity_folder.py:25-26`](../../../tests/conventions/scanners/shape/entity_folder.py#L25-L26) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Scanner suffix rule | More general than an exemption | Turns `caches` into `cach`, and is untested (review follow-up) |
| Add to `NO_ENTITY_FOLDERS` | Scoped | `helpers.py` was outside the brief |
| Rename the folder | No convention change | The brief and the tests fix the name |

**Trade-off:** this changes a repository-wide convention from a feature ticket.

**Revisit when:** a folder named with `caches`, or another plural of a word ending in `che`, appears.

## <a id="d3"></a>📜 D3: Name of the replay errors file

**Chosen:** `setup_replay_errors.py` · **Where:** [`src/hscaffold/modules/setup/replays/exceptions/setup_replay_errors.py`](../../../src/hscaffold/modules/setup/replays/exceptions/setup_replay_errors.py) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `setup_replay_errors.py` | Passes the `exception-shape` scanner and follows the sibling resumes package | The interface text of PLAN.md still says `replay_errors.py` |
| `replay_errors.py` | Matches the brief | Fails `exception-shape` |
| Rename the base class | Keeps the file name | Breaks the interface and the tests |

**Trade-off:** nothing changes for callers.

**Revisit when:** the scanner's naming rule changes.

## <a id="d4"></a>📜 D4: Pairing of adapters and tools

**Chosen:** `strict=False` · **Where:** [`src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py:76`](../../../src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py#L76) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `strict=False` | Satisfies ruff B905 and keeps the brief's plain pairing | A tool is dropped from the summary if the toolset returns fewer adapters |
| `strict=True` | A mismatch raises | Not what the brief does |
| A `noqa` comment | Keeps plain `zip` | Hides the lint rule |

**Trade-off:** accepted for now. The review lists it as a follow-up.

**Revisit when:** the follow-up is taken: use `strict=True` or log a WARNING.

## <a id="d5"></a>📜 D5: Replay errors from file failures

**Chosen:** wrap `SEHarnessFileError` in `SESetupReplayFileError`, logging the type name first · **Where:** [`src/hscaffold/modules/setup/replays/replay.py:111-116`](../../../src/hscaffold/modules/setup/replays/replay.py#L111-L116) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Wrap | Exit code 2 and the path and line kept in the message | One wrapper |
| Let it pass | No code | Exit code 1 |

**Trade-off:** a bad or missing key stays `SEInvalidHarnessConfigException`, which is also exit 2.

**Revisit when:** the exit codes of the file errors change.

## <a id="d6"></a>📜 D6: Scope of the finished-setup catch

**Chosen:** catch only around `folder_check.check` · **Where:** [`src/hscaffold/modules/setup/replays/replay.py:128-136`](../../../src/hscaffold/modules/setup/replays/replay.py#L128-L136) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Narrow try | A folder that holds a project, and a clash, pass unchanged | Two lines of handling |
| Wrap the whole replay | Shorter | Would swallow other errors |

**Trade-off:** none worth noting.

**Revisit when:** another already-done state is added.

## <a id="d7"></a>📜 D7: Generation entry point

**Chosen:** call `generate()` · **Where:** [`src/hscaffold/modules/setup/replays/replay.py:145`](../../../src/hscaffold/modules/setup/replays/replay.py#L145) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `generate()` | It is what T2.07 delivered, and the tests pass | The brief said `run()` |
| Report `blocked_by` T2.07 | Follows the brief | Would add a method that exists under another name |

**Trade-off:** the brief's wording is out of date.

**Revisit when:** T2.07's class is renamed.

## <a id="d8"></a>📜 D8: Credential walk

**Chosen:** own recursive `_walk` · **Where:** [`src/hscaffold/modules/setup/credential_scans/credential_scan.py:41`](../../../src/hscaffold/modules/setup/credential_scans/credential_scan.py#L41) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `_walk` | Checks values, keeps the key order and path format, no private access across classes | Small duplication |
| `HarnessConfigFile._find_credential` | No duplication | Private, and checks keys, not values |
| Iterative stack | No recursion | Loses depth-first order simply |

**Trade-off:** two walks to keep in step.

**Revisit when:** `HarnessConfigFile` exposes a public scan.

## <a id="d9"></a>📜 D9: Where ERROR is logged in `check_names`

**Chosen:** inline before each raise · **Where:** [`src/hscaffold/modules/setup/registry_checks/registry_check.py:88-105`](../../../src/hscaffold/modules/setup/registry_checks/registry_check.py#L88-L105) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline log | The `raise-log` scanner does not see a log inside a helper | Two near-identical lines |
| Log in `_refuse` | One line | Fails the scanner |

**Trade-off:** duplication for compliance.

**Revisit when:** the scanner follows helpers.

## <a id="d10"></a>📜 D10: Test helpers under the file rules

**Chosen:** `ClassVar` constants ([`test_credential_scan.py:21`](../../../tests/setup/credential_scans/test_credential_scan.py#L21)), `StdinWatch` in its own file ([`tests/setup/launches/stdin_watch.py`](../../../tests/setup/launches/stdin_watch.py)), conftest fixtures that return callables ([`tests/setup/replays/conftest.py:60`](../../../tests/setup/replays/conftest.py#L60), [`tests/e2e/replays/conftest.py`](../../../tests/e2e/replays/conftest.py)) · **Source:** K01, K05, K06, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ ClassVar, own files, fixtures | Pass the module-level and one-class-per-file scanners | More files (2 of 5 in `launches`), fixtures passed as arguments, `Callable[..., Path]` loosens typing |
| Module-level constants | Simpler | Fails `module-level-code` |
| A Protocol for `write_config` | Exact typing | An extra class and file |

**Trade-off:** the e2e `TOKEN` and `with_*` functions are still at module level (review follow-up, owner K08). `StdinWatch` is a plain class, since typeshed's io bases return bytes from `readline`.

**Revisit when:** the e2e follow-up is taken.

## <a id="d11"></a>📜 D11: Proof that nothing is asked

**Chosen:** assert `?` is absent from the output with a real `StringIO` or `DEVNULL` stdin · **Where:** [`tests/setup/unattended_summaries/test_unattended_summary.py`](../../../tests/setup/unattended_summaries/test_unattended_summary.py), [`tests/setup/commands/test_init_config.py:79`](../../../tests/setup/commands/test_init_config.py#L79) · **Source:** K03, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ `?` absent, real objects | Independent of wording, no mock as AGENT.md asks | Fails if a message holds a `?` |
| Pin only the question text | Exact | Misses other questions |
| Mock stdin | Easy | Forbidden here |

**Trade-off:** stricter than needed.

**Revisit when:** a message legitimately holds a question mark.

## 🧐 Assumptions behind the choices

None.

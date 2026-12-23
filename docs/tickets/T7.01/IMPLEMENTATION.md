# 🎫 T7.01: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The scan changes nothing, shows each unreadable file as "not read" and never prints or logs a secret (acceptance criteria 2, 4 and 6 of [TICKET.md](TICKET.md)).
- A pack or adapter is asked through the registry, with no name of one in the scan's code, and a failing one is "not scanned" (criteria 7 and 8, REQ-T01-05).
- A rule with no source or a source with no path is refused with the field name (criterion 9, BR-F2-02).
- A later ticket adds its step with no change to the scan (criterion 10).
- The convention tests of [`AGENT.md`](../../../AGENT.md) apply: one class per file, no nested function, no underscore attribute, no `object` or `Any` in an annotation, a logger for every class that logs, no module-level code.
- Python models are Pydantic, in `model/`, and never log (D37); layers go `command` to `module` to `engine` to `extension` (D54).
- The roadmap row names the folders `module/adoption/scan/` and `model/adoption/scan/`, which the plan placed under `model/module/adoption/` to follow the layout.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the scan asks packs and adapters | One generic `PluginRoll` that turns any failure into a gap | Each finder catches its own errors | A broad `except Exception` |
| [📜 D2](#d2) | How an adapter says which remote it claims | Constants and two methods on the base adapter | Per-adapter overrides or abstract methods | An adapter cannot customise matching without overriding |
| [📜 D3](#d3) | How the registry of steps is built | A dict by stage, sorted at read time, fed by `STEPS` | A list sorted on register | Rebuilt on each `steps()` call |
| [📜 D4](#d4) | Where the post-scan decisions live | In the flow loop, triggered by the `SCAN` stage | Scan first, then loop over the others | Flow coupled to `AdoptStage.SCAN` |
| [📜 D5](#d5) | How the flow runs a step | `step.execute()` through a factory | `initialize`, `run`, `close` by hand | None of note |
| [📜 D6](#d6) | How a secret is detected | Token prefixes plus a mixed letters-and-digits run | One regex per prefix, or entropy | False positives on long mixed names |
| [📜 D7](#d7) | What a refusal says about a secret | Never quotes the value | A masked value | Less specific messages |
| [📜 D8](#d8) | How the Git remote is read | Local Git commands and a parser | Ask the network, or a regex only | No `insteadOf` forms |
| [📜 D9](#d9) | How the project tree is walked | One lazy `os.walk`, links checked, reads only on demand | Open every file in the walk | Public cache attributes |
| [📜 D10](#d10) | How findings models are configured | Each repeats its `ConfigDict` | Subclass `HarnessSection` | Five copies of the config |
| [📜 D11](#d11) | How the Python pack recognises a folder | A `PythonRecogniser` called by `recognise` | Logic inside `PythonPack` | An extra folder |
| [📜 D12](#d12) | How `AdoptCommand` runs the flow | One `asyncio.run`, like `InitCommand` | An `AsyncRunnable` factory in the command | Duplicated Ctrl+C handling |
| [📜 D13](#d13) | How the scan is displayed | Plain label and value tables | `LineKind` badges as the mock-up | No ok or skip marks |
| [📜 D14](#d14) | Gaps of the scan | De-duplicated by JSON dump after all finders ran | De-duplicate in each finder | One small helper |
| [📜 D15](#d15) | How tests build secrets and fixtures | Joined fake tokens, real files in `tmp_path`, no mocks | Literal tokens, fake file systems | Skips when run as root |

## <a id="d1"></a>📜 D1: How the scan asks packs and adapters

**Chosen:** one generic `PluginRoll` · **Where:** [`src/hscaffold/module/adoption/scan/plugin/plugin.py:116`](../../../src/hscaffold/module/adoption/scan/plugin/plugin.py#L116) · **Source:** K24, K26

| Option | For | Against |
| --- | --- | --- |
| ✅ One `PluginRoll[PluginT]` with a broad `except Exception` | One place for criterion 7, a failed plugin is never asked again, only the type name of a non-`SEException` is kept so no file content leaks | A broad catch, which AGENT.md allows only where any failure must be reported; `KeyboardInterrupt` still passes |
| Catch only `SEException` and known types | Stricter | A third-party plugin can raise anything, and the scan would end |

**Trade-off:** any third-party failure is a gap, and the plugin instances stay in memory.

**Revisit when:** the plugin interfaces fix the errors a plugin may raise.

## <a id="d2"></a>📜 D2: How an adapter says which remote it claims

**Chosen:** `DISPLAY_NAME`, `REMOTE_HOSTS`, `CI_PATHS`, `claims_remote` and `ci_files` once on the base · **Where:** [`src/hscaffold/extension/adapter/git/host.py:129`](../../../src/hscaffold/extension/adapter/git/host.py#L129) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Defaults in the base, adapters declare constants | No duplication, and the plain adapter inherits empty defaults; `ci_files` uses `Path.glob`, keeps files, de-duplicates and sorts | Matching cannot be customised without overriding; patterns must stay relative |
| Per-adapter overrides | Free matching | Three copies of the same logic |
| Abstract methods | Forces every adapter to answer | Breaks the adapters of earlier phases and the plain adapter |

**Trade-off:** a simple data declaration for the three shipped adapters.

**Revisit when:** a host needs a claim that a host name cannot express.

## <a id="d3"></a>📜 D3: How the registry of steps is built

**Chosen:** a dict by stage, sorted by `AdoptStage` at read time, filled from `STEPS` through `register` · **Where:** [`src/hscaffold/module/adoption/step/registry/registry.py:28`](../../../src/hscaffold/module/adoption/step/registry/registry.py#L28) · **Source:** K32, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Dict by stage | Duplicate check is O(1), order independent of registration (criterion 10), the constructor reuses `register` so duplicates are refused everywhere | The list is rebuilt on each `steps()` call; the constructor can raise |
| List sorted on register | Cheaper reads | The duplicate check scans the list |
| Registration order | Simplest | The order of FL-F2-01 would depend on who registers first |

**Trade-off:** a later ticket adds one class and one `STEPS` entry, and the scan does not change.

**Revisit when:** a stage needs several steps.

## <a id="d4"></a>📜 D4: Where the post-scan decisions live

**Chosen:** in `_adopt`, on the `SCAN` stage · **Where:** [`src/hscaffold/module/adoption/flow/flow.py:139`](../../../src/hscaffold/module/adoption/flow/flow.py#L139) · **Source:** K33

| Option | For | Against |
| --- | --- | --- |
| ✅ One loop over `steps.steps()` | Keeps the registry's order; `--scan-only`, no later step and the question are decided in one place | Couples the flow to `AdoptStage.SCAN` |
| Scan first, then loop over the rest | Flow does not name a stage | Two paths to keep in step |

**Trade-off:** the flow knows one stage.

**Revisit when:** a second stage needs a decision after it.

## <a id="d5"></a>📜 D5: How the flow runs a step

**Chosen:** `step.execute()` through `AdoptStepFactory` · **Where:** [`src/hscaffold/module/adoption/flow/flow.py:124`](../../../src/hscaffold/module/adoption/flow/flow.py#L124) · **Source:** K31, K33

| Option | For | Against |
| --- | --- | --- |
| ✅ `execute()` | AGENT.md: it closes whatever happens, and a runnable is built only in a factory | The step's own `STAGE` is only read by its debug log, so a step without one fails there |
| `initialize`, `run`, `close` by hand | Control | Easy to skip `close` |

`STAGE` is a bare `ClassVar` ([`step/step.py:33`](../../../src/hscaffold/module/adoption/step/step.py#L33)) so that a forgotten stage is an `AttributeError`, not an invented default; the factory does not hand its logger to the step ([`factory.py:54`](../../../src/hscaffold/module/adoption/step/factory/factory.py#L54)), as the logger rule requires.

**Trade-off:** none of note.

**Revisit when:** a step must outlive the flow.

## <a id="d6"></a>📜 D6: How a secret is detected

**Chosen:** token prefixes on separated words, plus a mixed letters-and-digits run of `WORD_LENGTH_MIN` · **Where:** [`src/hscaffold/model/module/adoption/rule/secret/secret.py:36`](../../../src/hscaffold/model/module/adoption/rule/secret/secret.py#L36) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Prefixes and a mixed run | Simple, deterministic, testable | May miss obfuscated secrets and flag long mixed identifiers |
| One regex per prefix | Tight | More patterns to keep |
| Entropy | Finds unknown formats | Not deterministic across inputs |

**Trade-off:** the review follow-up notes the run rule also refuses legitimate hashed file names in `path`, which T7.02 to T7.04 will meet.

**Revisit when:** an extractor hits a hashed path, or the lists move to `conf/app.yaml` (follow-up).

## <a id="d7"></a>📜 D7: What a refusal says about a secret

**Chosen:** the message says only that the field holds a secret · **Where:** [`src/hscaffold/model/module/adoption/rule/rule.py:97`](../../../src/hscaffold/model/module/adoption/rule/rule.py#L97) · **Source:** K18, K19, K20

| Option | For | Against |
| --- | --- | --- |
| ✅ No value quoted, a fixed cause such as `Invalid <kebab-key>.` | Criterion 6: nothing reaches output or log, including the host address that may hold a token | Less specific |
| A masked value | More context | A mask can still leak part of it |

**Trade-off:** the field name is the only clue.

**Revisit when:** a user needs the position of the secret.

## <a id="d8"></a>📜 D8: How the Git remote is read

**Chosen:** `rev-parse --git-dir`, `remote`, `config --get`, and `urlsplit` plus one regex for scp-like addresses · **Where:** [`src/hscaffold/module/adoption/scan/host/remote/remote.py:115`](../../../src/hscaffold/module/adoption/scan/host/remote/remote.py#L115) · **Source:** K28

| Option | For | Against |
| --- | --- | --- |
| ✅ Local commands and a parser | No network (criterion 5), tells a broken repository from none, credentials dropped | `insteadOf` forms are not handled; a folder inside a parent repository reads the parent's remote (follow-up) |
| Shell out to Git for URL parsing | Handles more forms | An extra call |
| Regex only | Short | Misses the URL forms |

One roll question returns the claim and the display name so each adapter is asked once ([`host.py:106`](../../../src/hscaffold/module/adoption/scan/host/host.py#L106)).

**Trade-off:** exotic remotes read as plain.

**Revisit when:** the parent-repository follow-up is fixed.

## <a id="d9"></a>📜 D9: How the project tree is walked

**Chosen:** one lazy `os.walk`, links resolved with `resolve(strict=True)`, `os.access` per file and one byte read only for a finding · **Where:** [`src/hscaffold/module/adoption/scan/tree/tree.py:107`](../../../src/hscaffold/module/adoption/scan/tree/tree.py#L107) · **Source:** K25

| Option | For | Against |
| --- | --- | --- |
| ✅ Lazy walk, cached | Cheap on large projects, one walk shared by all finders, an unreadable folder becomes a gap through `onerror` (criterion 4) | The cache attributes `listed` and `walked` are public, as the convention tests forbid underscores |
| Open every file during the walk | Real read check for all | Slow |
| `pathlib.rglob` | Short | Loses the folder error |

The Git hooks are read with `os.listdir` in `PlaceFinder` because the tree skips the Git folder ([`place.py:55`](../../../src/hscaffold/module/adoption/scan/place/place.py#L55)).

**Trade-off:** a permission can change between the walk and the read.

**Revisit when:** the scan has to handle very large trees.

## <a id="d10"></a>📜 D10: How the findings models are configured

**Chosen:** each model repeats its `ConfigDict` · **Where:** [`src/hscaffold/model/module/adoption/scan/file/file.py:19`](../../../src/hscaffold/model/module/adoption/scan/file/file.py#L19) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Own config in each model | Accepts Python names and kebab aliases, as the tests need | Five copies |
| Subclass `HarnessSection` | One base | It forbids by-name validation and uses its own exceptions |
| A shared `ScanModel` base | One copy | Needs a file outside the task's list |

**Trade-off:** five copies.

**Revisit when:** a shared base for adoption models is wanted.

## <a id="d11"></a>📜 D11: How the Python pack recognises a folder

**Chosen:** `PythonRecogniser` in its own folder, called by `PythonPack.recognise` · **Where:** [`src/hscaffold/extension/pack/python/recognition/recogniser.py:136`](../../../src/hscaffold/extension/pack/python/recognition/recogniser.py#L136) · **Source:** K23, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate recogniser | Keeps `python.py` small, one class per file; the package manager is the first found, root first, then sub-folders by name; one `except (OSError, ValueError)` logs only the error type | One more folder; lock-file map hard-coded (follow-up) |
| Logic in the pack | No new file | The pack file is already large |

The plan noted that this wiring needed `python.py`, held then by T5.28 (TKT-19); the run went on once it was free.

**Trade-off:** a hard-coded map.

**Revisit when:** the data move to `conf/app.yaml`.

## <a id="d12"></a>📜 D12: How `AdoptCommand` runs the flow

**Chosen:** a `LifecycleCommand` with one `asyncio.run` and `_leave` with the exit code, no `version` argument · **Where:** [`src/hscaffold/command/adoption/adopt.py:69`](../../../src/hscaffold/command/adoption/adopt.py#L69) · **Source:** K34, K33

| Option | For | Against |
| --- | --- | --- |
| ✅ Mirror `InitCommand` | Consistent, no logic in the command | Ctrl+C handling is copied from `InitFlow` ([`flow.py:90`](../../../src/hscaffold/module/adoption/flow/flow.py#L90)) |
| An `AsyncRunnable` factory in the command | Lifecycle in the command | The flow already owns it |

**Trade-off:** some duplicated code. The help text still says "adopt it" although the flow stops after the scan (follow-up).

**Revisit when:** T7.02 adds the next step.

## <a id="d13"></a>📜 D13: How the scan is displayed

**Chosen:** `(label, value)` tables with `TerminalConsole.table` · **Where:** [`src/hscaffold/module/adoption/scan/view/view.py:233`](../../../src/hscaffold/module/adoption/scan/view/view.py#L233) · **Source:** K30

| Option | For | Against |
| --- | --- | --- |
| ✅ Tables | Simple, matches the tests' `Label: value` lines, forward-slash paths on every system | No ok or skip badges of S-F2-01 |
| `console.line` with `LineKind` | Matches the mock-up | More code |

**Trade-off:** the rule rows differ from the mock-up.

**Revisit when:** the follow-up on badges is taken.

## <a id="d14"></a>📜 D14: Gaps of the scan

**Chosen:** de-duplicated by `model_dump_json` after all finders ran, finders run in order, only `host()` awaited · **Where:** [`src/hscaffold/module/adoption/scan/scan.py:61`](../../../src/hscaffold/module/adoption/scan/scan.py#L61) · **Source:** K29

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper at the end | Stable order tree, languages, tools, host | One helper |
| Dedupe in each finder | Local | A gap seen by two finders would repeat |
| `asyncio.gather` the finders | Concurrent | They are synchronous and share one tree |

**Trade-off:** none of note.

**Revisit when:** a finder becomes slow or asynchronous.

## <a id="d15"></a>📜 D15: How tests build secrets and fixtures

**Chosen:** fake tokens joined from two strings, real files in `tmp_path`, `chmod(0)` with a skip, no mocks; helpers repeated per file · **Where:** [`tests/module/adoption/scan/tree/test_tree.py`](../../../tests/module/adoption/scan/tree/test_tree.py) · **Source:** K01, K08, K09, K15, K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Real trees and joined tokens | AGENT.md: prefer real things to mocks; scanners do not flag the files; folder hashes catch touched files and bytes | Skips as root or where links are refused; helpers duplicated because a brief allowed few files and the folder limit is five |
| Fake file system, literal tokens | Run anywhere | Does not test real behaviour |

Tests of the scan are red first and land with the code (TKT-4). The neutrality test finds shipped folders from the registry entry points ([`test_neutrality.py:75`](../../../tests/module/adoption/scan/test_neutrality.py#L75)).

**Trade-off:** duplication across test files.

**Revisit when:** a shared `conftest.py` is allowed for these folders.

## 🧐 Assumptions behind the choices

None.

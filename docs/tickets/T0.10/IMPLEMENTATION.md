# 🎫 T0.10: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The binary runs `--version` and exits 0 with no Python on its path, on Windows, macOS and Linux, and the build is uploaded (criteria 1 and 2 of [TICKET.md](TICKET.md)).
- Two runs of `--version` give the same output, and the frozen registry lists what the Python registry lists (criteria 3 and 4 of [TICKET.md](TICKET.md)).
- No `Any` or `object` in an annotation, nothing at module level but imports, classes and `__main__`, and docstrings and logs on every method ([`AGENT.md`](../../../AGENT.md)).
- `automerge.yml` waits only for the CI and gitflow workflows, so the job must live in one of them.
- The main CI install must stay light: cx_Freeze is needed by the freeze job only.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the freeze job lives | A job of `ci.yml` | A separate workflow file | The CI file grows |
| [📜 D2](#d2) | Where cx_Freeze is installed | A `freeze` dependency group | The `dev` group | The job must pass `--group freeze` |
| [📜 D3](#d3) | How the dist-info reaches the build | Explicit `include_files` from `distribution.files` | Rely on `packages=["hscaffold"]` | Needs a non-editable install |
| [📜 D4](#d4) | When the artefact is uploaded | `always()` and the freeze step succeeded | Plain `always()` | One more condition |
| [📜 D5](#d5) | The listing program | A second frozen entry script | Run the registry through `hscaffold` | A second program in the build |
| [📜 D6](#d6) | Shape of the entry script's `main` | A `@staticmethod` on a class | A module-level function | A static method outside `tests/conventions` scope |
| [📜 D7](#d7) | Comparison of frozen and Python registries | One test per `RegistryKind` | One loop in one test | The listing runs once per kind |
| [📜 D8](#d8) | Skipping the binary tests | Skip in the `build` fixture | A module-level `skipif` | Each test pays for the fixture |
| [📜 D9](#d9) | Loading the script in its tests | `importlib` in a private method | A module-level or fixture load | Repeated loads |
| [📜 D10](#d10) | Typing of the options and of nested YAML | Precise `Dict`/`Union` aliases with `isinstance` asserts | `Any` | Verbose |
| [📜 D11](#d11) | Reading TOML and requirement names in tests | `Path.open(mode="rb")` and a regex | `Requirement` from `packaging` | The regex ignores markers |
| [📜 D12](#d12) | READMEs of the two folders | Rewritten for this project, with a drawn graph | A "No code graph" note | A graph of little logic |

## <a id="d1"></a>📜 D1: Where the freeze job lives

**Chosen:** a `freeze` job appended to `ci.yml` · **Where:** [`.github/workflows/ci.yml:68-97`](../../../.github/workflows/ci.yml#L68-L97) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Job in `ci.yml` | `automerge.yml` listens to the CI workflow, so a pull request waits for the job | One file holds three jobs |
| Separate workflow file | Own file, own triggers | `automerge.yml` listens only to the CI and gitflow workflows, so a pull request could be merged without it |

**Trade-off:** a longer `ci.yml`, for a merge that cannot skip the freeze.

**Revisit when:** `automerge.yml` is changed to wait for more workflows, or P9 adds a release pipeline of its own.

## <a id="d2"></a>📜 D2: Where cx_Freeze is installed

**Chosen:** a separate `freeze` group, not in the default groups · **Where:** [`pyproject.toml:35`](../../../pyproject.toml#L35) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `freeze` group | The main CI sync never installs cx_Freeze, and a test pins that ([`tests/packaging/freeze/test_freeze_group.py:37-42`](../../../tests/packaging/freeze/test_freeze_group.py#L37-L42)) | The freeze job must pass `--group freeze` ([`.github/workflows/ci.yml:83`](../../../.github/workflows/ci.yml#L83)) |
| Add it to `dev` | One fewer flag | Every `uv sync` of every job installs it |
| An optional extra | Installable by users | Extras are for the published package, and cx_Freeze is build tooling |

**Trade-off:** one flag in the job for a lighter default install.

**Revisit when:** more build-only tools appear, which may share one group.

## <a id="d3"></a>📜 D3: How the dist-info reaches the build

**Chosen:** add the dist-info folder to `include_files`, found through `distribution.files` · **Where:** [`packaging/freeze/freeze_setup.py:46-57`](../../../packaging/freeze/freeze_setup.py#L46-L57) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit `include_files` | Deterministic, uses no private attribute | Needs a non-editable install, so that a dist-info folder is listed |
| `packages=["hscaffold"]` alone | Less code | Whether cx_Freeze copies the distribution itself was not shown, so the result is left to chance |
| The private `distribution._path` | Shorter | A private attribute |

**Trade-off:** the job must sync with `--no-editable` ([`.github/workflows/ci.yml:83`](../../../.github/workflows/ci.yml#L83)). With no dist-info, `names[0]` raises a bare `IndexError` (see the follow-up in [EXPLAIN.md](EXPLAIN.md)).

**Revisit when:** a freeze run shows cx_Freeze copies the dist-info itself, or the error message is made clear.

## <a id="d4"></a>📜 D4: When the artefact is uploaded

**Chosen:** `always() && steps.freeze.outcome == 'success'` · **Where:** [`.github/workflows/ci.yml:93`](../../../.github/workflows/ci.yml#L93) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Both conditions | The build is kept when the binary tests fail, to inspect it | Reads less simply |
| Plain `always()` | Simple | Tries to upload a missing folder when freezing failed |

**Trade-off:** one extra condition. The step also sets `if-no-files-found: error` ([`.github/workflows/ci.yml:97`](../../../.github/workflows/ci.yml#L97)).

**Revisit when:** the upload is meant to be a release artefact (P9).

## <a id="d5"></a>📜 D5: The listing program

**Chosen:** a second frozen program, `hscaffold-registry-listing` · **Where:** [`packaging/freeze/freeze_setup.py:79-82`](../../../packaging/freeze/freeze_setup.py#L79-L82) · **Source:** PLAN.md (K06, K07)

| Option | For | Against |
| --- | --- | --- |
| ✅ A second entry script | Criterion 4 can be checked with no new command in the engine | A second program in the build |
| A listing command in the engine | One program | Adds a command to the public command line that no ticket asks for |

The second option is read from the diff and the ticket scope, not named by a worker.

**Trade-off:** the build holds a test-only program.

**Revisit when:** the engine gets a command that lists packs and adapters, which could replace the script.

## <a id="d6"></a>📜 D6: Shape of the entry script's `main`

**Chosen:** `RegistryListingEntry.main` is a `@staticmethod` · **Where:** [`packaging/freeze/registry_listing_entry.py:66-76`](../../../packaging/freeze/registry_listing_entry.py#L66-L76) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Static method | Module level may hold only the `__main__` block, and the interface fixed a static method | `tests/conventions` does not scan `packaging/`, so the style is allowed there rather than checked |
| Module-level function | Plain | Breaks the module-level rule |
| Instance method | Fits a class | Needs an instance made first in the `__main__` block |

**Trade-off:** none that the repository tests see.

**Revisit when:** `packaging/` is brought under the convention scanners.

## <a id="d7"></a>📜 D7: Comparison of frozen and Python registries

**Chosen:** one test per `RegistryKind` · **Where:** [`tests/packaging/freeze/test_frozen_binary.py:97-105`](../../../tests/packaging/freeze/test_frozen_binary.py#L97-L105) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrised test | A failure names the kind | The listing program runs once per kind |
| One loop in one test | One process run | A failure does not say which kind |

**Trade-off:** more child processes, each cheap.

**Revisit when:** the kinds grow enough to slow the job.

## <a id="d8"></a>📜 D8: Skipping the binary tests

**Chosen:** skip inside the `build` fixture · **Where:** [`tests/packaging/freeze/test_frozen_binary.py:22-26`](../../../tests/packaging/freeze/test_frozen_binary.py#L22-L26) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Skip in the fixture | Follows the brief and keeps module level free of code | The `_environment` helper needs no build and is not skipped |
| Module-level `skipif` | Common idiom | Code at module level, which the convention test refuses |

**Trade-off:** all ten tests skip locally, which is why the evidence shows 10 skipped and the job is their first run.

**Revisit when:** a local freeze is part of the routine, so the tests run before the pull request.

## <a id="d9"></a>📜 D9: Loading the script in its tests

**Chosen:** load with `importlib` in a private method on each use · **Where:** [`tests/packaging/freeze/test_registry_listing_entry.py:27-33`](../../../tests/packaging/freeze/test_registry_listing_entry.py#L27-L33) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Private method | Collection stays clean while the script is missing | The module is loaded again each call |
| A fixture | Loads once per test | Not chosen by the worker, who gave no reason |
| Module-level load | Simple | Breaks collection while the script is missing |

The helpers return typed values ([`tests/packaging/freeze/test_registry_listing_entry.py:38-46`](../../../tests/packaging/freeze/test_registry_listing_entry.py#L38-L46)), because a module loaded by path has no static type and `Any` is banned.

**Trade-off:** repeated loads, which are cheap.

**Revisit when:** `packaging/` becomes importable.

## <a id="d10"></a>📜 D10: Typing of the options and of nested YAML

**Chosen:** precise `Dict`/`Union` types, with `isinstance` asserts · **Where:** [`packaging/freeze/freeze_setup.py:59`](../../../packaging/freeze/freeze_setup.py#L59), [`tests/packaging/freeze/test_freeze_job.py:9-10`](../../../tests/packaging/freeze/test_freeze_job.py#L9-L10) · **Source:** K07, K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Typed aliases and asserts | No `Any`, mypy strict without ignores | Verbose, and `Step` and `Job` are module-level aliases that miss the `<Name>T` exception |
| `Any` values | Short | Banned by [`AGENT.md`](../../../AGENT.md) |
| `JsonValue` with casts | Reuses a type | Casts hide the checks |
| A Pydantic model | Typed | Models live only in the models layer |

**Trade-off:** verbosity, and the alias gap recorded as a follow-up.

**Revisit when:** the scanner rule on aliases is decided.

## <a id="d11"></a>📜 D11: Reading TOML and requirement names in tests

**Chosen:** `Path.open(mode="rb")` and a regex on the leading name · **Where:** [`tests/packaging/freeze/test_freeze_group.py:12-17`](../../../tests/packaging/freeze/test_freeze_group.py#L12-L17), [`tests/packaging/freeze/test_freeze_group.py:25`](../../../tests/packaging/freeze/test_freeze_group.py#L25) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Keyword `mode` and a regex | The file-encoding scanner only sees binary mode in that form, and no new dependency | The regex does not parse markers or URLs, which these requirements do not use |
| `Path.open("rb")` | Shorter | The scanner flagged it |
| `read_bytes()` with `tomllib.loads` | No handle | Not the brief's form |
| `packaging.requirements.Requirement` | Full parser | A new dependency |
| Splitting on operators | No import | Fragile with extras |

**Trade-off:** a simple parser that fits today's requirements.

**Revisit when:** a requirement uses markers or a URL.

## <a id="d12"></a>📜 D12: READMEs of the two folders

**Chosen:** rewrite both for Harness-Scaffold, with Apache-2.0 badges and footers, a table of the job and a drawn graph · **Where:** [`packaging/README.md:9`](../../../packaging/README.md#L9), [`.github/workflows/README.md:96-100`](../../../.github/workflows/README.md#L96-L100) · **Source:** K09 and the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Rewritten, with a graph | Matches D8's licence and the other READMEs, and the readme check rejects a "No code graph" note once `graph.svg` exists | The graph of YAML carries little logic |
| Keep the source project's AGPL-3.0 text | No work | Wrong licence, caught in review round 1 |
| "No code graph" note | Honest about YAML | The check rejects it once the graph file exists, and the plan added the graph files to K09 |

Relative links to the specifications keep working on GitHub and locally, but break if a folder moves. The job is described as a table so runners and steps compare at a glance.

**Trade-off:** a graph of little value, to satisfy TKT-29.

**Revisit when:** the readme skill template is adapted (a follow-up), so the badge and footer need no rewrite.

## 🧐 Assumptions behind the choices

None.

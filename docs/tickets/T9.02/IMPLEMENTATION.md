# 🎫 T9.02: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The package supports Python 3.11 and later, the proposed option of Q1, and a lower Python is refused ([`TICKET.md`](TICKET.md), acceptance criteria 1 and 4).
- The built metadata holds the licence `Apache-2.0`, the URLs and the `hscaffold` entry point (acceptance criterion 3).
- A version already published is skipped and reported (acceptance criterion 6, REQ-T01-03).
- Publication goes to the test index first, and to PyPI only on a tag ([`TICKET.md`](TICKET.md), Assumptions).
- the rules of [`AGENT.md`](../../../AGENT.md) apply to the new code, among them one class per file, no module-level code beyond the entry block, no `Any`, logging before each `raise`; tests may not use mocks (see AGENT.md above).
- A scanner exemption is not an option (TKT-19, as the workers recorded).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the test-index install runs | Own job with `contents: read` only, wheel fetched with `--no-deps` | Install inside `test-index` with `unsafe-best-match` | One more job and some start-up time |
| [📜 D2](#d2) | How the metadata is checked | A class that reads the built archives | Only `twine check` | A script and its tests to keep |
| [📜 D3](#d3) | Classifiers | Seven, no License classifier | Add an OSI licence classifier | No licence classifier for old tools |
| [📜 D4](#d4) | Index lookup | `urllib` with `HTTPError` 404 means absent | `http.client` or a status check | Other errors propagate |
| [📜 D5](#d5) | Test-index propagation delay | Retry six times, 20 s apart | One attempt | Up to 100 s on a real failure |
| [📜 D6](#d6) | Refusal of Python 3.10 | Capture the log, check status, text and tool list | Pipe into `grep` | A few more lines |
| [📜 D7](#d7) | Test fixtures | Archives built with `zipfile` and `tarfile`, plus one real `uv build` test | Only `uv build`, or committed archives | The fixtures are not real build output |
| [📜 D8](#d8) | Tests of the scripts | Run `main()` as a child process | Call it in process | Slower runs |
| [📜 D9](#d9) | Sample pack file | Built from `ClassVar` constants in f-strings | A template string or `string.Template` | No escaping |
| [📜 D10](#d10) | README merge with develop | Take develop's side of conflicts, add beside it | Keep the ticket's wording | Two status notes and unordered rows |

## <a id="d1"></a>📜 D1: Where the test-index install runs

**Chosen:** job `test-install`, `contents: read`, no `id-token`, no environment · **Where:** [`.github/workflows/package-pypi.yml:176-209`](../../../.github/workflows/package-pypi.yml#L176-L209) · **Source:** the round 1 review, fixed by FIX-K12+K06+K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate job; `uvx pip download --no-deps`, then `uv tool install` of the wheel | Code fetched from test.pypi never runs where an OIDC token can be minted; no dependency is resolved from the test index; `pypi` waits for it ([line 213](../../../.github/workflows/package-pypi.yml#L213)) | One job more, a few seconds of runner start-up |
| Keep the install in `test-index` and only add `--no-deps` | Fewer jobs | That job has `id-token: write` ([line 152](../../../.github/workflows/package-pypi.yml#L152)) |
| `uv tool install --index-strategy first-index` | One command | Named by the worker, not chosen; the dependency would still be looked up on the test index |

**Trade-off:** more jobs for a guard that [`tests/packaging/pypi/test_workflow.py`](../../../tests/packaging/pypi/test_workflow.py) pins: no `unsafe-best-match`, `--default-index`, `--extra-index-url` or `--index`, and no `id-token` in the job.

**Revisit when:** the follow-ups land (`--only-binary :all:`, no checkout), or when a release pipeline (T9.07) changes how the workflow is called.

## <a id="d2"></a>📜 D2: How the metadata is checked

**Chosen:** `DistributionMetadata` reads both archives and lists problems · **Where:** [`packaging/pypi/metadata.py:264`](../../../packaging/pypi/metadata.py#L264) · **Source:** K08, read from the plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A class that opens the wheel and the sdist | Checks acceptance criterion 3 exactly: licence, Python bound, URLs, licence file, entry point, matching versions, and the tag version | A script with its own tests |
| `twine check` alone | Already in the build job ([line 45](../../../.github/workflows/package-pypi.yml#L45)) | It does not check the values the ticket names |

Inside, problems are collected check by check, wheel then sdist, in the brief's order (K08), members are found by listing archive names ([`metadata.py:206`](../../../packaging/pypi/metadata.py#L206)), and `entry_points.txt` is parsed with `configparser` with case kept, which needs a type ignore ([`metadata.py:238`](../../../packaging/pypi/metadata.py#L238)). `main` is a `@staticmethod` as the interface says ([line 302](../../../packaging/pypi/metadata.py#L302)).

**Trade-off:** both checks run; the second is a script to keep.

**Revisit when:** the metadata gains fields (such as a documentation URL).

## <a id="d3"></a>📜 D3: Classifiers

**Chosen:** seven classifiers as the interface lists them · **Where:** [`pyproject.toml:9-17`](../../../pyproject.toml#L9-L17) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ No License classifier, no Documentation URL | PEP 639 forbids a License classifier beside a licence expression, and `uv build` refuses it | Tools that read only classifiers do not see the licence |
| An OSI licence classifier | Visible to old tools | The build fails |

**Revisit when:** a documentation site exists to link.

## <a id="d4"></a>📜 D4: Index lookup

**Chosen:** `urllib.request.urlopen`, `HTTPError` 404 gives False, other errors are logged and re-raised · **Where:** [`packaging/pypi/index.py:73`](../../../packaging/pypi/index.py#L73) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Catch `HTTPError` then `URLError` | `urlopen` raises on 404, so this is the natural fit; the logger records the error just before the raise | Callers see the standard-library exceptions |
| Check a response status | No exception handling | `urlopen` never returns a 404 response |
| `http.client` directly | Full control | More code for a single request |

**Trade-off:** a 500 or an unreachable index stops the job instead of publishing blindly. `main` builds its own `PackageIndex` and is a static method ([line 117](../../../packaging/pypi/index.py#L117)).

**Revisit when:** a proxy or retry is needed on the lookup.

## <a id="d5"></a>📜 D5: Waiting for the test index

**Chosen:** six attempts, 20 seconds apart · **Where:** [`.github/workflows/package-pypi.yml:190-209`](../../../.github/workflows/package-pypi.yml#L190-L209) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Retry loop | A fresh upload may take a moment to appear; no flaky failure | Up to 100 seconds before a real failure shows |
| One attempt | Fast | Flaky |
| A fixed sleep | Simple | Always costs the sleep |

**Revisit when:** the index's delay is measured. The worker gave no measure.

## <a id="d6"></a>📜 D6: Refusal of an old Python

**Chosen:** the install log goes to a file, then three checks: exit status, the text `>=3.11`, and the tool list · **Where:** [`.github/workflows/package-pypi.yml:84-114`](../../../.github/workflows/package-pypi.yml#L84-L114) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Log file | Each of the three conditions has its own message; the exit status is kept | A few more lines |
| Grep the output of a pipe | Shorter | Hides the exit status |

**Revisit when:** the supported Python bound changes (Q1 answered).

## <a id="d7"></a>📜 D7: Fixtures of the metadata tests

**Chosen:** archives built in `tmp_path` by one `_build` helper whose keyword arguments each break one field, and a separate real `uv build` test · **Where:** [`tests/packaging/pypi/test_metadata.py`](../../../tests/packaging/pypi/test_metadata.py), [`tests/packaging/pypi/test_build.py`](../../../tests/packaging/pypi/test_build.py) · **Source:** K01, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Built archives plus one real build | No network and no build tool for most tests; one field breaks at a time; one parametrized test checks the exact list of problems | The fixtures are not real build output, which the real build test covers |
| `uv build` in every test | Real output | Slow, needs the tool |
| Committed archives | Fixed | Binary files in the repository |

Also: `tarfile.open` gets `encoding="utf-8"` rather than an exemption of the scanner (K01); the loading helpers assert the script exists so the `FileNotFoundError` tests do not pass for the wrong reason (K01, K03); the entry points are compared through `configparser` with [`pyproject.toml`](../../../pyproject.toml) (K05); parsed TOML is typed `Dict[str, JsonValue]` because `any-object` bans `Any` (K04, K05, K06).

**Revisit when:** the build backend changes the layout of its archives.

## <a id="d8"></a>📜 D8: How the scripts are tested

**Chosen:** `main()` runs as a child process with a controlled environment; the stand-in index serves from a thread; a closed-port test starts, reads and closes the stand-in · **Where:** [`tests/packaging/pypi/index/test_index.py`](../../../tests/packaging/pypi/index/test_index.py), [`tests/packaging/pypi/test_sample.py`](../../../tests/packaging/pypi/test_sample.py) · **Source:** K02, K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Child process | Real exit code and output, no monkeypatching, no change to the test's cwd | Slower start-up |
| In-process with patched environment | Fast | [`AGENT.md`](../../../AGENT.md) prefers real things; patches change cwd and logging |
| A hard-coded unused port | Simple | Possible collision; the closed port from a stand-in is free by construction |

The handler class sits nested in `StandInIndex.start()` ([`stand_in_index.py:41`](../../../tests/packaging/pypi/index/stand_in_index.py#L41)), as [`tests/extension/adapter/http/scripted_server.py`](../../../tests/extension/adapter/http/scripted_server.py) does, to keep one class per file.

**Revisit when:** the child-process cost grows with the number of cases.

## <a id="d9"></a>📜 D9: The sample pack's project file

**Chosen:** text built from `ClassVar` constants in f-strings; `main` prints `Path.absolute()` · **Where:** [`packaging/pypi/sample.py:62`](../../../packaging/pypi/sample.py#L62), [`sample.py:105`](../../../packaging/pypi/sample.py#L105) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ f-strings | Each constant appears once | No escaping: a quote in a value would break the file (none holds one) |
| A hard-coded template | Simple | Repeats names |
| `string.Template` | Escapes `$` | Not discussed further by the worker |

`tomllib` cannot write TOML. `absolute()` was chosen over `resolve()` so symlinks are not rewritten while a relative default stays usable.

**Revisit when:** a value needs escaping.

## <a id="d10"></a>📜 D10: Merging the READMEs with develop

**Chosen:** develop's side of each conflict, the ticket's text added beside it · **Where:** [`.github/workflows/README.md`](../../../.github/workflows/README.md), [`packaging/README.md`](../../../packaging/README.md) · **Source:** K13, K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Add beside develop's lines | The onto-develop merge is clean (TKT-19); the diff keeps develop's hunks word for word | Two status blockquotes, the `package-pypi.yml` row and tree line sit beside `ci.yml` out of order, and the build commands moved to a new "How it works" subsection |
| Keep the ticket's wording | Reads better | Conflicts with develop |
| Rewrite the file from the ticket's version | One voice | Loses develop's edits |

Workflow jobs are described one section each, numbered 9 to 12 ([`README.md`](../../../.github/workflows/README.md)); the variables are one table row per group, not per variable (K14); the PyPI path is a second Mermaid flowchart beside the freeze one (K13). The graphs were redrawn.

**Trade-off:** the numbering has a duplicated 9 and a `11b`, and the diagram misses `test-install`, listed as follow-ups.

**Revisit when:** the follow-up fixing the READMEs is done.

## 🧐 Assumptions behind the choices

- Q1 stays open, so Python 3.11 and later is used: supports [D3](#d3) and [D6](#d6).
- Publishing to the test index first is Proposed and built as proposed: supports [D1](#d1) and [D5](#d5).

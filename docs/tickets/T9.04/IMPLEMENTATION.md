# 🎫 T9.04: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The manifests hold the archive URL, its hash and the version, and an archive with one byte changed is refused ([TICKET.md](TICKET.md), criteria 1 and 5).
- `winget validate`, `winget install --manifest` and `scoop install` run on Windows and print a working `hscaffold --version` (criteria 2 to 4).
- The scripts run by path with `uv run --no-project`, so they use the standard library only ([`packaging/winget/manifest.py:41`](../../../packaging/winget/manifest.py#L41)).
- [`AGENT.md`](../../../AGENT.md) rules: nothing at module level, one class per file, no nested functions, and a pinned `main` interface.
- The workflow has no `pull_request` trigger, to spend no Windows minutes on pull requests (D42, [`.github/workflows/README.md:99`](../../../.github/workflows/README.md#L99)).
- Signing is T9.06's and the publication pipeline is T9.07's ([TICKET.md](TICKET.md), Out of scope).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How winget finds the frozen program | `ArchiveBinariesDependOnPath: true` | Single-file executable, or a fallback search only | The install folder goes on the path |
| [📜 D2](#d2) | How the winget YAML is written | By hand, scalars quoted with `json.dumps` | PyYAML, or templates in conf | Key order kept by hand |
| [📜 D3](#d3) | How the archive is hashed | Explicit loop on a 1 MiB `CHUNK_BYTES` in Scoop, `iter(lambda)` in winget | `read_bytes()` or `hashlib.file_digest` | The two scripts differ (follow-up) |
| [📜 D4](#d4) | Scoop `main` and a refusal | Check version, URL and hash before `write()` | `try/except` around `write()` and delete | Hash computed twice |
| [📜 D5](#d5) | `main` as a static method | `@staticmethod`, as pinned | Module function | Against the spirit of [`AGENT.md`](../../../AGENT.md) |
| [📜 D6](#d6) | Proof of the refusal | Refused install steps that must fail | `try/catch` on the native call | Explicit `$LASTEXITCODE` checks |
| [📜 D7](#d7) | The local server | `Start-Process` plus a 30 s poll | Start and go on | A few lines |
| [📜 D8](#d8) | Finding the winget program | `Links`, then a search of `Packages` | `Links` alone | Longer step |
| [📜 D9](#d9) | Getting winget | Repair with `Microsoft.WinGet.Client` only if missing | Hand download, or always repair | Needs PSGallery |
| [📜 D10](#d10) | Workflow triggers | Push, dispatch and call; no `pull_request` | A `pull_request` trigger | Proof only after the merge |
| [📜 D11](#d11) | Tests of the workflow | Inline strings, parametrized per behaviour | Constants, one test per step | Some repetition |
| [📜 D12](#d12) | Documentation | Section 13 appended, own Mermaid chain, no signature claim | Renumber beside `package-binaries.yml` | Section far from its sibling |

## <a id="d1"></a>📜 D1: How winget finds the frozen program

**Chosen:** `ArchiveBinariesDependOnPath: true` · **Where:** [`packaging/winget/manifest.py:142`](../../../packaging/winget/manifest.py#L142) · **Source:** review round 1 fix (K04, K01, K07)

| Option | For | Against |
| --- | --- | --- |
| ✅ Path key | winget adds the install folder to the path, so `hscaffold.exe` finds its DLLs and `lib/`; no build change | The key exists since schema 1.4.0 and the specifications do not settle it (an assumption) |
| Single-file executable | No path dependency | Changes the freeze layout of T9.01 |
| Symlink and a fallback search | No manifest change | A symlink to an exe cannot find its DLLs and `lib/`: the review's round-1 defect |

**Trade-off:** the install folder is on the path, not only the alias.

**Revisit when:** T9.01 ships a single-file program, or winget publication (T9.07) shows reviewers refuse the key.

## <a id="d2"></a>📜 D2: How the winget YAML is written

**Chosen:** hand-written text with `json.dumps` scalars · **Where:** [`packaging/winget/manifest.py:83`](../../../packaging/winget/manifest.py#L83) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Hand-written | Standard library only; `1.0` stays a string | Order and layout kept by hand |
| PyYAML dump | Less code | Not available under `--no-project` |
| Templates in conf | Data outside Python | The `yaml` rule keeps catalogues for the engine, not this script |

**Trade-off:** layout is maintained by hand, covered by tests that load the output back.

**Revisit when:** the script moves into a package that has PyYAML.

## <a id="d3"></a>📜 D3: How the archive is hashed

**Chosen:** 1 MiB chunks; a `CHUNK_BYTES` loop in [`packaging/scoop/manifest.py:124-128`](../../../packaging/scoop/manifest.py#L124-L128), `iter(lambda)` in [`packaging/winget/manifest.py:236`](../../../packaging/winget/manifest.py#L236) · **Source:** K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Chunked loop | Flat memory for a large archive; K05 judged a lambda a nested function under [`AGENT.md`](../../../AGENT.md) | Slightly longer |
| `read_bytes()` | One line | Whole archive in memory |
| `hashlib.file_digest` | Short | Hides the chunk size |

**Trade-off:** the two scripts differ today; making both the plain loop is a follow-up.

**Revisit when:** the follow-up is done.

## <a id="d4"></a>📜 D4: A refusal writes nothing from Scoop

**Chosen:** `main` checks version, URL and hash before `write()` · **Where:** [`packaging/scoop/manifest.py:198-205`](../../../packaging/scoop/manifest.py#L198-L205) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Check first | No file on a refusal | The three checks and the hash run twice |
| Wrap `write()` and delete | Hashes once | A partial file can exist |
| Let `write()` fail halfway | Simplest | Leaves a bad file |

**Trade-off:** the archive is read twice.

**Revisit when:** archives are large enough for the second hash to matter.

## <a id="d5"></a>📜 D5: `main` as a static method

**Chosen:** `@staticmethod` · **Where:** [`packaging/winget/manifest.py:284-285`](../../../packaging/winget/manifest.py#L284-L285) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Static method | Follows the pinned interface and [`packaging/pypi/index.py`](../../../packaging/pypi/index.py) | [`AGENT.md`](../../../AGENT.md) discourages it |
| Module function | No class | Breaks the nothing-at-module-level rule and the interface |
| Instance method | No decorator | Needs an instance to start |

**Trade-off:** one decorator against consistency with the sibling scripts.

**Revisit when:** the packaging scripts are given a shared base class.

## <a id="d6"></a>📜 D6: How the refused installs are checked

**Chosen:** `$LASTEXITCODE` tested, a `throw` when the install succeeded, then `exit 0` · **Where:** [`.github/workflows/package-winget-scoop.yml:103-107`](../../../.github/workflows/package-winget-scoop.yml#L103-L107), [`:130-135`](../../../.github/workflows/package-winget-scoop.yml#L130-L135) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit check | pwsh does not raise on a native exit code; the check is exact | A line per step |
| `try/catch` | Familiar | Never fires for a native command |

**Trade-off:** none beyond the extra lines.

**Revisit when:** the steps move into a script.

## <a id="d7"></a>📜 D7: The local server

**Chosen:** `Start-Process` and a poll of up to 30 s · **Where:** [`.github/workflows/package-winget-scoop.yml:76-89`](../../../.github/workflows/package-winget-scoop.yml#L76-L89) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Start and poll | Stops a race with the install steps | A few more lines |
| Start and continue | Shortest | Installs may reach a server not yet listening |

**Trade-off:** up to 30 s of wait on a slow start.

**Revisit when:** a start proves slower than 30 s.

## <a id="d8"></a>📜 D8: Finding the winget program

**Chosen:** `Links` on the path, then a search of `Packages` · **Where:** [`.github/workflows/package-winget-scoop.yml:114-120`](../../../.github/workflows/package-winget-scoop.yml#L114-L120) · **Source:** K06, then D1

| Option | For | Against |
| --- | --- | --- |
| ✅ Both | Covers a portable install that adds no alias | Longer; after D1 the search is the real path |
| `Links` only | Short | Fails with no alias |

**Trade-off:** the step reads as if `Links` works (follow-up: comment it or make the search the main path).

**Revisit when:** a Windows run shows which path winget takes.

## <a id="d9"></a>📜 D9: Getting winget on the runner

**Chosen:** `Repair-WinGetPackageManager`, only when winget is missing · **Where:** [`.github/workflows/package-winget-scoop.yml:90-98`](../../../.github/workflows/package-winget-scoop.yml#L90-L98) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Repair if missing | Supported route; free when winget exists | Needs PSGallery |
| Download the msixbundle | No gallery | Hand-maintained URL |
| Always repair | Predictable | Costs time each run |

**Trade-off:** a dependency on PSGallery being reachable.

**Revisit when:** the runner image ships winget always.

## <a id="d10"></a>📜 D10: Workflow triggers

**Chosen:** `push` to `develop` and `master` on packaging paths, `workflow_dispatch`, `workflow_call` · **Where:** [`.github/workflows/package-winget-scoop.yml:3-14`](../../../.github/workflows/package-winget-scoop.yml#L3-L14) · **Source:** PLAN, D42

| Option | For | Against |
| --- | --- | --- |
| ✅ No `pull_request` | No Windows minutes per pull request | Criteria 2 to 5 proved only after the merge; `src/**` is not watched |
| `pull_request` on packaging paths | Proof before the merge | Conflicts with T9.03; the plan excluded it |

**Trade-off:** the proof comes after the merge (follow-up: run by hand and keep the link).

**Revisit when:** T9.03 no longer conflicts, or `src/**` breakage is met.

## <a id="d11"></a>📜 D11: Tests of the workflow

**Chosen:** inline strings, parametrized per behaviour · **Where:** [`tests/packaging/winget/workflow/test_package_winget_scoop.py:14`](../../../tests/packaging/winget/workflow/test_package_winget_scoop.py#L14) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline, parametrized | Nothing at module level but type aliases, like the neighbouring tests; failures name the step | Some repetition |
| Module or `ClassVar` constants | No repetition | Break the module-level rule or the neighbours' style |
| One test per step | Simple | Longer file |

**Trade-off:** some repeated strings.

**Revisit when:** a second workflow test needs the same strings.

## <a id="d12"></a>📜 D12: Documentation of the workflow

**Chosen:** section 13 appended, a separate Mermaid chain, no anchor that does not exist, and a REQ-T10-06 row that names only the checksum · **Where:** [`.github/workflows/README.md:325`](../../../.github/workflows/README.md#L325), [`:62`](../../../.github/workflows/README.md#L62) · **Source:** K07, K08, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Append | Every number and anchor stays | Far from `package-binaries.yml` |
| Section beside binary (`8b`) | Close to its sibling | Renumbers or adds an odd number |
| Keep the signature wording | Matches the requirement title | Claims a check not made; signing is T9.06's |

**Trade-off:** a larger diagram and a distant section for accuracy.

**Revisit when:** T9.06 adds signature checks: the row changes then.

## 🧐 Assumptions behind the choices

- `ArchiveBinariesDependOnPath: true` on schema 1.6.0 is the conservative choice and the specifications do not settle how winget exposes the program: supports [D1](#d1) and [D8](#d8).

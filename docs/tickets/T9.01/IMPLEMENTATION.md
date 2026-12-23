# 🎫 T9.01: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The binary needs no Python, on Windows, macOS and Linux (NFR-PLAT-02, [Platforms](../../specs/05-non-functional/platforms.md#measure)).
- No copyleft library is bundled and the archive carries the Apache-2.0 licence (NFR-LIC-01, NFR-LIC-02, [Licences of dependencies](../../specs/05-non-functional/licences-of-dependencies.md#measure), [D8](../../specs/06-decisions/vision/d8-apache-2-licence.md)).
- A command can run again and does nothing twice ([REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- The three systems come from the roadmap; the finer split and the archive name are Proposed in [REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md).
- `ci.yml` and its `freeze` job stay as they are: they are outside the ticket's areas (see [PLAN.md](PLAN.md)).
- Code follows [`AGENT.md`](../../../AGENT.md): classes with banners, docstrings, no module-level code but `main`.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the three-system build runs | A new workflow `package-binaries.yml` | Extend the `freeze` job of `ci.yml` | Two freeze jobs overlap on `src/**` changes |
| [📜 D2](#d2) | Which libraries' licences are bundled | The installed runtime closure of `harness-scaffold`, copyleft refused | Copy everything installed, or no gate | The Python runtime's licence is a follow-up |
| [📜 D3](#d3) | Archive format and name | `.zip` on Windows, `.tar.gz` elsewhere, `hscaffold-<version>-<os>-<arch>` | One format, or the full architecture split | The name is Proposed and unsigned |
| [📜 D4](#d4) | How the work is proved | Tests on the frozen build, skipped unless the build is set | Run them in the normal suite | They run only in CI |
| [📜 D5](#d5) | `freeze_setup.py` | Left unchanged | Change it to add files | Relies on T0.10 freezing the whole package |

## <a id="d1"></a>📜 D1: Where the three-system build runs

**Chosen:** a workflow of its own · **Where:** [`.github/workflows/package-binaries.yml:1-59`](../../../.github/workflows/package-binaries.yml#L1-L59) · **Source:** PLAN.md assumption, and the review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ New workflow | The ticket names `package-binaries.yml`; `ci.yml` is not touched; the upload and the 7-day artefact stay apart | Runs a 30-minute freeze on three systems for every `src/**` change, beside the `freeze` job of `ci.yml`, with macOS minutes at the highest cost |
| Extend `ci.yml` | One place for freezing | `ci.yml` is outside the ticket's areas, and the ticket asks for its own workflow |
| Narrower triggers (`packaging/**`, lock, push, dispatch) | Fewer runs | Not chosen by the plan; a `src/**` change could then break the freeze unseen |

**Trade-off:** extra CI cost for earlier warning of a broken freeze. The reviewer flagged the overlap as a follow-up.

**Revisit when:** CI minutes matter, or T9.07 builds the release archives and makes this job redundant.

## <a id="d2"></a>📜 D2: Which libraries' licences are bundled

**Chosen:** runtime closure of the distribution, copyleft refused · **Where:** [`packaging/freeze/bundled_licences.py:129`](../../../packaging/freeze/bundled_licences.py#L129) and [`:229`](../../../packaging/freeze/bundled_licences.py#L229) · **Source:** PLAN.md assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Runtime closure; refuse GPL, LGPL, AGPL, SSPL, or no licence at all | Matches NFR-LIC-02 for frozen binaries; a library with no file gets a `NOTICE` | Does not cover the interpreter and cx_Freeze base (follow-up); two files with one basename overwrite each other (follow-up) |
| Full allow-list check of NFR-LIC-03 | Stricter | Proposed only, not built here |

**Trade-off:** a simple, testable gate now, with known gaps listed as follow-ups. Requirements behind a platform marker count only when installed.

**Revisit when:** the allow-list of NFR-LIC-03 is accepted, or the PSF licence is added.

## <a id="d3"></a>📜 D3: Archive format and name

**Chosen:** `.zip` on Windows, `.tar.gz` elsewhere, keeping modes · **Where:** [`packaging/freeze/build_archive.py:89-113`](../../../packaging/freeze/build_archive.py#L89-L113) · **Source:** PLAN.md assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Per-system format | A tar keeps the executable bit; a zip is native on Windows | Two writers to test |
| One format everywhere | One writer | Not chosen; the reason is not recorded (open point) |
| macOS arm64/x86-64 and Linux arm64 archives | Fuller coverage | Proposed in REQ-T10-01, not in the roadmap row |

**Trade-off:** the name is Proposed and used only for the CI artefact.

**Revisit when:** T9.07 releases on a tag, or Q4 settles signing.

## <a id="d4"></a>📜 D4: How the work is proved

**Chosen:** tests that skip unless `HSCAFFOLD_FROZEN_BUILD` or `HSCAFFOLD_FROZEN_ARCHIVE` is set · **Where:** [`.github/workflows/package-binaries.yml:47-51`](../../../.github/workflows/package-binaries.yml#L47-L51) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Skip locally, run in the `binary` job | A normal `pytest` stays fast; criteria need real binaries on each system | Criteria 1 to 4 and 6 are not run locally ([pytest.txt](tests-evidences/pytest.txt): 30 skipped) |
| Freeze inside the normal suite | Always run | Slow, and needs three systems |

**Trade-off:** the green `Package binaries` run on all three systems is the evidence, and the person checks it before merging.

**Revisit when:** a cheaper way to freeze appears.

## <a id="d5"></a>📜 D5: `freeze_setup.py` unchanged

**Chosen:** no change · **Where:** [`packaging/freeze/build_archive.py:18`](../../../packaging/freeze/build_archive.py#L18) works on the existing build · **Source:** plan task K07 ("changed only if the binary tests show the build lacks something")

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave it | T0.10 already freezes the whole `hscaffold` package and its dist-info | If CI shows a missing file, it must change then |
| Add entries up front | Safer by guess | No evidence it is needed |

**Trade-off:** smaller change, proven by the CI tests.

**Revisit when:** the `binary` job reports a missing file.

## 🧐 Assumptions behind the choices

- Only the three systems of the roadmap are built: supports [D1](#d1) and [D3](#d3).
- The 2-second target and third-party packs are not criteria: supports [D4](#d4).
- The archive name is Proposed and T9.07 applies it on a tag: supports [D3](#d3).
- The binaries are unsigned (Q4 is open): supports [D3](#d3).

# 🎫 T9.07: One release pipeline for every channel

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)
- [📜 D17](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📝 UC-F6-06 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)
- [🔀 FL-F6-02 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md)
- [📏 BR-F6-03 A release reaches the main branch by itself](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [Layout](../../technical/layout.md)
- [🔐 Security](../../specs/05-non-functional/security.md)
- [Licences of dependencies](../../specs/05-non-functional/licences-of-dependencies.md)
<!-- /ticket:specs -->

## 📑 Summary

T9.07 adds `.github/workflows/release.yml`, the one release pipeline of REQ-T10-07 (D17, UC-F6-06, FL-F6-02, BR-F6-03). A `v*` tag starts it, and so does a run by hand, which is a dry run by default. The pipeline has four stages, each waiting for the one before.
1. `plan` reads the version and decides whether this run publishes.
2. The builds call the existing packaging workflows: binaries, PyPI (never publishing), Homebrew, winget/Scoop, then checksums. The release's formula and manifests are written from `SHA256SUMS`.
3. A `verify` job on Linux, macOS and Windows installs the release's own archives with the install scripts from a local server and checks `hscaffold --version`.
4. On a real release tag only, the channels are published in a fixed order: PyPI, the GitHub release, the tap, winget, Scoop. Each step skips what is already there.

A `summary` job always runs. It lists each channel with its URL or install command and its state, and names each failed job (with its system) and step.

The logic lives in small standard-library scripts in `packaging/release/`, each tested from a child process:
- `plan.py`: is this a release tag, and is the version the same as the project's?
- `assets.py`: is the list of files complete, and which ones are still missing from the release?
- `summary.py`: writes the summary.
- `push.sh`: an idempotent push to a destination repository, tested against a local bare repository.

The smallest changes make the packaging workflows callable: `workflow_call` on `package-binaries.yml` and `package-homebrew.yml`, and a `version` input on `package-pypi.yml` so that a test tag still builds.

There are 15 tasks:
- Wave 1: 7 test-writers.
- Wave 2: 6 implementers.
- Wave 3: 2 doc-writers, for the READMEs of `.github/workflows/` and `packaging/`.

No task touches a file another open ticket holds. The relayed request ("claim and plan T3.38, T6.16 and T9.07") was addressed to the coordinator. This plan covers T9.07 only and acts on nothing else in that request (TKT-19).

## 🧐 Assumptions

- [❓ Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) is open, so the pipeline has no platform signing step, only the checksums and the signed provenance of T9.06.
- REQ-T10-07 and T10 are still proposed, and the publishing order is marked "(Proposed)": they are followed as written.
- Criterion 5 of REQ-T10-07 also names the documentation site. It is left to T9.10, whose roadmap row publishes it by the release pipeline and names `release.yml`.
- The roadmap row names only `.github/workflows/release.yml`. If a packaging workflow of T9.01 to T9.04 cannot be called by it as it stands, the smallest change that makes it callable is taken to be part of this ticket.
- Where the Homebrew tap, the winget manifests and the Scoop bucket are published is not decided (Proposed in the roadmap for the tap). No address or repository is invented.
- A "release tag" is read as the version tag of the release flow of UC-F6-06. A dry run on a test tag is the proof, and no real release is made by this ticket.
- The third-party notices file of NFR-LIC-04 is Proposed and neither the roadmap row nor REQ-T10-07 asks for it, so it is not built here.
- Relayed request: "claim and plan T3.38, T6.16 and T9.07" was addressed to the coordinator. This plan covers T9.07 only. It claims nothing and plans no other ticket (TKT-19).
- Name clash: `release.yml` here is the distribution pipeline of REQ-T10-07, as the roadmap row names it. TKT-26 and the `/release` skill describe a different `release.yml`, started on develop with `-f version` to open `release/<version>`; that role is dormant here (CLAUDE.md, Not used here yet). It is not built, and the rule page and the skill are not changed. The only dispatch input of the new workflow is `dry-run`. The maintainer should settle the clash.
- Release tag: a release tag is `v<x.y.z>`, the tag automerge.yml gives a release (UC-F6-06). It must equal `[project].version` of pyproject.toml, or the run fails. Any other `v*` tag is a test tag and runs as a dry run. A run by hand is a dry run unless `dry-run` is false on a release-tag ref.
- Tap, winget and Scoop destinations are not decided, and no address is invented. Each is published only when its repository variable (`HSCAFFOLD_TAP_REPOSITORY`, `HSCAFFOLD_WINGET_REPOSITORY`, `HSCAFFOLD_SCOOP_REPOSITORY`) and its token secret (`HSCAFFOLD_*_TOKEN`) are set; otherwise its state is `not-configured` in the summary. These names are this plan's. The paths inside the destinations follow each tool's own layout (`Formula/`, `manifests/g/Gpbcom/HarnessScaffold/<version>/`, `bucket/`). Opening a pull request to microsoft/winget-pkgs is not done.
- PyPI is published by release.yml's own `publish-pypi` job, not by `package-pypi.yml`. Called with `publish`, `package-pypi.yml` would publish before the other channels are verified (criterion 2), and calling it twice in one run would clash on the `pypi-dist` artefact. PyPI's trusted publisher must therefore name `release.yml` with the environment `pypi`, a setting the maintainer makes on PyPI. The test-index upload stays a by-hand path of `package-pypi.yml`.
- Install scripts: `install.sh` and `install.ps1` are not attached to the GitHub release. T9.06's `sums.py` refuses files of other kinds, and NFR-SEC-09 wants no release artefact without a checksum. They are served from the repository at the tag, and the summary gives that address.
- Verification on clean machines: the release's own archives are installed with the install scripts on Linux, macOS and Windows, then `hscaffold --version` is checked. The PyPI wheel is verified by `package-pypi.yml`'s install job on the same artefact that is summed. Homebrew and winget/Scoop are verified by their own workflows on archives rebuilt from the same commit. The formula and manifests that are published are written from the release's `SHA256SUMS`.
- Smallest changes to the called workflows (TICKET.md assumption 4): a bare `workflow_call` on `package-binaries.yml` and `package-homebrew.yml`, and a `version` input on `package-pypi.yml`, so that a test tag builds the project version.
- The release's platforms are those of the hosted runners `package-binaries.yml` uses: linux-x86_64, macos-arm64 and windows-x86_64. The wheel is named `harness_scaffold-<version>-py3-none-any.whl`.
- No platform signing while Q4 is open. Only the checksums and the provenance of T9.06 apply. NFR-LIC-01 is met by the artefacts as T9.01 and T9.02 build them, and no third-party notices file is built (NFR-LIC-04 is Proposed).
- The documentation site of criterion 5 is left to T9.10. No real release is made by this ticket: a dry run on a test tag is the proof.
- This ticket changes `.github/workflows/`, so automerge labels its pull request `needs-person` and the person merges it.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | 6 of 6 |
| 3 | [K14](#k14), [K15](#k15) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the release plan script (packaging/release/plan.py) | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the release assets script (packaging/release/assets.py) | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of the release summary script (packaging/release/summary.py) | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests of the idempotent channel push script (packaging/release/push.sh) | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of release.yml: triggers, plan, builds and verification | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of release.yml: publishing order, idempotency, credentials and summary | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K07](#k07) Update the tests of the packaging workflows the release pipeline calls | 🧪 test-writer | none | [K12](#k12) |
| 2 | [K08](#k08) Write packaging/release/plan.py | 🐍 implementer | [K01](#k01) | [K15](#k15) |
| 2 | [K09](#k09) Write packaging/release/assets.py | 🐍 implementer | [K02](#k02) | [K15](#k15) |
| 2 | [K10](#k10) Write packaging/release/summary.py | 🐍 implementer | [K03](#k03) | [K15](#k15) |
| 2 | [K11](#k11) Write packaging/release/push.sh | 🐍 implementer | [K04](#k04) | [K15](#k15) |
| 2 | [K12](#k12) Make the packaging workflows callable by the release pipeline | 🐍 implementer | [K07](#k07) | [K14](#k14) |
| 2 | [K13](#k13) Write .github/workflows/release.yml, the one release pipeline | 🐍 implementer | [K05](#k05), [K06](#k06) | [K14](#k14) |
| 3 | [K14](#k14) Update the README of .github/workflows/ for the release pipeline | 📝 doc-writer | [K12](#k12), [K13](#k13) | none |
| 3 | [K15](#k15) Update the README of packaging/ for the release scripts | 📝 doc-writer | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the release plan script (packaging/release/plan.py)"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the release assets script (packaging/release/assets.py)"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the release summary script (packaging/release/summary.py)"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the idempotent channel push script (packaging/release/push.sh)"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of release.yml: triggers, plan, builds and verification"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of release.yml: publishing order, idempotency, credentials and summary"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Update the tests of the packaging workflows the release pipeline calls"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Write packaging/release/plan.py"]:::implementer
    K09["K09 · 🐍 implementer<br/>Write packaging/release/assets.py"]:::implementer
    K10["K10 · 🐍 implementer<br/>Write packaging/release/summary.py"]:::implementer
    K11["K11 · 🐍 implementer<br/>Write packaging/release/push.sh"]:::implementer
    K12["K12 · 🐍 implementer<br/>Make the packaging workflows callable by the release pipeline"]:::implementer
    K13["K13 · 🐍 implementer<br/>Write .github/workflows/release.yml, the one release pipeline"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K14["K14 · 📝 doc-writer<br/>Update the README of .github/workflows/ for the release pipeline"]:::doc_writer
    K15["K15 · 📝 doc-writer<br/>Update the README of packaging/ for the release scripts"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K03 --> K10
  K04 --> K11
  K07 --> K12
  K05 --> K13
  K06 --> K13
  K12 --> K14
  K13 --> K14
  K08 --> K15
  K09 --> K15
  K10 --> K15
  K11 --> K15
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the release plan script (packaging/release/plan.py)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/packaging/release/test_plan.py`

**Done when:** `uv run pytest tests/packaging/release/test_plan.py -n 2` collects every test and fails only because `packaging/release/plan.py` does not exist yet. `uv run ruff check tests/packaging/release/test_plan.py` and `uv run ruff format --check tests/packaging/release/test_plan.py` pass.

**Brief:**

Write the tests of `packaging/release/plan.py`, which decides two things for one run of the release pipeline: the version it builds, and whether it publishes. Specifications: REQ-T10-07 criteria 1 and 4 (docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md), UC-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), FL-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md) and BR-F6-03 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md). automerge.yml tags a release `v<x.y.z>`.

Write one class, `TestReleasePlan`, in `tests/packaging/release/test_plan.py`. Follow the shape of `tests/packaging/pypi/index/test_index.py`:
- Load the script by path with `importlib.util.spec_from_file_location`. The `packaging/` folder is never a package.
- Run it as a child process with `sys.executable`. Build the environment from `os.environ` without the `HSCAFFOLD_` and `GITHUB_` variables, then set the variables of the interface. Give `GITHUB_OUTPUT` and `GITHUB_STEP_SUMMARY` files under `tmp_path`.
- Write throw-away `pyproject.toml` files in `tmp_path`.

Cover these behaviours (use parametrize where it fits):
- A push of `v1.2.3` with project version `1.2.3` publishes. The outputs are `version=1.2.3`, `tag=v1.2.3` and `publish=true`.
- A `workflow_dispatch` on `v1.2.3` with `HSCAFFOLD_DRY_RUN=true` does not publish, and its reason is the dry-run sentence.
- A `workflow_dispatch` on `v1.2.3` with `HSCAFFOLD_DRY_RUN=false` publishes.
- These are not release tags, so nothing is published and the reason is the not-a-release-tag sentence: `v1.2.3-dry.1`, `v0.1.0.dev0`, `1.2.3`, a branch ref (`GITHUB_REF_TYPE=branch`, `develop`).
- The project version is reported even for a ref that is not a release tag.
- A release tag whose version differs from the project version exits 1, prints the mismatch sentence and writes no output.
- A blank project version raises `ValueError`.
- A missing or unreadable `pyproject.toml` exits 1.
- `GITHUB_EVENT_NAME` or `GITHUB_REF_NAME` unset exits 2.
- `HSCAFFOLD_DRY_RUN` parsing: empty, `false` and ` FALSE ` mean no dry run. `true`, `yes` and `1` mean a dry run.
- `project_version` reads the repository's own `pyproject.toml` and returns a non-empty string.
- The reason sentence is appended to the step summary.

Tests need no docstrings. Name them as sentences. Use no `unittest.mock`. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module `packaging/release/plan.py` is run by path (`uv run --no-project python packaging/release/plan.py`). It uses the standard library only (`tomllib`, `re`, `os`, `sys`, `logging`, `pathlib`) and is never imported as a package. At module level it has only the imports, the class and `if __name__ == "__main__": sys.exit(ReleasePlan.main())`.

class ReleasePlan (no base class):
- `TAG: ClassVar[re.Pattern[str]] = re.compile(r"^v(\d+\.\d+\.\d+)$")`
- `PYPROJECT: ClassVar[str] = "pyproject.toml"`
- `EVENTS: ClassVar[Tuple[str, ...]] = ("push", "workflow_dispatch")`
- `def __init__(self, event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None) -> None`. Stores `event`, `ref_type`, `ref_name`, `dry_run`, `project_version` and `self.logger = logger if logger else getLogger(__name__)`.
- `def release_tag(self) -> bool`: True only when `ref_type == "tag"` and `TAG` matches `ref_name`.
- `def version(self) -> str`: returns `project_version.strip()`. It raises `ValueError("The project version is blank.")` when that is empty. It raises `ValueError(f"The tag {ref_name} does not match the project version {project_version}.")` when `release_tag()` holds and the tag's `x.y.z` differs from the stripped project version.
- `def publish(self) -> bool`: True only when `release_tag()`, `not dry_run` and `event in EVENTS`.
- `def reason(self) -> str`. Exactly one of these, with `version()`:
  - publish: `f"The tag {ref_name} is a release tag: version {version} is built, verified and published."`
  - release tag with dry_run: `f"This run is a dry run: version {version} is built and verified, and nothing is published."`
  - any other ref: `f"The ref {ref_name} is not a release tag: version {version} is built and verified, and nothing is published."`
- `@staticmethod def project_version(pyproject: Path) -> str`: returns `[project].version` of the TOML file. It raises `FileNotFoundError(f"The file {pyproject} does not exist.")` when the file is missing. It raises `ValueError(f"The file {pyproject} holds no project version.")` when the file is not TOML or has no string `[project].version`.
- `@staticmethod def main() -> int`:
  - It reads `GITHUB_EVENT_NAME`, `GITHUB_REF_TYPE`, `GITHUB_REF_NAME`, `HSCAFFOLD_DRY_RUN` and `HSCAFFOLD_PYPROJECT` (default `pyproject.toml`).
  - The dry run is False when `HSCAFFOLD_DRY_RUN.strip().lower()` is `""` or `"false"`, and True for any other value.
  - An empty `GITHUB_EVENT_NAME` writes `"GITHUB_EVENT_NAME is not set.\n"` to stdout and returns 2. An empty `GITHUB_REF_NAME` writes `"GITHUB_REF_NAME is not set.\n"` and returns 2.
  - A `FileNotFoundError` or `ValueError` from `project_version()` or `version()` writes `str(error) + "\n"` to stdout and returns 1. Nothing is written to `GITHUB_OUTPUT` in that case.
  - On success it writes `reason() + "\n"` to stdout. It appends `version=<v>\n`, `tag=v<v>\n` and `publish=true\n` (or `publish=false\n`) to the file of `GITHUB_OUTPUT` when that variable is set, and `reason() + "\n"` to `GITHUB_STEP_SUMMARY` when set. It returns 0.
  - Logs go to stderr at WARNING (`logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`).

### <a id="k02"></a>K02: Tests of the release assets script (packaging/release/assets.py)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/packaging/release/test_assets.py`

**Done when:** `uv run pytest tests/packaging/release/test_assets.py -n 2` collects every test and fails only because `packaging/release/assets.py` does not exist yet. `uv run ruff check tests/packaging/release/test_assets.py` passes.

**Brief:**

Write the tests of `packaging/release/assets.py`. The script does two jobs:
- It checks that a release folder holds every file of one version and nothing of another, as REQ-T10-07 criterion 1 and its Measure ask ("the same version in each").
- It lists the files still missing from a GitHub release, so that a second run completes a half-published release and publishes nothing twice (criterion 6, REQ-T01-03).

Specifications:
- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- REQ-T10-06 (SHA256SUMS is part of the release): docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- D17: docs/specs/06-decisions/distribution/d17-install-channels.md

Write one class, `TestReleaseAssets`, in `tests/packaging/release/test_assets.py`. Load the script by path with `importlib.util` and run it as a child process with `sys.executable`, as `tests/packaging/pypi/index/test_index.py` does. Write empty files with the right names in `tmp_path`.

Cover these behaviours:
- `expected()` gives the six names in order for `1.2.3` and for `0.1.0.dev0`.
- A blank version raises `ValueError`.
- `missing()` keeps the expected order and is empty for a complete list.
- `unexpected()` lists, sorted, an archive or wheel of another version (`hscaffold-1.2.2-linux-x86_64.tar.gz`) and an unknown platform (`hscaffold-1.2.3-linux-arm64.tar.gz`). It ignores unrelated names (`notes.txt`).
- `names()` lists regular files only, sorted, and raises `FileNotFoundError` for a missing folder.
- In check mode, a complete folder exits 0 and appends the success sentence to the step summary.
- In check mode, a folder missing the Windows zip exits 1 and prints `Missing: hscaffold-1.2.3-windows-x86_64.zip`.
- In check mode, a folder with a file of another version exits 1 and prints `Not of version 1.2.3: ...`.
- In check mode, a missing folder exits 1.
- In attached mode, with half the files already attached, it prints exactly the other half, one per line in expected order, and exits 0.
- In attached mode, with everything attached, it prints nothing and exits 0.
- In attached mode, a name missing from both the release and the folder exits 1 with `Missing: <name>`.
- In attached mode, a missing attached-list file exits 1.
- An unset `HSCAFFOLD_RELEASE_VERSION` exits 2.

Tests need no docstrings. Use no `unittest.mock`.

Interface (the tests and the code meet on it): Module `packaging/release/assets.py` is run by path (`uv run --no-project python packaging/release/assets.py`). It uses the standard library only and is never imported as a package. At module level it has only the imports, the class and `if __name__ == "__main__": sys.exit(ReleaseAssets.main())`.

class ReleaseAssets (no base class):
- `PROGRAM: ClassVar[str] = "hscaffold"`
- `DISTRIBUTION: ClassVar[str] = "harness_scaffold"`
- `ARCHIVES: ClassVar[Tuple[str, ...]] = ("linux-x86_64.tar.gz", "macos-arm64.tar.gz", "windows-x86_64.zip")`
- `SUMS: ClassVar[str] = "SHA256SUMS"`
- `PREFIXES: ClassVar[Tuple[str, ...]] = ("hscaffold-", "harness_scaffold-", "harness-scaffold-")`
- `FOLDER: ClassVar[str] = "release"`
- `def __init__(self, version: str, logger: Optional[Logger] = None) -> None`. Stores `self.version = version.strip()` and the logger as AGENT.md says.
- `def expected(self) -> List[str]`: returns exactly, in this order, `[f"hscaffold-{v}-linux-x86_64.tar.gz", f"hscaffold-{v}-macos-arm64.tar.gz", f"hscaffold-{v}-windows-x86_64.zip", f"harness_scaffold-{v}-py3-none-any.whl", f"harness_scaffold-{v}.tar.gz", "SHA256SUMS"]`. It raises `ValueError("The release version is blank.")` when the version is empty.
- `def missing(self, present: List[str]) -> List[str]`: the expected names not in `present`, in expected order.
- `def unexpected(self, present: List[str]) -> List[str]`: the names of `present`, sorted, that start with one of `PREFIXES` and are not expected.
- `def names(self, folder: Path) -> List[str]`: the sorted names of the regular files at the top of `folder`. It raises `FileNotFoundError(f"The release folder {folder} does not exist.")` when the folder is missing.
- `@staticmethod def main() -> int`:
  - It reads `HSCAFFOLD_RELEASE_VERSION`, `HSCAFFOLD_RELEASE_FOLDER` (default `FOLDER`) and `HSCAFFOLD_ATTACHED` (optional).
  - An empty version writes `"HSCAFFOLD_RELEASE_VERSION is not set.\n"` and returns 2.
  - A missing folder writes `str(error) + "\n"` and returns 1.
  - Check mode (`HSCAFFOLD_ATTACHED` empty):
    - It writes `f"Missing: {name}\n"` for each name of `missing(names)` and `f"Not of version {v}: {name}\n"` for each name of `unexpected(names)`, then returns 1 when any was written.
    - Otherwise it writes `f"The release folder holds the {len(expected)} files of version {v}.\n"` to stdout, appends the same sentence to `GITHUB_STEP_SUMMARY` when that is set, and returns 0.
  - Attached mode (`HSCAFFOLD_ATTACHED` names a file holding one asset name per line, already attached to the GitHub release; blank lines are ignored):
    - A missing file writes `f"The list of attached assets {path} does not exist.\n"` and returns 1.
    - Each name of `missing(attached)` that is also absent from the folder writes `f"Missing: {name}\n"` and makes it return 1.
    - Otherwise it writes each name of `missing(attached)` on its own line (`name + "\n"`, in expected order, nothing else on stdout) and returns 0.
  - Logs go to stderr at WARNING.

### <a id="k03"></a>K03: Tests of the release summary script (packaging/release/summary.py)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/packaging/release/test_summary.py`

**Done when:** `uv run pytest tests/packaging/release/test_summary.py -n 2` collects every test and fails only because `packaging/release/summary.py` does not exist yet. `uv run ruff check tests/packaging/release/test_summary.py` passes.

**Brief:**

Write the tests of `packaging/release/summary.py`. The script writes the end summary of the release pipeline:
- each channel with the URL or the command that installs it, and its state (REQ-T10-07 criterion 8);
- each failed job, which names its system, and its failed step (criterion 3).

Specifications:
- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- D17, the channels: docs/specs/06-decisions/distribution/d17-install-channels.md
- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md
- REQ-T08-03 (the summary prints no credential): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md

Write one class, `TestReleaseSummary`, in `tests/packaging/release/test_summary.py`. Load the script by path with `importlib.util` and run it as a child process with `sys.executable`, as `tests/packaging/pypi/index/test_index.py` does.

Cover these behaviours:
- `install()` gives the pinned string for each of the seven channels, with `server_url="https://github.com"`, `repository="gpbcom/harness-scaffold"` and version `1.2.3`.
- A trailing slash of `server_url` is dropped.
- The Homebrew command strips `homebrew-` from the repository name (`acme/homebrew-tools` gives `brew install acme/tools/hscaffold`).
- The Homebrew, winget and Scoop channels say `not configured` without a destination.
- An unknown channel raises `ValueError`.
- `states()`:
  - a dry run gives `dry-run` for every channel;
  - a success takes the job's `state` output (`published`, `already-published`, `not-configured`), or `published` when there is none;
  - `failure` and `cancelled` give `failed`;
  - `skipped` or an absent job gives `not-run`;
  - the two install-script channels follow `publish-release`.
- `failures()` gives `"<job> failed at the step <step>."`, `"<job> failed."` and `"<job> was cancelled."`, keeps the job order and ignores successes and skips.
- `text()`:
  - holds the heading, the publish or dry-run sentence, the table header and one row per channel in `CHANNELS` order;
  - escapes `|` in the install cell as `\|`;
  - adds `### Failures` only when there are failures.
- `main()`:
  - with `HSCAFFOLD_NEEDS` as GitHub's `toJSON(needs)` would give it and `HSCAFFOLD_RUN_JOBS` pointing at a JSON-lines file, it writes the text to stdout and appends it to `GITHUB_STEP_SUMMARY`, then exits 0;
  - a failed job line such as `{"name": "binaries / Binary · windows-latest", "conclusion": "failure", "steps": [{"name": "Freeze", "conclusion": "failure"}]}` appears in the failures as `binaries / Binary · windows-latest failed at the step Freeze.`;
  - an empty version is shown as `unknown`;
  - a missing jobs file means no failures;
  - invalid JSON in either input exits 1;
  - a secret-looking value set in a `HSCAFFOLD_*_TOKEN` environment variable never appears in the output.

Tests need no docstrings. Use no `unittest.mock`.

Interface (the tests and the code meet on it): Module `packaging/release/summary.py` is run by path (`uv run --no-project python packaging/release/summary.py`). It uses the standard library only (`json`, `os`, `sys`, `logging`, `pathlib`) and is never imported as a package. At module level it has only the imports, the class and `if __name__ == "__main__": sys.exit(ReleaseSummary.main())`.

class ReleaseSummary (no base class):
- `CHANNELS: ClassVar[Tuple[str, ...]] = ("github-release", "pypi", "homebrew", "winget", "scoop", "install-shell", "install-powershell")`
- `LABELS: ClassVar[Dict[str, str]] = {"github-release": "GitHub release", "pypi": "PyPI", "homebrew": "Homebrew tap", "winget": "winget", "scoop": "Scoop", "install-shell": "install.sh", "install-powershell": "install.ps1"}`
- `JOBS: ClassVar[Dict[str, str]] = {"github-release": "publish-release", "pypi": "publish-pypi", "homebrew": "publish-tap", "winget": "publish-winget", "scoop": "publish-scoop", "install-shell": "publish-release", "install-powershell": "publish-release"}`
- `IDENTIFIER: ClassVar[str] = "Gpbcom.HarnessScaffold"`
- `NOT_CONFIGURED: ClassVar[str] = "not configured"`
- `def __init__(self, version: str, publish: bool, server_url: str, repository: str, destinations: Dict[str, str], logger: Optional[Logger] = None) -> None`.
  - `server_url` is stored without its trailing `/`.
  - `destinations` maps `homebrew`, `winget` and `scoop` to an `owner/name` repository. A key that is absent or empty means not configured.
- `def install(self, channel: str) -> str`, with `v` the version, `s` the server URL and `r` the repository:
  - `github-release`: `f"{s}/{r}/releases/tag/v{v}"`
  - `pypi`: `f"uv tool install harness-scaffold=={v}"`
  - `homebrew`: with destination `o/n`, `f"brew install {o}/{n without a leading 'homebrew-'}/hscaffold"`, else `"not configured"`.
  - `winget`: with a destination, `f"winget install --id Gpbcom.HarnessScaffold --version {v}"`, else `"not configured"`.
  - `scoop`: with destination `d`, `f"scoop bucket add hscaffold {s}/{d}; scoop install hscaffold/hscaffold"`, else `"not configured"`.
  - `install-shell`: `f"curl -fsSL {s}/{r}/raw/v{v}/packaging/install/install.sh | HSCAFFOLD_VERSION={v} sh"`
  - `install-powershell`: `f"$env:HSCAFFOLD_VERSION = '{v}'; irm {s}/{r}/raw/v{v}/packaging/install/install.ps1 | iex"`
  - Any other channel raises `ValueError(f"Unknown channel: {channel!r}.")`.
- `def states(self, results: Dict[str, str], outputs: Dict[str, str]) -> Dict[str, str]`:
  - It maps each channel of `CHANNELS` (in order) through its job `JOBS[channel]`, with `results` as job id to result and `outputs` as job id to its `state` output.
  - The state is `"dry-run"` when not publishing.
  - Otherwise, a result of `"success"` gives `outputs.get(job)` or `"published"`; `"failure"` or `"cancelled"` gives `"failed"`; anything else, or an absent job, gives `"not-run"`.
- `def failures(self, jobs: List[Tuple[str, str, List[Tuple[str, str]]]]) -> List[str]`:
  - Each item is (job name, conclusion, [(step name, step conclusion)]), and the input order is kept.
  - A conclusion of `"failure"` gives `f"{job} failed at the step {step}."` for the first step whose conclusion is `"failure"`, or `f"{job} failed."` when no step failed.
  - `"cancelled"` gives `f"{job} was cancelled."`, and any other conclusion is skipped.
- `def text(self, states: Dict[str, str], failures: List[str]) -> str`. Lines joined with `\n`, ending with one `\n`:
  - `f"## Release v{version}"`, then `""`;
  - `"This run published the release."` when publishing, else `"Dry run: this run built and verified every channel, and published nothing."`, then `""`;
  - `"| Channel | Install | State |"`, then `"| --- | --- | --- |"`;
  - one row per channel in `CHANNELS` order: `f"| {LABELS[c]} | {install(c) with every '|' replaced by '\\|'} | {states.get(c, 'not-run')} |"`;
  - when `failures` is not empty: `""`, `"### Failures"`, `""`, then `f"- {sentence}"` for each failure.
- `@staticmethod def main() -> int`. It reads:
  - `HSCAFFOLD_RELEASE_VERSION` (empty gives `"unknown"`);
  - `HSCAFFOLD_PUBLISH` (True only when `.strip().lower() == "true"`);
  - `GITHUB_SERVER_URL` (default `https://github.com`) and `GITHUB_REPOSITORY` (default empty);
  - `HSCAFFOLD_TAP_REPOSITORY`, `HSCAFFOLD_WINGET_REPOSITORY` and `HSCAFFOLD_SCOOP_REPOSITORY`, the destinations of `homebrew`, `winget` and `scoop`;
  - `HSCAFFOLD_NEEDS`, a JSON object of job id to `{"result": str, "outputs": {"state": str, ...}}`. Empty means `{}`. The script takes `results` and `outputs["state"]` from it;
  - `HSCAFFOLD_RUN_JOBS`, the path of a JSON-lines file with one job object per line: `{"name": str, "conclusion": str or null, "steps": [{"name": str, "conclusion": str or null}]}`. A null is read as `""`. An empty variable or a missing file means no jobs.
  - Invalid JSON in either input writes `"The jobs of the run cannot be read.\n"` and returns 1.
  - Otherwise it writes `text()` to stdout, appends it to `GITHUB_STEP_SUMMARY` when that is set, and returns 0.
  - It never reads or prints any `*_TOKEN` variable. Logs go to stderr at WARNING.

### <a id="k04"></a>K04: Tests of the idempotent channel push script (packaging/release/push.sh)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/packaging/release/test_push.py`

**Done when:** `uv run pytest tests/packaging/release/test_push.py -n 2` collects every test and fails only because `packaging/release/push.sh` does not exist yet. `uv run ruff check tests/packaging/release/test_push.py` passes.

**Brief:**

Write the tests of `packaging/release/push.sh`, the one bash script that publishes the Homebrew formula, the winget manifests and the Scoop manifest. It copies a folder of files into a destination Git repository and pushes, and it does so only when something changed. Running it again on the same tag therefore publishes nothing twice (REQ-T10-07 criterion 6, REQ-T01-03). The credential comes from the environment and is never printed (REQ-T08-03). When no destination is configured it publishes nothing and says so: TICKET.md says no address is invented.

Specifications:
- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D17: docs/specs/06-decisions/distribution/d17-install-channels.md

Write one class, `TestChannelPush`, in `tests/packaging/release/test_push.py`.
- Use real Git, no mocks. In `tmp_path`, create a bare repository `server/acme/tap.git` with one initial commit on its default branch, pushed from a scratch clone.
- Run `bash packaging/release/push.sh` as a child process with `GITHUB_SERVER_URL=file://<tmp>/server`, `REPOSITORY=acme/tap`, `TOKEN=sekret-token-123`, `SOURCE=<tmp>/source`, `TARGET=Formula`, `VERSION=1.2.3`, `GITHUB_OUTPUT=<tmp>/output.txt` and `TMPDIR=<tmp>/scratch`.
- Skip the class on Windows, or when `git` or `bash` is missing.

Cover these behaviours:
- An empty `REPOSITORY`, or an empty `TOKEN`, exits 0, prints the not-configured sentence, writes `state=not-configured` and touches no repository.
- The first run exits 0 and writes `state=published`. A fresh clone of the bare repository then holds `Formula/hscaffold.rb` with the source's bytes, in a commit whose message is `hscaffold 1.2.3`.
- A second run with the same files exits 0, writes `state=already-published` and adds no commit.
- A changed source file publishes a new commit.
- A nested `TARGET` (`manifests/g/Gpbcom/HarnessScaffold/1.2.3`) is created.
- A missing `SOURCE` exits 2.
- A repository that does not exist exits 1 with the clone sentence.
- The token never appears in stdout or stderr.
- `TMPDIR` is left empty after every run, even a failed one (TKT-27).

Interface (the tests and the code meet on it): Script `packaging/release/push.sh`, run as `bash packaging/release/push.sh`. It starts with `#!/usr/bin/env bash` and `set -euo pipefail`, and never `set -x`.

Inputs, all from the environment:
- `REPOSITORY` (`owner/name`, may be empty)
- `TOKEN` (may be empty, never printed)
- `SOURCE` (folder whose files are copied)
- `TARGET` (path inside the destination repository, created with its parents)
- `VERSION`
- `GITHUB_SERVER_URL` (default `https://github.com`)
- `GITHUB_OUTPUT` (optional file the `state=` line is appended to)

Behaviour:
1. When `REPOSITORY` or `TOKEN` is empty: print `No destination is configured: nothing is published.`, append `state=not-configured`, exit 0.
2. When `SOURCE` is not a folder: print `The folder $SOURCE does not exist.` and exit 2.
3. Make a work folder with `mktemp -d`, removed by `trap ... EXIT` whatever happens.
4. Clone `$GITHUB_SERVER_URL/$REPOSITORY.git` with depth 1. Authenticate with `git -c http.extraheader="AUTHORIZATION: basic <base64 of x-access-token:$TOKEN>"`, so the token is in no URL and no printed line. On failure, print `The repository $REPOSITORY could not be cloned.` and exit 1.
5. Copy the files of `SOURCE` (recursively) into `<clone>/$TARGET`.
6. When `git status --porcelain` is empty: print `Version $VERSION is already published to $REPOSITORY.`, append `state=already-published`, exit 0.
7. Otherwise commit everything as `github-actions[bot]` &lt;`41898282+github-actions[bot]@users.noreply.github.com`> with message `hscaffold $VERSION`, then push `HEAD` to the cloned branch with the same header. On failure, print `The repository $REPOSITORY could not be pushed.` and exit 1. On success, print `Published version $VERSION to $REPOSITORY.`, append `state=published`, exit 0.

### <a id="k05"></a>K05: Tests of release.yml: triggers, plan, builds and verification

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/packaging/release/workflow/test_trigger.py`
- `tests/packaging/release/workflow/test_build.py`
- `tests/packaging/release/workflow/test_verify.py`

**Done when:** `uv run pytest tests/packaging/release/workflow/test_trigger.py tests/packaging/release/workflow/test_build.py tests/packaging/release/workflow/test_verify.py -n 2` collects every test and fails only because `.github/workflows/release.yml` does not exist yet. `uv run ruff check tests/packaging/release/workflow` passes.

**Brief:**

Write the structural tests of the first half of `.github/workflows/release.yml`: its triggers and top-level keys, the `plan` job, the calls to the packaging workflows, the `checksums` call, the `verify` job and the `manifests` job. Read the YAML with `yaml.safe_load`, as `tests/packaging/checksum/test_workflow.py` does. It is the model of style, including `cast` and parametrize. Each file is self-contained, with its own fixtures, one `Test...` class and no conftest.

Specifications:
- REQ-T10-07 criteria 1 to 4 and 7: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- REQ-T10-06: docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D17: docs/specs/06-decisions/distribution/d17-install-channels.md
- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md
- BR-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md
- Q4, no platform signing: docs/specs/07-questions/q4-code-signing-of-the-binaries.md

Files and classes:
- `test_trigger.py`, class `TestReleaseWorkflowTrigger`:
  - name, triggers, the `dry-run` input, top-level permissions, concurrency and the exact job order;
  - the file validates against the GitHub workflow schema `tests/extension/adapter/git/pipeline/schema/github.json` with `jsonschema`, read as the tests of `tests/extension/adapter/git/pipeline/` read it;
  - no `secrets: inherit`, no `${{ secrets.` inside any `run`, no `set -x`, and none of `codesign`, `notarytool`, `signtool` or `Set-AuthenticodeSignature`;
  - only the jobs `pypi`, `checksums` and `publish-pypi` hold `id-token: write`, and only `publish-release` holds `contents: write`;
  - every job that is no `uses` call has `timeout-minutes`.
- `test_build.py`, class `TestReleaseWorkflowBuild`: the `plan` job (keys, outputs, steps, env, run), the five `uses` calls with their `needs`, `with` and `permissions`, and the `manifests` job (needs, steps in order, env and run of each, upload).
- `test_verify.py`, class `TestReleaseWorkflowVerify`: the `verify` job, with its name, needs, matrix, `fail-fast: false`, permissions, default bash shell, download path, the named steps in order and their `if`, env and the parts their `run` holds.

Assert exact values where the interface pins them, and only the listed parts of free shell text. The interface is the contract with the implementer.

Interface (the tests and the code meet on it): File `.github/workflows/release.yml` (YAML, no Python module). Exact values unless a run is said to "hold" parts.

Top level:
- `name: release`
- `on`:
  - `push: {tags: ["v*"]}`
  - `workflow_dispatch: {inputs: {dry-run: {description: "Build and verify every channel, and publish nothing.", type: boolean, default: true, required: false}}}`
- `permissions: {contents: read}`
- `concurrency: {group: "release-${{ github.ref }}", cancel-in-progress: false}`
- Jobs, in this order: `plan`, `binaries`, `pypi`, `homebrew`, `winget-scoop`, `checksums`, `verify`, `manifests`, `publish-pypi`, `publish-release`, `publish-tap`, `publish-winget`, `publish-scoop`, `summary`.

Shared steps:
- CHECKOUT = `{uses: actions/checkout@v5}`
- SETUP_UV = `{uses: astral-sh/setup-uv@v6, with: {python-version: "3.11", enable-cache: true}}`
- V = `${{ needs.plan.outputs.version }}`, TAG = `${{ needs.plan.outputs.tag }}`
- URL = `${{ github.server_url }}/${{ github.repository }}/releases/download/${{ needs.plan.outputs.tag }}`
- PUBLISH_IF = `needs.plan.outputs.publish == 'true'`

`plan`:
- name `Plan`, runs-on `ubuntu-latest`, timeout-minutes 5;
- outputs `{version: "${{ steps.plan.outputs.version }}", tag: "${{ steps.plan.outputs.tag }}", publish: "${{ steps.plan.outputs.publish }}"}`;
- steps: CHECKOUT, SETUP_UV, then `{name: Plan, id: plan, env: {HSCAFFOLD_DRY_RUN: "${{ inputs.dry-run }}"}, run: "uv run --no-project python packaging/release/plan.py"}`.

Calls (keys exactly as listed, no `secrets`):
- `binaries`: `{needs: plan, uses: ./.github/workflows/package-binaries.yml}`
- `pypi`: `{needs: plan, uses: ./.github/workflows/package-pypi.yml, with: {publish: false, version: V}, permissions: {contents: read, id-token: write}}`
- `homebrew`: `{needs: plan, uses: ./.github/workflows/package-homebrew.yml}`
- `winget-scoop`: `{needs: plan, uses: ./.github/workflows/package-winget-scoop.yml}`
- `checksums`: `{needs: [binaries, pypi], uses: ./.github/workflows/package-checksums.yml, permissions: {contents: read, actions: read, id-token: write, attestations: write}}`

`verify`:
- name `Verify · ${{ matrix.os }}`, needs `[plan, checksums]`, runs-on `${{ matrix.os }}`, timeout-minutes 20;
- permissions `{contents: read}`, strategy `{fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}`, defaults `{run: {shell: bash}}`.
- Steps:
  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: "serve/download/v${{ needs.plan.outputs.version }}"}}`.
  2. `Assets`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: "serve/download/v${{ needs.plan.outputs.version }}"}`, run `uv run --no-project python packaging/release/assets.py`.
  3. `Serve`: its run holds `http.server 8766`, `--bind 127.0.0.1`, `--directory serve` and `http://127.0.0.1:8766/`, and polls for up to 30 seconds.
  4. `Install with install.sh`: if `runner.os != 'Windows'`, env `{HSCAFFOLD_DOWNLOAD_URL: "http://127.0.0.1:8766", HSCAFFOLD_VERSION: V, HSCAFFOLD_INSTALL_DIR: "${{ runner.temp }}/hscaffold-bin"}`, run holds `sh packaging/install/install.sh`.
  5. `Install with install.ps1`: if `runner.os == 'Windows'`, shell `pwsh`, the same env, run holds `./packaging/install/install.ps1`.
  6. `Version`: env `{VERSION: V, HSCAFFOLD_INSTALL_DIR: "${{ runner.temp }}/hscaffold-bin"}`. Its run holds `--version`, `hscaffold $VERSION` and `exit 1`, and runs the installed program (`hscaffold.exe` on Windows, at the path install.ps1 installs it).

`manifests`:
- name `Manifests`, needs `[plan, checksums]`, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}`.
- Steps:
  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}`.
  2. `Formula`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_SUMS: release/SHA256SUMS, HSCAFFOLD_RELEASE_URL: URL, HSCAFFOLD_FORMULA_FOLDER: build/release-manifests/homebrew}`, run `uv run --no-project python packaging/homebrew/formula.py`.
  3. `winget`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_WINGET_FOLDER: build/release-manifests/winget, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/winget/manifest.py`.
  4. `Scoop`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_SCOOP_BUCKET: build/release-manifests/scoop, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/scoop/manifest.py`.
  5. `Upload`: uses `actions/upload-artifact@v4` with `{name: release-manifests, path: build/release-manifests, if-no-files-found: error, retention-days: 7}`.

`publish-pypi`:
- name `Publish · PyPI`, needs `[plan, verify, manifests, homebrew, winget-scoop]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;
- environment `pypi`, permissions `{contents: read, id-token: write}`, outputs `{state: "${{ steps.state.outputs.state }}"}`.
- Steps:
  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: pypi-dist, path: dist}}`.
  2. `Exists` (id `exists`): env `{HSCAFFOLD_PACKAGE_INDEX: "https://pypi.org", HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/pypi/index.py`.
  3. `Publish`: if `steps.exists.outputs.exists == 'false'`, uses `pypa/gh-action-pypi-publish@release/v1` with `{packages-dir: dist}`.
  4. `State` (id `state`): env `{EXISTS: "${{ steps.exists.outputs.exists }}"}`, run holds `state=already-published`, `state=published` and `GITHUB_OUTPUT`.

`publish-release`:
- name `Publish · GitHub release`, needs `[plan, publish-pypi]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;
- permissions `{contents: write}`, outputs `{state: "${{ steps.release.outputs.state }}"}`.
- Steps:
  1. CHECKOUT, SETUP_UV, then download `release-checksums` to `release`.
  2. `Release` (id `release`): env `{GH_TOKEN: "${{ github.token }}", TAG: TAG, HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: release, HSCAFFOLD_ATTACHED: attached.txt}`.
  3. The run of `Release` holds `gh release view "$TAG"`, `gh release create "$TAG"`, `--verify-tag`, `docs/releases/$TAG/RELEASE_NOTES.md`, `--json assets`, `> attached.txt`, `packaging/release/assets.py`, `gh release upload "$TAG"`, `state=published`, `state=already-published` and `GITHUB_OUTPUT`.

`publish-tap`, `publish-winget` and `publish-scoop`:
- names `Publish · Homebrew tap`, `Publish · winget` and `Publish · Scoop`;
- needs `[plan, publish-release]`, `[plan, publish-tap]` and `[plan, publish-winget]`;
- each has if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}` and outputs `{state: "${{ steps.push.outputs.state }}"}`.
- Steps:
  1. CHECKOUT, then `{uses: actions/download-artifact@v4, with: {name: release-manifests, path: build/release-manifests}}`.
  2. `Push` (id `push`): run `bash packaging/release/push.sh`, env `{REPOSITORY, TOKEN, VERSION: V, SOURCE, TARGET}`, where:
     - tap: `REPOSITORY: "${{ vars.HSCAFFOLD_TAP_REPOSITORY }}"`, `TOKEN: "${{ secrets.HSCAFFOLD_TAP_TOKEN }}"`, `SOURCE: build/release-manifests/homebrew`, `TARGET: Formula`;
     - winget: `REPOSITORY: "${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}"`, `TOKEN: "${{ secrets.HSCAFFOLD_WINGET_TOKEN }}"`, `SOURCE: build/release-manifests/winget`, `TARGET: "manifests/g/Gpbcom/HarnessScaffold/${{ needs.plan.outputs.version }}"`;
     - scoop: `REPOSITORY: "${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}"`, `TOKEN: "${{ secrets.HSCAFFOLD_SCOOP_TOKEN }}"`, `SOURCE: build/release-manifests/scoop`, `TARGET: bucket`.
- These three TOKEN entries are the only `secrets.` references of the file.

`summary`:
- name `Summary`, needs all 13 other jobs in the job order above, if `always()`, runs-on `ubuntu-latest`, timeout-minutes 5, permissions `{contents: read, actions: read}`.
- Steps:
  1. CHECKOUT, SETUP_UV.
  2. `Jobs`: env `{GH_TOKEN: "${{ github.token }}"}`. Its run holds `gh api --paginate`, `actions/runs/$GITHUB_RUN_ID/attempts/$GITHUB_RUN_ATTEMPT/jobs` and `jobs.jsonl`, and writes one compact JSON object per job line with `name`, `conclusion` and `steps` (`name`, `conclusion`).
  3. `Summary`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_PUBLISH: "${{ needs.plan.outputs.publish }}", HSCAFFOLD_TAP_REPOSITORY: "${{ vars.HSCAFFOLD_TAP_REPOSITORY }}", HSCAFFOLD_WINGET_REPOSITORY: "${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}", HSCAFFOLD_SCOOP_REPOSITORY: "${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}", HSCAFFOLD_NEEDS: "${{ toJSON(needs) }}", HSCAFFOLD_RUN_JOBS: jobs.jsonl}`, run `uv run --no-project python packaging/release/summary.py`.

Rules over the whole file:
- no `secrets: inherit`;
- no `${{ secrets.` inside any `run`;
- no `set -x`;
- no `codesign`, `notarytool`, `signtool` or `Set-AuthenticodeSignature`;
- only `pypi`, `checksums` and `publish-pypi` hold `id-token: write`, and only `publish-release` holds `contents: write`;
- every job without `uses` has `timeout-minutes`.

### <a id="k06"></a>K06: Tests of release.yml: publishing order, idempotency, credentials and summary

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/packaging/release/workflow/test_publish.py`
- `tests/packaging/release/workflow/test_summary.py`

**Done when:** `uv run pytest tests/packaging/release/workflow/test_publish.py tests/packaging/release/workflow/test_summary.py -n 2` collects every test and fails only because `.github/workflows/release.yml` does not exist yet. `uv run ruff check tests/packaging/release/workflow` passes.

**Brief:**

Write the structural tests of the second half of `.github/workflows/release.yml`: the five publishing jobs and the `summary` job. Read the YAML with `yaml.safe_load`, as `tests/packaging/checksum/test_workflow.py` does. It is the model of style. Each file is self-contained, with its own fixtures, one `Test...` class and no conftest.

Specifications:
- REQ-T10-07 criteria 3 to 8: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D17: docs/specs/06-decisions/distribution/d17-install-channels.md
- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md
- FL-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md

Files and classes:
- `test_publish.py`, class `TestReleaseWorkflowPublish`:
  - Every publish job runs only when `needs.plan.outputs.publish == 'true'`. That is criteria 3 and 4: a failure upstream, a test tag or a dry run publishes nothing.
  - The `needs` chain fixes the order PyPI, GitHub release, tap, winget, Scoop (criterion 5). `publish-pypi` waits for `verify`, `manifests`, `homebrew` and `winget-scoop` (criterion 2).
  - Each job's keys, steps in order, env and run parts match the interface.
  - `Exists` comes before `Publish`, and `Publish` runs only when the version is missing. The GitHub release step is created or completed through `assets.py` in attached mode (criterion 6).
  - Each `Push` step runs `push.sh` with its own `vars.` repository and `secrets.` token, the tokens only in `env` (criterion 7).
  - Each publish job exposes a `state` output.
- `test_summary.py`, class `TestReleaseWorkflowSummary`: the `summary` job runs `always()`, needs every other job, has only `contents` and `actions` read, and its `Jobs` and `Summary` steps hold their env and run parts (criteria 3 and 8).

Assert exact values where the interface pins them, and only the listed parts of free shell text.

Interface (the tests and the code meet on it): File `.github/workflows/release.yml` (YAML, no Python module). Exact values unless a run is said to "hold" parts.

Top level:
- `name: release`
- `on`:
  - `push: {tags: ["v*"]}`
  - `workflow_dispatch: {inputs: {dry-run: {description: "Build and verify every channel, and publish nothing.", type: boolean, default: true, required: false}}}`
- `permissions: {contents: read}`
- `concurrency: {group: "release-${{ github.ref }}", cancel-in-progress: false}`
- Jobs, in this order: `plan`, `binaries`, `pypi`, `homebrew`, `winget-scoop`, `checksums`, `verify`, `manifests`, `publish-pypi`, `publish-release`, `publish-tap`, `publish-winget`, `publish-scoop`, `summary`.

Shared steps:
- CHECKOUT = `{uses: actions/checkout@v5}`
- SETUP_UV = `{uses: astral-sh/setup-uv@v6, with: {python-version: "3.11", enable-cache: true}}`
- V = `${{ needs.plan.outputs.version }}`, TAG = `${{ needs.plan.outputs.tag }}`
- URL = `${{ github.server_url }}/${{ github.repository }}/releases/download/${{ needs.plan.outputs.tag }}`
- PUBLISH_IF = `needs.plan.outputs.publish == 'true'`

`plan`:
- name `Plan`, runs-on `ubuntu-latest`, timeout-minutes 5;
- outputs `{version: "${{ steps.plan.outputs.version }}", tag: "${{ steps.plan.outputs.tag }}", publish: "${{ steps.plan.outputs.publish }}"}`;
- steps: CHECKOUT, SETUP_UV, then `{name: Plan, id: plan, env: {HSCAFFOLD_DRY_RUN: "${{ inputs.dry-run }}"}, run: "uv run --no-project python packaging/release/plan.py"}`.

Calls (keys exactly as listed, no `secrets`):
- `binaries`: `{needs: plan, uses: ./.github/workflows/package-binaries.yml}`
- `pypi`: `{needs: plan, uses: ./.github/workflows/package-pypi.yml, with: {publish: false, version: V}, permissions: {contents: read, id-token: write}}`
- `homebrew`: `{needs: plan, uses: ./.github/workflows/package-homebrew.yml}`
- `winget-scoop`: `{needs: plan, uses: ./.github/workflows/package-winget-scoop.yml}`
- `checksums`: `{needs: [binaries, pypi], uses: ./.github/workflows/package-checksums.yml, permissions: {contents: read, actions: read, id-token: write, attestations: write}}`

`verify`:
- name `Verify · ${{ matrix.os }}`, needs `[plan, checksums]`, runs-on `${{ matrix.os }}`, timeout-minutes 20;
- permissions `{contents: read}`, strategy `{fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}`, defaults `{run: {shell: bash}}`.
- Steps:
  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: "serve/download/v${{ needs.plan.outputs.version }}"}}`.
  2. `Assets`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: "serve/download/v${{ needs.plan.outputs.version }}"}`, run `uv run --no-project python packaging/release/assets.py`.
  3. `Serve`: its run holds `http.server 8766`, `--bind 127.0.0.1`, `--directory serve` and `http://127.0.0.1:8766/`, and polls for up to 30 seconds.
  4. `Install with install.sh`: if `runner.os != 'Windows'`, env `{HSCAFFOLD_DOWNLOAD_URL: "http://127.0.0.1:8766", HSCAFFOLD_VERSION: V, HSCAFFOLD_INSTALL_DIR: "${{ runner.temp }}/hscaffold-bin"}`, run holds `sh packaging/install/install.sh`.
  5. `Install with install.ps1`: if `runner.os == 'Windows'`, shell `pwsh`, the same env, run holds `./packaging/install/install.ps1`.
  6. `Version`: env `{VERSION: V, HSCAFFOLD_INSTALL_DIR: "${{ runner.temp }}/hscaffold-bin"}`. Its run holds `--version`, `hscaffold $VERSION` and `exit 1`, and runs the installed program (`hscaffold.exe` on Windows, at the path install.ps1 installs it).

`manifests`:
- name `Manifests`, needs `[plan, checksums]`, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}`.
- Steps:
  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}`.
  2. `Formula`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_SUMS: release/SHA256SUMS, HSCAFFOLD_RELEASE_URL: URL, HSCAFFOLD_FORMULA_FOLDER: build/release-manifests/homebrew}`, run `uv run --no-project python packaging/homebrew/formula.py`.
  3. `winget`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_WINGET_FOLDER: build/release-manifests/winget, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/winget/manifest.py`.
  4. `Scoop`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_SCOOP_BUCKET: build/release-manifests/scoop, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/scoop/manifest.py`.
  5. `Upload`: uses `actions/upload-artifact@v4` with `{name: release-manifests, path: build/release-manifests, if-no-files-found: error, retention-days: 7}`.

`publish-pypi`:
- name `Publish · PyPI`, needs `[plan, verify, manifests, homebrew, winget-scoop]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;
- environment `pypi`, permissions `{contents: read, id-token: write}`, outputs `{state: "${{ steps.state.outputs.state }}"}`.
- Steps:
  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: pypi-dist, path: dist}}`.
  2. `Exists` (id `exists`): env `{HSCAFFOLD_PACKAGE_INDEX: "https://pypi.org", HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/pypi/index.py`.
  3. `Publish`: if `steps.exists.outputs.exists == 'false'`, uses `pypa/gh-action-pypi-publish@release/v1` with `{packages-dir: dist}`.
  4. `State` (id `state`): env `{EXISTS: "${{ steps.exists.outputs.exists }}"}`, run holds `state=already-published`, `state=published` and `GITHUB_OUTPUT`.

`publish-release`:
- name `Publish · GitHub release`, needs `[plan, publish-pypi]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;
- permissions `{contents: write}`, outputs `{state: "${{ steps.release.outputs.state }}"}`.
- Steps:
  1. CHECKOUT, SETUP_UV, then download `release-checksums` to `release`.
  2. `Release` (id `release`): env `{GH_TOKEN: "${{ github.token }}", TAG: TAG, HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: release, HSCAFFOLD_ATTACHED: attached.txt}`.
  3. The run of `Release` holds `gh release view "$TAG"`, `gh release create "$TAG"`, `--verify-tag`, `docs/releases/$TAG/RELEASE_NOTES.md`, `--json assets`, `> attached.txt`, `packaging/release/assets.py`, `gh release upload "$TAG"`, `state=published`, `state=already-published` and `GITHUB_OUTPUT`.

`publish-tap`, `publish-winget` and `publish-scoop`:
- names `Publish · Homebrew tap`, `Publish · winget` and `Publish · Scoop`;
- needs `[plan, publish-release]`, `[plan, publish-tap]` and `[plan, publish-winget]`;
- each has if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}` and outputs `{state: "${{ steps.push.outputs.state }}"}`.
- Steps:
  1. CHECKOUT, then `{uses: actions/download-artifact@v4, with: {name: release-manifests, path: build/release-manifests}}`.
  2. `Push` (id `push`): run `bash packaging/release/push.sh`, env `{REPOSITORY, TOKEN, VERSION: V, SOURCE, TARGET}`, where:
     - tap: `REPOSITORY: "${{ vars.HSCAFFOLD_TAP_REPOSITORY }}"`, `TOKEN: "${{ secrets.HSCAFFOLD_TAP_TOKEN }}"`, `SOURCE: build/release-manifests/homebrew`, `TARGET: Formula`;
     - winget: `REPOSITORY: "${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}"`, `TOKEN: "${{ secrets.HSCAFFOLD_WINGET_TOKEN }}"`, `SOURCE: build/release-manifests/winget`, `TARGET: "manifests/g/Gpbcom/HarnessScaffold/${{ needs.plan.outputs.version }}"`;
     - scoop: `REPOSITORY: "${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}"`, `TOKEN: "${{ secrets.HSCAFFOLD_SCOOP_TOKEN }}"`, `SOURCE: build/release-manifests/scoop`, `TARGET: bucket`.
- These three TOKEN entries are the only `secrets.` references of the file.

`summary`:
- name `Summary`, needs all 13 other jobs in the job order above, if `always()`, runs-on `ubuntu-latest`, timeout-minutes 5, permissions `{contents: read, actions: read}`.
- Steps:
  1. CHECKOUT, SETUP_UV.
  2. `Jobs`: env `{GH_TOKEN: "${{ github.token }}"}`. Its run holds `gh api --paginate`, `actions/runs/$GITHUB_RUN_ID/attempts/$GITHUB_RUN_ATTEMPT/jobs` and `jobs.jsonl`, and writes one compact JSON object per job line with `name`, `conclusion` and `steps` (`name`, `conclusion`).
  3. `Summary`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_PUBLISH: "${{ needs.plan.outputs.publish }}", HSCAFFOLD_TAP_REPOSITORY: "${{ vars.HSCAFFOLD_TAP_REPOSITORY }}", HSCAFFOLD_WINGET_REPOSITORY: "${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}", HSCAFFOLD_SCOOP_REPOSITORY: "${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}", HSCAFFOLD_NEEDS: "${{ toJSON(needs) }}", HSCAFFOLD_RUN_JOBS: jobs.jsonl}`, run `uv run --no-project python packaging/release/summary.py`.

Rules over the whole file:
- no `secrets: inherit`;
- no `${{ secrets.` inside any `run`;
- no `set -x`;
- no `codesign`, `notarytool`, `signtool` or `Set-AuthenticodeSignature`;
- only `pypi`, `checksums` and `publish-pypi` hold `id-token: write`, and only `publish-release` holds `contents: write`;
- every job without `uses` has `timeout-minutes`.

### <a id="k07"></a>K07: Update the tests of the packaging workflows the release pipeline calls

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/packaging/freeze/workflow/test_package_binaries.py`
- `tests/packaging/homebrew/workflow/test_package_homebrew.py`
- `tests/ci/workflows/test_package_workflows.py`
- `tests/packaging/pypi/test_workflow.py`

**Done when:** `uv run pytest tests/packaging/freeze/workflow tests/packaging/homebrew/workflow tests/packaging/pypi/test_workflow.py -n 2` and `uv run pytest tests/ci/workflows/test_package_workflows.py -n 2` fail only on the new expectations (workflow_call missing, version input missing). `uv run ruff check` on the four files passes.

**Brief:**

The release pipeline calls the packaging workflows of T9.01 to T9.06. TICKET.md (assumption 4) takes the smallest change that makes them callable to be part of this ticket. Update their tests so that they expect it, before the workflows change.
- `package-binaries.yml` and `package-homebrew.yml` gain a bare `workflow_call:` trigger.
- `package-pypi.yml` gains a string input `version` on both its triggers, so that a test tag that is not `v<project version>` still builds a wheel of the project version.

Specifications:
- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- REQ-T10-01: docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md
- REQ-T10-02: docs/specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md
- REQ-T10-03: docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md
- D17: docs/specs/06-decisions/distribution/d17-install-channels.md

What to change:
- `tests/packaging/freeze/workflow/test_package_binaries.py` and `tests/packaging/homebrew/workflow/test_package_homebrew.py`:
  - the trigger set becomes `{pull_request, push, workflow_dispatch, workflow_call}`;
  - add a test that `workflow_call` takes no input (`in (None, {})`);
  - rename the test that counts the triggers so that its name says four.
- `tests/ci/workflows/test_package_workflows.py`, `test_the_pull_request_and_the_push_triggers_stay`: the expected set gains `workflow_call`.
- `tests/packaging/pypi/test_workflow.py`:
  - both triggers' inputs are `["publish", "version"]`, in that order, and `publish` is unchanged;
  - `version` equals the dict of the interface on both triggers;
  - the `Metadata` step's `HSCAFFOLD_RELEASE_TAG` is the new expression;
  - nothing else changes.

Keep every other assertion. Edit only what these changes need.

Interface (the tests and the code meet on it): YAML only, no Python module.

`.github/workflows/package-binaries.yml` and `.github/workflows/package-homebrew.yml`:
- `on` gains `workflow_call:` with no value, after `workflow_dispatch:`.
- Their `pull_request`, `push` and `workflow_dispatch` triggers and every job stay as they are.

`.github/workflows/package-pypi.yml`:
- On both `workflow_dispatch.inputs` and `workflow_call.inputs`, after `publish`, add `version: {description: "The version the wheel must hold, the tag's when empty.", type: string, default: "", required: false}`.
- The `Metadata` step of job `build` has `env.HSCAFFOLD_RELEASE_TAG: "${{ inputs.version || (github.ref_type == 'tag' && github.ref_name || '') }}"`.
- Nothing else changes.

### <a id="k08"></a>K08: Write packaging/release/plan.py

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `packaging/release/plan.py`

**Done when:** `uv run pytest tests/packaging/release/test_plan.py -n 2` passes. `uv run ruff check packaging/release/plan.py` and `uv run ruff format --check packaging/release/plan.py` pass.

**Brief:**

Write `packaging/release/plan.py`, the first step of the release pipeline. It decides the version a run builds and whether the run publishes:
- only a real release tag `v<x.y.z>` that equals the project version publishes;
- any other tag, a branch, or a dry run builds and verifies everything and publishes nothing.

Specifications:
- REQ-T10-07 criteria 1 and 4: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md
- BR-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md

Write it like `packaging/pypi/index.py` and `packaging/homebrew/formula.py`, following AGENT.md:
- standard library only, run by path;
- `from __future__ import annotations` and the import group comments;
- one class with a Google docstring listing every attribute;
- the banners (28 `#`);
- the logger stored as `logger if logger else getLogger(__name__)`;
- lazy logs, and an `ERROR` log just before each raise;
- British English, no em dash.

The tests of K01 (`tests/packaging/release/test_plan.py`) are the contract. Do not change them. A test you think is wrong goes back through `blocked_by` (TKT-19).

Interface (the tests and the code meet on it): Module `packaging/release/plan.py` is run by path (`uv run --no-project python packaging/release/plan.py`). It uses the standard library only (`tomllib`, `re`, `os`, `sys`, `logging`, `pathlib`) and is never imported as a package. At module level it has only the imports, the class and `if __name__ == "__main__": sys.exit(ReleasePlan.main())`.

class ReleasePlan (no base class):
- `TAG: ClassVar[re.Pattern[str]] = re.compile(r"^v(\d+\.\d+\.\d+)$")`
- `PYPROJECT: ClassVar[str] = "pyproject.toml"`
- `EVENTS: ClassVar[Tuple[str, ...]] = ("push", "workflow_dispatch")`
- `def __init__(self, event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None) -> None`. Stores `event`, `ref_type`, `ref_name`, `dry_run`, `project_version` and `self.logger = logger if logger else getLogger(__name__)`.
- `def release_tag(self) -> bool`: True only when `ref_type == "tag"` and `TAG` matches `ref_name`.
- `def version(self) -> str`: returns `project_version.strip()`. It raises `ValueError("The project version is blank.")` when that is empty. It raises `ValueError(f"The tag {ref_name} does not match the project version {project_version}.")` when `release_tag()` holds and the tag's `x.y.z` differs from the stripped project version.
- `def publish(self) -> bool`: True only when `release_tag()`, `not dry_run` and `event in EVENTS`.
- `def reason(self) -> str`. Exactly one of these, with `version()`:
  - publish: `f"The tag {ref_name} is a release tag: version {version} is built, verified and published."`
  - release tag with dry_run: `f"This run is a dry run: version {version} is built and verified, and nothing is published."`
  - any other ref: `f"The ref {ref_name} is not a release tag: version {version} is built and verified, and nothing is published."`
- `@staticmethod def project_version(pyproject: Path) -> str`: returns `[project].version` of the TOML file. It raises `FileNotFoundError(f"The file {pyproject} does not exist.")` when the file is missing. It raises `ValueError(f"The file {pyproject} holds no project version.")` when the file is not TOML or has no string `[project].version`.
- `@staticmethod def main() -> int`:
  - It reads `GITHUB_EVENT_NAME`, `GITHUB_REF_TYPE`, `GITHUB_REF_NAME`, `HSCAFFOLD_DRY_RUN` and `HSCAFFOLD_PYPROJECT` (default `pyproject.toml`).
  - The dry run is False when `HSCAFFOLD_DRY_RUN.strip().lower()` is `""` or `"false"`, and True for any other value.
  - An empty `GITHUB_EVENT_NAME` writes `"GITHUB_EVENT_NAME is not set.\n"` to stdout and returns 2. An empty `GITHUB_REF_NAME` writes `"GITHUB_REF_NAME is not set.\n"` and returns 2.
  - A `FileNotFoundError` or `ValueError` from `project_version()` or `version()` writes `str(error) + "\n"` to stdout and returns 1. Nothing is written to `GITHUB_OUTPUT` in that case.
  - On success it writes `reason() + "\n"` to stdout. It appends `version=<v>\n`, `tag=v<v>\n` and `publish=true\n` (or `publish=false\n`) to the file of `GITHUB_OUTPUT` when that variable is set, and `reason() + "\n"` to `GITHUB_STEP_SUMMARY` when set. It returns 0.
  - Logs go to stderr at WARNING (`logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`).

### <a id="k09"></a>K09: Write packaging/release/assets.py

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `packaging/release/assets.py`

**Done when:** `uv run pytest tests/packaging/release/test_assets.py -n 2` passes. `uv run ruff check packaging/release/assets.py` and `uv run ruff format --check packaging/release/assets.py` pass.

**Brief:**

Write `packaging/release/assets.py`. It has two modes:
- In check mode, it checks that a release folder holds every file of one version and none of another (REQ-T10-07 criterion 1 and its Measure).
- In attached mode, it lists the files still missing from the GitHub release, so that a re-run completes a half-published release and publishes nothing twice (criterion 6, REQ-T01-03).

Specifications:
- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- REQ-T10-06: docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- D17: docs/specs/06-decisions/distribution/d17-install-channels.md

The archive names follow `packaging/freeze/build_archive.py` (`hscaffold-<version>-<os>-<arch>` with `.tar.gz`, or `.zip` on Windows), and the sums file follows `packaging/checksums/sums.py`. Write it like `packaging/pypi/index.py`, following AGENT.md: standard library only, run by path, one class, Google docstrings, banners, the stored logger, lazy logs, an `ERROR` log before each raise, British English.

The tests of K02 (`tests/packaging/release/test_assets.py`) are the contract. Do not change them (TKT-19).

Interface (the tests and the code meet on it): Module `packaging/release/assets.py` is run by path (`uv run --no-project python packaging/release/assets.py`). It uses the standard library only and is never imported as a package. At module level it has only the imports, the class and `if __name__ == "__main__": sys.exit(ReleaseAssets.main())`.

class ReleaseAssets (no base class):
- `PROGRAM: ClassVar[str] = "hscaffold"`
- `DISTRIBUTION: ClassVar[str] = "harness_scaffold"`
- `ARCHIVES: ClassVar[Tuple[str, ...]] = ("linux-x86_64.tar.gz", "macos-arm64.tar.gz", "windows-x86_64.zip")`
- `SUMS: ClassVar[str] = "SHA256SUMS"`
- `PREFIXES: ClassVar[Tuple[str, ...]] = ("hscaffold-", "harness_scaffold-", "harness-scaffold-")`
- `FOLDER: ClassVar[str] = "release"`
- `def __init__(self, version: str, logger: Optional[Logger] = None) -> None`. Stores `self.version = version.strip()` and the logger as AGENT.md says.
- `def expected(self) -> List[str]`: returns exactly, in this order, `[f"hscaffold-{v}-linux-x86_64.tar.gz", f"hscaffold-{v}-macos-arm64.tar.gz", f"hscaffold-{v}-windows-x86_64.zip", f"harness_scaffold-{v}-py3-none-any.whl", f"harness_scaffold-{v}.tar.gz", "SHA256SUMS"]`. It raises `ValueError("The release version is blank.")` when the version is empty.
- `def missing(self, present: List[str]) -> List[str]`: the expected names not in `present`, in expected order.
- `def unexpected(self, present: List[str]) -> List[str]`: the names of `present`, sorted, that start with one of `PREFIXES` and are not expected.
- `def names(self, folder: Path) -> List[str]`: the sorted names of the regular files at the top of `folder`. It raises `FileNotFoundError(f"The release folder {folder} does not exist.")` when the folder is missing.
- `@staticmethod def main() -> int`:
  - It reads `HSCAFFOLD_RELEASE_VERSION`, `HSCAFFOLD_RELEASE_FOLDER` (default `FOLDER`) and `HSCAFFOLD_ATTACHED` (optional).
  - An empty version writes `"HSCAFFOLD_RELEASE_VERSION is not set.\n"` and returns 2.
  - A missing folder writes `str(error) + "\n"` and returns 1.
  - Check mode (`HSCAFFOLD_ATTACHED` empty):
    - It writes `f"Missing: {name}\n"` for each name of `missing(names)` and `f"Not of version {v}: {name}\n"` for each name of `unexpected(names)`, then returns 1 when any was written.
    - Otherwise it writes `f"The release folder holds the {len(expected)} files of version {v}.\n"` to stdout, appends the same sentence to `GITHUB_STEP_SUMMARY` when that is set, and returns 0.
  - Attached mode (`HSCAFFOLD_ATTACHED` names a file holding one asset name per line, already attached to the GitHub release; blank lines are ignored):
    - A missing file writes `f"The list of attached assets {path} does not exist.\n"` and returns 1.
    - Each name of `missing(attached)` that is also absent from the folder writes `f"Missing: {name}\n"` and makes it return 1.
    - Otherwise it writes each name of `missing(attached)` on its own line (`name + "\n"`, in expected order, nothing else on stdout) and returns 0.
  - Logs go to stderr at WARNING.

### <a id="k10"></a>K10: Write packaging/release/summary.py

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `packaging/release/summary.py`

**Done when:** `uv run pytest tests/packaging/release/test_summary.py -n 2` passes. `uv run ruff check packaging/release/summary.py` and `uv run ruff format --check packaging/release/summary.py` pass.

**Brief:**

Write `packaging/release/summary.py`, the summary of the release pipeline:
- each channel with the URL or the command that installs it, and its state (REQ-T10-07 criterion 8);
- the failed jobs, which name their system, and their failed steps (criterion 3).

It never reads or prints a credential (REQ-T08-03).

Specifications:
- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D17: docs/specs/06-decisions/distribution/d17-install-channels.md
- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md

The winget identifier `Gpbcom.HarnessScaffold` is the one of `packaging/winget/manifest.py`. Write it like `packaging/pypi/index.py`, following AGENT.md: standard library only, run by path, one class, Google docstrings, banners, the stored logger, lazy logs, an `ERROR` log before each raise, British English.

The tests of K03 (`tests/packaging/release/test_summary.py`) are the contract. Do not change them (TKT-19).

Interface (the tests and the code meet on it): Module `packaging/release/summary.py` is run by path (`uv run --no-project python packaging/release/summary.py`). It uses the standard library only (`json`, `os`, `sys`, `logging`, `pathlib`) and is never imported as a package. At module level it has only the imports, the class and `if __name__ == "__main__": sys.exit(ReleaseSummary.main())`.

class ReleaseSummary (no base class):
- `CHANNELS: ClassVar[Tuple[str, ...]] = ("github-release", "pypi", "homebrew", "winget", "scoop", "install-shell", "install-powershell")`
- `LABELS: ClassVar[Dict[str, str]] = {"github-release": "GitHub release", "pypi": "PyPI", "homebrew": "Homebrew tap", "winget": "winget", "scoop": "Scoop", "install-shell": "install.sh", "install-powershell": "install.ps1"}`
- `JOBS: ClassVar[Dict[str, str]] = {"github-release": "publish-release", "pypi": "publish-pypi", "homebrew": "publish-tap", "winget": "publish-winget", "scoop": "publish-scoop", "install-shell": "publish-release", "install-powershell": "publish-release"}`
- `IDENTIFIER: ClassVar[str] = "Gpbcom.HarnessScaffold"`
- `NOT_CONFIGURED: ClassVar[str] = "not configured"`
- `def __init__(self, version: str, publish: bool, server_url: str, repository: str, destinations: Dict[str, str], logger: Optional[Logger] = None) -> None`.
  - `server_url` is stored without its trailing `/`.
  - `destinations` maps `homebrew`, `winget` and `scoop` to an `owner/name` repository. A key that is absent or empty means not configured.
- `def install(self, channel: str) -> str`, with `v` the version, `s` the server URL and `r` the repository:
  - `github-release`: `f"{s}/{r}/releases/tag/v{v}"`
  - `pypi`: `f"uv tool install harness-scaffold=={v}"`
  - `homebrew`: with destination `o/n`, `f"brew install {o}/{n without a leading 'homebrew-'}/hscaffold"`, else `"not configured"`.
  - `winget`: with a destination, `f"winget install --id Gpbcom.HarnessScaffold --version {v}"`, else `"not configured"`.
  - `scoop`: with destination `d`, `f"scoop bucket add hscaffold {s}/{d}; scoop install hscaffold/hscaffold"`, else `"not configured"`.
  - `install-shell`: `f"curl -fsSL {s}/{r}/raw/v{v}/packaging/install/install.sh | HSCAFFOLD_VERSION={v} sh"`
  - `install-powershell`: `f"$env:HSCAFFOLD_VERSION = '{v}'; irm {s}/{r}/raw/v{v}/packaging/install/install.ps1 | iex"`
  - Any other channel raises `ValueError(f"Unknown channel: {channel!r}.")`.
- `def states(self, results: Dict[str, str], outputs: Dict[str, str]) -> Dict[str, str]`:
  - It maps each channel of `CHANNELS` (in order) through its job `JOBS[channel]`, with `results` as job id to result and `outputs` as job id to its `state` output.
  - The state is `"dry-run"` when not publishing.
  - Otherwise, a result of `"success"` gives `outputs.get(job)` or `"published"`; `"failure"` or `"cancelled"` gives `"failed"`; anything else, or an absent job, gives `"not-run"`.
- `def failures(self, jobs: List[Tuple[str, str, List[Tuple[str, str]]]]) -> List[str]`:
  - Each item is (job name, conclusion, [(step name, step conclusion)]), and the input order is kept.
  - A conclusion of `"failure"` gives `f"{job} failed at the step {step}."` for the first step whose conclusion is `"failure"`, or `f"{job} failed."` when no step failed.
  - `"cancelled"` gives `f"{job} was cancelled."`, and any other conclusion is skipped.
- `def text(self, states: Dict[str, str], failures: List[str]) -> str`. Lines joined with `\n`, ending with one `\n`:
  - `f"## Release v{version}"`, then `""`;
  - `"This run published the release."` when publishing, else `"Dry run: this run built and verified every channel, and published nothing."`, then `""`;
  - `"| Channel | Install | State |"`, then `"| --- | --- | --- |"`;
  - one row per channel in `CHANNELS` order: `f"| {LABELS[c]} | {install(c) with every '|' replaced by '\\|'} | {states.get(c, 'not-run')} |"`;
  - when `failures` is not empty: `""`, `"### Failures"`, `""`, then `f"- {sentence}"` for each failure.
- `@staticmethod def main() -> int`. It reads:
  - `HSCAFFOLD_RELEASE_VERSION` (empty gives `"unknown"`);
  - `HSCAFFOLD_PUBLISH` (True only when `.strip().lower() == "true"`);
  - `GITHUB_SERVER_URL` (default `https://github.com`) and `GITHUB_REPOSITORY` (default empty);
  - `HSCAFFOLD_TAP_REPOSITORY`, `HSCAFFOLD_WINGET_REPOSITORY` and `HSCAFFOLD_SCOOP_REPOSITORY`, the destinations of `homebrew`, `winget` and `scoop`;
  - `HSCAFFOLD_NEEDS`, a JSON object of job id to `{"result": str, "outputs": {"state": str, ...}}`. Empty means `{}`. The script takes `results` and `outputs["state"]` from it;
  - `HSCAFFOLD_RUN_JOBS`, the path of a JSON-lines file with one job object per line: `{"name": str, "conclusion": str or null, "steps": [{"name": str, "conclusion": str or null}]}`. A null is read as `""`. An empty variable or a missing file means no jobs.
  - Invalid JSON in either input writes `"The jobs of the run cannot be read.\n"` and returns 1.
  - Otherwise it writes `text()` to stdout, appends it to `GITHUB_STEP_SUMMARY` when that is set, and returns 0.
  - It never reads or prints any `*_TOKEN` variable. Logs go to stderr at WARNING.

### <a id="k11"></a>K11: Write packaging/release/push.sh

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `packaging/release/push.sh`

**Done when:** `uv run pytest tests/packaging/release/test_push.py -n 2` passes, and `bash -n packaging/release/push.sh` passes.

**Brief:**

Write `packaging/release/push.sh`, the one script that publishes the Homebrew formula, the winget manifests and the Scoop manifest into their destination repositories. It publishes only when something changed, so a re-run on the same tag publishes nothing twice (REQ-T10-07 criterion 6, REQ-T01-03). It takes the token from the environment and never prints it (REQ-T08-03, criterion 7). It does nothing but say so when no destination is configured: TICKET.md says no address is invented.

Specifications:
- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D17: docs/specs/06-decisions/distribution/d17-install-channels.md

Write it for bash on Linux, with a short header comment saying what it does and its inputs, as the workflow scripts of `.github/workflows/` comment their steps. Messages are full sentences in British English, with no em dash. Remove the work folder on every exit (TKT-27). Make the file executable (mode 755) if your hand-off keeps modes. The workflow runs it with `bash`, so it works either way.

The tests of K04 (`tests/packaging/release/test_push.py`) are the contract. Do not change them (TKT-19).

Interface (the tests and the code meet on it): Script `packaging/release/push.sh`, run as `bash packaging/release/push.sh`. It starts with `#!/usr/bin/env bash` and `set -euo pipefail`, and never `set -x`.

Inputs, all from the environment:
- `REPOSITORY` (`owner/name`, may be empty)
- `TOKEN` (may be empty, never printed)
- `SOURCE` (folder whose files are copied)
- `TARGET` (path inside the destination repository, created with its parents)
- `VERSION`
- `GITHUB_SERVER_URL` (default `https://github.com`)
- `GITHUB_OUTPUT` (optional file the `state=` line is appended to)

Behaviour:
1. When `REPOSITORY` or `TOKEN` is empty: print `No destination is configured: nothing is published.`, append `state=not-configured`, exit 0.
2. When `SOURCE` is not a folder: print `The folder $SOURCE does not exist.` and exit 2.
3. Make a work folder with `mktemp -d`, removed by `trap ... EXIT` whatever happens.
4. Clone `$GITHUB_SERVER_URL/$REPOSITORY.git` with depth 1. Authenticate with `git -c http.extraheader="AUTHORIZATION: basic <base64 of x-access-token:$TOKEN>"`, so the token is in no URL and no printed line. On failure, print `The repository $REPOSITORY could not be cloned.` and exit 1.
5. Copy the files of `SOURCE` (recursively) into `<clone>/$TARGET`.
6. When `git status --porcelain` is empty: print `Version $VERSION is already published to $REPOSITORY.`, append `state=already-published`, exit 0.
7. Otherwise commit everything as `github-actions[bot]` &lt;`41898282+github-actions[bot]@users.noreply.github.com`> with message `hscaffold $VERSION`, then push `HEAD` to the cloned branch with the same header. On failure, print `The repository $REPOSITORY could not be pushed.` and exit 1. On success, print `Published version $VERSION to $REPOSITORY.`, append `state=published`, exit 0.

### <a id="k12"></a>K12: Make the packaging workflows callable by the release pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `.github/workflows/package-binaries.yml`
- `.github/workflows/package-homebrew.yml`
- `.github/workflows/package-pypi.yml`

**Done when:** `uv run pytest tests/packaging/freeze/workflow tests/packaging/homebrew/workflow tests/packaging/pypi/test_workflow.py -n 2` and `uv run pytest tests/ci/workflows -n 2` pass.

**Brief:**

Make the smallest change that lets `release.yml` call the packaging workflows of T9.01 to T9.03 (TICKET.md assumption 4).
- `package-binaries.yml` and `package-homebrew.yml` gain a bare `workflow_call:` trigger. Their `scope` job already reads the caller's event, so a tag push builds on all their systems.
- `package-pypi.yml` gains a string input `version` on both triggers. Its `Metadata` step checks the wheel against that version when it is given, and against the tag as before when it is empty. A test tag that is not `v<project version>` can then still be built and verified.

Change nothing else. Keep every job, step, comment and path filter as it is. If a comment at the top of a file says what calls it, a one-line mention of `release.yml` is fine.

Specifications:
- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- REQ-T10-01: docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md
- REQ-T10-02: docs/specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md
- REQ-T10-03: docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md
- D17: docs/specs/06-decisions/distribution/d17-install-channels.md

The tests updated by K07 are the contract. Changing `.github/workflows/` means the person merges the pull request (automerge labels it `needs-person`).

Interface (the tests and the code meet on it): YAML only, no Python module.

`.github/workflows/package-binaries.yml` and `.github/workflows/package-homebrew.yml`:
- `on` gains `workflow_call:` with no value, after `workflow_dispatch:`.
- Their `pull_request`, `push` and `workflow_dispatch` triggers and every job stay as they are.

`.github/workflows/package-pypi.yml`:
- On both `workflow_dispatch.inputs` and `workflow_call.inputs`, after `publish`, add `version: {description: "The version the wheel must hold, the tag's when empty.", type: string, default: "", required: false}`.
- The `Metadata` step of job `build` has `env.HSCAFFOLD_RELEASE_TAG: "${{ inputs.version || (github.ref_type == 'tag' && github.ref_name || '') }}"`.
- Nothing else changes.

### <a id="k13"></a>K13: Write .github/workflows/release.yml, the one release pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05), [K06](#k06) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `.github/workflows/release.yml`

**Done when:** `uv run pytest tests/packaging/release/workflow -n 2` passes, and the file loads with `python3 -c "import yaml,sys; yaml.safe_load(open('.github/workflows/release.yml', encoding='utf-8'))"`.

**Brief:**

Write `.github/workflows/release.yml`, the one workflow that builds, verifies and publishes every install channel from one tag.

Specifications:
- REQ-T10-07, every criterion but the documentation site, which T9.10 adds: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- D17, "One release pipeline produces every channel": docs/specs/06-decisions/distribution/d17-install-channels.md
- REQ-T10-06: docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md
- FL-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md
- BR-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md
- T10: docs/specs/03-technical/t10-distribution/README.md
- NFR-SEC-09: docs/specs/05-non-functional/security.md
- Q4, no platform signing: docs/specs/07-questions/q4-code-signing-of-the-binaries.md

How it runs:
1. `plan` decides the version and whether to publish (`packaging/release/plan.py`).
2. The builds call the existing workflows: `package-binaries.yml`, `package-pypi.yml` (never publishing, with `version`), `package-homebrew.yml`, `package-winget-scoop.yml` and `package-checksums.yml`. Artefacts of called workflows belong to this run, so `package-checksums.yml` with no `run-id` sums them.
3. `verify` installs the release's own archives on Linux, macOS and Windows through `install.sh` and `install.ps1`, from a local server laid out like a GitHub release (`<base>/download/v<version>/`), then checks `hscaffold --version`. Read `packaging/install/install.sh` and `install.ps1` for their variables and where they install.
4. `manifests` writes the formula and manifests of the release from `SHA256SUMS`, with the scripts of `packaging/homebrew/`, `packaging/winget/` and `packaging/scoop/`.
5. The publish jobs run only on a real release tag, chained in the fixed order PyPI, GitHub release, tap, winget, Scoop.
   - The GitHub release may already exist, since automerge.yml creates `v<version>`. It is completed with only the missing assets (`assets.py` with `HSCAFFOLD_ATTACHED`).
   - PyPI skips a version already there (`packaging/pypi/index.py`).
   - The tap, winget and Scoop jobs push with `packaging/release/push.sh`.
6. `summary` always runs and writes the channel table and the failed jobs and steps (`packaging/release/summary.py`).

Keep the style of `package-checksums.yml` and `package-pypi.yml`: a short header comment naming T9.07, REQ-T10-07 and D17, a comment above each job, and credentials only in `env` (`github.token`, the three `secrets.HSCAFFOLD_*_TOKEN`), never interpolated into a `run`.

The tests of K05 and K06 (`tests/packaging/release/workflow/`) are the contract. Do not change them (TKT-19). Changing `.github/workflows/` means the person merges the pull request.

Interface (the tests and the code meet on it): File `.github/workflows/release.yml` (YAML, no Python module). Exact values unless a run is said to "hold" parts.

Top level:
- `name: release`
- `on`:
  - `push: {tags: ["v*"]}`
  - `workflow_dispatch: {inputs: {dry-run: {description: "Build and verify every channel, and publish nothing.", type: boolean, default: true, required: false}}}`
- `permissions: {contents: read}`
- `concurrency: {group: "release-${{ github.ref }}", cancel-in-progress: false}`
- Jobs, in this order: `plan`, `binaries`, `pypi`, `homebrew`, `winget-scoop`, `checksums`, `verify`, `manifests`, `publish-pypi`, `publish-release`, `publish-tap`, `publish-winget`, `publish-scoop`, `summary`.

Shared steps:
- CHECKOUT = `{uses: actions/checkout@v5}`
- SETUP_UV = `{uses: astral-sh/setup-uv@v6, with: {python-version: "3.11", enable-cache: true}}`
- V = `${{ needs.plan.outputs.version }}`, TAG = `${{ needs.plan.outputs.tag }}`
- URL = `${{ github.server_url }}/${{ github.repository }}/releases/download/${{ needs.plan.outputs.tag }}`
- PUBLISH_IF = `needs.plan.outputs.publish == 'true'`

`plan`:
- name `Plan`, runs-on `ubuntu-latest`, timeout-minutes 5;
- outputs `{version: "${{ steps.plan.outputs.version }}", tag: "${{ steps.plan.outputs.tag }}", publish: "${{ steps.plan.outputs.publish }}"}`;
- steps: CHECKOUT, SETUP_UV, then `{name: Plan, id: plan, env: {HSCAFFOLD_DRY_RUN: "${{ inputs.dry-run }}"}, run: "uv run --no-project python packaging/release/plan.py"}`.

Calls (keys exactly as listed, no `secrets`):
- `binaries`: `{needs: plan, uses: ./.github/workflows/package-binaries.yml}`
- `pypi`: `{needs: plan, uses: ./.github/workflows/package-pypi.yml, with: {publish: false, version: V}, permissions: {contents: read, id-token: write}}`
- `homebrew`: `{needs: plan, uses: ./.github/workflows/package-homebrew.yml}`
- `winget-scoop`: `{needs: plan, uses: ./.github/workflows/package-winget-scoop.yml}`
- `checksums`: `{needs: [binaries, pypi], uses: ./.github/workflows/package-checksums.yml, permissions: {contents: read, actions: read, id-token: write, attestations: write}}`

`verify`:
- name `Verify · ${{ matrix.os }}`, needs `[plan, checksums]`, runs-on `${{ matrix.os }}`, timeout-minutes 20;
- permissions `{contents: read}`, strategy `{fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}`, defaults `{run: {shell: bash}}`.
- Steps:
  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: "serve/download/v${{ needs.plan.outputs.version }}"}}`.
  2. `Assets`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: "serve/download/v${{ needs.plan.outputs.version }}"}`, run `uv run --no-project python packaging/release/assets.py`.
  3. `Serve`: its run holds `http.server 8766`, `--bind 127.0.0.1`, `--directory serve` and `http://127.0.0.1:8766/`, and polls for up to 30 seconds.
  4. `Install with install.sh`: if `runner.os != 'Windows'`, env `{HSCAFFOLD_DOWNLOAD_URL: "http://127.0.0.1:8766", HSCAFFOLD_VERSION: V, HSCAFFOLD_INSTALL_DIR: "${{ runner.temp }}/hscaffold-bin"}`, run holds `sh packaging/install/install.sh`.
  5. `Install with install.ps1`: if `runner.os == 'Windows'`, shell `pwsh`, the same env, run holds `./packaging/install/install.ps1`.
  6. `Version`: env `{VERSION: V, HSCAFFOLD_INSTALL_DIR: "${{ runner.temp }}/hscaffold-bin"}`. Its run holds `--version`, `hscaffold $VERSION` and `exit 1`, and runs the installed program (`hscaffold.exe` on Windows, at the path install.ps1 installs it).

`manifests`:
- name `Manifests`, needs `[plan, checksums]`, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}`.
- Steps:
  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}`.
  2. `Formula`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_SUMS: release/SHA256SUMS, HSCAFFOLD_RELEASE_URL: URL, HSCAFFOLD_FORMULA_FOLDER: build/release-manifests/homebrew}`, run `uv run --no-project python packaging/homebrew/formula.py`.
  3. `winget`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_WINGET_FOLDER: build/release-manifests/winget, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/winget/manifest.py`.
  4. `Scoop`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_SCOOP_BUCKET: build/release-manifests/scoop, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/scoop/manifest.py`.
  5. `Upload`: uses `actions/upload-artifact@v4` with `{name: release-manifests, path: build/release-manifests, if-no-files-found: error, retention-days: 7}`.

`publish-pypi`:
- name `Publish · PyPI`, needs `[plan, verify, manifests, homebrew, winget-scoop]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;
- environment `pypi`, permissions `{contents: read, id-token: write}`, outputs `{state: "${{ steps.state.outputs.state }}"}`.
- Steps:
  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: pypi-dist, path: dist}}`.
  2. `Exists` (id `exists`): env `{HSCAFFOLD_PACKAGE_INDEX: "https://pypi.org", HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/pypi/index.py`.
  3. `Publish`: if `steps.exists.outputs.exists == 'false'`, uses `pypa/gh-action-pypi-publish@release/v1` with `{packages-dir: dist}`.
  4. `State` (id `state`): env `{EXISTS: "${{ steps.exists.outputs.exists }}"}`, run holds `state=already-published`, `state=published` and `GITHUB_OUTPUT`.

`publish-release`:
- name `Publish · GitHub release`, needs `[plan, publish-pypi]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;
- permissions `{contents: write}`, outputs `{state: "${{ steps.release.outputs.state }}"}`.
- Steps:
  1. CHECKOUT, SETUP_UV, then download `release-checksums` to `release`.
  2. `Release` (id `release`): env `{GH_TOKEN: "${{ github.token }}", TAG: TAG, HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: release, HSCAFFOLD_ATTACHED: attached.txt}`.
  3. The run of `Release` holds `gh release view "$TAG"`, `gh release create "$TAG"`, `--verify-tag`, `docs/releases/$TAG/RELEASE_NOTES.md`, `--json assets`, `> attached.txt`, `packaging/release/assets.py`, `gh release upload "$TAG"`, `state=published`, `state=already-published` and `GITHUB_OUTPUT`.

`publish-tap`, `publish-winget` and `publish-scoop`:
- names `Publish · Homebrew tap`, `Publish · winget` and `Publish · Scoop`;
- needs `[plan, publish-release]`, `[plan, publish-tap]` and `[plan, publish-winget]`;
- each has if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}` and outputs `{state: "${{ steps.push.outputs.state }}"}`.
- Steps:
  1. CHECKOUT, then `{uses: actions/download-artifact@v4, with: {name: release-manifests, path: build/release-manifests}}`.
  2. `Push` (id `push`): run `bash packaging/release/push.sh`, env `{REPOSITORY, TOKEN, VERSION: V, SOURCE, TARGET}`, where:
     - tap: `REPOSITORY: "${{ vars.HSCAFFOLD_TAP_REPOSITORY }}"`, `TOKEN: "${{ secrets.HSCAFFOLD_TAP_TOKEN }}"`, `SOURCE: build/release-manifests/homebrew`, `TARGET: Formula`;
     - winget: `REPOSITORY: "${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}"`, `TOKEN: "${{ secrets.HSCAFFOLD_WINGET_TOKEN }}"`, `SOURCE: build/release-manifests/winget`, `TARGET: "manifests/g/Gpbcom/HarnessScaffold/${{ needs.plan.outputs.version }}"`;
     - scoop: `REPOSITORY: "${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}"`, `TOKEN: "${{ secrets.HSCAFFOLD_SCOOP_TOKEN }}"`, `SOURCE: build/release-manifests/scoop`, `TARGET: bucket`.
- These three TOKEN entries are the only `secrets.` references of the file.

`summary`:
- name `Summary`, needs all 13 other jobs in the job order above, if `always()`, runs-on `ubuntu-latest`, timeout-minutes 5, permissions `{contents: read, actions: read}`.
- Steps:
  1. CHECKOUT, SETUP_UV.
  2. `Jobs`: env `{GH_TOKEN: "${{ github.token }}"}`. Its run holds `gh api --paginate`, `actions/runs/$GITHUB_RUN_ID/attempts/$GITHUB_RUN_ATTEMPT/jobs` and `jobs.jsonl`, and writes one compact JSON object per job line with `name`, `conclusion` and `steps` (`name`, `conclusion`).
  3. `Summary`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_PUBLISH: "${{ needs.plan.outputs.publish }}", HSCAFFOLD_TAP_REPOSITORY: "${{ vars.HSCAFFOLD_TAP_REPOSITORY }}", HSCAFFOLD_WINGET_REPOSITORY: "${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}", HSCAFFOLD_SCOOP_REPOSITORY: "${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}", HSCAFFOLD_NEEDS: "${{ toJSON(needs) }}", HSCAFFOLD_RUN_JOBS: jobs.jsonl}`, run `uv run --no-project python packaging/release/summary.py`.

Rules over the whole file:
- no `secrets: inherit`;
- no `${{ secrets.` inside any `run`;
- no `set -x`;
- no `codesign`, `notarytool`, `signtool` or `Set-AuthenticodeSignature`;
- only `pypi`, `checksums` and `publish-pypi` hold `id-token: write`, and only `publish-release` holds `contents: write`;
- every job without `uses` has `timeout-minutes`.

### <a id="k14"></a>K14: Update the README of .github/workflows/ for the release pipeline

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `.github/workflows/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` prints nothing.

**Brief:**

Update `.github/workflows/README.md` for `release.yml` and the packaging workflows that are now callable. Keep the shape the `readme` skill gives (`.claude/skills/readme/`) and draw no graph (TKT-29).

What to change:
- Replace the status notes and the "Proposed for P9" and "still to come (T9.07)" lines that this ticket fulfils.
- Count the workflows again.
- Add a row for `release.yml` to the workflow table, and add rows to the delivers table: REQ-T10-07, REQ-T10-06, REQ-T08-03, REQ-T01-03 and D17.
- Add business-logic bullets:
  - one tag, or a dry run by hand, builds and verifies everything;
  - only a `v<x.y.z>` tag equal to the project version publishes;
  - the fixed order PyPI, GitHub release, tap, winget, Scoop;
  - nothing is published twice, and a half-published release is completed;
  - credentials come from the secret store only;
  - tap, winget and Scoop are published only when their repository variable and token secret are set;
  - no platform signing while Q4 is open.
- Add `release.yml` to the Mermaid diagram, replacing the dotted "to come" node.
- Add a "How it works" section for `release.yml`, job by job, as the other workflows have.
- Note the `workflow_call` triggers added to `package-binaries.yml` and `package-homebrew.yml`, and the `version` input of `package-pypi.yml`.
- Add the variables and secrets table rows: `HSCAFFOLD_TAP_REPOSITORY`, `HSCAFFOLD_WINGET_REPOSITORY`, `HSCAFFOLD_SCOOP_REPOSITORY` (repository variables), `HSCAFFOLD_TAP_TOKEN`, `HSCAFFOLD_WINGET_TOKEN`, `HSCAFFOLD_SCOOP_TOKEN` (secrets), environment `pypi` for `release.yml`, and `HSCAFFOLD_DRY_RUN`, `HSCAFFOLD_ATTACHED`, `HSCAFFOLD_NEEDS`, `HSCAFFOLD_RUN_JOBS`, `HSCAFFOLD_PUBLISH`.
- Usage: a dry run by hand (`gh workflow run release.yml -f dry-run=true`), a release by tag, and a re-run on the same tag.
- Testing: `uv run pytest tests/packaging/release -n 2`.
- Add a note that PyPI's trusted publisher must name `release.yml` with the environment `pypi`.

Read the final `release.yml` and the three changed workflows. Write only what they do.

Specifications to link:
- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- REQ-T10-06: docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D17: docs/specs/06-decisions/distribution/d17-install-channels.md
- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md
- Q4: docs/specs/07-questions/q4-code-signing-of-the-binaries.md

British English, no em dash.

### <a id="k15"></a>K15: Update the README of packaging/ for the release scripts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `packaging/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder packaging` prints nothing.

**Brief:**

Update `packaging/README.md` for the new folder `packaging/release/`, which holds four scripts:
- `plan.py`: is this a release tag, which version, does the run publish;
- `assets.py`: is the list of files of a version complete, and which files is the GitHub release still missing;
- `summary.py`: the channel table and the failures at the end of the pipeline;
- `push.sh`: the idempotent push of the formula and manifests to their destination repository.

Keep the shape the `readme` skill gives (`.claude/skills/readme/`) and draw no graph (TKT-29). Add the folder to the Structure tree, the scripts' environment variables and exit codes to the usage, their tests (`tests/packaging/release/`) to Testing, the pipeline to the Mermaid diagram, and the specifications to the delivers table.

Read the final scripts and write only what they do. Specifications to link:
- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D17: docs/specs/06-decisions/distribution/d17-install-channels.md

British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the release plan script (packaging/release/plan.py)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/release/test_plan.py"
    ],
    "brief": "Write the tests of `packaging/release/plan.py`, which decides two things for one run of the release pipeline: the version it builds, and whether it publishes. Specifications: REQ-T10-07 criteria 1 and 4 (docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md), UC-F6-06 (docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), FL-F6-02 (docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md) and BR-F6-03 (docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md). automerge.yml tags a release `v<x.y.z>`.\n\nWrite one class, `TestReleasePlan`, in `tests/packaging/release/test_plan.py`. Follow the shape of `tests/packaging/pypi/index/test_index.py`:\n- Load the script by path with `importlib.util.spec_from_file_location`. The `packaging/` folder is never a package.\n- Run it as a child process with `sys.executable`. Build the environment from `os.environ` without the `HSCAFFOLD_` and `GITHUB_` variables, then set the variables of the interface. Give `GITHUB_OUTPUT` and `GITHUB_STEP_SUMMARY` files under `tmp_path`.\n- Write throw-away `pyproject.toml` files in `tmp_path`.\n\nCover these behaviours (use parametrize where it fits):\n- A push of `v1.2.3` with project version `1.2.3` publishes. The outputs are `version=1.2.3`, `tag=v1.2.3` and `publish=true`.\n- A `workflow_dispatch` on `v1.2.3` with `HSCAFFOLD_DRY_RUN=true` does not publish, and its reason is the dry-run sentence.\n- A `workflow_dispatch` on `v1.2.3` with `HSCAFFOLD_DRY_RUN=false` publishes.\n- These are not release tags, so nothing is published and the reason is the not-a-release-tag sentence: `v1.2.3-dry.1`, `v0.1.0.dev0`, `1.2.3`, a branch ref (`GITHUB_REF_TYPE=branch`, `develop`).\n- The project version is reported even for a ref that is not a release tag.\n- A release tag whose version differs from the project version exits 1, prints the mismatch sentence and writes no output.\n- A blank project version raises `ValueError`.\n- A missing or unreadable `pyproject.toml` exits 1.\n- `GITHUB_EVENT_NAME` or `GITHUB_REF_NAME` unset exits 2.\n- `HSCAFFOLD_DRY_RUN` parsing: empty, `false` and ` FALSE ` mean no dry run. `true`, `yes` and `1` mean a dry run.\n- `project_version` reads the repository's own `pyproject.toml` and returns a non-empty string.\n- The reason sentence is appended to the step summary.\n\nTests need no docstrings. Name them as sentences. Use no `unittest.mock`. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module `packaging/release/plan.py` is run by path (`uv run --no-project python packaging/release/plan.py`). It uses the standard library only (`tomllib`, `re`, `os`, `sys`, `logging`, `pathlib`) and is never imported as a package. At module level it has only the imports, the class and `if __name__ == \"__main__\": sys.exit(ReleasePlan.main())`.\n\nclass ReleasePlan (no base class):\n- `TAG: ClassVar[re.Pattern[str]] = re.compile(r\"^v(\\d+\\.\\d+\\.\\d+)$\")`\n- `PYPROJECT: ClassVar[str] = \"pyproject.toml\"`\n- `EVENTS: ClassVar[Tuple[str, ...]] = (\"push\", \"workflow_dispatch\")`\n- `def __init__(self, event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None) -> None`. Stores `event`, `ref_type`, `ref_name`, `dry_run`, `project_version` and `self.logger = logger if logger else getLogger(__name__)`.\n- `def release_tag(self) -> bool`: True only when `ref_type == \"tag\"` and `TAG` matches `ref_name`.\n- `def version(self) -> str`: returns `project_version.strip()`. It raises `ValueError(\"The project version is blank.\")` when that is empty. It raises `ValueError(f\"The tag {ref_name} does not match the project version {project_version}.\")` when `release_tag()` holds and the tag's `x.y.z` differs from the stripped project version.\n- `def publish(self) -> bool`: True only when `release_tag()`, `not dry_run` and `event in EVENTS`.\n- `def reason(self) -> str`. Exactly one of these, with `version()`:\n  - publish: `f\"The tag {ref_name} is a release tag: version {version} is built, verified and published.\"`\n  - release tag with dry_run: `f\"This run is a dry run: version {version} is built and verified, and nothing is published.\"`\n  - any other ref: `f\"The ref {ref_name} is not a release tag: version {version} is built and verified, and nothing is published.\"`\n- `@staticmethod def project_version(pyproject: Path) -> str`: returns `[project].version` of the TOML file. It raises `FileNotFoundError(f\"The file {pyproject} does not exist.\")` when the file is missing. It raises `ValueError(f\"The file {pyproject} holds no project version.\")` when the file is not TOML or has no string `[project].version`.\n- `@staticmethod def main() -> int`:\n  - It reads `GITHUB_EVENT_NAME`, `GITHUB_REF_TYPE`, `GITHUB_REF_NAME`, `HSCAFFOLD_DRY_RUN` and `HSCAFFOLD_PYPROJECT` (default `pyproject.toml`).\n  - The dry run is False when `HSCAFFOLD_DRY_RUN.strip().lower()` is `\"\"` or `\"false\"`, and True for any other value.\n  - An empty `GITHUB_EVENT_NAME` writes `\"GITHUB_EVENT_NAME is not set.\\n\"` to stdout and returns 2. An empty `GITHUB_REF_NAME` writes `\"GITHUB_REF_NAME is not set.\\n\"` and returns 2.\n  - A `FileNotFoundError` or `ValueError` from `project_version()` or `version()` writes `str(error) + \"\\n\"` to stdout and returns 1. Nothing is written to `GITHUB_OUTPUT` in that case.\n  - On success it writes `reason() + \"\\n\"` to stdout. It appends `version=<v>\\n`, `tag=v<v>\\n` and `publish=true\\n` (or `publish=false\\n`) to the file of `GITHUB_OUTPUT` when that variable is set, and `reason() + \"\\n\"` to `GITHUB_STEP_SUMMARY` when set. It returns 0.\n  - Logs go to stderr at WARNING (`logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`).",
    "done_when": "`uv run pytest tests/packaging/release/test_plan.py -n 2` collects every test and fails only because `packaging/release/plan.py` does not exist yet. `uv run ruff check tests/packaging/release/test_plan.py` and `uv run ruff format --check tests/packaging/release/test_plan.py` pass.",
    "interface": "Module `packaging/release/plan.py` is run by path (`uv run --no-project python packaging/release/plan.py`). It uses the standard library only (`tomllib`, `re`, `os`, `sys`, `logging`, `pathlib`) and is never imported as a package. At module level it has only the imports, the class and `if __name__ == \"__main__\": sys.exit(ReleasePlan.main())`.\n\nclass ReleasePlan (no base class):\n- `TAG: ClassVar[re.Pattern[str]] = re.compile(r\"^v(\\d+\\.\\d+\\.\\d+)$\")`\n- `PYPROJECT: ClassVar[str] = \"pyproject.toml\"`\n- `EVENTS: ClassVar[Tuple[str, ...]] = (\"push\", \"workflow_dispatch\")`\n- `def __init__(self, event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None) -> None`. Stores `event`, `ref_type`, `ref_name`, `dry_run`, `project_version` and `self.logger = logger if logger else getLogger(__name__)`.\n- `def release_tag(self) -> bool`: True only when `ref_type == \"tag\"` and `TAG` matches `ref_name`.\n- `def version(self) -> str`: returns `project_version.strip()`. It raises `ValueError(\"The project version is blank.\")` when that is empty. It raises `ValueError(f\"The tag {ref_name} does not match the project version {project_version}.\")` when `release_tag()` holds and the tag's `x.y.z` differs from the stripped project version.\n- `def publish(self) -> bool`: True only when `release_tag()`, `not dry_run` and `event in EVENTS`.\n- `def reason(self) -> str`. Exactly one of these, with `version()`:\n  - publish: `f\"The tag {ref_name} is a release tag: version {version} is built, verified and published.\"`\n  - release tag with dry_run: `f\"This run is a dry run: version {version} is built and verified, and nothing is published.\"`\n  - any other ref: `f\"The ref {ref_name} is not a release tag: version {version} is built and verified, and nothing is published.\"`\n- `@staticmethod def project_version(pyproject: Path) -> str`: returns `[project].version` of the TOML file. It raises `FileNotFoundError(f\"The file {pyproject} does not exist.\")` when the file is missing. It raises `ValueError(f\"The file {pyproject} holds no project version.\")` when the file is not TOML or has no string `[project].version`.\n- `@staticmethod def main() -> int`:\n  - It reads `GITHUB_EVENT_NAME`, `GITHUB_REF_TYPE`, `GITHUB_REF_NAME`, `HSCAFFOLD_DRY_RUN` and `HSCAFFOLD_PYPROJECT` (default `pyproject.toml`).\n  - The dry run is False when `HSCAFFOLD_DRY_RUN.strip().lower()` is `\"\"` or `\"false\"`, and True for any other value.\n  - An empty `GITHUB_EVENT_NAME` writes `\"GITHUB_EVENT_NAME is not set.\\n\"` to stdout and returns 2. An empty `GITHUB_REF_NAME` writes `\"GITHUB_REF_NAME is not set.\\n\"` and returns 2.\n  - A `FileNotFoundError` or `ValueError` from `project_version()` or `version()` writes `str(error) + \"\\n\"` to stdout and returns 1. Nothing is written to `GITHUB_OUTPUT` in that case.\n  - On success it writes `reason() + \"\\n\"` to stdout. It appends `version=<v>\\n`, `tag=v<v>\\n` and `publish=true\\n` (or `publish=false\\n`) to the file of `GITHUB_OUTPUT` when that variable is set, and `reason() + \"\\n\"` to `GITHUB_STEP_SUMMARY` when set. It returns 0.\n  - Logs go to stderr at WARNING (`logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`).",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the release assets script (packaging/release/assets.py)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/release/test_assets.py"
    ],
    "brief": "Write the tests of `packaging/release/assets.py`. The script does two jobs:\n- It checks that a release folder holds every file of one version and nothing of another, as REQ-T10-07 criterion 1 and its Measure ask (\"the same version in each\").\n- It lists the files still missing from a GitHub release, so that a second run completes a half-published release and publishes nothing twice (criterion 6, REQ-T01-03).\n\nSpecifications:\n- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- REQ-T10-06 (SHA256SUMS is part of the release): docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- D17: docs/specs/06-decisions/distribution/d17-install-channels.md\n\nWrite one class, `TestReleaseAssets`, in `tests/packaging/release/test_assets.py`. Load the script by path with `importlib.util` and run it as a child process with `sys.executable`, as `tests/packaging/pypi/index/test_index.py` does. Write empty files with the right names in `tmp_path`.\n\nCover these behaviours:\n- `expected()` gives the six names in order for `1.2.3` and for `0.1.0.dev0`.\n- A blank version raises `ValueError`.\n- `missing()` keeps the expected order and is empty for a complete list.\n- `unexpected()` lists, sorted, an archive or wheel of another version (`hscaffold-1.2.2-linux-x86_64.tar.gz`) and an unknown platform (`hscaffold-1.2.3-linux-arm64.tar.gz`). It ignores unrelated names (`notes.txt`).\n- `names()` lists regular files only, sorted, and raises `FileNotFoundError` for a missing folder.\n- In check mode, a complete folder exits 0 and appends the success sentence to the step summary.\n- In check mode, a folder missing the Windows zip exits 1 and prints `Missing: hscaffold-1.2.3-windows-x86_64.zip`.\n- In check mode, a folder with a file of another version exits 1 and prints `Not of version 1.2.3: ...`.\n- In check mode, a missing folder exits 1.\n- In attached mode, with half the files already attached, it prints exactly the other half, one per line in expected order, and exits 0.\n- In attached mode, with everything attached, it prints nothing and exits 0.\n- In attached mode, a name missing from both the release and the folder exits 1 with `Missing: <name>`.\n- In attached mode, a missing attached-list file exits 1.\n- An unset `HSCAFFOLD_RELEASE_VERSION` exits 2.\n\nTests need no docstrings. Use no `unittest.mock`.\n\nInterface (the tests and the code meet on it): Module `packaging/release/assets.py` is run by path (`uv run --no-project python packaging/release/assets.py`). It uses the standard library only and is never imported as a package. At module level it has only the imports, the class and `if __name__ == \"__main__\": sys.exit(ReleaseAssets.main())`.\n\nclass ReleaseAssets (no base class):\n- `PROGRAM: ClassVar[str] = \"hscaffold\"`\n- `DISTRIBUTION: ClassVar[str] = \"harness_scaffold\"`\n- `ARCHIVES: ClassVar[Tuple[str, ...]] = (\"linux-x86_64.tar.gz\", \"macos-arm64.tar.gz\", \"windows-x86_64.zip\")`\n- `SUMS: ClassVar[str] = \"SHA256SUMS\"`\n- `PREFIXES: ClassVar[Tuple[str, ...]] = (\"hscaffold-\", \"harness_scaffold-\", \"harness-scaffold-\")`\n- `FOLDER: ClassVar[str] = \"release\"`\n- `def __init__(self, version: str, logger: Optional[Logger] = None) -> None`. Stores `self.version = version.strip()` and the logger as AGENT.md says.\n- `def expected(self) -> List[str]`: returns exactly, in this order, `[f\"hscaffold-{v}-linux-x86_64.tar.gz\", f\"hscaffold-{v}-macos-arm64.tar.gz\", f\"hscaffold-{v}-windows-x86_64.zip\", f\"harness_scaffold-{v}-py3-none-any.whl\", f\"harness_scaffold-{v}.tar.gz\", \"SHA256SUMS\"]`. It raises `ValueError(\"The release version is blank.\")` when the version is empty.\n- `def missing(self, present: List[str]) -> List[str]`: the expected names not in `present`, in expected order.\n- `def unexpected(self, present: List[str]) -> List[str]`: the names of `present`, sorted, that start with one of `PREFIXES` and are not expected.\n- `def names(self, folder: Path) -> List[str]`: the sorted names of the regular files at the top of `folder`. It raises `FileNotFoundError(f\"The release folder {folder} does not exist.\")` when the folder is missing.\n- `@staticmethod def main() -> int`:\n  - It reads `HSCAFFOLD_RELEASE_VERSION`, `HSCAFFOLD_RELEASE_FOLDER` (default `FOLDER`) and `HSCAFFOLD_ATTACHED` (optional).\n  - An empty version writes `\"HSCAFFOLD_RELEASE_VERSION is not set.\\n\"` and returns 2.\n  - A missing folder writes `str(error) + \"\\n\"` and returns 1.\n  - Check mode (`HSCAFFOLD_ATTACHED` empty):\n    - It writes `f\"Missing: {name}\\n\"` for each name of `missing(names)` and `f\"Not of version {v}: {name}\\n\"` for each name of `unexpected(names)`, then returns 1 when any was written.\n    - Otherwise it writes `f\"The release folder holds the {len(expected)} files of version {v}.\\n\"` to stdout, appends the same sentence to `GITHUB_STEP_SUMMARY` when that is set, and returns 0.\n  - Attached mode (`HSCAFFOLD_ATTACHED` names a file holding one asset name per line, already attached to the GitHub release; blank lines are ignored):\n    - A missing file writes `f\"The list of attached assets {path} does not exist.\\n\"` and returns 1.\n    - Each name of `missing(attached)` that is also absent from the folder writes `f\"Missing: {name}\\n\"` and makes it return 1.\n    - Otherwise it writes each name of `missing(attached)` on its own line (`name + \"\\n\"`, in expected order, nothing else on stdout) and returns 0.\n  - Logs go to stderr at WARNING.",
    "done_when": "`uv run pytest tests/packaging/release/test_assets.py -n 2` collects every test and fails only because `packaging/release/assets.py` does not exist yet. `uv run ruff check tests/packaging/release/test_assets.py` passes.",
    "interface": "Module `packaging/release/assets.py` is run by path (`uv run --no-project python packaging/release/assets.py`). It uses the standard library only and is never imported as a package. At module level it has only the imports, the class and `if __name__ == \"__main__\": sys.exit(ReleaseAssets.main())`.\n\nclass ReleaseAssets (no base class):\n- `PROGRAM: ClassVar[str] = \"hscaffold\"`\n- `DISTRIBUTION: ClassVar[str] = \"harness_scaffold\"`\n- `ARCHIVES: ClassVar[Tuple[str, ...]] = (\"linux-x86_64.tar.gz\", \"macos-arm64.tar.gz\", \"windows-x86_64.zip\")`\n- `SUMS: ClassVar[str] = \"SHA256SUMS\"`\n- `PREFIXES: ClassVar[Tuple[str, ...]] = (\"hscaffold-\", \"harness_scaffold-\", \"harness-scaffold-\")`\n- `FOLDER: ClassVar[str] = \"release\"`\n- `def __init__(self, version: str, logger: Optional[Logger] = None) -> None`. Stores `self.version = version.strip()` and the logger as AGENT.md says.\n- `def expected(self) -> List[str]`: returns exactly, in this order, `[f\"hscaffold-{v}-linux-x86_64.tar.gz\", f\"hscaffold-{v}-macos-arm64.tar.gz\", f\"hscaffold-{v}-windows-x86_64.zip\", f\"harness_scaffold-{v}-py3-none-any.whl\", f\"harness_scaffold-{v}.tar.gz\", \"SHA256SUMS\"]`. It raises `ValueError(\"The release version is blank.\")` when the version is empty.\n- `def missing(self, present: List[str]) -> List[str]`: the expected names not in `present`, in expected order.\n- `def unexpected(self, present: List[str]) -> List[str]`: the names of `present`, sorted, that start with one of `PREFIXES` and are not expected.\n- `def names(self, folder: Path) -> List[str]`: the sorted names of the regular files at the top of `folder`. It raises `FileNotFoundError(f\"The release folder {folder} does not exist.\")` when the folder is missing.\n- `@staticmethod def main() -> int`:\n  - It reads `HSCAFFOLD_RELEASE_VERSION`, `HSCAFFOLD_RELEASE_FOLDER` (default `FOLDER`) and `HSCAFFOLD_ATTACHED` (optional).\n  - An empty version writes `\"HSCAFFOLD_RELEASE_VERSION is not set.\\n\"` and returns 2.\n  - A missing folder writes `str(error) + \"\\n\"` and returns 1.\n  - Check mode (`HSCAFFOLD_ATTACHED` empty):\n    - It writes `f\"Missing: {name}\\n\"` for each name of `missing(names)` and `f\"Not of version {v}: {name}\\n\"` for each name of `unexpected(names)`, then returns 1 when any was written.\n    - Otherwise it writes `f\"The release folder holds the {len(expected)} files of version {v}.\\n\"` to stdout, appends the same sentence to `GITHUB_STEP_SUMMARY` when that is set, and returns 0.\n  - Attached mode (`HSCAFFOLD_ATTACHED` names a file holding one asset name per line, already attached to the GitHub release; blank lines are ignored):\n    - A missing file writes `f\"The list of attached assets {path} does not exist.\\n\"` and returns 1.\n    - Each name of `missing(attached)` that is also absent from the folder writes `f\"Missing: {name}\\n\"` and makes it return 1.\n    - Otherwise it writes each name of `missing(attached)` on its own line (`name + \"\\n\"`, in expected order, nothing else on stdout) and returns 0.\n  - Logs go to stderr at WARNING.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the release summary script (packaging/release/summary.py)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/release/test_summary.py"
    ],
    "brief": "Write the tests of `packaging/release/summary.py`. The script writes the end summary of the release pipeline:\n- each channel with the URL or the command that installs it, and its state (REQ-T10-07 criterion 8);\n- each failed job, which names its system, and its failed step (criterion 3).\n\nSpecifications:\n- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- D17, the channels: docs/specs/06-decisions/distribution/d17-install-channels.md\n- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md\n- REQ-T08-03 (the summary prints no credential): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n\nWrite one class, `TestReleaseSummary`, in `tests/packaging/release/test_summary.py`. Load the script by path with `importlib.util` and run it as a child process with `sys.executable`, as `tests/packaging/pypi/index/test_index.py` does.\n\nCover these behaviours:\n- `install()` gives the pinned string for each of the seven channels, with `server_url=\"https://github.com\"`, `repository=\"gpbcom/harness-scaffold\"` and version `1.2.3`.\n- A trailing slash of `server_url` is dropped.\n- The Homebrew command strips `homebrew-` from the repository name (`acme/homebrew-tools` gives `brew install acme/tools/hscaffold`).\n- The Homebrew, winget and Scoop channels say `not configured` without a destination.\n- An unknown channel raises `ValueError`.\n- `states()`:\n  - a dry run gives `dry-run` for every channel;\n  - a success takes the job's `state` output (`published`, `already-published`, `not-configured`), or `published` when there is none;\n  - `failure` and `cancelled` give `failed`;\n  - `skipped` or an absent job gives `not-run`;\n  - the two install-script channels follow `publish-release`.\n- `failures()` gives `\"<job> failed at the step <step>.\"`, `\"<job> failed.\"` and `\"<job> was cancelled.\"`, keeps the job order and ignores successes and skips.\n- `text()`:\n  - holds the heading, the publish or dry-run sentence, the table header and one row per channel in `CHANNELS` order;\n  - escapes `|` in the install cell as `\\|`;\n  - adds `### Failures` only when there are failures.\n- `main()`:\n  - with `HSCAFFOLD_NEEDS` as GitHub's `toJSON(needs)` would give it and `HSCAFFOLD_RUN_JOBS` pointing at a JSON-lines file, it writes the text to stdout and appends it to `GITHUB_STEP_SUMMARY`, then exits 0;\n  - a failed job line such as `{\"name\": \"binaries / Binary · windows-latest\", \"conclusion\": \"failure\", \"steps\": [{\"name\": \"Freeze\", \"conclusion\": \"failure\"}]}` appears in the failures as `binaries / Binary · windows-latest failed at the step Freeze.`;\n  - an empty version is shown as `unknown`;\n  - a missing jobs file means no failures;\n  - invalid JSON in either input exits 1;\n  - a secret-looking value set in a `HSCAFFOLD_*_TOKEN` environment variable never appears in the output.\n\nTests need no docstrings. Use no `unittest.mock`.\n\nInterface (the tests and the code meet on it): Module `packaging/release/summary.py` is run by path (`uv run --no-project python packaging/release/summary.py`). It uses the standard library only (`json`, `os`, `sys`, `logging`, `pathlib`) and is never imported as a package. At module level it has only the imports, the class and `if __name__ == \"__main__\": sys.exit(ReleaseSummary.main())`.\n\nclass ReleaseSummary (no base class):\n- `CHANNELS: ClassVar[Tuple[str, ...]] = (\"github-release\", \"pypi\", \"homebrew\", \"winget\", \"scoop\", \"install-shell\", \"install-powershell\")`\n- `LABELS: ClassVar[Dict[str, str]] = {\"github-release\": \"GitHub release\", \"pypi\": \"PyPI\", \"homebrew\": \"Homebrew tap\", \"winget\": \"winget\", \"scoop\": \"Scoop\", \"install-shell\": \"install.sh\", \"install-powershell\": \"install.ps1\"}`\n- `JOBS: ClassVar[Dict[str, str]] = {\"github-release\": \"publish-release\", \"pypi\": \"publish-pypi\", \"homebrew\": \"publish-tap\", \"winget\": \"publish-winget\", \"scoop\": \"publish-scoop\", \"install-shell\": \"publish-release\", \"install-powershell\": \"publish-release\"}`\n- `IDENTIFIER: ClassVar[str] = \"Gpbcom.HarnessScaffold\"`\n- `NOT_CONFIGURED: ClassVar[str] = \"not configured\"`\n- `def __init__(self, version: str, publish: bool, server_url: str, repository: str, destinations: Dict[str, str], logger: Optional[Logger] = None) -> None`.\n  - `server_url` is stored without its trailing `/`.\n  - `destinations` maps `homebrew`, `winget` and `scoop` to an `owner/name` repository. A key that is absent or empty means not configured.\n- `def install(self, channel: str) -> str`, with `v` the version, `s` the server URL and `r` the repository:\n  - `github-release`: `f\"{s}/{r}/releases/tag/v{v}\"`\n  - `pypi`: `f\"uv tool install harness-scaffold=={v}\"`\n  - `homebrew`: with destination `o/n`, `f\"brew install {o}/{n without a leading 'homebrew-'}/hscaffold\"`, else `\"not configured\"`.\n  - `winget`: with a destination, `f\"winget install --id Gpbcom.HarnessScaffold --version {v}\"`, else `\"not configured\"`.\n  - `scoop`: with destination `d`, `f\"scoop bucket add hscaffold {s}/{d}; scoop install hscaffold/hscaffold\"`, else `\"not configured\"`.\n  - `install-shell`: `f\"curl -fsSL {s}/{r}/raw/v{v}/packaging/install/install.sh | HSCAFFOLD_VERSION={v} sh\"`\n  - `install-powershell`: `f\"$env:HSCAFFOLD_VERSION = '{v}'; irm {s}/{r}/raw/v{v}/packaging/install/install.ps1 | iex\"`\n  - Any other channel raises `ValueError(f\"Unknown channel: {channel!r}.\")`.\n- `def states(self, results: Dict[str, str], outputs: Dict[str, str]) -> Dict[str, str]`:\n  - It maps each channel of `CHANNELS` (in order) through its job `JOBS[channel]`, with `results` as job id to result and `outputs` as job id to its `state` output.\n  - The state is `\"dry-run\"` when not publishing.\n  - Otherwise, a result of `\"success\"` gives `outputs.get(job)` or `\"published\"`; `\"failure\"` or `\"cancelled\"` gives `\"failed\"`; anything else, or an absent job, gives `\"not-run\"`.\n- `def failures(self, jobs: List[Tuple[str, str, List[Tuple[str, str]]]]) -> List[str]`:\n  - Each item is (job name, conclusion, [(step name, step conclusion)]), and the input order is kept.\n  - A conclusion of `\"failure\"` gives `f\"{job} failed at the step {step}.\"` for the first step whose conclusion is `\"failure\"`, or `f\"{job} failed.\"` when no step failed.\n  - `\"cancelled\"` gives `f\"{job} was cancelled.\"`, and any other conclusion is skipped.\n- `def text(self, states: Dict[str, str], failures: List[str]) -> str`. Lines joined with `\\n`, ending with one `\\n`:\n  - `f\"## Release v{version}\"`, then `\"\"`;\n  - `\"This run published the release.\"` when publishing, else `\"Dry run: this run built and verified every channel, and published nothing.\"`, then `\"\"`;\n  - `\"| Channel | Install | State |\"`, then `\"| --- | --- | --- |\"`;\n  - one row per channel in `CHANNELS` order: `f\"| {LABELS[c]} | {install(c) with every '|' replaced by '\\\\|'} | {states.get(c, 'not-run')} |\"`;\n  - when `failures` is not empty: `\"\"`, `\"### Failures\"`, `\"\"`, then `f\"- {sentence}\"` for each failure.\n- `@staticmethod def main() -> int`. It reads:\n  - `HSCAFFOLD_RELEASE_VERSION` (empty gives `\"unknown\"`);\n  - `HSCAFFOLD_PUBLISH` (True only when `.strip().lower() == \"true\"`);\n  - `GITHUB_SERVER_URL` (default `https://github.com`) and `GITHUB_REPOSITORY` (default empty);\n  - `HSCAFFOLD_TAP_REPOSITORY`, `HSCAFFOLD_WINGET_REPOSITORY` and `HSCAFFOLD_SCOOP_REPOSITORY`, the destinations of `homebrew`, `winget` and `scoop`;\n  - `HSCAFFOLD_NEEDS`, a JSON object of job id to `{\"result\": str, \"outputs\": {\"state\": str, ...}}`. Empty means `{}`. The script takes `results` and `outputs[\"state\"]` from it;\n  - `HSCAFFOLD_RUN_JOBS`, the path of a JSON-lines file with one job object per line: `{\"name\": str, \"conclusion\": str or null, \"steps\": [{\"name\": str, \"conclusion\": str or null}]}`. A null is read as `\"\"`. An empty variable or a missing file means no jobs.\n  - Invalid JSON in either input writes `\"The jobs of the run cannot be read.\\n\"` and returns 1.\n  - Otherwise it writes `text()` to stdout, appends it to `GITHUB_STEP_SUMMARY` when that is set, and returns 0.\n  - It never reads or prints any `*_TOKEN` variable. Logs go to stderr at WARNING.",
    "done_when": "`uv run pytest tests/packaging/release/test_summary.py -n 2` collects every test and fails only because `packaging/release/summary.py` does not exist yet. `uv run ruff check tests/packaging/release/test_summary.py` passes.",
    "interface": "Module `packaging/release/summary.py` is run by path (`uv run --no-project python packaging/release/summary.py`). It uses the standard library only (`json`, `os`, `sys`, `logging`, `pathlib`) and is never imported as a package. At module level it has only the imports, the class and `if __name__ == \"__main__\": sys.exit(ReleaseSummary.main())`.\n\nclass ReleaseSummary (no base class):\n- `CHANNELS: ClassVar[Tuple[str, ...]] = (\"github-release\", \"pypi\", \"homebrew\", \"winget\", \"scoop\", \"install-shell\", \"install-powershell\")`\n- `LABELS: ClassVar[Dict[str, str]] = {\"github-release\": \"GitHub release\", \"pypi\": \"PyPI\", \"homebrew\": \"Homebrew tap\", \"winget\": \"winget\", \"scoop\": \"Scoop\", \"install-shell\": \"install.sh\", \"install-powershell\": \"install.ps1\"}`\n- `JOBS: ClassVar[Dict[str, str]] = {\"github-release\": \"publish-release\", \"pypi\": \"publish-pypi\", \"homebrew\": \"publish-tap\", \"winget\": \"publish-winget\", \"scoop\": \"publish-scoop\", \"install-shell\": \"publish-release\", \"install-powershell\": \"publish-release\"}`\n- `IDENTIFIER: ClassVar[str] = \"Gpbcom.HarnessScaffold\"`\n- `NOT_CONFIGURED: ClassVar[str] = \"not configured\"`\n- `def __init__(self, version: str, publish: bool, server_url: str, repository: str, destinations: Dict[str, str], logger: Optional[Logger] = None) -> None`.\n  - `server_url` is stored without its trailing `/`.\n  - `destinations` maps `homebrew`, `winget` and `scoop` to an `owner/name` repository. A key that is absent or empty means not configured.\n- `def install(self, channel: str) -> str`, with `v` the version, `s` the server URL and `r` the repository:\n  - `github-release`: `f\"{s}/{r}/releases/tag/v{v}\"`\n  - `pypi`: `f\"uv tool install harness-scaffold=={v}\"`\n  - `homebrew`: with destination `o/n`, `f\"brew install {o}/{n without a leading 'homebrew-'}/hscaffold\"`, else `\"not configured\"`.\n  - `winget`: with a destination, `f\"winget install --id Gpbcom.HarnessScaffold --version {v}\"`, else `\"not configured\"`.\n  - `scoop`: with destination `d`, `f\"scoop bucket add hscaffold {s}/{d}; scoop install hscaffold/hscaffold\"`, else `\"not configured\"`.\n  - `install-shell`: `f\"curl -fsSL {s}/{r}/raw/v{v}/packaging/install/install.sh | HSCAFFOLD_VERSION={v} sh\"`\n  - `install-powershell`: `f\"$env:HSCAFFOLD_VERSION = '{v}'; irm {s}/{r}/raw/v{v}/packaging/install/install.ps1 | iex\"`\n  - Any other channel raises `ValueError(f\"Unknown channel: {channel!r}.\")`.\n- `def states(self, results: Dict[str, str], outputs: Dict[str, str]) -> Dict[str, str]`:\n  - It maps each channel of `CHANNELS` (in order) through its job `JOBS[channel]`, with `results` as job id to result and `outputs` as job id to its `state` output.\n  - The state is `\"dry-run\"` when not publishing.\n  - Otherwise, a result of `\"success\"` gives `outputs.get(job)` or `\"published\"`; `\"failure\"` or `\"cancelled\"` gives `\"failed\"`; anything else, or an absent job, gives `\"not-run\"`.\n- `def failures(self, jobs: List[Tuple[str, str, List[Tuple[str, str]]]]) -> List[str]`:\n  - Each item is (job name, conclusion, [(step name, step conclusion)]), and the input order is kept.\n  - A conclusion of `\"failure\"` gives `f\"{job} failed at the step {step}.\"` for the first step whose conclusion is `\"failure\"`, or `f\"{job} failed.\"` when no step failed.\n  - `\"cancelled\"` gives `f\"{job} was cancelled.\"`, and any other conclusion is skipped.\n- `def text(self, states: Dict[str, str], failures: List[str]) -> str`. Lines joined with `\\n`, ending with one `\\n`:\n  - `f\"## Release v{version}\"`, then `\"\"`;\n  - `\"This run published the release.\"` when publishing, else `\"Dry run: this run built and verified every channel, and published nothing.\"`, then `\"\"`;\n  - `\"| Channel | Install | State |\"`, then `\"| --- | --- | --- |\"`;\n  - one row per channel in `CHANNELS` order: `f\"| {LABELS[c]} | {install(c) with every '|' replaced by '\\\\|'} | {states.get(c, 'not-run')} |\"`;\n  - when `failures` is not empty: `\"\"`, `\"### Failures\"`, `\"\"`, then `f\"- {sentence}\"` for each failure.\n- `@staticmethod def main() -> int`. It reads:\n  - `HSCAFFOLD_RELEASE_VERSION` (empty gives `\"unknown\"`);\n  - `HSCAFFOLD_PUBLISH` (True only when `.strip().lower() == \"true\"`);\n  - `GITHUB_SERVER_URL` (default `https://github.com`) and `GITHUB_REPOSITORY` (default empty);\n  - `HSCAFFOLD_TAP_REPOSITORY`, `HSCAFFOLD_WINGET_REPOSITORY` and `HSCAFFOLD_SCOOP_REPOSITORY`, the destinations of `homebrew`, `winget` and `scoop`;\n  - `HSCAFFOLD_NEEDS`, a JSON object of job id to `{\"result\": str, \"outputs\": {\"state\": str, ...}}`. Empty means `{}`. The script takes `results` and `outputs[\"state\"]` from it;\n  - `HSCAFFOLD_RUN_JOBS`, the path of a JSON-lines file with one job object per line: `{\"name\": str, \"conclusion\": str or null, \"steps\": [{\"name\": str, \"conclusion\": str or null}]}`. A null is read as `\"\"`. An empty variable or a missing file means no jobs.\n  - Invalid JSON in either input writes `\"The jobs of the run cannot be read.\\n\"` and returns 1.\n  - Otherwise it writes `text()` to stdout, appends it to `GITHUB_STEP_SUMMARY` when that is set, and returns 0.\n  - It never reads or prints any `*_TOKEN` variable. Logs go to stderr at WARNING.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the idempotent channel push script (packaging/release/push.sh)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/release/test_push.py"
    ],
    "brief": "Write the tests of `packaging/release/push.sh`, the one bash script that publishes the Homebrew formula, the winget manifests and the Scoop manifest. It copies a folder of files into a destination Git repository and pushes, and it does so only when something changed. Running it again on the same tag therefore publishes nothing twice (REQ-T10-07 criterion 6, REQ-T01-03). The credential comes from the environment and is never printed (REQ-T08-03). When no destination is configured it publishes nothing and says so: TICKET.md says no address is invented.\n\nSpecifications:\n- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D17: docs/specs/06-decisions/distribution/d17-install-channels.md\n\nWrite one class, `TestChannelPush`, in `tests/packaging/release/test_push.py`.\n- Use real Git, no mocks. In `tmp_path`, create a bare repository `server/acme/tap.git` with one initial commit on its default branch, pushed from a scratch clone.\n- Run `bash packaging/release/push.sh` as a child process with `GITHUB_SERVER_URL=file://<tmp>/server`, `REPOSITORY=acme/tap`, `TOKEN=sekret-token-123`, `SOURCE=<tmp>/source`, `TARGET=Formula`, `VERSION=1.2.3`, `GITHUB_OUTPUT=<tmp>/output.txt` and `TMPDIR=<tmp>/scratch`.\n- Skip the class on Windows, or when `git` or `bash` is missing.\n\nCover these behaviours:\n- An empty `REPOSITORY`, or an empty `TOKEN`, exits 0, prints the not-configured sentence, writes `state=not-configured` and touches no repository.\n- The first run exits 0 and writes `state=published`. A fresh clone of the bare repository then holds `Formula/hscaffold.rb` with the source's bytes, in a commit whose message is `hscaffold 1.2.3`.\n- A second run with the same files exits 0, writes `state=already-published` and adds no commit.\n- A changed source file publishes a new commit.\n- A nested `TARGET` (`manifests/g/Gpbcom/HarnessScaffold/1.2.3`) is created.\n- A missing `SOURCE` exits 2.\n- A repository that does not exist exits 1 with the clone sentence.\n- The token never appears in stdout or stderr.\n- `TMPDIR` is left empty after every run, even a failed one (TKT-27).\n\nInterface (the tests and the code meet on it): Script `packaging/release/push.sh`, run as `bash packaging/release/push.sh`. It starts with `#!/usr/bin/env bash` and `set -euo pipefail`, and never `set -x`.\n\nInputs, all from the environment:\n- `REPOSITORY` (`owner/name`, may be empty)\n- `TOKEN` (may be empty, never printed)\n- `SOURCE` (folder whose files are copied)\n- `TARGET` (path inside the destination repository, created with its parents)\n- `VERSION`\n- `GITHUB_SERVER_URL` (default `https://github.com`)\n- `GITHUB_OUTPUT` (optional file the `state=` line is appended to)\n\nBehaviour:\n1. When `REPOSITORY` or `TOKEN` is empty: print `No destination is configured: nothing is published.`, append `state=not-configured`, exit 0.\n2. When `SOURCE` is not a folder: print `The folder $SOURCE does not exist.` and exit 2.\n3. Make a work folder with `mktemp -d`, removed by `trap ... EXIT` whatever happens.\n4. Clone `$GITHUB_SERVER_URL/$REPOSITORY.git` with depth 1. Authenticate with `git -c http.extraheader=\"AUTHORIZATION: basic <base64 of x-access-token:$TOKEN>\"`, so the token is in no URL and no printed line. On failure, print `The repository $REPOSITORY could not be cloned.` and exit 1.\n5. Copy the files of `SOURCE` (recursively) into `<clone>/$TARGET`.\n6. When `git status --porcelain` is empty: print `Version $VERSION is already published to $REPOSITORY.`, append `state=already-published`, exit 0.\n7. Otherwise commit everything as `github-actions[bot]` <`41898282+github-actions[bot]@users.noreply.github.com`> with message `hscaffold $VERSION`, then push `HEAD` to the cloned branch with the same header. On failure, print `The repository $REPOSITORY could not be pushed.` and exit 1. On success, print `Published version $VERSION to $REPOSITORY.`, append `state=published`, exit 0.",
    "done_when": "`uv run pytest tests/packaging/release/test_push.py -n 2` collects every test and fails only because `packaging/release/push.sh` does not exist yet. `uv run ruff check tests/packaging/release/test_push.py` passes.",
    "interface": "Script `packaging/release/push.sh`, run as `bash packaging/release/push.sh`. It starts with `#!/usr/bin/env bash` and `set -euo pipefail`, and never `set -x`.\n\nInputs, all from the environment:\n- `REPOSITORY` (`owner/name`, may be empty)\n- `TOKEN` (may be empty, never printed)\n- `SOURCE` (folder whose files are copied)\n- `TARGET` (path inside the destination repository, created with its parents)\n- `VERSION`\n- `GITHUB_SERVER_URL` (default `https://github.com`)\n- `GITHUB_OUTPUT` (optional file the `state=` line is appended to)\n\nBehaviour:\n1. When `REPOSITORY` or `TOKEN` is empty: print `No destination is configured: nothing is published.`, append `state=not-configured`, exit 0.\n2. When `SOURCE` is not a folder: print `The folder $SOURCE does not exist.` and exit 2.\n3. Make a work folder with `mktemp -d`, removed by `trap ... EXIT` whatever happens.\n4. Clone `$GITHUB_SERVER_URL/$REPOSITORY.git` with depth 1. Authenticate with `git -c http.extraheader=\"AUTHORIZATION: basic <base64 of x-access-token:$TOKEN>\"`, so the token is in no URL and no printed line. On failure, print `The repository $REPOSITORY could not be cloned.` and exit 1.\n5. Copy the files of `SOURCE` (recursively) into `<clone>/$TARGET`.\n6. When `git status --porcelain` is empty: print `Version $VERSION is already published to $REPOSITORY.`, append `state=already-published`, exit 0.\n7. Otherwise commit everything as `github-actions[bot]` <`41898282+github-actions[bot]@users.noreply.github.com`> with message `hscaffold $VERSION`, then push `HEAD` to the cloned branch with the same header. On failure, print `The repository $REPOSITORY could not be pushed.` and exit 1. On success, print `Published version $VERSION to $REPOSITORY.`, append `state=published`, exit 0.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of release.yml: triggers, plan, builds and verification",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/release/workflow/test_trigger.py",
      "tests/packaging/release/workflow/test_build.py",
      "tests/packaging/release/workflow/test_verify.py"
    ],
    "brief": "Write the structural tests of the first half of `.github/workflows/release.yml`: its triggers and top-level keys, the `plan` job, the calls to the packaging workflows, the `checksums` call, the `verify` job and the `manifests` job. Read the YAML with `yaml.safe_load`, as `tests/packaging/checksum/test_workflow.py` does. It is the model of style, including `cast` and parametrize. Each file is self-contained, with its own fixtures, one `Test...` class and no conftest.\n\nSpecifications:\n- REQ-T10-07 criteria 1 to 4 and 7: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- REQ-T10-06: docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D17: docs/specs/06-decisions/distribution/d17-install-channels.md\n- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md\n- BR-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md\n- Q4, no platform signing: docs/specs/07-questions/q4-code-signing-of-the-binaries.md\n\nFiles and classes:\n- `test_trigger.py`, class `TestReleaseWorkflowTrigger`:\n  - name, triggers, the `dry-run` input, top-level permissions, concurrency and the exact job order;\n  - the file validates against the GitHub workflow schema `tests/extension/adapter/git/pipeline/schema/github.json` with `jsonschema`, read as the tests of `tests/extension/adapter/git/pipeline/` read it;\n  - no `secrets: inherit`, no `${{ secrets.` inside any `run`, no `set -x`, and none of `codesign`, `notarytool`, `signtool` or `Set-AuthenticodeSignature`;\n  - only the jobs `pypi`, `checksums` and `publish-pypi` hold `id-token: write`, and only `publish-release` holds `contents: write`;\n  - every job that is no `uses` call has `timeout-minutes`.\n- `test_build.py`, class `TestReleaseWorkflowBuild`: the `plan` job (keys, outputs, steps, env, run), the five `uses` calls with their `needs`, `with` and `permissions`, and the `manifests` job (needs, steps in order, env and run of each, upload).\n- `test_verify.py`, class `TestReleaseWorkflowVerify`: the `verify` job, with its name, needs, matrix, `fail-fast: false`, permissions, default bash shell, download path, the named steps in order and their `if`, env and the parts their `run` holds.\n\nAssert exact values where the interface pins them, and only the listed parts of free shell text. The interface is the contract with the implementer.\n\nInterface (the tests and the code meet on it): File `.github/workflows/release.yml` (YAML, no Python module). Exact values unless a run is said to \"hold\" parts.\n\nTop level:\n- `name: release`\n- `on`:\n  - `push: {tags: [\"v*\"]}`\n  - `workflow_dispatch: {inputs: {dry-run: {description: \"Build and verify every channel, and publish nothing.\", type: boolean, default: true, required: false}}}`\n- `permissions: {contents: read}`\n- `concurrency: {group: \"release-${{ github.ref }}\", cancel-in-progress: false}`\n- Jobs, in this order: `plan`, `binaries`, `pypi`, `homebrew`, `winget-scoop`, `checksums`, `verify`, `manifests`, `publish-pypi`, `publish-release`, `publish-tap`, `publish-winget`, `publish-scoop`, `summary`.\n\nShared steps:\n- CHECKOUT = `{uses: actions/checkout@v5}`\n- SETUP_UV = `{uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}`\n- V = `${{ needs.plan.outputs.version }}`, TAG = `${{ needs.plan.outputs.tag }}`\n- URL = `${{ github.server_url }}/${{ github.repository }}/releases/download/${{ needs.plan.outputs.tag }}`\n- PUBLISH_IF = `needs.plan.outputs.publish == 'true'`\n\n`plan`:\n- name `Plan`, runs-on `ubuntu-latest`, timeout-minutes 5;\n- outputs `{version: \"${{ steps.plan.outputs.version }}\", tag: \"${{ steps.plan.outputs.tag }}\", publish: \"${{ steps.plan.outputs.publish }}\"}`;\n- steps: CHECKOUT, SETUP_UV, then `{name: Plan, id: plan, env: {HSCAFFOLD_DRY_RUN: \"${{ inputs.dry-run }}\"}, run: \"uv run --no-project python packaging/release/plan.py\"}`.\n\nCalls (keys exactly as listed, no `secrets`):\n- `binaries`: `{needs: plan, uses: ./.github/workflows/package-binaries.yml}`\n- `pypi`: `{needs: plan, uses: ./.github/workflows/package-pypi.yml, with: {publish: false, version: V}, permissions: {contents: read, id-token: write}}`\n- `homebrew`: `{needs: plan, uses: ./.github/workflows/package-homebrew.yml}`\n- `winget-scoop`: `{needs: plan, uses: ./.github/workflows/package-winget-scoop.yml}`\n- `checksums`: `{needs: [binaries, pypi], uses: ./.github/workflows/package-checksums.yml, permissions: {contents: read, actions: read, id-token: write, attestations: write}}`\n\n`verify`:\n- name `Verify · ${{ matrix.os }}`, needs `[plan, checksums]`, runs-on `${{ matrix.os }}`, timeout-minutes 20;\n- permissions `{contents: read}`, strategy `{fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}`, defaults `{run: {shell: bash}}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: \"serve/download/v${{ needs.plan.outputs.version }}\"}}`.\n  2. `Assets`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: \"serve/download/v${{ needs.plan.outputs.version }}\"}`, run `uv run --no-project python packaging/release/assets.py`.\n  3. `Serve`: its run holds `http.server 8766`, `--bind 127.0.0.1`, `--directory serve` and `http://127.0.0.1:8766/`, and polls for up to 30 seconds.\n  4. `Install with install.sh`: if `runner.os != 'Windows'`, env `{HSCAFFOLD_DOWNLOAD_URL: \"http://127.0.0.1:8766\", HSCAFFOLD_VERSION: V, HSCAFFOLD_INSTALL_DIR: \"${{ runner.temp }}/hscaffold-bin\"}`, run holds `sh packaging/install/install.sh`.\n  5. `Install with install.ps1`: if `runner.os == 'Windows'`, shell `pwsh`, the same env, run holds `./packaging/install/install.ps1`.\n  6. `Version`: env `{VERSION: V, HSCAFFOLD_INSTALL_DIR: \"${{ runner.temp }}/hscaffold-bin\"}`. Its run holds `--version`, `hscaffold $VERSION` and `exit 1`, and runs the installed program (`hscaffold.exe` on Windows, at the path install.ps1 installs it).\n\n`manifests`:\n- name `Manifests`, needs `[plan, checksums]`, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}`.\n  2. `Formula`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_SUMS: release/SHA256SUMS, HSCAFFOLD_RELEASE_URL: URL, HSCAFFOLD_FORMULA_FOLDER: build/release-manifests/homebrew}`, run `uv run --no-project python packaging/homebrew/formula.py`.\n  3. `winget`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_WINGET_FOLDER: build/release-manifests/winget, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/winget/manifest.py`.\n  4. `Scoop`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_SCOOP_BUCKET: build/release-manifests/scoop, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/scoop/manifest.py`.\n  5. `Upload`: uses `actions/upload-artifact@v4` with `{name: release-manifests, path: build/release-manifests, if-no-files-found: error, retention-days: 7}`.\n\n`publish-pypi`:\n- name `Publish · PyPI`, needs `[plan, verify, manifests, homebrew, winget-scoop]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;\n- environment `pypi`, permissions `{contents: read, id-token: write}`, outputs `{state: \"${{ steps.state.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: pypi-dist, path: dist}}`.\n  2. `Exists` (id `exists`): env `{HSCAFFOLD_PACKAGE_INDEX: \"https://pypi.org\", HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/pypi/index.py`.\n  3. `Publish`: if `steps.exists.outputs.exists == 'false'`, uses `pypa/gh-action-pypi-publish@release/v1` with `{packages-dir: dist}`.\n  4. `State` (id `state`): env `{EXISTS: \"${{ steps.exists.outputs.exists }}\"}`, run holds `state=already-published`, `state=published` and `GITHUB_OUTPUT`.\n\n`publish-release`:\n- name `Publish · GitHub release`, needs `[plan, publish-pypi]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;\n- permissions `{contents: write}`, outputs `{state: \"${{ steps.release.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then download `release-checksums` to `release`.\n  2. `Release` (id `release`): env `{GH_TOKEN: \"${{ github.token }}\", TAG: TAG, HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: release, HSCAFFOLD_ATTACHED: attached.txt}`.\n  3. The run of `Release` holds `gh release view \"$TAG\"`, `gh release create \"$TAG\"`, `--verify-tag`, `docs/releases/$TAG/RELEASE_NOTES.md`, `--json assets`, `> attached.txt`, `packaging/release/assets.py`, `gh release upload \"$TAG\"`, `state=published`, `state=already-published` and `GITHUB_OUTPUT`.\n\n`publish-tap`, `publish-winget` and `publish-scoop`:\n- names `Publish · Homebrew tap`, `Publish · winget` and `Publish · Scoop`;\n- needs `[plan, publish-release]`, `[plan, publish-tap]` and `[plan, publish-winget]`;\n- each has if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}` and outputs `{state: \"${{ steps.push.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, then `{uses: actions/download-artifact@v4, with: {name: release-manifests, path: build/release-manifests}}`.\n  2. `Push` (id `push`): run `bash packaging/release/push.sh`, env `{REPOSITORY, TOKEN, VERSION: V, SOURCE, TARGET}`, where:\n     - tap: `REPOSITORY: \"${{ vars.HSCAFFOLD_TAP_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_TAP_TOKEN }}\"`, `SOURCE: build/release-manifests/homebrew`, `TARGET: Formula`;\n     - winget: `REPOSITORY: \"${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_WINGET_TOKEN }}\"`, `SOURCE: build/release-manifests/winget`, `TARGET: \"manifests/g/Gpbcom/HarnessScaffold/${{ needs.plan.outputs.version }}\"`;\n     - scoop: `REPOSITORY: \"${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_SCOOP_TOKEN }}\"`, `SOURCE: build/release-manifests/scoop`, `TARGET: bucket`.\n- These three TOKEN entries are the only `secrets.` references of the file.\n\n`summary`:\n- name `Summary`, needs all 13 other jobs in the job order above, if `always()`, runs-on `ubuntu-latest`, timeout-minutes 5, permissions `{contents: read, actions: read}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV.\n  2. `Jobs`: env `{GH_TOKEN: \"${{ github.token }}\"}`. Its run holds `gh api --paginate`, `actions/runs/$GITHUB_RUN_ID/attempts/$GITHUB_RUN_ATTEMPT/jobs` and `jobs.jsonl`, and writes one compact JSON object per job line with `name`, `conclusion` and `steps` (`name`, `conclusion`).\n  3. `Summary`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_PUBLISH: \"${{ needs.plan.outputs.publish }}\", HSCAFFOLD_TAP_REPOSITORY: \"${{ vars.HSCAFFOLD_TAP_REPOSITORY }}\", HSCAFFOLD_WINGET_REPOSITORY: \"${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}\", HSCAFFOLD_SCOOP_REPOSITORY: \"${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}\", HSCAFFOLD_NEEDS: \"${{ toJSON(needs) }}\", HSCAFFOLD_RUN_JOBS: jobs.jsonl}`, run `uv run --no-project python packaging/release/summary.py`.\n\nRules over the whole file:\n- no `secrets: inherit`;\n- no `${{ secrets.` inside any `run`;\n- no `set -x`;\n- no `codesign`, `notarytool`, `signtool` or `Set-AuthenticodeSignature`;\n- only `pypi`, `checksums` and `publish-pypi` hold `id-token: write`, and only `publish-release` holds `contents: write`;\n- every job without `uses` has `timeout-minutes`.",
    "done_when": "`uv run pytest tests/packaging/release/workflow/test_trigger.py tests/packaging/release/workflow/test_build.py tests/packaging/release/workflow/test_verify.py -n 2` collects every test and fails only because `.github/workflows/release.yml` does not exist yet. `uv run ruff check tests/packaging/release/workflow` passes.",
    "interface": "File `.github/workflows/release.yml` (YAML, no Python module). Exact values unless a run is said to \"hold\" parts.\n\nTop level:\n- `name: release`\n- `on`:\n  - `push: {tags: [\"v*\"]}`\n  - `workflow_dispatch: {inputs: {dry-run: {description: \"Build and verify every channel, and publish nothing.\", type: boolean, default: true, required: false}}}`\n- `permissions: {contents: read}`\n- `concurrency: {group: \"release-${{ github.ref }}\", cancel-in-progress: false}`\n- Jobs, in this order: `plan`, `binaries`, `pypi`, `homebrew`, `winget-scoop`, `checksums`, `verify`, `manifests`, `publish-pypi`, `publish-release`, `publish-tap`, `publish-winget`, `publish-scoop`, `summary`.\n\nShared steps:\n- CHECKOUT = `{uses: actions/checkout@v5}`\n- SETUP_UV = `{uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}`\n- V = `${{ needs.plan.outputs.version }}`, TAG = `${{ needs.plan.outputs.tag }}`\n- URL = `${{ github.server_url }}/${{ github.repository }}/releases/download/${{ needs.plan.outputs.tag }}`\n- PUBLISH_IF = `needs.plan.outputs.publish == 'true'`\n\n`plan`:\n- name `Plan`, runs-on `ubuntu-latest`, timeout-minutes 5;\n- outputs `{version: \"${{ steps.plan.outputs.version }}\", tag: \"${{ steps.plan.outputs.tag }}\", publish: \"${{ steps.plan.outputs.publish }}\"}`;\n- steps: CHECKOUT, SETUP_UV, then `{name: Plan, id: plan, env: {HSCAFFOLD_DRY_RUN: \"${{ inputs.dry-run }}\"}, run: \"uv run --no-project python packaging/release/plan.py\"}`.\n\nCalls (keys exactly as listed, no `secrets`):\n- `binaries`: `{needs: plan, uses: ./.github/workflows/package-binaries.yml}`\n- `pypi`: `{needs: plan, uses: ./.github/workflows/package-pypi.yml, with: {publish: false, version: V}, permissions: {contents: read, id-token: write}}`\n- `homebrew`: `{needs: plan, uses: ./.github/workflows/package-homebrew.yml}`\n- `winget-scoop`: `{needs: plan, uses: ./.github/workflows/package-winget-scoop.yml}`\n- `checksums`: `{needs: [binaries, pypi], uses: ./.github/workflows/package-checksums.yml, permissions: {contents: read, actions: read, id-token: write, attestations: write}}`\n\n`verify`:\n- name `Verify · ${{ matrix.os }}`, needs `[plan, checksums]`, runs-on `${{ matrix.os }}`, timeout-minutes 20;\n- permissions `{contents: read}`, strategy `{fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}`, defaults `{run: {shell: bash}}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: \"serve/download/v${{ needs.plan.outputs.version }}\"}}`.\n  2. `Assets`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: \"serve/download/v${{ needs.plan.outputs.version }}\"}`, run `uv run --no-project python packaging/release/assets.py`.\n  3. `Serve`: its run holds `http.server 8766`, `--bind 127.0.0.1`, `--directory serve` and `http://127.0.0.1:8766/`, and polls for up to 30 seconds.\n  4. `Install with install.sh`: if `runner.os != 'Windows'`, env `{HSCAFFOLD_DOWNLOAD_URL: \"http://127.0.0.1:8766\", HSCAFFOLD_VERSION: V, HSCAFFOLD_INSTALL_DIR: \"${{ runner.temp }}/hscaffold-bin\"}`, run holds `sh packaging/install/install.sh`.\n  5. `Install with install.ps1`: if `runner.os == 'Windows'`, shell `pwsh`, the same env, run holds `./packaging/install/install.ps1`.\n  6. `Version`: env `{VERSION: V, HSCAFFOLD_INSTALL_DIR: \"${{ runner.temp }}/hscaffold-bin\"}`. Its run holds `--version`, `hscaffold $VERSION` and `exit 1`, and runs the installed program (`hscaffold.exe` on Windows, at the path install.ps1 installs it).\n\n`manifests`:\n- name `Manifests`, needs `[plan, checksums]`, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}`.\n  2. `Formula`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_SUMS: release/SHA256SUMS, HSCAFFOLD_RELEASE_URL: URL, HSCAFFOLD_FORMULA_FOLDER: build/release-manifests/homebrew}`, run `uv run --no-project python packaging/homebrew/formula.py`.\n  3. `winget`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_WINGET_FOLDER: build/release-manifests/winget, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/winget/manifest.py`.\n  4. `Scoop`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_SCOOP_BUCKET: build/release-manifests/scoop, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/scoop/manifest.py`.\n  5. `Upload`: uses `actions/upload-artifact@v4` with `{name: release-manifests, path: build/release-manifests, if-no-files-found: error, retention-days: 7}`.\n\n`publish-pypi`:\n- name `Publish · PyPI`, needs `[plan, verify, manifests, homebrew, winget-scoop]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;\n- environment `pypi`, permissions `{contents: read, id-token: write}`, outputs `{state: \"${{ steps.state.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: pypi-dist, path: dist}}`.\n  2. `Exists` (id `exists`): env `{HSCAFFOLD_PACKAGE_INDEX: \"https://pypi.org\", HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/pypi/index.py`.\n  3. `Publish`: if `steps.exists.outputs.exists == 'false'`, uses `pypa/gh-action-pypi-publish@release/v1` with `{packages-dir: dist}`.\n  4. `State` (id `state`): env `{EXISTS: \"${{ steps.exists.outputs.exists }}\"}`, run holds `state=already-published`, `state=published` and `GITHUB_OUTPUT`.\n\n`publish-release`:\n- name `Publish · GitHub release`, needs `[plan, publish-pypi]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;\n- permissions `{contents: write}`, outputs `{state: \"${{ steps.release.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then download `release-checksums` to `release`.\n  2. `Release` (id `release`): env `{GH_TOKEN: \"${{ github.token }}\", TAG: TAG, HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: release, HSCAFFOLD_ATTACHED: attached.txt}`.\n  3. The run of `Release` holds `gh release view \"$TAG\"`, `gh release create \"$TAG\"`, `--verify-tag`, `docs/releases/$TAG/RELEASE_NOTES.md`, `--json assets`, `> attached.txt`, `packaging/release/assets.py`, `gh release upload \"$TAG\"`, `state=published`, `state=already-published` and `GITHUB_OUTPUT`.\n\n`publish-tap`, `publish-winget` and `publish-scoop`:\n- names `Publish · Homebrew tap`, `Publish · winget` and `Publish · Scoop`;\n- needs `[plan, publish-release]`, `[plan, publish-tap]` and `[plan, publish-winget]`;\n- each has if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}` and outputs `{state: \"${{ steps.push.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, then `{uses: actions/download-artifact@v4, with: {name: release-manifests, path: build/release-manifests}}`.\n  2. `Push` (id `push`): run `bash packaging/release/push.sh`, env `{REPOSITORY, TOKEN, VERSION: V, SOURCE, TARGET}`, where:\n     - tap: `REPOSITORY: \"${{ vars.HSCAFFOLD_TAP_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_TAP_TOKEN }}\"`, `SOURCE: build/release-manifests/homebrew`, `TARGET: Formula`;\n     - winget: `REPOSITORY: \"${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_WINGET_TOKEN }}\"`, `SOURCE: build/release-manifests/winget`, `TARGET: \"manifests/g/Gpbcom/HarnessScaffold/${{ needs.plan.outputs.version }}\"`;\n     - scoop: `REPOSITORY: \"${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_SCOOP_TOKEN }}\"`, `SOURCE: build/release-manifests/scoop`, `TARGET: bucket`.\n- These three TOKEN entries are the only `secrets.` references of the file.\n\n`summary`:\n- name `Summary`, needs all 13 other jobs in the job order above, if `always()`, runs-on `ubuntu-latest`, timeout-minutes 5, permissions `{contents: read, actions: read}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV.\n  2. `Jobs`: env `{GH_TOKEN: \"${{ github.token }}\"}`. Its run holds `gh api --paginate`, `actions/runs/$GITHUB_RUN_ID/attempts/$GITHUB_RUN_ATTEMPT/jobs` and `jobs.jsonl`, and writes one compact JSON object per job line with `name`, `conclusion` and `steps` (`name`, `conclusion`).\n  3. `Summary`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_PUBLISH: \"${{ needs.plan.outputs.publish }}\", HSCAFFOLD_TAP_REPOSITORY: \"${{ vars.HSCAFFOLD_TAP_REPOSITORY }}\", HSCAFFOLD_WINGET_REPOSITORY: \"${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}\", HSCAFFOLD_SCOOP_REPOSITORY: \"${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}\", HSCAFFOLD_NEEDS: \"${{ toJSON(needs) }}\", HSCAFFOLD_RUN_JOBS: jobs.jsonl}`, run `uv run --no-project python packaging/release/summary.py`.\n\nRules over the whole file:\n- no `secrets: inherit`;\n- no `${{ secrets.` inside any `run`;\n- no `set -x`;\n- no `codesign`, `notarytool`, `signtool` or `Set-AuthenticodeSignature`;\n- only `pypi`, `checksums` and `publish-pypi` hold `id-token: write`, and only `publish-release` holds `contents: write`;\n- every job without `uses` has `timeout-minutes`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of release.yml: publishing order, idempotency, credentials and summary",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/release/workflow/test_publish.py",
      "tests/packaging/release/workflow/test_summary.py"
    ],
    "brief": "Write the structural tests of the second half of `.github/workflows/release.yml`: the five publishing jobs and the `summary` job. Read the YAML with `yaml.safe_load`, as `tests/packaging/checksum/test_workflow.py` does. It is the model of style. Each file is self-contained, with its own fixtures, one `Test...` class and no conftest.\n\nSpecifications:\n- REQ-T10-07 criteria 3 to 8: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D17: docs/specs/06-decisions/distribution/d17-install-channels.md\n- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md\n- FL-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md\n\nFiles and classes:\n- `test_publish.py`, class `TestReleaseWorkflowPublish`:\n  - Every publish job runs only when `needs.plan.outputs.publish == 'true'`. That is criteria 3 and 4: a failure upstream, a test tag or a dry run publishes nothing.\n  - The `needs` chain fixes the order PyPI, GitHub release, tap, winget, Scoop (criterion 5). `publish-pypi` waits for `verify`, `manifests`, `homebrew` and `winget-scoop` (criterion 2).\n  - Each job's keys, steps in order, env and run parts match the interface.\n  - `Exists` comes before `Publish`, and `Publish` runs only when the version is missing. The GitHub release step is created or completed through `assets.py` in attached mode (criterion 6).\n  - Each `Push` step runs `push.sh` with its own `vars.` repository and `secrets.` token, the tokens only in `env` (criterion 7).\n  - Each publish job exposes a `state` output.\n- `test_summary.py`, class `TestReleaseWorkflowSummary`: the `summary` job runs `always()`, needs every other job, has only `contents` and `actions` read, and its `Jobs` and `Summary` steps hold their env and run parts (criteria 3 and 8).\n\nAssert exact values where the interface pins them, and only the listed parts of free shell text.\n\nInterface (the tests and the code meet on it): File `.github/workflows/release.yml` (YAML, no Python module). Exact values unless a run is said to \"hold\" parts.\n\nTop level:\n- `name: release`\n- `on`:\n  - `push: {tags: [\"v*\"]}`\n  - `workflow_dispatch: {inputs: {dry-run: {description: \"Build and verify every channel, and publish nothing.\", type: boolean, default: true, required: false}}}`\n- `permissions: {contents: read}`\n- `concurrency: {group: \"release-${{ github.ref }}\", cancel-in-progress: false}`\n- Jobs, in this order: `plan`, `binaries`, `pypi`, `homebrew`, `winget-scoop`, `checksums`, `verify`, `manifests`, `publish-pypi`, `publish-release`, `publish-tap`, `publish-winget`, `publish-scoop`, `summary`.\n\nShared steps:\n- CHECKOUT = `{uses: actions/checkout@v5}`\n- SETUP_UV = `{uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}`\n- V = `${{ needs.plan.outputs.version }}`, TAG = `${{ needs.plan.outputs.tag }}`\n- URL = `${{ github.server_url }}/${{ github.repository }}/releases/download/${{ needs.plan.outputs.tag }}`\n- PUBLISH_IF = `needs.plan.outputs.publish == 'true'`\n\n`plan`:\n- name `Plan`, runs-on `ubuntu-latest`, timeout-minutes 5;\n- outputs `{version: \"${{ steps.plan.outputs.version }}\", tag: \"${{ steps.plan.outputs.tag }}\", publish: \"${{ steps.plan.outputs.publish }}\"}`;\n- steps: CHECKOUT, SETUP_UV, then `{name: Plan, id: plan, env: {HSCAFFOLD_DRY_RUN: \"${{ inputs.dry-run }}\"}, run: \"uv run --no-project python packaging/release/plan.py\"}`.\n\nCalls (keys exactly as listed, no `secrets`):\n- `binaries`: `{needs: plan, uses: ./.github/workflows/package-binaries.yml}`\n- `pypi`: `{needs: plan, uses: ./.github/workflows/package-pypi.yml, with: {publish: false, version: V}, permissions: {contents: read, id-token: write}}`\n- `homebrew`: `{needs: plan, uses: ./.github/workflows/package-homebrew.yml}`\n- `winget-scoop`: `{needs: plan, uses: ./.github/workflows/package-winget-scoop.yml}`\n- `checksums`: `{needs: [binaries, pypi], uses: ./.github/workflows/package-checksums.yml, permissions: {contents: read, actions: read, id-token: write, attestations: write}}`\n\n`verify`:\n- name `Verify · ${{ matrix.os }}`, needs `[plan, checksums]`, runs-on `${{ matrix.os }}`, timeout-minutes 20;\n- permissions `{contents: read}`, strategy `{fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}`, defaults `{run: {shell: bash}}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: \"serve/download/v${{ needs.plan.outputs.version }}\"}}`.\n  2. `Assets`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: \"serve/download/v${{ needs.plan.outputs.version }}\"}`, run `uv run --no-project python packaging/release/assets.py`.\n  3. `Serve`: its run holds `http.server 8766`, `--bind 127.0.0.1`, `--directory serve` and `http://127.0.0.1:8766/`, and polls for up to 30 seconds.\n  4. `Install with install.sh`: if `runner.os != 'Windows'`, env `{HSCAFFOLD_DOWNLOAD_URL: \"http://127.0.0.1:8766\", HSCAFFOLD_VERSION: V, HSCAFFOLD_INSTALL_DIR: \"${{ runner.temp }}/hscaffold-bin\"}`, run holds `sh packaging/install/install.sh`.\n  5. `Install with install.ps1`: if `runner.os == 'Windows'`, shell `pwsh`, the same env, run holds `./packaging/install/install.ps1`.\n  6. `Version`: env `{VERSION: V, HSCAFFOLD_INSTALL_DIR: \"${{ runner.temp }}/hscaffold-bin\"}`. Its run holds `--version`, `hscaffold $VERSION` and `exit 1`, and runs the installed program (`hscaffold.exe` on Windows, at the path install.ps1 installs it).\n\n`manifests`:\n- name `Manifests`, needs `[plan, checksums]`, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}`.\n  2. `Formula`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_SUMS: release/SHA256SUMS, HSCAFFOLD_RELEASE_URL: URL, HSCAFFOLD_FORMULA_FOLDER: build/release-manifests/homebrew}`, run `uv run --no-project python packaging/homebrew/formula.py`.\n  3. `winget`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_WINGET_FOLDER: build/release-manifests/winget, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/winget/manifest.py`.\n  4. `Scoop`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_SCOOP_BUCKET: build/release-manifests/scoop, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/scoop/manifest.py`.\n  5. `Upload`: uses `actions/upload-artifact@v4` with `{name: release-manifests, path: build/release-manifests, if-no-files-found: error, retention-days: 7}`.\n\n`publish-pypi`:\n- name `Publish · PyPI`, needs `[plan, verify, manifests, homebrew, winget-scoop]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;\n- environment `pypi`, permissions `{contents: read, id-token: write}`, outputs `{state: \"${{ steps.state.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: pypi-dist, path: dist}}`.\n  2. `Exists` (id `exists`): env `{HSCAFFOLD_PACKAGE_INDEX: \"https://pypi.org\", HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/pypi/index.py`.\n  3. `Publish`: if `steps.exists.outputs.exists == 'false'`, uses `pypa/gh-action-pypi-publish@release/v1` with `{packages-dir: dist}`.\n  4. `State` (id `state`): env `{EXISTS: \"${{ steps.exists.outputs.exists }}\"}`, run holds `state=already-published`, `state=published` and `GITHUB_OUTPUT`.\n\n`publish-release`:\n- name `Publish · GitHub release`, needs `[plan, publish-pypi]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;\n- permissions `{contents: write}`, outputs `{state: \"${{ steps.release.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then download `release-checksums` to `release`.\n  2. `Release` (id `release`): env `{GH_TOKEN: \"${{ github.token }}\", TAG: TAG, HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: release, HSCAFFOLD_ATTACHED: attached.txt}`.\n  3. The run of `Release` holds `gh release view \"$TAG\"`, `gh release create \"$TAG\"`, `--verify-tag`, `docs/releases/$TAG/RELEASE_NOTES.md`, `--json assets`, `> attached.txt`, `packaging/release/assets.py`, `gh release upload \"$TAG\"`, `state=published`, `state=already-published` and `GITHUB_OUTPUT`.\n\n`publish-tap`, `publish-winget` and `publish-scoop`:\n- names `Publish · Homebrew tap`, `Publish · winget` and `Publish · Scoop`;\n- needs `[plan, publish-release]`, `[plan, publish-tap]` and `[plan, publish-winget]`;\n- each has if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}` and outputs `{state: \"${{ steps.push.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, then `{uses: actions/download-artifact@v4, with: {name: release-manifests, path: build/release-manifests}}`.\n  2. `Push` (id `push`): run `bash packaging/release/push.sh`, env `{REPOSITORY, TOKEN, VERSION: V, SOURCE, TARGET}`, where:\n     - tap: `REPOSITORY: \"${{ vars.HSCAFFOLD_TAP_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_TAP_TOKEN }}\"`, `SOURCE: build/release-manifests/homebrew`, `TARGET: Formula`;\n     - winget: `REPOSITORY: \"${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_WINGET_TOKEN }}\"`, `SOURCE: build/release-manifests/winget`, `TARGET: \"manifests/g/Gpbcom/HarnessScaffold/${{ needs.plan.outputs.version }}\"`;\n     - scoop: `REPOSITORY: \"${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_SCOOP_TOKEN }}\"`, `SOURCE: build/release-manifests/scoop`, `TARGET: bucket`.\n- These three TOKEN entries are the only `secrets.` references of the file.\n\n`summary`:\n- name `Summary`, needs all 13 other jobs in the job order above, if `always()`, runs-on `ubuntu-latest`, timeout-minutes 5, permissions `{contents: read, actions: read}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV.\n  2. `Jobs`: env `{GH_TOKEN: \"${{ github.token }}\"}`. Its run holds `gh api --paginate`, `actions/runs/$GITHUB_RUN_ID/attempts/$GITHUB_RUN_ATTEMPT/jobs` and `jobs.jsonl`, and writes one compact JSON object per job line with `name`, `conclusion` and `steps` (`name`, `conclusion`).\n  3. `Summary`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_PUBLISH: \"${{ needs.plan.outputs.publish }}\", HSCAFFOLD_TAP_REPOSITORY: \"${{ vars.HSCAFFOLD_TAP_REPOSITORY }}\", HSCAFFOLD_WINGET_REPOSITORY: \"${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}\", HSCAFFOLD_SCOOP_REPOSITORY: \"${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}\", HSCAFFOLD_NEEDS: \"${{ toJSON(needs) }}\", HSCAFFOLD_RUN_JOBS: jobs.jsonl}`, run `uv run --no-project python packaging/release/summary.py`.\n\nRules over the whole file:\n- no `secrets: inherit`;\n- no `${{ secrets.` inside any `run`;\n- no `set -x`;\n- no `codesign`, `notarytool`, `signtool` or `Set-AuthenticodeSignature`;\n- only `pypi`, `checksums` and `publish-pypi` hold `id-token: write`, and only `publish-release` holds `contents: write`;\n- every job without `uses` has `timeout-minutes`.",
    "done_when": "`uv run pytest tests/packaging/release/workflow/test_publish.py tests/packaging/release/workflow/test_summary.py -n 2` collects every test and fails only because `.github/workflows/release.yml` does not exist yet. `uv run ruff check tests/packaging/release/workflow` passes.",
    "interface": "File `.github/workflows/release.yml` (YAML, no Python module). Exact values unless a run is said to \"hold\" parts.\n\nTop level:\n- `name: release`\n- `on`:\n  - `push: {tags: [\"v*\"]}`\n  - `workflow_dispatch: {inputs: {dry-run: {description: \"Build and verify every channel, and publish nothing.\", type: boolean, default: true, required: false}}}`\n- `permissions: {contents: read}`\n- `concurrency: {group: \"release-${{ github.ref }}\", cancel-in-progress: false}`\n- Jobs, in this order: `plan`, `binaries`, `pypi`, `homebrew`, `winget-scoop`, `checksums`, `verify`, `manifests`, `publish-pypi`, `publish-release`, `publish-tap`, `publish-winget`, `publish-scoop`, `summary`.\n\nShared steps:\n- CHECKOUT = `{uses: actions/checkout@v5}`\n- SETUP_UV = `{uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}`\n- V = `${{ needs.plan.outputs.version }}`, TAG = `${{ needs.plan.outputs.tag }}`\n- URL = `${{ github.server_url }}/${{ github.repository }}/releases/download/${{ needs.plan.outputs.tag }}`\n- PUBLISH_IF = `needs.plan.outputs.publish == 'true'`\n\n`plan`:\n- name `Plan`, runs-on `ubuntu-latest`, timeout-minutes 5;\n- outputs `{version: \"${{ steps.plan.outputs.version }}\", tag: \"${{ steps.plan.outputs.tag }}\", publish: \"${{ steps.plan.outputs.publish }}\"}`;\n- steps: CHECKOUT, SETUP_UV, then `{name: Plan, id: plan, env: {HSCAFFOLD_DRY_RUN: \"${{ inputs.dry-run }}\"}, run: \"uv run --no-project python packaging/release/plan.py\"}`.\n\nCalls (keys exactly as listed, no `secrets`):\n- `binaries`: `{needs: plan, uses: ./.github/workflows/package-binaries.yml}`\n- `pypi`: `{needs: plan, uses: ./.github/workflows/package-pypi.yml, with: {publish: false, version: V}, permissions: {contents: read, id-token: write}}`\n- `homebrew`: `{needs: plan, uses: ./.github/workflows/package-homebrew.yml}`\n- `winget-scoop`: `{needs: plan, uses: ./.github/workflows/package-winget-scoop.yml}`\n- `checksums`: `{needs: [binaries, pypi], uses: ./.github/workflows/package-checksums.yml, permissions: {contents: read, actions: read, id-token: write, attestations: write}}`\n\n`verify`:\n- name `Verify · ${{ matrix.os }}`, needs `[plan, checksums]`, runs-on `${{ matrix.os }}`, timeout-minutes 20;\n- permissions `{contents: read}`, strategy `{fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}`, defaults `{run: {shell: bash}}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: \"serve/download/v${{ needs.plan.outputs.version }}\"}}`.\n  2. `Assets`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: \"serve/download/v${{ needs.plan.outputs.version }}\"}`, run `uv run --no-project python packaging/release/assets.py`.\n  3. `Serve`: its run holds `http.server 8766`, `--bind 127.0.0.1`, `--directory serve` and `http://127.0.0.1:8766/`, and polls for up to 30 seconds.\n  4. `Install with install.sh`: if `runner.os != 'Windows'`, env `{HSCAFFOLD_DOWNLOAD_URL: \"http://127.0.0.1:8766\", HSCAFFOLD_VERSION: V, HSCAFFOLD_INSTALL_DIR: \"${{ runner.temp }}/hscaffold-bin\"}`, run holds `sh packaging/install/install.sh`.\n  5. `Install with install.ps1`: if `runner.os == 'Windows'`, shell `pwsh`, the same env, run holds `./packaging/install/install.ps1`.\n  6. `Version`: env `{VERSION: V, HSCAFFOLD_INSTALL_DIR: \"${{ runner.temp }}/hscaffold-bin\"}`. Its run holds `--version`, `hscaffold $VERSION` and `exit 1`, and runs the installed program (`hscaffold.exe` on Windows, at the path install.ps1 installs it).\n\n`manifests`:\n- name `Manifests`, needs `[plan, checksums]`, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}`.\n  2. `Formula`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_SUMS: release/SHA256SUMS, HSCAFFOLD_RELEASE_URL: URL, HSCAFFOLD_FORMULA_FOLDER: build/release-manifests/homebrew}`, run `uv run --no-project python packaging/homebrew/formula.py`.\n  3. `winget`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_WINGET_FOLDER: build/release-manifests/winget, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/winget/manifest.py`.\n  4. `Scoop`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_SCOOP_BUCKET: build/release-manifests/scoop, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/scoop/manifest.py`.\n  5. `Upload`: uses `actions/upload-artifact@v4` with `{name: release-manifests, path: build/release-manifests, if-no-files-found: error, retention-days: 7}`.\n\n`publish-pypi`:\n- name `Publish · PyPI`, needs `[plan, verify, manifests, homebrew, winget-scoop]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;\n- environment `pypi`, permissions `{contents: read, id-token: write}`, outputs `{state: \"${{ steps.state.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: pypi-dist, path: dist}}`.\n  2. `Exists` (id `exists`): env `{HSCAFFOLD_PACKAGE_INDEX: \"https://pypi.org\", HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/pypi/index.py`.\n  3. `Publish`: if `steps.exists.outputs.exists == 'false'`, uses `pypa/gh-action-pypi-publish@release/v1` with `{packages-dir: dist}`.\n  4. `State` (id `state`): env `{EXISTS: \"${{ steps.exists.outputs.exists }}\"}`, run holds `state=already-published`, `state=published` and `GITHUB_OUTPUT`.\n\n`publish-release`:\n- name `Publish · GitHub release`, needs `[plan, publish-pypi]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;\n- permissions `{contents: write}`, outputs `{state: \"${{ steps.release.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then download `release-checksums` to `release`.\n  2. `Release` (id `release`): env `{GH_TOKEN: \"${{ github.token }}\", TAG: TAG, HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: release, HSCAFFOLD_ATTACHED: attached.txt}`.\n  3. The run of `Release` holds `gh release view \"$TAG\"`, `gh release create \"$TAG\"`, `--verify-tag`, `docs/releases/$TAG/RELEASE_NOTES.md`, `--json assets`, `> attached.txt`, `packaging/release/assets.py`, `gh release upload \"$TAG\"`, `state=published`, `state=already-published` and `GITHUB_OUTPUT`.\n\n`publish-tap`, `publish-winget` and `publish-scoop`:\n- names `Publish · Homebrew tap`, `Publish · winget` and `Publish · Scoop`;\n- needs `[plan, publish-release]`, `[plan, publish-tap]` and `[plan, publish-winget]`;\n- each has if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}` and outputs `{state: \"${{ steps.push.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, then `{uses: actions/download-artifact@v4, with: {name: release-manifests, path: build/release-manifests}}`.\n  2. `Push` (id `push`): run `bash packaging/release/push.sh`, env `{REPOSITORY, TOKEN, VERSION: V, SOURCE, TARGET}`, where:\n     - tap: `REPOSITORY: \"${{ vars.HSCAFFOLD_TAP_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_TAP_TOKEN }}\"`, `SOURCE: build/release-manifests/homebrew`, `TARGET: Formula`;\n     - winget: `REPOSITORY: \"${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_WINGET_TOKEN }}\"`, `SOURCE: build/release-manifests/winget`, `TARGET: \"manifests/g/Gpbcom/HarnessScaffold/${{ needs.plan.outputs.version }}\"`;\n     - scoop: `REPOSITORY: \"${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_SCOOP_TOKEN }}\"`, `SOURCE: build/release-manifests/scoop`, `TARGET: bucket`.\n- These three TOKEN entries are the only `secrets.` references of the file.\n\n`summary`:\n- name `Summary`, needs all 13 other jobs in the job order above, if `always()`, runs-on `ubuntu-latest`, timeout-minutes 5, permissions `{contents: read, actions: read}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV.\n  2. `Jobs`: env `{GH_TOKEN: \"${{ github.token }}\"}`. Its run holds `gh api --paginate`, `actions/runs/$GITHUB_RUN_ID/attempts/$GITHUB_RUN_ATTEMPT/jobs` and `jobs.jsonl`, and writes one compact JSON object per job line with `name`, `conclusion` and `steps` (`name`, `conclusion`).\n  3. `Summary`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_PUBLISH: \"${{ needs.plan.outputs.publish }}\", HSCAFFOLD_TAP_REPOSITORY: \"${{ vars.HSCAFFOLD_TAP_REPOSITORY }}\", HSCAFFOLD_WINGET_REPOSITORY: \"${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}\", HSCAFFOLD_SCOOP_REPOSITORY: \"${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}\", HSCAFFOLD_NEEDS: \"${{ toJSON(needs) }}\", HSCAFFOLD_RUN_JOBS: jobs.jsonl}`, run `uv run --no-project python packaging/release/summary.py`.\n\nRules over the whole file:\n- no `secrets: inherit`;\n- no `${{ secrets.` inside any `run`;\n- no `set -x`;\n- no `codesign`, `notarytool`, `signtool` or `Set-AuthenticodeSignature`;\n- only `pypi`, `checksums` and `publish-pypi` hold `id-token: write`, and only `publish-release` holds `contents: write`;\n- every job without `uses` has `timeout-minutes`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Update the tests of the packaging workflows the release pipeline calls",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/freeze/workflow/test_package_binaries.py",
      "tests/packaging/homebrew/workflow/test_package_homebrew.py",
      "tests/ci/workflows/test_package_workflows.py",
      "tests/packaging/pypi/test_workflow.py"
    ],
    "brief": "The release pipeline calls the packaging workflows of T9.01 to T9.06. TICKET.md (assumption 4) takes the smallest change that makes them callable to be part of this ticket. Update their tests so that they expect it, before the workflows change.\n- `package-binaries.yml` and `package-homebrew.yml` gain a bare `workflow_call:` trigger.\n- `package-pypi.yml` gains a string input `version` on both its triggers, so that a test tag that is not `v<project version>` still builds a wheel of the project version.\n\nSpecifications:\n- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- REQ-T10-01: docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md\n- REQ-T10-02: docs/specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md\n- REQ-T10-03: docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md\n- D17: docs/specs/06-decisions/distribution/d17-install-channels.md\n\nWhat to change:\n- `tests/packaging/freeze/workflow/test_package_binaries.py` and `tests/packaging/homebrew/workflow/test_package_homebrew.py`:\n  - the trigger set becomes `{pull_request, push, workflow_dispatch, workflow_call}`;\n  - add a test that `workflow_call` takes no input (`in (None, {})`);\n  - rename the test that counts the triggers so that its name says four.\n- `tests/ci/workflows/test_package_workflows.py`, `test_the_pull_request_and_the_push_triggers_stay`: the expected set gains `workflow_call`.\n- `tests/packaging/pypi/test_workflow.py`:\n  - both triggers' inputs are `[\"publish\", \"version\"]`, in that order, and `publish` is unchanged;\n  - `version` equals the dict of the interface on both triggers;\n  - the `Metadata` step's `HSCAFFOLD_RELEASE_TAG` is the new expression;\n  - nothing else changes.\n\nKeep every other assertion. Edit only what these changes need.\n\nInterface (the tests and the code meet on it): YAML only, no Python module.\n\n`.github/workflows/package-binaries.yml` and `.github/workflows/package-homebrew.yml`:\n- `on` gains `workflow_call:` with no value, after `workflow_dispatch:`.\n- Their `pull_request`, `push` and `workflow_dispatch` triggers and every job stay as they are.\n\n`.github/workflows/package-pypi.yml`:\n- On both `workflow_dispatch.inputs` and `workflow_call.inputs`, after `publish`, add `version: {description: \"The version the wheel must hold, the tag's when empty.\", type: string, default: \"\", required: false}`.\n- The `Metadata` step of job `build` has `env.HSCAFFOLD_RELEASE_TAG: \"${{ inputs.version || (github.ref_type == 'tag' && github.ref_name || '') }}\"`.\n- Nothing else changes.",
    "done_when": "`uv run pytest tests/packaging/freeze/workflow tests/packaging/homebrew/workflow tests/packaging/pypi/test_workflow.py -n 2` and `uv run pytest tests/ci/workflows/test_package_workflows.py -n 2` fail only on the new expectations (workflow_call missing, version input missing). `uv run ruff check` on the four files passes.",
    "interface": "YAML only, no Python module.\n\n`.github/workflows/package-binaries.yml` and `.github/workflows/package-homebrew.yml`:\n- `on` gains `workflow_call:` with no value, after `workflow_dispatch:`.\n- Their `pull_request`, `push` and `workflow_dispatch` triggers and every job stay as they are.\n\n`.github/workflows/package-pypi.yml`:\n- On both `workflow_dispatch.inputs` and `workflow_call.inputs`, after `publish`, add `version: {description: \"The version the wheel must hold, the tag's when empty.\", type: string, default: \"\", required: false}`.\n- The `Metadata` step of job `build` has `env.HSCAFFOLD_RELEASE_TAG: \"${{ inputs.version || (github.ref_type == 'tag' && github.ref_name || '') }}\"`.\n- Nothing else changes.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Write packaging/release/plan.py",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "packaging/release/plan.py"
    ],
    "brief": "Write `packaging/release/plan.py`, the first step of the release pipeline. It decides the version a run builds and whether the run publishes:\n- only a real release tag `v<x.y.z>` that equals the project version publishes;\n- any other tag, a branch, or a dry run builds and verifies everything and publishes nothing.\n\nSpecifications:\n- REQ-T10-07 criteria 1 and 4: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md\n- BR-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md\n\nWrite it like `packaging/pypi/index.py` and `packaging/homebrew/formula.py`, following AGENT.md:\n- standard library only, run by path;\n- `from __future__ import annotations` and the import group comments;\n- one class with a Google docstring listing every attribute;\n- the banners (28 `#`);\n- the logger stored as `logger if logger else getLogger(__name__)`;\n- lazy logs, and an `ERROR` log just before each raise;\n- British English, no em dash.\n\nThe tests of K01 (`tests/packaging/release/test_plan.py`) are the contract. Do not change them. A test you think is wrong goes back through `blocked_by` (TKT-19).\n\nInterface (the tests and the code meet on it): Module `packaging/release/plan.py` is run by path (`uv run --no-project python packaging/release/plan.py`). It uses the standard library only (`tomllib`, `re`, `os`, `sys`, `logging`, `pathlib`) and is never imported as a package. At module level it has only the imports, the class and `if __name__ == \"__main__\": sys.exit(ReleasePlan.main())`.\n\nclass ReleasePlan (no base class):\n- `TAG: ClassVar[re.Pattern[str]] = re.compile(r\"^v(\\d+\\.\\d+\\.\\d+)$\")`\n- `PYPROJECT: ClassVar[str] = \"pyproject.toml\"`\n- `EVENTS: ClassVar[Tuple[str, ...]] = (\"push\", \"workflow_dispatch\")`\n- `def __init__(self, event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None) -> None`. Stores `event`, `ref_type`, `ref_name`, `dry_run`, `project_version` and `self.logger = logger if logger else getLogger(__name__)`.\n- `def release_tag(self) -> bool`: True only when `ref_type == \"tag\"` and `TAG` matches `ref_name`.\n- `def version(self) -> str`: returns `project_version.strip()`. It raises `ValueError(\"The project version is blank.\")` when that is empty. It raises `ValueError(f\"The tag {ref_name} does not match the project version {project_version}.\")` when `release_tag()` holds and the tag's `x.y.z` differs from the stripped project version.\n- `def publish(self) -> bool`: True only when `release_tag()`, `not dry_run` and `event in EVENTS`.\n- `def reason(self) -> str`. Exactly one of these, with `version()`:\n  - publish: `f\"The tag {ref_name} is a release tag: version {version} is built, verified and published.\"`\n  - release tag with dry_run: `f\"This run is a dry run: version {version} is built and verified, and nothing is published.\"`\n  - any other ref: `f\"The ref {ref_name} is not a release tag: version {version} is built and verified, and nothing is published.\"`\n- `@staticmethod def project_version(pyproject: Path) -> str`: returns `[project].version` of the TOML file. It raises `FileNotFoundError(f\"The file {pyproject} does not exist.\")` when the file is missing. It raises `ValueError(f\"The file {pyproject} holds no project version.\")` when the file is not TOML or has no string `[project].version`.\n- `@staticmethod def main() -> int`:\n  - It reads `GITHUB_EVENT_NAME`, `GITHUB_REF_TYPE`, `GITHUB_REF_NAME`, `HSCAFFOLD_DRY_RUN` and `HSCAFFOLD_PYPROJECT` (default `pyproject.toml`).\n  - The dry run is False when `HSCAFFOLD_DRY_RUN.strip().lower()` is `\"\"` or `\"false\"`, and True for any other value.\n  - An empty `GITHUB_EVENT_NAME` writes `\"GITHUB_EVENT_NAME is not set.\\n\"` to stdout and returns 2. An empty `GITHUB_REF_NAME` writes `\"GITHUB_REF_NAME is not set.\\n\"` and returns 2.\n  - A `FileNotFoundError` or `ValueError` from `project_version()` or `version()` writes `str(error) + \"\\n\"` to stdout and returns 1. Nothing is written to `GITHUB_OUTPUT` in that case.\n  - On success it writes `reason() + \"\\n\"` to stdout. It appends `version=<v>\\n`, `tag=v<v>\\n` and `publish=true\\n` (or `publish=false\\n`) to the file of `GITHUB_OUTPUT` when that variable is set, and `reason() + \"\\n\"` to `GITHUB_STEP_SUMMARY` when set. It returns 0.\n  - Logs go to stderr at WARNING (`logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`).",
    "done_when": "`uv run pytest tests/packaging/release/test_plan.py -n 2` passes. `uv run ruff check packaging/release/plan.py` and `uv run ruff format --check packaging/release/plan.py` pass.",
    "interface": "Module `packaging/release/plan.py` is run by path (`uv run --no-project python packaging/release/plan.py`). It uses the standard library only (`tomllib`, `re`, `os`, `sys`, `logging`, `pathlib`) and is never imported as a package. At module level it has only the imports, the class and `if __name__ == \"__main__\": sys.exit(ReleasePlan.main())`.\n\nclass ReleasePlan (no base class):\n- `TAG: ClassVar[re.Pattern[str]] = re.compile(r\"^v(\\d+\\.\\d+\\.\\d+)$\")`\n- `PYPROJECT: ClassVar[str] = \"pyproject.toml\"`\n- `EVENTS: ClassVar[Tuple[str, ...]] = (\"push\", \"workflow_dispatch\")`\n- `def __init__(self, event: str, ref_type: str, ref_name: str, dry_run: bool, project_version: str, logger: Optional[Logger] = None) -> None`. Stores `event`, `ref_type`, `ref_name`, `dry_run`, `project_version` and `self.logger = logger if logger else getLogger(__name__)`.\n- `def release_tag(self) -> bool`: True only when `ref_type == \"tag\"` and `TAG` matches `ref_name`.\n- `def version(self) -> str`: returns `project_version.strip()`. It raises `ValueError(\"The project version is blank.\")` when that is empty. It raises `ValueError(f\"The tag {ref_name} does not match the project version {project_version}.\")` when `release_tag()` holds and the tag's `x.y.z` differs from the stripped project version.\n- `def publish(self) -> bool`: True only when `release_tag()`, `not dry_run` and `event in EVENTS`.\n- `def reason(self) -> str`. Exactly one of these, with `version()`:\n  - publish: `f\"The tag {ref_name} is a release tag: version {version} is built, verified and published.\"`\n  - release tag with dry_run: `f\"This run is a dry run: version {version} is built and verified, and nothing is published.\"`\n  - any other ref: `f\"The ref {ref_name} is not a release tag: version {version} is built and verified, and nothing is published.\"`\n- `@staticmethod def project_version(pyproject: Path) -> str`: returns `[project].version` of the TOML file. It raises `FileNotFoundError(f\"The file {pyproject} does not exist.\")` when the file is missing. It raises `ValueError(f\"The file {pyproject} holds no project version.\")` when the file is not TOML or has no string `[project].version`.\n- `@staticmethod def main() -> int`:\n  - It reads `GITHUB_EVENT_NAME`, `GITHUB_REF_TYPE`, `GITHUB_REF_NAME`, `HSCAFFOLD_DRY_RUN` and `HSCAFFOLD_PYPROJECT` (default `pyproject.toml`).\n  - The dry run is False when `HSCAFFOLD_DRY_RUN.strip().lower()` is `\"\"` or `\"false\"`, and True for any other value.\n  - An empty `GITHUB_EVENT_NAME` writes `\"GITHUB_EVENT_NAME is not set.\\n\"` to stdout and returns 2. An empty `GITHUB_REF_NAME` writes `\"GITHUB_REF_NAME is not set.\\n\"` and returns 2.\n  - A `FileNotFoundError` or `ValueError` from `project_version()` or `version()` writes `str(error) + \"\\n\"` to stdout and returns 1. Nothing is written to `GITHUB_OUTPUT` in that case.\n  - On success it writes `reason() + \"\\n\"` to stdout. It appends `version=<v>\\n`, `tag=v<v>\\n` and `publish=true\\n` (or `publish=false\\n`) to the file of `GITHUB_OUTPUT` when that variable is set, and `reason() + \"\\n\"` to `GITHUB_STEP_SUMMARY` when set. It returns 0.\n  - Logs go to stderr at WARNING (`logging.basicConfig(stream=sys.stderr, level=logging.WARNING)`).",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Write packaging/release/assets.py",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "packaging/release/assets.py"
    ],
    "brief": "Write `packaging/release/assets.py`. It has two modes:\n- In check mode, it checks that a release folder holds every file of one version and none of another (REQ-T10-07 criterion 1 and its Measure).\n- In attached mode, it lists the files still missing from the GitHub release, so that a re-run completes a half-published release and publishes nothing twice (criterion 6, REQ-T01-03).\n\nSpecifications:\n- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- REQ-T10-06: docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- D17: docs/specs/06-decisions/distribution/d17-install-channels.md\n\nThe archive names follow `packaging/freeze/build_archive.py` (`hscaffold-<version>-<os>-<arch>` with `.tar.gz`, or `.zip` on Windows), and the sums file follows `packaging/checksums/sums.py`. Write it like `packaging/pypi/index.py`, following AGENT.md: standard library only, run by path, one class, Google docstrings, banners, the stored logger, lazy logs, an `ERROR` log before each raise, British English.\n\nThe tests of K02 (`tests/packaging/release/test_assets.py`) are the contract. Do not change them (TKT-19).\n\nInterface (the tests and the code meet on it): Module `packaging/release/assets.py` is run by path (`uv run --no-project python packaging/release/assets.py`). It uses the standard library only and is never imported as a package. At module level it has only the imports, the class and `if __name__ == \"__main__\": sys.exit(ReleaseAssets.main())`.\n\nclass ReleaseAssets (no base class):\n- `PROGRAM: ClassVar[str] = \"hscaffold\"`\n- `DISTRIBUTION: ClassVar[str] = \"harness_scaffold\"`\n- `ARCHIVES: ClassVar[Tuple[str, ...]] = (\"linux-x86_64.tar.gz\", \"macos-arm64.tar.gz\", \"windows-x86_64.zip\")`\n- `SUMS: ClassVar[str] = \"SHA256SUMS\"`\n- `PREFIXES: ClassVar[Tuple[str, ...]] = (\"hscaffold-\", \"harness_scaffold-\", \"harness-scaffold-\")`\n- `FOLDER: ClassVar[str] = \"release\"`\n- `def __init__(self, version: str, logger: Optional[Logger] = None) -> None`. Stores `self.version = version.strip()` and the logger as AGENT.md says.\n- `def expected(self) -> List[str]`: returns exactly, in this order, `[f\"hscaffold-{v}-linux-x86_64.tar.gz\", f\"hscaffold-{v}-macos-arm64.tar.gz\", f\"hscaffold-{v}-windows-x86_64.zip\", f\"harness_scaffold-{v}-py3-none-any.whl\", f\"harness_scaffold-{v}.tar.gz\", \"SHA256SUMS\"]`. It raises `ValueError(\"The release version is blank.\")` when the version is empty.\n- `def missing(self, present: List[str]) -> List[str]`: the expected names not in `present`, in expected order.\n- `def unexpected(self, present: List[str]) -> List[str]`: the names of `present`, sorted, that start with one of `PREFIXES` and are not expected.\n- `def names(self, folder: Path) -> List[str]`: the sorted names of the regular files at the top of `folder`. It raises `FileNotFoundError(f\"The release folder {folder} does not exist.\")` when the folder is missing.\n- `@staticmethod def main() -> int`:\n  - It reads `HSCAFFOLD_RELEASE_VERSION`, `HSCAFFOLD_RELEASE_FOLDER` (default `FOLDER`) and `HSCAFFOLD_ATTACHED` (optional).\n  - An empty version writes `\"HSCAFFOLD_RELEASE_VERSION is not set.\\n\"` and returns 2.\n  - A missing folder writes `str(error) + \"\\n\"` and returns 1.\n  - Check mode (`HSCAFFOLD_ATTACHED` empty):\n    - It writes `f\"Missing: {name}\\n\"` for each name of `missing(names)` and `f\"Not of version {v}: {name}\\n\"` for each name of `unexpected(names)`, then returns 1 when any was written.\n    - Otherwise it writes `f\"The release folder holds the {len(expected)} files of version {v}.\\n\"` to stdout, appends the same sentence to `GITHUB_STEP_SUMMARY` when that is set, and returns 0.\n  - Attached mode (`HSCAFFOLD_ATTACHED` names a file holding one asset name per line, already attached to the GitHub release; blank lines are ignored):\n    - A missing file writes `f\"The list of attached assets {path} does not exist.\\n\"` and returns 1.\n    - Each name of `missing(attached)` that is also absent from the folder writes `f\"Missing: {name}\\n\"` and makes it return 1.\n    - Otherwise it writes each name of `missing(attached)` on its own line (`name + \"\\n\"`, in expected order, nothing else on stdout) and returns 0.\n  - Logs go to stderr at WARNING.",
    "done_when": "`uv run pytest tests/packaging/release/test_assets.py -n 2` passes. `uv run ruff check packaging/release/assets.py` and `uv run ruff format --check packaging/release/assets.py` pass.",
    "interface": "Module `packaging/release/assets.py` is run by path (`uv run --no-project python packaging/release/assets.py`). It uses the standard library only and is never imported as a package. At module level it has only the imports, the class and `if __name__ == \"__main__\": sys.exit(ReleaseAssets.main())`.\n\nclass ReleaseAssets (no base class):\n- `PROGRAM: ClassVar[str] = \"hscaffold\"`\n- `DISTRIBUTION: ClassVar[str] = \"harness_scaffold\"`\n- `ARCHIVES: ClassVar[Tuple[str, ...]] = (\"linux-x86_64.tar.gz\", \"macos-arm64.tar.gz\", \"windows-x86_64.zip\")`\n- `SUMS: ClassVar[str] = \"SHA256SUMS\"`\n- `PREFIXES: ClassVar[Tuple[str, ...]] = (\"hscaffold-\", \"harness_scaffold-\", \"harness-scaffold-\")`\n- `FOLDER: ClassVar[str] = \"release\"`\n- `def __init__(self, version: str, logger: Optional[Logger] = None) -> None`. Stores `self.version = version.strip()` and the logger as AGENT.md says.\n- `def expected(self) -> List[str]`: returns exactly, in this order, `[f\"hscaffold-{v}-linux-x86_64.tar.gz\", f\"hscaffold-{v}-macos-arm64.tar.gz\", f\"hscaffold-{v}-windows-x86_64.zip\", f\"harness_scaffold-{v}-py3-none-any.whl\", f\"harness_scaffold-{v}.tar.gz\", \"SHA256SUMS\"]`. It raises `ValueError(\"The release version is blank.\")` when the version is empty.\n- `def missing(self, present: List[str]) -> List[str]`: the expected names not in `present`, in expected order.\n- `def unexpected(self, present: List[str]) -> List[str]`: the names of `present`, sorted, that start with one of `PREFIXES` and are not expected.\n- `def names(self, folder: Path) -> List[str]`: the sorted names of the regular files at the top of `folder`. It raises `FileNotFoundError(f\"The release folder {folder} does not exist.\")` when the folder is missing.\n- `@staticmethod def main() -> int`:\n  - It reads `HSCAFFOLD_RELEASE_VERSION`, `HSCAFFOLD_RELEASE_FOLDER` (default `FOLDER`) and `HSCAFFOLD_ATTACHED` (optional).\n  - An empty version writes `\"HSCAFFOLD_RELEASE_VERSION is not set.\\n\"` and returns 2.\n  - A missing folder writes `str(error) + \"\\n\"` and returns 1.\n  - Check mode (`HSCAFFOLD_ATTACHED` empty):\n    - It writes `f\"Missing: {name}\\n\"` for each name of `missing(names)` and `f\"Not of version {v}: {name}\\n\"` for each name of `unexpected(names)`, then returns 1 when any was written.\n    - Otherwise it writes `f\"The release folder holds the {len(expected)} files of version {v}.\\n\"` to stdout, appends the same sentence to `GITHUB_STEP_SUMMARY` when that is set, and returns 0.\n  - Attached mode (`HSCAFFOLD_ATTACHED` names a file holding one asset name per line, already attached to the GitHub release; blank lines are ignored):\n    - A missing file writes `f\"The list of attached assets {path} does not exist.\\n\"` and returns 1.\n    - Each name of `missing(attached)` that is also absent from the folder writes `f\"Missing: {name}\\n\"` and makes it return 1.\n    - Otherwise it writes each name of `missing(attached)` on its own line (`name + \"\\n\"`, in expected order, nothing else on stdout) and returns 0.\n  - Logs go to stderr at WARNING.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Write packaging/release/summary.py",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "packaging/release/summary.py"
    ],
    "brief": "Write `packaging/release/summary.py`, the summary of the release pipeline:\n- each channel with the URL or the command that installs it, and its state (REQ-T10-07 criterion 8);\n- the failed jobs, which name their system, and their failed steps (criterion 3).\n\nIt never reads or prints a credential (REQ-T08-03).\n\nSpecifications:\n- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D17: docs/specs/06-decisions/distribution/d17-install-channels.md\n- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md\n\nThe winget identifier `Gpbcom.HarnessScaffold` is the one of `packaging/winget/manifest.py`. Write it like `packaging/pypi/index.py`, following AGENT.md: standard library only, run by path, one class, Google docstrings, banners, the stored logger, lazy logs, an `ERROR` log before each raise, British English.\n\nThe tests of K03 (`tests/packaging/release/test_summary.py`) are the contract. Do not change them (TKT-19).\n\nInterface (the tests and the code meet on it): Module `packaging/release/summary.py` is run by path (`uv run --no-project python packaging/release/summary.py`). It uses the standard library only (`json`, `os`, `sys`, `logging`, `pathlib`) and is never imported as a package. At module level it has only the imports, the class and `if __name__ == \"__main__\": sys.exit(ReleaseSummary.main())`.\n\nclass ReleaseSummary (no base class):\n- `CHANNELS: ClassVar[Tuple[str, ...]] = (\"github-release\", \"pypi\", \"homebrew\", \"winget\", \"scoop\", \"install-shell\", \"install-powershell\")`\n- `LABELS: ClassVar[Dict[str, str]] = {\"github-release\": \"GitHub release\", \"pypi\": \"PyPI\", \"homebrew\": \"Homebrew tap\", \"winget\": \"winget\", \"scoop\": \"Scoop\", \"install-shell\": \"install.sh\", \"install-powershell\": \"install.ps1\"}`\n- `JOBS: ClassVar[Dict[str, str]] = {\"github-release\": \"publish-release\", \"pypi\": \"publish-pypi\", \"homebrew\": \"publish-tap\", \"winget\": \"publish-winget\", \"scoop\": \"publish-scoop\", \"install-shell\": \"publish-release\", \"install-powershell\": \"publish-release\"}`\n- `IDENTIFIER: ClassVar[str] = \"Gpbcom.HarnessScaffold\"`\n- `NOT_CONFIGURED: ClassVar[str] = \"not configured\"`\n- `def __init__(self, version: str, publish: bool, server_url: str, repository: str, destinations: Dict[str, str], logger: Optional[Logger] = None) -> None`.\n  - `server_url` is stored without its trailing `/`.\n  - `destinations` maps `homebrew`, `winget` and `scoop` to an `owner/name` repository. A key that is absent or empty means not configured.\n- `def install(self, channel: str) -> str`, with `v` the version, `s` the server URL and `r` the repository:\n  - `github-release`: `f\"{s}/{r}/releases/tag/v{v}\"`\n  - `pypi`: `f\"uv tool install harness-scaffold=={v}\"`\n  - `homebrew`: with destination `o/n`, `f\"brew install {o}/{n without a leading 'homebrew-'}/hscaffold\"`, else `\"not configured\"`.\n  - `winget`: with a destination, `f\"winget install --id Gpbcom.HarnessScaffold --version {v}\"`, else `\"not configured\"`.\n  - `scoop`: with destination `d`, `f\"scoop bucket add hscaffold {s}/{d}; scoop install hscaffold/hscaffold\"`, else `\"not configured\"`.\n  - `install-shell`: `f\"curl -fsSL {s}/{r}/raw/v{v}/packaging/install/install.sh | HSCAFFOLD_VERSION={v} sh\"`\n  - `install-powershell`: `f\"$env:HSCAFFOLD_VERSION = '{v}'; irm {s}/{r}/raw/v{v}/packaging/install/install.ps1 | iex\"`\n  - Any other channel raises `ValueError(f\"Unknown channel: {channel!r}.\")`.\n- `def states(self, results: Dict[str, str], outputs: Dict[str, str]) -> Dict[str, str]`:\n  - It maps each channel of `CHANNELS` (in order) through its job `JOBS[channel]`, with `results` as job id to result and `outputs` as job id to its `state` output.\n  - The state is `\"dry-run\"` when not publishing.\n  - Otherwise, a result of `\"success\"` gives `outputs.get(job)` or `\"published\"`; `\"failure\"` or `\"cancelled\"` gives `\"failed\"`; anything else, or an absent job, gives `\"not-run\"`.\n- `def failures(self, jobs: List[Tuple[str, str, List[Tuple[str, str]]]]) -> List[str]`:\n  - Each item is (job name, conclusion, [(step name, step conclusion)]), and the input order is kept.\n  - A conclusion of `\"failure\"` gives `f\"{job} failed at the step {step}.\"` for the first step whose conclusion is `\"failure\"`, or `f\"{job} failed.\"` when no step failed.\n  - `\"cancelled\"` gives `f\"{job} was cancelled.\"`, and any other conclusion is skipped.\n- `def text(self, states: Dict[str, str], failures: List[str]) -> str`. Lines joined with `\\n`, ending with one `\\n`:\n  - `f\"## Release v{version}\"`, then `\"\"`;\n  - `\"This run published the release.\"` when publishing, else `\"Dry run: this run built and verified every channel, and published nothing.\"`, then `\"\"`;\n  - `\"| Channel | Install | State |\"`, then `\"| --- | --- | --- |\"`;\n  - one row per channel in `CHANNELS` order: `f\"| {LABELS[c]} | {install(c) with every '|' replaced by '\\\\|'} | {states.get(c, 'not-run')} |\"`;\n  - when `failures` is not empty: `\"\"`, `\"### Failures\"`, `\"\"`, then `f\"- {sentence}\"` for each failure.\n- `@staticmethod def main() -> int`. It reads:\n  - `HSCAFFOLD_RELEASE_VERSION` (empty gives `\"unknown\"`);\n  - `HSCAFFOLD_PUBLISH` (True only when `.strip().lower() == \"true\"`);\n  - `GITHUB_SERVER_URL` (default `https://github.com`) and `GITHUB_REPOSITORY` (default empty);\n  - `HSCAFFOLD_TAP_REPOSITORY`, `HSCAFFOLD_WINGET_REPOSITORY` and `HSCAFFOLD_SCOOP_REPOSITORY`, the destinations of `homebrew`, `winget` and `scoop`;\n  - `HSCAFFOLD_NEEDS`, a JSON object of job id to `{\"result\": str, \"outputs\": {\"state\": str, ...}}`. Empty means `{}`. The script takes `results` and `outputs[\"state\"]` from it;\n  - `HSCAFFOLD_RUN_JOBS`, the path of a JSON-lines file with one job object per line: `{\"name\": str, \"conclusion\": str or null, \"steps\": [{\"name\": str, \"conclusion\": str or null}]}`. A null is read as `\"\"`. An empty variable or a missing file means no jobs.\n  - Invalid JSON in either input writes `\"The jobs of the run cannot be read.\\n\"` and returns 1.\n  - Otherwise it writes `text()` to stdout, appends it to `GITHUB_STEP_SUMMARY` when that is set, and returns 0.\n  - It never reads or prints any `*_TOKEN` variable. Logs go to stderr at WARNING.",
    "done_when": "`uv run pytest tests/packaging/release/test_summary.py -n 2` passes. `uv run ruff check packaging/release/summary.py` and `uv run ruff format --check packaging/release/summary.py` pass.",
    "interface": "Module `packaging/release/summary.py` is run by path (`uv run --no-project python packaging/release/summary.py`). It uses the standard library only (`json`, `os`, `sys`, `logging`, `pathlib`) and is never imported as a package. At module level it has only the imports, the class and `if __name__ == \"__main__\": sys.exit(ReleaseSummary.main())`.\n\nclass ReleaseSummary (no base class):\n- `CHANNELS: ClassVar[Tuple[str, ...]] = (\"github-release\", \"pypi\", \"homebrew\", \"winget\", \"scoop\", \"install-shell\", \"install-powershell\")`\n- `LABELS: ClassVar[Dict[str, str]] = {\"github-release\": \"GitHub release\", \"pypi\": \"PyPI\", \"homebrew\": \"Homebrew tap\", \"winget\": \"winget\", \"scoop\": \"Scoop\", \"install-shell\": \"install.sh\", \"install-powershell\": \"install.ps1\"}`\n- `JOBS: ClassVar[Dict[str, str]] = {\"github-release\": \"publish-release\", \"pypi\": \"publish-pypi\", \"homebrew\": \"publish-tap\", \"winget\": \"publish-winget\", \"scoop\": \"publish-scoop\", \"install-shell\": \"publish-release\", \"install-powershell\": \"publish-release\"}`\n- `IDENTIFIER: ClassVar[str] = \"Gpbcom.HarnessScaffold\"`\n- `NOT_CONFIGURED: ClassVar[str] = \"not configured\"`\n- `def __init__(self, version: str, publish: bool, server_url: str, repository: str, destinations: Dict[str, str], logger: Optional[Logger] = None) -> None`.\n  - `server_url` is stored without its trailing `/`.\n  - `destinations` maps `homebrew`, `winget` and `scoop` to an `owner/name` repository. A key that is absent or empty means not configured.\n- `def install(self, channel: str) -> str`, with `v` the version, `s` the server URL and `r` the repository:\n  - `github-release`: `f\"{s}/{r}/releases/tag/v{v}\"`\n  - `pypi`: `f\"uv tool install harness-scaffold=={v}\"`\n  - `homebrew`: with destination `o/n`, `f\"brew install {o}/{n without a leading 'homebrew-'}/hscaffold\"`, else `\"not configured\"`.\n  - `winget`: with a destination, `f\"winget install --id Gpbcom.HarnessScaffold --version {v}\"`, else `\"not configured\"`.\n  - `scoop`: with destination `d`, `f\"scoop bucket add hscaffold {s}/{d}; scoop install hscaffold/hscaffold\"`, else `\"not configured\"`.\n  - `install-shell`: `f\"curl -fsSL {s}/{r}/raw/v{v}/packaging/install/install.sh | HSCAFFOLD_VERSION={v} sh\"`\n  - `install-powershell`: `f\"$env:HSCAFFOLD_VERSION = '{v}'; irm {s}/{r}/raw/v{v}/packaging/install/install.ps1 | iex\"`\n  - Any other channel raises `ValueError(f\"Unknown channel: {channel!r}.\")`.\n- `def states(self, results: Dict[str, str], outputs: Dict[str, str]) -> Dict[str, str]`:\n  - It maps each channel of `CHANNELS` (in order) through its job `JOBS[channel]`, with `results` as job id to result and `outputs` as job id to its `state` output.\n  - The state is `\"dry-run\"` when not publishing.\n  - Otherwise, a result of `\"success\"` gives `outputs.get(job)` or `\"published\"`; `\"failure\"` or `\"cancelled\"` gives `\"failed\"`; anything else, or an absent job, gives `\"not-run\"`.\n- `def failures(self, jobs: List[Tuple[str, str, List[Tuple[str, str]]]]) -> List[str]`:\n  - Each item is (job name, conclusion, [(step name, step conclusion)]), and the input order is kept.\n  - A conclusion of `\"failure\"` gives `f\"{job} failed at the step {step}.\"` for the first step whose conclusion is `\"failure\"`, or `f\"{job} failed.\"` when no step failed.\n  - `\"cancelled\"` gives `f\"{job} was cancelled.\"`, and any other conclusion is skipped.\n- `def text(self, states: Dict[str, str], failures: List[str]) -> str`. Lines joined with `\\n`, ending with one `\\n`:\n  - `f\"## Release v{version}\"`, then `\"\"`;\n  - `\"This run published the release.\"` when publishing, else `\"Dry run: this run built and verified every channel, and published nothing.\"`, then `\"\"`;\n  - `\"| Channel | Install | State |\"`, then `\"| --- | --- | --- |\"`;\n  - one row per channel in `CHANNELS` order: `f\"| {LABELS[c]} | {install(c) with every '|' replaced by '\\\\|'} | {states.get(c, 'not-run')} |\"`;\n  - when `failures` is not empty: `\"\"`, `\"### Failures\"`, `\"\"`, then `f\"- {sentence}\"` for each failure.\n- `@staticmethod def main() -> int`. It reads:\n  - `HSCAFFOLD_RELEASE_VERSION` (empty gives `\"unknown\"`);\n  - `HSCAFFOLD_PUBLISH` (True only when `.strip().lower() == \"true\"`);\n  - `GITHUB_SERVER_URL` (default `https://github.com`) and `GITHUB_REPOSITORY` (default empty);\n  - `HSCAFFOLD_TAP_REPOSITORY`, `HSCAFFOLD_WINGET_REPOSITORY` and `HSCAFFOLD_SCOOP_REPOSITORY`, the destinations of `homebrew`, `winget` and `scoop`;\n  - `HSCAFFOLD_NEEDS`, a JSON object of job id to `{\"result\": str, \"outputs\": {\"state\": str, ...}}`. Empty means `{}`. The script takes `results` and `outputs[\"state\"]` from it;\n  - `HSCAFFOLD_RUN_JOBS`, the path of a JSON-lines file with one job object per line: `{\"name\": str, \"conclusion\": str or null, \"steps\": [{\"name\": str, \"conclusion\": str or null}]}`. A null is read as `\"\"`. An empty variable or a missing file means no jobs.\n  - Invalid JSON in either input writes `\"The jobs of the run cannot be read.\\n\"` and returns 1.\n  - Otherwise it writes `text()` to stdout, appends it to `GITHUB_STEP_SUMMARY` when that is set, and returns 0.\n  - It never reads or prints any `*_TOKEN` variable. Logs go to stderr at WARNING.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Write packaging/release/push.sh",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "packaging/release/push.sh"
    ],
    "brief": "Write `packaging/release/push.sh`, the one script that publishes the Homebrew formula, the winget manifests and the Scoop manifest into their destination repositories. It publishes only when something changed, so a re-run on the same tag publishes nothing twice (REQ-T10-07 criterion 6, REQ-T01-03). It takes the token from the environment and never prints it (REQ-T08-03, criterion 7). It does nothing but say so when no destination is configured: TICKET.md says no address is invented.\n\nSpecifications:\n- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D17: docs/specs/06-decisions/distribution/d17-install-channels.md\n\nWrite it for bash on Linux, with a short header comment saying what it does and its inputs, as the workflow scripts of `.github/workflows/` comment their steps. Messages are full sentences in British English, with no em dash. Remove the work folder on every exit (TKT-27). Make the file executable (mode 755) if your hand-off keeps modes. The workflow runs it with `bash`, so it works either way.\n\nThe tests of K04 (`tests/packaging/release/test_push.py`) are the contract. Do not change them (TKT-19).\n\nInterface (the tests and the code meet on it): Script `packaging/release/push.sh`, run as `bash packaging/release/push.sh`. It starts with `#!/usr/bin/env bash` and `set -euo pipefail`, and never `set -x`.\n\nInputs, all from the environment:\n- `REPOSITORY` (`owner/name`, may be empty)\n- `TOKEN` (may be empty, never printed)\n- `SOURCE` (folder whose files are copied)\n- `TARGET` (path inside the destination repository, created with its parents)\n- `VERSION`\n- `GITHUB_SERVER_URL` (default `https://github.com`)\n- `GITHUB_OUTPUT` (optional file the `state=` line is appended to)\n\nBehaviour:\n1. When `REPOSITORY` or `TOKEN` is empty: print `No destination is configured: nothing is published.`, append `state=not-configured`, exit 0.\n2. When `SOURCE` is not a folder: print `The folder $SOURCE does not exist.` and exit 2.\n3. Make a work folder with `mktemp -d`, removed by `trap ... EXIT` whatever happens.\n4. Clone `$GITHUB_SERVER_URL/$REPOSITORY.git` with depth 1. Authenticate with `git -c http.extraheader=\"AUTHORIZATION: basic <base64 of x-access-token:$TOKEN>\"`, so the token is in no URL and no printed line. On failure, print `The repository $REPOSITORY could not be cloned.` and exit 1.\n5. Copy the files of `SOURCE` (recursively) into `<clone>/$TARGET`.\n6. When `git status --porcelain` is empty: print `Version $VERSION is already published to $REPOSITORY.`, append `state=already-published`, exit 0.\n7. Otherwise commit everything as `github-actions[bot]` <`41898282+github-actions[bot]@users.noreply.github.com`> with message `hscaffold $VERSION`, then push `HEAD` to the cloned branch with the same header. On failure, print `The repository $REPOSITORY could not be pushed.` and exit 1. On success, print `Published version $VERSION to $REPOSITORY.`, append `state=published`, exit 0.",
    "done_when": "`uv run pytest tests/packaging/release/test_push.py -n 2` passes, and `bash -n packaging/release/push.sh` passes.",
    "interface": "Script `packaging/release/push.sh`, run as `bash packaging/release/push.sh`. It starts with `#!/usr/bin/env bash` and `set -euo pipefail`, and never `set -x`.\n\nInputs, all from the environment:\n- `REPOSITORY` (`owner/name`, may be empty)\n- `TOKEN` (may be empty, never printed)\n- `SOURCE` (folder whose files are copied)\n- `TARGET` (path inside the destination repository, created with its parents)\n- `VERSION`\n- `GITHUB_SERVER_URL` (default `https://github.com`)\n- `GITHUB_OUTPUT` (optional file the `state=` line is appended to)\n\nBehaviour:\n1. When `REPOSITORY` or `TOKEN` is empty: print `No destination is configured: nothing is published.`, append `state=not-configured`, exit 0.\n2. When `SOURCE` is not a folder: print `The folder $SOURCE does not exist.` and exit 2.\n3. Make a work folder with `mktemp -d`, removed by `trap ... EXIT` whatever happens.\n4. Clone `$GITHUB_SERVER_URL/$REPOSITORY.git` with depth 1. Authenticate with `git -c http.extraheader=\"AUTHORIZATION: basic <base64 of x-access-token:$TOKEN>\"`, so the token is in no URL and no printed line. On failure, print `The repository $REPOSITORY could not be cloned.` and exit 1.\n5. Copy the files of `SOURCE` (recursively) into `<clone>/$TARGET`.\n6. When `git status --porcelain` is empty: print `Version $VERSION is already published to $REPOSITORY.`, append `state=already-published`, exit 0.\n7. Otherwise commit everything as `github-actions[bot]` <`41898282+github-actions[bot]@users.noreply.github.com`> with message `hscaffold $VERSION`, then push `HEAD` to the cloned branch with the same header. On failure, print `The repository $REPOSITORY could not be pushed.` and exit 1. On success, print `Published version $VERSION to $REPOSITORY.`, append `state=published`, exit 0.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Make the packaging workflows callable by the release pipeline",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      ".github/workflows/package-binaries.yml",
      ".github/workflows/package-homebrew.yml",
      ".github/workflows/package-pypi.yml"
    ],
    "brief": "Make the smallest change that lets `release.yml` call the packaging workflows of T9.01 to T9.03 (TICKET.md assumption 4).\n- `package-binaries.yml` and `package-homebrew.yml` gain a bare `workflow_call:` trigger. Their `scope` job already reads the caller's event, so a tag push builds on all their systems.\n- `package-pypi.yml` gains a string input `version` on both triggers. Its `Metadata` step checks the wheel against that version when it is given, and against the tag as before when it is empty. A test tag that is not `v<project version>` can then still be built and verified.\n\nChange nothing else. Keep every job, step, comment and path filter as it is. If a comment at the top of a file says what calls it, a one-line mention of `release.yml` is fine.\n\nSpecifications:\n- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- REQ-T10-01: docs/specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md\n- REQ-T10-02: docs/specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md\n- REQ-T10-03: docs/specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md\n- D17: docs/specs/06-decisions/distribution/d17-install-channels.md\n\nThe tests updated by K07 are the contract. Changing `.github/workflows/` means the person merges the pull request (automerge labels it `needs-person`).\n\nInterface (the tests and the code meet on it): YAML only, no Python module.\n\n`.github/workflows/package-binaries.yml` and `.github/workflows/package-homebrew.yml`:\n- `on` gains `workflow_call:` with no value, after `workflow_dispatch:`.\n- Their `pull_request`, `push` and `workflow_dispatch` triggers and every job stay as they are.\n\n`.github/workflows/package-pypi.yml`:\n- On both `workflow_dispatch.inputs` and `workflow_call.inputs`, after `publish`, add `version: {description: \"The version the wheel must hold, the tag's when empty.\", type: string, default: \"\", required: false}`.\n- The `Metadata` step of job `build` has `env.HSCAFFOLD_RELEASE_TAG: \"${{ inputs.version || (github.ref_type == 'tag' && github.ref_name || '') }}\"`.\n- Nothing else changes.",
    "done_when": "`uv run pytest tests/packaging/freeze/workflow tests/packaging/homebrew/workflow tests/packaging/pypi/test_workflow.py -n 2` and `uv run pytest tests/ci/workflows -n 2` pass.",
    "interface": "YAML only, no Python module.\n\n`.github/workflows/package-binaries.yml` and `.github/workflows/package-homebrew.yml`:\n- `on` gains `workflow_call:` with no value, after `workflow_dispatch:`.\n- Their `pull_request`, `push` and `workflow_dispatch` triggers and every job stay as they are.\n\n`.github/workflows/package-pypi.yml`:\n- On both `workflow_dispatch.inputs` and `workflow_call.inputs`, after `publish`, add `version: {description: \"The version the wheel must hold, the tag's when empty.\", type: string, default: \"\", required: false}`.\n- The `Metadata` step of job `build` has `env.HSCAFFOLD_RELEASE_TAG: \"${{ inputs.version || (github.ref_type == 'tag' && github.ref_name || '') }}\"`.\n- Nothing else changes.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Write .github/workflows/release.yml, the one release pipeline",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K06"
    ],
    "files": [
      ".github/workflows/release.yml"
    ],
    "brief": "Write `.github/workflows/release.yml`, the one workflow that builds, verifies and publishes every install channel from one tag.\n\nSpecifications:\n- REQ-T10-07, every criterion but the documentation site, which T9.10 adds: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- D17, \"One release pipeline produces every channel\": docs/specs/06-decisions/distribution/d17-install-channels.md\n- REQ-T10-06: docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md\n- FL-F6-02: docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md\n- BR-F6-03: docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md\n- T10: docs/specs/03-technical/t10-distribution/README.md\n- NFR-SEC-09: docs/specs/05-non-functional/security.md\n- Q4, no platform signing: docs/specs/07-questions/q4-code-signing-of-the-binaries.md\n\nHow it runs:\n1. `plan` decides the version and whether to publish (`packaging/release/plan.py`).\n2. The builds call the existing workflows: `package-binaries.yml`, `package-pypi.yml` (never publishing, with `version`), `package-homebrew.yml`, `package-winget-scoop.yml` and `package-checksums.yml`. Artefacts of called workflows belong to this run, so `package-checksums.yml` with no `run-id` sums them.\n3. `verify` installs the release's own archives on Linux, macOS and Windows through `install.sh` and `install.ps1`, from a local server laid out like a GitHub release (`<base>/download/v<version>/`), then checks `hscaffold --version`. Read `packaging/install/install.sh` and `install.ps1` for their variables and where they install.\n4. `manifests` writes the formula and manifests of the release from `SHA256SUMS`, with the scripts of `packaging/homebrew/`, `packaging/winget/` and `packaging/scoop/`.\n5. The publish jobs run only on a real release tag, chained in the fixed order PyPI, GitHub release, tap, winget, Scoop.\n   - The GitHub release may already exist, since automerge.yml creates `v<version>`. It is completed with only the missing assets (`assets.py` with `HSCAFFOLD_ATTACHED`).\n   - PyPI skips a version already there (`packaging/pypi/index.py`).\n   - The tap, winget and Scoop jobs push with `packaging/release/push.sh`.\n6. `summary` always runs and writes the channel table and the failed jobs and steps (`packaging/release/summary.py`).\n\nKeep the style of `package-checksums.yml` and `package-pypi.yml`: a short header comment naming T9.07, REQ-T10-07 and D17, a comment above each job, and credentials only in `env` (`github.token`, the three `secrets.HSCAFFOLD_*_TOKEN`), never interpolated into a `run`.\n\nThe tests of K05 and K06 (`tests/packaging/release/workflow/`) are the contract. Do not change them (TKT-19). Changing `.github/workflows/` means the person merges the pull request.\n\nInterface (the tests and the code meet on it): File `.github/workflows/release.yml` (YAML, no Python module). Exact values unless a run is said to \"hold\" parts.\n\nTop level:\n- `name: release`\n- `on`:\n  - `push: {tags: [\"v*\"]}`\n  - `workflow_dispatch: {inputs: {dry-run: {description: \"Build and verify every channel, and publish nothing.\", type: boolean, default: true, required: false}}}`\n- `permissions: {contents: read}`\n- `concurrency: {group: \"release-${{ github.ref }}\", cancel-in-progress: false}`\n- Jobs, in this order: `plan`, `binaries`, `pypi`, `homebrew`, `winget-scoop`, `checksums`, `verify`, `manifests`, `publish-pypi`, `publish-release`, `publish-tap`, `publish-winget`, `publish-scoop`, `summary`.\n\nShared steps:\n- CHECKOUT = `{uses: actions/checkout@v5}`\n- SETUP_UV = `{uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}`\n- V = `${{ needs.plan.outputs.version }}`, TAG = `${{ needs.plan.outputs.tag }}`\n- URL = `${{ github.server_url }}/${{ github.repository }}/releases/download/${{ needs.plan.outputs.tag }}`\n- PUBLISH_IF = `needs.plan.outputs.publish == 'true'`\n\n`plan`:\n- name `Plan`, runs-on `ubuntu-latest`, timeout-minutes 5;\n- outputs `{version: \"${{ steps.plan.outputs.version }}\", tag: \"${{ steps.plan.outputs.tag }}\", publish: \"${{ steps.plan.outputs.publish }}\"}`;\n- steps: CHECKOUT, SETUP_UV, then `{name: Plan, id: plan, env: {HSCAFFOLD_DRY_RUN: \"${{ inputs.dry-run }}\"}, run: \"uv run --no-project python packaging/release/plan.py\"}`.\n\nCalls (keys exactly as listed, no `secrets`):\n- `binaries`: `{needs: plan, uses: ./.github/workflows/package-binaries.yml}`\n- `pypi`: `{needs: plan, uses: ./.github/workflows/package-pypi.yml, with: {publish: false, version: V}, permissions: {contents: read, id-token: write}}`\n- `homebrew`: `{needs: plan, uses: ./.github/workflows/package-homebrew.yml}`\n- `winget-scoop`: `{needs: plan, uses: ./.github/workflows/package-winget-scoop.yml}`\n- `checksums`: `{needs: [binaries, pypi], uses: ./.github/workflows/package-checksums.yml, permissions: {contents: read, actions: read, id-token: write, attestations: write}}`\n\n`verify`:\n- name `Verify · ${{ matrix.os }}`, needs `[plan, checksums]`, runs-on `${{ matrix.os }}`, timeout-minutes 20;\n- permissions `{contents: read}`, strategy `{fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}`, defaults `{run: {shell: bash}}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: \"serve/download/v${{ needs.plan.outputs.version }}\"}}`.\n  2. `Assets`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: \"serve/download/v${{ needs.plan.outputs.version }}\"}`, run `uv run --no-project python packaging/release/assets.py`.\n  3. `Serve`: its run holds `http.server 8766`, `--bind 127.0.0.1`, `--directory serve` and `http://127.0.0.1:8766/`, and polls for up to 30 seconds.\n  4. `Install with install.sh`: if `runner.os != 'Windows'`, env `{HSCAFFOLD_DOWNLOAD_URL: \"http://127.0.0.1:8766\", HSCAFFOLD_VERSION: V, HSCAFFOLD_INSTALL_DIR: \"${{ runner.temp }}/hscaffold-bin\"}`, run holds `sh packaging/install/install.sh`.\n  5. `Install with install.ps1`: if `runner.os == 'Windows'`, shell `pwsh`, the same env, run holds `./packaging/install/install.ps1`.\n  6. `Version`: env `{VERSION: V, HSCAFFOLD_INSTALL_DIR: \"${{ runner.temp }}/hscaffold-bin\"}`. Its run holds `--version`, `hscaffold $VERSION` and `exit 1`, and runs the installed program (`hscaffold.exe` on Windows, at the path install.ps1 installs it).\n\n`manifests`:\n- name `Manifests`, needs `[plan, checksums]`, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}`.\n  2. `Formula`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_SUMS: release/SHA256SUMS, HSCAFFOLD_RELEASE_URL: URL, HSCAFFOLD_FORMULA_FOLDER: build/release-manifests/homebrew}`, run `uv run --no-project python packaging/homebrew/formula.py`.\n  3. `winget`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_WINGET_FOLDER: build/release-manifests/winget, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/winget/manifest.py`.\n  4. `Scoop`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_SCOOP_BUCKET: build/release-manifests/scoop, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/scoop/manifest.py`.\n  5. `Upload`: uses `actions/upload-artifact@v4` with `{name: release-manifests, path: build/release-manifests, if-no-files-found: error, retention-days: 7}`.\n\n`publish-pypi`:\n- name `Publish · PyPI`, needs `[plan, verify, manifests, homebrew, winget-scoop]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;\n- environment `pypi`, permissions `{contents: read, id-token: write}`, outputs `{state: \"${{ steps.state.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: pypi-dist, path: dist}}`.\n  2. `Exists` (id `exists`): env `{HSCAFFOLD_PACKAGE_INDEX: \"https://pypi.org\", HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/pypi/index.py`.\n  3. `Publish`: if `steps.exists.outputs.exists == 'false'`, uses `pypa/gh-action-pypi-publish@release/v1` with `{packages-dir: dist}`.\n  4. `State` (id `state`): env `{EXISTS: \"${{ steps.exists.outputs.exists }}\"}`, run holds `state=already-published`, `state=published` and `GITHUB_OUTPUT`.\n\n`publish-release`:\n- name `Publish · GitHub release`, needs `[plan, publish-pypi]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;\n- permissions `{contents: write}`, outputs `{state: \"${{ steps.release.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then download `release-checksums` to `release`.\n  2. `Release` (id `release`): env `{GH_TOKEN: \"${{ github.token }}\", TAG: TAG, HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: release, HSCAFFOLD_ATTACHED: attached.txt}`.\n  3. The run of `Release` holds `gh release view \"$TAG\"`, `gh release create \"$TAG\"`, `--verify-tag`, `docs/releases/$TAG/RELEASE_NOTES.md`, `--json assets`, `> attached.txt`, `packaging/release/assets.py`, `gh release upload \"$TAG\"`, `state=published`, `state=already-published` and `GITHUB_OUTPUT`.\n\n`publish-tap`, `publish-winget` and `publish-scoop`:\n- names `Publish · Homebrew tap`, `Publish · winget` and `Publish · Scoop`;\n- needs `[plan, publish-release]`, `[plan, publish-tap]` and `[plan, publish-winget]`;\n- each has if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}` and outputs `{state: \"${{ steps.push.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, then `{uses: actions/download-artifact@v4, with: {name: release-manifests, path: build/release-manifests}}`.\n  2. `Push` (id `push`): run `bash packaging/release/push.sh`, env `{REPOSITORY, TOKEN, VERSION: V, SOURCE, TARGET}`, where:\n     - tap: `REPOSITORY: \"${{ vars.HSCAFFOLD_TAP_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_TAP_TOKEN }}\"`, `SOURCE: build/release-manifests/homebrew`, `TARGET: Formula`;\n     - winget: `REPOSITORY: \"${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_WINGET_TOKEN }}\"`, `SOURCE: build/release-manifests/winget`, `TARGET: \"manifests/g/Gpbcom/HarnessScaffold/${{ needs.plan.outputs.version }}\"`;\n     - scoop: `REPOSITORY: \"${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_SCOOP_TOKEN }}\"`, `SOURCE: build/release-manifests/scoop`, `TARGET: bucket`.\n- These three TOKEN entries are the only `secrets.` references of the file.\n\n`summary`:\n- name `Summary`, needs all 13 other jobs in the job order above, if `always()`, runs-on `ubuntu-latest`, timeout-minutes 5, permissions `{contents: read, actions: read}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV.\n  2. `Jobs`: env `{GH_TOKEN: \"${{ github.token }}\"}`. Its run holds `gh api --paginate`, `actions/runs/$GITHUB_RUN_ID/attempts/$GITHUB_RUN_ATTEMPT/jobs` and `jobs.jsonl`, and writes one compact JSON object per job line with `name`, `conclusion` and `steps` (`name`, `conclusion`).\n  3. `Summary`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_PUBLISH: \"${{ needs.plan.outputs.publish }}\", HSCAFFOLD_TAP_REPOSITORY: \"${{ vars.HSCAFFOLD_TAP_REPOSITORY }}\", HSCAFFOLD_WINGET_REPOSITORY: \"${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}\", HSCAFFOLD_SCOOP_REPOSITORY: \"${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}\", HSCAFFOLD_NEEDS: \"${{ toJSON(needs) }}\", HSCAFFOLD_RUN_JOBS: jobs.jsonl}`, run `uv run --no-project python packaging/release/summary.py`.\n\nRules over the whole file:\n- no `secrets: inherit`;\n- no `${{ secrets.` inside any `run`;\n- no `set -x`;\n- no `codesign`, `notarytool`, `signtool` or `Set-AuthenticodeSignature`;\n- only `pypi`, `checksums` and `publish-pypi` hold `id-token: write`, and only `publish-release` holds `contents: write`;\n- every job without `uses` has `timeout-minutes`.",
    "done_when": "`uv run pytest tests/packaging/release/workflow -n 2` passes, and the file loads with `python3 -c \"import yaml,sys; yaml.safe_load(open('.github/workflows/release.yml', encoding='utf-8'))\"`.",
    "interface": "File `.github/workflows/release.yml` (YAML, no Python module). Exact values unless a run is said to \"hold\" parts.\n\nTop level:\n- `name: release`\n- `on`:\n  - `push: {tags: [\"v*\"]}`\n  - `workflow_dispatch: {inputs: {dry-run: {description: \"Build and verify every channel, and publish nothing.\", type: boolean, default: true, required: false}}}`\n- `permissions: {contents: read}`\n- `concurrency: {group: \"release-${{ github.ref }}\", cancel-in-progress: false}`\n- Jobs, in this order: `plan`, `binaries`, `pypi`, `homebrew`, `winget-scoop`, `checksums`, `verify`, `manifests`, `publish-pypi`, `publish-release`, `publish-tap`, `publish-winget`, `publish-scoop`, `summary`.\n\nShared steps:\n- CHECKOUT = `{uses: actions/checkout@v5}`\n- SETUP_UV = `{uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}`\n- V = `${{ needs.plan.outputs.version }}`, TAG = `${{ needs.plan.outputs.tag }}`\n- URL = `${{ github.server_url }}/${{ github.repository }}/releases/download/${{ needs.plan.outputs.tag }}`\n- PUBLISH_IF = `needs.plan.outputs.publish == 'true'`\n\n`plan`:\n- name `Plan`, runs-on `ubuntu-latest`, timeout-minutes 5;\n- outputs `{version: \"${{ steps.plan.outputs.version }}\", tag: \"${{ steps.plan.outputs.tag }}\", publish: \"${{ steps.plan.outputs.publish }}\"}`;\n- steps: CHECKOUT, SETUP_UV, then `{name: Plan, id: plan, env: {HSCAFFOLD_DRY_RUN: \"${{ inputs.dry-run }}\"}, run: \"uv run --no-project python packaging/release/plan.py\"}`.\n\nCalls (keys exactly as listed, no `secrets`):\n- `binaries`: `{needs: plan, uses: ./.github/workflows/package-binaries.yml}`\n- `pypi`: `{needs: plan, uses: ./.github/workflows/package-pypi.yml, with: {publish: false, version: V}, permissions: {contents: read, id-token: write}}`\n- `homebrew`: `{needs: plan, uses: ./.github/workflows/package-homebrew.yml}`\n- `winget-scoop`: `{needs: plan, uses: ./.github/workflows/package-winget-scoop.yml}`\n- `checksums`: `{needs: [binaries, pypi], uses: ./.github/workflows/package-checksums.yml, permissions: {contents: read, actions: read, id-token: write, attestations: write}}`\n\n`verify`:\n- name `Verify · ${{ matrix.os }}`, needs `[plan, checksums]`, runs-on `${{ matrix.os }}`, timeout-minutes 20;\n- permissions `{contents: read}`, strategy `{fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}`, defaults `{run: {shell: bash}}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: \"serve/download/v${{ needs.plan.outputs.version }}\"}}`.\n  2. `Assets`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: \"serve/download/v${{ needs.plan.outputs.version }}\"}`, run `uv run --no-project python packaging/release/assets.py`.\n  3. `Serve`: its run holds `http.server 8766`, `--bind 127.0.0.1`, `--directory serve` and `http://127.0.0.1:8766/`, and polls for up to 30 seconds.\n  4. `Install with install.sh`: if `runner.os != 'Windows'`, env `{HSCAFFOLD_DOWNLOAD_URL: \"http://127.0.0.1:8766\", HSCAFFOLD_VERSION: V, HSCAFFOLD_INSTALL_DIR: \"${{ runner.temp }}/hscaffold-bin\"}`, run holds `sh packaging/install/install.sh`.\n  5. `Install with install.ps1`: if `runner.os == 'Windows'`, shell `pwsh`, the same env, run holds `./packaging/install/install.ps1`.\n  6. `Version`: env `{VERSION: V, HSCAFFOLD_INSTALL_DIR: \"${{ runner.temp }}/hscaffold-bin\"}`. Its run holds `--version`, `hscaffold $VERSION` and `exit 1`, and runs the installed program (`hscaffold.exe` on Windows, at the path install.ps1 installs it).\n\n`manifests`:\n- name `Manifests`, needs `[plan, checksums]`, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}`.\n  2. `Formula`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_SUMS: release/SHA256SUMS, HSCAFFOLD_RELEASE_URL: URL, HSCAFFOLD_FORMULA_FOLDER: build/release-manifests/homebrew}`, run `uv run --no-project python packaging/homebrew/formula.py`.\n  3. `winget`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_WINGET_FOLDER: build/release-manifests/winget, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/winget/manifest.py`.\n  4. `Scoop`: env `{HSCAFFOLD_ARCHIVE_FOLDER: release, HSCAFFOLD_ARCHIVE_BASE_URL: URL, HSCAFFOLD_SCOOP_BUCKET: build/release-manifests/scoop, HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/scoop/manifest.py`.\n  5. `Upload`: uses `actions/upload-artifact@v4` with `{name: release-manifests, path: build/release-manifests, if-no-files-found: error, retention-days: 7}`.\n\n`publish-pypi`:\n- name `Publish · PyPI`, needs `[plan, verify, manifests, homebrew, winget-scoop]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;\n- environment `pypi`, permissions `{contents: read, id-token: write}`, outputs `{state: \"${{ steps.state.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then `{uses: actions/download-artifact@v4, with: {name: pypi-dist, path: dist}}`.\n  2. `Exists` (id `exists`): env `{HSCAFFOLD_PACKAGE_INDEX: \"https://pypi.org\", HSCAFFOLD_RELEASE_VERSION: V}`, run `uv run --no-project python packaging/pypi/index.py`.\n  3. `Publish`: if `steps.exists.outputs.exists == 'false'`, uses `pypa/gh-action-pypi-publish@release/v1` with `{packages-dir: dist}`.\n  4. `State` (id `state`): env `{EXISTS: \"${{ steps.exists.outputs.exists }}\"}`, run holds `state=already-published`, `state=published` and `GITHUB_OUTPUT`.\n\n`publish-release`:\n- name `Publish · GitHub release`, needs `[plan, publish-pypi]`, if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 15;\n- permissions `{contents: write}`, outputs `{state: \"${{ steps.release.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV, then download `release-checksums` to `release`.\n  2. `Release` (id `release`): env `{GH_TOKEN: \"${{ github.token }}\", TAG: TAG, HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_RELEASE_FOLDER: release, HSCAFFOLD_ATTACHED: attached.txt}`.\n  3. The run of `Release` holds `gh release view \"$TAG\"`, `gh release create \"$TAG\"`, `--verify-tag`, `docs/releases/$TAG/RELEASE_NOTES.md`, `--json assets`, `> attached.txt`, `packaging/release/assets.py`, `gh release upload \"$TAG\"`, `state=published`, `state=already-published` and `GITHUB_OUTPUT`.\n\n`publish-tap`, `publish-winget` and `publish-scoop`:\n- names `Publish · Homebrew tap`, `Publish · winget` and `Publish · Scoop`;\n- needs `[plan, publish-release]`, `[plan, publish-tap]` and `[plan, publish-winget]`;\n- each has if PUBLISH_IF, runs-on `ubuntu-latest`, timeout-minutes 10, permissions `{contents: read}` and outputs `{state: \"${{ steps.push.outputs.state }}\"}`.\n- Steps:\n  1. CHECKOUT, then `{uses: actions/download-artifact@v4, with: {name: release-manifests, path: build/release-manifests}}`.\n  2. `Push` (id `push`): run `bash packaging/release/push.sh`, env `{REPOSITORY, TOKEN, VERSION: V, SOURCE, TARGET}`, where:\n     - tap: `REPOSITORY: \"${{ vars.HSCAFFOLD_TAP_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_TAP_TOKEN }}\"`, `SOURCE: build/release-manifests/homebrew`, `TARGET: Formula`;\n     - winget: `REPOSITORY: \"${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_WINGET_TOKEN }}\"`, `SOURCE: build/release-manifests/winget`, `TARGET: \"manifests/g/Gpbcom/HarnessScaffold/${{ needs.plan.outputs.version }}\"`;\n     - scoop: `REPOSITORY: \"${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}\"`, `TOKEN: \"${{ secrets.HSCAFFOLD_SCOOP_TOKEN }}\"`, `SOURCE: build/release-manifests/scoop`, `TARGET: bucket`.\n- These three TOKEN entries are the only `secrets.` references of the file.\n\n`summary`:\n- name `Summary`, needs all 13 other jobs in the job order above, if `always()`, runs-on `ubuntu-latest`, timeout-minutes 5, permissions `{contents: read, actions: read}`.\n- Steps:\n  1. CHECKOUT, SETUP_UV.\n  2. `Jobs`: env `{GH_TOKEN: \"${{ github.token }}\"}`. Its run holds `gh api --paginate`, `actions/runs/$GITHUB_RUN_ID/attempts/$GITHUB_RUN_ATTEMPT/jobs` and `jobs.jsonl`, and writes one compact JSON object per job line with `name`, `conclusion` and `steps` (`name`, `conclusion`).\n  3. `Summary`: env `{HSCAFFOLD_RELEASE_VERSION: V, HSCAFFOLD_PUBLISH: \"${{ needs.plan.outputs.publish }}\", HSCAFFOLD_TAP_REPOSITORY: \"${{ vars.HSCAFFOLD_TAP_REPOSITORY }}\", HSCAFFOLD_WINGET_REPOSITORY: \"${{ vars.HSCAFFOLD_WINGET_REPOSITORY }}\", HSCAFFOLD_SCOOP_REPOSITORY: \"${{ vars.HSCAFFOLD_SCOOP_REPOSITORY }}\", HSCAFFOLD_NEEDS: \"${{ toJSON(needs) }}\", HSCAFFOLD_RUN_JOBS: jobs.jsonl}`, run `uv run --no-project python packaging/release/summary.py`.\n\nRules over the whole file:\n- no `secrets: inherit`;\n- no `${{ secrets.` inside any `run`;\n- no `set -x`;\n- no `codesign`, `notarytool`, `signtool` or `Set-AuthenticodeSignature`;\n- only `pypi`, `checksums` and `publish-pypi` hold `id-token: write`, and only `publish-release` holds `contents: write`;\n- every job without `uses` has `timeout-minutes`.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Update the README of .github/workflows/ for the release pipeline",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K13"
    ],
    "files": [
      ".github/workflows/README.md"
    ],
    "brief": "Update `.github/workflows/README.md` for `release.yml` and the packaging workflows that are now callable. Keep the shape the `readme` skill gives (`.claude/skills/readme/`) and draw no graph (TKT-29).\n\nWhat to change:\n- Replace the status notes and the \"Proposed for P9\" and \"still to come (T9.07)\" lines that this ticket fulfils.\n- Count the workflows again.\n- Add a row for `release.yml` to the workflow table, and add rows to the delivers table: REQ-T10-07, REQ-T10-06, REQ-T08-03, REQ-T01-03 and D17.\n- Add business-logic bullets:\n  - one tag, or a dry run by hand, builds and verifies everything;\n  - only a `v<x.y.z>` tag equal to the project version publishes;\n  - the fixed order PyPI, GitHub release, tap, winget, Scoop;\n  - nothing is published twice, and a half-published release is completed;\n  - credentials come from the secret store only;\n  - tap, winget and Scoop are published only when their repository variable and token secret are set;\n  - no platform signing while Q4 is open.\n- Add `release.yml` to the Mermaid diagram, replacing the dotted \"to come\" node.\n- Add a \"How it works\" section for `release.yml`, job by job, as the other workflows have.\n- Note the `workflow_call` triggers added to `package-binaries.yml` and `package-homebrew.yml`, and the `version` input of `package-pypi.yml`.\n- Add the variables and secrets table rows: `HSCAFFOLD_TAP_REPOSITORY`, `HSCAFFOLD_WINGET_REPOSITORY`, `HSCAFFOLD_SCOOP_REPOSITORY` (repository variables), `HSCAFFOLD_TAP_TOKEN`, `HSCAFFOLD_WINGET_TOKEN`, `HSCAFFOLD_SCOOP_TOKEN` (secrets), environment `pypi` for `release.yml`, and `HSCAFFOLD_DRY_RUN`, `HSCAFFOLD_ATTACHED`, `HSCAFFOLD_NEEDS`, `HSCAFFOLD_RUN_JOBS`, `HSCAFFOLD_PUBLISH`.\n- Usage: a dry run by hand (`gh workflow run release.yml -f dry-run=true`), a release by tag, and a re-run on the same tag.\n- Testing: `uv run pytest tests/packaging/release -n 2`.\n- Add a note that PyPI's trusted publisher must name `release.yml` with the environment `pypi`.\n\nRead the final `release.yml` and the three changed workflows. Write only what they do.\n\nSpecifications to link:\n- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- REQ-T10-06: docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D17: docs/specs/06-decisions/distribution/d17-install-channels.md\n- UC-F6-06: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md\n- Q4: docs/specs/07-questions/q4-code-signing-of-the-binaries.md\n\nBritish English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Update the README of packaging/ for the release scripts",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09",
      "K10",
      "K11"
    ],
    "files": [
      "packaging/README.md"
    ],
    "brief": "Update `packaging/README.md` for the new folder `packaging/release/`, which holds four scripts:\n- `plan.py`: is this a release tag, which version, does the run publish;\n- `assets.py`: is the list of files of a version complete, and which files is the GitHub release still missing;\n- `summary.py`: the channel table and the failures at the end of the pipeline;\n- `push.sh`: the idempotent push of the formula and manifests to their destination repository.\n\nKeep the shape the `readme` skill gives (`.claude/skills/readme/`) and draw no graph (TKT-29). Add the folder to the Structure tree, the scripts' environment variables and exit codes to the usage, their tests (`tests/packaging/release/`) to Testing, the pipeline to the Mermaid diagram, and the specifications to the delivers table.\n\nRead the final scripts and write only what they do. Specifications to link:\n- REQ-T10-07: docs/specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D17: docs/specs/06-decisions/distribution/d17-install-channels.md\n\nBritish English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder packaging` prints nothing.",
    "interface": "",
    "wave": 3
  }
]
```

</details>

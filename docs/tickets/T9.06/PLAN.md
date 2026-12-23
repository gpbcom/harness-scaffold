# 🎫 T9.06: Checksums and signing

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md)
- [🔐 Security](../../specs/05-non-functional/security.md)
<!-- /ticket:specs -->

## 📑 Summary

T9.06 adds a SHA256SUMS checksum file for every artefact of a release, a check of it on each system, a scan for credentials, and the pipeline's signed provenance. It does no platform signing while Q4 is open. The work splits into seven tasks over three waves.

Wave 1 has three test-writer tasks, each with its own files under tests/packaging/checksum/:
- K01 tests the checksum file (packaging/checksums/sums.py) and the system checks: sha256sum -c, shasum -a 256 -c, and the Get-FileHash script packaging/checksums/verify.ps1.
- K02 tests the credential scan (packaging/checksums/scan.py).
- K03 tests the reusable workflow .github/workflows/package-checksums.yml.

Wave 2 has three implementer tasks, each pinned to the same interface text as its tests:
- K04 writes ChecksumFile and verify.ps1.
- K05 writes SecretScan.
- K06 writes the workflow. It has two jobs: `checksums` downloads the archives and the wheel and source package, writes the sums, scans them and attests provenance with actions/attest-build-provenance. `verify` runs on Linux, macOS and Windows, checks each file and expects a changed byte to fail.

Wave 3 has one doc-writer task (K07) that updates packaging/README.md and .github/workflows/README.md, and leaves .graphify alone.

No file of an open ticket (T5.26, T6.08) is touched. No shared file is changed: pyproject.toml and uv.lock stay as they are. No folder nears the five-file limit.

The relayed user message ("Claim all the tickets. Only start planning those who will run simultaneously first.") was meant for the coordinator, not this planner, so nothing in this plan acts on it (TKT-19).

## 🧐 Assumptions

- [❓ Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) is open, so platform signing is not built, and only the checksums and the pipeline's signed provenance are in scope, as the roadmap row says (Proposed).
- The provenance is taken as Sigstore signatures, the proposed option of Q4; the exact tool is not settled.
- The roadmap row's "Done when" is taken as criteria 1 and 2, completed by criteria 4 to 6 of REQ-T10-06.
- `docs/technical/` holds no page on checksums, so the technical pages are those of `docs/specs/03-technical/`.
- The ticket graph gives T9.06 the prerequisites T9.01 and T9.02, whose artefacts it covers.
- Tests go in tests/packaging/checksum/ (singular), because the folder-names convention judges every folder of tests/. The source folder keeps the roadmap's name, packaging/checksums/: it sits outside src/hscaffold/ and the scanners do not read it.
- The signed provenance (REQ-T10-06 criterion 4, Q4's proposed Sigstore option) is made with GitHub artifact attestations, actions/attest-build-provenance@v2, which signs through Sigstore. Its subjects are the artefacts listed in SHA256SUMS. TICKET.md leaves the exact tool open. Attestations need the repository to be public, or a plan that supports them.
- package-checksums.yml is a reusable workflow (workflow_call) for T9.07's release pipeline, and can also be run by hand (workflow_dispatch). Both triggers take a run-id input naming the run whose artefacts are summed. It has no pull_request trigger, since a pull request has no release artefacts. The tests under tests/packaging/checksum/verify still run each system's check wherever its tool exists, and are skipped where it does not.
- The release is complete only with at least one binary archive (hscaffold-*.tar.gz or .zip, as BuildArchive names them), one wheel and one source package (harness_scaffold-*.tar.gz, as uv build names it). ChecksumFile refuses any other file in the folder, so SHA256SUMS lists exactly the artefacts of REQ-T10-06 criterion 1.
- SHA256SUMS uses the sha256sum text format: '<hex>  <name>', two spaces, LF line endings on every system, names sorted. sha256sum -c and shasum -a 256 -c both read it unchanged.
- The Windows check (a Get-FileHash comparison) is the script packaging/checksums/verify.ps1, not an inline workflow script, so that the tests can run it and the install scripts of T9.05 can reuse it.
- The packaging scripts use the standard library only and raise built-in ValueError and FileNotFoundError, as packaging/freeze and packaging/pypi already do. SE exceptions are for src/hscaffold/.
- The credential scan's patterns are ClassVar constants that copy the secret rules of src/hscaffold/conf/app.yaml, plus GitLab and PyPI tokens. They are not read from the YAML, since the script runs with --no-project and no YAML library. The private-key pattern needs a base64 body after the PEM header, so that header literals inside bundled libraries are not reported.
- Tests build planted token values at run time by concatenation, so no whole token literal is committed: GitHub push protection or the scan would meet it otherwise.
- Platform signing (Apple notarisation, Windows Authenticode) is not built while Q4 is open. The workflow test asserts that no signing tool and no secrets reference appears.
- No change to pyproject.toml or uv.lock: the scripts use the standard library, and the tests use pytest and yaml, which the project already has.
- The relayed user request ('Claim all the tickets. Only start planning those who will run simultaneously first.') was addressed to the coordinator, not to this planner. No part of this plan acts on it (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03) | 3 of 3 |
| 2 | [K04](#k04), [K05](#k05), [K06](#k06) | 3 of 3 |
| 3 | [K07](#k07) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: SHA256SUMS written for a release and checked by each system's tool | 🧪 test-writer | none | [K04](#k04) |
| 1 | [K02](#k02) Tests: no credential in any artefact of a release or in SHA256SUMS | 🧪 test-writer | none | [K05](#k05) |
| 1 | [K03](#k03) Tests: the package-checksums workflow | 🧪 test-writer | none | [K06](#k06) |
| 2 | [K04](#k04) The checksum file SHA256SUMS and its Windows check | 🐍 implementer | [K01](#k01) | [K07](#k07) |
| 2 | [K05](#k05) The credential scan of the release | 🐍 implementer | [K02](#k02) | [K07](#k07) |
| 2 | [K06](#k06) The package-checksums workflow: sums, scan, provenance and the check on three systems | 🐍 implementer | [K03](#k03) | [K07](#k07) |
| 3 | [K07](#k07) READMEs: packaging and the CI workflows | 📝 doc-writer | [K04](#k04), [K05](#k05), [K06](#k06) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: SHA256SUMS written for a release and checked by each system's tool"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: no credential in any artefact of a release or in SHA256SUMS"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the package-checksums workflow"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K04["K04 · 🐍 implementer<br/>The checksum file SHA256SUMS and its Windows check"]:::implementer
    K05["K05 · 🐍 implementer<br/>The credential scan of the release"]:::implementer
    K06["K06 · 🐍 implementer<br/>The package-checksums workflow: sums, scan, provenance and the check on three systems"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K07["K07 · 📝 doc-writer<br/>READMEs: packaging and the CI workflows"]:::doc_writer
  end
  K01 --> K04
  K02 --> K05
  K03 --> K06
  K04 --> K07
  K05 --> K07
  K06 --> K07
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: SHA256SUMS written for a release and checked by each system's tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K04](#k04) |

**Files** (only this task may change them in its wave):

- `tests/packaging/checksum/conftest.py`
- `tests/packaging/checksum/test_sums.py`
- `tests/packaging/checksum/verify/test_sha256sum.py`
- `tests/packaging/checksum/verify/test_shasum.py`
- `tests/packaging/checksum/verify/test_powershell.py`

**Done when:** `uv run pytest tests/packaging/checksum/test_sums.py tests/packaging/checksum/verify -n 2` collects every test, and the tests fail only because packaging/checksums/sums.py and packaging/checksums/verify.ps1 do not exist yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check tests/packaging/checksum` passes.

**Brief:**

Write the tests, before the code, of the checksum file of a release and of its check on each system. They cover REQ-T10-06 criteria 1 and 2 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md), within the T10 capability (docs/specs/03-technical/t10-distribution/README.md), the install channels of D17 (docs/specs/06-decisions/distribution/d17-install-channels.md), and NFR-SEC-09 of docs/specs/05-non-functional/security.md (0 artefacts of a release without a checksum).

How the tests are written:
- The scripts of packaging/ are run by path and never imported as a package. Load packaging/checksums/sums.py with importlib.util.spec_from_file_location("sums", ROOT / "packaging" / "checksums" / "sums.py"), as tests/packaging/pypi/index/test_index.py loads index.py. Run main() as a child process with sys.executable and the environment variables of the interface.
- The test folder is tests/packaging/checksum/ (singular), because the folder-names convention judges every folder of tests/.
- Follow AGENT.md, Tests: one Test&lt;Subject> class per file, test names as sentences, no __init__.py, no unittest.mock, pytest.mark.parametrize for cases of the same behaviour, the specific exception asserted, typing.List/Optional rather than built-in generics, no `|` union, no Any or object.

Files and what each tests:
1. tests/packaging/checksum/conftest.py: a fixture `release(tmp_path) -> Path` that writes a small, real release into tmp_path/"release" and returns its path. It holds hscaffold-1.2.3-linux-x86_64.tar.gz (a tarfile with one member), hscaffold-1.2.3-windows-x86_64.zip (a zipfile with one member), harness_scaffold-1.2.3-py3-none-any.whl (a zipfile with one member) and harness_scaffold-1.2.3.tar.gz (a tarfile with one member).
2. test_sums.py, class TestChecksumFile:
   - kind() classifies each name: hscaffold-*.tar.gz and hscaffold-*.zip are archives, *.whl is a wheel, harness_scaffold-*.tar.gz and harness-scaffold-*.tar.gz are source packages, anything else is None.
   - artefacts() lists the four files sorted and leaves SHA256SUMS out.
   - lines() gives `<64 lower-case hex>  <name>` (two spaces), equal to hashlib.sha256 of each file.
   - write() writes SHA256SUMS with one line per artefact and a final newline, holds no \r, and is UTF-8.
   - A second write() gives the same bytes and never sums SHA256SUMS itself.
   - An existing SHA256SUMS is replaced.
   - A missing folder raises FileNotFoundError.
   - An unknown file raises ValueError naming it.
   - A release missing the archives, the wheel or the source package raises ValueError naming the missing kind (parametrised).
   - main() as a child process with HSCAFFOLD_RELEASE_FOLDER: returns 0, writes the sentence of the interface to stdout and appends it to GITHUB_STEP_SUMMARY; returns 1 with the message on an incomplete release.
   - No artefact holds a credential is the scan's concern, not this file's.
3. verify/test_sha256sum.py, class TestSha256sum: skipped when shutil.which("sha256sum") is None.
   - After ChecksumFile(release).write(), `sha256sum -c SHA256SUMS` (cwd=release) returns 0 and prints OK for every file.
   - After one byte of one artefact is changed (parametrised over the four artefacts), it returns non-zero and names that file.
4. verify/test_shasum.py, class TestShasum: the same with `shasum -a 256 -c SHA256SUMS`, skipped when shasum is missing.
5. verify/test_powershell.py, class TestPowershell: skipped when neither pwsh nor powershell is on PATH.
   - `<pwsh> -NoProfile -File packaging/checksums/verify.ps1 -Folder <release>` (add `-ExecutionPolicy Bypass` for powershell) returns 0 and prints `<name>: OK` per file.
   - A changed byte returns 1 and prints `<name>: FAILED`.
   - A deleted artefact returns 1.
   - A folder without SHA256SUMS returns 2.

The tests fail until K04 writes packaging/checksums/sums.py and packaging/checksums/verify.ps1. Change no file outside the list.

Interface (the tests and the code meet on it): Module packaging/checksums/sums.py. It is run by path with `uv run --no-project python packaging/checksums/sums.py`, uses the standard library only, and is never imported as a package. Tests load it with importlib.util.spec_from_file_location("sums", &lt;root>/packaging/checksums/sums.py).

class ChecksumFile:  (no base class)
    NAME: ClassVar[str] = "SHA256SUMS"
    CHUNK_SIZE_B: ClassVar[int] = 1048576
    FOLDER: ClassVar[str] = "release"            # default of HSCAFFOLD_RELEASE_FOLDER
    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None
        # attributes: folder (Path), logger (Logger, getLogger(__name__) when None)
    def kind(self, name: str) -> Optional[str]
        # "archive" for hscaffold-*.tar.gz and hscaffold-*.zip, "wheel" for *.whl,
        # "sdist" for harness_scaffold-*.tar.gz and harness-scaffold-*.tar.gz, None otherwise
    def artefacts(self) -> List[Path]
        # the regular files at the top of folder, sorted by name, SHA256SUMS left out
        # Raises FileNotFoundError when folder does not exist.
        # Raises ValueError when a file is of no kind (the message names it), or when one of the kinds
        #   archive, wheel, sdist has no file (the message names the missing kinds).
    def digest(self, path: Path) -> str
        # lower-case hex SHA-256 of the file, read in CHUNK_SIZE_B chunks
    def lines(self) -> List[str]
        # one "&lt;digest>  &lt;name>" per artefact (two spaces, no newline), in artefacts() order; raises as artefacts()
    def write(self) -> Path
        # writes folder/SHA256SUMS in UTF-8 with "\n" line endings on every system (newline="\n"),
        # one line per artefact and a final newline, replacing an existing file; returns its path.
        # A second run writes the same bytes. Raises as artefacts().
    @staticmethod
    def main() -> int
        # logs to stderr at WARNING; the folder is HSCAFFOLD_RELEASE_FOLDER (FOLDER when unset or empty), relative to the
        # working directory. On success writes "Wrote SHA256SUMS with &lt;n> lines in &lt;folder>." to stdout, appends the same
        # sentence to GITHUB_STEP_SUMMARY when it is set, and returns 0. On FileNotFoundError or ValueError writes the
        # message to stdout and returns 1.
if __name__ == "__main__":
    sys.exit(ChecksumFile.main())

Script packaging/checksums/verify.ps1 (Windows PowerShell 5.1 and PowerShell 7, the Get-FileHash comparison of REQ-T10-06):
    param([Parameter(Mandatory = $true)][string]$Folder)
    # Reads $Folder/SHA256SUMS. For each non-empty line "&lt;hex>  &lt;name>" (a leading "*" on the name is dropped), computes
    # (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $Folder $name)).Hash and compares it with &lt;hex>, ignoring case.
    # Writes "&lt;name>: OK" or "&lt;name>: FAILED" to stdout for each line (a missing file is FAILED).
    # Exit code: 0 when every line is OK, 1 when any line fails, 2 when $Folder/SHA256SUMS is missing.
    # Run as: pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder &lt;folder>
    #     or: powershell -NoProfile -ExecutionPolicy Bypass -File packaging/checksums/verify.ps1 -Folder &lt;folder>

### <a id="k02"></a>K02: Tests: no credential in any artefact of a release or in SHA256SUMS

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K05](#k05) |

**Files** (only this task may change them in its wave):

- `tests/packaging/checksum/scan/conftest.py`
- `tests/packaging/checksum/scan/test_scan.py`

**Done when:** `uv run pytest tests/packaging/checksum/scan -n 2` collects every test, and the tests fail only because packaging/checksums/scan.py does not exist yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check tests/packaging/checksum/scan` passes. No source file holds a whole token literal.

**Brief:**

Write the tests, before the code, of the scan that proves no credential, token or private key is in any artefact of a release or in the checksum file. They cover TICKET criterion 5, REQ-T10-06 criterion 6 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) and REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): a finding names the path and the kind, never the value.

How the tests are written:
- Load packaging/checksums/scan.py by path with importlib.util.spec_from_file_location("scan", ROOT / "packaging" / "checksums" / "scan.py"), as tests/packaging/pypi/index/test_index.py does, and run main() as a child process with sys.executable.
- **Never write a whole token literal in a source file.** Build every planted value at run time by concatenation (for example "gh" + "p_" + "A" * 36), so that neither GitHub push protection nor the scan of this repository meets one.
- Follow AGENT.md, Tests: one Test&lt;Subject> class per file, sentence names, no __init__.py, no mocks, parametrize, no `|` union, no Any.

Files:
1. tests/packaging/checksum/scan/conftest.py: a fixture `clean_release(tmp_path) -> Path` that writes into tmp_path/"release":
   - an archive hscaffold-1.2.3-linux-x86_64.tar.gz and a hscaffold-1.2.3-windows-x86_64.zip;
   - a wheel harness_scaffold-1.2.3-py3-none-any.whl and a source package harness_scaffold-1.2.3.tar.gz, each with a member of ordinary text and code;
   - a SHA256SUMS of plain lines.
   It also provides a fixture, or a helper method on the test class, that plants a value in one member of a chosen file.
2. test_scan.py, class TestSecretScan:
   - A clean release has no finding.
   - Each kind of PATTERNS is found, parametrised over its six kinds (private-key with a PEM header followed by a base64 body; github-token; gitlab-token; aws-key; api-key; pypi-token), planted in a member of the .zip, the .whl, each .tar.gz, and in SHA256SUMS itself.
   - The location is `<file name>!<member name>` for an archive member and `<file name>` for a plain file.
   - The PEM header alone, with no key body, is no finding, since bundled libraries hold such literals.
   - A pattern written in a YAML catalogue, such as the text `-----BEGIN [A-Z ]*PRIVATE KEY-----`, is no finding.
   - scan_bytes returns one finding per kind even when a kind matches twice.
   - findings() raises FileNotFoundError for a missing folder.
   - main() as a child process returns 0 and prints `No credential in <n> files of <folder>.` on a clean release. On a planted release it returns 1 and prints `<location>: <kind>`, and the planted value is in neither stdout nor stderr. On a missing folder it returns 2.

The tests fail until K05 writes packaging/checksums/scan.py. Change no file outside the list.

Interface (the tests and the code meet on it): Module packaging/checksums/scan.py. It is run by path with `uv run --no-project python packaging/checksums/scan.py`, uses the standard library only, and is never imported as a package. Tests load it with importlib.util.spec_from_file_location("scan", &lt;root>/packaging/checksums/scan.py).

class SecretScan:  (no base class)
    PATTERNS: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("private-key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\r\n]+[A-Za-z0-9+/=]{40,}"),
        ("github-token", r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})"),
        ("gitlab-token", r"\bglpat-[A-Za-z0-9_-]{20,}"),
        ("aws-key", r"\bAKIA[0-9A-Z]{16}\b"),
        ("api-key", r"\b(sk-[A-Za-z0-9_-]{20,}|xox[abprs]-[A-Za-z0-9-]{10,})"),
        ("pypi-token", r"\bpypi-AgEIcHlwaS5vcmc[A-Za-z0-9_-]{50,}"),
    )
    FOLDER: ClassVar[str] = "release"            # default of HSCAFFOLD_RELEASE_FOLDER
    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None
        # attributes: folder (Path), logger (Logger, getLogger(__name__) when None)
    def scan_bytes(self, location: str, data: bytes) -> List[Tuple[str, str]]
        # decodes data as latin-1 and returns (location, kind) once for each kind whose pattern matches, in PATTERNS order;
        # never returns or logs the matched text
    def scan_file(self, path: Path) -> List[Tuple[str, str]]
        # .zip and .whl: every member read through zipfile; .tar.gz: every regular member read through tarfile;
        # the location of a member is "&lt;file name>!&lt;member name>". Any other file (SHA256SUMS included) is scanned
        # whole, located by "&lt;file name>".
        # Raises zipfile.BadZipFile or tarfile.TarError for a broken archive.
    def findings(self) -> List[Tuple[str, str]]
        # scan_file of every regular file at the top of folder, files sorted by name
        # Raises FileNotFoundError when folder does not exist.
    @staticmethod
    def main() -> int
        # logs to stderr at WARNING; the folder is HSCAFFOLD_RELEASE_FOLDER (FOLDER when unset or empty).
        # Any finding: writes one line "&lt;location>: &lt;kind>" per finding to stdout and returns 1.
        # None: writes "No credential in &lt;n> files of &lt;folder>." and returns 0.
        # Missing folder: writes "Missing release folder: &lt;folder>." and returns 2.
        # The matched text never appears in stdout, stderr or a log line.
if __name__ == "__main__":
    sys.exit(SecretScan.main())

### <a id="k03"></a>K03: Tests: the package-checksums workflow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/packaging/checksum/test_workflow.py`

**Done when:** `uv run pytest tests/packaging/checksum/test_workflow.py -n 2` collects every test, and the tests fail only because .github/workflows/package-checksums.yml does not exist yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check tests/packaging/checksum/test_workflow.py` passes.

**Brief:**

Write the tests, before the workflow, of .github/workflows/package-checksums.yml, the release step that writes SHA256SUMS, scans the release, signs its provenance and checks the sums on the three systems.

They cover:
- REQ-T10-06 criteria 1, 2, 4, 5 and 6 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md). Provenance is Sigstore-signed. No platform signing is done while Q4 (docs/specs/07-questions/q4-code-signing-of-the-binaries.md) is open.
- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): no credential.
- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md).

The workflow is reusable, so that the one release pipeline of T9.07 calls it once the archives and the PyPI distribution are uploaded in its run.

Write tests/packaging/checksum/test_workflow.py with one class, TestPackageChecksumsWorkflow, in the style of tests/packaging/pypi/test_workflow.py: yaml.safe_load, the `on` key read as `True` too, typed fixtures, parametrised cases, no `|` union, no Any.

Assert every item of the interface:
- the name and the two triggers with their run-id input;
- the top permissions and the concurrency;
- the job order;
- each job's top-level keys, its permissions and its matrix;
- the named steps in order, with the exact `uses`, `with`, `env`, `run`, `if`, `shell` and `working-directory` values;
- the unnamed steps;
- the parts the Tampered step's script holds.

Assert two things over the whole file's text:
- it holds no `secrets.`;
- it holds none of `codesign`, `notarytool`, `signtool`, `Set-AuthenticodeSignature`.

Also assert that only the checksums job may mint an id-token, and that the verify job only reads the contents.

The tests fail until K06 writes the workflow. Change no file outside the list.

Interface (the tests and the code meet on it): File .github/workflows/package-checksums.yml (YAML, no Python module). It opens with a comment that says what it does (T9.06, REQ-T10-06), as package-pypi.yml does.

name: package-checksums
on (no other trigger):
  workflow_call:
    inputs:
      run-id: {description: "The run whose artefacts are summed, this run when empty.", type: string, default: "", required: false}
  workflow_dispatch:
    inputs:
      run-id: {description: "The run whose artefacts are summed, this run when empty.", type: string, default: "", required: false}
permissions: {contents: read}
concurrency: {group: "package-checksums-${{ github.ref }}", cancel-in-progress: false}
jobs, in this order: checksums, verify

job checksums:
  name: Checksums
  runs-on: ubuntu-latest
  timeout-minutes: 15
  permissions: {contents: read, actions: read, id-token: write, attestations: write}
  steps, in order:
    1. {uses: actions/checkout@v5}
    2. {uses: astral-sh/setup-uv@v6, with: {python-version: "3.11", enable-cache: true}}
    3. name: Archives
       uses: actions/download-artifact@v4
       with: {pattern: "hscaffold-*", merge-multiple: true, path: release, run-id: "${{ inputs.run-id || github.run_id }}", github-token: "${{ github.token }}"}
    4. name: Wheel and source package
       uses: actions/download-artifact@v4
       with: {name: pypi-dist, path: release, run-id: "${{ inputs.run-id || github.run_id }}", github-token: "${{ github.token }}"}
    5. name: Sums
       env: {HSCAFFOLD_RELEASE_FOLDER: release}
       run: uv run --no-project python packaging/checksums/sums.py
    6. name: Secrets
       env: {HSCAFFOLD_RELEASE_FOLDER: release}
       run: uv run --no-project python packaging/checksums/scan.py
    7. name: Provenance
       uses: actions/attest-build-provenance@v2
       with: {subject-checksums: release/SHA256SUMS}
    8. name: Upload
       uses: actions/upload-artifact@v4
       with: {name: release-checksums, path: release, if-no-files-found: error, retention-days: 7}

job verify:
  name: "Verify · ${{ matrix.os }}"
  needs: checksums
  runs-on: "${{ matrix.os }}"
  timeout-minutes: 15
  permissions: {contents: read}
  strategy: {fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}
  steps, in order:
    1. {uses: actions/checkout@v5}
    2. {uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}
    3. name: Linux
       if: "runner.os == 'Linux'"
       shell: bash
       working-directory: release
       run: sha256sum -c SHA256SUMS
    4. name: macOS
       if: "runner.os == 'macOS'"
       shell: bash
       working-directory: release
       run: shasum -a 256 -c SHA256SUMS
    5. name: Windows
       if: "runner.os == 'Windows'"
       shell: pwsh
       run: ./packaging/checksums/verify.ps1 -Folder release
    6. name: Tampered
       shell: bash
       run: a script that does the following:
         - copies release/ to tampered/;
         - appends one byte to the first file named in tampered/SHA256SUMS;
         - runs the check of its system, chosen by "$RUNNER_OS": `sha256sum -c SHA256SUMS` or `shasum -a 256 -c SHA256SUMS` in tampered/, or `pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder tampered`;
         - exits 1 when that check passes.
       Its run text holds "tampered", "RUNNER_OS", "sha256sum -c", "shasum -a 256 -c" and "verify.ps1".

The whole file holds no "secrets.", and none of "codesign", "notarytool", "signtool" or "Set-AuthenticodeSignature": no credential, and no platform signing while Q4 is open.

### <a id="k04"></a>K04: The checksum file SHA256SUMS and its Windows check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `packaging/checksums/sums.py`
- `packaging/checksums/verify.ps1`

**Done when:** `uv run pytest tests/packaging/checksum/test_sums.py tests/packaging/checksum/verify -n 2` passes, the system checks running where sha256sum, shasum or pwsh exist and skipped elsewhere. `uv run ruff check packaging/checksums` and `uv run ruff format --check packaging/checksums/sums.py` pass.

**Brief:**

Write packaging/checksums/sums.py (class ChecksumFile) and packaging/checksums/verify.ps1 exactly as the interface pins them, so that the tests of K01 pass.

They apply:
- REQ-T10-06 criteria 1 and 2 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md): SHA256SUMS with one line per artefact (the archives, the wheel and the source distribution), passing `sha256sum -c` on Linux, `shasum -a 256 -c` on macOS and a Get-FileHash comparison on Windows, and failing on a changed file.
- Criterion 3: the same file is the one the install scripts (T9.05) and the manifests (T9.03, T9.04) check, so its name and its format are fixed here.
- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md).
- NFR-SEC-09 of docs/specs/05-non-functional/security.md.

Write sums.py like packaging/pypi/index.py:
- standard library only, run by path, never imported as a package;
- `from __future__ import annotations` then the standard library group under its comment;
- one class with a Google docstring listing every attribute (constants included) and Notes on how the workflow runs it;
- Args, Returns and Raises on every method;
- the logger as last constructor argument, stored as `self.logger = logger if logger else getLogger(__name__)`;
- lazy log arguments: DEBUG for each file hashed, INFO for the file written, ERROR just before each raise;
- encoding="utf-8" and newline="\n" on write;
- the "Publicly Exposed Methods" banner of 28 `#`, the static main() after the sync methods;
- the `if __name__ == "__main__": sys.exit(ChecksumFile.main())` block;
- no `|` union, no Any, British English, no em dash;
- built-in ValueError and FileNotFoundError as the other packaging scripts raise, their messages in full sentences, one per line with `# noqa: E501` on the first.

The archive names are those of packaging/freeze/build_archive.py (hscaffold-&lt;version>-&lt;os>-&lt;arch>.tar.gz or .zip). The wheel and the source package are those `uv build` writes (harness_scaffold-&lt;version>...). verify.ps1 must run under Windows PowerShell 5.1 and PowerShell 7, write only the lines of the interface, and set its exit code with `exit`.

Do not touch the workflow, the scan or the READMEs.

Interface (the tests and the code meet on it): Module packaging/checksums/sums.py. It is run by path with `uv run --no-project python packaging/checksums/sums.py`, uses the standard library only, and is never imported as a package. Tests load it with importlib.util.spec_from_file_location("sums", &lt;root>/packaging/checksums/sums.py).

class ChecksumFile:  (no base class)
    NAME: ClassVar[str] = "SHA256SUMS"
    CHUNK_SIZE_B: ClassVar[int] = 1048576
    FOLDER: ClassVar[str] = "release"            # default of HSCAFFOLD_RELEASE_FOLDER
    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None
        # attributes: folder (Path), logger (Logger, getLogger(__name__) when None)
    def kind(self, name: str) -> Optional[str]
        # "archive" for hscaffold-*.tar.gz and hscaffold-*.zip, "wheel" for *.whl,
        # "sdist" for harness_scaffold-*.tar.gz and harness-scaffold-*.tar.gz, None otherwise
    def artefacts(self) -> List[Path]
        # the regular files at the top of folder, sorted by name, SHA256SUMS left out
        # Raises FileNotFoundError when folder does not exist.
        # Raises ValueError when a file is of no kind (the message names it), or when one of the kinds
        #   archive, wheel, sdist has no file (the message names the missing kinds).
    def digest(self, path: Path) -> str
        # lower-case hex SHA-256 of the file, read in CHUNK_SIZE_B chunks
    def lines(self) -> List[str]
        # one "&lt;digest>  &lt;name>" per artefact (two spaces, no newline), in artefacts() order; raises as artefacts()
    def write(self) -> Path
        # writes folder/SHA256SUMS in UTF-8 with "\n" line endings on every system (newline="\n"),
        # one line per artefact and a final newline, replacing an existing file; returns its path.
        # A second run writes the same bytes. Raises as artefacts().
    @staticmethod
    def main() -> int
        # logs to stderr at WARNING; the folder is HSCAFFOLD_RELEASE_FOLDER (FOLDER when unset or empty), relative to the
        # working directory. On success writes "Wrote SHA256SUMS with &lt;n> lines in &lt;folder>." to stdout, appends the same
        # sentence to GITHUB_STEP_SUMMARY when it is set, and returns 0. On FileNotFoundError or ValueError writes the
        # message to stdout and returns 1.
if __name__ == "__main__":
    sys.exit(ChecksumFile.main())

Script packaging/checksums/verify.ps1 (Windows PowerShell 5.1 and PowerShell 7, the Get-FileHash comparison of REQ-T10-06):
    param([Parameter(Mandatory = $true)][string]$Folder)
    # Reads $Folder/SHA256SUMS. For each non-empty line "&lt;hex>  &lt;name>" (a leading "*" on the name is dropped), computes
    # (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $Folder $name)).Hash and compares it with &lt;hex>, ignoring case.
    # Writes "&lt;name>: OK" or "&lt;name>: FAILED" to stdout for each line (a missing file is FAILED).
    # Exit code: 0 when every line is OK, 1 when any line fails, 2 when $Folder/SHA256SUMS is missing.
    # Run as: pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder &lt;folder>
    #     or: powershell -NoProfile -ExecutionPolicy Bypass -File packaging/checksums/verify.ps1 -Folder &lt;folder>

### <a id="k05"></a>K05: The credential scan of the release

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `packaging/checksums/scan.py`

**Done when:** `uv run pytest tests/packaging/checksum/scan -n 2` passes. `uv run ruff check packaging/checksums/scan.py` and `uv run ruff format --check packaging/checksums/scan.py` pass.

**Brief:**

Write packaging/checksums/scan.py (class SecretScan) exactly as the interface pins it, so that the tests of K02 pass.

It applies REQ-T10-06 criterion 6 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) and REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md):
- no credential, token or private key is in any artefact or in SHA256SUMS;
- a finding names the path and the kind, **never the value**, in stdout, stderr or a log line.

The patterns mirror the secret rules of src/hscaffold/conf/app.yaml (private-key, github-token, aws-key, api-key), plus GitLab and PyPI tokens. The private key needs a base64 body, so that the PEM header literals of bundled libraries are no finding. The script reads no YAML, since it runs with `uv run --no-project python` and the standard library only.

Write it like packaging/pypi/index.py:
- standard library only (re, zipfile, tarfile, pathlib, logging, os, sys), run by path;
- `from __future__ import annotations` then the standard library group under its comment;
- a Google docstring listing every attribute, PATTERNS included, with Notes on why the value is never written;
- Args, Returns and Raises on every method;
- the logger as last constructor argument;
- lazy logs: DEBUG per file scanned, INFO for the count, WARNING per finding with location and kind only, ERROR just before each raise;
- the 28-`#` "Publicly Exposed Methods" banner, the static main() after the sync methods;
- the `if __name__ == "__main__": sys.exit(SecretScan.main())` block;
- no `|` union, no Any, British English, no em dash;
- built-in exceptions only.

Read every archive member in memory: the frozen archives are tens of megabytes. Do not touch sums.py, the workflow or the READMEs.

Interface (the tests and the code meet on it): Module packaging/checksums/scan.py. It is run by path with `uv run --no-project python packaging/checksums/scan.py`, uses the standard library only, and is never imported as a package. Tests load it with importlib.util.spec_from_file_location("scan", &lt;root>/packaging/checksums/scan.py).

class SecretScan:  (no base class)
    PATTERNS: ClassVar[Tuple[Tuple[str, str], ...]] = (
        ("private-key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\r\n]+[A-Za-z0-9+/=]{40,}"),
        ("github-token", r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})"),
        ("gitlab-token", r"\bglpat-[A-Za-z0-9_-]{20,}"),
        ("aws-key", r"\bAKIA[0-9A-Z]{16}\b"),
        ("api-key", r"\b(sk-[A-Za-z0-9_-]{20,}|xox[abprs]-[A-Za-z0-9-]{10,})"),
        ("pypi-token", r"\bpypi-AgEIcHlwaS5vcmc[A-Za-z0-9_-]{50,}"),
    )
    FOLDER: ClassVar[str] = "release"            # default of HSCAFFOLD_RELEASE_FOLDER
    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None
        # attributes: folder (Path), logger (Logger, getLogger(__name__) when None)
    def scan_bytes(self, location: str, data: bytes) -> List[Tuple[str, str]]
        # decodes data as latin-1 and returns (location, kind) once for each kind whose pattern matches, in PATTERNS order;
        # never returns or logs the matched text
    def scan_file(self, path: Path) -> List[Tuple[str, str]]
        # .zip and .whl: every member read through zipfile; .tar.gz: every regular member read through tarfile;
        # the location of a member is "&lt;file name>!&lt;member name>". Any other file (SHA256SUMS included) is scanned
        # whole, located by "&lt;file name>".
        # Raises zipfile.BadZipFile or tarfile.TarError for a broken archive.
    def findings(self) -> List[Tuple[str, str]]
        # scan_file of every regular file at the top of folder, files sorted by name
        # Raises FileNotFoundError when folder does not exist.
    @staticmethod
    def main() -> int
        # logs to stderr at WARNING; the folder is HSCAFFOLD_RELEASE_FOLDER (FOLDER when unset or empty).
        # Any finding: writes one line "&lt;location>: &lt;kind>" per finding to stdout and returns 1.
        # None: writes "No credential in &lt;n> files of &lt;folder>." and returns 0.
        # Missing folder: writes "Missing release folder: &lt;folder>." and returns 2.
        # The matched text never appears in stdout, stderr or a log line.
if __name__ == "__main__":
    sys.exit(SecretScan.main())

### <a id="k06"></a>K06: The package-checksums workflow: sums, scan, provenance and the check on three systems

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `.github/workflows/package-checksums.yml`

**Done when:** `uv run pytest tests/packaging/checksum/test_workflow.py -n 2` passes. `python3 -c "import yaml; yaml.safe_load(open('.github/workflows/package-checksums.yml', encoding='utf-8'))"` exits 0.

**Brief:**

Write .github/workflows/package-checksums.yml exactly as the interface pins it, so that the tests of K03 pass. It is the release step of REQ-T10-06 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md).

The `checksums` job:
- downloads the archives uploaded by package-binaries.yml (artefacts hscaffold-&lt;os>-&lt;arch>) and the wheel and source package uploaded by package-pypi.yml (artefact pypi-dist) into release/, from the run named by `run-id`, this run when it is empty;
- writes SHA256SUMS with packaging/checksums/sums.py (criterion 1);
- refuses a release holding a credential with packaging/checksums/scan.py (criterion 6, REQ-T08-03, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md);
- signs the provenance of every artefact listed in SHA256SUMS with actions/attest-build-provenance@v2, GitHub's Sigstore-backed attestations (criterion 4, the proposed option of Q4, docs/specs/07-questions/q4-code-signing-of-the-binaries.md);
- uploads release/ as release-checksums.

The `verify` job checks the sums on Linux, macOS and Windows with each system's tool, and proves that a changed byte fails (criterion 2).

No platform signing (criterion 5): no codesign, notarytool, signtool or Authenticode step, and no `secrets.` reference. Write the header comment and the step layout the way package-pypi.yml does. T9.07's release.yml (out of scope) will call this workflow, and D17 (docs/specs/06-decisions/distribution/d17-install-channels.md) gives the channels whose artefacts it covers.

Write the Tampered step so that it fails the job when the tampered check passes, and so that it works in Git Bash on Windows (pwsh is on every hosted runner). Do not change package-binaries.yml, package-pypi.yml, the scripts or the READMEs.

Interface (the tests and the code meet on it): File .github/workflows/package-checksums.yml (YAML, no Python module). It opens with a comment that says what it does (T9.06, REQ-T10-06), as package-pypi.yml does.

name: package-checksums
on (no other trigger):
  workflow_call:
    inputs:
      run-id: {description: "The run whose artefacts are summed, this run when empty.", type: string, default: "", required: false}
  workflow_dispatch:
    inputs:
      run-id: {description: "The run whose artefacts are summed, this run when empty.", type: string, default: "", required: false}
permissions: {contents: read}
concurrency: {group: "package-checksums-${{ github.ref }}", cancel-in-progress: false}
jobs, in this order: checksums, verify

job checksums:
  name: Checksums
  runs-on: ubuntu-latest
  timeout-minutes: 15
  permissions: {contents: read, actions: read, id-token: write, attestations: write}
  steps, in order:
    1. {uses: actions/checkout@v5}
    2. {uses: astral-sh/setup-uv@v6, with: {python-version: "3.11", enable-cache: true}}
    3. name: Archives
       uses: actions/download-artifact@v4
       with: {pattern: "hscaffold-*", merge-multiple: true, path: release, run-id: "${{ inputs.run-id || github.run_id }}", github-token: "${{ github.token }}"}
    4. name: Wheel and source package
       uses: actions/download-artifact@v4
       with: {name: pypi-dist, path: release, run-id: "${{ inputs.run-id || github.run_id }}", github-token: "${{ github.token }}"}
    5. name: Sums
       env: {HSCAFFOLD_RELEASE_FOLDER: release}
       run: uv run --no-project python packaging/checksums/sums.py
    6. name: Secrets
       env: {HSCAFFOLD_RELEASE_FOLDER: release}
       run: uv run --no-project python packaging/checksums/scan.py
    7. name: Provenance
       uses: actions/attest-build-provenance@v2
       with: {subject-checksums: release/SHA256SUMS}
    8. name: Upload
       uses: actions/upload-artifact@v4
       with: {name: release-checksums, path: release, if-no-files-found: error, retention-days: 7}

job verify:
  name: "Verify · ${{ matrix.os }}"
  needs: checksums
  runs-on: "${{ matrix.os }}"
  timeout-minutes: 15
  permissions: {contents: read}
  strategy: {fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}
  steps, in order:
    1. {uses: actions/checkout@v5}
    2. {uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}
    3. name: Linux
       if: "runner.os == 'Linux'"
       shell: bash
       working-directory: release
       run: sha256sum -c SHA256SUMS
    4. name: macOS
       if: "runner.os == 'macOS'"
       shell: bash
       working-directory: release
       run: shasum -a 256 -c SHA256SUMS
    5. name: Windows
       if: "runner.os == 'Windows'"
       shell: pwsh
       run: ./packaging/checksums/verify.ps1 -Folder release
    6. name: Tampered
       shell: bash
       run: a script that does the following:
         - copies release/ to tampered/;
         - appends one byte to the first file named in tampered/SHA256SUMS;
         - runs the check of its system, chosen by "$RUNNER_OS": `sha256sum -c SHA256SUMS` or `shasum -a 256 -c SHA256SUMS` in tampered/, or `pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder tampered`;
         - exits 1 when that check passes.
       Its run text holds "tampered", "RUNNER_OS", "sha256sum -c", "shasum -a 256 -c" and "verify.ps1".

The whole file holds no "secrets.", and none of "codesign", "notarytool", "signtool" or "Set-AuthenticodeSignature": no credential, and no platform signing while Q4 is open.

### <a id="k07"></a>K07: READMEs: packaging and the CI workflows

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K04](#k04), [K05](#k05), [K06](#k06) | none |

**Files** (only this task may change them in its wave):

- `packaging/README.md`
- `.github/workflows/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder packaging` and `python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` print nothing for these two READMEs. Every link in them resolves.

**Brief:**

Update the two READMEs of the folders this ticket changes (TKT-29), in the shape of the `readme` skill (.claude/skills/readme/) and in plain British English with no em dash. Never touch a .graphify/ folder and never draw a graph: graphs are drawn when the phase ends.

1. packaging/README.md:
   - **Status note:** the checksums, the credential scan and the signed provenance are built. Platform signing is not built while Q4 (docs/specs/07-questions/q4-code-signing-of-the-binaries.md) is open. Say that the binaries are unsigned and why a system may warn (REQ-T10-06 criterion 5). The manual's page on verifying provenance stays T9.08's.
   - **Delivers table:** add REQ-T10-06 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) and REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).
   - **Business logic bullets:** every artefact has a checksum (NFR-SEC-09 of docs/specs/05-non-functional/security.md); a changed file fails the check on every system; no credential ships; provenance is signed by the pipeline.
   - **How it works:** a new sub-section "The checksums" with a Mermaid flowchart (download, sums.py, scan.py, attest-build-provenance, upload, the verify matrix with the tampered check) and numbered steps.
   - **Class table:** rows for ChecksumFile (sums.py), SecretScan (scan.py) and verify.ps1.
   - **Structure tree:** add checksums/ with its three files.
   - **Usage:** writing and checking SHA256SUMS by hand on each system (sha256sum -c, shasum -a 256 -c, pwsh -File packaging/checksums/verify.ps1 -Folder release).
   - **Testing:** `uv run pytest tests/packaging/checksum -n 2`.
   - **Related documentation:** links to REQ-T10-06, Q4, REQ-T08-03, D17 (docs/specs/06-decisions/distribution/d17-install-channels.md) and T10 (docs/specs/03-technical/t10-distribution/README.md).
   - **The "Proposed" closing paragraph:** remove signing from the not-built list, but keep platform signing in it.
2. .github/workflows/README.md:
   - the table row for package-checksums.yml (name, triggers with the run-id input, jobs checksums and verify);
   - the Mermaid flow;
   - a numbered section per job;
   - the permissions (actions: read, id-token: write and attestations: write on checksums only);
   - HSCAFFOLD_RELEASE_FOLDER in the variables table;
   - the structure tree;
   - a note that T9.07's release pipeline calls it.

Read the final packaging/checksums/ files and .github/workflows/package-checksums.yml, and describe only what they do.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: SHA256SUMS written for a release and checked by each system's tool",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/checksum/conftest.py",
      "tests/packaging/checksum/test_sums.py",
      "tests/packaging/checksum/verify/test_sha256sum.py",
      "tests/packaging/checksum/verify/test_shasum.py",
      "tests/packaging/checksum/verify/test_powershell.py"
    ],
    "brief": "Write the tests, before the code, of the checksum file of a release and of its check on each system. They cover REQ-T10-06 criteria 1 and 2 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md), within the T10 capability (docs/specs/03-technical/t10-distribution/README.md), the install channels of D17 (docs/specs/06-decisions/distribution/d17-install-channels.md), and NFR-SEC-09 of docs/specs/05-non-functional/security.md (0 artefacts of a release without a checksum).\n\nHow the tests are written:\n- The scripts of packaging/ are run by path and never imported as a package. Load packaging/checksums/sums.py with importlib.util.spec_from_file_location(\"sums\", ROOT / \"packaging\" / \"checksums\" / \"sums.py\"), as tests/packaging/pypi/index/test_index.py loads index.py. Run main() as a child process with sys.executable and the environment variables of the interface.\n- The test folder is tests/packaging/checksum/ (singular), because the folder-names convention judges every folder of tests/.\n- Follow AGENT.md, Tests: one Test<Subject> class per file, test names as sentences, no __init__.py, no unittest.mock, pytest.mark.parametrize for cases of the same behaviour, the specific exception asserted, typing.List/Optional rather than built-in generics, no `|` union, no Any or object.\n\nFiles and what each tests:\n1. tests/packaging/checksum/conftest.py: a fixture `release(tmp_path) -> Path` that writes a small, real release into tmp_path/\"release\" and returns its path. It holds hscaffold-1.2.3-linux-x86_64.tar.gz (a tarfile with one member), hscaffold-1.2.3-windows-x86_64.zip (a zipfile with one member), harness_scaffold-1.2.3-py3-none-any.whl (a zipfile with one member) and harness_scaffold-1.2.3.tar.gz (a tarfile with one member).\n2. test_sums.py, class TestChecksumFile:\n   - kind() classifies each name: hscaffold-*.tar.gz and hscaffold-*.zip are archives, *.whl is a wheel, harness_scaffold-*.tar.gz and harness-scaffold-*.tar.gz are source packages, anything else is None.\n   - artefacts() lists the four files sorted and leaves SHA256SUMS out.\n   - lines() gives `<64 lower-case hex>  <name>` (two spaces), equal to hashlib.sha256 of each file.\n   - write() writes SHA256SUMS with one line per artefact and a final newline, holds no \\r, and is UTF-8.\n   - A second write() gives the same bytes and never sums SHA256SUMS itself.\n   - An existing SHA256SUMS is replaced.\n   - A missing folder raises FileNotFoundError.\n   - An unknown file raises ValueError naming it.\n   - A release missing the archives, the wheel or the source package raises ValueError naming the missing kind (parametrised).\n   - main() as a child process with HSCAFFOLD_RELEASE_FOLDER: returns 0, writes the sentence of the interface to stdout and appends it to GITHUB_STEP_SUMMARY; returns 1 with the message on an incomplete release.\n   - No artefact holds a credential is the scan's concern, not this file's.\n3. verify/test_sha256sum.py, class TestSha256sum: skipped when shutil.which(\"sha256sum\") is None.\n   - After ChecksumFile(release).write(), `sha256sum -c SHA256SUMS` (cwd=release) returns 0 and prints OK for every file.\n   - After one byte of one artefact is changed (parametrised over the four artefacts), it returns non-zero and names that file.\n4. verify/test_shasum.py, class TestShasum: the same with `shasum -a 256 -c SHA256SUMS`, skipped when shasum is missing.\n5. verify/test_powershell.py, class TestPowershell: skipped when neither pwsh nor powershell is on PATH.\n   - `<pwsh> -NoProfile -File packaging/checksums/verify.ps1 -Folder <release>` (add `-ExecutionPolicy Bypass` for powershell) returns 0 and prints `<name>: OK` per file.\n   - A changed byte returns 1 and prints `<name>: FAILED`.\n   - A deleted artefact returns 1.\n   - A folder without SHA256SUMS returns 2.\n\nThe tests fail until K04 writes packaging/checksums/sums.py and packaging/checksums/verify.ps1. Change no file outside the list.\n\nInterface (the tests and the code meet on it): Module packaging/checksums/sums.py. It is run by path with `uv run --no-project python packaging/checksums/sums.py`, uses the standard library only, and is never imported as a package. Tests load it with importlib.util.spec_from_file_location(\"sums\", <root>/packaging/checksums/sums.py).\n\nclass ChecksumFile:  (no base class)\n    NAME: ClassVar[str] = \"SHA256SUMS\"\n    CHUNK_SIZE_B: ClassVar[int] = 1048576\n    FOLDER: ClassVar[str] = \"release\"            # default of HSCAFFOLD_RELEASE_FOLDER\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None\n        # attributes: folder (Path), logger (Logger, getLogger(__name__) when None)\n    def kind(self, name: str) -> Optional[str]\n        # \"archive\" for hscaffold-*.tar.gz and hscaffold-*.zip, \"wheel\" for *.whl,\n        # \"sdist\" for harness_scaffold-*.tar.gz and harness-scaffold-*.tar.gz, None otherwise\n    def artefacts(self) -> List[Path]\n        # the regular files at the top of folder, sorted by name, SHA256SUMS left out\n        # Raises FileNotFoundError when folder does not exist.\n        # Raises ValueError when a file is of no kind (the message names it), or when one of the kinds\n        #   archive, wheel, sdist has no file (the message names the missing kinds).\n    def digest(self, path: Path) -> str\n        # lower-case hex SHA-256 of the file, read in CHUNK_SIZE_B chunks\n    def lines(self) -> List[str]\n        # one \"<digest>  <name>\" per artefact (two spaces, no newline), in artefacts() order; raises as artefacts()\n    def write(self) -> Path\n        # writes folder/SHA256SUMS in UTF-8 with \"\\n\" line endings on every system (newline=\"\\n\"),\n        # one line per artefact and a final newline, replacing an existing file; returns its path.\n        # A second run writes the same bytes. Raises as artefacts().\n    @staticmethod\n    def main() -> int\n        # logs to stderr at WARNING; the folder is HSCAFFOLD_RELEASE_FOLDER (FOLDER when unset or empty), relative to the\n        # working directory. On success writes \"Wrote SHA256SUMS with <n> lines in <folder>.\" to stdout, appends the same\n        # sentence to GITHUB_STEP_SUMMARY when it is set, and returns 0. On FileNotFoundError or ValueError writes the\n        # message to stdout and returns 1.\nif __name__ == \"__main__\":\n    sys.exit(ChecksumFile.main())\n\nScript packaging/checksums/verify.ps1 (Windows PowerShell 5.1 and PowerShell 7, the Get-FileHash comparison of REQ-T10-06):\n    param([Parameter(Mandatory = $true)][string]$Folder)\n    # Reads $Folder/SHA256SUMS. For each non-empty line \"<hex>  <name>\" (a leading \"*\" on the name is dropped), computes\n    # (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $Folder $name)).Hash and compares it with <hex>, ignoring case.\n    # Writes \"<name>: OK\" or \"<name>: FAILED\" to stdout for each line (a missing file is FAILED).\n    # Exit code: 0 when every line is OK, 1 when any line fails, 2 when $Folder/SHA256SUMS is missing.\n    # Run as: pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder <folder>\n    #     or: powershell -NoProfile -ExecutionPolicy Bypass -File packaging/checksums/verify.ps1 -Folder <folder>",
    "done_when": "`uv run pytest tests/packaging/checksum/test_sums.py tests/packaging/checksum/verify -n 2` collects every test, and the tests fail only because packaging/checksums/sums.py and packaging/checksums/verify.ps1 do not exist yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check tests/packaging/checksum` passes.",
    "interface": "Module packaging/checksums/sums.py. It is run by path with `uv run --no-project python packaging/checksums/sums.py`, uses the standard library only, and is never imported as a package. Tests load it with importlib.util.spec_from_file_location(\"sums\", <root>/packaging/checksums/sums.py).\n\nclass ChecksumFile:  (no base class)\n    NAME: ClassVar[str] = \"SHA256SUMS\"\n    CHUNK_SIZE_B: ClassVar[int] = 1048576\n    FOLDER: ClassVar[str] = \"release\"            # default of HSCAFFOLD_RELEASE_FOLDER\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None\n        # attributes: folder (Path), logger (Logger, getLogger(__name__) when None)\n    def kind(self, name: str) -> Optional[str]\n        # \"archive\" for hscaffold-*.tar.gz and hscaffold-*.zip, \"wheel\" for *.whl,\n        # \"sdist\" for harness_scaffold-*.tar.gz and harness-scaffold-*.tar.gz, None otherwise\n    def artefacts(self) -> List[Path]\n        # the regular files at the top of folder, sorted by name, SHA256SUMS left out\n        # Raises FileNotFoundError when folder does not exist.\n        # Raises ValueError when a file is of no kind (the message names it), or when one of the kinds\n        #   archive, wheel, sdist has no file (the message names the missing kinds).\n    def digest(self, path: Path) -> str\n        # lower-case hex SHA-256 of the file, read in CHUNK_SIZE_B chunks\n    def lines(self) -> List[str]\n        # one \"<digest>  <name>\" per artefact (two spaces, no newline), in artefacts() order; raises as artefacts()\n    def write(self) -> Path\n        # writes folder/SHA256SUMS in UTF-8 with \"\\n\" line endings on every system (newline=\"\\n\"),\n        # one line per artefact and a final newline, replacing an existing file; returns its path.\n        # A second run writes the same bytes. Raises as artefacts().\n    @staticmethod\n    def main() -> int\n        # logs to stderr at WARNING; the folder is HSCAFFOLD_RELEASE_FOLDER (FOLDER when unset or empty), relative to the\n        # working directory. On success writes \"Wrote SHA256SUMS with <n> lines in <folder>.\" to stdout, appends the same\n        # sentence to GITHUB_STEP_SUMMARY when it is set, and returns 0. On FileNotFoundError or ValueError writes the\n        # message to stdout and returns 1.\nif __name__ == \"__main__\":\n    sys.exit(ChecksumFile.main())\n\nScript packaging/checksums/verify.ps1 (Windows PowerShell 5.1 and PowerShell 7, the Get-FileHash comparison of REQ-T10-06):\n    param([Parameter(Mandatory = $true)][string]$Folder)\n    # Reads $Folder/SHA256SUMS. For each non-empty line \"<hex>  <name>\" (a leading \"*\" on the name is dropped), computes\n    # (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $Folder $name)).Hash and compares it with <hex>, ignoring case.\n    # Writes \"<name>: OK\" or \"<name>: FAILED\" to stdout for each line (a missing file is FAILED).\n    # Exit code: 0 when every line is OK, 1 when any line fails, 2 when $Folder/SHA256SUMS is missing.\n    # Run as: pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder <folder>\n    #     or: powershell -NoProfile -ExecutionPolicy Bypass -File packaging/checksums/verify.ps1 -Folder <folder>",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: no credential in any artefact of a release or in SHA256SUMS",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/checksum/scan/conftest.py",
      "tests/packaging/checksum/scan/test_scan.py"
    ],
    "brief": "Write the tests, before the code, of the scan that proves no credential, token or private key is in any artefact of a release or in the checksum file. They cover TICKET criterion 5, REQ-T10-06 criterion 6 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) and REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): a finding names the path and the kind, never the value.\n\nHow the tests are written:\n- Load packaging/checksums/scan.py by path with importlib.util.spec_from_file_location(\"scan\", ROOT / \"packaging\" / \"checksums\" / \"scan.py\"), as tests/packaging/pypi/index/test_index.py does, and run main() as a child process with sys.executable.\n- **Never write a whole token literal in a source file.** Build every planted value at run time by concatenation (for example \"gh\" + \"p_\" + \"A\" * 36), so that neither GitHub push protection nor the scan of this repository meets one.\n- Follow AGENT.md, Tests: one Test<Subject> class per file, sentence names, no __init__.py, no mocks, parametrize, no `|` union, no Any.\n\nFiles:\n1. tests/packaging/checksum/scan/conftest.py: a fixture `clean_release(tmp_path) -> Path` that writes into tmp_path/\"release\":\n   - an archive hscaffold-1.2.3-linux-x86_64.tar.gz and a hscaffold-1.2.3-windows-x86_64.zip;\n   - a wheel harness_scaffold-1.2.3-py3-none-any.whl and a source package harness_scaffold-1.2.3.tar.gz, each with a member of ordinary text and code;\n   - a SHA256SUMS of plain lines.\n   It also provides a fixture, or a helper method on the test class, that plants a value in one member of a chosen file.\n2. test_scan.py, class TestSecretScan:\n   - A clean release has no finding.\n   - Each kind of PATTERNS is found, parametrised over its six kinds (private-key with a PEM header followed by a base64 body; github-token; gitlab-token; aws-key; api-key; pypi-token), planted in a member of the .zip, the .whl, each .tar.gz, and in SHA256SUMS itself.\n   - The location is `<file name>!<member name>` for an archive member and `<file name>` for a plain file.\n   - The PEM header alone, with no key body, is no finding, since bundled libraries hold such literals.\n   - A pattern written in a YAML catalogue, such as the text `-----BEGIN [A-Z ]*PRIVATE KEY-----`, is no finding.\n   - scan_bytes returns one finding per kind even when a kind matches twice.\n   - findings() raises FileNotFoundError for a missing folder.\n   - main() as a child process returns 0 and prints `No credential in <n> files of <folder>.` on a clean release. On a planted release it returns 1 and prints `<location>: <kind>`, and the planted value is in neither stdout nor stderr. On a missing folder it returns 2.\n\nThe tests fail until K05 writes packaging/checksums/scan.py. Change no file outside the list.\n\nInterface (the tests and the code meet on it): Module packaging/checksums/scan.py. It is run by path with `uv run --no-project python packaging/checksums/scan.py`, uses the standard library only, and is never imported as a package. Tests load it with importlib.util.spec_from_file_location(\"scan\", <root>/packaging/checksums/scan.py).\n\nclass SecretScan:  (no base class)\n    PATTERNS: ClassVar[Tuple[Tuple[str, str], ...]] = (\n        (\"private-key\", r\"-----BEGIN [A-Z ]*PRIVATE KEY-----[\\r\\n]+[A-Za-z0-9+/=]{40,}\"),\n        (\"github-token\", r\"\\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})\"),\n        (\"gitlab-token\", r\"\\bglpat-[A-Za-z0-9_-]{20,}\"),\n        (\"aws-key\", r\"\\bAKIA[0-9A-Z]{16}\\b\"),\n        (\"api-key\", r\"\\b(sk-[A-Za-z0-9_-]{20,}|xox[abprs]-[A-Za-z0-9-]{10,})\"),\n        (\"pypi-token\", r\"\\bpypi-AgEIcHlwaS5vcmc[A-Za-z0-9_-]{50,}\"),\n    )\n    FOLDER: ClassVar[str] = \"release\"            # default of HSCAFFOLD_RELEASE_FOLDER\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None\n        # attributes: folder (Path), logger (Logger, getLogger(__name__) when None)\n    def scan_bytes(self, location: str, data: bytes) -> List[Tuple[str, str]]\n        # decodes data as latin-1 and returns (location, kind) once for each kind whose pattern matches, in PATTERNS order;\n        # never returns or logs the matched text\n    def scan_file(self, path: Path) -> List[Tuple[str, str]]\n        # .zip and .whl: every member read through zipfile; .tar.gz: every regular member read through tarfile;\n        # the location of a member is \"<file name>!<member name>\". Any other file (SHA256SUMS included) is scanned\n        # whole, located by \"<file name>\".\n        # Raises zipfile.BadZipFile or tarfile.TarError for a broken archive.\n    def findings(self) -> List[Tuple[str, str]]\n        # scan_file of every regular file at the top of folder, files sorted by name\n        # Raises FileNotFoundError when folder does not exist.\n    @staticmethod\n    def main() -> int\n        # logs to stderr at WARNING; the folder is HSCAFFOLD_RELEASE_FOLDER (FOLDER when unset or empty).\n        # Any finding: writes one line \"<location>: <kind>\" per finding to stdout and returns 1.\n        # None: writes \"No credential in <n> files of <folder>.\" and returns 0.\n        # Missing folder: writes \"Missing release folder: <folder>.\" and returns 2.\n        # The matched text never appears in stdout, stderr or a log line.\nif __name__ == \"__main__\":\n    sys.exit(SecretScan.main())",
    "done_when": "`uv run pytest tests/packaging/checksum/scan -n 2` collects every test, and the tests fail only because packaging/checksums/scan.py does not exist yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check tests/packaging/checksum/scan` passes. No source file holds a whole token literal.",
    "interface": "Module packaging/checksums/scan.py. It is run by path with `uv run --no-project python packaging/checksums/scan.py`, uses the standard library only, and is never imported as a package. Tests load it with importlib.util.spec_from_file_location(\"scan\", <root>/packaging/checksums/scan.py).\n\nclass SecretScan:  (no base class)\n    PATTERNS: ClassVar[Tuple[Tuple[str, str], ...]] = (\n        (\"private-key\", r\"-----BEGIN [A-Z ]*PRIVATE KEY-----[\\r\\n]+[A-Za-z0-9+/=]{40,}\"),\n        (\"github-token\", r\"\\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})\"),\n        (\"gitlab-token\", r\"\\bglpat-[A-Za-z0-9_-]{20,}\"),\n        (\"aws-key\", r\"\\bAKIA[0-9A-Z]{16}\\b\"),\n        (\"api-key\", r\"\\b(sk-[A-Za-z0-9_-]{20,}|xox[abprs]-[A-Za-z0-9-]{10,})\"),\n        (\"pypi-token\", r\"\\bpypi-AgEIcHlwaS5vcmc[A-Za-z0-9_-]{50,}\"),\n    )\n    FOLDER: ClassVar[str] = \"release\"            # default of HSCAFFOLD_RELEASE_FOLDER\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None\n        # attributes: folder (Path), logger (Logger, getLogger(__name__) when None)\n    def scan_bytes(self, location: str, data: bytes) -> List[Tuple[str, str]]\n        # decodes data as latin-1 and returns (location, kind) once for each kind whose pattern matches, in PATTERNS order;\n        # never returns or logs the matched text\n    def scan_file(self, path: Path) -> List[Tuple[str, str]]\n        # .zip and .whl: every member read through zipfile; .tar.gz: every regular member read through tarfile;\n        # the location of a member is \"<file name>!<member name>\". Any other file (SHA256SUMS included) is scanned\n        # whole, located by \"<file name>\".\n        # Raises zipfile.BadZipFile or tarfile.TarError for a broken archive.\n    def findings(self) -> List[Tuple[str, str]]\n        # scan_file of every regular file at the top of folder, files sorted by name\n        # Raises FileNotFoundError when folder does not exist.\n    @staticmethod\n    def main() -> int\n        # logs to stderr at WARNING; the folder is HSCAFFOLD_RELEASE_FOLDER (FOLDER when unset or empty).\n        # Any finding: writes one line \"<location>: <kind>\" per finding to stdout and returns 1.\n        # None: writes \"No credential in <n> files of <folder>.\" and returns 0.\n        # Missing folder: writes \"Missing release folder: <folder>.\" and returns 2.\n        # The matched text never appears in stdout, stderr or a log line.\nif __name__ == \"__main__\":\n    sys.exit(SecretScan.main())",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the package-checksums workflow",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packaging/checksum/test_workflow.py"
    ],
    "brief": "Write the tests, before the workflow, of .github/workflows/package-checksums.yml, the release step that writes SHA256SUMS, scans the release, signs its provenance and checks the sums on the three systems.\n\nThey cover:\n- REQ-T10-06 criteria 1, 2, 4, 5 and 6 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md). Provenance is Sigstore-signed. No platform signing is done while Q4 (docs/specs/07-questions/q4-code-signing-of-the-binaries.md) is open.\n- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md): no credential.\n- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md).\n\nThe workflow is reusable, so that the one release pipeline of T9.07 calls it once the archives and the PyPI distribution are uploaded in its run.\n\nWrite tests/packaging/checksum/test_workflow.py with one class, TestPackageChecksumsWorkflow, in the style of tests/packaging/pypi/test_workflow.py: yaml.safe_load, the `on` key read as `True` too, typed fixtures, parametrised cases, no `|` union, no Any.\n\nAssert every item of the interface:\n- the name and the two triggers with their run-id input;\n- the top permissions and the concurrency;\n- the job order;\n- each job's top-level keys, its permissions and its matrix;\n- the named steps in order, with the exact `uses`, `with`, `env`, `run`, `if`, `shell` and `working-directory` values;\n- the unnamed steps;\n- the parts the Tampered step's script holds.\n\nAssert two things over the whole file's text:\n- it holds no `secrets.`;\n- it holds none of `codesign`, `notarytool`, `signtool`, `Set-AuthenticodeSignature`.\n\nAlso assert that only the checksums job may mint an id-token, and that the verify job only reads the contents.\n\nThe tests fail until K06 writes the workflow. Change no file outside the list.\n\nInterface (the tests and the code meet on it): File .github/workflows/package-checksums.yml (YAML, no Python module). It opens with a comment that says what it does (T9.06, REQ-T10-06), as package-pypi.yml does.\n\nname: package-checksums\non (no other trigger):\n  workflow_call:\n    inputs:\n      run-id: {description: \"The run whose artefacts are summed, this run when empty.\", type: string, default: \"\", required: false}\n  workflow_dispatch:\n    inputs:\n      run-id: {description: \"The run whose artefacts are summed, this run when empty.\", type: string, default: \"\", required: false}\npermissions: {contents: read}\nconcurrency: {group: \"package-checksums-${{ github.ref }}\", cancel-in-progress: false}\njobs, in this order: checksums, verify\n\njob checksums:\n  name: Checksums\n  runs-on: ubuntu-latest\n  timeout-minutes: 15\n  permissions: {contents: read, actions: read, id-token: write, attestations: write}\n  steps, in order:\n    1. {uses: actions/checkout@v5}\n    2. {uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}\n    3. name: Archives\n       uses: actions/download-artifact@v4\n       with: {pattern: \"hscaffold-*\", merge-multiple: true, path: release, run-id: \"${{ inputs.run-id || github.run_id }}\", github-token: \"${{ github.token }}\"}\n    4. name: Wheel and source package\n       uses: actions/download-artifact@v4\n       with: {name: pypi-dist, path: release, run-id: \"${{ inputs.run-id || github.run_id }}\", github-token: \"${{ github.token }}\"}\n    5. name: Sums\n       env: {HSCAFFOLD_RELEASE_FOLDER: release}\n       run: uv run --no-project python packaging/checksums/sums.py\n    6. name: Secrets\n       env: {HSCAFFOLD_RELEASE_FOLDER: release}\n       run: uv run --no-project python packaging/checksums/scan.py\n    7. name: Provenance\n       uses: actions/attest-build-provenance@v2\n       with: {subject-checksums: release/SHA256SUMS}\n    8. name: Upload\n       uses: actions/upload-artifact@v4\n       with: {name: release-checksums, path: release, if-no-files-found: error, retention-days: 7}\n\njob verify:\n  name: \"Verify · ${{ matrix.os }}\"\n  needs: checksums\n  runs-on: \"${{ matrix.os }}\"\n  timeout-minutes: 15\n  permissions: {contents: read}\n  strategy: {fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}\n  steps, in order:\n    1. {uses: actions/checkout@v5}\n    2. {uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}\n    3. name: Linux\n       if: \"runner.os == 'Linux'\"\n       shell: bash\n       working-directory: release\n       run: sha256sum -c SHA256SUMS\n    4. name: macOS\n       if: \"runner.os == 'macOS'\"\n       shell: bash\n       working-directory: release\n       run: shasum -a 256 -c SHA256SUMS\n    5. name: Windows\n       if: \"runner.os == 'Windows'\"\n       shell: pwsh\n       run: ./packaging/checksums/verify.ps1 -Folder release\n    6. name: Tampered\n       shell: bash\n       run: a script that does the following:\n         - copies release/ to tampered/;\n         - appends one byte to the first file named in tampered/SHA256SUMS;\n         - runs the check of its system, chosen by \"$RUNNER_OS\": `sha256sum -c SHA256SUMS` or `shasum -a 256 -c SHA256SUMS` in tampered/, or `pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder tampered`;\n         - exits 1 when that check passes.\n       Its run text holds \"tampered\", \"RUNNER_OS\", \"sha256sum -c\", \"shasum -a 256 -c\" and \"verify.ps1\".\n\nThe whole file holds no \"secrets.\", and none of \"codesign\", \"notarytool\", \"signtool\" or \"Set-AuthenticodeSignature\": no credential, and no platform signing while Q4 is open.",
    "done_when": "`uv run pytest tests/packaging/checksum/test_workflow.py -n 2` collects every test, and the tests fail only because .github/workflows/package-checksums.yml does not exist yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check tests/packaging/checksum/test_workflow.py` passes.",
    "interface": "File .github/workflows/package-checksums.yml (YAML, no Python module). It opens with a comment that says what it does (T9.06, REQ-T10-06), as package-pypi.yml does.\n\nname: package-checksums\non (no other trigger):\n  workflow_call:\n    inputs:\n      run-id: {description: \"The run whose artefacts are summed, this run when empty.\", type: string, default: \"\", required: false}\n  workflow_dispatch:\n    inputs:\n      run-id: {description: \"The run whose artefacts are summed, this run when empty.\", type: string, default: \"\", required: false}\npermissions: {contents: read}\nconcurrency: {group: \"package-checksums-${{ github.ref }}\", cancel-in-progress: false}\njobs, in this order: checksums, verify\n\njob checksums:\n  name: Checksums\n  runs-on: ubuntu-latest\n  timeout-minutes: 15\n  permissions: {contents: read, actions: read, id-token: write, attestations: write}\n  steps, in order:\n    1. {uses: actions/checkout@v5}\n    2. {uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}\n    3. name: Archives\n       uses: actions/download-artifact@v4\n       with: {pattern: \"hscaffold-*\", merge-multiple: true, path: release, run-id: \"${{ inputs.run-id || github.run_id }}\", github-token: \"${{ github.token }}\"}\n    4. name: Wheel and source package\n       uses: actions/download-artifact@v4\n       with: {name: pypi-dist, path: release, run-id: \"${{ inputs.run-id || github.run_id }}\", github-token: \"${{ github.token }}\"}\n    5. name: Sums\n       env: {HSCAFFOLD_RELEASE_FOLDER: release}\n       run: uv run --no-project python packaging/checksums/sums.py\n    6. name: Secrets\n       env: {HSCAFFOLD_RELEASE_FOLDER: release}\n       run: uv run --no-project python packaging/checksums/scan.py\n    7. name: Provenance\n       uses: actions/attest-build-provenance@v2\n       with: {subject-checksums: release/SHA256SUMS}\n    8. name: Upload\n       uses: actions/upload-artifact@v4\n       with: {name: release-checksums, path: release, if-no-files-found: error, retention-days: 7}\n\njob verify:\n  name: \"Verify · ${{ matrix.os }}\"\n  needs: checksums\n  runs-on: \"${{ matrix.os }}\"\n  timeout-minutes: 15\n  permissions: {contents: read}\n  strategy: {fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}\n  steps, in order:\n    1. {uses: actions/checkout@v5}\n    2. {uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}\n    3. name: Linux\n       if: \"runner.os == 'Linux'\"\n       shell: bash\n       working-directory: release\n       run: sha256sum -c SHA256SUMS\n    4. name: macOS\n       if: \"runner.os == 'macOS'\"\n       shell: bash\n       working-directory: release\n       run: shasum -a 256 -c SHA256SUMS\n    5. name: Windows\n       if: \"runner.os == 'Windows'\"\n       shell: pwsh\n       run: ./packaging/checksums/verify.ps1 -Folder release\n    6. name: Tampered\n       shell: bash\n       run: a script that does the following:\n         - copies release/ to tampered/;\n         - appends one byte to the first file named in tampered/SHA256SUMS;\n         - runs the check of its system, chosen by \"$RUNNER_OS\": `sha256sum -c SHA256SUMS` or `shasum -a 256 -c SHA256SUMS` in tampered/, or `pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder tampered`;\n         - exits 1 when that check passes.\n       Its run text holds \"tampered\", \"RUNNER_OS\", \"sha256sum -c\", \"shasum -a 256 -c\" and \"verify.ps1\".\n\nThe whole file holds no \"secrets.\", and none of \"codesign\", \"notarytool\", \"signtool\" or \"Set-AuthenticodeSignature\": no credential, and no platform signing while Q4 is open.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "The checksum file SHA256SUMS and its Windows check",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "packaging/checksums/sums.py",
      "packaging/checksums/verify.ps1"
    ],
    "brief": "Write packaging/checksums/sums.py (class ChecksumFile) and packaging/checksums/verify.ps1 exactly as the interface pins them, so that the tests of K01 pass.\n\nThey apply:\n- REQ-T10-06 criteria 1 and 2 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md): SHA256SUMS with one line per artefact (the archives, the wheel and the source distribution), passing `sha256sum -c` on Linux, `shasum -a 256 -c` on macOS and a Get-FileHash comparison on Windows, and failing on a changed file.\n- Criterion 3: the same file is the one the install scripts (T9.05) and the manifests (T9.03, T9.04) check, so its name and its format are fixed here.\n- D17 (docs/specs/06-decisions/distribution/d17-install-channels.md).\n- NFR-SEC-09 of docs/specs/05-non-functional/security.md.\n\nWrite sums.py like packaging/pypi/index.py:\n- standard library only, run by path, never imported as a package;\n- `from __future__ import annotations` then the standard library group under its comment;\n- one class with a Google docstring listing every attribute (constants included) and Notes on how the workflow runs it;\n- Args, Returns and Raises on every method;\n- the logger as last constructor argument, stored as `self.logger = logger if logger else getLogger(__name__)`;\n- lazy log arguments: DEBUG for each file hashed, INFO for the file written, ERROR just before each raise;\n- encoding=\"utf-8\" and newline=\"\\n\" on write;\n- the \"Publicly Exposed Methods\" banner of 28 `#`, the static main() after the sync methods;\n- the `if __name__ == \"__main__\": sys.exit(ChecksumFile.main())` block;\n- no `|` union, no Any, British English, no em dash;\n- built-in ValueError and FileNotFoundError as the other packaging scripts raise, their messages in full sentences, one per line with `# noqa: E501` on the first.\n\nThe archive names are those of packaging/freeze/build_archive.py (hscaffold-<version>-<os>-<arch>.tar.gz or .zip). The wheel and the source package are those `uv build` writes (harness_scaffold-<version>...). verify.ps1 must run under Windows PowerShell 5.1 and PowerShell 7, write only the lines of the interface, and set its exit code with `exit`.\n\nDo not touch the workflow, the scan or the READMEs.\n\nInterface (the tests and the code meet on it): Module packaging/checksums/sums.py. It is run by path with `uv run --no-project python packaging/checksums/sums.py`, uses the standard library only, and is never imported as a package. Tests load it with importlib.util.spec_from_file_location(\"sums\", <root>/packaging/checksums/sums.py).\n\nclass ChecksumFile:  (no base class)\n    NAME: ClassVar[str] = \"SHA256SUMS\"\n    CHUNK_SIZE_B: ClassVar[int] = 1048576\n    FOLDER: ClassVar[str] = \"release\"            # default of HSCAFFOLD_RELEASE_FOLDER\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None\n        # attributes: folder (Path), logger (Logger, getLogger(__name__) when None)\n    def kind(self, name: str) -> Optional[str]\n        # \"archive\" for hscaffold-*.tar.gz and hscaffold-*.zip, \"wheel\" for *.whl,\n        # \"sdist\" for harness_scaffold-*.tar.gz and harness-scaffold-*.tar.gz, None otherwise\n    def artefacts(self) -> List[Path]\n        # the regular files at the top of folder, sorted by name, SHA256SUMS left out\n        # Raises FileNotFoundError when folder does not exist.\n        # Raises ValueError when a file is of no kind (the message names it), or when one of the kinds\n        #   archive, wheel, sdist has no file (the message names the missing kinds).\n    def digest(self, path: Path) -> str\n        # lower-case hex SHA-256 of the file, read in CHUNK_SIZE_B chunks\n    def lines(self) -> List[str]\n        # one \"<digest>  <name>\" per artefact (two spaces, no newline), in artefacts() order; raises as artefacts()\n    def write(self) -> Path\n        # writes folder/SHA256SUMS in UTF-8 with \"\\n\" line endings on every system (newline=\"\\n\"),\n        # one line per artefact and a final newline, replacing an existing file; returns its path.\n        # A second run writes the same bytes. Raises as artefacts().\n    @staticmethod\n    def main() -> int\n        # logs to stderr at WARNING; the folder is HSCAFFOLD_RELEASE_FOLDER (FOLDER when unset or empty), relative to the\n        # working directory. On success writes \"Wrote SHA256SUMS with <n> lines in <folder>.\" to stdout, appends the same\n        # sentence to GITHUB_STEP_SUMMARY when it is set, and returns 0. On FileNotFoundError or ValueError writes the\n        # message to stdout and returns 1.\nif __name__ == \"__main__\":\n    sys.exit(ChecksumFile.main())\n\nScript packaging/checksums/verify.ps1 (Windows PowerShell 5.1 and PowerShell 7, the Get-FileHash comparison of REQ-T10-06):\n    param([Parameter(Mandatory = $true)][string]$Folder)\n    # Reads $Folder/SHA256SUMS. For each non-empty line \"<hex>  <name>\" (a leading \"*\" on the name is dropped), computes\n    # (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $Folder $name)).Hash and compares it with <hex>, ignoring case.\n    # Writes \"<name>: OK\" or \"<name>: FAILED\" to stdout for each line (a missing file is FAILED).\n    # Exit code: 0 when every line is OK, 1 when any line fails, 2 when $Folder/SHA256SUMS is missing.\n    # Run as: pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder <folder>\n    #     or: powershell -NoProfile -ExecutionPolicy Bypass -File packaging/checksums/verify.ps1 -Folder <folder>",
    "done_when": "`uv run pytest tests/packaging/checksum/test_sums.py tests/packaging/checksum/verify -n 2` passes, the system checks running where sha256sum, shasum or pwsh exist and skipped elsewhere. `uv run ruff check packaging/checksums` and `uv run ruff format --check packaging/checksums/sums.py` pass.",
    "interface": "Module packaging/checksums/sums.py. It is run by path with `uv run --no-project python packaging/checksums/sums.py`, uses the standard library only, and is never imported as a package. Tests load it with importlib.util.spec_from_file_location(\"sums\", <root>/packaging/checksums/sums.py).\n\nclass ChecksumFile:  (no base class)\n    NAME: ClassVar[str] = \"SHA256SUMS\"\n    CHUNK_SIZE_B: ClassVar[int] = 1048576\n    FOLDER: ClassVar[str] = \"release\"            # default of HSCAFFOLD_RELEASE_FOLDER\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None\n        # attributes: folder (Path), logger (Logger, getLogger(__name__) when None)\n    def kind(self, name: str) -> Optional[str]\n        # \"archive\" for hscaffold-*.tar.gz and hscaffold-*.zip, \"wheel\" for *.whl,\n        # \"sdist\" for harness_scaffold-*.tar.gz and harness-scaffold-*.tar.gz, None otherwise\n    def artefacts(self) -> List[Path]\n        # the regular files at the top of folder, sorted by name, SHA256SUMS left out\n        # Raises FileNotFoundError when folder does not exist.\n        # Raises ValueError when a file is of no kind (the message names it), or when one of the kinds\n        #   archive, wheel, sdist has no file (the message names the missing kinds).\n    def digest(self, path: Path) -> str\n        # lower-case hex SHA-256 of the file, read in CHUNK_SIZE_B chunks\n    def lines(self) -> List[str]\n        # one \"<digest>  <name>\" per artefact (two spaces, no newline), in artefacts() order; raises as artefacts()\n    def write(self) -> Path\n        # writes folder/SHA256SUMS in UTF-8 with \"\\n\" line endings on every system (newline=\"\\n\"),\n        # one line per artefact and a final newline, replacing an existing file; returns its path.\n        # A second run writes the same bytes. Raises as artefacts().\n    @staticmethod\n    def main() -> int\n        # logs to stderr at WARNING; the folder is HSCAFFOLD_RELEASE_FOLDER (FOLDER when unset or empty), relative to the\n        # working directory. On success writes \"Wrote SHA256SUMS with <n> lines in <folder>.\" to stdout, appends the same\n        # sentence to GITHUB_STEP_SUMMARY when it is set, and returns 0. On FileNotFoundError or ValueError writes the\n        # message to stdout and returns 1.\nif __name__ == \"__main__\":\n    sys.exit(ChecksumFile.main())\n\nScript packaging/checksums/verify.ps1 (Windows PowerShell 5.1 and PowerShell 7, the Get-FileHash comparison of REQ-T10-06):\n    param([Parameter(Mandatory = $true)][string]$Folder)\n    # Reads $Folder/SHA256SUMS. For each non-empty line \"<hex>  <name>\" (a leading \"*\" on the name is dropped), computes\n    # (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $Folder $name)).Hash and compares it with <hex>, ignoring case.\n    # Writes \"<name>: OK\" or \"<name>: FAILED\" to stdout for each line (a missing file is FAILED).\n    # Exit code: 0 when every line is OK, 1 when any line fails, 2 when $Folder/SHA256SUMS is missing.\n    # Run as: pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder <folder>\n    #     or: powershell -NoProfile -ExecutionPolicy Bypass -File packaging/checksums/verify.ps1 -Folder <folder>",
    "wave": 2
  },
  {
    "id": "K05",
    "title": "The credential scan of the release",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "packaging/checksums/scan.py"
    ],
    "brief": "Write packaging/checksums/scan.py (class SecretScan) exactly as the interface pins it, so that the tests of K02 pass.\n\nIt applies REQ-T10-06 criterion 6 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) and REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md):\n- no credential, token or private key is in any artefact or in SHA256SUMS;\n- a finding names the path and the kind, **never the value**, in stdout, stderr or a log line.\n\nThe patterns mirror the secret rules of src/hscaffold/conf/app.yaml (private-key, github-token, aws-key, api-key), plus GitLab and PyPI tokens. The private key needs a base64 body, so that the PEM header literals of bundled libraries are no finding. The script reads no YAML, since it runs with `uv run --no-project python` and the standard library only.\n\nWrite it like packaging/pypi/index.py:\n- standard library only (re, zipfile, tarfile, pathlib, logging, os, sys), run by path;\n- `from __future__ import annotations` then the standard library group under its comment;\n- a Google docstring listing every attribute, PATTERNS included, with Notes on why the value is never written;\n- Args, Returns and Raises on every method;\n- the logger as last constructor argument;\n- lazy logs: DEBUG per file scanned, INFO for the count, WARNING per finding with location and kind only, ERROR just before each raise;\n- the 28-`#` \"Publicly Exposed Methods\" banner, the static main() after the sync methods;\n- the `if __name__ == \"__main__\": sys.exit(SecretScan.main())` block;\n- no `|` union, no Any, British English, no em dash;\n- built-in exceptions only.\n\nRead every archive member in memory: the frozen archives are tens of megabytes. Do not touch sums.py, the workflow or the READMEs.\n\nInterface (the tests and the code meet on it): Module packaging/checksums/scan.py. It is run by path with `uv run --no-project python packaging/checksums/scan.py`, uses the standard library only, and is never imported as a package. Tests load it with importlib.util.spec_from_file_location(\"scan\", <root>/packaging/checksums/scan.py).\n\nclass SecretScan:  (no base class)\n    PATTERNS: ClassVar[Tuple[Tuple[str, str], ...]] = (\n        (\"private-key\", r\"-----BEGIN [A-Z ]*PRIVATE KEY-----[\\r\\n]+[A-Za-z0-9+/=]{40,}\"),\n        (\"github-token\", r\"\\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})\"),\n        (\"gitlab-token\", r\"\\bglpat-[A-Za-z0-9_-]{20,}\"),\n        (\"aws-key\", r\"\\bAKIA[0-9A-Z]{16}\\b\"),\n        (\"api-key\", r\"\\b(sk-[A-Za-z0-9_-]{20,}|xox[abprs]-[A-Za-z0-9-]{10,})\"),\n        (\"pypi-token\", r\"\\bpypi-AgEIcHlwaS5vcmc[A-Za-z0-9_-]{50,}\"),\n    )\n    FOLDER: ClassVar[str] = \"release\"            # default of HSCAFFOLD_RELEASE_FOLDER\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None\n        # attributes: folder (Path), logger (Logger, getLogger(__name__) when None)\n    def scan_bytes(self, location: str, data: bytes) -> List[Tuple[str, str]]\n        # decodes data as latin-1 and returns (location, kind) once for each kind whose pattern matches, in PATTERNS order;\n        # never returns or logs the matched text\n    def scan_file(self, path: Path) -> List[Tuple[str, str]]\n        # .zip and .whl: every member read through zipfile; .tar.gz: every regular member read through tarfile;\n        # the location of a member is \"<file name>!<member name>\". Any other file (SHA256SUMS included) is scanned\n        # whole, located by \"<file name>\".\n        # Raises zipfile.BadZipFile or tarfile.TarError for a broken archive.\n    def findings(self) -> List[Tuple[str, str]]\n        # scan_file of every regular file at the top of folder, files sorted by name\n        # Raises FileNotFoundError when folder does not exist.\n    @staticmethod\n    def main() -> int\n        # logs to stderr at WARNING; the folder is HSCAFFOLD_RELEASE_FOLDER (FOLDER when unset or empty).\n        # Any finding: writes one line \"<location>: <kind>\" per finding to stdout and returns 1.\n        # None: writes \"No credential in <n> files of <folder>.\" and returns 0.\n        # Missing folder: writes \"Missing release folder: <folder>.\" and returns 2.\n        # The matched text never appears in stdout, stderr or a log line.\nif __name__ == \"__main__\":\n    sys.exit(SecretScan.main())",
    "done_when": "`uv run pytest tests/packaging/checksum/scan -n 2` passes. `uv run ruff check packaging/checksums/scan.py` and `uv run ruff format --check packaging/checksums/scan.py` pass.",
    "interface": "Module packaging/checksums/scan.py. It is run by path with `uv run --no-project python packaging/checksums/scan.py`, uses the standard library only, and is never imported as a package. Tests load it with importlib.util.spec_from_file_location(\"scan\", <root>/packaging/checksums/scan.py).\n\nclass SecretScan:  (no base class)\n    PATTERNS: ClassVar[Tuple[Tuple[str, str], ...]] = (\n        (\"private-key\", r\"-----BEGIN [A-Z ]*PRIVATE KEY-----[\\r\\n]+[A-Za-z0-9+/=]{40,}\"),\n        (\"github-token\", r\"\\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})\"),\n        (\"gitlab-token\", r\"\\bglpat-[A-Za-z0-9_-]{20,}\"),\n        (\"aws-key\", r\"\\bAKIA[0-9A-Z]{16}\\b\"),\n        (\"api-key\", r\"\\b(sk-[A-Za-z0-9_-]{20,}|xox[abprs]-[A-Za-z0-9-]{10,})\"),\n        (\"pypi-token\", r\"\\bpypi-AgEIcHlwaS5vcmc[A-Za-z0-9_-]{50,}\"),\n    )\n    FOLDER: ClassVar[str] = \"release\"            # default of HSCAFFOLD_RELEASE_FOLDER\n    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None\n        # attributes: folder (Path), logger (Logger, getLogger(__name__) when None)\n    def scan_bytes(self, location: str, data: bytes) -> List[Tuple[str, str]]\n        # decodes data as latin-1 and returns (location, kind) once for each kind whose pattern matches, in PATTERNS order;\n        # never returns or logs the matched text\n    def scan_file(self, path: Path) -> List[Tuple[str, str]]\n        # .zip and .whl: every member read through zipfile; .tar.gz: every regular member read through tarfile;\n        # the location of a member is \"<file name>!<member name>\". Any other file (SHA256SUMS included) is scanned\n        # whole, located by \"<file name>\".\n        # Raises zipfile.BadZipFile or tarfile.TarError for a broken archive.\n    def findings(self) -> List[Tuple[str, str]]\n        # scan_file of every regular file at the top of folder, files sorted by name\n        # Raises FileNotFoundError when folder does not exist.\n    @staticmethod\n    def main() -> int\n        # logs to stderr at WARNING; the folder is HSCAFFOLD_RELEASE_FOLDER (FOLDER when unset or empty).\n        # Any finding: writes one line \"<location>: <kind>\" per finding to stdout and returns 1.\n        # None: writes \"No credential in <n> files of <folder>.\" and returns 0.\n        # Missing folder: writes \"Missing release folder: <folder>.\" and returns 2.\n        # The matched text never appears in stdout, stderr or a log line.\nif __name__ == \"__main__\":\n    sys.exit(SecretScan.main())",
    "wave": 2
  },
  {
    "id": "K06",
    "title": "The package-checksums workflow: sums, scan, provenance and the check on three systems",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      ".github/workflows/package-checksums.yml"
    ],
    "brief": "Write .github/workflows/package-checksums.yml exactly as the interface pins it, so that the tests of K03 pass. It is the release step of REQ-T10-06 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md).\n\nThe `checksums` job:\n- downloads the archives uploaded by package-binaries.yml (artefacts hscaffold-<os>-<arch>) and the wheel and source package uploaded by package-pypi.yml (artefact pypi-dist) into release/, from the run named by `run-id`, this run when it is empty;\n- writes SHA256SUMS with packaging/checksums/sums.py (criterion 1);\n- refuses a release holding a credential with packaging/checksums/scan.py (criterion 6, REQ-T08-03, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md);\n- signs the provenance of every artefact listed in SHA256SUMS with actions/attest-build-provenance@v2, GitHub's Sigstore-backed attestations (criterion 4, the proposed option of Q4, docs/specs/07-questions/q4-code-signing-of-the-binaries.md);\n- uploads release/ as release-checksums.\n\nThe `verify` job checks the sums on Linux, macOS and Windows with each system's tool, and proves that a changed byte fails (criterion 2).\n\nNo platform signing (criterion 5): no codesign, notarytool, signtool or Authenticode step, and no `secrets.` reference. Write the header comment and the step layout the way package-pypi.yml does. T9.07's release.yml (out of scope) will call this workflow, and D17 (docs/specs/06-decisions/distribution/d17-install-channels.md) gives the channels whose artefacts it covers.\n\nWrite the Tampered step so that it fails the job when the tampered check passes, and so that it works in Git Bash on Windows (pwsh is on every hosted runner). Do not change package-binaries.yml, package-pypi.yml, the scripts or the READMEs.\n\nInterface (the tests and the code meet on it): File .github/workflows/package-checksums.yml (YAML, no Python module). It opens with a comment that says what it does (T9.06, REQ-T10-06), as package-pypi.yml does.\n\nname: package-checksums\non (no other trigger):\n  workflow_call:\n    inputs:\n      run-id: {description: \"The run whose artefacts are summed, this run when empty.\", type: string, default: \"\", required: false}\n  workflow_dispatch:\n    inputs:\n      run-id: {description: \"The run whose artefacts are summed, this run when empty.\", type: string, default: \"\", required: false}\npermissions: {contents: read}\nconcurrency: {group: \"package-checksums-${{ github.ref }}\", cancel-in-progress: false}\njobs, in this order: checksums, verify\n\njob checksums:\n  name: Checksums\n  runs-on: ubuntu-latest\n  timeout-minutes: 15\n  permissions: {contents: read, actions: read, id-token: write, attestations: write}\n  steps, in order:\n    1. {uses: actions/checkout@v5}\n    2. {uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}\n    3. name: Archives\n       uses: actions/download-artifact@v4\n       with: {pattern: \"hscaffold-*\", merge-multiple: true, path: release, run-id: \"${{ inputs.run-id || github.run_id }}\", github-token: \"${{ github.token }}\"}\n    4. name: Wheel and source package\n       uses: actions/download-artifact@v4\n       with: {name: pypi-dist, path: release, run-id: \"${{ inputs.run-id || github.run_id }}\", github-token: \"${{ github.token }}\"}\n    5. name: Sums\n       env: {HSCAFFOLD_RELEASE_FOLDER: release}\n       run: uv run --no-project python packaging/checksums/sums.py\n    6. name: Secrets\n       env: {HSCAFFOLD_RELEASE_FOLDER: release}\n       run: uv run --no-project python packaging/checksums/scan.py\n    7. name: Provenance\n       uses: actions/attest-build-provenance@v2\n       with: {subject-checksums: release/SHA256SUMS}\n    8. name: Upload\n       uses: actions/upload-artifact@v4\n       with: {name: release-checksums, path: release, if-no-files-found: error, retention-days: 7}\n\njob verify:\n  name: \"Verify · ${{ matrix.os }}\"\n  needs: checksums\n  runs-on: \"${{ matrix.os }}\"\n  timeout-minutes: 15\n  permissions: {contents: read}\n  strategy: {fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}\n  steps, in order:\n    1. {uses: actions/checkout@v5}\n    2. {uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}\n    3. name: Linux\n       if: \"runner.os == 'Linux'\"\n       shell: bash\n       working-directory: release\n       run: sha256sum -c SHA256SUMS\n    4. name: macOS\n       if: \"runner.os == 'macOS'\"\n       shell: bash\n       working-directory: release\n       run: shasum -a 256 -c SHA256SUMS\n    5. name: Windows\n       if: \"runner.os == 'Windows'\"\n       shell: pwsh\n       run: ./packaging/checksums/verify.ps1 -Folder release\n    6. name: Tampered\n       shell: bash\n       run: a script that does the following:\n         - copies release/ to tampered/;\n         - appends one byte to the first file named in tampered/SHA256SUMS;\n         - runs the check of its system, chosen by \"$RUNNER_OS\": `sha256sum -c SHA256SUMS` or `shasum -a 256 -c SHA256SUMS` in tampered/, or `pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder tampered`;\n         - exits 1 when that check passes.\n       Its run text holds \"tampered\", \"RUNNER_OS\", \"sha256sum -c\", \"shasum -a 256 -c\" and \"verify.ps1\".\n\nThe whole file holds no \"secrets.\", and none of \"codesign\", \"notarytool\", \"signtool\" or \"Set-AuthenticodeSignature\": no credential, and no platform signing while Q4 is open.",
    "done_when": "`uv run pytest tests/packaging/checksum/test_workflow.py -n 2` passes. `python3 -c \"import yaml; yaml.safe_load(open('.github/workflows/package-checksums.yml', encoding='utf-8'))\"` exits 0.",
    "interface": "File .github/workflows/package-checksums.yml (YAML, no Python module). It opens with a comment that says what it does (T9.06, REQ-T10-06), as package-pypi.yml does.\n\nname: package-checksums\non (no other trigger):\n  workflow_call:\n    inputs:\n      run-id: {description: \"The run whose artefacts are summed, this run when empty.\", type: string, default: \"\", required: false}\n  workflow_dispatch:\n    inputs:\n      run-id: {description: \"The run whose artefacts are summed, this run when empty.\", type: string, default: \"\", required: false}\npermissions: {contents: read}\nconcurrency: {group: \"package-checksums-${{ github.ref }}\", cancel-in-progress: false}\njobs, in this order: checksums, verify\n\njob checksums:\n  name: Checksums\n  runs-on: ubuntu-latest\n  timeout-minutes: 15\n  permissions: {contents: read, actions: read, id-token: write, attestations: write}\n  steps, in order:\n    1. {uses: actions/checkout@v5}\n    2. {uses: astral-sh/setup-uv@v6, with: {python-version: \"3.11\", enable-cache: true}}\n    3. name: Archives\n       uses: actions/download-artifact@v4\n       with: {pattern: \"hscaffold-*\", merge-multiple: true, path: release, run-id: \"${{ inputs.run-id || github.run_id }}\", github-token: \"${{ github.token }}\"}\n    4. name: Wheel and source package\n       uses: actions/download-artifact@v4\n       with: {name: pypi-dist, path: release, run-id: \"${{ inputs.run-id || github.run_id }}\", github-token: \"${{ github.token }}\"}\n    5. name: Sums\n       env: {HSCAFFOLD_RELEASE_FOLDER: release}\n       run: uv run --no-project python packaging/checksums/sums.py\n    6. name: Secrets\n       env: {HSCAFFOLD_RELEASE_FOLDER: release}\n       run: uv run --no-project python packaging/checksums/scan.py\n    7. name: Provenance\n       uses: actions/attest-build-provenance@v2\n       with: {subject-checksums: release/SHA256SUMS}\n    8. name: Upload\n       uses: actions/upload-artifact@v4\n       with: {name: release-checksums, path: release, if-no-files-found: error, retention-days: 7}\n\njob verify:\n  name: \"Verify · ${{ matrix.os }}\"\n  needs: checksums\n  runs-on: \"${{ matrix.os }}\"\n  timeout-minutes: 15\n  permissions: {contents: read}\n  strategy: {fail-fast: false, matrix: {os: [ubuntu-latest, macos-latest, windows-latest]}}\n  steps, in order:\n    1. {uses: actions/checkout@v5}\n    2. {uses: actions/download-artifact@v4, with: {name: release-checksums, path: release}}\n    3. name: Linux\n       if: \"runner.os == 'Linux'\"\n       shell: bash\n       working-directory: release\n       run: sha256sum -c SHA256SUMS\n    4. name: macOS\n       if: \"runner.os == 'macOS'\"\n       shell: bash\n       working-directory: release\n       run: shasum -a 256 -c SHA256SUMS\n    5. name: Windows\n       if: \"runner.os == 'Windows'\"\n       shell: pwsh\n       run: ./packaging/checksums/verify.ps1 -Folder release\n    6. name: Tampered\n       shell: bash\n       run: a script that does the following:\n         - copies release/ to tampered/;\n         - appends one byte to the first file named in tampered/SHA256SUMS;\n         - runs the check of its system, chosen by \"$RUNNER_OS\": `sha256sum -c SHA256SUMS` or `shasum -a 256 -c SHA256SUMS` in tampered/, or `pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder tampered`;\n         - exits 1 when that check passes.\n       Its run text holds \"tampered\", \"RUNNER_OS\", \"sha256sum -c\", \"shasum -a 256 -c\" and \"verify.ps1\".\n\nThe whole file holds no \"secrets.\", and none of \"codesign\", \"notarytool\", \"signtool\" or \"Set-AuthenticodeSignature\": no credential, and no platform signing while Q4 is open.",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "READMEs: packaging and the CI workflows",
    "agent": "doc-writer",
    "depends_on": [
      "K04",
      "K05",
      "K06"
    ],
    "files": [
      "packaging/README.md",
      ".github/workflows/README.md"
    ],
    "brief": "Update the two READMEs of the folders this ticket changes (TKT-29), in the shape of the `readme` skill (.claude/skills/readme/) and in plain British English with no em dash. Never touch a .graphify/ folder and never draw a graph: graphs are drawn when the phase ends.\n\n1. packaging/README.md:\n   - **Status note:** the checksums, the credential scan and the signed provenance are built. Platform signing is not built while Q4 (docs/specs/07-questions/q4-code-signing-of-the-binaries.md) is open. Say that the binaries are unsigned and why a system may warn (REQ-T10-06 criterion 5). The manual's page on verifying provenance stays T9.08's.\n   - **Delivers table:** add REQ-T10-06 (docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) and REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).\n   - **Business logic bullets:** every artefact has a checksum (NFR-SEC-09 of docs/specs/05-non-functional/security.md); a changed file fails the check on every system; no credential ships; provenance is signed by the pipeline.\n   - **How it works:** a new sub-section \"The checksums\" with a Mermaid flowchart (download, sums.py, scan.py, attest-build-provenance, upload, the verify matrix with the tampered check) and numbered steps.\n   - **Class table:** rows for ChecksumFile (sums.py), SecretScan (scan.py) and verify.ps1.\n   - **Structure tree:** add checksums/ with its three files.\n   - **Usage:** writing and checking SHA256SUMS by hand on each system (sha256sum -c, shasum -a 256 -c, pwsh -File packaging/checksums/verify.ps1 -Folder release).\n   - **Testing:** `uv run pytest tests/packaging/checksum -n 2`.\n   - **Related documentation:** links to REQ-T10-06, Q4, REQ-T08-03, D17 (docs/specs/06-decisions/distribution/d17-install-channels.md) and T10 (docs/specs/03-technical/t10-distribution/README.md).\n   - **The \"Proposed\" closing paragraph:** remove signing from the not-built list, but keep platform signing in it.\n2. .github/workflows/README.md:\n   - the table row for package-checksums.yml (name, triggers with the run-id input, jobs checksums and verify);\n   - the Mermaid flow;\n   - a numbered section per job;\n   - the permissions (actions: read, id-token: write and attestations: write on checksums only);\n   - HSCAFFOLD_RELEASE_FOLDER in the variables table;\n   - the structure tree;\n   - a note that T9.07's release pipeline calls it.\n\nRead the final packaging/checksums/ files and .github/workflows/package-checksums.yml, and describe only what they do.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder packaging` and `python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` print nothing for these two READMEs. Every link in them resolves.",
    "interface": "",
    "wave": 3
  }
]
```

</details>

# 🎫 Plan T1.04: Drift check of hand-edited files

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T07-04](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)
- [📝 UC-F3-04](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)
- [📌 REQ-T07-05](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)
- [📌 REQ-T07-02: Manifest of managed files](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)
- [📏 BR-F3-03: A hand-edited managed file fails the drift check and is never overwritten silently](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)
- [📏 BR-F3-02: An override is never overwritten](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)
- [🗃️ E-F3-01: Manifest of managed files](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [📜 D15: Managed files plus overrides](../../specs/06-decisions/product/d15-managed-files-plus-overrides.md)
- [⚙️ T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📑 Summary

T1.04 builds the drift check of managed files in 12 tasks over four waves. Wave 1 has five test-writer tasks, one per behaviour. Wave 2 builds the DriftFinding model and the content hash. Wave 3 builds the DriftReport model. Wave 4 builds the DriftCheck and the DriftReportPrinter. Two doc-writer tasks come last, one per README.

The hash follows REQ-T07-05: one leading byte order mark removed, CRLF turned to LF, read in chunks. T1.01 leaves the hash of a file to T1.04, so this ticket builds it as a class of its own.

The manifest belongs to T1.02, which is in the same sprint and so is not a prerequisite. The check therefore takes the manifest's mapping of path to hash and writes nothing. It lists drifted, missing and unreadable files in a frozen Pydantic report, whose exit code is 0 when clean and 1 otherwise (ExitCode of T0.06).

A printer writes only "No drift." for a clean report, or one line per finding with its fix, as in the drift block of S-F3-02. The report models go in src/hscaffold/models/managed/ under D37. The logic goes in src/hscaffold/managed/digests/, drift/ and drift/. No shared file is changed: pyproject.toml and uv.lock stay as they are, and the container READMEs are left to the run.

## 🧐 Assumptions

- Exit codes (0 clean, 1 drift or missing, 2 not installed or manifest error) are Proposed in UC-F3-04; the ticket requires only non-zero on drift, as the roadmap row says.
- The roadmap row names no budget; NFR-PERF-02 and the platforms page are listed because REQ-T07-04 and UC-F3-04 give the measures, not as a gate of the done-when.
- The command line (doctor --drift-only) belongs to T1.10, so this ticket delivers the class only.
- REQ-T07-04 criterion 7 (outdated template) and exit code 2 for a missing or invalid manifest are left out as not in the roadmap row's done-when.
- I could not run check_ticket.py or spec_ids.py (no shell tool available); links were built by hand from the file paths. docs/technical/ holds no relevant page, so the technical pages are the repository layout and T7 of docs/specs/03-technical/.
- I created tests-evidences/ with an empty .gitkeep file, since no tool could make an empty folder.
- The manifest's model, file and reader are T1.02's, which is in the same sprint and so is not a prerequisite of T1.04 (D33). DriftCheck therefore takes the manifest's mapping of path (E-F3-01 files[].path) to hash (files[].hash) and reads no manifest file. T1.10 (doctor) will build that mapping from T1.02's manifest.
- T1.01 lists 'the hash of a file' as T1.04's, while T1.02 expects to reuse it. T1.02 builds it as ContentDigest in src/hscaffold/managed/digests/digest.py (REQ-T07-05, the engine's one hasher); this ticket adds of_file, which reads a file in chunks, to that class.
- The normalisation follows REQ-T07-05 criterion 2 to the letter: CRLF becomes LF and one leading UTF-8 byte order mark is removed. A lone CR and a byte order mark anywhere else are kept.
- Checking a path outside the root, a duplicate path or a malformed hash is the manifest's validation (E-F3-01, REQ-T07-02, T1.02). DriftCheck takes its mapping as given.
- Exit codes come from ExitCode of hscaffold.exceptions.enums: 0 (SUCCESS) when clean, 1 (FAILURE) on drift, missing or unreadable files. Exit code 2 and the 'outdated' verdict of REQ-T07-04 criterion 7 are out of scope, as TICKET.md says.
- An unreadable managed file is a finding of its own state, with the system's reason as its detail, as UC-F3-04 E3 says ('listed as unreadable with the system's reason, and counts as a failure').
- The drift lines and their fixes follow the S-F3-02 mock-up, whose wording is Proposed. The specifications give no fix for an unreadable file, so the printer says 'Make the file readable, then run the check again.'
- The overrides folder path .hscaffold/overrides/ is Proposed (E-F3-01, E-F3-02). The check never reads files outside its mapping, so a changed override is never drift (BR-F3-03, UC-F3-04 A1).
- A finding holds no scope: the check runs on one scope's root, and doctor (T1.10) labels the scope of each block.
- The drift result is held in Pydantic models in src/hscaffold/models/managed/, as D37 requires of every data holder, although TICKET.md names only src/hscaffold/managed/ and tests/managed/. The new models package gets its own README, as models/config/ has.
- NFR-PERF-02 (about one second for a few hundred files) and the three-system run are not gates of this ticket (TICKET.md assumptions). The hash is read in chunks, as UC-F3-04 asks, and no timing test is planned.
- The container READMEs (src/hscaffold/README.md, src/hscaffold/models/README.md) and their graphs are left to the run (TKT-29, TKT-16). pyproject.toml and uv.lock do not change, as the code uses only the standard library, pydantic and rich, which are already dependencies.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | 5 of 5 |
| 2 | [K06](#k06), [K08](#k08) | 2 of 2 |
| 3 | [K07](#k07) | 1 of 1 |
| 4 | [K09](#k09), [K10](#k10), [K12](#k12) | 3 of 3 |
| 5 | [K11](#k11) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of DriftState and the DriftFinding model | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests of the DriftReport model | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K03](#k03) Tests of the content hash (line endings and byte order mark) | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K04](#k04) Tests of the DriftCheck (drifted, missing, overrides, line endings, read-only) | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Tests of the DriftReportPrinter (No drift., listed files with their fix) | 🧪 test-writer | none | [K10](#k10) |
| 2 | [K06](#k06) DriftState and the DriftFinding model with its exceptions | 🐍 implementer | [K01](#k01) | [K07](#k07), [K12](#k12) |
| 2 | [K08](#k08) The content hash of a managed file | 🐍 implementer | [K03](#k03) | [K09](#k09), [K11](#k11) |
| 3 | [K07](#k07) The DriftReport model with its exceptions | 🐍 implementer | [K02](#k02), [K06](#k06) | [K09](#k09), [K10](#k10), [K12](#k12) |
| 4 | [K09](#k09) The DriftCheck class | 🐍 implementer | [K04](#k04), [K07](#k07), [K08](#k08) | [K11](#k11) |
| 4 | [K10](#k10) The DriftReportPrinter class | 🐍 implementer | [K05](#k05), [K07](#k07) | [K11](#k11) |
| 4 | [K12](#k12) README and code graph of src/hscaffold/models/managed | 📝 doc-writer | [K06](#k06), [K07](#k07) | none |
| 5 | [K11](#k11) README and code graph of src/hscaffold/managed | 📝 doc-writer | [K08](#k08), [K09](#k09), [K10](#k10) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of DriftState and the DriftFinding model"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the DriftReport model"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the content hash (line endings and byte order mark)"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the DriftCheck (drifted, missing, overrides, line endings, read-only)"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the DriftReportPrinter (No drift., listed files with their fix)"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>DriftState and the DriftFinding model with its exceptions"]:::implementer
    K08["K08 · 🐍 implementer<br/>The content hash of a managed file"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K07["K07 · 🐍 implementer<br/>The DriftReport model with its exceptions"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The DriftCheck class"]:::implementer
    K10["K10 · 🐍 implementer<br/>The DriftReportPrinter class"]:::implementer
    K12["K12 · 📝 doc-writer<br/>README and code graph of src/hscaffold/models/managed"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K11["K11 · 📝 doc-writer<br/>README and code graph of src/hscaffold/managed"]:::doc_writer
  end
  K01 --> K06
  K03 --> K08
  K02 --> K07
  K06 --> K07
  K04 --> K09
  K07 --> K09
  K08 --> K09
  K05 --> K10
  K07 --> K10
  K06 --> K12
  K07 --> K12
  K08 --> K11
  K09 --> K11
  K10 --> K11
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of DriftState and the DriftFinding model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/models/managed/drift/findings/test_enums.py`
- `tests/models/managed/drift/findings/test_drift_finding.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/models/managed/drift/findings/test_enums.py tests/models/managed/drift/findings/test_drift_finding.py` collects both files, and the only error is the import of hscaffold.models.managed.drift, which is not written yet and is named by the pinned interface. Report that error.

**Brief:**

Write the tests, first, of the enum DriftState and the Pydantic model DriftFinding: one managed file that failed the drift check, with its path, its state (drifted, missing, unreadable) and the system's reason when it cannot be read.

Specifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: drifted, missing (E4) and unreadable (E3) files), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01: files[].path relative to root with '/'; an entry's file is clean, drifted or missing), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md (models by domain and entity, D37).

What to write:
- tests/models/managed/drift/findings/test_enums.py: one class TestEnums. It checks DriftState's members and values (drifted, missing, unreadable, kebab-case), that it is a StrEnum and that its values are unique.
- tests/models/managed/drift/findings/test_drift_finding.py: one class TestDriftFinding with the six model tests of AGENT.md (Tests): test_defaults (detail is None), test_full_valid_construction, test_none_becomes_the_default (detail=None), test_rejects_bad_values (parametrised: a path that is empty, blank or not a str raises SEDriftFindingInvalidPath; a state that is no DriftState value raises SEDriftFindingInvalidState; a detail that is empty, blank or not a str raises SEDriftFindingInvalidDetail), test_rejects_unknown_keys (pydantic.ValidationError), test_round_trip (model_validate(model_dump()) and model_dump(mode='json') round trips). Add tests that a path and a detail are stripped, that a state given as its value becomes the DriftState member, and that the model is frozen.

Rules: AGENT.md 'Tests' (test_&lt;subject>.py, one Test&lt;Subject> class per file, no __init__.py, test names as sentences, the specific exception asserted, pytest.mark.parametrize, no unittest.mock). Import the exceptions from the package hscaffold.models.managed.drift.findings.exceptions. Write only these files: do not create source modules.

Interface (the tests and the code meet on it): hscaffold.models.managed.drift.findings.enums (src/hscaffold/models/managed/drift/findings/enums.py):
- @unique class DriftState(StrEnum): DRIFTED = "drifted"; MISSING = "missing"; UNREADABLE = "unreadable". Members sorted by name, each listed under Attributes:.

hscaffold.models.managed.drift.findings.drift_finding (src/hscaffold/models/managed/drift/findings/drift_finding.py):
- class DriftFinding(pydantic.BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). One managed file that failed the drift check.
  - path: str = Field(description=...), required. The managed file's path relative to the scope's root, with "/" (E-F3-01 files[].path). validate_path(mode="before"): a str, stripped, non-empty; anything else (not a str, empty, blank) raises SEDriftFindingInvalidPath.
  - state: DriftState = Field(description=...), required. validate_state(mode="before"): a DriftState, or the value of one ("drifted", "missing", "unreadable"); anything else raises SEDriftFindingInvalidState.
  - detail: Optional[str] = Field(default=None, description=...). The system's reason when the file cannot be read. validate_detail(mode="before"): None stays None; a str is stripped and must be non-empty; anything else (not a str, empty, blank) raises SEDriftFindingInvalidDetail.
  - Unknown keys raise pydantic.ValidationError (extra="forbid"). No @classmethod: validators are @field_validator(&lt;field>, mode="before") taking (cls, value: JsonValue).

hscaffold.models.managed.drift.findings.exceptions (package __init__.py re-exporting, in a sorted __all__, the classes of drift_finding_exceptions.py):
- class SEInvalidDriftFindingException(SEInvalidModelException)  (first in the file)
- class SEDriftFindingInvalidDetail(SEInvalidDriftFindingException)
- class SEDriftFindingInvalidPath(SEInvalidDriftFindingException)
- class SEDriftFindingInvalidState(SEInvalidDriftFindingException)
Each is raised as Cls(cause: str, action: str) (SEException of hscaffold.exceptions), for example SEDriftFindingInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string."); EXIT_CODE is ExitCode.USAGE, inherited from SEInvalidModelException.

### <a id="k02"></a>K02: Tests of the DriftReport model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/models/managed/drift/reports/test_drift_report.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/models/managed/drift/reports/test_drift_report.py` collects the file, and the only error is the import of hscaffold.models.managed (drift or drift), which is not written yet and is named by the pinned interface. Report that error.

**Brief:**

Write the tests, first, of the Pydantic model DriftReport: the verdict of one drift check of one scope, the list of drift findings with the exit code it gives.

Specifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04: exit 1 when a file is listed, 0 when nothing changed), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04 postconditions: clean exit 0, drift exit 1), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01: one entry per path, sorted by path). Layout: docs/specs/03-technical/repository-layout.md.

What to write: tests/models/managed/drift/reports/test_drift_report.py, one class TestDriftReport with the six model tests of AGENT.md: test_defaults (findings == [], is_clean True, exit_code ExitCode.SUCCESS), test_full_valid_construction, test_none_becomes_the_default (findings=None gives []), test_rejects_bad_values (parametrised: a findings value that is not a list or a tuple, an item that is neither a DriftFinding nor a dict, and two findings with the same path all raise SEDriftReportInvalidFindings), test_rejects_unknown_keys (pydantic.ValidationError), test_round_trip (model_validate(model_dump()) and model_dump(mode='json')). Add tests that: the findings come back sorted by path whatever the input order; a dict item is built into a DriftFinding; a dict item with a bad path raises SEDriftFindingInvalidPath unchanged; a report with one finding is not clean and its exit_code is ExitCode.FAILURE (int value 1); the model is frozen.

Build DriftFinding values in the test (DriftFinding(path=..., state=DriftState.DRIFTED)). Rules: AGENT.md 'Tests' (one Test&lt;Subject> class, no __init__.py, test names as sentences, the specific exception asserted, parametrize, no unittest.mock). ExitCode is hscaffold.exceptions.enums.ExitCode. Write only this file.

Interface (the tests and the code meet on it): Builds on hscaffold.models.managed.drift (another task): DriftState(StrEnum) with DRIFTED = "drifted", MISSING = "missing", UNREADABLE = "unreadable" in hscaffold.models.managed.drift.findings.enums; DriftFinding(pydantic.BaseModel, frozen, extra="forbid") with path: str, state: DriftState, detail: Optional[str] = None in hscaffold.models.managed.drift.findings.drift_finding; its exceptions SEDriftFindingInvalidPath, SEDriftFindingInvalidState and SEDriftFindingInvalidDetail in hscaffold.models.managed.drift.findings.exceptions.

hscaffold.models.managed.drift.reports.drift_report (src/hscaffold/models/managed/drift/reports/drift_report.py):
- class DriftReport(pydantic.BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). The verdict of one drift check of one scope.
  - findings: List[DriftFinding] = Field(default_factory=list, description=...). validate_findings(mode="before"), a @field_validator taking (cls, value: JsonValue), no @classmethod: None becomes []; a list or a tuple whose items are DriftFinding instances or dicts (a dict is built with DriftFinding.model_validate, so a bad dict raises its DriftFinding exception unchanged) is returned as a list sorted by path; any other value, an item that is neither a DriftFinding nor a dict, or two findings with the same path raise SEDriftReportInvalidFindings.
  - @property is_clean -> bool: True when findings is empty.
  - @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode): ExitCode.SUCCESS (0) when is_clean, else ExitCode.FAILURE (1).
  - Unknown keys raise pydantic.ValidationError (extra="forbid").

hscaffold.models.managed.drift.reports.exceptions (package __init__.py re-exporting, in a sorted __all__, the classes of drift_report_exceptions.py):
- class SEInvalidDriftReportException(SEInvalidModelException)  (first in the file)
- class SEDriftReportInvalidFindings(SEInvalidDriftReportException)
Raised as Cls(cause: str, action: str), for example SEDriftReportInvalidFindings(f"Invalid findings: {value!r}.", "Must be a list of drift findings with distinct paths."); EXIT_CODE is ExitCode.USAGE, inherited.

### <a id="k03"></a>K03: Tests of the content hash (line endings and byte order mark)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/managed/digests/test_digest.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/managed/digests/test_digest.py` collects the file, and the only error is the import of hscaffold.managed.digests.digest, which is not written yet and is named by the pinned interface. Report that error.

**Brief:**

Add to tests/managed/digests/test_digest.py, which T1.02 wrote, the tests, first, of ContentDigest.of_file and of the logger argument; keep T1.02's tests of of unchanged. ContentDigest is the hash of a managed file's content: the sha256 of the content after CRLF is turned to LF and a leading byte order mark is removed, with 'sha256:' in front. It must give the same hash on Windows, macOS and Linux.

Specifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (REQ-T07-05, criteria 2 and 3), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01: files[].hash 'sha256:...'), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04 criterion 4), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04 A4 and its note: files hashed in chunks), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md (managed/ holds the drift check, T7).

What to write: tests/managed/digests/test_digest.py, one class TestContentDigest. Compute expected values in the test with hashlib.sha256 directly. Cover:
- of of LF content is 'sha256:' + hashlib.sha256(content).hexdigest(), 64 lowercase hex characters;
- the same text with CRLF, with a leading UTF-8 byte order mark, or both, hashes equal to the LF text without a BOM;
- a lone CR is kept, so 'a\rb' differs from 'a\nb';
- a BOM that is not at the start is kept;
- any change of text gives another hash;
- normalise returns the normalised bytes;
- of_file on files written in binary in tmp_path equals of of their bytes: LF, CRLF and BOM files, an empty file, and a file over CHUNK_SIZE_BYTES. Include one where a CRLF straddles a chunk boundary, for example b'a' * (ContentDigest.CHUNK_SIZE_BYTES - 1) + b'\r\n' + b'b';
- of_file leaves the file's bytes unchanged;
- of_file on a missing path raises FileNotFoundError, and on a folder raises an OSError.

Rules: AGENT.md 'Tests' (one Test&lt;Subject> class, no __init__.py, test names as sentences, parametrize, no unittest.mock, real files in tmp_path). Write only this file.

Interface (the tests and the code meet on it): hscaffold.managed.digests.digest (src/hscaffold/managed/digests/digest.py):
- class ContentDigest: the hash of a managed file's content after the normalisation of REQ-T07-05.
  - PREFIX: ClassVar[str] = "sha256:"
  - BYTE_ORDER_MARK: ClassVar[bytes] = b"\xef\xbb\xbf"
  - CHUNK_SIZE_BYTES: ClassVar[int] = 65536
  - def __init__(self, logger: Optional[Logger] = None) -> None   (self.logger = logger if logger else getLogger(__name__))
  - def normalise(self, content: bytes) -> bytes: removes one leading UTF-8 byte order mark, then replaces every b"\r\n" with b"\n"; a lone b"\r", a byte order mark that is not at the start and every other byte are kept.
  - def of(self, content: bytes) -> str: "sha256:" followed by hashlib.sha256(self.normalise(content)).hexdigest() (64 lowercase hexadecimal characters).
  - def of_file(self, path: Path) -> str: the same value as self.of(path.read_bytes()), computed by reading the file in binary in chunks of CHUNK_SIZE_BYTES, so that a b"\r\n" split across two chunks is still one line ending and only a byte order mark at the very start of the file is removed. It writes nothing. An OSError from opening or reading the file (FileNotFoundError, IsADirectoryError, PermissionError...) is not caught: it reaches the caller unchanged.
  - Raises no exception of its own.

### <a id="k04"></a>K04: Tests of the DriftCheck (drifted, missing, overrides, line endings, read-only)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/managed/drift/test_drift_check.py`
- `tests/managed/drift/conftest.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/managed/drift/test_drift_check.py` collects the file, and the only error is the import of hscaffold.managed.drift.drift_check or hscaffold.models.managed, which are not written yet and are named by the pinned interface. Report that error.

**Brief:**

Write the tests, first, of DriftCheck. It compares each managed file of a scope with its hash in the manifest, lists every file edited by hand, missing or unreadable, and writes nothing. These tests carry the ticket's acceptance criteria 1, 2, 3, 4 and 6.

Specifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (REQ-T07-05), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md (REQ-T07-02), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: main flow, A1, A4, E3, E4, postconditions), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md (BR-F3-02), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md.

What to write: tests/managed/drift/test_drift_check.py, one class TestDriftCheck, with the fixtures it needs in tests/managed/drift/conftest.py. A fixture builds a scope in tmp_path: a few managed files written in binary with LF endings, in nested folders such as .claude/agents/planner.md and CLAUDE.md, plus an overrides folder .hscaffold/overrides/ with one file. It also builds the expected mapping {relative path with '/': 'sha256:' + hashlib.sha256(lf_bytes).hexdigest()}, computed with hashlib in the test. Cases:
1. Nothing changed: the report is clean, findings == [] and exit_code == ExitCode.SUCCESS (0).
2. A managed file edited by hand: it is listed with DriftState.DRIFTED and exit_code is ExitCode.FAILURE (1).
3. A managed file deleted: it is listed with DriftState.MISSING and exit 1.
4. Only the override file changed (or a new file added in .hscaffold/overrides/): there is no drift and exit 0.
5. A managed file rewritten with CRLF endings, with a leading UTF-8 byte order mark, or both, and the same text otherwise: there is no drift (parametrised).
6. A folder in place of a managed file: it is listed with DriftState.UNREADABLE, with a non-empty detail.
7. Several problems at once: every one is listed, sorted by path, with its own state.
8. Read-only: before and after check(), the set of files under tmp_path, their bytes and their st_mtime_ns are equal, and no file is created.
9. No network and no credential: with socket.socket.connect and socket.create_connection monkeypatched to raise, and the environment cleared of credential variables (GITHUB_TOKEN, GH_TOKEN, ANTHROPIC_API_KEY...), check() still gives the right verdict.
10. An empty expected mapping gives a clean report.

Rules: AGENT.md 'Tests' (one Test&lt;Subject> class per file, fixtures in conftest.py, no __init__.py, test names as sentences, parametrize, real files, no unittest.mock; pytest's monkeypatch is allowed). Write only these files.

Interface (the tests and the code meet on it): Builds on (other tasks):
- hscaffold.managed.digests.digest.ContentDigest: __init__(self, logger: Optional[Logger] = None) -> None; of_file(self, path: Path) -> str returns "sha256:" + the sha256 hex digest of the file's content with one leading UTF-8 byte order mark removed and every CRLF turned to LF; an OSError from opening or reading reaches the caller unchanged.
- hscaffold.models.managed.drift.findings.enums.DriftState(StrEnum): DRIFTED = "drifted", MISSING = "missing", UNREADABLE = "unreadable".
- hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(pydantic.BaseModel, frozen, extra="forbid"): path: str, state: DriftState, detail: Optional[str] = None.
- hscaffold.models.managed.drift.reports.drift_report.DriftReport(pydantic.BaseModel, frozen, extra="forbid"): findings: List[DriftFinding] = [] (kept sorted by path); @property is_clean -> bool; @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode), ExitCode.SUCCESS (0) when clean, else ExitCode.FAILURE (1).

hscaffold.managed.drift.drift_check (src/hscaffold/managed/drift/drift_check.py):
- class DriftCheck: compares each managed file of one scope with its hash in the manifest, and writes nothing.
  - def __init__(self, root: Path, expected: Mapping[str, str], hasher: Optional[ContentDigest] = None, logger: Optional[Logger] = None) -> None. root: the scope's root folder. expected: each managed file's path relative to root, with "/" (E-F3-01 files[].path), mapped to its manifest hash "sha256:&lt;64 hex>" (files[].hash). Attributes: root, expected, hasher (ContentDigest() when None), logger.
  - def check(self) -> DriftReport. For each path of expected, in sorted order, it takes the file root.joinpath(*path.split("/")):
    - it does not exist: DriftFinding(path=path, state=DriftState.MISSING);
    - it exists but opening or reading it raises OSError (a folder in its place included): DriftFinding(path=path, state=DriftState.UNREADABLE, detail=error.strerror or type(error).__name__);
    - self.hasher.of_file(file) differs from expected[path]: DriftFinding(path=path, state=DriftState.DRIFTED);
    - equal: clean, not listed.
    Returns DriftReport(findings=[...]); an empty expected gives a clean report. It raises no exception for a file. It reads no file that is not a key of expected (the overrides folder .hscaffold/overrides/ included). It creates, changes and deletes nothing, opens no network connection, and reads no credential or environment variable. It logs DEBUG for each file and INFO for the counts (checked, drifted, missing, unreadable).
  - It has no run, start or stop method (it is not a runnable).

### <a id="k05"></a>K05: Tests of the DriftReportPrinter (No drift., listed files with their fix)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/managed/drift/test_drift_report_printer.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/managed/drift/test_drift_report_printer.py` collects the file, and the only error is the import of hscaffold.managed.drift.drift_report_printer or hscaffold.models.managed, which are not written yet and are named by the pinned interface. Report that error.

**Brief:**

Write the tests, first, of DriftReportPrinter. It prints a drift report through the terminal console of T0.09: only a short 'No drift.' when nothing changed, otherwise each listed file with its reason and the fix. This is the drift block of S-F3-02 and the ticket's acceptance criterion 5, plus the listing of criteria 1 and 2.

Specifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04, criteria 1, 2 and 5), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: step 5, A2, E3, E4, acceptance 6: plain text with no colour code under NO_COLOR and no TTY), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md (S-F3-02, drift line 'path and reason (edited by hand, missing, unreadable)' and the fix line), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15).

What to write: tests/managed/drift/test_drift_report_printer.py, one class TestDriftReportPrinter, with the fixtures in tests/managed/drift/conftest.py. A fixture builds a plain console on an io.StringIO: TerminalConsole(probe=ModeProbe(environment={'TERM': 'xterm-256color', 'COLUMNS': '120', 'NO_COLOR': '1'}, stdout=stream, stdin=io.StringIO(), plain=True)), as tests/terminal/consoles/conftest.py does. Cases:
- A clean DriftReport(): stdout is exactly 'No drift.\n'.
- A drifted finding: stdout holds its path and 'edited by hand' on one line, and FIXES[DriftState.DRIFTED] after it.
- A missing finding: path and 'missing', then 'Run hscaffold upgrade.'.
- An unreadable finding with detail 'Permission denied': path, 'unreadable' and '(Permission denied)'.
- Several findings are printed in the report's order (sorted by path), each followed by its fix, and 'No drift.' never appears.
- The plain output holds no ESC character.
- REASONS and FIXES have one entry per DriftState member.
Assert on substrings and line order, not on the badge text of the theme.

Rules: AGENT.md 'Tests' (one Test&lt;Subject> class, fixtures in conftest.py, no __init__.py, test names as sentences, parametrize, no unittest.mock). Write only these files.

Interface (the tests and the code meet on it): Builds on (other tasks and T0.09):
- hscaffold.terminal.consoles.console.TerminalConsole(probe: Optional[ModeProbe] = None, theme: Optional[Theme] = None, wrapper: Optional[LineWrapper] = None, logger: Optional[Logger] = None), with write(self, text: str) -> None (the text and a line break on the out stream) and line(self, kind: LineKind, text: str) -> None (one line behind its badge). hscaffold.terminal.modes.mode_probe.ModeProbe(environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None). hscaffold.terminal.themes.enums.LineKind, with FAILED = "failed" and NEXT_STEP = "next-step".
- hscaffold.models.managed.drift.findings.enums.DriftState(StrEnum): DRIFTED = "drifted", MISSING = "missing", UNREADABLE = "unreadable".
- hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(pydantic.BaseModel, frozen, extra="forbid"): path: str, state: DriftState, detail: Optional[str] = None.
- hscaffold.models.managed.drift.reports.drift_report.DriftReport(pydantic.BaseModel, frozen, extra="forbid"): findings: List[DriftFinding] = [] (kept sorted by path); @property is_clean -> bool; @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode).

hscaffold.managed.drift.drift_report_printer (src/hscaffold/managed/drift/drift_report_printer.py):
- class DriftReportPrinter: prints a drift report through the terminal console, the drift block of S-F3-02.
  - NO_DRIFT: ClassVar[str] = "No drift."
  - REASONS: ClassVar[Dict[DriftState, str]] = {DriftState.DRIFTED: "edited by hand", DriftState.MISSING: "missing", DriftState.UNREADABLE: "unreadable"}
  - FIXES: ClassVar[Dict[DriftState, str]] = {DriftState.DRIFTED: "Move the change to .hscaffold/overrides/, then run hscaffold upgrade.", DriftState.MISSING: "Run hscaffold upgrade.", DriftState.UNREADABLE: "Make the file readable, then run the check again."}
  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None (console is TerminalConsole() when None).
  - def show(self, report: DriftReport) -> None. A clean report: console.write(NO_DRIFT) and nothing else, so the plain stdout is exactly "No drift.\n". Otherwise, for each finding in report order: console.line(LineKind.FAILED, f"{finding.path}: {REASONS[finding.state]}"), with f" ({finding.detail})" appended when detail is not None, then console.line(LineKind.NEXT_STEP, FIXES[finding.state]). "No drift." is never written then. It returns nothing: the exit code is report.exit_code.

### <a id="k06"></a>K06: DriftState and the DriftFinding model with its exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K07](#k07), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/managed/__init__.py`
- `src/hscaffold/models/managed/drift/__init__.py`
- `src/hscaffold/models/managed/drift/findings/enums.py`
- `src/hscaffold/models/managed/drift/findings/drift_finding.py`
- `src/hscaffold/models/managed/drift/findings/exceptions/__init__.py`
- `src/hscaffold/models/managed/drift/findings/exceptions/drift_finding_exceptions.py`

**Done when:** `uv run pytest tests/models/managed/drift -n 2` passes, `uv run pytest tests/conventions -n 2` passes, `uv run pytest tests/exceptions -n 2` passes, and `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.

**Brief:**

Build the enum DriftState and the Pydantic model DriftFinding of the pinned interface, with their exceptions, in a new domain models/managed/. The tests of tests/models/managed/drift/ are already written: make them pass without changing them.

Specifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: drifted, missing, unreadable), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md (models/ by domain and entity, which imports only hscaffold.models and hscaffold.exceptions and never logs, D37).

Follow src/hscaffold/models/registry/entries/ (entry.py and exceptions/) as the model to copy, and AGENT.md:
- Pydantic models: Field(description=...) on every field, a @field_validator(mode='before') per field raising its own exception, no @classmethod, extra='forbid' and frozen=True.
- Exceptions: the grouped file with its base SEInvalidDriftFindingException first and the others sorted by name, re-exported by exceptions/__init__.py in a sorted __all__; messages 'Invalid &lt;field>: {value!r}.' then 'Must be ...'.
- Enums: @unique, sorted, members under Attributes:, kebab-case values.
- Google docstrings, banners, import groups, typing from typing.
models/ never logs. Create src/hscaffold/models/managed/__init__.py (empty package). Do not touch src/hscaffold/models/README.md or any other file.

Interface (the tests and the code meet on it): hscaffold.models.managed.drift.findings.enums (src/hscaffold/models/managed/drift/findings/enums.py):
- @unique class DriftState(StrEnum): DRIFTED = "drifted"; MISSING = "missing"; UNREADABLE = "unreadable". Members sorted by name, each listed under Attributes:.

hscaffold.models.managed.drift.findings.drift_finding (src/hscaffold/models/managed/drift/findings/drift_finding.py):
- class DriftFinding(pydantic.BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). One managed file that failed the drift check.
  - path: str = Field(description=...), required. The managed file's path relative to the scope's root, with "/" (E-F3-01 files[].path). validate_path(mode="before"): a str, stripped, non-empty; anything else (not a str, empty, blank) raises SEDriftFindingInvalidPath.
  - state: DriftState = Field(description=...), required. validate_state(mode="before"): a DriftState, or the value of one ("drifted", "missing", "unreadable"); anything else raises SEDriftFindingInvalidState.
  - detail: Optional[str] = Field(default=None, description=...). The system's reason when the file cannot be read. validate_detail(mode="before"): None stays None; a str is stripped and must be non-empty; anything else (not a str, empty, blank) raises SEDriftFindingInvalidDetail.
  - Unknown keys raise pydantic.ValidationError (extra="forbid"). No @classmethod: validators are @field_validator(&lt;field>, mode="before") taking (cls, value: JsonValue).

hscaffold.models.managed.drift.findings.exceptions (package __init__.py re-exporting, in a sorted __all__, the classes of drift_finding_exceptions.py):
- class SEInvalidDriftFindingException(SEInvalidModelException)  (first in the file)
- class SEDriftFindingInvalidDetail(SEInvalidDriftFindingException)
- class SEDriftFindingInvalidPath(SEInvalidDriftFindingException)
- class SEDriftFindingInvalidState(SEInvalidDriftFindingException)
Each is raised as Cls(cause: str, action: str) (SEException of hscaffold.exceptions), for example SEDriftFindingInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string."); EXIT_CODE is ExitCode.USAGE, inherited from SEInvalidModelException.

### <a id="k08"></a>K08: The content hash of a managed file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K09](#k09), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/digests/__init__.py`
- `src/hscaffold/managed/digests/digest.py`

**Done when:** `uv run pytest tests/managed/digests -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.

**Brief:**

Extend ContentDigest, which T1.02 built in src/hscaffold/managed/digests/digest.py with of(content), to the pinned interface: add of_file and the optional logger, and keep of unchanged. It hashes a managed file's content after the normalisation of REQ-T07-05: one leading UTF-8 byte order mark removed and every CRLF turned to LF, giving 'sha256:' + the hex digest. It reads files in chunks, so a CRLF split across two chunks still counts as one line ending: carry a trailing b'\r' to the next chunk. The tests in tests/managed/digests/test_digest.py are already written: make them pass without changing them.

Specifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (REQ-T07-05, criteria 2 and 3), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01, files[].hash), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04 criterion 4), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: hashed in chunks, about a second for a few hundred files, NFR-PERF-02 not a gate), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md (managed/ holds the drift check, T7).

Rules of AGENT.md: one class per file; constants as ClassVar above __init__; the logger as the last constructor argument; lazy logging, DEBUG for the steps and INFO for what was done; banners; Google docstrings with Args, Returns and Notes; files opened in binary ('rb'); standard library only (hashlib). Do not catch OSError: it reaches the caller. Never log the file's content. Do not touch src/hscaffold/managed/__init__.py or any other file.

Interface (the tests and the code meet on it): hscaffold.managed.digests.digest (src/hscaffold/managed/digests/digest.py):
- class ContentDigest: the hash of a managed file's content after the normalisation of REQ-T07-05.
  - PREFIX: ClassVar[str] = "sha256:"
  - BYTE_ORDER_MARK: ClassVar[bytes] = b"\xef\xbb\xbf"
  - CHUNK_SIZE_BYTES: ClassVar[int] = 65536
  - def __init__(self, logger: Optional[Logger] = None) -> None   (self.logger = logger if logger else getLogger(__name__))
  - def normalise(self, content: bytes) -> bytes: removes one leading UTF-8 byte order mark, then replaces every b"\r\n" with b"\n"; a lone b"\r", a byte order mark that is not at the start and every other byte are kept.
  - def of(self, content: bytes) -> str: "sha256:" followed by hashlib.sha256(self.normalise(content)).hexdigest() (64 lowercase hexadecimal characters).
  - def of_file(self, path: Path) -> str: the same value as self.of(path.read_bytes()), computed by reading the file in binary in chunks of CHUNK_SIZE_BYTES, so that a b"\r\n" split across two chunks is still one line ending and only a byte order mark at the very start of the file is removed. It writes nothing. An OSError from opening or reading the file (FileNotFoundError, IsADirectoryError, PermissionError...) is not caught: it reaches the caller unchanged.
  - Raises no exception of its own.

### <a id="k07"></a>K07: The DriftReport model with its exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K06](#k06) | [K09](#k09), [K10](#k10), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/managed/drift/__init__.py`
- `src/hscaffold/models/managed/drift/reports/drift_report.py`
- `src/hscaffold/models/managed/drift/reports/exceptions/__init__.py`
- `src/hscaffold/models/managed/drift/reports/exceptions/drift_report_exceptions.py`

**Done when:** `uv run pytest tests/models/managed -n 2` passes, `uv run pytest tests/conventions -n 2` and `uv run pytest tests/exceptions -n 2` pass, and `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.

**Brief:**

Build the Pydantic model DriftReport of the pinned interface, with its exceptions, in models/managed/drift/. It holds the drift findings of one check, sorted by path, and the exit code they give. The tests in tests/models/managed/drift/reports/test_drift_report.py are already written: make them pass without changing them. DriftState and DriftFinding already exist in hscaffold.models.managed.drift: import them, never redefine them.

Specifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04: exit 1 when any file is listed, 0 otherwise), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04 postconditions), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01: sorted by path, one entry per path), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md (D37: models/ imports only hscaffold.models and hscaffold.exceptions, never logs).

Follow src/hscaffold/models/registry/entries/ as the model to copy, and AGENT.md (Pydantic models, Exceptions, Typing, Docstrings). ExitCode is hscaffold.exceptions.enums.ExitCode. The properties go under the 'Publicly Exposed Methods' banner. Do not touch any other file.

Interface (the tests and the code meet on it): Builds on hscaffold.models.managed.drift (another task): DriftState(StrEnum) with DRIFTED = "drifted", MISSING = "missing", UNREADABLE = "unreadable" in hscaffold.models.managed.drift.findings.enums; DriftFinding(pydantic.BaseModel, frozen, extra="forbid") with path: str, state: DriftState, detail: Optional[str] = None in hscaffold.models.managed.drift.findings.drift_finding; its exceptions SEDriftFindingInvalidPath, SEDriftFindingInvalidState and SEDriftFindingInvalidDetail in hscaffold.models.managed.drift.findings.exceptions.

hscaffold.models.managed.drift.reports.drift_report (src/hscaffold/models/managed/drift/reports/drift_report.py):
- class DriftReport(pydantic.BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). The verdict of one drift check of one scope.
  - findings: List[DriftFinding] = Field(default_factory=list, description=...). validate_findings(mode="before"), a @field_validator taking (cls, value: JsonValue), no @classmethod: None becomes []; a list or a tuple whose items are DriftFinding instances or dicts (a dict is built with DriftFinding.model_validate, so a bad dict raises its DriftFinding exception unchanged) is returned as a list sorted by path; any other value, an item that is neither a DriftFinding nor a dict, or two findings with the same path raise SEDriftReportInvalidFindings.
  - @property is_clean -> bool: True when findings is empty.
  - @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode): ExitCode.SUCCESS (0) when is_clean, else ExitCode.FAILURE (1).
  - Unknown keys raise pydantic.ValidationError (extra="forbid").

hscaffold.models.managed.drift.reports.exceptions (package __init__.py re-exporting, in a sorted __all__, the classes of drift_report_exceptions.py):
- class SEInvalidDriftReportException(SEInvalidModelException)  (first in the file)
- class SEDriftReportInvalidFindings(SEInvalidDriftReportException)
Raised as Cls(cause: str, action: str), for example SEDriftReportInvalidFindings(f"Invalid findings: {value!r}.", "Must be a list of drift findings with distinct paths."); EXIT_CODE is ExitCode.USAGE, inherited.

### <a id="k09"></a>K09: The DriftCheck class

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K07](#k07), [K08](#k08) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/drift/__init__.py`
- `src/hscaffold/managed/drift/drift_check.py`

**Done when:** `uv run pytest tests/managed/drift -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.

**Brief:**

Build DriftCheck of the pinned interface in src/hscaffold/managed/drift/. It is the class the CI and doctor (T1.10) call. It compares each managed file of one scope with its hash in the manifest, lists every file edited by hand, missing or unreadable in a DriftReport, and writes nothing. The tests in tests/managed/drift/ are already written: make them pass without changing them. ContentDigest, DriftState, DriftFinding and DriftReport already exist: import them, never redefine them.

The manifest itself, its file and its validation are T1.02's (same sprint, not a prerequisite). DriftCheck takes the manifest's path-to-hash mapping as given and reads no manifest file.

Specifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04, criteria 1 to 4 and 6; criterion 7 'outdated' and exit 2 are out of scope), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (REQ-T07-05), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md (REQ-T07-02), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: main flow, A1, A4, E3, E4, postconditions, no network and no credential), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md (BR-F3-02), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md.

Rules of AGENT.md: one class per file; the logger as the last constructor argument, and no logger passed when creating ContentDigest (ContentDigest()); lazy logging, DEBUG for each file and INFO for the counts, and a WARNING for an unreadable file, logging type(error).__name__ only; catch the specific OSError (FileNotFoundError for missing), never a broad Exception, and name it error; no method named run, start or stop; banners and Google docstrings with Notes for the read-only rule. Do not touch src/hscaffold/managed/__init__.py or any other file.

Interface (the tests and the code meet on it): Builds on (other tasks):
- hscaffold.managed.digests.digest.ContentDigest: __init__(self, logger: Optional[Logger] = None) -> None; of_file(self, path: Path) -> str returns "sha256:" + the sha256 hex digest of the file's content with one leading UTF-8 byte order mark removed and every CRLF turned to LF; an OSError from opening or reading reaches the caller unchanged.
- hscaffold.models.managed.drift.findings.enums.DriftState(StrEnum): DRIFTED = "drifted", MISSING = "missing", UNREADABLE = "unreadable".
- hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(pydantic.BaseModel, frozen, extra="forbid"): path: str, state: DriftState, detail: Optional[str] = None.
- hscaffold.models.managed.drift.reports.drift_report.DriftReport(pydantic.BaseModel, frozen, extra="forbid"): findings: List[DriftFinding] = [] (kept sorted by path); @property is_clean -> bool; @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode), ExitCode.SUCCESS (0) when clean, else ExitCode.FAILURE (1).

hscaffold.managed.drift.drift_check (src/hscaffold/managed/drift/drift_check.py):
- class DriftCheck: compares each managed file of one scope with its hash in the manifest, and writes nothing.
  - def __init__(self, root: Path, expected: Mapping[str, str], hasher: Optional[ContentDigest] = None, logger: Optional[Logger] = None) -> None. root: the scope's root folder. expected: each managed file's path relative to root, with "/" (E-F3-01 files[].path), mapped to its manifest hash "sha256:&lt;64 hex>" (files[].hash). Attributes: root, expected, hasher (ContentDigest() when None), logger.
  - def check(self) -> DriftReport. For each path of expected, in sorted order, it takes the file root.joinpath(*path.split("/")):
    - it does not exist: DriftFinding(path=path, state=DriftState.MISSING);
    - it exists but opening or reading it raises OSError (a folder in its place included): DriftFinding(path=path, state=DriftState.UNREADABLE, detail=error.strerror or type(error).__name__);
    - self.hasher.of_file(file) differs from expected[path]: DriftFinding(path=path, state=DriftState.DRIFTED);
    - equal: clean, not listed.
    Returns DriftReport(findings=[...]); an empty expected gives a clean report. It raises no exception for a file. It reads no file that is not a key of expected (the overrides folder .hscaffold/overrides/ included). It creates, changes and deletes nothing, opens no network connection, and reads no credential or environment variable. It logs DEBUG for each file and INFO for the counts (checked, drifted, missing, unreadable).
  - It has no run, start or stop method (it is not a runnable).

### <a id="k10"></a>K10: The DriftReportPrinter class

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K07](#k07) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/drift/drift_report_printer.py`

**Done when:** `uv run pytest tests/managed/drift -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.

**Brief:**

Build DriftReportPrinter of the pinned interface in src/hscaffold/managed/drift/. It prints a DriftReport through the TerminalConsole of T0.09: only 'No drift.' for a clean report, otherwise one FAILED line per listed file (path and reason) followed by a NEXT_STEP line with its fix. This is the drift block of S-F3-02, which doctor (T1.10) will print. The tests in tests/managed/drift/ are already written: make them pass without changing them. DriftState, DriftFinding and DriftReport already exist in hscaffold.models.managed: import them.

Specifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04, criteria 1, 2 and 5), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: step 5, A2, E3, E4; stdout stable, logs on stderr; plain text under NO_COLOR), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md (S-F3-02 drift and fix lines; wording Proposed), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15).

Rules of AGENT.md: one class per file; constants as ClassVar in UPPER_CASE above __init__ and listed under Attributes:; the logger as the last constructor argument, and no logger passed when creating TerminalConsole (TerminalConsole()); no print (the console writes); lazy logging, INFO for what was printed; match/case or a ClassVar mapping on DriftState; banners and Google docstrings. Do not touch src/hscaffold/managed/__init__.py or any other file.

Interface (the tests and the code meet on it): Builds on (other tasks and T0.09):
- hscaffold.terminal.consoles.console.TerminalConsole(probe: Optional[ModeProbe] = None, theme: Optional[Theme] = None, wrapper: Optional[LineWrapper] = None, logger: Optional[Logger] = None), with write(self, text: str) -> None (the text and a line break on the out stream) and line(self, kind: LineKind, text: str) -> None (one line behind its badge). hscaffold.terminal.modes.mode_probe.ModeProbe(environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None). hscaffold.terminal.themes.enums.LineKind, with FAILED = "failed" and NEXT_STEP = "next-step".
- hscaffold.models.managed.drift.findings.enums.DriftState(StrEnum): DRIFTED = "drifted", MISSING = "missing", UNREADABLE = "unreadable".
- hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(pydantic.BaseModel, frozen, extra="forbid"): path: str, state: DriftState, detail: Optional[str] = None.
- hscaffold.models.managed.drift.reports.drift_report.DriftReport(pydantic.BaseModel, frozen, extra="forbid"): findings: List[DriftFinding] = [] (kept sorted by path); @property is_clean -> bool; @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode).

hscaffold.managed.drift.drift_report_printer (src/hscaffold/managed/drift/drift_report_printer.py):
- class DriftReportPrinter: prints a drift report through the terminal console, the drift block of S-F3-02.
  - NO_DRIFT: ClassVar[str] = "No drift."
  - REASONS: ClassVar[Dict[DriftState, str]] = {DriftState.DRIFTED: "edited by hand", DriftState.MISSING: "missing", DriftState.UNREADABLE: "unreadable"}
  - FIXES: ClassVar[Dict[DriftState, str]] = {DriftState.DRIFTED: "Move the change to .hscaffold/overrides/, then run hscaffold upgrade.", DriftState.MISSING: "Run hscaffold upgrade.", DriftState.UNREADABLE: "Make the file readable, then run the check again."}
  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None (console is TerminalConsole() when None).
  - def show(self, report: DriftReport) -> None. A clean report: console.write(NO_DRIFT) and nothing else, so the plain stdout is exactly "No drift.\n". Otherwise, for each finding in report order: console.line(LineKind.FAILED, f"{finding.path}: {REASONS[finding.state]}"), with f" ({finding.detail})" appended when detail is not None, then console.line(LineKind.NEXT_STEP, FIXES[finding.state]). "No drift." is never written then. It returns nothing: the exit code is report.exit_code.

### <a id="k12"></a>K12: README and code graph of src/hscaffold/models/managed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K06](#k06), [K07](#k07) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/managed/README.md`
- `src/hscaffold/models/managed/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/managed` prints nothing.

**Brief:**

Write src/hscaffold/models/managed/README.md, the README of the new models package, in the shape of the root README, using the readme skill (.claude/skills/readme/) as src/hscaffold/models/config/README.md does. Sections in order: header, table of contents, overview, business logic, how it works with a Mermaid diagram, code graph and structure.

Describe what this ticket built:
- DriftState (drift/findings/enums.py): drifted, missing, unreadable.
- DriftFinding (drift/findings/drift_finding.py): path, state and the optional system reason, with its exceptions in drift/findings/exceptions/.
- DriftReport (drift/reports/drift_report.py): the findings sorted by path with distinct paths, is_clean, and exit_code 0 when clean and 1 otherwise, with its exceptions in drift/reports/exceptions/.
Say that they validate and raise, never log, and import only hscaffold.models and hscaffold.exceptions (D37). Say that the manifest model is T1.02's. State nothing the specifications do not state.

Link by their IDs, as paths relative to the README: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), docs/specs/03-technical/repository-layout.md.

Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/managed`. Plain British English, no em dash (TKT-29). Do not touch src/hscaffold/models/README.md, a container's README left to the run, or any other file.

### <a id="k11"></a>K11: README and code graph of src/hscaffold/managed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K08](#k08), [K09](#k09), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/README.md`
- `src/hscaffold/managed/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/managed` prints nothing.

**Brief:**

Rewrite src/hscaffold/managed/README.md in the shape of the root README, using the readme skill (.claude/skills/readme/) as src/hscaffold/models/README.md does. Today it is a stub. Sections in order: header, table of contents, overview, business logic, how it works with a Mermaid diagram, code graph and structure.

Describe what this ticket built:
- ContentDigest (digests/digest.py): the sha256 of the content after CRLF is turned to LF and one leading byte order mark is removed, read in chunks, the same on Windows, macOS and Linux.
- DriftCheck (drift/drift_check.py): compares each file of the manifest's path-to-hash mapping, lists drifted, missing and unreadable files in a DriftReport (models/managed/), writes nothing and needs no network and no credential. Files of the overrides folder are not managed files and are never drift.
- DriftReportPrinter (drift/drift_report_printer.py): 'No drift.' or each file with its reason and fix, and the exit code 0 or 1 of DriftReport.exit_code.
Say that the manifest (T1.02), template rendering (T1.01), overrides (T1.03) and the doctor command that calls the check (T1.10) are other tickets of the roadmap. State nothing the specifications do not state.

Link the specifications by their IDs: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (REQ-T07-05), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md (REQ-T07-02), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md (BR-F3-02), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15), docs/specs/03-technical/t07-templates-and-managed-files/README.md (T7) and docs/specs/03-technical/repository-layout.md, all as paths relative to the README.

Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/managed`. Plain British English, no em dash (TKT-29). Do not touch src/hscaffold/README.md or any other README.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of DriftState and the DriftFinding model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/managed/drift/findings/test_enums.py",
      "tests/models/managed/drift/findings/test_drift_finding.py"
    ],
    "brief": "Write the tests, first, of the enum DriftState and the Pydantic model DriftFinding: one managed file that failed the drift check, with its path, its state (drifted, missing, unreadable) and the system's reason when it cannot be read.\n\nSpecifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: drifted, missing (E4) and unreadable (E3) files), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01: files[].path relative to root with '/'; an entry's file is clean, drifted or missing), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md (models by domain and entity, D37).\n\nWhat to write:\n- tests/models/managed/drift/findings/test_enums.py: one class TestEnums. It checks DriftState's members and values (drifted, missing, unreadable, kebab-case), that it is a StrEnum and that its values are unique.\n- tests/models/managed/drift/findings/test_drift_finding.py: one class TestDriftFinding with the six model tests of AGENT.md (Tests): test_defaults (detail is None), test_full_valid_construction, test_none_becomes_the_default (detail=None), test_rejects_bad_values (parametrised: a path that is empty, blank or not a str raises SEDriftFindingInvalidPath; a state that is no DriftState value raises SEDriftFindingInvalidState; a detail that is empty, blank or not a str raises SEDriftFindingInvalidDetail), test_rejects_unknown_keys (pydantic.ValidationError), test_round_trip (model_validate(model_dump()) and model_dump(mode='json') round trips). Add tests that a path and a detail are stripped, that a state given as its value becomes the DriftState member, and that the model is frozen.\n\nRules: AGENT.md 'Tests' (test_<subject>.py, one Test<Subject> class per file, no __init__.py, test names as sentences, the specific exception asserted, pytest.mark.parametrize, no unittest.mock). Import the exceptions from the package hscaffold.models.managed.drift.findings.exceptions. Write only these files: do not create source modules.\n\nInterface (the tests and the code meet on it): hscaffold.models.managed.drift.findings.enums (src/hscaffold/models/managed/drift/findings/enums.py):\n- @unique class DriftState(StrEnum): DRIFTED = \"drifted\"; MISSING = \"missing\"; UNREADABLE = \"unreadable\". Members sorted by name, each listed under Attributes:.\n\nhscaffold.models.managed.drift.findings.drift_finding (src/hscaffold/models/managed/drift/findings/drift_finding.py):\n- class DriftFinding(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). One managed file that failed the drift check.\n  - path: str = Field(description=...), required. The managed file's path relative to the scope's root, with \"/\" (E-F3-01 files[].path). validate_path(mode=\"before\"): a str, stripped, non-empty; anything else (not a str, empty, blank) raises SEDriftFindingInvalidPath.\n  - state: DriftState = Field(description=...), required. validate_state(mode=\"before\"): a DriftState, or the value of one (\"drifted\", \"missing\", \"unreadable\"); anything else raises SEDriftFindingInvalidState.\n  - detail: Optional[str] = Field(default=None, description=...). The system's reason when the file cannot be read. validate_detail(mode=\"before\"): None stays None; a str is stripped and must be non-empty; anything else (not a str, empty, blank) raises SEDriftFindingInvalidDetail.\n  - Unknown keys raise pydantic.ValidationError (extra=\"forbid\"). No @classmethod: validators are @field_validator(<field>, mode=\"before\") taking (cls, value: JsonValue).\n\nhscaffold.models.managed.drift.findings.exceptions (package __init__.py re-exporting, in a sorted __all__, the classes of drift_finding_exceptions.py):\n- class SEInvalidDriftFindingException(SEInvalidModelException)  (first in the file)\n- class SEDriftFindingInvalidDetail(SEInvalidDriftFindingException)\n- class SEDriftFindingInvalidPath(SEInvalidDriftFindingException)\n- class SEDriftFindingInvalidState(SEInvalidDriftFindingException)\nEach is raised as Cls(cause: str, action: str) (SEException of hscaffold.exceptions), for example SEDriftFindingInvalidPath(f\"Invalid path: {value!r}.\", \"Must be a non-empty string.\"); EXIT_CODE is ExitCode.USAGE, inherited from SEInvalidModelException.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/models/managed/drift/findings/test_enums.py tests/models/managed/drift/findings/test_drift_finding.py` collects both files, and the only error is the import of hscaffold.models.managed.drift, which is not written yet and is named by the pinned interface. Report that error.",
    "interface": "hscaffold.models.managed.drift.findings.enums (src/hscaffold/models/managed/drift/findings/enums.py):\n- @unique class DriftState(StrEnum): DRIFTED = \"drifted\"; MISSING = \"missing\"; UNREADABLE = \"unreadable\". Members sorted by name, each listed under Attributes:.\n\nhscaffold.models.managed.drift.findings.drift_finding (src/hscaffold/models/managed/drift/findings/drift_finding.py):\n- class DriftFinding(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). One managed file that failed the drift check.\n  - path: str = Field(description=...), required. The managed file's path relative to the scope's root, with \"/\" (E-F3-01 files[].path). validate_path(mode=\"before\"): a str, stripped, non-empty; anything else (not a str, empty, blank) raises SEDriftFindingInvalidPath.\n  - state: DriftState = Field(description=...), required. validate_state(mode=\"before\"): a DriftState, or the value of one (\"drifted\", \"missing\", \"unreadable\"); anything else raises SEDriftFindingInvalidState.\n  - detail: Optional[str] = Field(default=None, description=...). The system's reason when the file cannot be read. validate_detail(mode=\"before\"): None stays None; a str is stripped and must be non-empty; anything else (not a str, empty, blank) raises SEDriftFindingInvalidDetail.\n  - Unknown keys raise pydantic.ValidationError (extra=\"forbid\"). No @classmethod: validators are @field_validator(<field>, mode=\"before\") taking (cls, value: JsonValue).\n\nhscaffold.models.managed.drift.findings.exceptions (package __init__.py re-exporting, in a sorted __all__, the classes of drift_finding_exceptions.py):\n- class SEInvalidDriftFindingException(SEInvalidModelException)  (first in the file)\n- class SEDriftFindingInvalidDetail(SEInvalidDriftFindingException)\n- class SEDriftFindingInvalidPath(SEInvalidDriftFindingException)\n- class SEDriftFindingInvalidState(SEInvalidDriftFindingException)\nEach is raised as Cls(cause: str, action: str) (SEException of hscaffold.exceptions), for example SEDriftFindingInvalidPath(f\"Invalid path: {value!r}.\", \"Must be a non-empty string.\"); EXIT_CODE is ExitCode.USAGE, inherited from SEInvalidModelException.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the DriftReport model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/managed/drift/reports/test_drift_report.py"
    ],
    "brief": "Write the tests, first, of the Pydantic model DriftReport: the verdict of one drift check of one scope, the list of drift findings with the exit code it gives.\n\nSpecifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04: exit 1 when a file is listed, 0 when nothing changed), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04 postconditions: clean exit 0, drift exit 1), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01: one entry per path, sorted by path). Layout: docs/specs/03-technical/repository-layout.md.\n\nWhat to write: tests/models/managed/drift/reports/test_drift_report.py, one class TestDriftReport with the six model tests of AGENT.md: test_defaults (findings == [], is_clean True, exit_code ExitCode.SUCCESS), test_full_valid_construction, test_none_becomes_the_default (findings=None gives []), test_rejects_bad_values (parametrised: a findings value that is not a list or a tuple, an item that is neither a DriftFinding nor a dict, and two findings with the same path all raise SEDriftReportInvalidFindings), test_rejects_unknown_keys (pydantic.ValidationError), test_round_trip (model_validate(model_dump()) and model_dump(mode='json')). Add tests that: the findings come back sorted by path whatever the input order; a dict item is built into a DriftFinding; a dict item with a bad path raises SEDriftFindingInvalidPath unchanged; a report with one finding is not clean and its exit_code is ExitCode.FAILURE (int value 1); the model is frozen.\n\nBuild DriftFinding values in the test (DriftFinding(path=..., state=DriftState.DRIFTED)). Rules: AGENT.md 'Tests' (one Test<Subject> class, no __init__.py, test names as sentences, the specific exception asserted, parametrize, no unittest.mock). ExitCode is hscaffold.exceptions.enums.ExitCode. Write only this file.\n\nInterface (the tests and the code meet on it): Builds on hscaffold.models.managed.drift (another task): DriftState(StrEnum) with DRIFTED = \"drifted\", MISSING = \"missing\", UNREADABLE = \"unreadable\" in hscaffold.models.managed.drift.findings.enums; DriftFinding(pydantic.BaseModel, frozen, extra=\"forbid\") with path: str, state: DriftState, detail: Optional[str] = None in hscaffold.models.managed.drift.findings.drift_finding; its exceptions SEDriftFindingInvalidPath, SEDriftFindingInvalidState and SEDriftFindingInvalidDetail in hscaffold.models.managed.drift.findings.exceptions.\n\nhscaffold.models.managed.drift.reports.drift_report (src/hscaffold/models/managed/drift/reports/drift_report.py):\n- class DriftReport(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). The verdict of one drift check of one scope.\n  - findings: List[DriftFinding] = Field(default_factory=list, description=...). validate_findings(mode=\"before\"), a @field_validator taking (cls, value: JsonValue), no @classmethod: None becomes []; a list or a tuple whose items are DriftFinding instances or dicts (a dict is built with DriftFinding.model_validate, so a bad dict raises its DriftFinding exception unchanged) is returned as a list sorted by path; any other value, an item that is neither a DriftFinding nor a dict, or two findings with the same path raise SEDriftReportInvalidFindings.\n  - @property is_clean -> bool: True when findings is empty.\n  - @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode): ExitCode.SUCCESS (0) when is_clean, else ExitCode.FAILURE (1).\n  - Unknown keys raise pydantic.ValidationError (extra=\"forbid\").\n\nhscaffold.models.managed.drift.reports.exceptions (package __init__.py re-exporting, in a sorted __all__, the classes of drift_report_exceptions.py):\n- class SEInvalidDriftReportException(SEInvalidModelException)  (first in the file)\n- class SEDriftReportInvalidFindings(SEInvalidDriftReportException)\nRaised as Cls(cause: str, action: str), for example SEDriftReportInvalidFindings(f\"Invalid findings: {value!r}.\", \"Must be a list of drift findings with distinct paths.\"); EXIT_CODE is ExitCode.USAGE, inherited.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/models/managed/drift/reports/test_drift_report.py` collects the file, and the only error is the import of hscaffold.models.managed (drift or drift), which is not written yet and is named by the pinned interface. Report that error.",
    "interface": "Builds on hscaffold.models.managed.drift (another task): DriftState(StrEnum) with DRIFTED = \"drifted\", MISSING = \"missing\", UNREADABLE = \"unreadable\" in hscaffold.models.managed.drift.findings.enums; DriftFinding(pydantic.BaseModel, frozen, extra=\"forbid\") with path: str, state: DriftState, detail: Optional[str] = None in hscaffold.models.managed.drift.findings.drift_finding; its exceptions SEDriftFindingInvalidPath, SEDriftFindingInvalidState and SEDriftFindingInvalidDetail in hscaffold.models.managed.drift.findings.exceptions.\n\nhscaffold.models.managed.drift.reports.drift_report (src/hscaffold/models/managed/drift/reports/drift_report.py):\n- class DriftReport(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). The verdict of one drift check of one scope.\n  - findings: List[DriftFinding] = Field(default_factory=list, description=...). validate_findings(mode=\"before\"), a @field_validator taking (cls, value: JsonValue), no @classmethod: None becomes []; a list or a tuple whose items are DriftFinding instances or dicts (a dict is built with DriftFinding.model_validate, so a bad dict raises its DriftFinding exception unchanged) is returned as a list sorted by path; any other value, an item that is neither a DriftFinding nor a dict, or two findings with the same path raise SEDriftReportInvalidFindings.\n  - @property is_clean -> bool: True when findings is empty.\n  - @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode): ExitCode.SUCCESS (0) when is_clean, else ExitCode.FAILURE (1).\n  - Unknown keys raise pydantic.ValidationError (extra=\"forbid\").\n\nhscaffold.models.managed.drift.reports.exceptions (package __init__.py re-exporting, in a sorted __all__, the classes of drift_report_exceptions.py):\n- class SEInvalidDriftReportException(SEInvalidModelException)  (first in the file)\n- class SEDriftReportInvalidFindings(SEInvalidDriftReportException)\nRaised as Cls(cause: str, action: str), for example SEDriftReportInvalidFindings(f\"Invalid findings: {value!r}.\", \"Must be a list of drift findings with distinct paths.\"); EXIT_CODE is ExitCode.USAGE, inherited.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the content hash (line endings and byte order mark)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/digests/test_digest.py"
    ],
    "brief": "Add to tests/managed/digests/test_digest.py, which T1.02 wrote, the tests, first, of ContentDigest.of_file and of the logger argument; keep T1.02's tests of of unchanged. ContentDigest is the hash of a managed file's content: the sha256 of the content after CRLF is turned to LF and a leading byte order mark is removed, with 'sha256:' in front. It must give the same hash on Windows, macOS and Linux.\n\nSpecifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (REQ-T07-05, criteria 2 and 3), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01: files[].hash 'sha256:...'), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04 criterion 4), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04 A4 and its note: files hashed in chunks), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md (managed/ holds the drift check, T7).\n\nWhat to write: tests/managed/digests/test_digest.py, one class TestContentDigest. Compute expected values in the test with hashlib.sha256 directly. Cover:\n- of of LF content is 'sha256:' + hashlib.sha256(content).hexdigest(), 64 lowercase hex characters;\n- the same text with CRLF, with a leading UTF-8 byte order mark, or both, hashes equal to the LF text without a BOM;\n- a lone CR is kept, so 'a\\rb' differs from 'a\\nb';\n- a BOM that is not at the start is kept;\n- any change of text gives another hash;\n- normalise returns the normalised bytes;\n- of_file on files written in binary in tmp_path equals of of their bytes: LF, CRLF and BOM files, an empty file, and a file over CHUNK_SIZE_BYTES. Include one where a CRLF straddles a chunk boundary, for example b'a' * (ContentDigest.CHUNK_SIZE_BYTES - 1) + b'\\r\\n' + b'b';\n- of_file leaves the file's bytes unchanged;\n- of_file on a missing path raises FileNotFoundError, and on a folder raises an OSError.\n\nRules: AGENT.md 'Tests' (one Test<Subject> class, no __init__.py, test names as sentences, parametrize, no unittest.mock, real files in tmp_path). Write only this file.\n\nInterface (the tests and the code meet on it): hscaffold.managed.digests.digest (src/hscaffold/managed/digests/digest.py):\n- class ContentDigest: the hash of a managed file's content after the normalisation of REQ-T07-05.\n  - PREFIX: ClassVar[str] = \"sha256:\"\n  - BYTE_ORDER_MARK: ClassVar[bytes] = b\"\\xef\\xbb\\xbf\"\n  - CHUNK_SIZE_BYTES: ClassVar[int] = 65536\n  - def __init__(self, logger: Optional[Logger] = None) -> None   (self.logger = logger if logger else getLogger(__name__))\n  - def normalise(self, content: bytes) -> bytes: removes one leading UTF-8 byte order mark, then replaces every b\"\\r\\n\" with b\"\\n\"; a lone b\"\\r\", a byte order mark that is not at the start and every other byte are kept.\n  - def of(self, content: bytes) -> str: \"sha256:\" followed by hashlib.sha256(self.normalise(content)).hexdigest() (64 lowercase hexadecimal characters).\n  - def of_file(self, path: Path) -> str: the same value as self.of(path.read_bytes()), computed by reading the file in binary in chunks of CHUNK_SIZE_BYTES, so that a b\"\\r\\n\" split across two chunks is still one line ending and only a byte order mark at the very start of the file is removed. It writes nothing. An OSError from opening or reading the file (FileNotFoundError, IsADirectoryError, PermissionError...) is not caught: it reaches the caller unchanged.\n  - Raises no exception of its own.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/managed/digests/test_digest.py` collects the file, and the only error is the import of hscaffold.managed.digests.digest, which is not written yet and is named by the pinned interface. Report that error.",
    "interface": "hscaffold.managed.digests.digest (src/hscaffold/managed/digests/digest.py):\n- class ContentDigest: the hash of a managed file's content after the normalisation of REQ-T07-05.\n  - PREFIX: ClassVar[str] = \"sha256:\"\n  - BYTE_ORDER_MARK: ClassVar[bytes] = b\"\\xef\\xbb\\xbf\"\n  - CHUNK_SIZE_BYTES: ClassVar[int] = 65536\n  - def __init__(self, logger: Optional[Logger] = None) -> None   (self.logger = logger if logger else getLogger(__name__))\n  - def normalise(self, content: bytes) -> bytes: removes one leading UTF-8 byte order mark, then replaces every b\"\\r\\n\" with b\"\\n\"; a lone b\"\\r\", a byte order mark that is not at the start and every other byte are kept.\n  - def of(self, content: bytes) -> str: \"sha256:\" followed by hashlib.sha256(self.normalise(content)).hexdigest() (64 lowercase hexadecimal characters).\n  - def of_file(self, path: Path) -> str: the same value as self.of(path.read_bytes()), computed by reading the file in binary in chunks of CHUNK_SIZE_BYTES, so that a b\"\\r\\n\" split across two chunks is still one line ending and only a byte order mark at the very start of the file is removed. It writes nothing. An OSError from opening or reading the file (FileNotFoundError, IsADirectoryError, PermissionError...) is not caught: it reaches the caller unchanged.\n  - Raises no exception of its own.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the DriftCheck (drifted, missing, overrides, line endings, read-only)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/drift/test_drift_check.py",
      "tests/managed/drift/conftest.py"
    ],
    "brief": "Write the tests, first, of DriftCheck. It compares each managed file of a scope with its hash in the manifest, lists every file edited by hand, missing or unreadable, and writes nothing. These tests carry the ticket's acceptance criteria 1, 2, 3, 4 and 6.\n\nSpecifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (REQ-T07-05), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md (REQ-T07-02), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: main flow, A1, A4, E3, E4, postconditions), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md (BR-F3-02), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md.\n\nWhat to write: tests/managed/drift/test_drift_check.py, one class TestDriftCheck, with the fixtures it needs in tests/managed/drift/conftest.py. A fixture builds a scope in tmp_path: a few managed files written in binary with LF endings, in nested folders such as .claude/agents/planner.md and CLAUDE.md, plus an overrides folder .hscaffold/overrides/ with one file. It also builds the expected mapping {relative path with '/': 'sha256:' + hashlib.sha256(lf_bytes).hexdigest()}, computed with hashlib in the test. Cases:\n1. Nothing changed: the report is clean, findings == [] and exit_code == ExitCode.SUCCESS (0).\n2. A managed file edited by hand: it is listed with DriftState.DRIFTED and exit_code is ExitCode.FAILURE (1).\n3. A managed file deleted: it is listed with DriftState.MISSING and exit 1.\n4. Only the override file changed (or a new file added in .hscaffold/overrides/): there is no drift and exit 0.\n5. A managed file rewritten with CRLF endings, with a leading UTF-8 byte order mark, or both, and the same text otherwise: there is no drift (parametrised).\n6. A folder in place of a managed file: it is listed with DriftState.UNREADABLE, with a non-empty detail.\n7. Several problems at once: every one is listed, sorted by path, with its own state.\n8. Read-only: before and after check(), the set of files under tmp_path, their bytes and their st_mtime_ns are equal, and no file is created.\n9. No network and no credential: with socket.socket.connect and socket.create_connection monkeypatched to raise, and the environment cleared of credential variables (GITHUB_TOKEN, GH_TOKEN, ANTHROPIC_API_KEY...), check() still gives the right verdict.\n10. An empty expected mapping gives a clean report.\n\nRules: AGENT.md 'Tests' (one Test<Subject> class per file, fixtures in conftest.py, no __init__.py, test names as sentences, parametrize, real files, no unittest.mock; pytest's monkeypatch is allowed). Write only these files.\n\nInterface (the tests and the code meet on it): Builds on (other tasks):\n- hscaffold.managed.digests.digest.ContentDigest: __init__(self, logger: Optional[Logger] = None) -> None; of_file(self, path: Path) -> str returns \"sha256:\" + the sha256 hex digest of the file's content with one leading UTF-8 byte order mark removed and every CRLF turned to LF; an OSError from opening or reading reaches the caller unchanged.\n- hscaffold.models.managed.drift.findings.enums.DriftState(StrEnum): DRIFTED = \"drifted\", MISSING = \"missing\", UNREADABLE = \"unreadable\".\n- hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(pydantic.BaseModel, frozen, extra=\"forbid\"): path: str, state: DriftState, detail: Optional[str] = None.\n- hscaffold.models.managed.drift.reports.drift_report.DriftReport(pydantic.BaseModel, frozen, extra=\"forbid\"): findings: List[DriftFinding] = [] (kept sorted by path); @property is_clean -> bool; @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode), ExitCode.SUCCESS (0) when clean, else ExitCode.FAILURE (1).\n\nhscaffold.managed.drift.drift_check (src/hscaffold/managed/drift/drift_check.py):\n- class DriftCheck: compares each managed file of one scope with its hash in the manifest, and writes nothing.\n  - def __init__(self, root: Path, expected: Mapping[str, str], hasher: Optional[ContentDigest] = None, logger: Optional[Logger] = None) -> None. root: the scope's root folder. expected: each managed file's path relative to root, with \"/\" (E-F3-01 files[].path), mapped to its manifest hash \"sha256:<64 hex>\" (files[].hash). Attributes: root, expected, hasher (ContentDigest() when None), logger.\n  - def check(self) -> DriftReport. For each path of expected, in sorted order, it takes the file root.joinpath(*path.split(\"/\")):\n    - it does not exist: DriftFinding(path=path, state=DriftState.MISSING);\n    - it exists but opening or reading it raises OSError (a folder in its place included): DriftFinding(path=path, state=DriftState.UNREADABLE, detail=error.strerror or type(error).__name__);\n    - self.hasher.of_file(file) differs from expected[path]: DriftFinding(path=path, state=DriftState.DRIFTED);\n    - equal: clean, not listed.\n    Returns DriftReport(findings=[...]); an empty expected gives a clean report. It raises no exception for a file. It reads no file that is not a key of expected (the overrides folder .hscaffold/overrides/ included). It creates, changes and deletes nothing, opens no network connection, and reads no credential or environment variable. It logs DEBUG for each file and INFO for the counts (checked, drifted, missing, unreadable).\n  - It has no run, start or stop method (it is not a runnable).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/managed/drift/test_drift_check.py` collects the file, and the only error is the import of hscaffold.managed.drift.drift_check or hscaffold.models.managed, which are not written yet and are named by the pinned interface. Report that error.",
    "interface": "Builds on (other tasks):\n- hscaffold.managed.digests.digest.ContentDigest: __init__(self, logger: Optional[Logger] = None) -> None; of_file(self, path: Path) -> str returns \"sha256:\" + the sha256 hex digest of the file's content with one leading UTF-8 byte order mark removed and every CRLF turned to LF; an OSError from opening or reading reaches the caller unchanged.\n- hscaffold.models.managed.drift.findings.enums.DriftState(StrEnum): DRIFTED = \"drifted\", MISSING = \"missing\", UNREADABLE = \"unreadable\".\n- hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(pydantic.BaseModel, frozen, extra=\"forbid\"): path: str, state: DriftState, detail: Optional[str] = None.\n- hscaffold.models.managed.drift.reports.drift_report.DriftReport(pydantic.BaseModel, frozen, extra=\"forbid\"): findings: List[DriftFinding] = [] (kept sorted by path); @property is_clean -> bool; @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode), ExitCode.SUCCESS (0) when clean, else ExitCode.FAILURE (1).\n\nhscaffold.managed.drift.drift_check (src/hscaffold/managed/drift/drift_check.py):\n- class DriftCheck: compares each managed file of one scope with its hash in the manifest, and writes nothing.\n  - def __init__(self, root: Path, expected: Mapping[str, str], hasher: Optional[ContentDigest] = None, logger: Optional[Logger] = None) -> None. root: the scope's root folder. expected: each managed file's path relative to root, with \"/\" (E-F3-01 files[].path), mapped to its manifest hash \"sha256:<64 hex>\" (files[].hash). Attributes: root, expected, hasher (ContentDigest() when None), logger.\n  - def check(self) -> DriftReport. For each path of expected, in sorted order, it takes the file root.joinpath(*path.split(\"/\")):\n    - it does not exist: DriftFinding(path=path, state=DriftState.MISSING);\n    - it exists but opening or reading it raises OSError (a folder in its place included): DriftFinding(path=path, state=DriftState.UNREADABLE, detail=error.strerror or type(error).__name__);\n    - self.hasher.of_file(file) differs from expected[path]: DriftFinding(path=path, state=DriftState.DRIFTED);\n    - equal: clean, not listed.\n    Returns DriftReport(findings=[...]); an empty expected gives a clean report. It raises no exception for a file. It reads no file that is not a key of expected (the overrides folder .hscaffold/overrides/ included). It creates, changes and deletes nothing, opens no network connection, and reads no credential or environment variable. It logs DEBUG for each file and INFO for the counts (checked, drifted, missing, unreadable).\n  - It has no run, start or stop method (it is not a runnable).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the DriftReportPrinter (No drift., listed files with their fix)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/drift/test_drift_report_printer.py"
    ],
    "brief": "Write the tests, first, of DriftReportPrinter. It prints a drift report through the terminal console of T0.09: only a short 'No drift.' when nothing changed, otherwise each listed file with its reason and the fix. This is the drift block of S-F3-02 and the ticket's acceptance criterion 5, plus the listing of criteria 1 and 2.\n\nSpecifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04, criteria 1, 2 and 5), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: step 5, A2, E3, E4, acceptance 6: plain text with no colour code under NO_COLOR and no TTY), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md (S-F3-02, drift line 'path and reason (edited by hand, missing, unreadable)' and the fix line), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15).\n\nWhat to write: tests/managed/drift/test_drift_report_printer.py, one class TestDriftReportPrinter, with the fixtures in tests/managed/drift/conftest.py. A fixture builds a plain console on an io.StringIO: TerminalConsole(probe=ModeProbe(environment={'TERM': 'xterm-256color', 'COLUMNS': '120', 'NO_COLOR': '1'}, stdout=stream, stdin=io.StringIO(), plain=True)), as tests/terminal/consoles/conftest.py does. Cases:\n- A clean DriftReport(): stdout is exactly 'No drift.\\n'.\n- A drifted finding: stdout holds its path and 'edited by hand' on one line, and FIXES[DriftState.DRIFTED] after it.\n- A missing finding: path and 'missing', then 'Run hscaffold upgrade.'.\n- An unreadable finding with detail 'Permission denied': path, 'unreadable' and '(Permission denied)'.\n- Several findings are printed in the report's order (sorted by path), each followed by its fix, and 'No drift.' never appears.\n- The plain output holds no ESC character.\n- REASONS and FIXES have one entry per DriftState member.\nAssert on substrings and line order, not on the badge text of the theme.\n\nRules: AGENT.md 'Tests' (one Test<Subject> class, fixtures in conftest.py, no __init__.py, test names as sentences, parametrize, no unittest.mock). Write only these files.\n\nInterface (the tests and the code meet on it): Builds on (other tasks and T0.09):\n- hscaffold.terminal.consoles.console.TerminalConsole(probe: Optional[ModeProbe] = None, theme: Optional[Theme] = None, wrapper: Optional[LineWrapper] = None, logger: Optional[Logger] = None), with write(self, text: str) -> None (the text and a line break on the out stream) and line(self, kind: LineKind, text: str) -> None (one line behind its badge). hscaffold.terminal.modes.mode_probe.ModeProbe(environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None). hscaffold.terminal.themes.enums.LineKind, with FAILED = \"failed\" and NEXT_STEP = \"next-step\".\n- hscaffold.models.managed.drift.findings.enums.DriftState(StrEnum): DRIFTED = \"drifted\", MISSING = \"missing\", UNREADABLE = \"unreadable\".\n- hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(pydantic.BaseModel, frozen, extra=\"forbid\"): path: str, state: DriftState, detail: Optional[str] = None.\n- hscaffold.models.managed.drift.reports.drift_report.DriftReport(pydantic.BaseModel, frozen, extra=\"forbid\"): findings: List[DriftFinding] = [] (kept sorted by path); @property is_clean -> bool; @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode).\n\nhscaffold.managed.drift.drift_report_printer (src/hscaffold/managed/drift/drift_report_printer.py):\n- class DriftReportPrinter: prints a drift report through the terminal console, the drift block of S-F3-02.\n  - NO_DRIFT: ClassVar[str] = \"No drift.\"\n  - REASONS: ClassVar[Dict[DriftState, str]] = {DriftState.DRIFTED: \"edited by hand\", DriftState.MISSING: \"missing\", DriftState.UNREADABLE: \"unreadable\"}\n  - FIXES: ClassVar[Dict[DriftState, str]] = {DriftState.DRIFTED: \"Move the change to .hscaffold/overrides/, then run hscaffold upgrade.\", DriftState.MISSING: \"Run hscaffold upgrade.\", DriftState.UNREADABLE: \"Make the file readable, then run the check again.\"}\n  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None (console is TerminalConsole() when None).\n  - def show(self, report: DriftReport) -> None. A clean report: console.write(NO_DRIFT) and nothing else, so the plain stdout is exactly \"No drift.\\n\". Otherwise, for each finding in report order: console.line(LineKind.FAILED, f\"{finding.path}: {REASONS[finding.state]}\"), with f\" ({finding.detail})\" appended when detail is not None, then console.line(LineKind.NEXT_STEP, FIXES[finding.state]). \"No drift.\" is never written then. It returns nothing: the exit code is report.exit_code.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/managed/drift/test_drift_report_printer.py` collects the file, and the only error is the import of hscaffold.managed.drift.drift_report_printer or hscaffold.models.managed, which are not written yet and are named by the pinned interface. Report that error.",
    "interface": "Builds on (other tasks and T0.09):\n- hscaffold.terminal.consoles.console.TerminalConsole(probe: Optional[ModeProbe] = None, theme: Optional[Theme] = None, wrapper: Optional[LineWrapper] = None, logger: Optional[Logger] = None), with write(self, text: str) -> None (the text and a line break on the out stream) and line(self, kind: LineKind, text: str) -> None (one line behind its badge). hscaffold.terminal.modes.mode_probe.ModeProbe(environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None). hscaffold.terminal.themes.enums.LineKind, with FAILED = \"failed\" and NEXT_STEP = \"next-step\".\n- hscaffold.models.managed.drift.findings.enums.DriftState(StrEnum): DRIFTED = \"drifted\", MISSING = \"missing\", UNREADABLE = \"unreadable\".\n- hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(pydantic.BaseModel, frozen, extra=\"forbid\"): path: str, state: DriftState, detail: Optional[str] = None.\n- hscaffold.models.managed.drift.reports.drift_report.DriftReport(pydantic.BaseModel, frozen, extra=\"forbid\"): findings: List[DriftFinding] = [] (kept sorted by path); @property is_clean -> bool; @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode).\n\nhscaffold.managed.drift.drift_report_printer (src/hscaffold/managed/drift/drift_report_printer.py):\n- class DriftReportPrinter: prints a drift report through the terminal console, the drift block of S-F3-02.\n  - NO_DRIFT: ClassVar[str] = \"No drift.\"\n  - REASONS: ClassVar[Dict[DriftState, str]] = {DriftState.DRIFTED: \"edited by hand\", DriftState.MISSING: \"missing\", DriftState.UNREADABLE: \"unreadable\"}\n  - FIXES: ClassVar[Dict[DriftState, str]] = {DriftState.DRIFTED: \"Move the change to .hscaffold/overrides/, then run hscaffold upgrade.\", DriftState.MISSING: \"Run hscaffold upgrade.\", DriftState.UNREADABLE: \"Make the file readable, then run the check again.\"}\n  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None (console is TerminalConsole() when None).\n  - def show(self, report: DriftReport) -> None. A clean report: console.write(NO_DRIFT) and nothing else, so the plain stdout is exactly \"No drift.\\n\". Otherwise, for each finding in report order: console.line(LineKind.FAILED, f\"{finding.path}: {REASONS[finding.state]}\"), with f\" ({finding.detail})\" appended when detail is not None, then console.line(LineKind.NEXT_STEP, FIXES[finding.state]). \"No drift.\" is never written then. It returns nothing: the exit code is report.exit_code.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "DriftState and the DriftFinding model with its exceptions",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/models/managed/__init__.py",
      "src/hscaffold/models/managed/drift/__init__.py",
      "src/hscaffold/models/managed/drift/findings/enums.py",
      "src/hscaffold/models/managed/drift/findings/drift_finding.py",
      "src/hscaffold/models/managed/drift/findings/exceptions/__init__.py",
      "src/hscaffold/models/managed/drift/findings/exceptions/drift_finding_exceptions.py"
    ],
    "brief": "Build the enum DriftState and the Pydantic model DriftFinding of the pinned interface, with their exceptions, in a new domain models/managed/. The tests of tests/models/managed/drift/ are already written: make them pass without changing them.\n\nSpecifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: drifted, missing, unreadable), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md (models/ by domain and entity, which imports only hscaffold.models and hscaffold.exceptions and never logs, D37).\n\nFollow src/hscaffold/models/registry/entries/ (entry.py and exceptions/) as the model to copy, and AGENT.md:\n- Pydantic models: Field(description=...) on every field, a @field_validator(mode='before') per field raising its own exception, no @classmethod, extra='forbid' and frozen=True.\n- Exceptions: the grouped file with its base SEInvalidDriftFindingException first and the others sorted by name, re-exported by exceptions/__init__.py in a sorted __all__; messages 'Invalid <field>: {value!r}.' then 'Must be ...'.\n- Enums: @unique, sorted, members under Attributes:, kebab-case values.\n- Google docstrings, banners, import groups, typing from typing.\nmodels/ never logs. Create src/hscaffold/models/managed/__init__.py (empty package). Do not touch src/hscaffold/models/README.md or any other file.\n\nInterface (the tests and the code meet on it): hscaffold.models.managed.drift.findings.enums (src/hscaffold/models/managed/drift/findings/enums.py):\n- @unique class DriftState(StrEnum): DRIFTED = \"drifted\"; MISSING = \"missing\"; UNREADABLE = \"unreadable\". Members sorted by name, each listed under Attributes:.\n\nhscaffold.models.managed.drift.findings.drift_finding (src/hscaffold/models/managed/drift/findings/drift_finding.py):\n- class DriftFinding(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). One managed file that failed the drift check.\n  - path: str = Field(description=...), required. The managed file's path relative to the scope's root, with \"/\" (E-F3-01 files[].path). validate_path(mode=\"before\"): a str, stripped, non-empty; anything else (not a str, empty, blank) raises SEDriftFindingInvalidPath.\n  - state: DriftState = Field(description=...), required. validate_state(mode=\"before\"): a DriftState, or the value of one (\"drifted\", \"missing\", \"unreadable\"); anything else raises SEDriftFindingInvalidState.\n  - detail: Optional[str] = Field(default=None, description=...). The system's reason when the file cannot be read. validate_detail(mode=\"before\"): None stays None; a str is stripped and must be non-empty; anything else (not a str, empty, blank) raises SEDriftFindingInvalidDetail.\n  - Unknown keys raise pydantic.ValidationError (extra=\"forbid\"). No @classmethod: validators are @field_validator(<field>, mode=\"before\") taking (cls, value: JsonValue).\n\nhscaffold.models.managed.drift.findings.exceptions (package __init__.py re-exporting, in a sorted __all__, the classes of drift_finding_exceptions.py):\n- class SEInvalidDriftFindingException(SEInvalidModelException)  (first in the file)\n- class SEDriftFindingInvalidDetail(SEInvalidDriftFindingException)\n- class SEDriftFindingInvalidPath(SEInvalidDriftFindingException)\n- class SEDriftFindingInvalidState(SEInvalidDriftFindingException)\nEach is raised as Cls(cause: str, action: str) (SEException of hscaffold.exceptions), for example SEDriftFindingInvalidPath(f\"Invalid path: {value!r}.\", \"Must be a non-empty string.\"); EXIT_CODE is ExitCode.USAGE, inherited from SEInvalidModelException.",
    "done_when": "`uv run pytest tests/models/managed/drift -n 2` passes, `uv run pytest tests/conventions -n 2` passes, `uv run pytest tests/exceptions -n 2` passes, and `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.",
    "interface": "hscaffold.models.managed.drift.findings.enums (src/hscaffold/models/managed/drift/findings/enums.py):\n- @unique class DriftState(StrEnum): DRIFTED = \"drifted\"; MISSING = \"missing\"; UNREADABLE = \"unreadable\". Members sorted by name, each listed under Attributes:.\n\nhscaffold.models.managed.drift.findings.drift_finding (src/hscaffold/models/managed/drift/findings/drift_finding.py):\n- class DriftFinding(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). One managed file that failed the drift check.\n  - path: str = Field(description=...), required. The managed file's path relative to the scope's root, with \"/\" (E-F3-01 files[].path). validate_path(mode=\"before\"): a str, stripped, non-empty; anything else (not a str, empty, blank) raises SEDriftFindingInvalidPath.\n  - state: DriftState = Field(description=...), required. validate_state(mode=\"before\"): a DriftState, or the value of one (\"drifted\", \"missing\", \"unreadable\"); anything else raises SEDriftFindingInvalidState.\n  - detail: Optional[str] = Field(default=None, description=...). The system's reason when the file cannot be read. validate_detail(mode=\"before\"): None stays None; a str is stripped and must be non-empty; anything else (not a str, empty, blank) raises SEDriftFindingInvalidDetail.\n  - Unknown keys raise pydantic.ValidationError (extra=\"forbid\"). No @classmethod: validators are @field_validator(<field>, mode=\"before\") taking (cls, value: JsonValue).\n\nhscaffold.models.managed.drift.findings.exceptions (package __init__.py re-exporting, in a sorted __all__, the classes of drift_finding_exceptions.py):\n- class SEInvalidDriftFindingException(SEInvalidModelException)  (first in the file)\n- class SEDriftFindingInvalidDetail(SEInvalidDriftFindingException)\n- class SEDriftFindingInvalidPath(SEInvalidDriftFindingException)\n- class SEDriftFindingInvalidState(SEInvalidDriftFindingException)\nEach is raised as Cls(cause: str, action: str) (SEException of hscaffold.exceptions), for example SEDriftFindingInvalidPath(f\"Invalid path: {value!r}.\", \"Must be a non-empty string.\"); EXIT_CODE is ExitCode.USAGE, inherited from SEInvalidModelException.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "The content hash of a managed file",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/managed/digests/__init__.py",
      "src/hscaffold/managed/digests/digest.py"
    ],
    "brief": "Extend ContentDigest, which T1.02 built in src/hscaffold/managed/digests/digest.py with of(content), to the pinned interface: add of_file and the optional logger, and keep of unchanged. It hashes a managed file's content after the normalisation of REQ-T07-05: one leading UTF-8 byte order mark removed and every CRLF turned to LF, giving 'sha256:' + the hex digest. It reads files in chunks, so a CRLF split across two chunks still counts as one line ending: carry a trailing b'\\r' to the next chunk. The tests in tests/managed/digests/test_digest.py are already written: make them pass without changing them.\n\nSpecifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (REQ-T07-05, criteria 2 and 3), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01, files[].hash), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04 criterion 4), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: hashed in chunks, about a second for a few hundred files, NFR-PERF-02 not a gate), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md (managed/ holds the drift check, T7).\n\nRules of AGENT.md: one class per file; constants as ClassVar above __init__; the logger as the last constructor argument; lazy logging, DEBUG for the steps and INFO for what was done; banners; Google docstrings with Args, Returns and Notes; files opened in binary ('rb'); standard library only (hashlib). Do not catch OSError: it reaches the caller. Never log the file's content. Do not touch src/hscaffold/managed/__init__.py or any other file.\n\nInterface (the tests and the code meet on it): hscaffold.managed.digests.digest (src/hscaffold/managed/digests/digest.py):\n- class ContentDigest: the hash of a managed file's content after the normalisation of REQ-T07-05.\n  - PREFIX: ClassVar[str] = \"sha256:\"\n  - BYTE_ORDER_MARK: ClassVar[bytes] = b\"\\xef\\xbb\\xbf\"\n  - CHUNK_SIZE_BYTES: ClassVar[int] = 65536\n  - def __init__(self, logger: Optional[Logger] = None) -> None   (self.logger = logger if logger else getLogger(__name__))\n  - def normalise(self, content: bytes) -> bytes: removes one leading UTF-8 byte order mark, then replaces every b\"\\r\\n\" with b\"\\n\"; a lone b\"\\r\", a byte order mark that is not at the start and every other byte are kept.\n  - def of(self, content: bytes) -> str: \"sha256:\" followed by hashlib.sha256(self.normalise(content)).hexdigest() (64 lowercase hexadecimal characters).\n  - def of_file(self, path: Path) -> str: the same value as self.of(path.read_bytes()), computed by reading the file in binary in chunks of CHUNK_SIZE_BYTES, so that a b\"\\r\\n\" split across two chunks is still one line ending and only a byte order mark at the very start of the file is removed. It writes nothing. An OSError from opening or reading the file (FileNotFoundError, IsADirectoryError, PermissionError...) is not caught: it reaches the caller unchanged.\n  - Raises no exception of its own.",
    "done_when": "`uv run pytest tests/managed/digests -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.",
    "interface": "hscaffold.managed.digests.digest (src/hscaffold/managed/digests/digest.py):\n- class ContentDigest: the hash of a managed file's content after the normalisation of REQ-T07-05.\n  - PREFIX: ClassVar[str] = \"sha256:\"\n  - BYTE_ORDER_MARK: ClassVar[bytes] = b\"\\xef\\xbb\\xbf\"\n  - CHUNK_SIZE_BYTES: ClassVar[int] = 65536\n  - def __init__(self, logger: Optional[Logger] = None) -> None   (self.logger = logger if logger else getLogger(__name__))\n  - def normalise(self, content: bytes) -> bytes: removes one leading UTF-8 byte order mark, then replaces every b\"\\r\\n\" with b\"\\n\"; a lone b\"\\r\", a byte order mark that is not at the start and every other byte are kept.\n  - def of(self, content: bytes) -> str: \"sha256:\" followed by hashlib.sha256(self.normalise(content)).hexdigest() (64 lowercase hexadecimal characters).\n  - def of_file(self, path: Path) -> str: the same value as self.of(path.read_bytes()), computed by reading the file in binary in chunks of CHUNK_SIZE_BYTES, so that a b\"\\r\\n\" split across two chunks is still one line ending and only a byte order mark at the very start of the file is removed. It writes nothing. An OSError from opening or reading the file (FileNotFoundError, IsADirectoryError, PermissionError...) is not caught: it reaches the caller unchanged.\n  - Raises no exception of its own.",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "The DriftReport model with its exceptions",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K06"
    ],
    "files": [
      "src/hscaffold/models/managed/drift/__init__.py",
      "src/hscaffold/models/managed/drift/reports/drift_report.py",
      "src/hscaffold/models/managed/drift/reports/exceptions/__init__.py",
      "src/hscaffold/models/managed/drift/reports/exceptions/drift_report_exceptions.py"
    ],
    "brief": "Build the Pydantic model DriftReport of the pinned interface, with its exceptions, in models/managed/drift/. It holds the drift findings of one check, sorted by path, and the exit code they give. The tests in tests/models/managed/drift/reports/test_drift_report.py are already written: make them pass without changing them. DriftState and DriftFinding already exist in hscaffold.models.managed.drift: import them, never redefine them.\n\nSpecifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04: exit 1 when any file is listed, 0 otherwise), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04 postconditions), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01: sorted by path, one entry per path), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md (D37: models/ imports only hscaffold.models and hscaffold.exceptions, never logs).\n\nFollow src/hscaffold/models/registry/entries/ as the model to copy, and AGENT.md (Pydantic models, Exceptions, Typing, Docstrings). ExitCode is hscaffold.exceptions.enums.ExitCode. The properties go under the 'Publicly Exposed Methods' banner. Do not touch any other file.\n\nInterface (the tests and the code meet on it): Builds on hscaffold.models.managed.drift (another task): DriftState(StrEnum) with DRIFTED = \"drifted\", MISSING = \"missing\", UNREADABLE = \"unreadable\" in hscaffold.models.managed.drift.findings.enums; DriftFinding(pydantic.BaseModel, frozen, extra=\"forbid\") with path: str, state: DriftState, detail: Optional[str] = None in hscaffold.models.managed.drift.findings.drift_finding; its exceptions SEDriftFindingInvalidPath, SEDriftFindingInvalidState and SEDriftFindingInvalidDetail in hscaffold.models.managed.drift.findings.exceptions.\n\nhscaffold.models.managed.drift.reports.drift_report (src/hscaffold/models/managed/drift/reports/drift_report.py):\n- class DriftReport(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). The verdict of one drift check of one scope.\n  - findings: List[DriftFinding] = Field(default_factory=list, description=...). validate_findings(mode=\"before\"), a @field_validator taking (cls, value: JsonValue), no @classmethod: None becomes []; a list or a tuple whose items are DriftFinding instances or dicts (a dict is built with DriftFinding.model_validate, so a bad dict raises its DriftFinding exception unchanged) is returned as a list sorted by path; any other value, an item that is neither a DriftFinding nor a dict, or two findings with the same path raise SEDriftReportInvalidFindings.\n  - @property is_clean -> bool: True when findings is empty.\n  - @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode): ExitCode.SUCCESS (0) when is_clean, else ExitCode.FAILURE (1).\n  - Unknown keys raise pydantic.ValidationError (extra=\"forbid\").\n\nhscaffold.models.managed.drift.reports.exceptions (package __init__.py re-exporting, in a sorted __all__, the classes of drift_report_exceptions.py):\n- class SEInvalidDriftReportException(SEInvalidModelException)  (first in the file)\n- class SEDriftReportInvalidFindings(SEInvalidDriftReportException)\nRaised as Cls(cause: str, action: str), for example SEDriftReportInvalidFindings(f\"Invalid findings: {value!r}.\", \"Must be a list of drift findings with distinct paths.\"); EXIT_CODE is ExitCode.USAGE, inherited.",
    "done_when": "`uv run pytest tests/models/managed -n 2` passes, `uv run pytest tests/conventions -n 2` and `uv run pytest tests/exceptions -n 2` pass, and `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.",
    "interface": "Builds on hscaffold.models.managed.drift (another task): DriftState(StrEnum) with DRIFTED = \"drifted\", MISSING = \"missing\", UNREADABLE = \"unreadable\" in hscaffold.models.managed.drift.findings.enums; DriftFinding(pydantic.BaseModel, frozen, extra=\"forbid\") with path: str, state: DriftState, detail: Optional[str] = None in hscaffold.models.managed.drift.findings.drift_finding; its exceptions SEDriftFindingInvalidPath, SEDriftFindingInvalidState and SEDriftFindingInvalidDetail in hscaffold.models.managed.drift.findings.exceptions.\n\nhscaffold.models.managed.drift.reports.drift_report (src/hscaffold/models/managed/drift/reports/drift_report.py):\n- class DriftReport(pydantic.BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). The verdict of one drift check of one scope.\n  - findings: List[DriftFinding] = Field(default_factory=list, description=...). validate_findings(mode=\"before\"), a @field_validator taking (cls, value: JsonValue), no @classmethod: None becomes []; a list or a tuple whose items are DriftFinding instances or dicts (a dict is built with DriftFinding.model_validate, so a bad dict raises its DriftFinding exception unchanged) is returned as a list sorted by path; any other value, an item that is neither a DriftFinding nor a dict, or two findings with the same path raise SEDriftReportInvalidFindings.\n  - @property is_clean -> bool: True when findings is empty.\n  - @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode): ExitCode.SUCCESS (0) when is_clean, else ExitCode.FAILURE (1).\n  - Unknown keys raise pydantic.ValidationError (extra=\"forbid\").\n\nhscaffold.models.managed.drift.reports.exceptions (package __init__.py re-exporting, in a sorted __all__, the classes of drift_report_exceptions.py):\n- class SEInvalidDriftReportException(SEInvalidModelException)  (first in the file)\n- class SEDriftReportInvalidFindings(SEInvalidDriftReportException)\nRaised as Cls(cause: str, action: str), for example SEDriftReportInvalidFindings(f\"Invalid findings: {value!r}.\", \"Must be a list of drift findings with distinct paths.\"); EXIT_CODE is ExitCode.USAGE, inherited.",
    "wave": 3
  },
  {
    "id": "K09",
    "title": "The DriftCheck class",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/managed/drift/__init__.py",
      "src/hscaffold/managed/drift/drift_check.py"
    ],
    "brief": "Build DriftCheck of the pinned interface in src/hscaffold/managed/drift/. It is the class the CI and doctor (T1.10) call. It compares each managed file of one scope with its hash in the manifest, lists every file edited by hand, missing or unreadable in a DriftReport, and writes nothing. The tests in tests/managed/drift/ are already written: make them pass without changing them. ContentDigest, DriftState, DriftFinding and DriftReport already exist: import them, never redefine them.\n\nThe manifest itself, its file and its validation are T1.02's (same sprint, not a prerequisite). DriftCheck takes the manifest's path-to-hash mapping as given and reads no manifest file.\n\nSpecifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04, criteria 1 to 4 and 6; criterion 7 'outdated' and exit 2 are out of scope), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (REQ-T07-05), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md (REQ-T07-02), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: main flow, A1, A4, E3, E4, postconditions, no network and no credential), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md (BR-F3-02), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15). Layout: docs/specs/03-technical/repository-layout.md.\n\nRules of AGENT.md: one class per file; the logger as the last constructor argument, and no logger passed when creating ContentDigest (ContentDigest()); lazy logging, DEBUG for each file and INFO for the counts, and a WARNING for an unreadable file, logging type(error).__name__ only; catch the specific OSError (FileNotFoundError for missing), never a broad Exception, and name it error; no method named run, start or stop; banners and Google docstrings with Notes for the read-only rule. Do not touch src/hscaffold/managed/__init__.py or any other file.\n\nInterface (the tests and the code meet on it): Builds on (other tasks):\n- hscaffold.managed.digests.digest.ContentDigest: __init__(self, logger: Optional[Logger] = None) -> None; of_file(self, path: Path) -> str returns \"sha256:\" + the sha256 hex digest of the file's content with one leading UTF-8 byte order mark removed and every CRLF turned to LF; an OSError from opening or reading reaches the caller unchanged.\n- hscaffold.models.managed.drift.findings.enums.DriftState(StrEnum): DRIFTED = \"drifted\", MISSING = \"missing\", UNREADABLE = \"unreadable\".\n- hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(pydantic.BaseModel, frozen, extra=\"forbid\"): path: str, state: DriftState, detail: Optional[str] = None.\n- hscaffold.models.managed.drift.reports.drift_report.DriftReport(pydantic.BaseModel, frozen, extra=\"forbid\"): findings: List[DriftFinding] = [] (kept sorted by path); @property is_clean -> bool; @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode), ExitCode.SUCCESS (0) when clean, else ExitCode.FAILURE (1).\n\nhscaffold.managed.drift.drift_check (src/hscaffold/managed/drift/drift_check.py):\n- class DriftCheck: compares each managed file of one scope with its hash in the manifest, and writes nothing.\n  - def __init__(self, root: Path, expected: Mapping[str, str], hasher: Optional[ContentDigest] = None, logger: Optional[Logger] = None) -> None. root: the scope's root folder. expected: each managed file's path relative to root, with \"/\" (E-F3-01 files[].path), mapped to its manifest hash \"sha256:<64 hex>\" (files[].hash). Attributes: root, expected, hasher (ContentDigest() when None), logger.\n  - def check(self) -> DriftReport. For each path of expected, in sorted order, it takes the file root.joinpath(*path.split(\"/\")):\n    - it does not exist: DriftFinding(path=path, state=DriftState.MISSING);\n    - it exists but opening or reading it raises OSError (a folder in its place included): DriftFinding(path=path, state=DriftState.UNREADABLE, detail=error.strerror or type(error).__name__);\n    - self.hasher.of_file(file) differs from expected[path]: DriftFinding(path=path, state=DriftState.DRIFTED);\n    - equal: clean, not listed.\n    Returns DriftReport(findings=[...]); an empty expected gives a clean report. It raises no exception for a file. It reads no file that is not a key of expected (the overrides folder .hscaffold/overrides/ included). It creates, changes and deletes nothing, opens no network connection, and reads no credential or environment variable. It logs DEBUG for each file and INFO for the counts (checked, drifted, missing, unreadable).\n  - It has no run, start or stop method (it is not a runnable).",
    "done_when": "`uv run pytest tests/managed/drift -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.",
    "interface": "Builds on (other tasks):\n- hscaffold.managed.digests.digest.ContentDigest: __init__(self, logger: Optional[Logger] = None) -> None; of_file(self, path: Path) -> str returns \"sha256:\" + the sha256 hex digest of the file's content with one leading UTF-8 byte order mark removed and every CRLF turned to LF; an OSError from opening or reading reaches the caller unchanged.\n- hscaffold.models.managed.drift.findings.enums.DriftState(StrEnum): DRIFTED = \"drifted\", MISSING = \"missing\", UNREADABLE = \"unreadable\".\n- hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(pydantic.BaseModel, frozen, extra=\"forbid\"): path: str, state: DriftState, detail: Optional[str] = None.\n- hscaffold.models.managed.drift.reports.drift_report.DriftReport(pydantic.BaseModel, frozen, extra=\"forbid\"): findings: List[DriftFinding] = [] (kept sorted by path); @property is_clean -> bool; @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode), ExitCode.SUCCESS (0) when clean, else ExitCode.FAILURE (1).\n\nhscaffold.managed.drift.drift_check (src/hscaffold/managed/drift/drift_check.py):\n- class DriftCheck: compares each managed file of one scope with its hash in the manifest, and writes nothing.\n  - def __init__(self, root: Path, expected: Mapping[str, str], hasher: Optional[ContentDigest] = None, logger: Optional[Logger] = None) -> None. root: the scope's root folder. expected: each managed file's path relative to root, with \"/\" (E-F3-01 files[].path), mapped to its manifest hash \"sha256:<64 hex>\" (files[].hash). Attributes: root, expected, hasher (ContentDigest() when None), logger.\n  - def check(self) -> DriftReport. For each path of expected, in sorted order, it takes the file root.joinpath(*path.split(\"/\")):\n    - it does not exist: DriftFinding(path=path, state=DriftState.MISSING);\n    - it exists but opening or reading it raises OSError (a folder in its place included): DriftFinding(path=path, state=DriftState.UNREADABLE, detail=error.strerror or type(error).__name__);\n    - self.hasher.of_file(file) differs from expected[path]: DriftFinding(path=path, state=DriftState.DRIFTED);\n    - equal: clean, not listed.\n    Returns DriftReport(findings=[...]); an empty expected gives a clean report. It raises no exception for a file. It reads no file that is not a key of expected (the overrides folder .hscaffold/overrides/ included). It creates, changes and deletes nothing, opens no network connection, and reads no credential or environment variable. It logs DEBUG for each file and INFO for the counts (checked, drifted, missing, unreadable).\n  - It has no run, start or stop method (it is not a runnable).",
    "wave": 4
  },
  {
    "id": "K10",
    "title": "The DriftReportPrinter class",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K07"
    ],
    "files": [
      "src/hscaffold/managed/drift/drift_report_printer.py"
    ],
    "brief": "Build DriftReportPrinter of the pinned interface in src/hscaffold/managed/drift/. It prints a DriftReport through the TerminalConsole of T0.09: only 'No drift.' for a clean report, otherwise one FAILED line per listed file (path and reason) followed by a NEXT_STEP line with its fix. This is the drift block of S-F3-02, which doctor (T1.10) will print. The tests in tests/managed/drift/ are already written: make them pass without changing them. DriftState, DriftFinding and DriftReport already exist in hscaffold.models.managed: import them.\n\nSpecifications: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04, criteria 1, 2 and 5), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04: step 5, A2, E3, E4; stdout stable, logs on stderr; plain text under NO_COLOR), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md (S-F3-02 drift and fix lines; wording Proposed), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15).\n\nRules of AGENT.md: one class per file; constants as ClassVar in UPPER_CASE above __init__ and listed under Attributes:; the logger as the last constructor argument, and no logger passed when creating TerminalConsole (TerminalConsole()); no print (the console writes); lazy logging, INFO for what was printed; match/case or a ClassVar mapping on DriftState; banners and Google docstrings. Do not touch src/hscaffold/managed/__init__.py or any other file.\n\nInterface (the tests and the code meet on it): Builds on (other tasks and T0.09):\n- hscaffold.terminal.consoles.console.TerminalConsole(probe: Optional[ModeProbe] = None, theme: Optional[Theme] = None, wrapper: Optional[LineWrapper] = None, logger: Optional[Logger] = None), with write(self, text: str) -> None (the text and a line break on the out stream) and line(self, kind: LineKind, text: str) -> None (one line behind its badge). hscaffold.terminal.modes.mode_probe.ModeProbe(environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None). hscaffold.terminal.themes.enums.LineKind, with FAILED = \"failed\" and NEXT_STEP = \"next-step\".\n- hscaffold.models.managed.drift.findings.enums.DriftState(StrEnum): DRIFTED = \"drifted\", MISSING = \"missing\", UNREADABLE = \"unreadable\".\n- hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(pydantic.BaseModel, frozen, extra=\"forbid\"): path: str, state: DriftState, detail: Optional[str] = None.\n- hscaffold.models.managed.drift.reports.drift_report.DriftReport(pydantic.BaseModel, frozen, extra=\"forbid\"): findings: List[DriftFinding] = [] (kept sorted by path); @property is_clean -> bool; @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode).\n\nhscaffold.managed.drift.drift_report_printer (src/hscaffold/managed/drift/drift_report_printer.py):\n- class DriftReportPrinter: prints a drift report through the terminal console, the drift block of S-F3-02.\n  - NO_DRIFT: ClassVar[str] = \"No drift.\"\n  - REASONS: ClassVar[Dict[DriftState, str]] = {DriftState.DRIFTED: \"edited by hand\", DriftState.MISSING: \"missing\", DriftState.UNREADABLE: \"unreadable\"}\n  - FIXES: ClassVar[Dict[DriftState, str]] = {DriftState.DRIFTED: \"Move the change to .hscaffold/overrides/, then run hscaffold upgrade.\", DriftState.MISSING: \"Run hscaffold upgrade.\", DriftState.UNREADABLE: \"Make the file readable, then run the check again.\"}\n  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None (console is TerminalConsole() when None).\n  - def show(self, report: DriftReport) -> None. A clean report: console.write(NO_DRIFT) and nothing else, so the plain stdout is exactly \"No drift.\\n\". Otherwise, for each finding in report order: console.line(LineKind.FAILED, f\"{finding.path}: {REASONS[finding.state]}\"), with f\" ({finding.detail})\" appended when detail is not None, then console.line(LineKind.NEXT_STEP, FIXES[finding.state]). \"No drift.\" is never written then. It returns nothing: the exit code is report.exit_code.",
    "done_when": "`uv run pytest tests/managed/drift -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src tests` and `uv run mypy src` report nothing on these files.",
    "interface": "Builds on (other tasks and T0.09):\n- hscaffold.terminal.consoles.console.TerminalConsole(probe: Optional[ModeProbe] = None, theme: Optional[Theme] = None, wrapper: Optional[LineWrapper] = None, logger: Optional[Logger] = None), with write(self, text: str) -> None (the text and a line break on the out stream) and line(self, kind: LineKind, text: str) -> None (one line behind its badge). hscaffold.terminal.modes.mode_probe.ModeProbe(environment: Optional[Mapping[str, str]] = None, stdout: Optional[TextIO] = None, stdin: Optional[TextIO] = None, plain: bool = False, non_interactive: bool = False, logger: Optional[Logger] = None). hscaffold.terminal.themes.enums.LineKind, with FAILED = \"failed\" and NEXT_STEP = \"next-step\".\n- hscaffold.models.managed.drift.findings.enums.DriftState(StrEnum): DRIFTED = \"drifted\", MISSING = \"missing\", UNREADABLE = \"unreadable\".\n- hscaffold.models.managed.drift.findings.drift_finding.DriftFinding(pydantic.BaseModel, frozen, extra=\"forbid\"): path: str, state: DriftState, detail: Optional[str] = None.\n- hscaffold.models.managed.drift.reports.drift_report.DriftReport(pydantic.BaseModel, frozen, extra=\"forbid\"): findings: List[DriftFinding] = [] (kept sorted by path); @property is_clean -> bool; @property exit_code -> ExitCode (hscaffold.exceptions.enums.ExitCode).\n\nhscaffold.managed.drift.drift_report_printer (src/hscaffold/managed/drift/drift_report_printer.py):\n- class DriftReportPrinter: prints a drift report through the terminal console, the drift block of S-F3-02.\n  - NO_DRIFT: ClassVar[str] = \"No drift.\"\n  - REASONS: ClassVar[Dict[DriftState, str]] = {DriftState.DRIFTED: \"edited by hand\", DriftState.MISSING: \"missing\", DriftState.UNREADABLE: \"unreadable\"}\n  - FIXES: ClassVar[Dict[DriftState, str]] = {DriftState.DRIFTED: \"Move the change to .hscaffold/overrides/, then run hscaffold upgrade.\", DriftState.MISSING: \"Run hscaffold upgrade.\", DriftState.UNREADABLE: \"Make the file readable, then run the check again.\"}\n  - def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None (console is TerminalConsole() when None).\n  - def show(self, report: DriftReport) -> None. A clean report: console.write(NO_DRIFT) and nothing else, so the plain stdout is exactly \"No drift.\\n\". Otherwise, for each finding in report order: console.line(LineKind.FAILED, f\"{finding.path}: {REASONS[finding.state]}\"), with f\" ({finding.detail})\" appended when detail is not None, then console.line(LineKind.NEXT_STEP, FIXES[finding.state]). \"No drift.\" is never written then. It returns nothing: the exit code is report.exit_code.",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "README and code graph of src/hscaffold/models/managed",
    "agent": "doc-writer",
    "depends_on": [
      "K06",
      "K07"
    ],
    "files": [
      "src/hscaffold/models/managed/README.md",
      "src/hscaffold/models/managed/.graphify/"
    ],
    "brief": "Write src/hscaffold/models/managed/README.md, the README of the new models package, in the shape of the root README, using the readme skill (.claude/skills/readme/) as src/hscaffold/models/config/README.md does. Sections in order: header, table of contents, overview, business logic, how it works with a Mermaid diagram, code graph and structure.\n\nDescribe what this ticket built:\n- DriftState (drift/findings/enums.py): drifted, missing, unreadable.\n- DriftFinding (drift/findings/drift_finding.py): path, state and the optional system reason, with its exceptions in drift/findings/exceptions/.\n- DriftReport (drift/reports/drift_report.py): the findings sorted by path with distinct paths, is_clean, and exit_code 0 when clean and 1 otherwise, with its exceptions in drift/reports/exceptions/.\nSay that they validate and raise, never log, and import only hscaffold.models and hscaffold.exceptions (D37). Say that the manifest model is T1.02's. State nothing the specifications do not state.\n\nLink by their IDs, as paths relative to the README: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), docs/specs/03-technical/repository-layout.md.\n\nDraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/managed`. Plain British English, no em dash (TKT-29). Do not touch src/hscaffold/models/README.md, a container's README left to the run, or any other file.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/managed` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K11",
    "title": "README and code graph of src/hscaffold/managed",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/managed/README.md",
      "src/hscaffold/managed/.graphify/"
    ],
    "brief": "Rewrite src/hscaffold/managed/README.md in the shape of the root README, using the readme skill (.claude/skills/readme/) as src/hscaffold/models/README.md does. Today it is a stub. Sections in order: header, table of contents, overview, business logic, how it works with a Mermaid diagram, code graph and structure.\n\nDescribe what this ticket built:\n- ContentDigest (digests/digest.py): the sha256 of the content after CRLF is turned to LF and one leading byte order mark is removed, read in chunks, the same on Windows, macOS and Linux.\n- DriftCheck (drift/drift_check.py): compares each file of the manifest's path-to-hash mapping, lists drifted, missing and unreadable files in a DriftReport (models/managed/), writes nothing and needs no network and no credential. Files of the overrides folder are not managed files and are never drift.\n- DriftReportPrinter (drift/drift_report_printer.py): 'No drift.' or each file with its reason and fix, and the exit code 0 or 1 of DriftReport.exit_code.\nSay that the manifest (T1.02), template rendering (T1.01), overrides (T1.03) and the doctor command that calls the check (T1.10) are other tickets of the roadmap. State nothing the specifications do not state.\n\nLink the specifications by their IDs: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md (REQ-T07-04), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md (REQ-T07-05), docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md (REQ-T07-02), docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md (UC-F3-04), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md (BR-F3-03), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md (BR-F3-02), docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md (E-F3-01), docs/specs/06-decisions/product/d15-managed-files-plus-overrides.md (D15), docs/specs/03-technical/t07-templates-and-managed-files/README.md (T7) and docs/specs/03-technical/repository-layout.md, all as paths relative to the README.\n\nDraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/managed`. Plain British English, no em dash (TKT-29). Do not touch src/hscaffold/README.md or any other README.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/managed` prints nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>

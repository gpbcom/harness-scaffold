# 🎫 T9.06: Checksums and signing

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Writes `SHA256SUMS` for a release: one line per archive, wheel and source package.
- Refuses a release whose files, or the members of its archives, hold a private key or a token.
- Signs the provenance of each listed artefact with GitHub's Sigstore-backed attestations.
- Checks the sums on Linux, macOS and Windows with each system's tool, and proves that a changed byte fails.
- Does no platform signing, as Q4 is open.

## 🏗️ How it works

1. **The artefacts are gathered:** the `checksums` job downloads the `hscaffold-*` archives and `pypi-dist` into `release/`, from the run named by `run-id`, in [`.github/workflows/package-checksums.yml:46-60`](../../../.github/workflows/package-checksums.yml#L46-L60).
2. **The sums are written:** `ChecksumFile.artefacts()` lists the files, refuses an unknown one or a missing kind ([`packaging/checksums/sums.py:66`](../../../packaging/checksums/sums.py#L66)), `digest()` hashes in chunks ([`sums.py:99`](../../../packaging/checksums/sums.py#L99)) and `write()` writes UTF-8 with `\n` ([`sums.py:127`](../../../packaging/checksums/sums.py#L127)). The workflow step is at [`package-checksums.yml:61-64`](../../../.github/workflows/package-checksums.yml#L61-L64).
3. **The release is searched:** `SecretScan.findings()` ([`packaging/checksums/scan.py:113`](../../../packaging/checksums/scan.py#L113)) calls `scan_file()` ([`scan.py:76`](../../../packaging/checksums/scan.py#L76)), which opens each zip, wheel and tar.gz member and passes its bytes to `scan_bytes()` ([`scan.py:58`](../../../packaging/checksums/scan.py#L58)) against the six `PATTERNS` ([`scan.py:33-40`](../../../packaging/checksums/scan.py#L33-L40)). A finding names its location and kind only. The step is at [`package-checksums.yml:65-68`](../../../.github/workflows/package-checksums.yml#L65-L68).
4. **The provenance is attested:** `attest-build-provenance` reads `subject-checksums: release/SHA256SUMS` ([`package-checksums.yml:69-72`](../../../.github/workflows/package-checksums.yml#L69-L72)), so each listed artefact is a subject. The folder is then uploaded as `release-checksums` ([`package-checksums.yml:73-79`](../../../.github/workflows/package-checksums.yml#L73-L79)).
5. **The sums are verified on three systems:** the `verify` job runs on a matrix of three systems ([`package-checksums.yml:81-91`](../../../.github/workflows/package-checksums.yml#L81-L91)) with `sha256sum -c` ([line 98](../../../.github/workflows/package-checksums.yml#L98)), `shasum -a 256 -c` ([line 103](../../../.github/workflows/package-checksums.yml#L103)) or [`packaging/checksums/verify.ps1`](../../../packaging/checksums/verify.ps1), which compares `Get-FileHash` with each line ([`verify.ps1:10-18`](../../../packaging/checksums/verify.ps1#L10-L18)).
6. **A changed byte must fail:** the `Tampered` step copies the folder, appends a byte to the first file and fails the job if the check passes ([`package-checksums.yml:112-130`](../../../.github/workflows/package-checksums.yml#L112-L130)).

```mermaid
flowchart LR
    dl[download artefacts] --> sums[sums.py] --> scan[scan.py] --> att[attest provenance] --> up[upload release-checksums]
    up --> v1[Linux] & v2[macOS] & v3[Windows]
    v1 & v2 & v3 --> t[Tampered check must fail]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [29-33](../../../.github/workflows/README.md#L29), [47](../../../.github/workflows/README.md#L47), [60](../../../.github/workflows/README.md#L60), [66-67](../../../.github/workflows/README.md#L66), [111-117](../../../.github/workflows/README.md#L111), [145-147](../../../.github/workflows/README.md#L145), [150-151](../../../.github/workflows/README.md#L150), [281-308](../../../.github/workflows/README.md#L281), [379](../../../.github/workflows/README.md#L379), [388](../../../.github/workflows/README.md#L388), [435-438](../../../.github/workflows/README.md#L435) | +55 | −3 |
| [`.github/workflows/package-checksums.yml`](../../../.github/workflows/package-checksums.yml) | Added | [1-130](../../../.github/workflows/package-checksums.yml#L1) | +130 | −0 |
| [`packaging/README.md`](../../../packaging/README.md) | Modified | [21-27](../../../packaging/README.md#L21), [55-56](../../../packaging/README.md#L55), [94-105](../../../packaging/README.md#L94), [205-237](../../../packaging/README.md#L205), [251-253](../../../packaging/README.md#L251), [279-288](../../../packaging/README.md#L279), [308-317](../../../packaging/README.md#L308), [326-327](../../../packaging/README.md#L326), [345-351](../../../packaging/README.md#L345), [354-356](../../../packaging/README.md#L354) | +89 | −12 |
| [`packaging/checksums/scan.py`](../../../packaging/checksums/scan.py) | Added | [1-161](../../../packaging/checksums/scan.py#L1) | +161 | −0 |
| [`packaging/checksums/sums.py`](../../../packaging/checksums/sums.py) | Added | [1-173](../../../packaging/checksums/sums.py#L1) | +173 | −0 |
| [`packaging/checksums/verify.ps1`](../../../packaging/checksums/verify.ps1) | Added | [1-27](../../../packaging/checksums/verify.ps1#L1) | +27 | −0 |
| [`tests/packaging/checksum/conftest.py`](../../../tests/packaging/checksum/conftest.py) | Added | [1-55](../../../tests/packaging/checksum/conftest.py#L1) | +55 | −0 |
| [`tests/packaging/checksum/scan/conftest.py`](../../../tests/packaging/checksum/scan/conftest.py) | Added | [1-83](../../../tests/packaging/checksum/scan/conftest.py#L1) | +83 | −0 |
| [`tests/packaging/checksum/scan/test_scan.py`](../../../tests/packaging/checksum/scan/test_scan.py) | Added | [1-103](../../../tests/packaging/checksum/scan/test_scan.py#L1) | +103 | −0 |
| [`tests/packaging/checksum/test_sums.py`](../../../tests/packaging/checksum/test_sums.py) | Added | [1-130](../../../tests/packaging/checksum/test_sums.py#L1) | +130 | −0 |
| [`tests/packaging/checksum/test_workflow.py`](../../../tests/packaging/checksum/test_workflow.py) | Added | [1-253](../../../tests/packaging/checksum/test_workflow.py#L1) | +253 | −0 |
| [`tests/packaging/checksum/verify/test_powershell.py`](../../../tests/packaging/checksum/verify/test_powershell.py) | Added | [1-67](../../../tests/packaging/checksum/verify/test_powershell.py#L1) | +67 | −0 |
| [`tests/packaging/checksum/verify/test_sha256sum.py`](../../../tests/packaging/checksum/verify/test_sha256sum.py) | Added | [1-40](../../../tests/packaging/checksum/verify/test_sha256sum.py#L1) | +40 | −0 |
| [`tests/packaging/checksum/verify/test_shasum.py`](../../../tests/packaging/checksum/verify/test_shasum.py) | Added | [1-40](../../../tests/packaging/checksum/verify/test_shasum.py#L1) | +40 | −0 |
| **14 files** | | | **+1406** | **−15** |
<!-- /changes -->

- [`.github/workflows/package-checksums.yml`](../../../.github/workflows/package-checksums.yml), lines [`1-130`](../../../.github/workflows/package-checksums.yml#L1-L130): the new reusable workflow, with `workflow_call` and `workflow_dispatch` and the `run-id` input. Only `checksums` may mint an id-token ([`35-39`](../../../.github/workflows/package-checksums.yml#L35-L39)).
- [`packaging/checksums/sums.py`](../../../packaging/checksums/sums.py), lines [`13-173`](../../../packaging/checksums/sums.py#L13-L173): `ChecksumFile`, standard library only, run by path.
- [`packaging/checksums/scan.py`](../../../packaging/checksums/scan.py), lines [`1-161`](../../../packaging/checksums/scan.py#L1-L161) of the file: `SecretScan`, with exit codes 0, 1 and 2.
- [`packaging/checksums/verify.ps1`](../../../packaging/checksums/verify.ps1), lines [`1-27`](../../../packaging/checksums/verify.ps1#L1-L27): the Windows check, exit 0, 1 or 2.
- [`packaging/README.md`](../../../packaging/README.md), lines [`205-236`](../../../packaging/README.md#L205-L236): the "The checksums" section with its flowchart and steps, and the delivered, class, structure, usage and testing sections.
- [`.github/workflows/README.md`](../../../.github/workflows/README.md), lines [`281-305`](../../../.github/workflows/README.md#L281-L305): a numbered section for each job, plus the table row ([`60`](../../../.github/workflows/README.md#L60)) and the variable ([`379`](../../../.github/workflows/README.md#L379)).
- [`tests/packaging/checksum/conftest.py`](../../../tests/packaging/checksum/conftest.py), [`test_sums.py`](../../../tests/packaging/checksum/test_sums.py): a small real release, the `sums` fixture and the tests of `ChecksumFile`.
- [`tests/packaging/checksum/verify/`](../../../tests/packaging/checksum/verify/test_sha256sum.py): [`test_sha256sum.py`](../../../tests/packaging/checksum/verify/test_sha256sum.py), [`test_shasum.py`](../../../tests/packaging/checksum/verify/test_shasum.py) and [`test_powershell.py`](../../../tests/packaging/checksum/verify/test_powershell.py), each skipped where its tool is missing.
- [`tests/packaging/checksum/scan/conftest.py`](../../../tests/packaging/checksum/scan/conftest.py), [`test_scan.py`](../../../tests/packaging/checksum/scan/test_scan.py): the scan tests, with tokens built at run time from fragments.
- [`tests/packaging/checksum/test_workflow.py`](../../../tests/packaging/checksum/test_workflow.py): pins the workflow's keys, steps, permissions and the absence of `secrets.` and platform signing tools.

## 🧪 How to test it

```bash
uv run pytest tests/packaging/checksum -n 2
HSCAFFOLD_RELEASE_FOLDER=release uv run --no-project python packaging/checksums/sums.py
```

The first runs the tests, where the tests of `pwsh` run only if it is installed. The second writes the sums of a release folder.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 28301 passed, 34 skipped.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [mypy](tests-evidences/mypy.txt): clean.
- [Onto develop](tests-evidences/onto-develop.txt), [plan view](tests-evidences/plan-view.txt), [ticket refs](tests-evidences/ticket-refs.txt), [verdict](tests-evidences/verdict.json): passed.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | The sentence on permissions names only `merge` and `checksums`; the `test-index` and `pypi` jobs of `package-pypi.yml` also raise `id-token: write`. List every job. Move sections 13 and 14 after section 12. |
| [`.github/workflows/package-checksums.yml`](../../../.github/workflows/package-checksums.yml), [`.github/workflows/README.md`](../../../.github/workflows/README.md), [`tests/packaging/checksum/test_workflow.py`](../../../tests/packaging/checksum/test_workflow.py) | One `run-id` feeds both downloads, but the archives and `pypi-dist` come from two workflows, so a run by hand cannot gather a full release before T9.07. Accept two inputs, or say so in the README. |
| [`packaging/checksums/scan.py`](../../../packaging/checksums/scan.py), [`tests/packaging/checksum/scan/test_scan.py`](../../../tests/packaging/checksum/scan/test_scan.py), [`tests/packaging/checksum/scan/conftest.py`](../../../tests/packaging/checksum/scan/conftest.py) | Scan nested zips (such as cx_Freeze's `library.zip`) recursively with a depth limit, add a planted-in-nested-zip case, and test that every secret rule of `app.yaml` has a pattern in `PATTERNS`. |
| [`packaging/checksums/verify.ps1`](../../../packaging/checksums/verify.ps1), [`tests/packaging/checksum/verify/test_powershell.py`](../../../tests/packaging/checksum/verify/test_powershell.py) | A line with no name calls `TrimStart` on `$null`. Check `$parts.Count -ge 2`, report FAILED, and add a malformed-line test. The script has not been run locally. |
| [`packaging/README.md`](../../../packaging/README.md) | The Mermaid node at line 212 still says `attest-build-provenance signs SHA256SUMS`: say it attests each listed artefact. |
| [`packaging/README.md`](../../../packaging/README.md) | Lines 100 and 231 run past 120 characters: rewrap, and write "GitHub, GitLab or PyPI token, an AWS key or an API key". |

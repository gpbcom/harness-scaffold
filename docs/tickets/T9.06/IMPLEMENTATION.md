# 🎫 T9.06: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- `SHA256SUMS` has one line per archive, wheel and source package, and passes `sha256sum -c`, `shasum -a 256 -c` and a `Get-FileHash` comparison ([TICKET.md](TICKET.md), criteria 1 and 2).
- No platform signing while Q4 is open, and provenance signed by the pipeline (criteria 3 and 4).
- No credential in an artefact (criterion 5, REQ-T08-03), and the scan must not leak what it finds.
- The scripts of `packaging/` run by path with the standard library only, like [`packaging/checksums/sums.py`](../../../packaging/checksums/sums.py).
- The file-encoding convention test flags `open` calls with no encoding, and a scanner exemption is refused (TKT-19).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where an archive is read for secrets | Whole member in memory | Chunks with overlap | Memory bounded by the largest member |
| [📜 D2](#d2) | A broken archive in the scan | Log and re-raise | Report it as a finding | The release fails, not passes unscanned |
| [📜 D3](#d3) | The Tampered step | One bash script with a status variable | Three steps by system | One long script |
| [📜 D4](#d4) | Provenance subject | Each artefact via `subject-checksums` | Attest `SHA256SUMS` itself | The sums file is not a subject |
| [📜 D5](#d5) | Building tar.gz fixtures | `GzipFile` around `TarFile` | `tarfile.open("w:gz")` | A few more lines |
| [📜 D6](#d6) | Test fixtures | `sums` and `plant` fixtures, tokens built from fragments | A helper in each file, or token literals | More indirection |
| [📜 D7](#d7) | Hashing and release checks | `iter(read(CHUNK_SIZE_B))`, kinds in `KINDS` | `hashlib.file_digest` | Longer than `file_digest` |
| [📜 D8](#d8) | `verify.ps1` line parsing | `-split '\s+', 2` and `-ieq` | A regex on 64 hex digits | Digest shape unchecked |
| [📜 D9](#d9) | Test strictness | Exact keys and step counts | Only the listed values | Any added key fails |
| [📜 D10](#d10) | README wording | Names the secrets and attested artefacts the code uses | Generic wording | Longer sentences |

## <a id="d1"></a>📜 D1: Where an archive is read for secrets

**Chosen:** whole members in memory · **Where:** [`packaging/checksums/scan.py:76-111`](../../../packaging/checksums/scan.py#L76-L111) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `zipfile.read` and `tarfile.extractfile` per member | Simple, and cannot miss a secret split across chunks | Memory is the largest member, not the archive |
| Stream in chunks with overlap | Bounded memory | More code, and a pattern can straddle a boundary |

**Trade-off:** the frozen archives are tens of megabytes (documented at [`scan.py:30`](../../../packaging/checksums/scan.py#L30)), so one member fits in memory.

**Revisit when:** a single member grows to a size a runner cannot hold. No measurement was made in this ticket.

## <a id="d2"></a>📜 D2: A broken archive in the scan

**Chosen:** log at ERROR and re-raise · **Where:** [`scan.py:108-110`](../../../packaging/checksums/scan.py#L108-L110) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Re-raise | A broken archive fails the release instead of passing unscanned | The step fails with a traceback, not a finding line |
| Report it as a finding | One output format | A finding would hide that the content was never read |

**Trade-off:** a loud failure for a release that cannot be scanned. **Revisit when:** the release pipeline of T9.07 wants one report for all problems.

## <a id="d3"></a>📜 D3: The Tampered step

**Chosen:** one bash script, a `status` variable and a `case` on `$RUNNER_OS` · **Where:** [`.github/workflows/package-checksums.yml:112-130`](../../../.github/workflows/package-checksums.yml#L112-L130) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ One bash step | The interface pins one step; works in Git Bash on Windows; an explicit status keeps the message clear | One script holds three branches |
| Three steps by system | Each shorter | Breaks the pinned step count |
| A `pwsh` script for all systems | One language | Not what the interface pins, and the Linux and macOS tools are the point |

**Trade-off:** `set -e` is avoided on purpose, as a failing check is the expected result. **Revisit when:** a fourth system is added.

## <a id="d4"></a>📜 D4: Provenance subject

**Chosen:** `subject-checksums: release/SHA256SUMS` · **Where:** [`package-checksums.yml:69-72`](../../../.github/workflows/package-checksums.yml#L69-L72) · **Source:** K07 and the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Each listed artefact is a subject | Each file carries its own digest in the statement | `SHA256SUMS` is not itself attested |
| Attest `SHA256SUMS` | One subject | Does not sign the artefacts a user downloads |

**Trade-off:** the sums file has no attestation of its own. **Revisit when:** Q4 is decided, or the manual (T9.08) needs another subject.

## <a id="d5"></a>📜 D5: Building tar.gz fixtures

**Chosen:** `gzip.GzipFile` around `tarfile.TarFile`, `Path.write_bytes` and `read_bytes` · **Where:** [`tests/packaging/checksum/conftest.py:17`](../../../tests/packaging/checksum/conftest.py#L17), [`tests/packaging/checksum/scan/conftest.py:13`](../../../tests/packaging/checksum/scan/conftest.py#L13) · **Source:** K01, K02

| Option | For | Against |
| --- | --- | --- |
| ✅ `GzipFile` and `TarFile` | Passes the file-encoding convention with no exemption | A few more lines |
| `tarfile.open(..., "w:gz")` | Shortest | The scanner flags `open` with no encoding |
| An exemption | None needed in code | Refused (TKT-19) |

**Trade-off:** longer fixture code. **Revisit when:** the scanner learns the binary modes of `tarfile.open`.

## <a id="d6"></a>📜 D6: Test fixtures

**Chosen:** a `sums` fixture ([`conftest.py:48`](../../../tests/packaging/checksum/conftest.py#L48)), `ROOT` and `SCRIPT` constants ([`conftest.py:13`](../../../tests/packaging/checksum/conftest.py#L13)), a `plant` fixture and a `values` fixture ([`scan/conftest.py:46-60`](../../../tests/packaging/checksum/scan/conftest.py#L46-L60)) · **Source:** K01, K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared fixtures, tokens built at run time from fragments | No four copies of the loader; no whole token in the source, so push protection and the repository scan stay quiet | A missing `sums.py` fails at fixture time, not collection; more indirection |
| A `_module` helper in each file, a `helpers.py`, or token literals | Direct | Four copies, a file the brief did not list, or tokens in the source |

**Trade-off:** indirection for safety. **Revisit when:** a pattern needs a token that cannot be built from fragments.

## <a id="d7"></a>📜 D7: Hashing, kinds and parametrised scan cases

**Chosen:** `iter(lambda: read(CHUNK_SIZE_B), b"")` ([`sums.py:111`](../../../packaging/checksums/sums.py#L111)), the `KINDS` list ([`sums.py:33`](../../../packaging/checksums/sums.py#L33)), and 30 parametrised cases with the exact finding list ([`test_scan.py:48`](../../../tests/packaging/checksum/scan/test_scan.py#L48)) · **Source:** K04, K02

| Option | For | Against |
| --- | --- | --- |
| ✅ The `iter` loop and `KINDS` | Works on any Python 3, and the kinds are written once | Longer than `hashlib.file_digest`, which needs 3.11 |
| `hashlib.file_digest`, or three hard-coded kind names | Shorter | Version floor, and names written twice |
| One test per file, or only asserting the kind appears | Faster to write | Would not prove the location format or that no other kind fires |

**Trade-off:** 30 cases would be slow if the scan were slow. **Revisit when:** the supported Python is 3.11 or later everywhere.

## <a id="d8"></a>📜 D8: `verify.ps1` line parsing

**Chosen:** `-split '\s+', 2` and `-ieq` · **Where:** [`packaging/checksums/verify.ps1:10-18`](../../../packaging/checksums/verify.ps1#L10-L18) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Split on whitespace | Accepts both text and binary markers of a name | A malformed line is not shaped-checked, and a line with no name raises on `$null` (see follow-ups) |
| A regex on 64 hex digits | Validates the shape | Not chosen; no reason recorded |

**Trade-off:** simplicity over validation. **Revisit when:** the follow-up on a nameless line is done.

## <a id="d9"></a>📜 D9: Test strictness

**Chosen:** exact key sets and step counts, in the style of [`tests/packaging/pypi/test_workflow.py`](../../../tests/packaging/pypi/test_workflow.py) · **Where:** [`tests/packaging/checksum/test_workflow.py:91`](../../../tests/packaging/checksum/test_workflow.py#L91) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact | Any extra key or step fails; matches the pinned interface | The file is re-read for each test, and a harmless addition needs a test change |
| Only the listed values | Looser | Lets an unreviewed step in |

**Trade-off:** rigidity. **Revisit when:** T9.07 must add a step.

## <a id="d10"></a>📜 D10: README wording

**Chosen:** name the secret kinds in `SecretScan.PATTERNS`, and say each artefact is attested · **Where:** [`packaging/README.md:100-105`](../../../packaging/README.md#L100-L105) · **Source:** K07 and review round 2

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact wording | Matches the code, and claims no password check | Longer sentences, past 120 characters (follow-up) |
| Generic wording | Short | Round 1 found it claimed a check that does not exist |

**Trade-off:** longer lines. **Revisit when:** the follow-up on rewrapping is done.

## 🧐 Assumptions behind the choices

None.

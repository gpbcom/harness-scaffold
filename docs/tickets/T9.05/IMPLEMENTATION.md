# 🎫 T9.05: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Each script finds the platform, checks the SHA-256, never asks a question and leaves no partial file ([TICKET.md](TICKET.md), [REQ-T10-05](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md)).
- A run can be repeated and does nothing twice ([REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- An error says its cause and what to do, with exit codes 1 and 2 ([REQ-T09-06](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).
- Windows install needs no elevation ([Platforms](../../specs/05-non-functional/platforms.md#measure)).
- The release address is HTTPS, except the loopback host used by the tests ([PLAN.md](PLAN.md) assumptions).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How `install.ps1` replaces an existing install | Replace only the entries the archive's top folder holds | Refuse any folder holding other entries | Old and new files of hscaffold can mix across versions |
| [📜 D2](#d2) | How a drive root is refused | Regex on `C:` before resolving, then compare with the path root | Compare with the path root only | A second, earlier check |
| [📜 D3](#d3) | How the program is laid out on Linux and macOS | Program in the data folder, an `sh` wrapper as the entry | Unpack the archive straight into the bin folder | Two folders to remove |
| [📜 D4](#d4) | Where the latest version comes from | The archive line of `SHA256SUMS` | A GitHub API call | Depends on archive names carrying the version |
| [📜 D5](#d5) | Plain HTTP | Allowed only for `127.0.0.1` and `localhost` | HTTPS only | A small exception in both scripts |

## <a id="d1"></a>📜 D1: How `install.ps1` replaces an existing install

**Chosen:** move aside and replace only the entries the archive top folder holds · **Where:** [`packaging/install/install.ps1:124-144`](../../../packaging/install/install.ps1#L124-L144) · **Source:** task FIX-K07+K04+K09, reviewer round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Replace only archive entries | Keeps a shared folder such as `$HOME\bin` usable, as `install.sh` does; criteria 2 and 8 ("writes nothing but the binary") hold, with a test at [`test_install.py:110`](../../../tests/e2e/packaging/install/powershell/test_install.py#L110) | The folder may mix old and new files of hscaffold across versions |
| Refuse a folder holding other entries | No mixing | Makes a shared folder unusable, and differs from `install.sh` |

**Trade-off:** a stale file of an older version may stay when a new release drops it, to avoid touching files that are not the program's.

**Revisit when:** a release removes files from its program folder and the leftovers cause a failure.

## <a id="d2"></a>📜 D2: How a drive root is refused

**Chosen:** refuse `C:` by regex before resolving, then `GetFullPath` and compare with `GetPathRoot` · **Where:** [`packaging/install/install.ps1:61-71`](../../../packaging/install/install.ps1#L61-L71) · **Source:** task FIX-K07+K04+K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Regex first, then the root | `GetFullPath('C:')` gives the current folder of drive C, not the root, so the bare form must be caught first; the second check covers `C:\`, `C:/` and a UNC share root | Two checks |
| Compare to the path root only | One check | Misses `C:`, which resolves to a working folder |

**Trade-off:** a little more code in a script limited to 200 lines.

**Revisit when:** a test for the refusal exists (a follow-up) and shows the first check is redundant.

## <a id="d3"></a>📜 D3: Program layout on Linux and macOS

**Chosen:** the program under `${XDG_DATA_HOME:-$HOME/.local/share}/hscaffold`, and `<install dir>/hscaffold` as a small `sh` wrapper · **Where:** [`packaging/install/install.sh:166-181`](../../../packaging/install/install.sh#L166-L181) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Program folder plus wrapper | A frozen archive is a folder (libraries, licences), not one file ([REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)); the bin folder stays clean | Two places to remove |
| Unpack into the bin folder | One place | Fills a folder shared with other tools |

**Trade-off:** an uninstall removes two paths, which the failure message names.

**Revisit when:** the freeze produces a single-file binary.

## <a id="d4"></a>📜 D4: Where the latest version comes from

**Chosen:** the version is read from the matching line of `SHA256SUMS` · **Where:** [`packaging/install/install.sh:133-149`](../../../packaging/install/install.sh#L133-L149) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Read `SHA256SUMS` | No API call or JSON parsing, no token, works against the local release | Relies on archive names carrying the version |
| GitHub API | Names the release directly | Rate limits, JSON parsing, and credentials are forbidden by the ticket |

**Trade-off:** the "already installed" test is a substring match on the version (see the first follow-up), which this choice did not remove.

**Revisit when:** the substring follow-up is fixed or release names change.

## <a id="d5"></a>📜 D5: Plain HTTP only on the loopback host

**Chosen:** HTTPS, plus `http://127.0.0.1` and `http://localhost` · **Where:** [`packaging/install/install.sh:24-44`](../../../packaging/install/install.sh#L24-L44) and [`packaging/install/install.ps1:58`](../../../packaging/install/install.ps1#L58) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Loopback exception | The stand-in release can be served the same way on all three systems, and loopback never leaves the machine | A reader must trust the exception is narrow; any other address exits 2 |
| HTTPS only | No exception | The tests would need a self-signed certificate on each system |

**Trade-off:** a small extra check in each script.

**Revisit when:** the tests can serve HTTPS with a trusted certificate.

## 🧐 Assumptions behind the choices

None accepted by the reviewer. The plan's own assumptions (the setting names, the 200-line limit, the loopback exception) support [D3](#d3), [D4](#d4) and [D5](#d5).

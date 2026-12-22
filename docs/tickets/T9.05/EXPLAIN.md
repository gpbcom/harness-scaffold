# 🎫 T9.05: Install scripts

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `install.sh` installs the frozen `hscaffold` program on Linux and macOS from a GitHub release, with no question asked.
- `install.ps1` does the same on Windows x86_64, and adds the folder to the user Path only when asked with `-AddToPath`.
- Both check the SHA-256 of the archive against `SHA256SUMS` and refuse a mismatch, leave nothing partial, and run again without doing the work twice.
- End-to-end tests run both scripts against a release served locally, and the `package-binaries` workflow runs them on the frozen archive.

## 🏗️ How it works

1. **Settings are read and refused early (shell):** the version, the download address (HTTPS, or loopback HTTP) and the folders are checked, and an invalid one exits 2, in [`packaging/install/install.sh:71-92`](../../../packaging/install/install.sh#L71-L92).
2. **Platform and downloader:** `uname` gives `linux` or `macos` and `x86_64` or `arm64`; curl, else wget, in [`packaging/install/install.sh:96-121`](../../../packaging/install/install.sh#L96-L121).
3. **The archive is found in `SHA256SUMS`:** the file is fetched from `download/v<version>` or `latest/download`, and the matching line gives the archive and its digest, in [`packaging/install/install.sh:123-149`](../../../packaging/install/install.sh#L123-L149).
4. **Run again:** if the entry already reports the version, the script prints "Nothing to do" and exits 0, in [`packaging/install/install.sh:151-154`](../../../packaging/install/install.sh#L151-L154).
5. **Download, check, unpack, swap:** the digest is compared, the archive is unpacked in a staging folder, then moved into place, in [`packaging/install/install.sh:156-175`](../../../packaging/install/install.sh#L156-L175). A small `sh` wrapper is written as the entry, in [`packaging/install/install.sh:177-181`](../../../packaging/install/install.sh#L177-L181).
6. **Report:** the installed version is printed and a Path line when the folder is off the Path, in [`packaging/install/install.sh:183-196`](../../../packaging/install/install.sh#L183-L196). The `EXIT` trap removes the temporary files, in [`packaging/install/install.sh:9-15`](../../../packaging/install/install.sh#L9-L15).
7. **PowerShell settings:** platform, version, address and install folder are checked; a drive root is refused with exit 2 before and after `GetFullPath`, in [`packaging/install/install.ps1:38-71`](../../../packaging/install/install.ps1#L38-L71).
8. **PowerShell archive lookup and check:** the sums file gives the zip and digest, an installed version short-circuits, then `Get-FileHash` is compared, in [`packaging/install/install.ps1:79-111`](../../../packaging/install/install.ps1#L79-L111).
9. **Replace only what the archive holds:** the zip is unpacked in a staging folder, the entries of its top folder are set aside and replaced, and a failure puts back what was moved, in [`packaging/install/install.ps1:113-144`](../../../packaging/install/install.ps1#L113-L144).
10. **Path and cleanup:** the Path line and optional `-AddToPath` are in [`packaging/install/install.ps1:153-166`](../../../packaging/install/install.ps1#L153-L166). Errors map to exit codes 1 or 2 in [`packaging/install/install.ps1:167-177`](../../../packaging/install/install.ps1#L167-L177), and the `finally` block deletes the work and staging folders, in [`packaging/install/install.ps1:178-182`](../../../packaging/install/install.ps1#L178-L182).
11. **Tests serve a stand-in release:** [`StandInRelease`](../../../tests/e2e/packaging/install/stand_in_release.py#L10) serves release paths from a folder and records requests; fixtures are in [`tests/e2e/packaging/install/conftest.py`](../../../tests/e2e/packaging/install/conftest.py).
12. **CI runs them on the real archive:** the step "Install scripts" sets `HSCAFFOLD_FROZEN_ARCHIVE`, in [`.github/workflows/package-binaries.yml:53-56`](../../../.github/workflows/package-binaries.yml#L53-L56).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/package-binaries.yml`](../../../.github/workflows/package-binaries.yml) | Modified | [9](../../../.github/workflows/package-binaries.yml#L9), [103-106](../../../.github/workflows/package-binaries.yml#L103) | +5 | −0 |
| [`packaging/install/README.md`](../../../packaging/install/README.md) | Added | [1-187](../../../packaging/install/README.md#L1) | +187 | −0 |
| [`packaging/install/install.ps1`](../../../packaging/install/install.ps1) | Added | [1-183](../../../packaging/install/install.ps1#L1) | +183 | −0 |
| [`packaging/install/install.sh`](../../../packaging/install/install.sh) | Added | [1-196](../../../packaging/install/install.sh#L1) | +196 | −0 |
| [`tests/e2e/README.md`](../../../tests/e2e/README.md) | Modified | [26](../../../tests/e2e/README.md#L26), [159-180](../../../tests/e2e/README.md#L159), [183-195](../../../tests/e2e/README.md#L183), [347-354](../../../tests/e2e/README.md#L347), [368](../../../tests/e2e/README.md#L368), [390-392](../../../tests/e2e/README.md#L390) | +48 | −0 |
| [`tests/e2e/packaging/install/conftest.py`](../../../tests/e2e/packaging/install/conftest.py) | Added | [1-89](../../../tests/e2e/packaging/install/conftest.py#L1) | +89 | −0 |
| [`tests/e2e/packaging/install/helpers.py`](../../../tests/e2e/packaging/install/helpers.py) | Added | [1-173](../../../tests/e2e/packaging/install/helpers.py#L1) | +173 | −0 |
| [`tests/e2e/packaging/install/powershell/test_install.py`](../../../tests/e2e/packaging/install/powershell/test_install.py) | Added | [1-208](../../../tests/e2e/packaging/install/powershell/test_install.py#L1) | +208 | −0 |
| [`tests/e2e/packaging/install/powershell/test_refusal.py`](../../../tests/e2e/packaging/install/powershell/test_refusal.py) | Added | [1-91](../../../tests/e2e/packaging/install/powershell/test_refusal.py#L1) | +91 | −0 |
| [`tests/e2e/packaging/install/shell/test_install.py`](../../../tests/e2e/packaging/install/shell/test_install.py) | Added | [1-175](../../../tests/e2e/packaging/install/shell/test_install.py#L1) | +175 | −0 |
| [`tests/e2e/packaging/install/shell/test_refusal.py`](../../../tests/e2e/packaging/install/shell/test_refusal.py) | Added | [1-149](../../../tests/e2e/packaging/install/shell/test_refusal.py#L1) | +149 | −0 |
| [`tests/e2e/packaging/install/stand_in_release.py`](../../../tests/e2e/packaging/install/stand_in_release.py) | Added | [1-83](../../../tests/e2e/packaging/install/stand_in_release.py#L1) | +83 | −0 |
| [`tests/e2e/packaging/install/test_lint.py`](../../../tests/e2e/packaging/install/test_lint.py) | Added | [1-92](../../../tests/e2e/packaging/install/test_lint.py#L1) | +92 | −0 |
| [`tests/packaging/freeze/workflow/test_package_binaries.py`](../../../tests/packaging/freeze/workflow/test_package_binaries.py) | Modified | [20](../../../tests/packaging/freeze/workflow/test_package_binaries.py#L20), [107-108](../../../tests/packaging/freeze/workflow/test_package_binaries.py#L107), [144-148](../../../tests/packaging/freeze/workflow/test_package_binaries.py#L144), [165](../../../tests/packaging/freeze/workflow/test_package_binaries.py#L165) | +9 | −3 |
| **14 files** | | | **+1688** | **−3** |
<!-- /changes -->

- [`packaging/install/install.sh`](../../../packaging/install/install.sh), lines [`1-196`](../../../packaging/install/install.sh#L1-L196): the POSIX installer.
- [`packaging/install/install.ps1`](../../../packaging/install/install.ps1), lines [`1-183`](../../../packaging/install/install.ps1#L1-L183): the PowerShell installer. Review round 1 changed the replacement (lines [`113-144`](../../../packaging/install/install.ps1#L113-L144)) to touch only archive entries, and added the drive-root guard (lines [`61-71`](../../../packaging/install/install.ps1#L61-L71)).
- [`packaging/install/README.md`](../../../packaging/install/README.md): the new folder's README.
- [`.github/workflows/package-binaries.yml`](../../../.github/workflows/package-binaries.yml), lines [`9`](../../../.github/workflows/package-binaries.yml#L9) and [`53-56`](../../../.github/workflows/package-binaries.yml#L53-L56): triggers on `tests/e2e/packaging/**`, and the new step.
- [`tests/packaging/freeze/workflow/test_package_binaries.py`](../../../tests/packaging/freeze/workflow/test_package_binaries.py), lines [`137-141`](../../../tests/packaging/freeze/workflow/test_package_binaries.py#L137-L141): nine steps, the new step's contract.
- [`tests/e2e/packaging/install/`](../../../tests/e2e/packaging/install/stand_in_release.py): the stand-in server ([`stand_in_release.py`](../../../tests/e2e/packaging/install/stand_in_release.py)), [`conftest.py`](../../../tests/e2e/packaging/install/conftest.py), [`helpers.py`](../../../tests/e2e/packaging/install/helpers.py), the lint tests ([`test_lint.py`](../../../tests/e2e/packaging/install/test_lint.py)), and install and refusal tests for [`shell`](../../../tests/e2e/packaging/install/shell/test_install.py) ([refusals](../../../tests/e2e/packaging/install/shell/test_refusal.py)) and [`powershell`](../../../tests/e2e/packaging/install/powershell/test_install.py) ([refusals](../../../tests/e2e/packaging/install/powershell/test_refusal.py)). The test that other files in the install folder stay untouched is at [`test_install.py:110`](../../../tests/e2e/packaging/install/powershell/test_install.py#L110).
- [`tests/e2e/README.md`](../../../tests/e2e/README.md), lines [`159-181`](../../../tests/e2e/README.md#L159-L181): the install-scripts section and the criteria table.

## 🧪 How to test it

```bash
uv run pytest tests/e2e/packaging/install -n 2
uv run pytest tests/packaging/freeze/workflow -n 2
python3 .claude/scripts/tickets/ticket_tree.py docs --ticket T9.05
```

The Windows install tests skip on Linux and need `HSCAFFOLD_FROZEN_ARCHIVE`.

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): all checks passed.
- [pytest](tests-evidences/pytest.txt): 29539 passed, 58 skipped (the Windows tests, on Linux).
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt).
- [Onto develop](tests-evidences/onto-develop.txt), [plan view](tests-evidences/plan-view.txt), [ticket refs](tests-evidences/ticket-refs.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`packaging/install/install.sh`](../../../packaging/install/install.sh), [`packaging/install/install.ps1`](../../../packaging/install/install.ps1), [`tests/e2e/packaging/install/shell/test_install.py`](../../../tests/e2e/packaging/install/shell/test_install.py), [`tests/e2e/packaging/install/powershell/test_install.py`](../../../tests/e2e/packaging/install/powershell/test_install.py) | The "already installed" check is a substring match (`grep -qF` in install.sh, `.Contains` in install.ps1). Asking for 1.2.3 while 11.2.3 or 1.2.30 is installed installs nothing. Compare the exact version token, and add a test with a stub reporting a version that holds the target. |
| [`packaging/install/README.md`](../../../packaging/install/README.md) | Point the Testing link to `tests/e2e/README.md#the-install-scripts` (the linked README does not exist). "A failure leaves the earlier install as it was" is false when the `--version` check after the swap fails. "The Path line is printed only once" does not hold for install.ps1 on an "already installed" run. |
| [`tests/e2e/README.md`](../../../tests/e2e/README.md) | The criterion numbers 1 to 10 do not match the acceptance criteria of [TICKET.md](TICKET.md). Renumber the rows or drop the claim. |
| [`packaging/README.md`](../../../packaging/README.md), [`.github/workflows/README.md`](../../../.github/workflows/README.md) | The packaging README still lists the install scripts as not built. The workflows README leaves out the `tests/e2e/packaging/**` trigger and the "Install scripts" step. Update both once their holders release them. |
| [`tests/e2e/packaging/install/shell/test_install.py`](../../../tests/e2e/packaging/install/shell/test_install.py) | `test_a_second_run_does_nothing` does not assert the first run exited 0. Assert it, as the PowerShell twin does. |
| [`packaging/install/install.ps1`](../../../packaging/install/install.ps1), [`tests/e2e/packaging/install/powershell/test_install.py`](../../../tests/e2e/packaging/install/powershell/test_install.py) | The drive-root refusal (lines [63-71](../../../packaging/install/install.ps1#L63-L71)) has no test. Add a parametrised Windows test for `C:` and `C:\` asserting exit 2, the cause and action lines, and that nothing was written. |
| [`packaging/install/install.ps1`](../../../packaging/install/install.ps1) | In the rollback catch (lines [140-144](../../../packaging/install/install.ps1#L140-L144)) a failing step replaces the original error, and the `finally` block then deletes `$staging` holding the previous install. Let each step continue, keep `$staging` and name it when an entry could not be restored. Rename the loop variable `$name` on line [141](../../../packaging/install/install.ps1#L141). |

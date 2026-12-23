# 🎫 T9.04: winget and Scoop

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Writes the three winget manifest files (version, installer, locale) of the Windows release archive, with its URL, its SHA-256 and its version.
- Writes the Scoop bucket manifest `hscaffold.json` from the same archive.
- A Windows workflow builds the archive, serves it locally, validates the winget manifest, installs `hscaffold` with winget and with Scoop, and checks that an archive with one byte changed is refused by both.

## 🏗️ How it works

1. **The workflow builds the archive:** on `windows-latest` it syncs, freezes, adds the licences and zips the program, in [`.github/workflows/package-winget-scoop.yml:35-44`](../../../.github/workflows/package-winget-scoop.yml#L35-L44).
2. **It writes the real manifests:** the `Manifests` step runs both scripts with the archive folder and a local base URL, in [`.github/workflows/package-winget-scoop.yml:45`](../../../.github/workflows/package-winget-scoop.yml#L45).
3. **Winget manifest:** `WingetManifest.main` reads the environment and refuses with status 2 when an input is wrong, in [`packaging/winget/manifest.py:285`](../../../packaging/winget/manifest.py#L285). The version comes from the archive name ([`packaging/winget/manifest.py:184`](../../../packaging/winget/manifest.py#L184)), the URL from the base and the name ([`packaging/winget/manifest.py:205`](../../../packaging/winget/manifest.py#L205)), and the upper-case hash from the bytes ([`packaging/winget/manifest.py:222`](../../../packaging/winget/manifest.py#L222)). The three YAML texts are built by hand and written by [`packaging/winget/manifest.py:259`](../../../packaging/winget/manifest.py#L259). The installer is a zip with a nested portable `hscaffold.exe` ([`packaging/winget/manifest.py:140-147`](../../../packaging/winget/manifest.py#L140-L147)) and `ArchiveBinariesDependOnPath: true` ([`packaging/winget/manifest.py:142`](../../../packaging/winget/manifest.py#L142)), so winget puts the install folder on the path and the frozen program finds its DLLs and `lib/`.
4. **Scoop manifest:** `ScoopManifest` hashes in chunks ([`packaging/scoop/manifest.py:111`](../../../packaging/scoop/manifest.py#L111)), builds the pinned dictionary ([`packaging/scoop/manifest.py:132`](../../../packaging/scoop/manifest.py#L132)) and writes it as JSON ([`packaging/scoop/manifest.py:161`](../../../packaging/scoop/manifest.py#L161)). `main` checks version, URL and hash before it writes, so a refusal leaves no file ([`packaging/scoop/manifest.py:198-205`](../../../packaging/scoop/manifest.py#L198-L205)).
5. **A tampered copy:** the `Tampered` step flips the last byte of a copy of the archive and writes refused manifests that carry the hash of the original archive but the URL of the changed copy, so the hash cannot match, in [`.github/workflows/package-winget-scoop.yml:57-75`](../../../.github/workflows/package-winget-scoop.yml#L57-L75).
6. **Local server:** `http.server` serves `build/` and the step polls it for up to 30 s, in [`.github/workflows/package-winget-scoop.yml:76-89`](../../../.github/workflows/package-winget-scoop.yml#L76-L89).
7. **Winget:** it is repaired when missing and local manifests are enabled ([`.github/workflows/package-winget-scoop.yml:90`](../../../.github/workflows/package-winget-scoop.yml#L90)); `winget validate` runs ([`.github/workflows/package-winget-scoop.yml:99`](../../../.github/workflows/package-winget-scoop.yml#L99)); the refused install must fail ([`.github/workflows/package-winget-scoop.yml:103`](../../../.github/workflows/package-winget-scoop.yml#L103)); the real install must print `hscaffold <version>`, searching the `Packages` folder when no alias exists ([`.github/workflows/package-winget-scoop.yml:108-123`](../../../.github/workflows/package-winget-scoop.yml#L108-L123)).
8. **Scoop:** Scoop is installed ([`.github/workflows/package-winget-scoop.yml:124`](../../../.github/workflows/package-winget-scoop.yml#L124)), the refused install must fail ([`.github/workflows/package-winget-scoop.yml:130`](../../../.github/workflows/package-winget-scoop.yml#L130)) and the real one must print the version ([`.github/workflows/package-winget-scoop.yml:136`](../../../.github/workflows/package-winget-scoop.yml#L136)).
9. **Tests on Linux:** the unit tests pin both generators and the workflow's shape ([`tests/packaging/winget/workflow/test_package_winget_scoop.py:14`](../../../tests/packaging/winget/workflow/test_package_winget_scoop.py#L14)).

```mermaid
flowchart LR
    build[Freeze and archive] --> gen[winget and Scoop manifests]
    build --> tamper[Copy with one byte changed]
    build --> refused[Refused manifests: original hash, URL of the copy]
    tamper --> serve
    gen --> serve[Local http.server]
    refused --> serve
    serve --> validate[winget validate]
    validate --> r1[Refused installs fail]
    r1 --> real[Real installs print the version]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [29-31](../../../.github/workflows/README.md#L29), [58](../../../.github/workflows/README.md#L58), [62-63](../../../.github/workflows/README.md#L62), [99](../../../.github/workflows/README.md#L99), [130-133](../../../.github/workflows/README.md#L130), [325-353](../../../.github/workflows/README.md#L325), [372-376](../../../.github/workflows/README.md#L372), [387-388](../../../.github/workflows/README.md#L387), [403-404](../../../.github/workflows/README.md#L403), [426-428](../../../.github/workflows/README.md#L426) | +52 | −2 |
| [`.github/workflows/package-winget-scoop.yml`](../../../.github/workflows/package-winget-scoop.yml) | Added | [1-146](../../../.github/workflows/package-winget-scoop.yml#L1) | +146 | −0 |
| [`packaging/README.md`](../../../packaging/README.md) | Modified | [21-25](../../../packaging/README.md#L21), [56-57](../../../packaging/README.md#L56), [67-70](../../../packaging/README.md#L67), [195-230](../../../packaging/README.md#L195), [240-241](../../../packaging/README.md#L240), [271-280](../../../packaging/README.md#L271), [300-311](../../../packaging/README.md#L300), [320-321](../../../packaging/README.md#L320), [331-332](../../../packaging/README.md#L331), [344-345](../../../packaging/README.md#L344) | +77 | −11 |
| [`packaging/scoop/manifest.py`](../../../packaging/scoop/manifest.py) | Added | [1-215](../../../packaging/scoop/manifest.py#L1) | +215 | −0 |
| [`packaging/winget/manifest.py`](../../../packaging/winget/manifest.py) | Added | [1-322](../../../packaging/winget/manifest.py#L1) | +322 | −0 |
| [`tests/packaging/scoop/test_manifest.py`](../../../tests/packaging/scoop/test_manifest.py) | Added | [1-208](../../../tests/packaging/scoop/test_manifest.py#L1) | +208 | −0 |
| [`tests/packaging/winget/test_manifest.py`](../../../tests/packaging/winget/test_manifest.py) | Added | [1-262](../../../tests/packaging/winget/test_manifest.py#L1) | +262 | −0 |
| [`tests/packaging/winget/workflow/test_package_winget_scoop.py`](../../../tests/packaging/winget/workflow/test_package_winget_scoop.py) | Added | [1-218](../../../tests/packaging/winget/workflow/test_package_winget_scoop.py#L1) | +218 | −0 |
| **8 files** | | | **+1500** | **−13** |
<!-- /changes -->

- [`packaging/winget/manifest.py`](../../../packaging/winget/manifest.py), whole file: `WingetManifest`, the three YAML files, hash, `main` ([`:285`](../../../packaging/winget/manifest.py#L285)). The YAML is written by hand to keep the script standard library only.
- [`packaging/scoop/manifest.py`](../../../packaging/scoop/manifest.py), whole file: `ScoopManifest` and its `main` ([`:178`](../../../packaging/scoop/manifest.py#L178)), the hash loop at [`:124-128`](../../../packaging/scoop/manifest.py#L124-L128).
- [`.github/workflows/package-winget-scoop.yml`](../../../.github/workflows/package-winget-scoop.yml), whole file: the Windows job, with no `pull_request` trigger (D42).
- [`tests/packaging/winget/test_manifest.py`](../../../tests/packaging/winget/test_manifest.py), [`tests/packaging/scoop/test_manifest.py`](../../../tests/packaging/scoop/test_manifest.py): unit tests of both generators, the installer test pins `ArchiveBinariesDependOnPath`.
- [`tests/packaging/winget/workflow/test_package_winget_scoop.py`](../../../tests/packaging/winget/workflow/test_package_winget_scoop.py): pins triggers, step order, ids and the install commands, parametrized per behaviour.
- [`packaging/README.md`](../../../packaging/README.md), lines [`195-226`](../../../packaging/README.md#L195-L226): the winget and Scoop section, with the reason for the path key; the closing paragraph keeps only what is still proposed ([`:344`](../../../packaging/README.md#L344)).
- [`.github/workflows/README.md`](../../../.github/workflows/README.md): status note ([`:29`](../../../.github/workflows/README.md#L29)), table row ([`:58`](../../../.github/workflows/README.md#L58)), requirement row naming only the checksum ([`:62`](../../../.github/workflows/README.md#L62)), diagram ([`:130`](../../../.github/workflows/README.md#L130)) and section 13 ([`:325`](../../../.github/workflows/README.md#L325)).

## 🧪 How to test it

```bash
uv run pytest tests/packaging/winget tests/packaging/scoop -n 2
uv run ruff check packaging tests/packaging
uv run mypy packaging/winget packaging/scoop
```

The first shows both generators and the workflow's shape. The Windows steps run only in the workflow, started by hand or by a push.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 28281 passed, 31 skipped, on the ticket merged onto `origin/develop`.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): pass.
- [mypy](tests-evidences/mypy.txt): pass.
- [merge onto develop](tests-evidences/onto-develop.txt), [plan view](tests-evidences/plan-view.txt), [ticket references](tests-evidences/ticket-refs.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [planner facts](tests-evidences/planner-facts.md), [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- `ArchiveBinariesDependOnPath: true` on schema 1.6.0 (the key exists since 1.4.0) is the conservative choice for a cx_Freeze program in a zip: it keeps the program beside its DLLs and `lib/`, and the specifications do not settle how winget exposes the program.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`.github/workflows/package-winget-scoop.yml`](../../../.github/workflows/package-winget-scoop.yml), [`tests-evidences/`](tests-evidences/) | The plan gives no `pull_request` trigger (D42), so criteria 2 to 5 are proved only by a Windows run after the merge. Right after it, start the workflow by hand and keep the run link as evidence. Consider a `pull_request` trigger limited to `packaging/winget/**` and `packaging/scoop/**` once T9.03 no longer conflicts |
| [`.github/workflows/package-winget-scoop.yml`](../../../.github/workflows/package-winget-scoop.yml), [`tests/packaging/winget/workflow/test_package_winget_scoop.py`](../../../tests/packaging/winget/workflow/test_package_winget_scoop.py) | The push paths leave out `src/**`, so an engine change that breaks the frozen Windows program is never installed here. Add `src/**` if the Windows minutes are acceptable |
| [`.github/workflows/package-winget-scoop.yml:128`](../../../.github/workflows/package-winget-scoop.yml#L128) | `$LASTEXITCODE` after a `.ps1` may be `$null`, so `exit $LASTEXITCODE` may end the step with 0 before `GITHUB_PATH` is written. Harmless today, since later steps set the path themselves. Check `$?` or test that `scoop` is found. In the winget step the fallback searches only `%LOCALAPPDATA%\Microsoft\WinGet\Packages`: search machine scope too or pass `--scope user` |
| [`packaging/README.md:199-206`](../../../packaging/README.md#L199-L206) | In the diagram, `bucket --> validate` suggests winget validates the Scoop bucket. Draw the bucket going straight to the refused and real installs |
| [`packaging/winget/manifest.py:236`](../../../packaging/winget/manifest.py#L236) | `sha256` uses `iter(lambda: ...)` and a literal 1 MiB, while [`packaging/scoop/manifest.py:124-128`](../../../packaging/scoop/manifest.py#L124-L128) uses a `CHUNK_BYTES` constant and a plain loop. Make both the same |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | The overview still says four workflows. Update the count |
| [`packaging/winget/manifest.py:123`](../../../packaging/winget/manifest.py#L123) | Add a `Notes:` bullet to `_installer_text` saying why `ArchiveBinariesDependOnPath: true` is written (the frozen program needs its DLLs and `lib/` beside it, so winget must use the path, not a symlink). Owner: K04 |
| [`.github/workflows/package-winget-scoop.yml:115-120`](../../../.github/workflows/package-winget-scoop.yml#L115-L120) | With no symlink in `Links`, the search of the `Packages` folder is the path the step really takes. Add a comment, or make it the main path. Owner: K05 |

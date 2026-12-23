# 🎫 T1.02: Manifest of managed files

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Describes the manifest of managed files (`.hscaffold/manifest.json`) as validated Pydantic models: a path, a template, a kind and a hash for each file.
- Reads and writes that manifest in a stable form: sorted keys, sorted entries, LF line endings, no byte order mark, and a file left untouched when its bytes are equal.
- Generates a batch of files together with the manifest, so that a second run of the same input changes no file and not the manifest.
- After a failure halfway, removes the files it created and records only what is really on disk.

## 🏗️ How it works

1. **Hash the content:** `ContentDigest.of` removes a leading byte order mark, turns CRLF into LF and returns `sha256:<hex>`, in [`src/hscaffold/managed/digests/digest.py:30`](../../../src/hscaffold/managed/digests/digest.py#L30).
2. **Validate a managed file:** `ManagedFile` forbids extra keys and checks the path (relative, inside the root) and the override with one shared helper, in [`src/hscaffold/models/managed/managed_files/managed_file.py:64`](../../../src/hscaffold/models/managed/managed_files/managed_file.py#L64) and [`:88`](../../../src/hscaffold/models/managed/managed_files/managed_file.py#L88). Its kind is the enum of [`src/hscaffold/models/managed/enums.py:8`](../../../src/hscaffold/models/managed/enums.py#L8).
3. **Add the hash:** `ManifestEntry` extends `ManagedFile` and requires a `sha256:` hash, in [`src/hscaffold/models/managed/manifest_entries/manifest_entry.py:32`](../../../src/hscaffold/models/managed/manifest_entries/manifest_entry.py#L32).
4. **Validate the manifest:** `Manifest` reads kebab-case keys, accepts only a supported version and refuses duplicate paths, in [`src/hscaffold/models/managed/manifests/manifest.py:57`](../../../src/hscaffold/models/managed/manifests/manifest.py#L57) and [`:150`](../../../src/hscaffold/models/managed/manifests/manifest.py#L150). `entry` and `is_managed` answer whether a path is managed ([`:172`](../../../src/hscaffold/models/managed/manifests/manifest.py#L172), [`:186`](../../../src/hscaffold/models/managed/manifests/manifest.py#L186)).
5. **Read the file:** `ManifestFile.read` returns `None` when there is no manifest, otherwise `parse` reads it and re-raises a model refusal with the file name in front, in [`src/hscaffold/managed/manifests/manifest_file.py:120`](../../../src/hscaffold/managed/manifests/manifest_file.py#L120) and [`:135`](../../../src/hscaffold/managed/manifests/manifest_file.py#L135).
6. **Write the file:** `to_json` sorts the entries by path and the keys at every level ([`manifest_file.py:182`](../../../src/hscaffold/managed/manifests/manifest_file.py#L182)); `save` compares the encoded bytes with the disk and writes only when they differ ([`manifest_file.py:196`](../../../src/hscaffold/managed/manifests/manifest_file.py#L196)).
7. **Generate a batch:** `Generation.generate` reads the current manifest, builds the entries and the merged manifest before any write (so a bad manifest or input raises first), in [`src/hscaffold/managed/generations/generation.py:213`](../../../src/hscaffold/managed/generations/generation.py#L213).
8. **Write the files:** `_write_all` writes in path order, skips a file whose bytes are already right, and tracks the files and folders it creates, in [`generation.py:153`](../../../src/hscaffold/managed/generations/generation.py#L153).
9. **Recover on failure:** on `OSError`, `_recover` removes what this call created, saves a manifest of the entries really on disk, and `generate` raises `SEGenerationFileUnwritable`, in [`generation.py:184`](../../../src/hscaffold/managed/generations/generation.py#L184). On success the manifest is saved.

```mermaid
flowchart LR
    G[Generation.generate] --> R[ManifestFile.read]
    G --> D[ContentDigest.of]
    G --> W[_write_all]
    W -->|OSError| C[_recover]
    W --> S[ManifestFile.save]
    C --> S
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) | Modified | [12-14](../../../src/hscaffold/managed/README.md#L12), [19-23](../../../src/hscaffold/managed/README.md#L19), [39-48](../../../src/hscaffold/managed/README.md#L39), [57](../../../src/hscaffold/managed/README.md#L57), [59-60](../../../src/hscaffold/managed/README.md#L59), [70](../../../src/hscaffold/managed/README.md#L70), [73-85](../../../src/hscaffold/managed/README.md#L73), [110-123](../../../src/hscaffold/managed/README.md#L110), [159-216](../../../src/hscaffold/managed/README.md#L159), [223-227](../../../src/hscaffold/managed/README.md#L223), [240-243](../../../src/hscaffold/managed/README.md#L240), [245-246](../../../src/hscaffold/managed/README.md#L245), [249-254](../../../src/hscaffold/managed/README.md#L249), [268](../../../src/hscaffold/managed/README.md#L268), [277-278](../../../src/hscaffold/managed/README.md#L277), [288-289](../../../src/hscaffold/managed/README.md#L288), [removed after 141](../../../src/hscaffold/managed/README.md#L141) | +129 | −24 |
| [`src/hscaffold/managed/digests/__init__.py`](../../../src/hscaffold/managed/digests/__init__.py) | Added | [1](../../../src/hscaffold/managed/digests/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/managed/digests/digest.py`](../../../src/hscaffold/managed/digests/digest.py) | Added | [1-39](../../../src/hscaffold/managed/digests/digest.py#L1) | +39 | −0 |
| [`src/hscaffold/managed/exceptions/__init__.py`](../../../src/hscaffold/managed/exceptions/__init__.py) | Modified | [3-13](../../../src/hscaffold/managed/exceptions/__init__.py#L3), [27-33](../../../src/hscaffold/managed/exceptions/__init__.py#L27) | +18 | −0 |
| [`src/hscaffold/managed/exceptions/generation_errors.py`](../../../src/hscaffold/managed/exceptions/generation_errors.py) | Added | [1-11](../../../src/hscaffold/managed/exceptions/generation_errors.py#L1) | +11 | −0 |
| [`src/hscaffold/managed/exceptions/manifest_file_errors.py`](../../../src/hscaffold/managed/exceptions/manifest_file_errors.py) | Added | [1-23](../../../src/hscaffold/managed/exceptions/manifest_file_errors.py#L1) | +23 | −0 |
| [`src/hscaffold/managed/generations/__init__.py`](../../../src/hscaffold/managed/generations/__init__.py) | Added | [1](../../../src/hscaffold/managed/generations/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/managed/generations/generation.py`](../../../src/hscaffold/managed/generations/generation.py) | Added | [1-247](../../../src/hscaffold/managed/generations/generation.py#L1) | +247 | −0 |
| [`src/hscaffold/managed/manifests/__init__.py`](../../../src/hscaffold/managed/manifests/__init__.py) | Added | [1](../../../src/hscaffold/managed/manifests/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/managed/manifests/manifest_file.py`](../../../src/hscaffold/managed/manifests/manifest_file.py) | Added | [1-223](../../../src/hscaffold/managed/manifests/manifest_file.py#L1) | +223 | −0 |
| [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md) | Modified | [13-15](../../../src/hscaffold/models/managed/README.md#L13), [19-22](../../../src/hscaffold/models/managed/README.md#L19), [37](../../../src/hscaffold/models/managed/README.md#L37), [42-46](../../../src/hscaffold/models/managed/README.md#L42), [48-49](../../../src/hscaffold/models/managed/README.md#L48), [53-55](../../../src/hscaffold/models/managed/README.md#L53), [65-69](../../../src/hscaffold/models/managed/README.md#L65), [78-103](../../../src/hscaffold/models/managed/README.md#L78), [106-107](../../../src/hscaffold/models/managed/README.md#L106), [114-119](../../../src/hscaffold/models/managed/README.md#L114), [135](../../../src/hscaffold/models/managed/README.md#L135), [151-194](../../../src/hscaffold/models/managed/README.md#L151), [201-202](../../../src/hscaffold/models/managed/README.md#L201), [213](../../../src/hscaffold/models/managed/README.md#L213), [217-228](../../../src/hscaffold/models/managed/README.md#L217), [239-244](../../../src/hscaffold/models/managed/README.md#L239), [removed after 76](../../../src/hscaffold/models/managed/README.md#L76), [removed after 232](../../../src/hscaffold/models/managed/README.md#L232), [removed after 236](../../../src/hscaffold/models/managed/README.md#L236) | +123 | −49 |
| [`src/hscaffold/models/managed/enums.py`](../../../src/hscaffold/models/managed/enums.py) | Added | [1-31](../../../src/hscaffold/models/managed/enums.py#L1) | +31 | −0 |
| [`src/hscaffold/models/managed/managed_files/__init__.py`](../../../src/hscaffold/models/managed/managed_files/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/managed/managed_files/exceptions/__init__.py`](../../../src/hscaffold/models/managed/managed_files/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/managed/managed_files/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/managed/managed_files/exceptions/managed_file_exceptions.py`](../../../src/hscaffold/models/managed/managed_files/exceptions/managed_file_exceptions.py) | Added | [1-27](../../../src/hscaffold/models/managed/managed_files/exceptions/managed_file_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/models/managed/managed_files/managed_file.py`](../../../src/hscaffold/models/managed/managed_files/managed_file.py) | Added | [1-186](../../../src/hscaffold/models/managed/managed_files/managed_file.py#L1) | +186 | −0 |
| [`src/hscaffold/models/managed/manifest_entries/__init__.py`](../../../src/hscaffold/models/managed/manifest_entries/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/managed/manifest_entries/exceptions/__init__.py`](../../../src/hscaffold/models/managed/manifest_entries/exceptions/__init__.py) | Added | [1-11](../../../src/hscaffold/models/managed/manifest_entries/exceptions/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/models/managed/manifest_entries/exceptions/manifest_entry_exceptions.py`](../../../src/hscaffold/models/managed/manifest_entries/exceptions/manifest_entry_exceptions.py) | Added | [1-11](../../../src/hscaffold/models/managed/manifest_entries/exceptions/manifest_entry_exceptions.py#L1) | +11 | −0 |
| [`src/hscaffold/models/managed/manifest_entries/manifest_entry.py`](../../../src/hscaffold/models/managed/manifest_entries/manifest_entry.py) | Added | [1-49](../../../src/hscaffold/models/managed/manifest_entries/manifest_entry.py#L1) | +49 | −0 |
| [`src/hscaffold/models/managed/manifests/__init__.py`](../../../src/hscaffold/models/managed/manifests/__init__.py) | Added | [1](../../../src/hscaffold/models/managed/manifests/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/managed/manifests/exceptions/__init__.py`](../../../src/hscaffold/models/managed/manifests/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/models/managed/manifests/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/models/managed/manifests/exceptions/manifest_exceptions.py`](../../../src/hscaffold/models/managed/manifests/exceptions/manifest_exceptions.py) | Added | [1-32](../../../src/hscaffold/models/managed/manifests/exceptions/manifest_exceptions.py#L1) | +32 | −0 |
| [`src/hscaffold/models/managed/manifests/manifest.py`](../../../src/hscaffold/models/managed/manifests/manifest.py) | Added | [1-195](../../../src/hscaffold/models/managed/manifests/manifest.py#L1) | +195 | −0 |
| [`tests/managed/digests/test_digest.py`](../../../tests/managed/digests/test_digest.py) | Added | [1-34](../../../tests/managed/digests/test_digest.py#L1) | +34 | −0 |
| [`tests/managed/exceptions/test_generation_errors.py`](../../../tests/managed/exceptions/test_generation_errors.py) | Added | [1-37](../../../tests/managed/exceptions/test_generation_errors.py#L1) | +37 | −0 |
| [`tests/managed/exceptions/test_manifest_file_errors.py`](../../../tests/managed/exceptions/test_manifest_file_errors.py) | Added | [1-49](../../../tests/managed/exceptions/test_manifest_file_errors.py#L1) | +49 | −0 |
| [`tests/managed/generations/test_generation.py`](../../../tests/managed/generations/test_generation.py) | Added | [1-219](../../../tests/managed/generations/test_generation.py#L1) | +219 | −0 |
| [`tests/managed/manifests/test_manifest_file.py`](../../../tests/managed/manifests/test_manifest_file.py) | Added | [1-204](../../../tests/managed/manifests/test_manifest_file.py#L1) | +204 | −0 |
| [`tests/models/managed/managed_files/test_managed_file.py`](../../../tests/models/managed/managed_files/test_managed_file.py) | Added | [1-159](../../../tests/models/managed/managed_files/test_managed_file.py#L1) | +159 | −0 |
| [`tests/models/managed/manifest_entries/test_manifest_entry.py`](../../../tests/models/managed/manifest_entries/test_manifest_entry.py) | Added | [1-118](../../../tests/models/managed/manifest_entries/test_manifest_entry.py#L1) | +118 | −0 |
| [`tests/models/managed/manifests/test_manifest.py`](../../../tests/models/managed/manifests/test_manifest.py) | Added | [1-154](../../../tests/models/managed/manifests/test_manifest.py#L1) | +154 | −0 |
| [`tests/models/managed/test_enums.py`](../../../tests/models/managed/test_enums.py) | Added | [1-36](../../../tests/models/managed/test_enums.py#L1) | +36 | −0 |
| **33 files** | | | **+2409** | **−73** |
<!-- /changes -->

- [`src/hscaffold/models/managed/`](../../../src/hscaffold/models/managed/enums.py): the models `ManagedFile`, `ManifestEntry`, `Manifest` with their exceptions and `ManagedFileKind`, lines [`managed_file.py:21-186`](../../../src/hscaffold/models/managed/managed_files/managed_file.py#L21-L186), [`manifest.py:22-195`](../../../src/hscaffold/models/managed/manifests/manifest.py#L22-L195). The models never log.
- [`src/hscaffold/managed/digests/digest.py`](../../../src/hscaffold/managed/digests/digest.py): the engine's one hasher.
- [`src/hscaffold/managed/manifests/manifest_file.py`](../../../src/hscaffold/managed/manifests/manifest_file.py): reading, validating and writing the manifest file.
- [`src/hscaffold/managed/generations/generation.py`](../../../src/hscaffold/managed/generations/generation.py): the batch write with its recovery.
- [`src/hscaffold/managed/exceptions/generation_errors.py`](../../../src/hscaffold/managed/exceptions/generation_errors.py), [`manifest_file_errors.py`](../../../src/hscaffold/managed/exceptions/manifest_file_errors.py) and [`__init__.py`](../../../src/hscaffold/managed/exceptions/__init__.py): the two new error families and their re-export.
- [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) and [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md): how it works, with diagrams; the first says a batch file at an unlisted path is overwritten and given an entry.
- [`tests/managed/`](../../../tests/managed/generations/test_generation.py) and [`tests/models/managed/`](../../../tests/models/managed/test_enums.py): one test class per source file, written first, with real files in `tmp_path` and no mock.

## 🧪 How to test it

```bash
uv run pytest tests/managed tests/models/managed -n 2
uv run mypy src tests
uv run ruff check src tests
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 2038 passed, 10 skipped.
- [mypy](tests-evidences/mypy.txt): no issues in 376 source files.
- [ruff check](tests-evidences/ruff-check.txt): passes.
- [ruff format](tests-evidences/ruff-format.txt), [onto develop](tests-evidences/onto-develop.txt), [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- Generation neither refuses nor reports a batch file at a path the manifest does not list yet: it overwrites the file and gives it a full entry. This is the approved plan assumption, and the README says the same.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) | Step 4 of "Rendering a template" (line 131) links to `#the-placeholder-syntax`, a T1.01 section this ticket deleted. Restore the section or remove the dead anchor (K09). |
| [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md) | Step 4 of "How it works" says `Manifest` and `ManifestEntry` both have kebab-case keys. Only `Manifest` has the alias generator (K09). |
| [`src/hscaffold/managed/generations/generation.py`](../../../src/hscaffold/managed/generations/generation.py) and [`tests/managed/generations/test_generation.py`](../../../tests/managed/generations/test_generation.py) | `_write_all` adds a new file to `created_files` only after `write_bytes` returns, so a half-written new file stays after a failed write. Add the target before writing and add a test (K08). |
| [`src/hscaffold/managed/generations/generation.py`](../../../src/hscaffold/managed/generations/generation.py) | BR-F3-01 says a pre-existing unlisted file at a batch path is a conflict, not overwritten. Record it for T1.10 so the conflict check is added there (K08). |
| [`src/hscaffold/models/managed/manifests/manifest.py`](../../../src/hscaffold/models/managed/manifests/manifest.py) | `validate_unique_paths` is case-sensitive, so `A.md` and `a.md` are both accepted. REQ-T07-05 criterion 4 asks to refuse them: add a case-folded check in the ticket that owns it (K06). |

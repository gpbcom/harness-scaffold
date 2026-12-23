# 🎫 T0.07: Registry of language packs and adapters

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Finds language packs and adapters through Python entry points, first-party and third-party alike, with no list of names in the engine.
- Lists the installed names of a kind, and gives a name asked for and not installed an error that names it and lists the installed ones.
- Refuses a pack or adapter whose interface version, or whose operations, the engine does not support, with the versions it needs and the ones the engine speaks.
- Refuses two packages that declare one name for one kind, and reports a target that cannot be imported.

## 🏗️ How it works

1. **Kinds and groups:** four kinds exist, with kebab-case values (D38) in [`src/hscaffold/models/registry/enums.py:8-18`](../../../src/hscaffold/models/registry/enums.py#L8-L18). The entry-point group is derived from the value, `hscaffold.<value>s`, in [`src/hscaffold/models/registry/enums.py:30`](../../../src/hscaffold/models/registry/enums.py#L30), so no table of groups is written in Python.
2. **Registry created, nothing read:** each kind gets a default `RegistryContract` (defined in [`src/hscaffold/models/registry/contracts/contract.py:18`](../../../src/hscaffold/models/registry/contracts/contract.py#L18)), and the contracts passed in replace them, in [`src/hscaffold/registry/registry.py:37-64`](../../../src/hscaffold/registry/registry.py#L37-L64).
3. **First use reads once:** `_read` scans every kind on the first call and keeps the result, in [`src/hscaffold/registry/registry.py:66-75`](../../../src/hscaffold/registry/registry.py#L66-L75). `reload()` empties it and reads again, in [`src/hscaffold/registry/registry.py:221`](../../../src/hscaffold/registry/registry.py#L221).
4. **Scan without importing:** `EntryPointScanner.scan` walks the installed distributions, keeps the entry points of the kind's group and builds a `RegistryEntry` for each ([`src/hscaffold/registry/entry_point_scanner.py:54-79`](../../../src/hscaffold/registry/entry_point_scanner.py#L54-L79)). The entry model is in [`src/hscaffold/models/registry/entries/entry.py:21`](../../../src/hscaffold/models/registry/entries/entry.py#L21). Nothing is imported at this stage.
5. **Duplicates:** the same name from two different packages raises `SERegistryDuplicateNameError`; the same package found twice is one entry, in [`src/hscaffold/registry/entry_point_scanner.py:80-90`](../../../src/hscaffold/registry/entry_point_scanner.py#L80-L90).
6. **Names and unknown names:** `names` lists a kind's entries, in [`src/hscaffold/registry/registry.py:166`](../../../src/hscaffold/registry/registry.py#L166). A name not found raises `SERegistryUnknownNameError`, which lists the installed names or says none is installed, in [`src/hscaffold/registry/registry.py:77-101`](../../../src/hscaffold/registry/registry.py#L77-L101).
7. **Load on demand:** only `get` and `check` import a target, through `EntryPoint.load`; a failed import becomes `SERegistryImportError` and a non-class `SERegistryContractError`, in [`src/hscaffold/registry/registry.py:103-136`](../../../src/hscaffold/registry/registry.py#L103-L136).
8. **Verify the contract:** `ContractVerifier.verify` reads the class attribute `INTERFACE_VERSION` ([`src/hscaffold/registry/contract_verifier.py:25`](../../../src/hscaffold/registry/contract_verifier.py#L25)), refuses an absent or unsupported version with the versions needed and spoken ([`src/hscaffold/registry/contract_verifier.py:39-71`](../../../src/hscaffold/registry/contract_verifier.py#L39-L71)), then checks the required operations ([`src/hscaffold/registry/contract_verifier.py:73`](../../../src/hscaffold/registry/contract_verifier.py#L73)). Its public method is [`verify`](../../../src/hscaffold/registry/contract_verifier.py#L97).
9. **Public answers:** `_verified` chains find, load and verify ([`src/hscaffold/registry/registry.py:138`](../../../src/hscaffold/registry/registry.py#L138)); `get` returns the class ([`src/hscaffold/registry/registry.py:179`](../../../src/hscaffold/registry/registry.py#L179)), `describe` the entry with its interface version ([`src/hscaffold/registry/registry.py:193`](../../../src/hscaffold/registry/registry.py#L193)) and `check` the version ([`src/hscaffold/registry/registry.py:207`](../../../src/hscaffold/registry/registry.py#L207)).
10. **Errors:** the `SERegistryError` family is built on `SEError`; an unknown name has exit code `USAGE`, in [`src/hscaffold/registry/exceptions/registry_errors.py:11-34`](../../../src/hscaffold/registry/exceptions/registry_errors.py#L11-L34).

```mermaid
flowchart LR
  R[Registry] --> S[EntryPointScanner]
  R --> V[ContractVerifier]
  S --> E[RegistryEntry]
  V --> C[RegistryContract]
  R -. loads on demand .-> P[pack or adapter class]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/models/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +48 | −43 |
| [`src/hscaffold/models/.graphify/graph.svg`](../../../src/hscaffold/models/.graphify/graph.svg) | Modified | 🔄 generated | +4138 | −2418 |
| [`src/hscaffold/models/README.md`](../../../src/hscaffold/models/README.md) | Modified | [3](../../../src/hscaffold/models/README.md#L3), [6-73](../../../src/hscaffold/models/README.md#L6) | +69 | −3 |
| [`src/hscaffold/models/registry/__init__.py`](../../../src/hscaffold/models/registry/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/registry/contracts/__init__.py`](../../../src/hscaffold/models/registry/contracts/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/registry/contracts/contract.py`](../../../src/hscaffold/models/registry/contracts/contract.py) | Added | [1-123](../../../src/hscaffold/models/registry/contracts/contract.py#L1) | +123 | −0 |
| [`src/hscaffold/models/registry/contracts/exceptions/__init__.py`](../../../src/hscaffold/models/registry/contracts/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/registry/contracts/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/registry/contracts/exceptions/registry_contract_exceptions.py`](../../../src/hscaffold/models/registry/contracts/exceptions/registry_contract_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/registry/contracts/exceptions/registry_contract_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/registry/entries/__init__.py`](../../../src/hscaffold/models/registry/entries/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/registry/entries/entry.py`](../../../src/hscaffold/models/registry/entries/entry.py) | Added | [1-186](../../../src/hscaffold/models/registry/entries/entry.py#L1) | +186 | −0 |
| [`src/hscaffold/models/registry/entries/exceptions/__init__.py`](../../../src/hscaffold/models/registry/entries/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/models/registry/entries/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/models/registry/entries/exceptions/registry_entry_exceptions.py`](../../../src/hscaffold/models/registry/entries/exceptions/registry_entry_exceptions.py) | Added | [1-31](../../../src/hscaffold/models/registry/entries/exceptions/registry_entry_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/models/registry/enums.py`](../../../src/hscaffold/models/registry/enums.py) | Added | [1-30](../../../src/hscaffold/models/registry/enums.py#L1) | +30 | −0 |
| [`src/hscaffold/registry/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/registry/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +60 | −0 |
| [`src/hscaffold/registry/.graphify/graph.svg`](../../../src/hscaffold/registry/.graphify/graph.svg) | Added | 🔄 generated | +1963 | −0 |
| [`src/hscaffold/registry/README.md`](../../../src/hscaffold/registry/README.md) | Modified | [3](../../../src/hscaffold/registry/README.md#L3), [5-141](../../../src/hscaffold/registry/README.md#L5) | +138 | −2 |
| [`src/hscaffold/registry/contract_verifier.py`](../../../src/hscaffold/registry/contract_verifier.py) | Added | [1-114](../../../src/hscaffold/registry/contract_verifier.py#L1) | +114 | −0 |
| [`src/hscaffold/registry/entry_point_scanner.py`](../../../src/hscaffold/registry/entry_point_scanner.py) | Added | [1-91](../../../src/hscaffold/registry/entry_point_scanner.py#L1) | +91 | −0 |
| [`src/hscaffold/registry/exceptions/__init__.py`](../../../src/hscaffold/registry/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/registry/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/registry/exceptions/registry_errors.py`](../../../src/hscaffold/registry/exceptions/registry_errors.py) | Added | [1-34](../../../src/hscaffold/registry/exceptions/registry_errors.py#L1) | +34 | −0 |
| [`src/hscaffold/registry/registry.py`](../../../src/hscaffold/registry/registry.py) | Added | [1-229](../../../src/hscaffold/registry/registry.py#L1) | +229 | −0 |
| [`tests/models/registry/contracts/test_contract.py`](../../../tests/models/registry/contracts/test_contract.py) | Added | [1-148](../../../tests/models/registry/contracts/test_contract.py#L1) | +148 | −0 |
| [`tests/models/registry/entries/test_entry.py`](../../../tests/models/registry/entries/test_entry.py) | Added | [1-192](../../../tests/models/registry/entries/test_entry.py#L1) | +192 | −0 |
| [`tests/models/registry/test_enums.py`](../../../tests/models/registry/test_enums.py) | Added | [1-54](../../../tests/models/registry/test_enums.py#L1) | +54 | −0 |
| [`tests/registry/conftest.py`](../../../tests/registry/conftest.py) | Added | [1-31](../../../tests/registry/conftest.py#L1) | +31 | −0 |
| [`tests/registry/exceptions/test_registry_errors.py`](../../../tests/registry/exceptions/test_registry_errors.py) | Added | [1-73](../../../tests/registry/exceptions/test_registry_errors.py#L1) | +73 | −0 |
| [`tests/registry/test_contract_verifier.py`](../../../tests/registry/test_contract_verifier.py) | Added | [1-111](../../../tests/registry/test_contract_verifier.py#L1) | +111 | −0 |
| [`tests/registry/test_entry_point_scanner.py`](../../../tests/registry/test_entry_point_scanner.py) | Added | [1-78](../../../tests/registry/test_entry_point_scanner.py#L1) | +78 | −0 |
| [`tests/registry/test_name_list.py`](../../../tests/registry/test_name_list.py) | Added | [1-45](../../../tests/registry/test_name_list.py#L1) | +45 | −0 |
| [`tests/registry/test_registry.py`](../../../tests/registry/test_registry.py) | Added | [1-168](../../../tests/registry/test_registry.py#L1) | +168 | −0 |
| [`tests/registry/throw_away_package.py`](../../../tests/registry/throw_away_package.py) | Added | [1-45](../../../tests/registry/throw_away_package.py#L1) | +45 | −0 |
| **31 files** | | | **+8271** | **−2466** |
<!-- /changes -->

- [`src/hscaffold/models/registry/`](../../../src/hscaffold/models/registry/enums.py): the enum, `RegistryEntry` and `RegistryContract` with their model exceptions, as Pydantic models that import only `models` and `exceptions` (D37).
- [`src/hscaffold/registry/entry_point_scanner.py`](../../../src/hscaffold/registry/entry_point_scanner.py), [`src/hscaffold/registry/contract_verifier.py`](../../../src/hscaffold/registry/contract_verifier.py), [`src/hscaffold/registry/registry.py`](../../../src/hscaffold/registry/registry.py): the scanner, the verifier and the facade described above.
- [`src/hscaffold/registry/exceptions/`](../../../src/hscaffold/registry/exceptions/registry_errors.py): the four registry errors and their re-export.
- [`tests/registry/`](../../../tests/registry/conftest.py): the tests, including [`tests/registry/throw_away_package.py`](../../../tests/registry/throw_away_package.py), which writes a `dist-info` folder with an entry point onto `sys.path`, and [`tests/registry/test_name_list.py`](../../../tests/registry/test_name_list.py), which checks the source holds no first-party name (NFR-MAINT-02). The model tests are in [`tests/models/registry/`](../../../tests/models/registry/test_enums.py).
- [`src/hscaffold/registry/README.md`](../../../src/hscaffold/registry/README.md), [`src/hscaffold/models/README.md`](../../../src/hscaffold/models/README.md) and the `.graphify` graphs beside them: the folder documentation (TKT-29). The parent [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) step 6 is in T0.06's diff, written through its owner (TKT-19).

## 🧪 How to test it

```bash
uv run pytest tests/registry tests/models/registry -n 2
uv run ruff check src tests
uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 570 passed.
- [mypy](tests-evidences/mypy.txt): no issues in 155 files.
- [ruff check](tests-evidences/ruff-check.txt): clean.
- [ruff format](tests-evidences/ruff-format.txt), [onto develop](tests-evidences/onto-develop.txt), [ticket references](tests-evidences/ticket-refs.txt), [review findings](tests-evidences/review-findings.json).

## 🧐 Assumptions accepted

- The parent README's registry text is in T0.06's uncommitted diff, written by hand at the owner's request, because T0.06 and T0.07 finish back to back into one pull request (PROGRESS.md, 12:33). This meets TKT-19, since the edit was made through the owner and not on top of T0.06's work.
- Entry-point groups and RegistryKind values are now kebab-case (`hscaffold.language-packs`, `language-pack`), as D38 and I-T01-03 line 22 state. The tests and both READMEs were updated to match.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | The prose now has step 6 for the registry, but the Mermaid diagram under "How it works" still has no `registry/` node. No command calls `Registry` yet, so a solid `commands --> registry` arrow would be false. Add the registry as a node with a dashed "later tickets" arrow from `commands`, and a solid arrow to `models/registry/ RegistryEntry, RegistryContract`. The file is in T0.06's uncommitted diff, so the edit goes through T0.06's owner (TKT-19). |
| [`src/hscaffold/README.md`](../../../src/hscaffold/README.md), [`docs/tickets/T0.07/PROGRESS.md`](PROGRESS.md) | Step 6 and the Status note that describe T0.07's registry live in T0.06's diff, not in T0.07's. This holds only because the owner decided (PROGRESS.md event at 12:33) that both tickets finish back to back into one pull request. If T0.06 merges alone, develop's parent README describes a registry that is not there yet. Keep that ordering, or move the registry lines into T0.07's commit when T0.06 is committed first. |

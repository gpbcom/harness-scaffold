# 🎫 T2.01: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T2.01`

## 🆕 What changed

- `LanguagePack` (`src/hscaffold/packs/language_pack.py`) is now the abstract interface of I-T02-01. It has twelve abstract operations, `INTERFACE_VERSION = "1"`, the five command names, and a `RegistryContract` for the kind `language-pack`. The P0 registry checks third-party packs against it.
- New frozen Pydantic models in `models/language_packs/` carry what packs return. Each has its own validators and `SE` exceptions. Every path a pack declares must be relative POSIX: no `..`, no leading `/` or `~`, no drive letter, no backslash. This is how a target cannot leave the pack's folders.
- A toolchain command is a list of arguments plus a working folder, never one shell string. The pack returns it and the engine runs it.
- `tests/contracts/language_packs/` holds the contract suite. It runs on the fake pack and on every pack the registry finds. A pack missing an operation fails and the failure names that operation.
- The `languages` error message in `harness.yaml` no longer names `python` or `typescript`, so the engine's source holds no language name (AC4).

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A fake pack that implements every operation passes the contract suite | `TestLanguagePackContract[FakeLanguagePack]` (8 checks); tests-evidences/pytest.txt | ✅ Pass |
| 2. A pack lacking an operation fails and names it | `test_a_pack_missing_one_operation_fails_naming_it` (parametrised over all 12); `test_a_pack_missing_the_scan_operation_is_refused_naming_it` | ✅ Pass |
| 3. A pack declared through an entry point of `hscaffold.language_packs` is found with no engine change | `test_a_pack_declared_in_the_group_is_listed_and_loaded_without_changing_the_engine` | ✅ Pass |
| 4. No language name in the engine outside packs, tests and docs | `tests/packs/test_language_name.py::test_the_engine_code_holds_no_language_name` | ✅ Pass |
| 5. A pack imports the engine's interfaces and no other pack | existing convention scanner `pack-adapter-imports` (`tests/conventions/scanners/layout/pack_adapter_import.py`; `packs/language_pack.py` is a module, so it counts as an interface); tests-evidences/pytest.txt | ✅ Pass |
| 6. A toolchain command is a command line with a working folder, run by the engine | `test_each_toolchain_holds_the_commands_and_an_undeclared_one_is_refused`; `tests/models/language_packs/toolchain_commands/test_toolchain_command.py` | ✅ Pass |
| 7. Same input gives the same answer; `skeleton` writes only inside the pack's folders | `test_two_calls_on_the_same_input_give_equal_answers`; `test_the_skeleton_stays_inside_the_folders_and_writes_nothing`; `SkeletonFile` target validation | ✅ Pass |

Checks: tests-evidences/ruff-check.txt, ruff-format.txt, mypy.txt, pytest.txt (4079 passed), onto-develop.txt, reused-verdict.txt.

## 🔦 Look at first

- Where the interface lives. It sits in `src/hscaffold/packs/language_pack.py`, a module above the pack folders. The `pack-adapter-imports` scanner treats it as an interface, so T2.02 and T2.03 can import it: `tests/conventions/scanners/layout/pack_adapter_import.py`.
- The path safety a pack cannot get around: `src/hscaffold/models/language_packs/relative_paths/relative_path.py`, used by `skeleton_files/skeleton_file.py`, `toolchain_commands/toolchain_command.py` and `ci_steps/ci_step.py`.
- How the contract suite picks the packs it runs on: `tests/contracts/language_packs/conftest.py` (`pytest_generate_tests` reads the registry) and `language_pack_contract.py`.
- An unknown toolchain exits 2 (`EXIT_CODE = USAGE`) because it comes from the configuration: `src/hscaffold/models/language_packs/exceptions/language_pack_errors.py`.
- No identity, permission or company-data code is touched.

## 🧐 Assumptions accepted

- The Proposed model and error names of I-T02-01 are followed. Accepted, and the three extra models (`PackRecognition`, `PackRule`, `CiStep`) are outputs the operation table needs.
- Criteria cite the requirement and interfaces because the roadmap row names no use case. Accepted (TKT-8).
- The P0 registry is reused and not rebuilt. Accepted: the diff does not touch `src/hscaffold/registry/`.
- The interface version is `1`. Accepted, as the conservative reading of I-T01-03.
- Every operation of I-T02-01 is built, not only the roadmap's five. Accepted. There are twelve, not eleven, because the page lists twelve.
- Running on Windows, macOS and Linux is left to CI. Accepted: paths are POSIX and relative.

## 🔜 Follow-ups

- `src/hscaffold/packs/README.md` is still a stub and does not describe the interface. `src/hscaffold/models/README.md` does not list `language_packs/` (TKT-29).
- `PackSetting` and `SkeletonFile` put a banner above their validators, unlike the other models. `PackRule` and `CodeItem` list `model_config` under Attributes and order it differently from the rest.
- `SELanguagePackSettingsUnreadableError` could carry typed `file` and `line` attributes.
- `CONTRACT` repeats `"1"` instead of using `INTERFACE_VERSION`. `EXPECTED_OPERATIONS` in `tests/packs/test_language_pack.py` sits at module level.
- `tests/packs/test_language_name.py` mirrors no source file. A convention scanner or a clearer name would fit better.

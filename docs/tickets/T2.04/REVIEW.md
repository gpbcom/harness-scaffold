# 🎫 T2.04: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T2.04`

## 🆕 What changed

- New model `PackOwnership`: the folders one language pack owns. They must be relative, use forward slashes, and be distinct once case-folded. The default `.` owns the whole root. The model has `owns(path)` and `overlaps(other)`.
- New check `PackClaim`, run before the existing `Generation` writes anything. It refuses, in this order:
  - a pack listed twice, or two packs with overlapping folders (exit 2);
  - two paths that are equal once case-folded (exit 2);
  - a pack's file outside its own folders (exit 1).
- After the check, the batch is sorted by path and passed to `Generation`, which is unchanged. One `manifest.json` lists each file once, with the owning pack in `tool`.
- Approved plan change K12: the TypeScript skeleton now adds `pnpm-workspace.yaml`, which approves the builds of `esbuild` and `@parcel/watcher`, for the `default` and `jest` toolchains, so the generated project installs with recent pnpm.
- Nothing calls `PackClaim` yet. Reading the languages from `harness.yaml` and choosing the folders is left to T2.05, S07 and T2.13, as PLAN.md says.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Python and TypeScript packs: both skeletons generated, each in its own folders, each passes its own commands | `TestMixedProject::test_both_skeletons_are_generated_each_in_its_own_folder`, `test_each_pack_passes_its_five_commands_in_its_own_folder` (skips if a program is missing), tests-evidences/pytest.txt | ✅ Pass |
| 2. Two packs claim one file: stops before writing, names both packs and the file, exits 2 | `TestPackClash::test_a_pack_claiming_a_file_of_another_is_refused_with_both_names`, `test_a_refused_clash_writes_no_file_and_no_manifest`, `TestPackClaim::test_generate_writes_nothing_when_the_check_fails` | ✅ Pass |
| 3. The manifest lists every file once with its pack | `TestPackClash::test_the_manifest_lists_every_generated_path_exactly_once`, `test_each_entry_names_the_pack_that_owns_it` | ✅ Pass |
| 4. One pack: behaviour unchanged | `TestPackClaim::test_a_single_default_owner_behaves_as_the_generation_alone`, `TestPackClash::test_a_project_with_one_pack_gives_the_same_bytes_as_a_plain_generation` | ✅ Pass (but see the first point below) |
| 5. A pack module imports no other pack | `TestPackImports::test_no_pack_of_the_repository_imports_another_pack`, `test_a_pack_importing_another_pack_is_reported_once` | ✅ Pass |

## 🔦 Look at first

- **The order of the checks and their exit codes.** Because the clash check runs before the folder check, a pack writing another pack's file is reported as a clash (exit 2). This is in `src/hscaffold/managed/pack_claims/pack_claim.py` and `src/hscaffold/managed/exceptions/generation_errors.py`.
- **Folder rules and case-folding.** These cover the platforms budget, NFR-PLAT-01 and NFR-PLAT-03. They are in `src/hscaffold/models/managed/pack_ownerships/pack_ownership.py`.
- **A file whose `tool` has no owner skips the folder check.** This lets AI-tool files such as `CLAUDE.md` sit at the root, but it also lets through a pack whose owner entry was forgotten. See `PackClaim._check_folders`.
- **The TypeScript skeleton now writes `pnpm-workspace.yaml` for single-pack projects too.** The person approved this plan change, but strictly read it touches criterion 4. See `src/hscaffold/packs/typescript/skeletons/skeleton.py` and `templates/common/pnpm-workspace.yaml.tpl`.
- **No identity, permission or company-data path is touched.** The code logs only paths and counts, never file contents.

## 🧐 Assumptions accepted

- **Q7 open, folders only Proposed:** accepted. The folders are an input of `PackOwnership` with a neutral default, and no language name enters the engine.
- **K12, both pnpm keys:** accepted as the safer option. pnpm 10 was not run (follow-up).
- **K12, npm toolchain bug is out of scope:** accepted. Criterion 1 uses the `default` toolchains.
- **K11, single-pack unchanged:** accepted for `PackClaim`. Byte-for-byte tests cover it.
- **K11, graph files:** accepted. CLAUDE.md says graphify is dormant here.
- **K12, ruff and no rerun:** accepted. checks.py evidence shows ruff, format, mypy and pytest passing onto origin/develop.

## 🔜 Follow-ups

- Record in IMPLEMENTATION.md that the TypeScript skeleton gaining `pnpm-workspace.yaml` is a deliberate, person-approved change to T2.03's pack.
- The clash message calls packs "tools" and repeats the path when both paths are the same.
- Consider refusing a language-pack file whose pack has no `PackOwnership` once the wiring ticket passes the languages.
- Check `allowBuilds` and `onlyBuiltDependencies` against pnpm 10 and 11, or word the README claim as an assumption.
- Make pytest.txt show the skipped tests (`-rs`), so it proves the criterion 1 command run happened.
- Redraw or attribute the `managed/` and `models/managed/` graphs, and put `pack_claims/` in alphabetical order in the README tree.
- The ticket that wires `hscaffold init` must send every generation through `PackClaim.generate` and test exit 2 at the command level.

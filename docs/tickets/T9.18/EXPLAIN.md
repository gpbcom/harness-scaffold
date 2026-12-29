# 🎫 T9.18: A throwaway worktree for read-only calls

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A read-only one-off agent call can now run in a throwaway area: a detached worktree beside the main checkout with the uncommitted work copied in, or an empty folder for a kind with no tools.
- After the run, any file added, changed or removed refuses the answer, names the first path and the number of paths, and copies nothing back to the project.
- Outside Git the agent works in the project itself, every file is digested before and after, and a warning says that the run is not isolated.
- The area is removed when the caller disposes of it, and what a killed command left is removed by the next preparation.
- No command or agent call uses it yet: the one-off call that will is T9.19.

## 🏗️ How it works

1. **Choose the area:** the caller asks [`src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py:41`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py#L41) for a kind with no tools, or [`src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py:53`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py#L53) for a read-only kind. The latter runs `git rev-parse --show-toplevel`: success gives a worktree, a non-zero exit or a Git that cannot run gives the in-place area. Nothing is made yet.
2. **One shared shape:** every area is a [`src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py:17`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py#L17) with `prepare`, `verify` and `dispose`. The folder named for the agent is resolved and must stay inside the project, in [`src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py:44`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py#L44).
3. **Sweep the leftovers:** the worktree and empty-folder areas first call [`src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py:268`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py#L268), which removes each area whose lock is free or missing, the lock files without a folder, and prunes Git.
4. **Lock, then make:** a new name (process identifier and random hexadecimal digits) is locked before its folder exists, in [`src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py:227`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py#L227).
5. **Make the area:**
   - the worktree is made by the existing `WorktreeFolder`, and the agent's folder is mapped into it, in [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py:62`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py#L62);
   - the empty folder is created beside the checkout, or beside the project outside Git, in [`src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py:113`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py#L113);
   - the in-place area warns, then digests the whole project, in [`src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py:72`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py#L72).
6. **Describe it:** `prepare` returns a frozen [`src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py:23`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py#L23) with the kind, the root, the working folder and, for a worktree only, the base tree.
7. **Verify after the run:**
   - the worktree stages everything, compares it with the base tree and lists ignored files too, in [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py:122`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py#L122);
   - the empty folder lists everything below it, in [`src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py:70`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py#L70);
   - the in-place area compares two sets of digests, in [`src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py:89`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py#L89).
8. **Refuse:** any difference raises `SEAgentWriteRefused` with every path, in [`src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py:70`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py#L70).
9. **Dispose:** the worktree is removed and its lock freed, without ever replacing the call's own result with a removal error, in [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py:199`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py#L199). The empty folder does the same in [`src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py:158`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py#L158), and the in-place area only forgets its digests.

```mermaid
flowchart TD
    choice[ScratchChoice] -->|no tools| empty[EmptyFolder]
    choice -->|read-only in Git| tree[ThrowawayWorktree]
    choice -->|read-only outside Git| place[UnisolatedFolder]
    empty --> home[ScratchHome: sweep and lock]
    tree --> home
    empty --> verify[verify]
    tree --> verify
    place --> verify
    verify -->|changed| refused[SEAgentWriteRefused]
    verify -->|unchanged| dispose[dispose]
    refused --> dispose
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md) | Modified | [422-475](../../../src/hscaffold/engine/orchestrator/README.md#L422), [637](../../../src/hscaffold/engine/orchestrator/README.md#L637), [719-727](../../../src/hscaffold/engine/orchestrator/README.md#L719) | +64 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/__init__.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/__init__.py) | Renamed from `src/hscaffold/module/adoption/inference/digest/__init__.py` | ➖ | +0 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/choice/__init__.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/choice/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py) | Added | [1-72](../../../src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py#L1) | +72 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/digest/__init__.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/digest/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py) | Renamed from `src/hscaffold/module/adoption/inference/digest/digest.py` | [removed at the top](../../../src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py#L1) | +0 | −2 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/empty/__init__.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py) | Added | [1-174](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py#L1) | +174 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/exception/scratch_errors.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/exception/scratch_errors.py) | Added | [1-60](../../../src/hscaffold/engine/orchestrator/worktree/scratch/exception/scratch_errors.py#L1) | +60 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/home/__init__.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/home/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py) | Added | [1-297](../../../src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py#L1) | +297 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py) | Added | [1-118](../../../src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py#L1) | +118 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/__init__.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py) | Added | [1-215](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py#L1) | +215 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/__init__.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py) | Added | [1-115](../../../src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py#L1) | +115 | −0 |
| [`src/hscaffold/model/engine/orchestrator/worktree/scratch/__init__.py`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py) | Added | [1-19](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/__init__.py`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/scratch_area_exceptions.py`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/scratch_area_exceptions.py) | Added | [1-31](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/scratch_area_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py) | Added | [1-158](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py#L1) | +158 | −0 |
| [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) | Modified | [656-657](../../../src/hscaffold/module/adoption/README.md#L656), [removed after 815](../../../src/hscaffold/module/adoption/README.md#L815) | +2 | −3 |
| [`src/hscaffold/module/adoption/inference/inference/inference.py`](../../../src/hscaffold/module/adoption/inference/inference/inference.py) | Modified | [17](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L17), [removed after 27](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L27) | +1 | −1 |
| [`tests/core/exception/test_catalog.py`](../../../tests/core/exception/test_catalog.py) | Modified | [55-56](../../../tests/core/exception/test_catalog.py#L55) | +2 | −0 |
| [`tests/engine/orchestrator/worktree/scratch/choice/test_choice.py`](../../../tests/engine/orchestrator/worktree/scratch/choice/test_choice.py) | Added | [1-86](../../../tests/engine/orchestrator/worktree/scratch/choice/test_choice.py#L1) | +86 | −0 |
| [`tests/engine/orchestrator/worktree/scratch/digest/test_digest.py`](../../../tests/engine/orchestrator/worktree/scratch/digest/test_digest.py) | Renamed from `tests/module/adoption/inference/digest/test_digest.py` | [14](../../../tests/engine/orchestrator/worktree/scratch/digest/test_digest.py#L14), [21](../../../tests/engine/orchestrator/worktree/scratch/digest/test_digest.py#L21), [130-141](../../../tests/engine/orchestrator/worktree/scratch/digest/test_digest.py#L130), [removed after 15](../../../tests/engine/orchestrator/worktree/scratch/digest/test_digest.py#L15) | +14 | −2 |
| [`tests/engine/orchestrator/worktree/scratch/empty/test_empty.py`](../../../tests/engine/orchestrator/worktree/scratch/empty/test_empty.py) | Added | [1-187](../../../tests/engine/orchestrator/worktree/scratch/empty/test_empty.py#L1) | +187 | −0 |
| [`tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py`](../../../tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py) | Added | [1-76](../../../tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py#L1) | +76 | −0 |
| [`tests/engine/orchestrator/worktree/scratch/home/test_home.py`](../../../tests/engine/orchestrator/worktree/scratch/home/test_home.py) | Added | [1-185](../../../tests/engine/orchestrator/worktree/scratch/home/test_home.py#L1) | +185 | −0 |
| [`tests/engine/orchestrator/worktree/scratch/tree/test_tree.py`](../../../tests/engine/orchestrator/worktree/scratch/tree/test_tree.py) | Added | [1-240](../../../tests/engine/orchestrator/worktree/scratch/tree/test_tree.py#L1) | +240 | −0 |
| [`tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py`](../../../tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py) | Added | [1-149](../../../tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py#L1) | +149 | −0 |
| [`tests/model/engine/orchestrator/worktree/scratch/test_enums.py`](../../../tests/model/engine/orchestrator/worktree/scratch/test_enums.py) | Added | [1-29](../../../tests/model/engine/orchestrator/worktree/scratch/test_enums.py#L1) | +29 | −0 |
| [`tests/model/engine/orchestrator/worktree/scratch/test_scratch.py`](../../../tests/model/engine/orchestrator/worktree/scratch/test_scratch.py) | Added | [1-221](../../../tests/model/engine/orchestrator/worktree/scratch/test_scratch.py#L1) | +221 | −0 |
| **34 files** | | | **+2551** | **−8** |
<!-- /changes -->

- [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md), lines [`422-474`](../../../src/hscaffold/engine/orchestrator/README.md#L422-L474): a new section on the throwaway areas. The error table and the code tree also gain their entries, at [`637`](../../../src/hscaffold/engine/orchestrator/README.md#L637) and [`719-727`](../../../src/hscaffold/engine/orchestrator/README.md#L719-L727).
- [`src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py), lines [`17-118`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py#L17-L118): the abstract base, with the containment check and the refusal written once.
- [`src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py), lines [`17-72`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py#L17-L72): picks the area.
- [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py), lines [`146-172`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py#L146-L172): the worktree area, which cleans up on every failed preparation, a cancellation included.
- [`src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py), lines [`113-156`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py#L113-L156): the empty area and its check.
- [`src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py), lines [`72-115`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py#L72-L115): the digest check outside Git.
- [`src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py), lines [`227-297`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py#L227-L297): the folder of the areas, their locks and the sweep.
- [`src/hscaffold/engine/orchestrator/worktree/scratch/exception/scratch_errors.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/exception/scratch_errors.py), lines [`11-60`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/exception/scratch_errors.py#L11-L60): the error family, exported by [`src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py).
- [`src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py), lines [`72-109`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py#L72-L109): `FolderDigest`, moved from the adoption module.
- [`src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py), lines [`23-158`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py#L23-L158), [`src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py), lines [`8-19`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py#L8-L19), and [`src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/scratch_area_exceptions.py`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/scratch_area_exceptions.py), lines [`6-31`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/scratch_area_exceptions.py#L6-L31): the area model, its three kinds and its exceptions.
- [`src/hscaffold/module/adoption/inference/inference/inference.py`](../../../src/hscaffold/module/adoption/inference/inference/inference.py), line [`17`](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L17): only the import of `FolderDigest` changes. [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md), lines [`656-657`](../../../src/hscaffold/module/adoption/README.md#L656-L657): the link follows the move.
- [`tests/core/exception/test_catalog.py`](../../../tests/core/exception/test_catalog.py), lines [`55-56`](../../../tests/core/exception/test_catalog.py#L55-L56): one builder branch for an exception whose first parameter is `paths`.
- The `scratch` tests of [`tests/engine/orchestrator/worktree/scratch/tree/test_tree.py`](../../../tests/engine/orchestrator/worktree/scratch/tree/test_tree.py), [`tests/engine/orchestrator/worktree/scratch/empty/test_empty.py`](../../../tests/engine/orchestrator/worktree/scratch/empty/test_empty.py), [`tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py`](../../../tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py), [`tests/engine/orchestrator/worktree/scratch/home/test_home.py`](../../../tests/engine/orchestrator/worktree/scratch/home/test_home.py), [`tests/engine/orchestrator/worktree/scratch/choice/test_choice.py`](../../../tests/engine/orchestrator/worktree/scratch/choice/test_choice.py) and [`tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py`](../../../tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py) use real repositories and folders. [`tests/engine/orchestrator/worktree/scratch/digest/test_digest.py`](../../../tests/engine/orchestrator/worktree/scratch/digest/test_digest.py) is the moved digest test, with a case for spaces and non-ASCII letters at [`131`](../../../tests/engine/orchestrator/worktree/scratch/digest/test_digest.py#L131).
- [`tests/model/engine/orchestrator/worktree/scratch/test_scratch.py`](../../../tests/model/engine/orchestrator/worktree/scratch/test_scratch.py) and [`tests/model/engine/orchestrator/worktree/scratch/test_enums.py`](../../../tests/model/engine/orchestrator/worktree/scratch/test_enums.py): the model and enum tests.

## 🧪 How to test it

```bash
uv run pytest tests/engine/orchestrator/worktree/scratch -n 2
uv run pytest tests/model/engine/orchestrator/worktree/scratch -n 2
uv run pytest tests/core/exception -n 2
uv run pytest tests/convention -n 2
```

They show, in order: the areas, their locks, sweep and digests against real Git repositories; the area model and its enum; the exception contract, including the new errors; and the repository conventions.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 44552 passed, 59 skipped, 73 xfailed, on Linux (Windows and macOS are left to the CI matrix).
- [mypy](tests-evidences/mypy.txt): no issues found.
- [ruff check](tests-evidences/ruff-check.txt): passed.
- [ruff format](tests-evidences/ruff-format.txt): 32 files already formatted.
- [onto develop](tests-evidences/onto-develop.txt): checked on a commit that holds `origin/develop`.
- [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [ticket refs](tests-evidences/ticket-refs.txt): passed.
- [plan view](tests-evidences/plan-view.txt): passed.
- [verdict](tests-evidences/verdict.json): every check passed.

## 🧐 Assumptions accepted

The ticket's assumptions:

- The proposed REQ-T06-23 items are taken as written.
- Each area is tested on its own with a stand-in agent, ahead of T9.19.
- `FolderDigest` moved while `FileDigest` stayed where it is.
- A leftover is recognised by its lock, which the operating system drops when the holder dies.

The workers' assumptions:

- K01: a missing required key is not asserted, except the worktree area with no `base-tree` key. The interface does not pin it.
- K01: a blank root or workdir is empty once stripped and raises the field's exception.
- K03: criterion 9 is covered by spaces and accented letters in the root, a sub-folder and the file name.
- K04: outside Git, sweep counts the orphan `scratch-` folder it removes.
- K04: a lock file with no entry is deleted but not counted.
- K05: the plan file in the `qa` folder of the sample is left modified rather than deleted.
- K05: the count in the cause is checked only as a standalone number.
- K05: "nothing left" means no `scratch-*` entry and only the main checkout in `git worktree list`.
- K06: a refusal lists every file and folder below the empty folder.
- K06: removal of the `.<name>-hscaffold` parent is left to the tests of `ScratchHome`.
- K07: a folder outside the project is refused at `prepare()`, not by the constructor.
- K08: `ScratchSpace.folder` keeps the caller's value unchanged, and `area` is None before `prepare()`.
- K08: the pytest temporary folder is not inside a Git checkout.
- K09: the message wording follows the `Worktree` model.
- K10: a folder is resolved before the containment check, so a link out of the project is refused and the project itself gives `Path('.')`.
- K10: `_refuse` is only called with at least one path.
- K11 and K17: the digest links of the adoption README are updated by the documentation task.
- K12: the 4 collection errors seen during the task came from tests waiting for later tasks; the full run passes.
- K12: sweep also deletes a leftover `scratch-<task>.patch`.
- K12: a leftover whose folder cannot be removed is not counted, and its lock is left for the next sweep.
- K12: sweep does not remove the folder of the areas, only `free` does.
- K12: a symbolic link named `scratch-*` is left alone.
- K12: rare races remain between a concurrent sweep and `free`; they fail closed with `SEScratchUnavailableError`.
- K13 and K15: `dispose()` resets `area` (and, in `ThrowawayWorktree`, the worktree, task, lock and home), so `verify()` after it fails closed.
- K15: a folder outside the project is refused before the warning and the digest.
- K13: a Git failure during `verify` raises `SEScratchUnavailableError` with its cause, and copies nothing back.
- K13: `dispose` logs and never raises, and frees the lock so the next sweep removes a leftover.
- K13: every ignored file found in the worktree counts as a write.
- K13: an empty folder the agent creates is not reported, as Git cannot see it and it goes with the worktree.
- K14: the root is the output of `show-toplevel`, so the areas of a linked worktree sit beside that worktree (follow-up below).
- K14: if Git cannot run, the project folder is the root and a `WARNING` is logged.
- K14: `verify` raises `SEScratchUnavailableError` when the folder is gone or unreadable.
- K14: a second `prepare()` without `dispose()` is not handled, as it is not specified.
- K16: any non-zero exit of `rev-parse` gives an `UnisolatedFolder`.
- K16: every `SEGitError` from `probe` gives an `UnisolatedFolder` with a `WARNING`.
- K17: the warning wording in the README matches the code (follow-up to also name the `prepare()` warning).
- K17: the README says `FolderDigest` is still used by inference until T9.21, the `digest/` tree line is removed, and no graph is redrawn.
- FIX: the builder branch for `paths` exempts nothing, weakens no check, and keeps the pinned signature of `SEAgentWriteRefused`.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md) | In "The throwaway areas", the `UnisolatedFolder` bullet and the `for_read_only` row say a `WARNING` is logged when Git cannot run. That is the warning of `ScratchChoice`. Also say that `UnisolatedFolder.prepare()` always warns that the run is not isolated, which is what criterion 6 asks. Nothing written there is false. |
| [`tests/engine/orchestrator/worktree/scratch/choice/test_choice.py`](../../../tests/engine/orchestrator/worktree/scratch/choice/test_choice.py) | Add the missing-Git case of `ScratchChoice.for_read_only`: set `choice.git` to a `GitProcess` whose executable does not exist, then assert an `UnisolatedFolder` and a `WARNING`. |
| [`tests/engine/orchestrator/worktree/scratch/tree/test_tree.py`](../../../tests/engine/orchestrator/worktree/scratch/tree/test_tree.py), [`tests/engine/orchestrator/worktree/scratch/empty/test_empty.py`](../../../tests/engine/orchestrator/worktree/scratch/empty/test_empty.py) | Add a test that cancels `prepare()` partway and asserts that no scratch worktree, folder or lock is left. The code handles it but no test covers it. The cancelled call itself belongs to T9.19. |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py), [`src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py) | In a linked worktree, the areas go beside that worktree, not beside the main checkout. Consider `git rev-parse --git-common-dir`, or record the choice as a decision (assumption K14). |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py) | `prepare()` catches only `OSError`. A `SEScratchUnavailableError` from `home.hold()` skips `dispose()`, so an empty `.<name>-hscaffold` folder can stay behind. Use a `finally`, as `ThrowawayWorktree.prepare` does. |
| [`src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py), [`src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py) | The engine imports `FileDigest` and `SEFileDigestInvalidPath` from the model of the adoption module. This is allowed, but ties the engine to a module's model. Move `FileDigest` beside the engine's scratch models when T9.21 removes the adoption use. |

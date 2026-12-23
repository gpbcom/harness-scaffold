# 🎫 T2.04: Several packs in one repository

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A project can list several language packs, each owning its own folders.
- A check runs before anything is written. It refuses a pack listed twice, overlapping folders, two paths that clash once case-folded, and a pack's file outside its folders.
- One manifest lists every file once, with the pack that owns it.
- The TypeScript pack now also writes `pnpm-workspace.yaml`, so a generated project installs with recent pnpm (plan change K12).
- Nothing calls the check yet: reading the languages from `harness.yaml` is left to later tickets.

## 🏗️ How it works

1. **Folders of a pack:** `PackOwnership` holds a pack name and its folders, relative, with forward slashes, distinct once case-folded, default `.` (the whole root), in [`src/hscaffold/models/managed/pack_ownerships/pack_ownership.py:17`](../../../src/hscaffold/models/managed/pack_ownerships/pack_ownership.py#L17). The folders are cleaned by [`pack_ownership.py:44`](../../../src/hscaffold/models/managed/pack_ownerships/pack_ownership.py#L44) and checked by the validator at [`pack_ownership.py:111`](../../../src/hscaffold/models/managed/pack_ownerships/pack_ownership.py#L111).
2. **Questions on a pack:** `owns(path)` says whether a path is inside a folder ([`pack_ownership.py:144`](../../../src/hscaffold/models/managed/pack_ownerships/pack_ownership.py#L144)); `overlaps(other)` returns the first overlapping folder ([`pack_ownership.py:161`](../../../src/hscaffold/models/managed/pack_ownerships/pack_ownership.py#L161)).
3. **The check starts:** `PackClaim.check` runs the three refusals in order, then sorts the pairs by path, in [`src/hscaffold/managed/pack_claims/pack_claim.py:120`](../../../src/hscaffold/managed/pack_claims/pack_claim.py#L120).
4. **Owners:** a pack listed twice or two packs with overlapping folders raise `SEGenerationPackFolderClash`, in [`pack_claim.py:42`](../../../src/hscaffold/managed/pack_claims/pack_claim.py#L42).
5. **Clashes:** two paths equal once case-folded raise `SEGenerationPackClash`, naming both tools and both paths, in [`pack_claim.py:69`](../../../src/hscaffold/managed/pack_claims/pack_claim.py#L69). Because it runs before the folder check, a pack writing another pack's file is reported as a clash.
6. **Folders:** a file outside the folders of its pack raises `SEGenerationPackOutsideFolders`; a file whose `tool` has no owner is skipped, in [`pack_claim.py:93`](../../../src/hscaffold/managed/pack_claims/pack_claim.py#L93).
7. **Exit codes:** the folder and file clashes carry `ExitCode.USAGE` (2), the outside-folders refusal does not (exit 1), in [`src/hscaffold/managed/exceptions/generation_errors.py:19-40`](../../../src/hscaffold/managed/exceptions/generation_errors.py#L19-L40).
8. **Generation:** `PackClaim.generate` checks, then passes the sorted batch to the unchanged `Generation`, which writes the files and the one manifest, in [`pack_claim.py:144`](../../../src/hscaffold/managed/pack_claims/pack_claim.py#L144).
9. **K12, pnpm:** the TypeScript skeleton appends `pnpm-workspace.yaml` for the `default` and `jest` toolchains ([`skeleton.py:48-49`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py#L48-L49), [`skeleton.py:133`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py#L133)). The template approves the builds of `esbuild` and `@parcel/watcher` under two keys ([`pnpm-workspace.yaml.tpl:1-6`](../../../src/hscaffold/packs/typescript/templates/common/pnpm-workspace.yaml.tpl#L1-L6)).

```mermaid
flowchart TD
    A[owners and files] --> B{_check_owners}
    B -- fails --> X1[SEGenerationPackFolderClash, exit 2]
    B --> C{_check_clashes}
    C -- fails --> X2[SEGenerationPackClash, exit 2]
    C --> D{_check_folders}
    D -- fails --> X3[SEGenerationPackOutsideFolders, exit 1]
    D --> E[sort by path]
    E --> F[Generation.generate]
    F --> G[files and one manifest]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) | Modified | [29-31](../../../src/hscaffold/managed/README.md#L29), [58](../../../src/hscaffold/managed/README.md#L58), [107-115](../../../src/hscaffold/managed/README.md#L107), [175-187](../../../src/hscaffold/managed/README.md#L175), [280-294](../../../src/hscaffold/managed/README.md#L280), [463-465](../../../src/hscaffold/managed/README.md#L463), [502](../../../src/hscaffold/managed/README.md#L502), [510-512](../../../src/hscaffold/managed/README.md#L510) | +48 | −2 |
| [`src/hscaffold/managed/exceptions/__init__.py`](../../../src/hscaffold/managed/exceptions/__init__.py) | Modified | [6-8](../../../src/hscaffold/managed/exceptions/__init__.py#L6), [38-40](../../../src/hscaffold/managed/exceptions/__init__.py#L38) | +6 | −0 |
| [`src/hscaffold/managed/exceptions/generation_errors.py`](../../../src/hscaffold/managed/exceptions/generation_errors.py) | Modified | [3-6](../../../src/hscaffold/managed/exceptions/generation_errors.py#L3), [8](../../../src/hscaffold/managed/exceptions/generation_errors.py#L8), [17-40](../../../src/hscaffold/managed/exceptions/generation_errors.py#L17) | +29 | −0 |
| [`src/hscaffold/managed/pack_claims/__init__.py`](../../../src/hscaffold/managed/pack_claims/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/managed/pack_claims/pack_claim.py`](../../../src/hscaffold/managed/pack_claims/pack_claim.py) | Added | [1-169](../../../src/hscaffold/managed/pack_claims/pack_claim.py#L1) | +169 | −0 |
| [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md) | Modified | [25-26](../../../src/hscaffold/models/managed/README.md#L25), [52](../../../src/hscaffold/models/managed/README.md#L52), [72-74](../../../src/hscaffold/models/managed/README.md#L72), [100-103](../../../src/hscaffold/models/managed/README.md#L100), [135-140](../../../src/hscaffold/models/managed/README.md#L135), [285-311](../../../src/hscaffold/models/managed/README.md#L285), [381-383](../../../src/hscaffold/models/managed/README.md#L381) | +46 | −1 |
| [`src/hscaffold/models/managed/pack_ownerships/__init__.py`](../../../src/hscaffold/models/managed/pack_ownerships/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/managed/pack_ownerships/exceptions/__init__.py`](../../../src/hscaffold/models/managed/pack_ownerships/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/models/managed/pack_ownerships/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/models/managed/pack_ownerships/exceptions/pack_ownership_exceptions.py`](../../../src/hscaffold/models/managed/pack_ownerships/exceptions/pack_ownership_exceptions.py) | Added | [1-15](../../../src/hscaffold/models/managed/pack_ownerships/exceptions/pack_ownership_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/models/managed/pack_ownerships/pack_ownership.py`](../../../src/hscaffold/models/managed/pack_ownerships/pack_ownership.py) | Added | [1-173](../../../src/hscaffold/models/managed/pack_ownerships/pack_ownership.py#L1) | +173 | −0 |
| [`src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +1 | −1 |
| [`src/hscaffold/packs/typescript/.graphify/graph.svg`](../../../src/hscaffold/packs/typescript/.graphify/graph.svg) | Modified | 🔄 generated | +2789 | −2789 |
| [`src/hscaffold/packs/typescript/README.md`](../../../src/hscaffold/packs/typescript/README.md) | Modified | [136-138](../../../src/hscaffold/packs/typescript/README.md#L136) | +3 | −0 |
| [`src/hscaffold/packs/typescript/skeletons/skeleton.py`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py) | Modified | [24-26](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py#L24), [48-49](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py#L48), [118-119](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py#L118), [133-134](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py#L133) | +9 | −1 |
| [`src/hscaffold/packs/typescript/templates/common/pnpm-workspace.yaml.tpl`](../../../src/hscaffold/packs/typescript/templates/common/pnpm-workspace.yaml.tpl) | Added | [1-6](../../../src/hscaffold/packs/typescript/templates/common/pnpm-workspace.yaml.tpl#L1) | +6 | −0 |
| [`tests/managed/exceptions/test_generation_errors.py`](../../../tests/managed/exceptions/test_generation_errors.py) | Modified | [13-27](../../../tests/managed/exceptions/test_generation_errors.py#L13), [37-45](../../../tests/managed/exceptions/test_generation_errors.py#L37), [55-60](../../../tests/managed/exceptions/test_generation_errors.py#L55) | +30 | −7 |
| [`tests/managed/pack_claims/test_pack_claim.py`](../../../tests/managed/pack_claims/test_pack_claim.py) | Added | [1-177](../../../tests/managed/pack_claims/test_pack_claim.py#L1) | +177 | −0 |
| [`tests/models/managed/pack_ownerships/test_pack_ownership.py`](../../../tests/models/managed/pack_ownerships/test_pack_ownership.py) | Added | [1-118](../../../tests/models/managed/pack_ownerships/test_pack_ownership.py#L1) | +118 | −0 |
| [`tests/packs/several_packs/test_mixed_project.py`](../../../tests/packs/several_packs/test_mixed_project.py) | Added | [1-120](../../../tests/packs/several_packs/test_mixed_project.py#L1) | +120 | −0 |
| [`tests/packs/several_packs/test_pack_clash.py`](../../../tests/packs/several_packs/test_pack_clash.py) | Added | [1-147](../../../tests/packs/several_packs/test_pack_clash.py#L1) | +147 | −0 |
| [`tests/packs/several_packs/test_pack_imports.py`](../../../tests/packs/several_packs/test_pack_imports.py) | Added | [1-39](../../../tests/packs/several_packs/test_pack_imports.py#L1) | +39 | −0 |
| [`tests/packs/typescript/skeletons/test_skeleton.py`](../../../tests/packs/typescript/skeletons/test_skeleton.py) | Modified | [39](../../../tests/packs/typescript/skeletons/test_skeleton.py#L39), [68](../../../tests/packs/typescript/skeletons/test_skeleton.py#L68), [75](../../../tests/packs/typescript/skeletons/test_skeleton.py#L75), [77](../../../tests/packs/typescript/skeletons/test_skeleton.py#L77), [79-90](../../../tests/packs/typescript/skeletons/test_skeleton.py#L79), [95](../../../tests/packs/typescript/skeletons/test_skeleton.py#L95), [105](../../../tests/packs/typescript/skeletons/test_skeleton.py#L105), [110-111](../../../tests/packs/typescript/skeletons/test_skeleton.py#L110) | +20 | −6 |
| **22 files** | | | **+3958** | **−2807** |
<!-- /changes -->

- [`src/hscaffold/models/managed/pack_ownerships/`](../../../src/hscaffold/models/managed/pack_ownerships/pack_ownership.py) (model and its exceptions): the new `PackOwnership` model, lines [`17-173`](../../../src/hscaffold/models/managed/pack_ownerships/pack_ownership.py#L17-L173). It takes the folders as input because Q7 is open.
- [`src/hscaffold/managed/pack_claims/pack_claim.py`](../../../src/hscaffold/managed/pack_claims/pack_claim.py), lines [`19-169`](../../../src/hscaffold/managed/pack_claims/pack_claim.py#L19-L169): the check and `generate`.
- [`src/hscaffold/managed/exceptions/generation_errors.py`](../../../src/hscaffold/managed/exceptions/generation_errors.py), lines [`19-40`](../../../src/hscaffold/managed/exceptions/generation_errors.py#L19-L40), and [`__init__.py`](../../../src/hscaffold/managed/exceptions/__init__.py): the three refusals and their re-export.
- [`src/hscaffold/packs/typescript/skeletons/skeleton.py`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py) and [`pnpm-workspace.yaml.tpl`](../../../src/hscaffold/packs/typescript/templates/common/pnpm-workspace.yaml.tpl): K12, the pnpm file. A deliberate change to the T2.03 pack.
- [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md), section ["Checking several packs"](../../../src/hscaffold/managed/README.md#L280), [`src/hscaffold/models/managed/README.md`](../../../src/hscaffold/models/managed/README.md) and [`src/hscaffold/packs/typescript/README.md`](../../../src/hscaffold/packs/typescript/README.md): documentation of the above.
- [`src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md) and [`graph.svg`](../../../src/hscaffold/packs/typescript/.graphify/graph.svg): the redrawn graph of the TypeScript pack.
- Tests: [`tests/models/managed/pack_ownerships/test_pack_ownership.py`](../../../tests/models/managed/pack_ownerships/test_pack_ownership.py), [`tests/managed/pack_claims/test_pack_claim.py`](../../../tests/managed/pack_claims/test_pack_claim.py), [`tests/managed/exceptions/test_generation_errors.py`](../../../tests/managed/exceptions/test_generation_errors.py), [`tests/packs/typescript/skeletons/test_skeleton.py`](../../../tests/packs/typescript/skeletons/test_skeleton.py), and in `tests/packs/several_packs/`: [`test_mixed_project.py:26`](../../../tests/packs/several_packs/test_mixed_project.py#L26) (criterion 1), [`test_pack_clash.py:54`](../../../tests/packs/several_packs/test_pack_clash.py#L54) (criteria 2, 3 and 4) and [`test_pack_imports.py:9`](../../../tests/packs/several_packs/test_pack_imports.py#L9) (criterion 5).

## 🧪 How to test it

```bash
uv run pytest tests/models/managed/pack_ownerships tests/managed/pack_claims tests/managed/exceptions tests/packs/several_packs tests/packs/typescript/skeletons -n 2
```

Runs the model, the check, the clash cases, the mixed project and the pack import scan.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 5024 passed, 13 skipped, on the ticket's files merged onto origin/develop.
- [mypy](tests-evidences/mypy.txt): clean.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): pass.
- [onto-develop](tests-evidences/onto-develop.txt): the checks ran on the merge with origin/develop.
- [ticket-refs](tests-evidences/ticket-refs.txt), [plan-view](tests-evidences/plan-view.txt) and [planner-facts](tests-evidences/planner-facts.md): the ticket and plan checks.

## 🧐 Assumptions accepted

- K12: the template writes both `allowBuilds` and `onlyBuiltDependencies`, assuming pnpm 10 reads the second and ignores the first. Accepted as safer; pnpm 12 accepted both in a real install.
- K12: the npm toolchain failure (npm's optional-dependencies bug with rollup native binaries) is outside this ticket; criterion 1 runs each pack's `default` toolchain.
- K11: single-pack behaviour is unchanged for `PackClaim`, shown by byte and manifest comparisons. The TypeScript skeleton change is noted apart.
- K11: the graph files of `managed/` are assumed to be redrawn by the integrator (graphify is dormant here).
- K12: the second ruff error was not present in this worktree; ruff passes on all 16 Python files.
- K12: the suites were not rerun after the lint fix; `checks.py` then ran the full suite on the merge with origin/develop.
- Q7 is open and the folders are only Proposed: `PackOwnership` takes them as input, defaults to `.`, and adds no language name to the engine.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/packs/typescript/skeletons/skeleton.py`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py), [`tests/packs/typescript/skeletons/test_skeleton.py`](../../../tests/packs/typescript/skeletons/test_skeleton.py), [`TICKET.md`](TICKET.md) | K12 changes what a single-pack TypeScript project gets, which criterion 4 does not allow. The person approved it; record it as a deliberate change to the T2.03 pack (done in [IMPLEMENTATION.md](IMPLEMENTATION.md#d4)) and point to it from the ticket's assumptions. |
| [`src/hscaffold/managed/pack_claims/pack_claim.py`](../../../src/hscaffold/managed/pack_claims/pack_claim.py), [`tests/managed/pack_claims/test_pack_claim.py`](../../../tests/managed/pack_claims/test_pack_claim.py), [`tests/packs/several_packs/test_pack_clash.py`](../../../tests/packs/several_packs/test_pack_clash.py) | The clash cause reads "The tools 'a' and 'b' both claim 'p' and 'p'". Name them packs when both come from a pack owner, and give the path once when the two paths match. |
| [`src/hscaffold/managed/pack_claims/pack_claim.py`](../../../src/hscaffold/managed/pack_claims/pack_claim.py), [`tests/managed/pack_claims/test_pack_claim.py`](../../../tests/managed/pack_claims/test_pack_claim.py) | A file whose `tool` has no owner skips the folder check and only logs at DEBUG. When T2.13 or S07 passes the languages, consider refusing a language-pack file whose pack has no `PackOwnership`. |
| [`src/hscaffold/packs/typescript/templates/common/pnpm-workspace.yaml.tpl`](../../../src/hscaffold/packs/typescript/templates/common/pnpm-workspace.yaml.tpl), [`src/hscaffold/packs/typescript/README.md`](../../../src/hscaffold/packs/typescript/README.md) | Never run here: that pnpm 10 reads `onlyBuiltDependencies` and ignores `allowBuilds`, and the README's claim that pnpm 11 and later ignore `pnpm.onlyBuiltDependencies`. Only pnpm 12.21 was run. Check against pnpm 10 and 11, or word the README as an assumption. |
| [`tests/packs/several_packs/test_mixed_project.py`](../../../tests/packs/several_packs/test_mixed_project.py), [`pytest.txt`](tests-evidences/pytest.txt) | The real-commands test skips when a program is missing and the evidence shows 13 skips under `-q`. Add `-rs`, or a line naming the skipped tests. |
| [`src/hscaffold/managed/.graphify/graph.svg`](../../../src/hscaffold/managed/.graphify/graph.svg), [`src/hscaffold/models/managed/.graphify/graph.svg`](../../../src/hscaffold/models/managed/.graphify/graph.svg), [`src/hscaffold/managed/README.md`](../../../src/hscaffold/managed/README.md) | The graphs of `managed/` and `models/managed/` are not redrawn for `pack_claims/` and `pack_ownerships/`. Redraw them or confirm they belong elsewhere. In the README tree, `pack_claims/` sits before `git_ignores/`, out of alphabetical order. |
| [`tests/packs/several_packs/test_mixed_project.py`](../../../tests/packs/several_packs/test_mixed_project.py) | Nothing in `src/` calls `PackClaim` yet. The ticket that wires `hscaffold init` must route every generation through `PackClaim.generate` and test exit 2 at the command level. |

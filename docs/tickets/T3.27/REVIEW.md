## 🔍 Review T3.27: confirm fixes, round 1

**Verdict:** Approved. Both blocking findings from the previous run are resolved, and the fix diff adds no new blocking defect.

### What changed since the previous review
- **Symbolic links are refused.** `ContentDigest.files` now raises `SEPackSourceReadError` for any symbolic link in a pack checkout (`.git` is skipped) and names the file. The hash, the preview's file list, the neutrality scan, the store copy and the lock check all list files through this one function, so a link to `~/.ssh/...` or `../../..` is never read, hashed or copied, and the pin's hash no longer depends on the machine.
- **The README now matches the code.** A tag whose signature does not verify is refused and named. Only an unsigned or lightweight tag can be installed, after the person confirms its name. The status note says there are five pack kinds.

### Evidence
- `tests/registry/source/test_source.py::test_a_symbolic_link_out_of_the_checkout_is_refused_at_preview` is a full-flow test: a real Git repository with a signed tag commits a link pointing outside the checkout. Preview is refused with the file named, and the lock, the store and `pinned()` stay empty.
- `tests/registry/source/digest/test_digest.py::test_a_symbolic_link_is_refused_and_named` and `::test_a_link_to_a_folder_is_refused`.
- `tests-evidences/pytest.txt`: 10822 passed, 15 skipped. ruff check, ruff format and mypy pass (`verdict.json`).

### What to look at first
- `src/hscaffold/registry/source/digest/digest.py`, `files()`: the `is_symlink()` check comes before `is_file()`, so the link is refused instead of followed.
- `src/hscaffold/registry/source/source.py`, `_fetch`: the order is clone, read the manifest, check the signature, then the neutrality scan or hash. The manifest is read before the link check runs (see the follow-up).

### Assumptions accepted
- Every symbolic link is refused, including one that stays inside the checkout. This is the conservative choice (TKT-8): a pack holds regular files only.

### Follow-ups
- The manifest `hscaffold-pack.yaml` is read before the link check, so if it is itself a link, one outside file is read once. The pack is still refused later and nothing is installed. Refuse a manifest that is a symbolic link in `ManifestFile.load`, or run the link check right after the clone.
# 🎫 T3.27: Packs from a Git repository, versioned, signed and pinned

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Fetches a data pack (agent, catalogue, language, rule or workflow) from a Git repository at one version, into a temporary folder, and shows what installing it would do.
- Refuses a pack whose signed tag does not verify, whose engine range excludes the engine, whose source holds a credential, which holds a symbolic link, or, for a workflow pack, which names a provider, a tool or a model.
- On the person's confirmation, copies the pack into the store and pins its kind, name, source, version, signature and content hash in the lock. An unsigned pack needs its name confirmed.
- Lists the pins through the registry, checking each against the store, and removes a pack the lock lists.

## 🏗️ How it works

1. **Entry through the registry:** `Registry` takes a `packs` source and offers `pins()` and `async fetch()`, which call the pack source, in [`src/hscaffold/registry/registry.py:240`](../../../src/hscaffold/registry/registry.py#L240) and [`src/hscaffold/registry/registry.py:250`](../../../src/hscaffold/registry/registry.py#L250). The default source is built on the working folder at [`src/hscaffold/registry/registry.py:67`](../../../src/hscaffold/registry/registry.py#L67).
2. **Source refused if it holds a credential:** `preview` strips the source, then `_refuse_credential` rejects a password, or a user name on an `http` or `https` URL, without quoting it, in [`src/hscaffold/registry/source/source.py:387-388`](../../../src/hscaffold/registry/source/source.py#L387-L388) and [`src/hscaffold/registry/source/source.py:97`](../../../src/hscaffold/registry/source/source.py#L97).
3. **Temporary folder:** `_make_folder` creates `<root>/.hscaffold/pack-*`, beside the store so a swap stays on one file system, at [`src/hscaffold/registry/source/source.py:128`](../../../src/hscaffold/registry/source/source.py#L128). Any `SEException` removes it, at [`src/hscaffold/registry/source/source.py:390-395`](../../../src/hscaffold/registry/source/source.py#L390-L395).
4. **Version and clone:** with a version, the tag is cloned. Without one, `_newest_fit` lists the tags newest first and takes the first whose manifest fits the engine, at [`src/hscaffold/registry/source/source.py:195`](../../../src/hscaffold/registry/source/source.py#L195) and [`src/hscaffold/registry/source/source.py:238-243`](../../../src/hscaffold/registry/source/source.py#L238-L243). The tags come from `git ls-remote` ([`src/hscaffold/registry/source/git/repository.py:119`](../../../src/hscaffold/registry/source/git/repository.py#L119)) and the clone is shallow, one tag ([`src/hscaffold/registry/source/git/repository.py:137`](../../../src/hscaffold/registry/source/git/repository.py#L137)). Git runs through the existing `GitCommandFactory`, so the person's own Git credentials are used ([`src/hscaffold/registry/source/git/repository.py:98`](../../../src/hscaffold/registry/source/git/repository.py#L98)).
5. **Manifest and kind:** `hscaffold-pack.yaml` is read and validated, and a manifest of another kind is refused, in [`src/hscaffold/registry/source/manifest/file.py:40`](../../../src/hscaffold/registry/source/manifest/file.py#L40) and [`src/hscaffold/registry/source/source.py:244-249`](../../../src/hscaffold/registry/source/source.py#L244-L249).
6. **Signature:** `signature_of` reads the tag. A lightweight or unsigned tag gives `unsigned`. A signed one runs `git verify-tag --raw`: a failure is refused and named, a success gives `gpg:<fingerprint>` or `ssh:SHA256:...`, in [`src/hscaffold/registry/source/git/signature.py:112`](../../../src/hscaffold/registry/source/git/signature.py#L112), called at [`src/hscaffold/registry/source/source.py:250`](../../../src/hscaffold/registry/source/source.py#L250).
7. **Engine range:** `EngineRange` is checked against the engine's version, and the error names both, at [`src/hscaffold/registry/source/source.py:251-257`](../../../src/hscaffold/registry/source/source.py#L251-L257).
8. **Neutrality and links:** a workflow pack is scanned for the words of `vendor.yaml`, matched as whole words, at [`src/hscaffold/registry/source/neutral/check.py:91`](../../../src/hscaffold/registry/source/neutral/check.py#L91) and [`src/hscaffold/registry/source/source.py:258-259`](../../../src/hscaffold/registry/source/source.py#L258-L259). Every file list goes through `ContentDigest.files`, which refuses any symbolic link before it follows it, at [`src/hscaffold/registry/source/digest/digest.py:42-68`](../../../src/hscaffold/registry/source/digest/digest.py#L42-L68).
9. **Hash and preview:** `hash_of` feeds each file's path, size and bytes, in sorted order, to SHA-256, at [`src/hscaffold/registry/source/digest/digest.py:70-94`](../../../src/hscaffold/registry/source/digest/digest.py#L70-L94). The pin and the file list make a `PackPreview`, at [`src/hscaffold/registry/source/source.py:260-271`](../../../src/hscaffold/registry/source/source.py#L260-L271). Nothing is in the store or the lock yet.
10. **Install on confirmation:** `install` refuses an unsigned pack whose name was not confirmed, then calls `store.place`, and removes the checkout in every case, at [`src/hscaffold/registry/source/source.py:298-328`](../../../src/hscaffold/registry/source/source.py#L298-L328). `discard` removes the checkout of a declined preview ([`src/hscaffold/registry/source/source.py:330`](../../../src/hscaffold/registry/source/source.py#L330)).
11. **Store swap, then lock:** `place` copies the files into a fresh folder, moves the old folder aside, moves the new one in, then calls `_commit`, which re-hashes the stored copy against the pin and writes the lock. A failure at any step puts the old folder back, in [`src/hscaffold/registry/source/store/store.py:111-154`](../../../src/hscaffold/registry/source/store/store.py#L111-L154), [`src/hscaffold/registry/source/store/store.py:63`](../../../src/hscaffold/registry/source/store/store.py#L63) and [`src/hscaffold/registry/source/source.py:159-176`](../../../src/hscaffold/registry/source/source.py#L159-L176). The lock is written to a temporary file, then moved over `hscaffold.lock`, at [`src/hscaffold/registry/source/lock/file.py:120-135`](../../../src/hscaffold/registry/source/lock/file.py#L120-L135).
12. **Pins and removal:** `pinned` reads the lock and refuses a pack whose folder is missing or whose hash differs, at [`src/hscaffold/registry/source/source.py:277-296`](../../../src/hscaffold/registry/source/source.py#L277-L296). `remove` writes the lock without the pin, then deletes the folder, at [`src/hscaffold/registry/source/source.py:339-366`](../../../src/hscaffold/registry/source/source.py#L339-L366).

```mermaid
flowchart LR
    Registry --> PackSource
    PackSource --> PackRepository --> Git
    PackSource --> PackManifestFile
    PackSource --> TagSignature --> Git
    PackSource --> NeutralityCheck --> ContentDigest
    PackSource --> ContentDigest
    PackSource --> PackStore
    PackSource --> PackLockFile
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/model/registry/source/__init__.py`](../../../src/hscaffold/model/registry/source/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/registry/source/enums.py`](../../../src/hscaffold/model/registry/source/enums.py) | Added | [1-23](../../../src/hscaffold/model/registry/source/enums.py#L1) | +23 | −0 |
| [`src/hscaffold/model/registry/source/lock/__init__.py`](../../../src/hscaffold/model/registry/source/lock/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/registry/source/lock/exception/__init__.py`](../../../src/hscaffold/model/registry/source/lock/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/registry/source/lock/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/registry/source/lock/exception/pack_lock_exceptions.py`](../../../src/hscaffold/model/registry/source/lock/exception/pack_lock_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/registry/source/lock/exception/pack_lock_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/registry/source/lock/lock.py`](../../../src/hscaffold/model/registry/source/lock/lock.py) | Added | [1-99](../../../src/hscaffold/model/registry/source/lock/lock.py#L1) | +99 | −0 |
| [`src/hscaffold/model/registry/source/manifest/__init__.py`](../../../src/hscaffold/model/registry/source/manifest/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/registry/source/manifest/exception/__init__.py`](../../../src/hscaffold/model/registry/source/manifest/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/registry/source/manifest/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/registry/source/manifest/exception/pack_manifest_exceptions.py`](../../../src/hscaffold/model/registry/source/manifest/exception/pack_manifest_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/registry/source/manifest/exception/pack_manifest_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/registry/source/manifest/manifest.py`](../../../src/hscaffold/model/registry/source/manifest/manifest.py) | Added | [1-111](../../../src/hscaffold/model/registry/source/manifest/manifest.py#L1) | +111 | −0 |
| [`src/hscaffold/model/registry/source/pin/__init__.py`](../../../src/hscaffold/model/registry/source/pin/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/registry/source/pin/exception/__init__.py`](../../../src/hscaffold/model/registry/source/pin/exception/__init__.py) | Added | [1-25](../../../src/hscaffold/model/registry/source/pin/exception/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/model/registry/source/pin/exception/pack_pin_exceptions.py`](../../../src/hscaffold/model/registry/source/pin/exception/pack_pin_exceptions.py) | Added | [1-39](../../../src/hscaffold/model/registry/source/pin/exception/pack_pin_exceptions.py#L1) | +39 | −0 |
| [`src/hscaffold/model/registry/source/pin/pin.py`](../../../src/hscaffold/model/registry/source/pin/pin.py) | Added | [1-254](../../../src/hscaffold/model/registry/source/pin/pin.py#L1) | +254 | −0 |
| [`src/hscaffold/model/registry/source/preview/__init__.py`](../../../src/hscaffold/model/registry/source/preview/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/registry/source/preview/exception/__init__.py`](../../../src/hscaffold/model/registry/source/preview/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/registry/source/preview/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/registry/source/preview/exception/pack_preview_exceptions.py`](../../../src/hscaffold/model/registry/source/preview/exception/pack_preview_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/registry/source/preview/exception/pack_preview_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/registry/source/preview/preview.py`](../../../src/hscaffold/model/registry/source/preview/preview.py) | Added | [1-100](../../../src/hscaffold/model/registry/source/preview/preview.py#L1) | +100 | −0 |
| [`src/hscaffold/model/registry/source/range/__init__.py`](../../../src/hscaffold/model/registry/source/range/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/registry/source/range/exception/__init__.py`](../../../src/hscaffold/model/registry/source/range/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/registry/source/range/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/registry/source/range/exception/engine_range_exceptions.py`](../../../src/hscaffold/model/registry/source/range/exception/engine_range_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/registry/source/range/exception/engine_range_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/registry/source/range/range.py`](../../../src/hscaffold/model/registry/source/range/range.py) | Added | [1-119](../../../src/hscaffold/model/registry/source/range/range.py#L1) | +119 | −0 |
| [`src/hscaffold/model/registry/source/vendor/__init__.py`](../../../src/hscaffold/model/registry/source/vendor/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/registry/source/vendor/exception/__init__.py`](../../../src/hscaffold/model/registry/source/vendor/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/registry/source/vendor/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/registry/source/vendor/exception/vendor_catalog_exceptions.py`](../../../src/hscaffold/model/registry/source/vendor/exception/vendor_catalog_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/registry/source/vendor/exception/vendor_catalog_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/registry/source/vendor/vendor.py`](../../../src/hscaffold/model/registry/source/vendor/vendor.py) | Added | [1-120](../../../src/hscaffold/model/registry/source/vendor/vendor.py#L1) | +120 | −0 |
| [`src/hscaffold/registry/README.md`](../../../src/hscaffold/registry/README.md) | Modified | [3](../../../src/hscaffold/registry/README.md#L3), [6-8](../../../src/hscaffold/registry/README.md#L6), [26-27](../../../src/hscaffold/registry/README.md#L26), [31](../../../src/hscaffold/registry/README.md#L31), [38-39](../../../src/hscaffold/registry/README.md#L38), [54-62](../../../src/hscaffold/registry/README.md#L54), [75-84](../../../src/hscaffold/registry/README.md#L75), [87](../../../src/hscaffold/registry/README.md#L87), [96-123](../../../src/hscaffold/registry/README.md#L96), [172-181](../../../src/hscaffold/registry/README.md#L172), [185](../../../src/hscaffold/registry/README.md#L185), [189-191](../../../src/hscaffold/registry/README.md#L189), [200-203](../../../src/hscaffold/registry/README.md#L200) | +75 | −6 |
| [`src/hscaffold/registry/registry.py`](../../../src/hscaffold/registry/registry.py) | Modified | [6](../../../src/hscaffold/registry/registry.py#L6), [13-15](../../../src/hscaffold/registry/registry.py#L13), [23](../../../src/hscaffold/registry/registry.py#L23), [33](../../../src/hscaffold/registry/registry.py#L33), [48](../../../src/hscaffold/registry/registry.py#L48), [57](../../../src/hscaffold/registry/registry.py#L57), [67](../../../src/hscaffold/registry/registry.py#L67), [239-263](../../../src/hscaffold/registry/registry.py#L239) | +34 | −0 |
| [`src/hscaffold/registry/source/__init__.py`](../../../src/hscaffold/registry/source/__init__.py) | Added | [1](../../../src/hscaffold/registry/source/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/registry/source/digest/__init__.py`](../../../src/hscaffold/registry/source/digest/__init__.py) | Added | [1](../../../src/hscaffold/registry/source/digest/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/registry/source/digest/digest.py`](../../../src/hscaffold/registry/source/digest/digest.py) | Added | [1-94](../../../src/hscaffold/registry/source/digest/digest.py#L1) | +94 | −0 |
| [`src/hscaffold/registry/source/exception/__init__.py`](../../../src/hscaffold/registry/source/exception/__init__.py) | Added | [1-29](../../../src/hscaffold/registry/source/exception/__init__.py#L1) | +29 | −0 |
| [`src/hscaffold/registry/source/exception/pack_source_errors.py`](../../../src/hscaffold/registry/source/exception/pack_source_errors.py) | Added | [1-48](../../../src/hscaffold/registry/source/exception/pack_source_errors.py#L1) | +48 | −0 |
| [`src/hscaffold/registry/source/git/__init__.py`](../../../src/hscaffold/registry/source/git/__init__.py) | Added | [1](../../../src/hscaffold/registry/source/git/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/registry/source/git/repository.py`](../../../src/hscaffold/registry/source/git/repository.py) | Added | [1-162](../../../src/hscaffold/registry/source/git/repository.py#L1) | +162 | −0 |
| [`src/hscaffold/registry/source/git/signature.py`](../../../src/hscaffold/registry/source/git/signature.py) | Added | [1-142](../../../src/hscaffold/registry/source/git/signature.py#L1) | +142 | −0 |
| [`src/hscaffold/registry/source/lock/__init__.py`](../../../src/hscaffold/registry/source/lock/__init__.py) | Added | [1](../../../src/hscaffold/registry/source/lock/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/registry/source/lock/file.py`](../../../src/hscaffold/registry/source/lock/file.py) | Added | [1-143](../../../src/hscaffold/registry/source/lock/file.py#L1) | +143 | −0 |
| [`src/hscaffold/registry/source/manifest/__init__.py`](../../../src/hscaffold/registry/source/manifest/__init__.py) | Added | [1](../../../src/hscaffold/registry/source/manifest/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/registry/source/manifest/file.py`](../../../src/hscaffold/registry/source/manifest/file.py) | Added | [1-90](../../../src/hscaffold/registry/source/manifest/file.py#L1) | +90 | −0 |
| [`src/hscaffold/registry/source/neutral/__init__.py`](../../../src/hscaffold/registry/source/neutral/__init__.py) | Added | [1](../../../src/hscaffold/registry/source/neutral/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/registry/source/neutral/check.py`](../../../src/hscaffold/registry/source/neutral/check.py) | Added | [1-127](../../../src/hscaffold/registry/source/neutral/check.py#L1) | +127 | −0 |
| [`src/hscaffold/registry/source/neutral/vendor.yaml`](../../../src/hscaffold/registry/source/neutral/vendor.yaml) | Added | [1-22](../../../src/hscaffold/registry/source/neutral/vendor.yaml#L1) | +22 | −0 |
| [`src/hscaffold/registry/source/source.py`](../../../src/hscaffold/registry/source/source.py) | Added | [1-395](../../../src/hscaffold/registry/source/source.py#L1) | +395 | −0 |
| [`src/hscaffold/registry/source/store/__init__.py`](../../../src/hscaffold/registry/source/store/__init__.py) | Added | [1](../../../src/hscaffold/registry/source/store/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/registry/source/store/store.py`](../../../src/hscaffold/registry/source/store/store.py) | Added | [1-178](../../../src/hscaffold/registry/source/store/store.py#L1) | +178 | −0 |
| [`tests/model/registry/source/lock/test_lock.py`](../../../tests/model/registry/source/lock/test_lock.py) | Added | [1-133](../../../tests/model/registry/source/lock/test_lock.py#L1) | +133 | −0 |
| [`tests/model/registry/source/manifest/test_manifest.py`](../../../tests/model/registry/source/manifest/test_manifest.py) | Added | [1-140](../../../tests/model/registry/source/manifest/test_manifest.py#L1) | +140 | −0 |
| [`tests/model/registry/source/pin/test_pin.py`](../../../tests/model/registry/source/pin/test_pin.py) | Added | [1-279](../../../tests/model/registry/source/pin/test_pin.py#L1) | +279 | −0 |
| [`tests/model/registry/source/preview/test_preview.py`](../../../tests/model/registry/source/preview/test_preview.py) | Added | [1-138](../../../tests/model/registry/source/preview/test_preview.py#L1) | +138 | −0 |
| [`tests/model/registry/source/range/test_range.py`](../../../tests/model/registry/source/range/test_range.py) | Added | [1-96](../../../tests/model/registry/source/range/test_range.py#L1) | +96 | −0 |
| [`tests/model/registry/source/test_enums.py`](../../../tests/model/registry/source/test_enums.py) | Added | [1-43](../../../tests/model/registry/source/test_enums.py#L1) | +43 | −0 |
| [`tests/model/registry/source/vendor/test_vendor.py`](../../../tests/model/registry/source/vendor/test_vendor.py) | Added | [1-86](../../../tests/model/registry/source/vendor/test_vendor.py#L1) | +86 | −0 |
| [`tests/registry/source/conftest.py`](../../../tests/registry/source/conftest.py) | Added | [1-53](../../../tests/registry/source/conftest.py#L1) | +53 | −0 |
| [`tests/registry/source/digest/test_digest.py`](../../../tests/registry/source/digest/test_digest.py) | Added | [1-100](../../../tests/registry/source/digest/test_digest.py#L1) | +100 | −0 |
| [`tests/registry/source/exception/test_pack_source_errors.py`](../../../tests/registry/source/exception/test_pack_source_errors.py) | Added | [1-73](../../../tests/registry/source/exception/test_pack_source_errors.py#L1) | +73 | −0 |
| [`tests/registry/source/git/test_repository.py`](../../../tests/registry/source/git/test_repository.py) | Added | [1-60](../../../tests/registry/source/git/test_repository.py#L1) | +60 | −0 |
| [`tests/registry/source/git/test_signature.py`](../../../tests/registry/source/git/test_signature.py) | Added | [1-49](../../../tests/registry/source/git/test_signature.py#L1) | +49 | −0 |
| [`tests/registry/source/local_source.py`](../../../tests/registry/source/local_source.py) | Added | [1-125](../../../tests/registry/source/local_source.py#L1) | +125 | −0 |
| [`tests/registry/source/lock/test_file.py`](../../../tests/registry/source/lock/test_file.py) | Added | [1-118](../../../tests/registry/source/lock/test_file.py#L1) | +118 | −0 |
| [`tests/registry/source/manifest/test_file.py`](../../../tests/registry/source/manifest/test_file.py) | Added | [1-61](../../../tests/registry/source/manifest/test_file.py#L1) | +61 | −0 |
| [`tests/registry/source/neutral/test_check.py`](../../../tests/registry/source/neutral/test_check.py) | Added | [1-81](../../../tests/registry/source/neutral/test_check.py#L1) | +81 | −0 |
| [`tests/registry/source/store/test_store.py`](../../../tests/registry/source/store/test_store.py) | Added | [1-130](../../../tests/registry/source/store/test_store.py#L1) | +130 | −0 |
| [`tests/registry/source/test_source.py`](../../../tests/registry/source/test_source.py) | Added | [1-358](../../../tests/registry/source/test_source.py#L1) | +358 | −0 |
| [`tests/registry/test_registry.py`](../../../tests/registry/test_registry.py) | Modified | [4](../../../tests/registry/test_registry.py#L4), [15](../../../tests/registry/test_registry.py#L15), [24-25](../../../tests/registry/test_registry.py#L24), [173-199](../../../tests/registry/test_registry.py#L173) | +31 | −0 |
| **65 files** | | | **+4748** | **−6** |
<!-- /changes -->

- [`src/hscaffold/model/registry/source/`](../../../src/hscaffold/model/registry/source/enums.py): the models, one folder per entity. `PackKind` is in [`enums.py`](../../../src/hscaffold/model/registry/source/enums.py), then [`pin/pin.py`](../../../src/hscaffold/model/registry/source/pin/pin.py), [`lock/lock.py`](../../../src/hscaffold/model/registry/source/lock/lock.py), [`manifest/manifest.py`](../../../src/hscaffold/model/registry/source/manifest/manifest.py), [`preview/preview.py`](../../../src/hscaffold/model/registry/source/preview/preview.py), [`range/range.py`](../../../src/hscaffold/model/registry/source/range/range.py) and [`vendor/vendor.py`](../../../src/hscaffold/model/registry/source/vendor/vendor.py), each with its exceptions in an `exception/` sub-folder.
- [`src/hscaffold/registry/source/source.py`](../../../src/hscaffold/registry/source/source.py), lines [`37-395`](../../../src/hscaffold/registry/source/source.py#L37-L395): `PackSource`, the flow above.
- [`src/hscaffold/registry/source/digest/digest.py`](../../../src/hscaffold/registry/source/digest/digest.py), lines [`42-94`](../../../src/hscaffold/registry/source/digest/digest.py#L42-L94): the file list and the hash. The symbolic-link refusal at lines [`59-64`](../../../src/hscaffold/registry/source/digest/digest.py#L59-L64) was added after the review's first round.
- [`src/hscaffold/registry/source/git/repository.py`](../../../src/hscaffold/registry/source/git/repository.py) and [`src/hscaffold/registry/source/git/signature.py`](../../../src/hscaffold/registry/source/git/signature.py): the tags, the shallow clone and the tag signature.
- [`src/hscaffold/registry/source/store/store.py`](../../../src/hscaffold/registry/source/store/store.py), [`src/hscaffold/registry/source/lock/file.py`](../../../src/hscaffold/registry/source/lock/file.py), [`src/hscaffold/registry/source/manifest/file.py`](../../../src/hscaffold/registry/source/manifest/file.py): the store with its rollback, the lock file, the manifest file.
- [`src/hscaffold/registry/source/neutral/check.py`](../../../src/hscaffold/registry/source/neutral/check.py) and [`src/hscaffold/registry/source/neutral/vendor.yaml`](../../../src/hscaffold/registry/source/neutral/vendor.yaml): the neutrality scan and its word list, as data.
- [`src/hscaffold/registry/source/exception/pack_source_errors.py`](../../../src/hscaffold/registry/source/exception/pack_source_errors.py): the `SEPackSource*` error family.
- [`src/hscaffold/registry/registry.py`](../../../src/hscaffold/registry/registry.py), lines [`240-263`](../../../src/hscaffold/registry/registry.py#L240-L263): `pins()` and `fetch()`, with the `packs` argument. `Registry.kinds()` is unchanged.
- [`src/hscaffold/registry/README.md`](../../../src/hscaffold/registry/README.md): the status note, the business rules and the flow of data packs.
- [`tests/model/registry/source/`](../../../tests/model/registry/source/test_enums.py) and [`tests/registry/source/`](../../../tests/registry/source/test_source.py): the tests, driven by a local Git repository in [`tests/registry/source/local_source.py`](../../../tests/registry/source/local_source.py). [`tests/registry/test_registry.py`](../../../tests/registry/test_registry.py) covers the registry's new methods.

## 🧪 How to test it

```bash
uv run pytest tests/registry/source tests/model/registry/source tests/registry/test_registry.py -n 2
uv run ruff check src/hscaffold/registry src/hscaffold/model/registry
uv run mypy src/hscaffold/registry src/hscaffold/model/registry
```

The first runs every acceptance criterion against a local Git repository. The signing tests use `ssh-keygen` and skip when it is missing.

## 🧾 Evidence

- [Tests](tests-evidences/pytest.txt): 10822 passed, 15 skipped.
- [Ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): pass.
- [Merged onto develop](tests-evidences/onto-develop.txt), [verdict](tests-evidences/verdict.json), [review findings](tests-evidences/review-findings.json).
- [Plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md), [ticket references](tests-evidences/ticket-refs.txt) and [structure with open tickets](tests-evidences/structure-with-open-tickets.txt).

## 🧐 Assumptions accepted

- The fix refuses every symbolic link in a pack, including one that stays inside the checkout, instead of resolving each link and checking where it lands. This is the conservative choice under TKT-8: a pack holds regular files only, and the pin's hash no longer depends on the machine.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/registry/source/source.py`](../../../src/hscaffold/registry/source/source.py), [`src/hscaffold/registry/source/manifest/file.py`](../../../src/hscaffold/registry/source/manifest/file.py), [`tests/registry/source/test_source.py`](../../../tests/registry/source/test_source.py) | Owner K08. `PackManifestFile.load` reads `hscaffold-pack.yaml` before the digest's symbolic-link check runs, so if the manifest is itself a link, the engine reads that outside file once. The pack is still refused later and nothing is installed. The only leak path is a field value from the outside YAML quoted in an `SEInvalidPackManifestException` cause. To close it, refuse a manifest path that is a symbolic link in `PackManifestFile.load`, or run the digest's link check on the checkout right after the clone, and test it with a `LocalSource` whose manifest is a link. |

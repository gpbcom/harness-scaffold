# 🎫 T9.47: Pack kinds for skills, hooks and MCP servers

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A person can add, update and remove a pack of skills, hooks or MCP servers with `hscaffold pack add|update|remove <kind>`.
- A pack holds data only. A script, a binary or a file outside the layout of its kind is refused, as are a clash with a harness name or guard and a named provider, tool or model.
- Every skill, hook and server is scanned first. Nothing is written until each finding is accepted and the write is confirmed.
- `hscaffold upgrade` writes the installed packs into each chosen AI tool's files, and warns about the hooks a tool cannot take.
- Two limits: the packs are pinned in the lock but not yet in `harness.yaml`, and a pack hook is written for Claude Code only.

## 🏗️ How it works

1. **Command:** `hscaffold pack` is a Typer group of three commands that hold no logic and call one flow, in [`src/hscaffold/command/pack.py:66`](../../../src/hscaffold/command/pack.py#L66). The root application registers it in [`src/hscaffold/command/hscaffold.py:147`](../../../src/hscaffold/command/hscaffold.py#L147).
2. **Kind and configuration:** `add` refuses any kind but the three, reads `harness.yaml` for the pack indexes and asks for a preview, in [`src/hscaffold/module/lifecycle/pack/install/install.py:290`](../../../src/hscaffold/module/lifecycle/pack/install/install.py#L290).
3. **Preview:** the existing pack source clones the tag, then for the three new kinds checks the layout and the neutral words before it describes the pack, in [`src/hscaffold/extension/registry/source/source.py:371-375`](../../../src/hscaffold/extension/registry/source/source.py#L371-L375).
4. **Layout check:** each kind has an allow-list of files. Each file must be UTF-8 text with no NUL byte and no `#!` start, and each skill folder needs its `SKILL.md`, in [`src/hscaffold/extension/registry/source/layout/layout.py:140`](../../../src/hscaffold/extension/registry/source/layout/layout.py#L140).
5. **Already installed:** a pack pinned at the same version, source and hash, with its stored copy intact, ends the command here, in [`src/hscaffold/module/lifecycle/pack/install/install.py:127`](../../../src/hscaffold/module/lifecycle/pack/install/install.py#L127).
6. **Read:** the content reader runs the layout and neutral checks again, reads the skills, hooks or servers into their models and runs the clash check, in [`src/hscaffold/extension/registry/source/content/content.py:73`](../../../src/hscaffold/extension/registry/source/content/content.py#L73). The YAML files are read with `yaml.safe_load`, in [`src/hscaffold/extension/registry/source/content/document/document.py:59`](../../../src/hscaffold/extension/registry/source/content/document/document.py#L59).
7. **Clash check:** a name of a shipped skill or harness hook, a name starting with `hscaffold`, or a hook that runs `hscaffold` is refused, in [`src/hscaffold/extension/registry/source/clash/clash.py:47`](../../../src/hscaffold/extension/registry/source/clash/clash.py#L47) and [`src/hscaffold/extension/registry/source/clash/clash.py:96`](../../../src/hscaffold/extension/registry/source/clash/clash.py#L96).
8. **Programs and preview:** each hook's program must be installed, then the pin and the files are shown, in [`src/hscaffold/module/lifecycle/pack/install/install.py:146`](../../../src/hscaffold/module/lifecycle/pack/install/install.py#L146).
9. **Scan and questions:** a literal credential of a server refuses the pack. Every other finding is asked about one by one, and with no terminal the findings are shown and nothing passes, in [`src/hscaffold/engine/managed/generation/scan/pack/pack.py:217`](../../../src/hscaffold/engine/managed/generation/scan/pack/pack.py#L217).
10. **Confirm and install:** one write question (answered by `--yes`), the typed name for an unsigned pack, then the store and the lock are written, in [`src/hscaffold/module/lifecycle/pack/install/install.py:228-234`](../../../src/hscaffold/module/lifecycle/pack/install/install.py#L228-L234).
11. **Update and remove:** `update` previews from the source of the pin and refuses a source that now holds another pack, in [`src/hscaffold/module/lifecycle/pack/install/install.py:318`](../../../src/hscaffold/module/lifecycle/pack/install/install.py#L318). `remove` asks once, then takes away the pin and the stored folder, in [`src/hscaffold/module/lifecycle/pack/install/install.py:265`](../../../src/hscaffold/module/lifecycle/pack/install/install.py#L265).
12. **Render:** `upgrade` asks the adapter render for the files, which now include the pack skills and any MCP file that only the packs write, in [`src/hscaffold/engine/managed/render/render.py:181`](../../../src/hscaffold/engine/managed/render/render.py#L181). Each rendered text then gets the pack hooks and servers, in [`src/hscaffold/engine/managed/render/render.py:264-265`](../../../src/hscaffold/engine/managed/render/render.py#L264-L265).
13. **Skills, hooks, servers:** a skill becomes a managed skill file versioned with the pack's version and hash, in [`src/hscaffold/engine/managed/pack/skill/skill.py:64`](../../../src/hscaffold/engine/managed/pack/skill/skill.py#L64). A hook is appended after the harness's own entries, in [`src/hscaffold/engine/managed/pack/hook/hook.py:138`](../../../src/hscaffold/engine/managed/pack/hook/hook.py#L138). A server is set key by key under the file's servers key, in [`src/hscaffold/engine/managed/pack/server/server.py:123`](../../../src/hscaffold/engine/managed/pack/server/server.py#L123).
14. **Lacks:** `upgrade` prints one warning for each hook a tool cannot take, on a dry run too, in [`src/hscaffold/module/lifecycle/upgrade/upgrade.py:619`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L619).

```mermaid
flowchart LR
    command["hscaffold pack"] --> flow["PackInstall"]
    flow --> source["PackSource: preview, install"]
    flow --> content["PackContentFile: checks and reads"]
    flow --> scan["PackScan: findings and questions"]
    source --> lock["store and lock"]
    lock --> pinned["PinnedPacks"]
    pinned --> render["AdapterFileRender: skills, hooks, servers"]
    render --> upgrade["hscaffold upgrade"]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/manual/f03-harness-lifecycle.md`](../../../docs/manual/f03-harness-lifecycle.md) | Modified | [194-222](../../../docs/manual/f03-harness-lifecycle.md#L194) | +29 | −0 |
| [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py) | Modified | [22](../../../src/hscaffold/command/hscaffold.py#L22), [113](../../../src/hscaffold/command/hscaffold.py#L113), [147](../../../src/hscaffold/command/hscaffold.py#L147) | +3 | −1 |
| [`src/hscaffold/command/pack.py`](../../../src/hscaffold/command/pack.py) | Added | [1-138](../../../src/hscaffold/command/pack.py#L1) | +138 | −0 |
| [`src/hscaffold/engine/managed/README.md`](../../../src/hscaffold/engine/managed/README.md) | Modified | [901-946](../../../src/hscaffold/engine/managed/README.md#L901) | +46 | −0 |
| [`src/hscaffold/engine/managed/generation/scan/pack/__init__.py`](../../../src/hscaffold/engine/managed/generation/scan/pack/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/managed/generation/scan/pack/pack.py`](../../../src/hscaffold/engine/managed/generation/scan/pack/pack.py) | Added | [1-252](../../../src/hscaffold/engine/managed/generation/scan/pack/pack.py#L1) | +252 | −0 |
| [`src/hscaffold/engine/managed/pack/__init__.py`](../../../src/hscaffold/engine/managed/pack/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/managed/pack/hook/__init__.py`](../../../src/hscaffold/engine/managed/pack/hook/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/managed/pack/hook/hook.py`](../../../src/hscaffold/engine/managed/pack/hook/hook.py) | Added | [1-205](../../../src/hscaffold/engine/managed/pack/hook/hook.py#L1) | +205 | −0 |
| [`src/hscaffold/engine/managed/pack/pack.py`](../../../src/hscaffold/engine/managed/pack/pack.py) | Added | [1-120](../../../src/hscaffold/engine/managed/pack/pack.py#L1) | +120 | −0 |
| [`src/hscaffold/engine/managed/pack/server/__init__.py`](../../../src/hscaffold/engine/managed/pack/server/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/managed/pack/server/server.py`](../../../src/hscaffold/engine/managed/pack/server/server.py) | Added | [1-159](../../../src/hscaffold/engine/managed/pack/server/server.py#L1) | +159 | −0 |
| [`src/hscaffold/engine/managed/pack/skill/__init__.py`](../../../src/hscaffold/engine/managed/pack/skill/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/managed/pack/skill/skill.py`](../../../src/hscaffold/engine/managed/pack/skill/skill.py) | Added | [1-121](../../../src/hscaffold/engine/managed/pack/skill/skill.py#L1) | +121 | −0 |
| [`src/hscaffold/engine/managed/render/render.py`](../../../src/hscaffold/engine/managed/render/render.py) | Modified | [6](../../../src/hscaffold/engine/managed/render/render.py#L6), [12-15](../../../src/hscaffold/engine/managed/render/render.py#L12), [19](../../../src/hscaffold/engine/managed/render/render.py#L19), [24](../../../src/hscaffold/engine/managed/render/render.py#L24), [34-37](../../../src/hscaffold/engine/managed/render/render.py#L34), [50](../../../src/hscaffold/engine/managed/render/render.py#L50), [59](../../../src/hscaffold/engine/managed/render/render.py#L59), [64-67](../../../src/hscaffold/engine/managed/render/render.py#L64), [128-161](../../../src/hscaffold/engine/managed/render/render.py#L128), [181-231](../../../src/hscaffold/engine/managed/render/render.py#L181), [260-261](../../../src/hscaffold/engine/managed/render/render.py#L260), [263-265](../../../src/hscaffold/engine/managed/render/render.py#L263) | +107 | −6 |
| [`src/hscaffold/extension/registry/README.md`](../../../src/hscaffold/extension/registry/README.md) | Modified | [260-311](../../../src/hscaffold/extension/registry/README.md#L260) | +52 | −0 |
| [`src/hscaffold/extension/registry/source/clash/__init__.py`](../../../src/hscaffold/extension/registry/source/clash/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/registry/source/clash/clash.py`](../../../src/hscaffold/extension/registry/source/clash/clash.py) | Added | [1-126](../../../src/hscaffold/extension/registry/source/clash/clash.py#L1) | +126 | −0 |
| [`src/hscaffold/extension/registry/source/content/__init__.py`](../../../src/hscaffold/extension/registry/source/content/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/registry/source/content/content.py`](../../../src/hscaffold/extension/registry/source/content/content.py) | Added | [1-113](../../../src/hscaffold/extension/registry/source/content/content.py#L1) | +113 | −0 |
| [`src/hscaffold/extension/registry/source/content/document/__init__.py`](../../../src/hscaffold/extension/registry/source/content/document/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/registry/source/content/document/document.py`](../../../src/hscaffold/extension/registry/source/content/document/document.py) | Added | [1-88](../../../src/hscaffold/extension/registry/source/content/document/document.py#L1) | +88 | −0 |
| [`src/hscaffold/extension/registry/source/exception/__init__.py`](../../../src/hscaffold/extension/registry/source/exception/__init__.py) | Modified | [5-6](../../../src/hscaffold/extension/registry/source/exception/__init__.py#L5), [14](../../../src/hscaffold/extension/registry/source/exception/__init__.py#L14), [28-29](../../../src/hscaffold/extension/registry/source/exception/__init__.py#L28), [37](../../../src/hscaffold/extension/registry/source/exception/__init__.py#L37) | +6 | −0 |
| [`src/hscaffold/extension/registry/source/exception/pack_source_errors.py`](../../../src/hscaffold/extension/registry/source/exception/pack_source_errors.py) | Modified | [15-22](../../../src/hscaffold/extension/registry/source/exception/pack_source_errors.py#L15), [47-50](../../../src/hscaffold/extension/registry/source/exception/pack_source_errors.py#L47), [60](../../../src/hscaffold/extension/registry/source/exception/pack_source_errors.py#L60) | +13 | −1 |
| [`src/hscaffold/extension/registry/source/hook/__init__.py`](../../../src/hscaffold/extension/registry/source/hook/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/registry/source/hook/hook.py`](../../../src/hscaffold/extension/registry/source/hook/hook.py) | Added | [1-48](../../../src/hscaffold/extension/registry/source/hook/hook.py#L1) | +48 | −0 |
| [`src/hscaffold/extension/registry/source/layout/__init__.py`](../../../src/hscaffold/extension/registry/source/layout/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/registry/source/layout/layout.py`](../../../src/hscaffold/extension/registry/source/layout/layout.py) | Added | [1-163](../../../src/hscaffold/extension/registry/source/layout/layout.py#L1) | +163 | −0 |
| [`src/hscaffold/extension/registry/source/server/__init__.py`](../../../src/hscaffold/extension/registry/source/server/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/registry/source/server/server.py`](../../../src/hscaffold/extension/registry/source/server/server.py) | Added | [1-48](../../../src/hscaffold/extension/registry/source/server/server.py#L1) | +48 | −0 |
| [`src/hscaffold/extension/registry/source/skill/__init__.py`](../../../src/hscaffold/extension/registry/source/skill/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/registry/source/skill/skill.py`](../../../src/hscaffold/extension/registry/source/skill/skill.py) | Added | [1-122](../../../src/hscaffold/extension/registry/source/skill/skill.py#L1) | +122 | −0 |
| [`src/hscaffold/extension/registry/source/source.py`](../../../src/hscaffold/extension/registry/source/source.py) | Modified | [26](../../../src/hscaffold/extension/registry/source/source.py#L26), [51-52](../../../src/hscaffold/extension/registry/source/source.py#L51), [81](../../../src/hscaffold/extension/registry/source/source.py#L81), [342-343](../../../src/hscaffold/extension/registry/source/source.py#L342), [371-375](../../../src/hscaffold/extension/registry/source/source.py#L371), [512-513](../../../src/hscaffold/extension/registry/source/source.py#L512) | +13 | −3 |
| [`src/hscaffold/model/extension/registry/source/content/__init__.py`](../../../src/hscaffold/model/extension/registry/source/content/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/extension/registry/source/content/content.py`](../../../src/hscaffold/model/extension/registry/source/content/content.py) | Added | [1-150](../../../src/hscaffold/model/extension/registry/source/content/content.py#L1) | +150 | −0 |
| [`src/hscaffold/model/extension/registry/source/content/exception/__init__.py`](../../../src/hscaffold/model/extension/registry/source/content/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/extension/registry/source/content/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/extension/registry/source/content/exception/pack_content_exceptions.py`](../../../src/hscaffold/model/extension/registry/source/content/exception/pack_content_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/extension/registry/source/content/exception/pack_content_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/extension/registry/source/enums.py`](../../../src/hscaffold/model/extension/registry/source/enums.py) | Modified | [15](../../../src/hscaffold/model/extension/registry/source/enums.py#L15), [17](../../../src/hscaffold/model/extension/registry/source/enums.py#L17), [19](../../../src/hscaffold/model/extension/registry/source/enums.py#L19), [26](../../../src/hscaffold/model/extension/registry/source/enums.py#L26), [28](../../../src/hscaffold/model/extension/registry/source/enums.py#L28), [30](../../../src/hscaffold/model/extension/registry/source/enums.py#L30) | +6 | −0 |
| [`src/hscaffold/model/extension/registry/source/hook/__init__.py`](../../../src/hscaffold/model/extension/registry/source/hook/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/extension/registry/source/hook/entry/__init__.py`](../../../src/hscaffold/model/extension/registry/source/hook/entry/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/extension/registry/source/hook/entry/entry.py`](../../../src/hscaffold/model/extension/registry/source/hook/entry/entry.py) | Added | [1-171](../../../src/hscaffold/model/extension/registry/source/hook/entry/entry.py#L1) | +171 | −0 |
| [`src/hscaffold/model/extension/registry/source/hook/entry/exception/__init__.py`](../../../src/hscaffold/model/extension/registry/source/hook/entry/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/extension/registry/source/hook/entry/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/extension/registry/source/hook/entry/exception/pack_hook_entry_exceptions.py`](../../../src/hscaffold/model/extension/registry/source/hook/entry/exception/pack_hook_entry_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/extension/registry/source/hook/entry/exception/pack_hook_entry_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/extension/registry/source/hook/enums.py`](../../../src/hscaffold/model/extension/registry/source/hook/enums.py) | Added | [1-34](../../../src/hscaffold/model/extension/registry/source/hook/enums.py#L1) | +34 | −0 |
| [`src/hscaffold/model/extension/registry/source/hook/exception/__init__.py`](../../../src/hscaffold/model/extension/registry/source/hook/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/extension/registry/source/hook/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/extension/registry/source/hook/exception/pack_hooks_exceptions.py`](../../../src/hscaffold/model/extension/registry/source/hook/exception/pack_hooks_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/extension/registry/source/hook/exception/pack_hooks_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/extension/registry/source/hook/hook.py`](../../../src/hscaffold/model/extension/registry/source/hook/hook.py) | Added | [1-79](../../../src/hscaffold/model/extension/registry/source/hook/hook.py#L1) | +79 | −0 |
| [`src/hscaffold/model/extension/registry/source/server/__init__.py`](../../../src/hscaffold/model/extension/registry/source/server/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/extension/registry/source/server/entry/__init__.py`](../../../src/hscaffold/model/extension/registry/source/server/entry/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/extension/registry/source/server/entry/entry.py`](../../../src/hscaffold/model/extension/registry/source/server/entry/entry.py) | Added | [1-232](../../../src/hscaffold/model/extension/registry/source/server/entry/entry.py#L1) | +232 | −0 |
| [`src/hscaffold/model/extension/registry/source/server/entry/exception/__init__.py`](../../../src/hscaffold/model/extension/registry/source/server/entry/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/model/extension/registry/source/server/entry/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/model/extension/registry/source/server/entry/exception/pack_server_entry_exceptions.py`](../../../src/hscaffold/model/extension/registry/source/server/entry/exception/pack_server_entry_exceptions.py) | Added | [1-35](../../../src/hscaffold/model/extension/registry/source/server/entry/exception/pack_server_entry_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/model/extension/registry/source/server/enums.py`](../../../src/hscaffold/model/extension/registry/source/server/enums.py) | Added | [1-17](../../../src/hscaffold/model/extension/registry/source/server/enums.py#L1) | +17 | −0 |
| [`src/hscaffold/model/extension/registry/source/server/exception/__init__.py`](../../../src/hscaffold/model/extension/registry/source/server/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/extension/registry/source/server/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/extension/registry/source/server/exception/pack_servers_exceptions.py`](../../../src/hscaffold/model/extension/registry/source/server/exception/pack_servers_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/extension/registry/source/server/exception/pack_servers_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/extension/registry/source/server/server.py`](../../../src/hscaffold/model/extension/registry/source/server/server.py) | Added | [1-83](../../../src/hscaffold/model/extension/registry/source/server/server.py#L1) | +83 | −0 |
| [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Modified | [726-766](../../../src/hscaffold/module/lifecycle/README.md#L726) | +41 | −0 |
| [`src/hscaffold/module/lifecycle/pack/__init__.py`](../../../src/hscaffold/module/lifecycle/pack/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/pack/install/__init__.py`](../../../src/hscaffold/module/lifecycle/pack/install/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/pack/install/install.py`](../../../src/hscaffold/module/lifecycle/pack/install/install.py) | Added | [1-358](../../../src/hscaffold/module/lifecycle/pack/install/install.py#L1) | +358 | −0 |
| [`src/hscaffold/module/lifecycle/upgrade/render/render.py`](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py) | Modified | [48-49](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L48), [194](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L194) | +3 | −1 |
| [`src/hscaffold/module/lifecycle/upgrade/upgrade.py`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py) | Modified | [87](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L87), [619-636](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L619), [669](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L669) | +20 | −0 |
| [`tests/command/pack/test_pack.py`](../../../tests/command/pack/test_pack.py) | Added | [1-44](../../../tests/command/pack/test_pack.py#L1) | +44 | −0 |
| [`tests/contract/ai/content/conftest.py`](../../../tests/contract/ai/content/conftest.py) | Added | [1-65](../../../tests/contract/ai/content/conftest.py#L1) | +65 | −0 |
| [`tests/contract/ai/content/helpers.py`](../../../tests/contract/ai/content/helpers.py) | Added | [1-112](../../../tests/contract/ai/content/helpers.py#L1) | +112 | −0 |
| [`tests/contract/ai/content/test_hook.py`](../../../tests/contract/ai/content/test_hook.py) | Added | [1-147](../../../tests/contract/ai/content/test_hook.py#L1) | +147 | −0 |
| [`tests/contract/ai/content/test_refusal.py`](../../../tests/contract/ai/content/test_refusal.py) | Added | [1-71](../../../tests/contract/ai/content/test_refusal.py#L1) | +71 | −0 |
| [`tests/contract/ai/content/test_server.py`](../../../tests/contract/ai/content/test_server.py) | Added | [1-122](../../../tests/contract/ai/content/test_server.py#L1) | +122 | −0 |
| [`tests/contract/ai/content/test_skill.py`](../../../tests/contract/ai/content/test_skill.py) | Added | [1-60](../../../tests/contract/ai/content/test_skill.py#L1) | +60 | −0 |
| [`tests/engine/managed/generation/scan/pack/test_pack.py`](../../../tests/engine/managed/generation/scan/pack/test_pack.py) | Added | [1-263](../../../tests/engine/managed/generation/scan/pack/test_pack.py#L1) | +263 | −0 |
| [`tests/engine/managed/pack/conftest.py`](../../../tests/engine/managed/pack/conftest.py) | Added | [1-15](../../../tests/engine/managed/pack/conftest.py#L1) | +15 | −0 |
| [`tests/engine/managed/pack/helpers.py`](../../../tests/engine/managed/pack/helpers.py) | Added | [1-109](../../../tests/engine/managed/pack/helpers.py#L1) | +109 | −0 |
| [`tests/engine/managed/pack/hook/test_hook.py`](../../../tests/engine/managed/pack/hook/test_hook.py) | Added | [1-230](../../../tests/engine/managed/pack/hook/test_hook.py#L1) | +230 | −0 |
| [`tests/engine/managed/pack/server/test_server.py`](../../../tests/engine/managed/pack/server/test_server.py) | Added | [1-126](../../../tests/engine/managed/pack/server/test_server.py#L1) | +126 | −0 |
| [`tests/engine/managed/pack/skill/test_skill.py`](../../../tests/engine/managed/pack/skill/test_skill.py) | Added | [1-84](../../../tests/engine/managed/pack/skill/test_skill.py#L1) | +84 | −0 |
| [`tests/engine/managed/pack/test_pack.py`](../../../tests/engine/managed/pack/test_pack.py) | Added | [1-71](../../../tests/engine/managed/pack/test_pack.py#L1) | +71 | −0 |
| [`tests/engine/managed/render/pack/test_pack.py`](../../../tests/engine/managed/render/pack/test_pack.py) | Added | [1-108](../../../tests/engine/managed/render/pack/test_pack.py#L1) | +108 | −0 |
| [`tests/extension/registry/source/clash/test_clash.py`](../../../tests/extension/registry/source/clash/test_clash.py) | Added | [1-75](../../../tests/extension/registry/source/clash/test_clash.py#L1) | +75 | −0 |
| [`tests/extension/registry/source/content/helpers.py`](../../../tests/extension/registry/source/content/helpers.py) | Added | [1-93](../../../tests/extension/registry/source/content/helpers.py#L1) | +93 | −0 |
| [`tests/extension/registry/source/content/test_content.py`](../../../tests/extension/registry/source/content/test_content.py) | Added | [1-159](../../../tests/extension/registry/source/content/test_content.py#L1) | +159 | −0 |
| [`tests/extension/registry/source/exception/test_pack_source_errors.py`](../../../tests/extension/registry/source/exception/test_pack_source_errors.py) | Modified | [15-16](../../../tests/extension/registry/source/exception/test_pack_source_errors.py#L15), [24](../../../tests/extension/registry/source/exception/test_pack_source_errors.py#L24), [38-39](../../../tests/extension/registry/source/exception/test_pack_source_errors.py#L38), [47](../../../tests/extension/registry/source/exception/test_pack_source_errors.py#L47), [60-61](../../../tests/extension/registry/source/exception/test_pack_source_errors.py#L60), [68](../../../tests/extension/registry/source/exception/test_pack_source_errors.py#L68) | +9 | −0 |
| [`tests/extension/registry/source/hook/test_hook.py`](../../../tests/extension/registry/source/hook/test_hook.py) | Added | [1-76](../../../tests/extension/registry/source/hook/test_hook.py#L1) | +76 | −0 |
| [`tests/extension/registry/source/layout/test_layout.py`](../../../tests/extension/registry/source/layout/test_layout.py) | Added | [1-127](../../../tests/extension/registry/source/layout/test_layout.py#L1) | +127 | −0 |
| [`tests/extension/registry/source/server/test_server.py`](../../../tests/extension/registry/source/server/test_server.py) | Added | [1-81](../../../tests/extension/registry/source/server/test_server.py#L1) | +81 | −0 |
| [`tests/extension/registry/source/skill/test_skill.py`](../../../tests/extension/registry/source/skill/test_skill.py) | Added | [1-74](../../../tests/extension/registry/source/skill/test_skill.py#L1) | +74 | −0 |
| [`tests/model/extension/registry/source/content/test_content.py`](../../../tests/model/extension/registry/source/content/test_content.py) | Added | [1-141](../../../tests/model/extension/registry/source/content/test_content.py#L1) | +141 | −0 |
| [`tests/model/extension/registry/source/hook/entry/test_entry.py`](../../../tests/model/extension/registry/source/hook/entry/test_entry.py) | Added | [1-137](../../../tests/model/extension/registry/source/hook/entry/test_entry.py#L1) | +137 | −0 |
| [`tests/model/extension/registry/source/hook/test_enums.py`](../../../tests/model/extension/registry/source/hook/test_enums.py) | Added | [1-30](../../../tests/model/extension/registry/source/hook/test_enums.py#L1) | +30 | −0 |
| [`tests/model/extension/registry/source/hook/test_hook.py`](../../../tests/model/extension/registry/source/hook/test_hook.py) | Added | [1-71](../../../tests/model/extension/registry/source/hook/test_hook.py#L1) | +71 | −0 |
| [`tests/model/extension/registry/source/server/entry/test_entry.py`](../../../tests/model/extension/registry/source/server/entry/test_entry.py) | Added | [1-143](../../../tests/model/extension/registry/source/server/entry/test_entry.py#L1) | +143 | −0 |
| [`tests/model/extension/registry/source/server/test_enums.py`](../../../tests/model/extension/registry/source/server/test_enums.py) | Added | [1-17](../../../tests/model/extension/registry/source/server/test_enums.py#L1) | +17 | −0 |
| [`tests/model/extension/registry/source/server/test_server.py`](../../../tests/model/extension/registry/source/server/test_server.py) | Added | [1-69](../../../tests/model/extension/registry/source/server/test_server.py#L1) | +69 | −0 |
| [`tests/model/extension/registry/source/test_enums.py`](../../../tests/model/extension/registry/source/test_enums.py) | Modified | [16](../../../tests/model/extension/registry/source/test_enums.py#L16), [18-25](../../../tests/model/extension/registry/source/test_enums.py#L18), [28-30](../../../tests/model/extension/registry/source/test_enums.py#L28), [39](../../../tests/model/extension/registry/source/test_enums.py#L39), [42-43](../../../tests/model/extension/registry/source/test_enums.py#L42), [48-58](../../../tests/model/extension/registry/source/test_enums.py#L48) | +26 | −11 |
| [`tests/module/lifecycle/pack/install/install/conftest.py`](../../../tests/module/lifecycle/pack/install/install/conftest.py) | Added | [1-61](../../../tests/module/lifecycle/pack/install/install/conftest.py#L1) | +61 | −0 |
| [`tests/module/lifecycle/pack/install/install/helpers.py`](../../../tests/module/lifecycle/pack/install/install/helpers.py) | Added | [1-84](../../../tests/module/lifecycle/pack/install/install/helpers.py#L1) | +84 | −0 |
| [`tests/module/lifecycle/pack/install/install/test_add.py`](../../../tests/module/lifecycle/pack/install/install/test_add.py) | Added | [1-161](../../../tests/module/lifecycle/pack/install/install/test_add.py#L1) | +161 | −0 |
| [`tests/module/lifecycle/pack/install/install/test_finding.py`](../../../tests/module/lifecycle/pack/install/install/test_finding.py) | Added | [1-67](../../../tests/module/lifecycle/pack/install/install/test_finding.py#L1) | +67 | −0 |
| [`tests/module/lifecycle/pack/install/install/test_remove.py`](../../../tests/module/lifecycle/pack/install/install/test_remove.py) | Added | [1-74](../../../tests/module/lifecycle/pack/install/install/test_remove.py#L1) | +74 | −0 |
| [`tests/module/lifecycle/pack/install/install/test_update.py`](../../../tests/module/lifecycle/pack/install/install/test_update.py) | Added | [1-81](../../../tests/module/lifecycle/pack/install/install/test_update.py#L1) | +81 | −0 |
| [`tests/module/lifecycle/upgrade/pack/test_pack.py`](../../../tests/module/lifecycle/upgrade/pack/test_pack.py) | Added | [1-113](../../../tests/module/lifecycle/upgrade/pack/test_pack.py#L1) | +113 | −0 |
| **100 files** | | | **+6968** | **−23** |
<!-- /changes -->

- [`src/hscaffold/command/pack.py`](../../../src/hscaffold/command/pack.py) and [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py): the new command group, and its registration at [`src/hscaffold/command/hscaffold.py:147`](../../../src/hscaffold/command/hscaffold.py#L147).
- [`src/hscaffold/module/lifecycle/pack/install/install.py`](../../../src/hscaffold/module/lifecycle/pack/install/install.py): the add, update and remove flow.
- [`src/hscaffold/model/extension/registry/source/enums.py`](../../../src/hscaffold/model/extension/registry/source/enums.py), lines [`26-30`](../../../src/hscaffold/model/extension/registry/source/enums.py#L26-L30): the three new pack kinds.
- [`src/hscaffold/model/extension/registry/source/hook/entry/entry.py`](../../../src/hscaffold/model/extension/registry/source/hook/entry/entry.py), [`src/hscaffold/model/extension/registry/source/server/entry/entry.py`](../../../src/hscaffold/model/extension/registry/source/server/entry/entry.py) and [`src/hscaffold/model/extension/registry/source/content/content.py`](../../../src/hscaffold/model/extension/registry/source/content/content.py): the models of a hook, of a server and of a pack's content, with the file models, enums and exceptions listed in the table.
- [`src/hscaffold/extension/registry/source/source.py`](../../../src/hscaffold/extension/registry/source/source.py), lines [`371-375`](../../../src/hscaffold/extension/registry/source/source.py#L371-L375): the layout check and the neutral check now cover the three kinds.
- [`src/hscaffold/extension/registry/source/layout/layout.py`](../../../src/hscaffold/extension/registry/source/layout/layout.py), [`src/hscaffold/extension/registry/source/clash/clash.py`](../../../src/hscaffold/extension/registry/source/clash/clash.py) and [`src/hscaffold/extension/registry/source/content/content.py`](../../../src/hscaffold/extension/registry/source/content/content.py): the refusals and the reader, with one reader per kind in [`src/hscaffold/extension/registry/source/skill/skill.py`](../../../src/hscaffold/extension/registry/source/skill/skill.py), [`src/hscaffold/extension/registry/source/hook/hook.py`](../../../src/hscaffold/extension/registry/source/hook/hook.py) and [`src/hscaffold/extension/registry/source/server/server.py`](../../../src/hscaffold/extension/registry/source/server/server.py).
- [`src/hscaffold/extension/registry/source/exception/pack_source_errors.py`](../../../src/hscaffold/extension/registry/source/exception/pack_source_errors.py): three new errors (clash, content, layout).
- [`src/hscaffold/engine/managed/generation/scan/pack/pack.py`](../../../src/hscaffold/engine/managed/generation/scan/pack/pack.py): the scan and the questions of a pack.
- [`src/hscaffold/engine/managed/pack/pack.py`](../../../src/hscaffold/engine/managed/pack/pack.py) with the renders of skills, hooks and servers beside it, and [`src/hscaffold/engine/managed/render/render.py`](../../../src/hscaffold/engine/managed/render/render.py), lines [`128-231`](../../../src/hscaffold/engine/managed/render/render.py#L128-L231): the pinned packs read once and added to each adapter's files.
- [`src/hscaffold/module/lifecycle/upgrade/render/render.py`](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py), line [`194`](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L194), and [`src/hscaffold/module/lifecycle/upgrade/upgrade.py`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py), lines [`619-636`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L619-L636): the upgrade renders the packs and shows their lacks.
- [`src/hscaffold/extension/registry/README.md`](../../../src/hscaffold/extension/registry/README.md), [`src/hscaffold/engine/managed/README.md`](../../../src/hscaffold/engine/managed/README.md), [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) and [`docs/manual/f03-harness-lifecycle.md`](../../../docs/manual/f03-harness-lifecycle.md): the documentation of the feature.
- Tests: the contract tests on every adapter start at [`tests/contract/ai/content/test_hook.py:40`](../../../tests/contract/ai/content/test_hook.py#L40), and the other new tests mirror the source folders, as the table lists.

## 🧪 How to test it

From the repository root. The first command runs the contract tests of each kind on every adapter, the second the tests of the flow, the renders and the registry, the third the convention tests.

```bash
uv run pytest tests/contract/ai/content -n 2
uv run pytest tests/module/lifecycle/pack tests/engine/managed/pack tests/extension/registry/source -n 2
uv run pytest tests/convention -n 2
```

## 🧾 Evidence

The checks ran on the ticket's own changes merged onto `origin/develop`.

- [Onto develop](tests-evidences/onto-develop.txt): merged onto `05b1e8411198`.
- [pytest](tests-evidences/pytest.txt): 59644 passed, 85 skipped, 38 xfailed.
- [mypy](tests-evidences/mypy.txt): no issues in 9259 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): 104 files already formatted.
- [Ticket refs](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.
- [Verdict](tests-evidences/verdict.json): passed, full run. The structure check with open tickets was skipped because no other ticket was open.
- [Check times](tests-evidences/check-times.json) and [planner facts](tests-evidences/planner-facts.md): supporting records.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [TICKET.md](TICKET.md) and [`src/hscaffold/model/core/config/harness/pack/config.py`](../../../src/hscaffold/model/core/config/harness/pack/config.py) | Once T9.30 merges, record the `harness.yaml` pin in a ticket of its own, or in this one. Until then [TICKET.md](TICKET.md) should say that criterion 1 is met in the lock only. |
| [`src/hscaffold/engine/managed/pack/hook/hook.py`](../../../src/hscaffold/engine/managed/pack/hook/hook.py) and [`tests/contract/ai/content/test_hook.py`](../../../tests/contract/ai/content/test_hook.py) | Once the hook time-out keys of the other tools are documented ([`docs/technical/interfaces/ai-tool.md`](../../../docs/technical/interfaces/ai-tool.md) or their templates), fill in `SURFACES`, then make the contract test assert that the hook is written on those tools. |
| [`src/hscaffold/extension/registry/source/clash/clash.py`](../../../src/hscaffold/extension/registry/source/clash/clash.py) and [`tests/extension/registry/source/clash/test_clash.py`](../../../tests/extension/registry/source/clash/test_clash.py) | Catch the engine in any word of the command (shlex-split), and the `.exe` suffix, with tests for each form. |
| [`docs/manual/f03-harness-lifecycle.md`](../../../docs/manual/f03-harness-lifecycle.md) | Say that `--yes` confirms the write but never a finding. Say that in a terminal the question is asked instead of the refusal. Say "the name of the pack in an index of `packs.index`". |
| [`src/hscaffold/engine/managed/README.md`](../../../src/hscaffold/engine/managed/README.md) | Say that the merge happens when the file is written (`KeyManagedFile`), and that pack skills are rendered by `upgrade` only. |
| [`src/hscaffold/engine/managed/render/render.py`](../../../src/hscaffold/engine/managed/render/render.py) and [`tests/engine/managed/render/pack/test_pack.py`](../../../tests/engine/managed/render/pack/test_pack.py) | Refuse or report a skill name shared by two pinned packs, with a test. |
| [`src/hscaffold/extension/registry/source/content/document/document.py`](../../../src/hscaffold/extension/registry/source/content/document/document.py) | Add a `TestPackDocumentFile`, in a test module of its own in the `document` folder of the content tests, that covers a missing file, non-YAML, a non-mapping and an invalid model. |
| [`src/hscaffold/extension/registry/README.md`](../../../src/hscaffold/extension/registry/README.md) | Step 2 could also say that `PackContentFile.read` runs the layout check and the neutral check again on the checkout before it reads the files ([`src/hscaffold/extension/registry/source/content/content.py:97-98`](../../../src/hscaffold/extension/registry/source/content/content.py#L97-L98)). |

🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included

# 📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must find language packs and adapters through a registry fed by Python entry points, so that a package installed beside it, first-party or third-party, is found with no change to the engine.

## 💭 Why

[D3](../../../06-decisions/product/d3-language-packs.md) says a new language never changes the engine, and the adapters of [T3](../../../03-technical/t03-git-host-adapters/README.md), [T4](../../../03-technical/t04-project-management-adapters/README.md) and [T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md) must be added the same way. The first-party packs register through the same entry points, so the interface is proven on them ([U07](../../../01-users/personas/u07-adapter-contributor.md), [REQ-T02-01](../../../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)).

## ☑️ Acceptance criteria

1. Given a throw-away package that declares an entry point of a pack, when it is installed, then `hscaffold` lists the pack and the wizard offers it, with no change to the engine ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)).
2. Given a name that is asked for and not installed, when it is resolved, then the error names it and lists the installed ones for that kind.
3. Given two packages that register the same name for one kind, when the registry loads, then it fails and names both packages (Proposed).
4. Given an entry point that does not import or does not pass the interface check, when the registry loads, then that one is reported with its package and the others stay usable (Proposed).
5. Given a pack or an adapter whose interface version is not supported, when it is loaded, then it is refused with the versions it needs and the ones the engine speaks ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)).
6. Given a pack or an adapter, when it is first-party, then it registers through the same entry points as a third-party one, and the engine holds no list of names.

## 📊 Measure

Names the engine's code holds for packs and adapters: 0. Time to list the registry with the six first-party packs and adapters installed: under 1 second (Proposed).

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1](../../../02-functional/f01-project-setup/README.md) (the choices), [F3](../../../02-functional/f03-harness-lifecycle/README.md) (add or remove an adapter), [F2](../../../02-functional/f02-project-adoption/README.md), [T2](../../../03-technical/t02-language-packs/README.md), [T3](../../../03-technical/t03-git-host-adapters/README.md), [T4](../../../03-technical/t04-project-management-adapters/README.md), [T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

`tests/extension/registry/` installs a throw-away package into a temporary environment and loads it; the contract suites of `tests/contract/` run on every registered pack and adapter. Run on the three systems ([P0](../../../00-vision/roadmap/phases/01-p0-foundations.md), ticket T0.07).

## ❓ Open questions

None.

---

⬅️ [REQ-T01-04 Logs on stderr, a stable stdout for scripts](req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-06 The engine's code follows SimpleERP's AGENT.md](req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)

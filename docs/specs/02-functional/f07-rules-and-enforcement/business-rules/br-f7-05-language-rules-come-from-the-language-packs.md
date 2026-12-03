🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F7-05 Language rules come from the language packs

# 📏 BR-F7-05 Language rules come from the language packs

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## Statement

The rules of a language come from its language pack, and are written into the index, the pages, the registry and the instruction files only when that pack is chosen.

## Why

A Python rule in a TypeScript-only project is noise that costs bytes of every session ([BR-F7-02](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)) and cannot be enforced. A language is added by a pack, never by a change to the engine ([REQ-T02-01](../../../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), [D3](../../../06-decisions/product/d3-language-packs.md)). The Python pack ships the rules of SimpleERP's `AGENT.md` and their convention tests, so that they are proven on the engine itself ([D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)).

## Examples

| Project languages | Rules written | Enforcers registered |
| --- | --- | --- |
| Python | The Python pack's rules | Its convention tests ([UC-F7-03](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md)) |
| TypeScript | The TypeScript pack's rules | Its lint and test configuration |
| Python and TypeScript | Both sets, each limited to the folders of its language ([Q7](../../../07-questions/q7-several-language-packs-in-one-project.md)) | Both |
| A language added later | Its rules join the index at the next `upgrade` | Registered with them |
| A pack removed | Its rules, pages and enforcers leave together | |

## Applies to

[UC-F7-03](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), [UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md), [UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md); entities [E-F7-01](../../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) and [E-F7-02](../../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).

## Exceptions

A project may turn off a single pack rule in the overrides. Its page, entry and enforcer are removed together, and the choice is recorded in the configuration (Proposed).

## Configurable

Yes: the `languages` key decides which packs apply, and `rules.packs` turns pack rules on or off (Proposed).

## Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (several language packs in one project).

---

⬅️ [BR-F7-04 Rules are rendered for each AI coding tool](br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md) · ⬆️ [Up](README.md)

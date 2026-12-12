# Graph Report - conventions

## Corpus Check
- 64 files · ~9,859 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 470 nodes · 853 edges · 56 communities (4 shown, 52 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 69 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ConventionRule
- LogScanner
- LoggerArgumentScanner
- ExceptionShapeScanner
- RuleScanner
- DocstringCompletenessScanner
- EnumPlacementScanner
- PackAdapterImportScanner
- MessageLineScanner
- SiblingFolderScanner
- ImportGroupScanner
- BritishSpellingScanner
- RaiseLogScanner
- InternalHelperScanner
- LayerImportScanner
- ModuleLevelScanner
- UnionScanner
- AttributeDocstringScanner
- ImportPlacementScanner
- UnitNameScanner
- ClassPerFileScanner
- EntityFolderScanner
- AnyObjectScanner
- AsyncOrderScanner
- BannerNameScanner
- LoggerPassedScanner
- KebabFileScanner
- EncodingScanner
- RuleCatalog
- BannerShapeScanner
- DocstringSectionScanner
- ClassPerEntityScanner
- BuiltinGenericScanner
- UnannotatedScanner
- BannerOrderScanner
- ArgvScanner
- CommandLineLibraryScanner
- MissingDocstringScanner
- EnumFolderScanner
- EnumOrderScanner
- EnumTestScanner
- FutureImportScanner
- RunnableFactoryScanner
- RunnableScanner
- TaskNodeScanner
- ClassmethodScanner
- FolderLimitScanner
- EmDashScanner
- ExceptNameScanner
- PrintScanner
- PytestFileScanner

## God Nodes (most connected - your core abstractions)
1. `RuleScanner` - 73 edges
2. `RuleCatalog` - 63 edges
3. `ConventionRule` - 14 edges
4. `LogScanner` - 14 edges
5. `DocstringCompletenessScanner` - 9 edges
6. `SiblingFolderScanner` - 9 edges
7. `LoggerArgumentScanner` - 9 edges
8. `ExceptionShapeScanner` - 8 edges
9. `ImportGroupScanner` - 8 edges
10. `PackAdapterImportScanner` - 8 edges

## Surprising Connections (you probably didn't know these)
- `ConventionRule` --uses--> `RuleScanner`  [INFERRED]
  catalog/convention_rule.py → base/rule.py
- `RuleCatalog` --uses--> `AnyObjectScanner`  [INFERRED]
  catalog/rule_catalog.py → scanners/annotations/any_object.py
- `RuleCatalog` --uses--> `BuiltinGenericScanner`  [INFERRED]
  catalog/rule_catalog.py → scanners/annotations/builtin_generic.py
- `RuleCatalog` --uses--> `UnannotatedScanner`  [INFERRED]
  catalog/rule_catalog.py → scanners/annotations/unannotated.py
- `RuleCatalog` --uses--> `UnionScanner`  [INFERRED]
  catalog/rule_catalog.py → scanners/annotations/union.py

## Import Cycles
- None detected.

## Communities (56 total, 52 thin omitted)

### Community 2 - "ConventionRule"
Cohesion: 0.07
Nodes (6): FixtureTree, ConventionRule, TestAgentMd, TestBrokenFixtures, TestNewPackage, TestRepositoryConventions

### Community 3 - "LogScanner"
Cohesion: 0.11
Nodes (3): LazyLogScanner, LogScanner, SilentFunctionScanner

### Community 5 - "ExceptionShapeScanner"
Cohesion: 0.16
Nodes (3): ExceptionExportScanner, ExceptionNameScanner, ExceptionShapeScanner

### Community 9 - "EnumPlacementScanner"
Cohesion: 0.22
Nodes (3): EnumPlacementScanner, EnumUniqueScanner, KebabValueScanner

## Knowledge Gaps
- **52 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleCatalog` connect `RuleCatalog` to `rule_catalog.py`, `ConventionRule`, `LogScanner`, `LoggerArgumentScanner`, `ExceptionShapeScanner`, `DocstringCompletenessScanner`, `EnumPlacementScanner`, `PackAdapterImportScanner`, `MessageLineScanner`, `SiblingFolderScanner`, `ImportGroupScanner`, `BritishSpellingScanner`, `RaiseLogScanner`, `InternalHelperScanner`, `LayerImportScanner`, `ModuleLevelScanner`, `UnionScanner`, `AttributeDocstringScanner`, `ImportPlacementScanner`, `UnitNameScanner`, `ClassPerFileScanner`, `EntityFolderScanner`, `AnyObjectScanner`, `AsyncOrderScanner`, `BannerNameScanner`, `LoggerPassedScanner`, `KebabFileScanner`, `EncodingScanner`, `BannerShapeScanner`, `DocstringSectionScanner`, `ClassPerEntityScanner`, `BuiltinGenericScanner`, `UnannotatedScanner`, `BannerOrderScanner`, `ArgvScanner`, `CommandLineLibraryScanner`, `MissingDocstringScanner`, `EnumFolderScanner`, `EnumOrderScanner`, `EnumTestScanner`, `FutureImportScanner`, `RunnableFactoryScanner`, `RunnableScanner`, `TaskNodeScanner`, `ClassmethodScanner`, `FolderLimitScanner`, `EmDashScanner`, `ExceptNameScanner`, `PrintScanner`, `PytestFileScanner`?**
  _High betweenness centrality (0.456) - this node is a cross-community bridge._
- **Are the 59 inferred relationships involving `RuleCatalog` (e.g. with `ConventionRule` and `AnyObjectScanner`) actually correct?**
  _`RuleCatalog` has 59 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.08484848484848485 - nodes in this community are weakly interconnected._
- **Why does `RuleScanner` connect `RuleScanner` to `ConventionRule`, `LogScanner`, `LoggerArgumentScanner`, `ExceptionShapeScanner`, `rule.py`, `DocstringCompletenessScanner`, `EnumPlacementScanner`, `PackAdapterImportScanner`, `MessageLineScanner`, `SiblingFolderScanner`, `ImportGroupScanner`, `BritishSpellingScanner`, `InternalHelperScanner`, `LayerImportScanner`, `ModuleLevelScanner`, `UnionScanner`, `AttributeDocstringScanner`, `ImportPlacementScanner`, `UnitNameScanner`, `ClassPerFileScanner`, `EntityFolderScanner`, `AnyObjectScanner`, `AsyncOrderScanner`, `BannerNameScanner`, `LoggerPassedScanner`, `KebabFileScanner`, `EncodingScanner`, `ClassDef`, `BannerShapeScanner`, `DocstringSectionScanner`, `ClassPerEntityScanner`, `BuiltinGenericScanner`, `UnannotatedScanner`, `BannerOrderScanner`, `ArgvScanner`, `CommandLineLibraryScanner`, `MissingDocstringScanner`, `EnumFolderScanner`, `EnumOrderScanner`, `EnumTestScanner`, `FutureImportScanner`, `RunnableFactoryScanner`, `RunnableScanner`, `TaskNodeScanner`, `ClassmethodScanner`, `FolderLimitScanner`, `EmDashScanner`, `ExceptNameScanner`, `PrintScanner`, `PytestFileScanner`, `.breaches`?**
  _High betweenness centrality (0.318) - this node is a cross-community bridge._
- **Should `rule_catalog.py` be split into smaller, more focused modules?**
  _Cohesion score 0.038461538461538464 - nodes in this community are weakly interconnected._
- **Why does `LogScanner` connect `LogScanner` to `LoggerArgumentScanner`, `RuleScanner`, `RaiseLogScanner`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Should `ConventionRule` be split into smaller, more focused modules?**
  _Cohesion score 0.06970128022759602 - nodes in this community are weakly interconnected._
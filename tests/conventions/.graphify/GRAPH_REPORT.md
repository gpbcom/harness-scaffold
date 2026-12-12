# Graph Report - conventions

## Corpus Check
- 64 files · ~9,834 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 471 nodes · 847 edges · 58 communities (3 shown, 55 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 61 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- ConventionRule
- LogScanner
- LoggerArgumentScanner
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
- ExceptionShapeScanner
- LayerImportScanner
- EntityFolderScanner
- ModuleLevelScanner
- UnionScanner
- AttributeDocstringScanner
- ImportPlacementScanner
- UnitNameScanner
- ClassPerFileScanner
- AnyObjectScanner
- AsyncOrderScanner
- BannerNameScanner
- ExceptionExportScanner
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
- ExceptionNameScanner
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
2. `RuleCatalog` - 60 edges
3. `LogScanner` - 14 edges
4. `ConventionRule` - 10 edges
5. `DocstringCompletenessScanner` - 9 edges
6. `SiblingFolderScanner` - 9 edges
7. `LoggerArgumentScanner` - 9 edges
8. `ImportGroupScanner` - 8 edges
9. `PackAdapterImportScanner` - 8 edges
10. `EntityFolderScanner` - 8 edges

## Surprising Connections (you probably didn't know these)
- `ConventionRule` --uses--> `RuleScanner`  [INFERRED]
  catalog/rule.py → base/rule.py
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

## Communities (58 total, 55 thin omitted)

### Community 2 - "ConventionRule"
Cohesion: 0.07
Nodes (6): FixtureTree, ConventionRule, TestAgentMd, TestBrokenFixtures, TestNewPackage, TestRepositoryConventions

### Community 3 - "LogScanner"
Cohesion: 0.11
Nodes (3): LazyLogScanner, LogScanner, SilentFunctionScanner

### Community 8 - "EnumPlacementScanner"
Cohesion: 0.22
Nodes (3): EnumPlacementScanner, EnumUniqueScanner, KebabValueScanner

## Knowledge Gaps
- **55 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RuleCatalog` connect `RuleCatalog` to `rule_catalog.py`, `ConventionRule`, `LogScanner`, `LoggerArgumentScanner`, `DocstringCompletenessScanner`, `EnumPlacementScanner`, `PackAdapterImportScanner`, `MessageLineScanner`, `SiblingFolderScanner`, `ImportGroupScanner`, `BritishSpellingScanner`, `RaiseLogScanner`, `InternalHelperScanner`, `LayerImportScanner`, `EntityFolderScanner`, `ModuleLevelScanner`, `UnionScanner`, `AttributeDocstringScanner`, `ImportPlacementScanner`, `UnitNameScanner`, `ClassPerFileScanner`, `AnyObjectScanner`, `AsyncOrderScanner`, `BannerNameScanner`, `ExceptionExportScanner`, `LoggerPassedScanner`, `KebabFileScanner`, `EncodingScanner`, `BannerShapeScanner`, `DocstringSectionScanner`, `ClassPerEntityScanner`, `BuiltinGenericScanner`, `UnannotatedScanner`, `BannerOrderScanner`, `ArgvScanner`, `CommandLineLibraryScanner`, `MissingDocstringScanner`, `EnumFolderScanner`, `EnumOrderScanner`, `EnumTestScanner`, `FutureImportScanner`, `RunnableFactoryScanner`, `RunnableScanner`, `TaskNodeScanner`, `ClassmethodScanner`, `FolderLimitScanner`, `EmDashScanner`, `ExceptNameScanner`, `PrintScanner`, `PytestFileScanner`?**
  _High betweenness centrality (0.426) - this node is a cross-community bridge._
- **Are the 56 inferred relationships involving `RuleCatalog` (e.g. with `AnyObjectScanner` and `BuiltinGenericScanner`) actually correct?**
  _`RuleCatalog` has 56 INFERRED edges - model-reasoned connections that need verification._
- **Should `typing` be split into smaller, more focused modules?**
  _Cohesion score 0.08484848484848485 - nodes in this community are weakly interconnected._
- **Why does `RuleScanner` connect `RuleScanner` to `ConventionRule`, `LogScanner`, `LoggerArgumentScanner`, `base/rule.py`, `DocstringCompletenessScanner`, `EnumPlacementScanner`, `PackAdapterImportScanner`, `MessageLineScanner`, `SiblingFolderScanner`, `ImportGroupScanner`, `BritishSpellingScanner`, `InternalHelperScanner`, `ExceptionShapeScanner`, `LayerImportScanner`, `EntityFolderScanner`, `ModuleLevelScanner`, `UnionScanner`, `AttributeDocstringScanner`, `ImportPlacementScanner`, `UnitNameScanner`, `ClassPerFileScanner`, `AnyObjectScanner`, `AsyncOrderScanner`, `BannerNameScanner`, `ExceptionExportScanner`, `LoggerPassedScanner`, `KebabFileScanner`, `EncodingScanner`, `ClassDef`, `BannerShapeScanner`, `DocstringSectionScanner`, `ClassPerEntityScanner`, `BuiltinGenericScanner`, `UnannotatedScanner`, `BannerOrderScanner`, `ArgvScanner`, `CommandLineLibraryScanner`, `MissingDocstringScanner`, `EnumFolderScanner`, `EnumOrderScanner`, `EnumTestScanner`, `ExceptionNameScanner`, `FutureImportScanner`, `RunnableFactoryScanner`, `RunnableScanner`, `TaskNodeScanner`, `ClassmethodScanner`, `FolderLimitScanner`, `EmDashScanner`, `ExceptNameScanner`, `PrintScanner`, `PytestFileScanner`, `.breaches`?**
  _High betweenness centrality (0.341) - this node is a cross-community bridge._
- **Should `rule_catalog.py` be split into smaller, more focused modules?**
  _Cohesion score 0.038461538461538464 - nodes in this community are weakly interconnected._
- **Why does `LogScanner` connect `LogScanner` to `LoggerArgumentScanner`, `RuleScanner`, `RaiseLogScanner`?**
  _High betweenness centrality (0.062) - this node is a cross-community bridge._
- **Should `ConventionRule` be split into smaller, more focused modules?**
  _Cohesion score 0.06543385490753911 - nodes in this community are weakly interconnected._
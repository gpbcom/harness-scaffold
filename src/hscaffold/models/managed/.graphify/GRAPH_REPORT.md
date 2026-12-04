# Graph Report - managed

## Corpus Check
- 22 files · ~2,721 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 167 nodes · 213 edges · 23 communities (4 shown, 19 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Manifest
- ManagedFile
- SEInvalidManifestException
- SEInvalidManagedFileException
- Template
- SEInvalidRenderedFileException
- RenderedFile
- ManifestEntry
- SEInvalidTemplateException
- ManagedFileKind
- SEInvalidManifestEntryException

## God Nodes (most connected - your core abstractions)
1. `ManagedFile` - 12 edges
2. `Manifest` - 12 edges
3. `SEInvalidManagedFileException` - 9 edges
4. `SEInvalidManifestException` - 9 edges
5. `ManagedFileKind` - 6 edges
6. `ManifestEntry` - 6 edges
7. `SEInvalidRenderedFileException` - 6 edges
8. `RenderedFile` - 6 edges
9. `SEInvalidTemplateException` - 6 edges
10. `Template` - 6 edges

## Surprising Connections (you probably didn't know these)
- `ManagedFile` --uses--> `ManagedFileKind`  [INFERRED]
  managed_files/managed_file.py → enums.py
- `Manifest` --uses--> `ManifestEntry`  [INFERRED]
  manifests/manifest.py → manifest_entries/manifest_entry.py
- `SEInvalidManifestEntryException` --inherits--> `SEInvalidManagedFileException`  [EXTRACTED]
  manifest_entries/exceptions/manifest_entry_exceptions.py → managed_files/exceptions/managed_file_exceptions.py
- `ManifestEntry` --inherits--> `ManagedFile`  [EXTRACTED]
  manifest_entries/manifest_entry.py → managed_files/managed_file.py

## Import Cycles
- None detected.

## Communities (23 total, 19 thin omitted)

### Community 3 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 4 - "SEInvalidManagedFileException"
Cohesion: 0.20
Nodes (6): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool

### Community 6 - "SEInvalidRenderedFileException"
Cohesion: 0.24
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 9 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

## Knowledge Gaps
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SEInvalidManifestEntryException` connect `SEInvalidManifestEntryException` to `SEInvalidManagedFileException`?**
  _High betweenness centrality (0.376) - this node is a cross-community bridge._
- **Should `managed_file.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14705882352941177 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidManagedFileException` connect `SEInvalidManagedFileException` to `SEInvalidManifestEntryException`?**
  _High betweenness centrality (0.374) - this node is a cross-community bridge._
- **Why does `ManagedFile` connect `ManagedFile` to `ManifestEntry`, `managed_file.py`, `ManagedFileKind`?**
  _High betweenness centrality (0.297) - this node is a cross-community bridge._
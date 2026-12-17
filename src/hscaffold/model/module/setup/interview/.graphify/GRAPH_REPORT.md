# Graph Report - interview

## Corpus Check
- 73 files · ~13,941 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 716 nodes · 1008 edges · 67 communities (17 shown, 50 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 14 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewQuestion
- InterviewTopic
- InterviewAnswer
- InterviewModel
- SEInvalidInterviewAnswerException
- hscaffold_core_exception
- InterviewRecord
- SEInvalidInterviewQuestionException
- SEInvalidInterviewRecordException
- TopicQuestion
- SEInvalidInterviewTopicException
- SEInvalidTopicException
- Topic
- CoverageRow
- SEInvalidTopicQuestionException
- SEInvalidCoverageRowException
- SEInvalidProjectFactsException
- ProjectFacts
- SEInvalidQuestionOptionException
- Catalog
- SEInvalidFragmentTopicException
- TopicOption
- ScanFinding
- ScanMarker
- SEInvalidScanFindingException
- SEInvalidScanMarkerException
- TopicCondition
- SEInvalidTopicOptionException
- PageKind

## God Nodes (most connected - your core abstractions)
1. `InterviewAnswer` - 22 edges
2. `InterviewRecord` - 22 edges
3. `SEInvalidInterviewAnswerException` - 19 edges
4. `Topic` - 17 edges
5. `InterviewQuestion` - 16 edges
6. `InterviewTopic` - 16 edges
7. `SEInvalidInterviewQuestionException` - 15 edges
8. `TopicQuestion` - 14 edges
9. `SEInvalidInterviewRecordException` - 13 edges
10. `TopicCondition` - 13 edges

## Surprising Connections (you probably didn't know these)
- `InterviewRecord` --uses--> `InterviewAnswer`  [INFERRED]
  record/record.py → answer/answer.py
- `InterviewTopic` --uses--> `InterviewAnswer`  [INFERRED]
  record/topic/topic.py → answer/answer.py
- `InterviewRecord` --uses--> `AnswerState`  [INFERRED]
  record/record.py → answer/enums.py
- `Catalog` --uses--> `TopicCondition`  [INFERRED]
  catalog/catalog.py → topic/condition/condition.py
- `CoverageRow` --uses--> `TopicCondition`  [INFERRED]
  coverage/row/row.py → topic/condition/condition.py

## Import Cycles
- None detected.

## Communities (67 total, 50 thin omitted)

### Community 2 - "InterviewTopic"
Cohesion: 0.06
Nodes (4): RecordStatus, InterviewPart, TopicState, InterviewTopic

### Community 4 - "InterviewModel"
Cohesion: 0.06
Nodes (4): Coverage, Fragment, FragmentTopic, InterviewModel

### Community 5 - "SEInvalidInterviewAnswerException"
Cohesion: 0.08
Nodes (17): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidHistory, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy (+9 more)

### Community 6 - "hscaffold_core_exception"
Cohesion: 0.08
Nodes (13): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException, SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst (+5 more)

### Community 8 - "SEInvalidInterviewQuestionException"
Cohesion: 0.10
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 9 - "SEInvalidInterviewRecordException"
Cohesion: 0.12
Nodes (11): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy, SEInterviewRecordInvalidConfirmedOn, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted (+3 more)

### Community 11 - "SEInvalidInterviewTopicException"
Cohesion: 0.13
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 12 - "SEInvalidTopicException"
Cohesion: 0.14
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 15 - "SEInvalidTopicQuestionException"
Cohesion: 0.17
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 16 - "SEInvalidCoverageRowException"
Cohesion: 0.20
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 17 - "SEInvalidProjectFactsException"
Cohesion: 0.20
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 19 - "SEInvalidQuestionOptionException"
Cohesion: 0.20
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 21 - "SEInvalidFragmentTopicException"
Cohesion: 0.23
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 25 - "SEInvalidScanFindingException"
Cohesion: 0.27
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 26 - "SEInvalidScanMarkerException"
Cohesion: 0.27
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 28 - "SEInvalidTopicOptionException"
Cohesion: 0.27
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 29 - "PageKind"
Cohesion: 0.33
Nodes (3): PageKind, TopicGroup, TopicPart

## Knowledge Gaps
- **50 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InterviewAnswer` connect `InterviewAnswer` to `pydantic`, `InterviewTopic`, `InterviewRecord`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `InterviewAnswer` (e.g. with `AnswerState` and `InterviewRecord`) actually correct?**
  _`InterviewAnswer` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `pydantic` be split into smaller, more focused modules?**
  _Cohesion score 0.07058823529411765 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecord` connect `InterviewRecord` to `pydantic`, `InterviewTopic`, `InterviewAnswer`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `InterviewRecord` (e.g. with `InterviewAnswer` and `AnswerState`) actually correct?**
  _`InterviewRecord` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `InterviewQuestion` be split into smaller, more focused modules?**
  _Cohesion score 0.0666049953746531 - nodes in this community are weakly interconnected._
- **Why does `Topic` connect `Topic` to `pydantic`, `InterviewModel`, `TopicQuestion`, `Catalog`, `TopicCondition`, `.validate_topic`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
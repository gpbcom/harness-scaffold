# Graph Report - interviews

## Corpus Check
- 32 files · ~6,993 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 354 nodes · 494 edges · 30 communities (7 shown, 23 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- InterviewAnswer
- SEInvalidInterviewAnswerException
- SEInvalidInterviewQuestionException
- InterviewQuestion
- InterviewTopic
- InterviewRecord
- SEInvalidInterviewTopicException
- hscaffold_exceptions
- QuestionOption
- SEInvalidInterviewRecordException
- InterviewPart
- SEInvalidQuestionOptionException
- ScanFinding
- ScanMarker

## God Nodes (most connected - your core abstractions)
1. `InterviewAnswer` - 20 edges
2. `SEInvalidInterviewAnswerException` - 18 edges
3. `InterviewRecord` - 18 edges
4. `InterviewQuestion` - 16 edges
5. `InterviewTopic` - 16 edges
6. `SEInvalidInterviewQuestionException` - 15 edges
7. `QuestionOption` - 12 edges
8. `SEInvalidInterviewTopicException` - 12 edges
9. `SEInvalidInterviewRecordException` - 10 edges
10. `SEInvalidQuestionOptionException` - 8 edges

## Surprising Connections (you probably didn't know these)
- `InterviewRecord` --uses--> `InterviewAnswer`  [INFERRED]
  records/record.py → answers/answer.py
- `InterviewTopic` --uses--> `InterviewAnswer`  [INFERRED]
  topics/topic.py → answers/answer.py
- `InterviewRecord` --uses--> `AnswerState`  [INFERRED]
  records/record.py → answers/enums.py
- `InterviewRecord` --uses--> `InterviewTopic`  [INFERRED]
  records/record.py → topics/topic.py
- `InterviewQuestion` --uses--> `QuestionOption`  [INFERRED]
  questions/question.py → questions/options/question_option.py

## Import Cycles
- None detected.

## Communities (30 total, 23 thin omitted)

### Community 1 - "SEInvalidInterviewAnswerException"
Cohesion: 0.09
Nodes (16): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy, SEInterviewAnswerInvalidQuestion (+8 more)

### Community 2 - "SEInvalidInterviewQuestionException"
Cohesion: 0.10
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 7 - "SEInvalidInterviewTopicException"
Cohesion: 0.13
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 8 - "hscaffold_exceptions"
Cohesion: 0.12
Nodes (8): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue, SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 10 - "SEInvalidInterviewRecordException"
Cohesion: 0.16
Nodes (8): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted, SEInterviewRecordInvalidStatus, SEInterviewRecordInvalidTopics, SEInvalidInterviewRecordException

### Community 11 - "InterviewPart"
Cohesion: 0.16
Nodes (3): RecordStatus, InterviewPart, TopicState

### Community 12 - "SEInvalidQuestionOptionException"
Cohesion: 0.20
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

## Knowledge Gaps
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `InterviewAnswer` connect `InterviewAnswer` to `InterviewTopic`, `InterviewRecord`, `record.py`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `InterviewAnswer` (e.g. with `AnswerState` and `InterviewRecord`) actually correct?**
  _`InterviewAnswer` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `InterviewAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.08558558558558559 - nodes in this community are weakly interconnected._
- **Why does `InterviewRecord` connect `InterviewRecord` to `InterviewAnswer`, `InterviewTopic`, `record.py`?**
  _High betweenness centrality (0.088) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `InterviewRecord` (e.g. with `InterviewAnswer` and `AnswerState`) actually correct?**
  _`InterviewRecord` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `SEInvalidInterviewAnswerException` be split into smaller, more focused modules?**
  _Cohesion score 0.0855614973262032 - nodes in this community are weakly interconnected._
- **Why does `InterviewTopic` connect `InterviewTopic` to `InterviewAnswer`, `InterviewRecord`, `record.py`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
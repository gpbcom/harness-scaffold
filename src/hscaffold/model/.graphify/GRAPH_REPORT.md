# Graph Report - model

## Corpus Check
- 576 files · ~81,256 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4440 nodes · 5992 edges · 567 communities (136 shown, 431 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 43 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- SafetyScanFinding
- RunJournal
- AgentResult
- InterviewQuestion
- SetupSummary
- Diagnostic
- ChangePreview
- RegistryEntry
- SEInvalidInterviewAnswerException
- LanguageChoice
- InterviewAnswer
- DriftFinding
- SEInvalidBoardItemException
- BoardItem
- SEInvalidInterviewQuestionException
- InterviewTopic
- AgentRequest
- CredentialToken
- Handoff
- CreditGrant
- SEInvalidInterviewRecordException
- SEInvalidRunSnapshotException
- GitConfig
- HarnessConfig
- PullRequest
- TopicQuestion
- Topic
- PlanTask
- RuleEntry
- SEInvalidPullRequestException
- InterviewRecord
- SEInvalidInterviewTopicException
- IntegrationResult
- SEInvalidPlanTaskException
- SEInvalidJournalTaskException
- SetupStep
- RunSnapshot
- SpecTemplate
- SEInvalidTopicException
- SEInvalidHandoffException
- SEProjectToolError
- SEInvalidSetupStepException
- CreditBudget
- CreditWait
- Catalog
- CoverageRow
- SEInvalidManagedFileException
- ManagedFile
- ProgressAgentLine
- RuleReport
- FixedCommandResult
- SEGitHostError
- SEInvalidChangePreviewException
- Override
- SEInvalidIntegrationResultException
- SEInvalidProgressAgentLineException
- SEInvalidAgentResultException
- SetupState
- SEInvalidGitConfigException
- enum
- BranchProtection
- CheckResult
- PackOwnership
- TicketState
- RuleFinding
- RulePage
- adapter_errors.py
- SEInvalidHarnessConfigException
- LanguageConfig
- CreditHold
- SEInvalidBranchProtectionException
- SEInvalidTopicQuestionException
- SEInvalidManifestException
- OverrideReport
- GitRefusal
- Worktree
- SEInvalidColumnMappingException
- ColumnMapping
- MachineReading
- SEInvalidRegistryEntryException
- SEInvalidRuleReportException
- SEInvalidAgentRequestException
- SEInvalidRunJournalException
- SEInvalidSetupStateException
- SEInvalidSetupSummaryException
- SEInvalidSpecTemplateException
- FileSpec
- PackDescription
- Manifest
- ProgressReport
- EnforcementRegistry
- ToolAvailability
- SEInvalidFileSpecException
- ScopeSpec
- RulesConfig
- SEInvalidCreditGrantException
- SEInvalidCreditWaitException
- CheckRun
- SEInvalidCatalogException
- SEInvalidCoverageRowException
- SEInvalidProjectFactsException
- ProjectFacts
- SEInvalidQuestionOptionException
- SEInvalidPackDescriptionException
- SEInvalidDoctorCheckException
- SEInvalidDiagnosticException
- SEInvalidSafetyScanFindingException
- SEInvalidWorktreeException
- SEInvalidItemLinkException
- ItemLink
- PmModel
- SEInvalidRuleEntryException
- SEInvalidRuleFindingException
- SEInvalidRulePageException
- AdapterDescription
- HeadlessCommand
- SEInvalidRulesConfigException
- GitAccess
- Degradation
- git/enums.py
- WorkflowRun
- hscaffold_exception
- RenderedFile
- InterviewModel
- FragmentTopic
- CiStep
- CodeItem
- PackSetting
- ToolchainCommand
- GapChange
- SEInvalidToolAvailabilityException
- SEInvalidAdapterDescriptionException
- SEInvalidHeadlessCommandException
- SEInvalidScopeSpecException
- OrchestratorConfig
- Approval
- SEInvalidDegradationException
- SEInvalidCheckRunException
- SEInvalidWorkflowRunException
- SEInvalidFragmentTopicException
- TopicOption
- SEInvalidCiStepException
- SEInvalidCodeItemException
- language_pack_errors.py
- SEInvalidPackSettingException
- SEInvalidToolchainCommandException
- ScopeRoots
- SEInvalidOverrideReportException
- SEInvalidSafetyScanPatternException
- Template
- AccessCheck
- Degradation
- SEInvalidDegradationException
- SEInvalidFiledIssueException
- FiledIssue
- SEInvalidMachineReadingException
- SEInvalidProgressReportException
- SEInvalidGapChangeException
- SEInvalidCheckResultException
- SEInvalidSummaryFileGroupException
- SEInvalidOrchestratorConfigException
- GitAccount
- GitHostDescription
- PipelineFile
- Coverage
- ScanFinding
- ScanMarker
- TopicCondition
- PackRule
- SkeletonFile
- Enforcer
- EnforcerKind
- SEInvalidLackException
- ProjectManagementConfig
- SEInvalidCredentialTokenException
- SEInvalidCreditHoldException
- SEInvalidFixedCommandResultException
- SEInvalidGitAccessException
- SEInvalidGitAccountException
- SEInvalidGitHostDescriptionException
- SEInvalidPipelineFileException
- SEInvalidCoverageException
- SEInvalidScanFindingException
- SEInvalidScanMarkerException
- SEInvalidTopicOptionException
- SEInvalidPackRuleException
- SEInvalidSkeletonFileException
- SEInvalidFileChangeException
- SEInvalidDriftFindingException
- ManifestEntry
- SEInvalidOverrideException
- SEInvalidRenderedFileException
- SEInvalidTemplateException
- SEInvalidGitRefusalException
- SEInvalidAccessCheckException
- ToolDescription
- SEInvalidToolDescriptionException
- SEInvalidProjectBoardException
- ToolAccount
- SEInvalidToolAccountException
- SEInvalidRegistryContractException
- SEInvalidEnforcerException
- SEInvalidAgentOutputException
- SEInvalidLanguageChoiceException
- SEInvalidSummaryClashException
- SEInvalidWizardAnswersException
- HarnessSection
- SEInvalidLanguageConfigException
- SEInvalidProjectManagementConfigException
- GitBranch
- GitIssue
- PageKind
- PackRecognition
- SetupStepState
- summary/enums.py
- ProjectConfig
- SEInvalidCreditBudgetException
- SEInvalidCreditPolicyException
- SEInvalidCreditShareException
- SEInvalidApprovalException
- SEInvalidGitBranchException
- SEInvalidGitIssueException
- SEInvalidFragmentException
- SEInvalidPackRecognitionException
- SEInvalidScopeRootsException
- SEInvalidPackOwnershipException
- SEInvalidSafetyScanQuestionException
- AdapterCapability
- AiToolScope
- SEInvalidAiToolConfigException
- hscaffold_model_config_harness_config_exception
- ModulesConfig
- SEInvalidProjectConfigException
- InterviewPart
- CostClass
- GitHost
- CreditWaitReason
- AnswerState
- RecordStatus
- RelativePath
- ManagedFileKind
- AgentLineState
- SpecTemplateKind

## God Nodes (most connected - your core abstractions)
1. `SetupStep` - 25 edges
2. `InterviewAnswer` - 21 edges
3. `InterviewRecord` - 21 edges
4. `SEInvalidInterviewAnswerException` - 19 edges
5. `SEInvalidHarnessConfigException` - 17 edges
6. `Topic` - 17 edges
7. `InterviewQuestion` - 16 edges
8. `InterviewTopic` - 16 edges
9. `SEInvalidBoardItemException` - 16 edges
10. `BoardItem` - 16 edges

## Surprising Connections (you probably didn't know these)
- `AgentResult` --uses--> `Lack`  [INFERRED]
  run/agent/result/result.py → ai/lack/lack.py
- `WizardAnswers` --uses--> `AiToolConfig`  [INFERRED]
  setup/wizard/answer/answers.py → config/ai/tool/config.py
- `CreditBudget` --inherits--> `HarnessSection`  [EXTRACTED]
  credit/budget/budget.py → config/harness_section.py
- `AdapterDescription` --uses--> `AdapterCapability`  [INFERRED]
  ai/description/description.py → ai/enums.py
- `Lack` --uses--> `AdapterCapability`  [INFERRED]
  ai/lack/lack.py → ai/enums.py

## Import Cycles
- None detected.

## Communities (567 total, 431 thin omitted)

### Community 0 - "SafetyScanFinding"
Cohesion: 0.06
Nodes (5): SafetyScanAnswer, SafetyScanKind, SafetyScanFinding, SafetyScanPattern, SafetyScanQuestion

### Community 1 - "RunJournal"
Cohesion: 0.06
Nodes (3): JournalTaskState, RunJournal, JournalTask

### Community 2 - "AgentResult"
Cohesion: 0.06
Nodes (3): Lack, AgentOutput, AgentResult

### Community 4 - "SetupSummary"
Cohesion: 0.06
Nodes (3): SummaryClash, SummaryFileGroup, SetupSummary

### Community 5 - "Diagnostic"
Cohesion: 0.06
Nodes (4): DoctorCheck, CheckSection, CheckStatus, Diagnostic

### Community 6 - "ChangePreview"
Cohesion: 0.07
Nodes (3): FileChange, ChangeKind, ChangePreview

### Community 7 - "RegistryEntry"
Cohesion: 0.08
Nodes (3): RegistryContract, RegistryEntry, RegistryKind

### Community 9 - "SEInvalidInterviewAnswerException"
Cohesion: 0.08
Nodes (17): SEInterviewAnswerInvalidAnswer, SEInterviewAnswerInvalidGivenBy, SEInterviewAnswerInvalidHarnessKey, SEInterviewAnswerInvalidHistory, SEInterviewAnswerInvalidId, SEInterviewAnswerInvalidOn, SEInterviewAnswerInvalidOption, SEInterviewAnswerInvalidProposedBy (+9 more)

### Community 10 - "LanguageChoice"
Cohesion: 0.08
Nodes (3): AiToolConfig, LanguageChoice, WizardAnswers

### Community 13 - "DriftFinding"
Cohesion: 0.09
Nodes (3): DriftState, DriftFinding, DriftReport

### Community 14 - "SEInvalidBoardItemException"
Cohesion: 0.10
Nodes (14): SEBoardItemInvalidAssignee, SEBoardItemInvalidBlockedBy, SEBoardItemInvalidClosed, SEBoardItemInvalidColumn, SEBoardItemInvalidKind, SEBoardItemInvalidLabels, SEBoardItemInvalidMilestone, SEBoardItemInvalidParent (+6 more)

### Community 17 - "SEInvalidInterviewQuestionException"
Cohesion: 0.10
Nodes (13): SEInterviewQuestionDuplicateOption, SEInterviewQuestionInvalidHarnessKey, SEInterviewQuestionInvalidId, SEInterviewQuestionInvalidOptions, SEInterviewQuestionInvalidPart, SEInterviewQuestionInvalidPosition, SEInterviewQuestionInvalidText, SEInterviewQuestionInvalidTopicId (+5 more)

### Community 19 - "AgentRequest"
Cohesion: 0.12
Nodes (5): AgentKind, AgentStatus, AgentTier, AgentTool, AgentRequest

### Community 20 - "CredentialToken"
Cohesion: 0.09
Nodes (3): CredentialName, CredentialSource, CredentialToken

### Community 24 - "SEInvalidInterviewRecordException"
Cohesion: 0.12
Nodes (11): SEInterviewRecordDuplicateTopic, SEInterviewRecordInvalidAiTool, SEInterviewRecordInvalidCatalogueVersion, SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy, SEInterviewRecordInvalidConfirmedOn, SEInterviewRecordInvalidProjectName, SEInterviewRecordInvalidStarted (+3 more)

### Community 25 - "SEInvalidRunSnapshotException"
Cohesion: 0.12
Nodes (11): SEInvalidRunSnapshotException, SERunSnapshotIntegratedAboveTasks, SERunSnapshotInvalidAgents, SERunSnapshotInvalidElapsed, SERunSnapshotInvalidIntegrated, SERunSnapshotInvalidTasks, SERunSnapshotInvalidTicketId, SERunSnapshotInvalidTitle (+3 more)

### Community 34 - "SEInvalidPullRequestException"
Cohesion: 0.13
Nodes (10): SEInvalidPullRequestException, SEPullRequestInvalidAddress, SEPullRequestInvalidApprovals, SEPullRequestInvalidBase, SEPullRequestInvalidChecks, SEPullRequestInvalidDraft, SEPullRequestInvalidHead, SEPullRequestInvalidLabels (+2 more)

### Community 36 - "SEInvalidInterviewTopicException"
Cohesion: 0.13
Nodes (10): SEInterviewTopicDuplicateAnswer, SEInterviewTopicForeignAnswer, SEInterviewTopicInvalidAnswers, SEInterviewTopicInvalidId, SEInterviewTopicInvalidPart, SEInterviewTopicInvalidReason, SEInterviewTopicInvalidState, SEInterviewTopicInvalidTitle (+2 more)

### Community 38 - "SEInvalidPlanTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidPlanTaskException, SEPlanTaskInvalidAgent, SEPlanTaskInvalidBrief, SEPlanTaskInvalidCovers, SEPlanTaskInvalidDependsOn, SEPlanTaskInvalidDoneWhen, SEPlanTaskInvalidFiles, SEPlanTaskInvalidId (+2 more)

### Community 39 - "SEInvalidJournalTaskException"
Cohesion: 0.13
Nodes (10): SEInvalidJournalTaskException, SEJournalTaskEndedBeforeStarted, SEJournalTaskInvalidDigest, SEJournalTaskInvalidEnded, SEJournalTaskInvalidHandoff, SEJournalTaskInvalidId, SEJournalTaskInvalidStarted, SEJournalTaskInvalidState (+2 more)

### Community 45 - "SEInvalidTopicException"
Cohesion: 0.14
Nodes (9): SEInvalidTopicException, SETopicInvalidBecomes, SETopicInvalidCondition, SETopicInvalidGroup, SETopicInvalidId, SETopicInvalidPart, SETopicInvalidQuestions, SETopicInvalidSets (+1 more)

### Community 46 - "SEInvalidHandoffException"
Cohesion: 0.14
Nodes (9): SEHandoffBlockedWithoutBlockers, SEHandoffInvalidAssumptions, SEHandoffInvalidBaseTree, SEHandoffInvalidBlockedBy, SEHandoffInvalidFiles, SEHandoffInvalidPatch, SEHandoffInvalidStatus, SEHandoffInvalidTask (+1 more)

### Community 47 - "SEProjectToolError"
Cohesion: 0.14
Nodes (8): SEProjectToolClaimedError, SEProjectToolColumnError, SEProjectToolError, SEProjectToolRateLimitedError, SEProjectToolRefusedError, SEProjectToolTransitionError, SEProjectToolUnauthorizedError, SEProjectToolUnreachableError

### Community 48 - "SEInvalidSetupStepException"
Cohesion: 0.14
Nodes (9): SEInvalidSetupStepException, SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState (+1 more)

### Community 54 - "SEInvalidManagedFileException"
Cohesion: 0.14
Nodes (8): SEInvalidManagedFileException, SEManagedFileInvalidKind, SEManagedFileInvalidOverride, SEManagedFileInvalidPath, SEManagedFileInvalidTemplate, SEManagedFileInvalidTool, SEInvalidManifestEntryException, SEManifestEntryInvalidHash

### Community 59 - "SEGitHostError"
Cohesion: 0.15
Nodes (7): SEGitHostError, SEGitHostNotFoundError, SEGitHostRateLimitedError, SEGitHostRefusedError, SEGitHostReservedError, SEGitHostUnauthorizedError, SEGitHostUnreachableError

### Community 60 - "SEInvalidChangePreviewException"
Cohesion: 0.16
Nodes (8): SEChangePreviewDuplicatePath, SEChangePreviewInvalidChanges, SEChangePreviewInvalidEngineFrom, SEChangePreviewInvalidEngineTo, SEChangePreviewInvalidManifest, SEChangePreviewInvalidOverridesKept, SEChangePreviewInvalidScope, SEInvalidChangePreviewException

### Community 61 - "Override"
Cohesion: 0.15
Nodes (3): OverrideFormat, OverrideMode, Override

### Community 62 - "SEInvalidIntegrationResultException"
Cohesion: 0.16
Nodes (8): SEIntegrationResultConflictWithoutTask, SEIntegrationResultInvalidAppended, SEIntegrationResultInvalidConflictOwners, SEIntegrationResultInvalidConflictTask, SEIntegrationResultInvalidIntegrated, SEIntegrationResultInvalidPending, SEIntegrationResultInvalidRefused, SEInvalidIntegrationResultException

### Community 63 - "SEInvalidProgressAgentLineException"
Cohesion: 0.16
Nodes (8): SEInvalidProgressAgentLineException, SEProgressAgentLineInvalidAgent, SEProgressAgentLineInvalidDoing, SEProgressAgentLineInvalidResult, SEProgressAgentLineInvalidState, SEProgressAgentLineInvalidTaskId, SEProgressAgentLineInvalidTier, SEProgressAgentLineInvalidTokens

### Community 64 - "SEInvalidAgentResultException"
Cohesion: 0.16
Nodes (8): SEAgentResultEndedBeforeStarted, SEAgentResultInvalidEnded, SEAgentResultInvalidLacks, SEAgentResultInvalidOutput, SEAgentResultInvalidStarted, SEAgentResultInvalidStatus, SEAgentResultInvalidTaskId, SEInvalidAgentResultException

### Community 67 - "SEInvalidGitConfigException"
Cohesion: 0.17
Nodes (8): SEGitConfigInvalidAutomergeLabel, SEGitConfigInvalidDevelopmentBranch, SEGitConfigInvalidHost, SEGitConfigInvalidMainBranch, SEGitConfigInvalidRepository, SEGitConfigInvalidSite, SEGitConfigSameBranches, SEInvalidGitConfigException

### Community 68 - "enum"
Cohesion: 0.12
Nodes (3): ProjectManagementTool, AgentRole, CheckStatus

### Community 72 - "TicketState"
Cohesion: 0.18
Nodes (5): BoardItemKind, FiledIssueKind, LinkKind, PmCapability, TicketState

### Community 75 - "adapter_errors.py"
Cohesion: 0.17
Nodes (6): SEAdapterError, SEAdapterHeadlessUnavailable, SEAdapterKindUnsupported, SEAdapterOutputUnreadable, SEAdapterScopeUnsupported, SEAdapterTierUnknown

### Community 76 - "SEInvalidHarnessConfigException"
Cohesion: 0.17
Nodes (7): SEHarnessConfigCredential, SEHarnessConfigInvalidAiTools, SEHarnessConfigInvalidLanguages, SEHarnessConfigInvalidSection, SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey, SEInvalidHarnessConfigException

### Community 79 - "SEInvalidBranchProtectionException"
Cohesion: 0.17
Nodes (7): SEBranchProtectionInvalidBranch, SEBranchProtectionInvalidForcePushAllowed, SEBranchProtectionInvalidNotes, SEBranchProtectionInvalidRequiredApprovals, SEBranchProtectionInvalidRequiredChecks, SEBranchProtectionInvalidSignedCommits, SEInvalidBranchProtectionException

### Community 80 - "SEInvalidTopicQuestionException"
Cohesion: 0.17
Nodes (7): SEInvalidTopicQuestionException, SETopicQuestionInvalidAddedBy, SETopicQuestionInvalidCondition, SETopicQuestionInvalidId, SETopicQuestionInvalidOptions, SETopicQuestionInvalidOwnAnswer, SETopicQuestionInvalidText

### Community 81 - "SEInvalidManifestException"
Cohesion: 0.17
Nodes (7): SEInvalidManifestException, SEManifestDuplicatePath, SEManifestInvalidEngineVersion, SEManifestInvalidFiles, SEManifestInvalidManifestVersion, SEManifestInvalidRoot, SEManifestInvalidScope

### Community 85 - "SEInvalidColumnMappingException"
Cohesion: 0.17
Nodes (7): SEColumnMappingInvalidBacklog, SEColumnMappingInvalidDone, SEColumnMappingInvalidInReview, SEColumnMappingInvalidPlanned, SEColumnMappingInvalidReady, SEColumnMappingInvalidRunning, SEInvalidColumnMappingException

### Community 88 - "SEInvalidRegistryEntryException"
Cohesion: 0.17
Nodes (7): SEInvalidRegistryEntryException, SERegistryEntryInvalidInterfaceVersion, SERegistryEntryInvalidKind, SERegistryEntryInvalidName, SERegistryEntryInvalidPackage, SERegistryEntryInvalidPackageVersion, SERegistryEntryInvalidTarget

### Community 89 - "SEInvalidRuleReportException"
Cohesion: 0.17
Nodes (7): SEInvalidRuleReportException, SERuleReportInvalidEntries, SERuleReportInvalidFindings, SERuleReportInvalidPageCount, SERuleReportInvalidRegistry, SERuleReportInvalidRegistryPath, SERuleReportInvalidStatementLinesMax

### Community 90 - "SEInvalidAgentRequestException"
Cohesion: 0.17
Nodes (7): SEAgentRequestInvalidPrompt, SEAgentRequestInvalidTaskId, SEAgentRequestInvalidTier, SEAgentRequestInvalidTimeout, SEAgentRequestInvalidTools, SEAgentRequestInvalidWorktree, SEInvalidAgentRequestException

### Community 91 - "SEInvalidRunJournalException"
Cohesion: 0.17
Nodes (7): SEInvalidRunJournalException, SERunJournalDuplicateTask, SERunJournalInvalidOwnFiles, SERunJournalInvalidPlanDigest, SERunJournalInvalidTasks, SERunJournalInvalidTicket, SERunJournalUnknownTask

### Community 92 - "SEInvalidSetupStateException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupStateException, SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep

### Community 93 - "SEInvalidSetupSummaryException"
Cohesion: 0.17
Nodes (7): SEInvalidSetupSummaryException, SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings

### Community 94 - "SEInvalidSpecTemplateException"
Cohesion: 0.17
Nodes (7): SEInvalidSpecTemplateException, SESpecTemplateInvalidFile, SESpecTemplateInvalidId, SESpecTemplateInvalidKind, SESpecTemplateInvalidRequiredSections, SESpecTemplateInvalidTarget, SESpecTemplateInvalidVersion

### Community 102 - "SEInvalidFileSpecException"
Cohesion: 0.20
Nodes (6): SEFileSpecInvalidKind, SEFileSpecInvalidPath, SEFileSpecInvalidRepositoryOnly, SEFileSpecInvalidTemplate, SEFileSpecInvalidTemplateVersion, SEInvalidFileSpecException

### Community 105 - "SEInvalidCreditGrantException"
Cohesion: 0.20
Nodes (6): SECreditGrantInvalidProvider, SECreditGrantInvalidShare, SECreditGrantInvalidShareId, SECreditGrantInvalidTakenAt, SECreditGrantInvalidTask, SEInvalidCreditGrantException

### Community 106 - "SEInvalidCreditWaitException"
Cohesion: 0.20
Nodes (6): SECreditWaitInvalidProvider, SECreditWaitInvalidReason, SECreditWaitInvalidTask, SECreditWaitInvalidUntil, SECreditWaitRateLimitedWithoutUntil, SEInvalidCreditWaitException

### Community 109 - "SEInvalidCatalogException"
Cohesion: 0.20
Nodes (6): SECatalogDuplicateId, SECatalogDuplicateTitle, SECatalogInvalidTopics, SECatalogInvalidVersion, SECatalogLateAnswer, SEInvalidCatalogException

### Community 110 - "SEInvalidCoverageRowException"
Cohesion: 0.20
Nodes (6): SECoverageRowInvalidCoveredBy, SECoverageRowInvalidGap, SECoverageRowInvalidGroup, SECoverageRowInvalidSource, SECoverageRowInvalidTopic, SEInvalidCoverageRowException

### Community 111 - "SEInvalidProjectFactsException"
Cohesion: 0.20
Nodes (6): SEInvalidProjectFactsException, SEProjectFactsInvalidExisting, SEProjectFactsInvalidGui, SEProjectFactsInvalidLanguages, SEProjectFactsInvalidModules, SEProjectFactsInvalidOpeningAnswers

### Community 113 - "SEInvalidQuestionOptionException"
Cohesion: 0.20
Nodes (6): SEInvalidQuestionOptionException, SEQuestionOptionInvalidDescription, SEQuestionOptionInvalidId, SEQuestionOptionInvalidLabel, SEQuestionOptionInvalidProposedFrom, SEQuestionOptionInvalidRecommended

### Community 114 - "SEInvalidPackDescriptionException"
Cohesion: 0.20
Nodes (6): SEInvalidPackDescriptionException, SEPackDescriptionInvalidExtensions, SEPackDescriptionInvalidId, SEPackDescriptionInvalidInterfaceVersion, SEPackDescriptionInvalidName, SEPackDescriptionInvalidToolchains

### Community 115 - "SEInvalidDoctorCheckException"
Cohesion: 0.20
Nodes (6): SEDoctorCheckInvalidDetail, SEDoctorCheckInvalidFix, SEDoctorCheckInvalidSection, SEDoctorCheckInvalidStatus, SEDoctorCheckInvalidSubject, SEInvalidDoctorCheckException

### Community 116 - "SEInvalidDiagnosticException"
Cohesion: 0.20
Nodes (6): SEDiagnosticInvalidChecks, SEDiagnosticInvalidEngineVersion, SEDiagnosticInvalidManifests, SEDiagnosticInvalidUsageError, SEDiagnosticInvalidUsageFix, SEInvalidDiagnosticException

### Community 117 - "SEInvalidSafetyScanFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidSafetyScanFindingException, SESafetyScanFindingInvalidCheck, SESafetyScanFindingInvalidKind, SESafetyScanFindingInvalidLine, SESafetyScanFindingInvalidPath, SESafetyScanFindingInvalidWhat

### Community 118 - "SEInvalidWorktreeException"
Cohesion: 0.20
Nodes (6): SEInvalidWorktreeException, SEWorktreeInvalidBaseTree, SEWorktreeInvalidPath, SEWorktreeInvalidStartCommit, SEWorktreeInvalidTask, SEWorktreeInvalidTicket

### Community 119 - "SEInvalidItemLinkException"
Cohesion: 0.20
Nodes (6): SEInvalidItemLinkException, SEItemLinkInvalidExact, SEItemLinkInvalidFromId, SEItemLinkInvalidKind, SEItemLinkInvalidToId, SEItemLinkInvalidToolLink

### Community 122 - "SEInvalidRuleEntryException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleEntryException, SERuleEntryInvalidId, SERuleEntryInvalidLine, SERuleEntryInvalidRetired, SERuleEntryInvalidStatement, SERuleEntryInvalidTitle

### Community 123 - "SEInvalidRuleFindingException"
Cohesion: 0.20
Nodes (6): SEInvalidRuleFindingException, SERuleFindingInvalidFile, SERuleFindingInvalidKind, SERuleFindingInvalidLine, SERuleFindingInvalidRuleId, SERuleFindingInvalidSubject

### Community 124 - "SEInvalidRulePageException"
Cohesion: 0.20
Nodes (6): SEInvalidRulePageException, SERulePageInvalidCheck, SERulePageInvalidId, SERulePageInvalidRule, SERulePageInvalidTitle, SERulePageInvalidWhy

### Community 127 - "SEInvalidRulesConfigException"
Cohesion: 0.22
Nodes (6): SEInvalidRulesConfigException, SERulesConfigInvalidIdPrefix, SERulesConfigInvalidIndexPath, SERulesConfigInvalidPagesDir, SERulesConfigInvalidRegistryPath, SERulesConfigInvalidStatementLinesMax

### Community 131 - "git/enums.py"
Cohesion: 0.26
Nodes (5): CheckState, GitAccountKind, GitCaller, GitHostCapability, PullRequestState

### Community 133 - "hscaffold_exception"
Cohesion: 0.18
Nodes (4): SEDriftReportInvalidFindings, SEInvalidDriftReportException, SEEnforcementRegistryInvalidRules, SEInvalidEnforcementRegistryException

### Community 143 - "SEInvalidToolAvailabilityException"
Cohesion: 0.23
Nodes (5): SEInvalidToolAvailabilityException, SEToolAvailabilityInconsistent, SEToolAvailabilityInvalidHeadless, SEToolAvailabilityInvalidInstalled, SEToolAvailabilityInvalidVersion

### Community 144 - "SEInvalidAdapterDescriptionException"
Cohesion: 0.23
Nodes (5): SEAdapterDescriptionInvalidCapabilities, SEAdapterDescriptionInvalidId, SEAdapterDescriptionInvalidName, SEAdapterDescriptionInvalidScopes, SEInvalidAdapterDescriptionException

### Community 145 - "SEInvalidHeadlessCommandException"
Cohesion: 0.23
Nodes (5): SEHeadlessCommandInvalidArguments, SEHeadlessCommandInvalidEnvironment, SEHeadlessCommandInvalidStdinText, SEHeadlessCommandInvalidWorkingFolder, SEInvalidHeadlessCommandException

### Community 146 - "SEInvalidScopeSpecException"
Cohesion: 0.23
Nodes (5): SEInvalidScopeSpecException, SEScopeSpecInvalidKinds, SEScopeSpecInvalidName, SEScopeSpecInvalidRoot, SEScopeSpecRepositoryOnlyKind

### Community 149 - "SEInvalidDegradationException"
Cohesion: 0.23
Nodes (5): SEDegradationInvalidInstead, SEDegradationInvalidOff, SEDegradationInvalidOperation, SEDegradationInvalidReason, SEInvalidDegradationException

### Community 150 - "SEInvalidCheckRunException"
Cohesion: 0.23
Nodes (5): SECheckRunInvalidAddress, SECheckRunInvalidName, SECheckRunInvalidRunAt, SECheckRunInvalidState, SEInvalidCheckRunException

### Community 151 - "SEInvalidWorkflowRunException"
Cohesion: 0.23
Nodes (5): SEInvalidWorkflowRunException, SEWorkflowRunInvalidAddress, SEWorkflowRunInvalidId, SEWorkflowRunInvalidState, SEWorkflowRunInvalidWorkflow

### Community 152 - "SEInvalidFragmentTopicException"
Cohesion: 0.23
Nodes (5): SEFragmentTopicEmpty, SEFragmentTopicInvalidOptions, SEFragmentTopicInvalidQuestions, SEFragmentTopicInvalidTopic, SEInvalidFragmentTopicException

### Community 154 - "SEInvalidCiStepException"
Cohesion: 0.23
Nodes (5): SECiStepInvalidArguments, SECiStepInvalidName, SECiStepInvalidToolVersions, SECiStepInvalidWorkingFolder, SEInvalidCiStepException

### Community 155 - "SEInvalidCodeItemException"
Cohesion: 0.23
Nodes (5): SECodeItemInvalidFile, SECodeItemInvalidKind, SECodeItemInvalidLine, SECodeItemInvalidName, SEInvalidCodeItemException

### Community 156 - "language_pack_errors.py"
Cohesion: 0.21
Nodes (4): SELanguagePackError, SELanguagePackSettingsUnreadableError, SELanguagePackTargetOutsideError, SELanguagePackToolchainUnknownError

### Community 157 - "SEInvalidPackSettingException"
Cohesion: 0.23
Nodes (5): SEInvalidPackSettingException, SEPackSettingInvalidCommand, SEPackSettingInvalidFile, SEPackSettingInvalidLine, SEPackSettingInvalidStatement

### Community 158 - "SEInvalidToolchainCommandException"
Cohesion: 0.23
Nodes (5): SEInvalidToolchainCommandException, SEToolchainCommandInvalidArguments, SEToolchainCommandInvalidCostClass, SEToolchainCommandInvalidName, SEToolchainCommandInvalidWorkingFolder

### Community 160 - "SEInvalidOverrideReportException"
Cohesion: 0.23
Nodes (5): SEInvalidOverrideReportException, SEOverrideReportInvalidApplied, SEOverrideReportInvalidMerged, SEOverrideReportInvalidOrphans, SEOverrideReportInvalidSkipped

### Community 161 - "SEInvalidSafetyScanPatternException"
Cohesion: 0.23
Nodes (5): SEInvalidSafetyScanPatternException, SESafetyScanPatternInvalidKind, SESafetyScanPatternInvalidName, SESafetyScanPatternInvalidPattern, SESafetyScanPatternInvalidWhat

### Community 165 - "SEInvalidDegradationException"
Cohesion: 0.23
Nodes (5): SEDegradationInvalidAdapter, SEDegradationInvalidInstead, SEDegradationInvalidOperation, SEDegradationInvalidReason, SEInvalidDegradationException

### Community 166 - "SEInvalidFiledIssueException"
Cohesion: 0.23
Nodes (5): SEFiledIssueInvalidFingerprint, SEFiledIssueInvalidKind, SEFiledIssueInvalidToolId, SEFiledIssueInvalidUrl, SEInvalidFiledIssueException

### Community 168 - "SEInvalidMachineReadingException"
Cohesion: 0.23
Nodes (5): SEInvalidMachineReadingException, SEMachineReadingInvalidCpuPercent, SEMachineReadingInvalidMemoryTotalBytes, SEMachineReadingInvalidMemoryUsedBytes, SEMachineReadingMemoryUsedAboveTotal

### Community 169 - "SEInvalidProgressReportException"
Cohesion: 0.23
Nodes (5): SEInvalidProgressReportException, SEProgressReportInvalidLimits, SEProgressReportInvalidMachine, SEProgressReportInvalidNumber, SEProgressReportInvalidSnapshot

### Community 170 - "SEInvalidGapChangeException"
Cohesion: 0.23
Nodes (5): SEGapChangeInvalidFixPaths, SEGapChangeInvalidRuleIds, SEGapChangeInvalidTestPaths, SEGapChangeInvalidTestsPassingWithoutFix, SEInvalidGapChangeException

### Community 171 - "SEInvalidCheckResultException"
Cohesion: 0.23
Nodes (5): SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired, SECheckResultInvalidStatus, SEInvalidCheckResultException

### Community 172 - "SEInvalidSummaryFileGroupException"
Cohesion: 0.23
Nodes (5): SEInvalidSummaryFileGroupException, SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep

### Community 174 - "SEInvalidOrchestratorConfigException"
Cohesion: 0.25
Nodes (5): SEInvalidOrchestratorConfigException, SEOrchestratorConfigInvalidMaxAgents, SEOrchestratorConfigInvalidMaxCpuPercent, SEOrchestratorConfigInvalidMaxMemoryPercent, SEOrchestratorConfigInvalidReportInterval

### Community 186 - "SEInvalidLackException"
Cohesion: 0.27
Nodes (4): SEInvalidLackException, SELackInvalidCapability, SELackInvalidMessage, SELackInvalidReplacement

### Community 188 - "SEInvalidCredentialTokenException"
Cohesion: 0.27
Nodes (4): SECredentialTokenInvalidName, SECredentialTokenInvalidSource, SECredentialTokenInvalidValue, SEInvalidCredentialTokenException

### Community 189 - "SEInvalidCreditHoldException"
Cohesion: 0.27
Nodes (4): SECreditHoldInvalidBackoffStep, SECreditHoldInvalidReportedAt, SECreditHoldInvalidUntil, SEInvalidCreditHoldException

### Community 190 - "SEInvalidFixedCommandResultException"
Cohesion: 0.27
Nodes (4): SEFixedCommandResultInvalidArgv, SEFixedCommandResultInvalidExitCode, SEFixedCommandResultInvalidOutput, SEInvalidFixedCommandResultException

### Community 191 - "SEInvalidGitAccessException"
Cohesion: 0.27
Nodes (4): SEGitAccessInvalidAccount, SEGitAccessInvalidNeededScopes, SEGitAccessInvalidScopes, SEInvalidGitAccessException

### Community 192 - "SEInvalidGitAccountException"
Cohesion: 0.27
Nodes (4): SEGitAccountInvalidDisplayName, SEGitAccountInvalidKind, SEGitAccountInvalidLogin, SEInvalidGitAccountException

### Community 193 - "SEInvalidGitHostDescriptionException"
Cohesion: 0.27
Nodes (4): SEGitHostDescriptionInvalidCapabilities, SEGitHostDescriptionInvalidId, SEGitHostDescriptionInvalidInterfaceVersion, SEInvalidGitHostDescriptionException

### Community 194 - "SEInvalidPipelineFileException"
Cohesion: 0.27
Nodes (4): SEInvalidPipelineFileException, SEPipelineFileInvalidKind, SEPipelineFileInvalidPath, SEPipelineFileInvalidTemplate

### Community 196 - "SEInvalidCoverageException"
Cohesion: 0.27
Nodes (4): SECoverageDuplicateRow, SECoverageInvalidCheckedAgainst, SECoverageInvalidRows, SEInvalidCoverageException

### Community 197 - "SEInvalidScanFindingException"
Cohesion: 0.27
Nodes (4): SEInvalidScanFindingException, SEScanFindingInvalidHarnessKey, SEScanFindingInvalidSource, SEScanFindingInvalidValue

### Community 198 - "SEInvalidScanMarkerException"
Cohesion: 0.27
Nodes (4): SEInvalidScanMarkerException, SEScanMarkerInvalidFile, SEScanMarkerInvalidHarnessKey, SEScanMarkerInvalidValue

### Community 199 - "SEInvalidTopicOptionException"
Cohesion: 0.27
Nodes (4): SEInvalidTopicOptionException, SETopicOptionInvalidAddedBy, SETopicOptionInvalidLabel, SETopicOptionInvalidRecommended

### Community 200 - "SEInvalidPackRuleException"
Cohesion: 0.27
Nodes (4): SEInvalidPackRuleException, SEPackRuleInvalidEnforcers, SEPackRuleInvalidName, SEPackRuleInvalidStatement

### Community 201 - "SEInvalidSkeletonFileException"
Cohesion: 0.27
Nodes (4): SEInvalidSkeletonFileException, SESkeletonFileInvalidKind, SESkeletonFileInvalidTargetPath, SESkeletonFileInvalidTemplate

### Community 202 - "SEInvalidFileChangeException"
Cohesion: 0.27
Nodes (4): SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason, SEInvalidFileChangeException

### Community 203 - "SEInvalidDriftFindingException"
Cohesion: 0.27
Nodes (4): SEDriftFindingInvalidDetail, SEDriftFindingInvalidPath, SEDriftFindingInvalidState, SEInvalidDriftFindingException

### Community 205 - "SEInvalidOverrideException"
Cohesion: 0.27
Nodes (4): SEInvalidOverrideException, SEOverrideInvalidContent, SEOverrideInvalidMode, SEOverrideInvalidPath

### Community 206 - "SEInvalidRenderedFileException"
Cohesion: 0.27
Nodes (4): SEInvalidRenderedFileException, SERenderedFileInvalidTemplateId, SERenderedFileInvalidTemplateVersion, SERenderedFileInvalidText

### Community 207 - "SEInvalidTemplateException"
Cohesion: 0.27
Nodes (4): SEInvalidTemplateException, SETemplateInvalidId, SETemplateInvalidPath, SETemplateInvalidVersion

### Community 208 - "SEInvalidGitRefusalException"
Cohesion: 0.27
Nodes (4): SEGitRefusalInvalidAction, SEGitRefusalInvalidAt, SEGitRefusalInvalidTask, SEInvalidGitRefusalException

### Community 209 - "SEInvalidAccessCheckException"
Cohesion: 0.27
Nodes (4): SEAccessCheckInvalidAccount, SEAccessCheckInvalidGranted, SEAccessCheckInvalidNeeded, SEInvalidAccessCheckException

### Community 211 - "SEInvalidToolDescriptionException"
Cohesion: 0.27
Nodes (4): SEInvalidToolDescriptionException, SEToolDescriptionInvalidCapabilities, SEToolDescriptionInvalidInterfaceVersion, SEToolDescriptionInvalidToolId

### Community 212 - "SEInvalidProjectBoardException"
Cohesion: 0.27
Nodes (4): SEInvalidProjectBoardException, SEProjectBoardInvalidName, SEProjectBoardInvalidToolId, SEProjectBoardInvalidUrl

### Community 214 - "SEInvalidToolAccountException"
Cohesion: 0.27
Nodes (4): SEInvalidToolAccountException, SEToolAccountInvalidDisplayName, SEToolAccountInvalidHandle, SEToolAccountInvalidId

### Community 215 - "SEInvalidRegistryContractException"
Cohesion: 0.27
Nodes (4): SEInvalidRegistryContractException, SERegistryContractInvalidInterfaceVersions, SERegistryContractInvalidKind, SERegistryContractInvalidOperations

### Community 216 - "SEInvalidEnforcerException"
Cohesion: 0.27
Nodes (4): SEEnforcerInvalidKind, SEEnforcerInvalidPath, SEEnforcerInvalidWhat, SEInvalidEnforcerException

### Community 217 - "SEInvalidAgentOutputException"
Cohesion: 0.27
Nodes (4): SEAgentOutputInvalidResult, SEAgentOutputInvalidText, SEAgentOutputInvalidTokens, SEInvalidAgentOutputException

### Community 218 - "SEInvalidLanguageChoiceException"
Cohesion: 0.27
Nodes (4): SEInvalidLanguageChoiceException, SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId, SELanguageChoiceInvalidToolchain

### Community 219 - "SEInvalidSummaryClashException"
Cohesion: 0.27
Nodes (4): SEInvalidSummaryClashException, SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

### Community 220 - "SEInvalidWizardAnswersException"
Cohesion: 0.27
Nodes (4): SEInvalidWizardAnswersException, SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview, SEWizardAnswersInvalidLanguages

### Community 222 - "SEInvalidLanguageConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidLanguageConfigException, SELanguageConfigInvalidId, SELanguageConfigInvalidToolchain, SELanguageConfigUnknownToolchain

### Community 223 - "SEInvalidProjectManagementConfigException"
Cohesion: 0.31
Nodes (4): SEInvalidProjectManagementConfigException, SEProjectManagementConfigInvalidProject, SEProjectManagementConfigInvalidSite, SEProjectManagementConfigInvalidTool

### Community 226 - "PageKind"
Cohesion: 0.33
Nodes (3): PageKind, TopicGroup, TopicPart

### Community 229 - "summary/enums.py"
Cohesion: 0.33
Nodes (3): SummaryChoice, SummaryGroupKind, SummaryStep

### Community 231 - "SEInvalidCreditBudgetException"
Cohesion: 0.32
Nodes (3): SECreditBudgetInvalidRequestsPerMinute, SECreditBudgetInvalidTokensPerMinute, SEInvalidCreditBudgetException

### Community 232 - "SEInvalidCreditPolicyException"
Cohesion: 0.32
Nodes (3): SECreditPolicyInvalidBackoffStep, SECreditPolicyInvalidBudgets, SEInvalidCreditPolicyException

### Community 233 - "SEInvalidCreditShareException"
Cohesion: 0.32
Nodes (3): SECreditShareInvalidRequestsPerMinute, SECreditShareInvalidTokensPerMinute, SEInvalidCreditShareException

### Community 234 - "SEInvalidApprovalException"
Cohesion: 0.32
Nodes (3): SEApprovalInvalidAccount, SEApprovalInvalidApprovedAt, SEInvalidApprovalException

### Community 235 - "SEInvalidGitBranchException"
Cohesion: 0.32
Nodes (3): SEGitBranchInvalidCommit, SEGitBranchInvalidName, SEInvalidGitBranchException

### Community 236 - "SEInvalidGitIssueException"
Cohesion: 0.32
Nodes (3): SEGitIssueInvalidAddress, SEGitIssueInvalidNumber, SEInvalidGitIssueException

### Community 239 - "SEInvalidFragmentException"
Cohesion: 0.32
Nodes (3): SEFragmentDuplicateTopic, SEFragmentInvalidTopics, SEInvalidFragmentException

### Community 240 - "SEInvalidPackRecognitionException"
Cohesion: 0.32
Nodes (3): SEInvalidPackRecognitionException, SEPackRecognitionInvalidFolders, SEPackRecognitionInvalidPackageManager

### Community 241 - "SEInvalidScopeRootsException"
Cohesion: 0.32
Nodes (3): SEInvalidScopeRootsException, SEScopeRootsInvalidHome, SEScopeRootsInvalidProject

### Community 242 - "SEInvalidPackOwnershipException"
Cohesion: 0.32
Nodes (3): SEInvalidPackOwnershipException, SEPackOwnershipInvalidFolders, SEPackOwnershipInvalidPack

### Community 243 - "SEInvalidSafetyScanQuestionException"
Cohesion: 0.32
Nodes (3): SEInvalidSafetyScanQuestionException, SESafetyScanQuestionInvalidFinding, SESafetyScanQuestionInvalidOptions

### Community 247 - "SEInvalidAiToolConfigException"
Cohesion: 0.38
Nodes (3): SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope, SEInvalidAiToolConfigException

### Community 250 - "SEInvalidProjectConfigException"
Cohesion: 0.38
Nodes (3): SEInvalidProjectConfigException, SEProjectConfigInvalidDescription, SEProjectConfigInvalidName

## Knowledge Gaps
- **431 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `DriftFinding` connect `DriftFinding` to `diagnostic.py`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Should `SafetyScanFinding` be split into smaller, more focused modules?**
  _Cohesion score 0.0563265306122449 - nodes in this community are weakly interconnected._
- **Why does `Topic` connect `Topic` to `InterviewModel`, `Catalog`, `TopicCondition`, `hscaffold_model_interview_model`, `TopicQuestion`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `RunJournal` be split into smaller, more focused modules?**
  _Cohesion score 0.05551020408163265 - nodes in this community are weakly interconnected._
- **Why does `SEInvalidHarnessConfigException` connect `SEInvalidHarnessConfigException` to `SEInvalidGitConfigException`, `SEInvalidOrchestratorConfigException`, `SEInvalidAiToolConfigException`, `hscaffold_model_config_harness_config_exception`, `SEInvalidProjectConfigException`, `SEInvalidRulesConfigException`, `SEInvalidLanguageConfigException`, `SEInvalidProjectManagementConfigException`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Should `AgentResult` be split into smaller, more focused modules?**
  _Cohesion score 0.06290471785383904 - nodes in this community are weakly interconnected._
- **Should `InterviewQuestion` be split into smaller, more focused modules?**
  _Cohesion score 0.0666049953746531 - nodes in this community are weakly interconnected._
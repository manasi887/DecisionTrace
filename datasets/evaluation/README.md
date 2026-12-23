# DecisionTrace — Evaluation Dataset

## 1. Purpose

The evaluation dataset will be used to measure the accuracy and reliability of DecisionTrace.

It will help us determine whether the system correctly identifies decisions, commitments, deadlines, revisions, contradictions, and unresolved questions.

## 2. Initial Dataset

We have prepared six sample transcripts covering different conversation scenarios.

| File | Scenario | Input Type |
|---|---|---|
| 01_clear_decisions.txt | Clear decisions and commitments | Labelled |
| 02_deadline_revision.txt | Revised deadlines | Labelled |
| 03_potential_contradiction.txt | Conflicting information | Labelled |
| 04_unresolved_questions.txt | Unanswered questions | Labelled |
| 05_no_decisions.txt | General discussion without confirmed decisions | Labelled |
| 06_unlabelled_conversation.txt | Conversation without speaker labels | Unlabelled |

These six transcripts form our initial functional test collection. They are not yet a statistically representative evaluation dataset.

## 3. Annotation Categories

Each transcript is manually reviewed and annotated for decisions, commitments,
deadlines, responsible persons, revisions, contradictions, unresolved questions,
and supporting evidence.

### Finding Type Taxonomy

| Canonical type | Meaning |
|---|---|
| `project_objective` | A stated project or system objective. |
| `requirement` | An agreed or stated requirement. |
| `commitment` | An explicit undertaking to perform work or wait for information. |
| `deadline` | An explicitly stated date or target. |
| `deadline_revision` | An explicit change from an earlier deadline to a new deadline. |
| `budget_information` | Information about an approved or reported budget value. |
| `potential_contradiction` | Conflicting statements that remain unresolved. |
| `pending_action` | Work or a condition that remains to be completed or confirmed. |
| `planned_action` | A future discussion or activity that is explicitly proposed. |
| `unresolved_question` | A question or information gap with no final answer in the transcript. |
| `proposal` | A general idea or proposed project direction. |
| `feature_proposal` | A proposed system feature or capability. |
| `technology_proposal` | A possible technology or framework without a confirmed selection. |
| `design_proposal` | A proposed design direction without selection or approval. |

### Finding Status Taxonomy

| Canonical status | Meaning |
|---|---|
| `accepted` | An objective or proposal that the other participant positively accepts or confirms. |
| `active` | An explicit commitment that remains outstanding. |
| `proposed` | An idea, offer, target, or direction without final confirmation. |
| `pending` | A stated next action or condition that has not yet been completed. |
| `planned` | A future activity explicitly discussed or scheduled at a general level. |
| `revised` | A deadline or decision value that is explicitly replaced. |
| `contested` | Information challenged by later conflicting evidence. |
| `unresolved` | A contradiction or question whose final answer is not established. |

Finding types and statuses must use the canonical values above. Human-readable
descriptions may vary, but type and status fields must not introduce aliases.

## 4. Annotation Guidelines

- A suggestion must not automatically be classified as a decision.
- A commitment must represent an explicit undertaking.
- A revised deadline must retain its original value and updated value.
- A changed decision must not automatically be classified as a contradiction.
- Contradictions must be supported by conflicting statements.
- Unanswered questions should be marked unresolved only when no answer appears later in the available conversation.
- Unknown speaker identities must remain unknown.
- Every annotation must reference its supporting transcript segment.

## 5. Evaluation Metrics

| Component | Evaluation Metric |
|---|---|
| Decision extraction | Precision, Recall, F1-score |
| Commitment extraction | Precision, Recall, F1-score |
| Deadline extraction | Exact match and F1-score |
| Revision detection | Precision, Recall, F1-score |
| Contradiction detection | Precision, Recall, F1-score |
| Evidence linking | Evidence accuracy |
| Speaker attribution | Attribution accuracy on labelled transcripts |

## 6. Future Dataset Expansion

The initial collection will be expanded to approximately 100–150 manually annotated transcripts.

The expanded dataset should include:

- Clear decisions.
- Tentative proposals.
- Explicit commitments.
- Changed deadlines.
- Conflicting statements.
- Resolved and unresolved questions.
- Ambiguous conversations.
- Conversations without decisions.
- Both labelled and unlabelled transcripts.

## 7. Model Comparison

We will compare two approaches:

1. Rule-based baseline.
2. Hybrid NLP and LLM-based approach.

The objective is to measure whether the hybrid approach improves extraction and consistency detection.

## 8. Dataset Splitting

The expanded dataset will be divided into:

- Training set: 60%
- Validation set: 20%
- Testing set: 20%

The test set will remain separate during development to reduce evaluation bias.

---

**End of Evaluation Dataset Documentation — Version 1.0**
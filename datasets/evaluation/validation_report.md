# Phase 1 Dataset Validation Report

## Validation Scope

All six transcripts in `datasets/sample_transcripts/` were checked against their matching
annotations and are represented as machine-readable JSON in
`datasets/evaluation/ground_truth/`.

| Transcript | Segments | Findings | Validation |
|---|---:|---:|---|
| 01_clear_decisions.txt | 8 | 7 | Passed |
| 02_deadline_revision.txt | 7 | 5 | Passed |
| 03_potential_contradiction.txt | 7 | 4 | Passed |
| 04_unresolved_questions.txt | 10 | 6 | Passed |
| 05_no_decisions.txt | 8 | 7 | Passed |
| 06_unlabelled_conversation.txt | 10 | 9 | Passed |

## Corrections and Standardisation

1. Standardised every finding `Type` and `Status` field to the canonical taxonomy in
   `datasets/evaluation/README.md`.
2. Changed the clear-decisions requirement from the non-canonical status `Stated`
   to `proposed`, because S3 expresses a requirement but the transcript does not
   separately confirm each feature.
3. Changed finding 3 in `01_clear_decisions.md` from `Accepted` to `active` so a
   responsibility commitment is not represented as an objective outcome.
4. Standardised the deadline revision and proposed commitment classifications in
   `02_deadline_revision.md`.
5. Standardised the allocation and contradiction types in
   `03_potential_contradiction.md`.
6. Split the mixed pending/unresolved type in `04_unresolved_questions.md` into
   canonical `pending_action`.
7. Standardised proposal, suggestion, and planned-action types in files 05 and 06.
8. Added machine-readable ground truth files with segment text, speaker
   attribution, finding IDs, finding types, statuses, evidence segment IDs, and
   responsible speakers where explicitly identifiable.

No transcript text or line was changed.

## Segment and Evidence Validation

- Segment statements match the original transcript text.
- Speaker names match the labelled transcripts.
- The six unlabelled transcript segments are recorded as `Unknown`.
- Evidence references in every ground-truth JSON file point to existing segment IDs.
- No finding invents a speaker, responsibility, calendar date, approval, or
  commitment beyond the transcript evidence.
- Repeated statements are retained as supporting evidence rather than duplicate
  findings where the annotation explicitly identifies the same commitment.

## Missing Information and Limitations

- `01_clear_decisions.txt`: Friday, Thursday, and next Monday have no calendar year
  or exact date.
- `02_deadline_revision.txt`: December dates have no year. The exact relationship
  between the possible two additional days and the 16 December integration
  commitment is not stated.
- `03_potential_contradiction.txt`: The final approved budget is unresolved.
- `04_unresolved_questions.txt`: Target platform, budget, UI responsibility, and
  exact development start date remain unresolved.
- `05_no_decisions.txt`: There is no explicit owner for option exploration and no
  selected framework, feature, design, or implementation commitment.
- `06_unlabelled_conversation.txt`: Individual speakers and responsibilities cannot
  be identified. The database, frontend responsibility, face-recognition accuracy,
  and project plan status remain unresolved or unconfirmed.
- Confidence scores were not specified in the source annotations and are therefore
  omitted rather than inferred.

## Automated Validation

Basic unittest validation was added at `tests/test_evaluation_ground_truth.py`.
It checks JSON loading, the presence of exactly six ground-truth files, exact
transcript-segment text and speaker attribution, unique finding IDs, canonical
finding types and statuses, and evidence references to existing segment IDs.

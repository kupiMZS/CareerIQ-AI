# ATS Input Sufficiency Safeguard

## Objective

Avoid unsupported negative ATS assessments when very little
readable resume text is available.

## Policy

The initial conservative heuristic identifies nonempty text
with at most five whitespace-delimited tokens on one nonempty
line.

For these inputs:

- Unsupported needs-attention findings become not-assessed.
- Unsupported recommendations are removed.
- Satisfied findings and their evidence are preserved.
- Findings with explicit supporting evidence remain unchanged.
- A report-level limitation explains the uncertainty.

Normal inputs continue through the existing assessment pipeline.

This heuristic is not a minimum resume length requirement,
an extraction completeness measure, or a validated quality score.

## Contract compatibility

- Report version remains ats-v1.
- All eight existing finding codes remain ordered.
- Numerical score remains null.
- Empty API requests still return HTTP 422.
- Legacy resume analysis remains unchanged.
- No database schema changes are required.
- Both PDF extraction strategies remain supported.

## Local verification

Date: 2026-12-11.

| Verification | Result |
|---|---|
| New input-sufficiency tests | 23 passed |
| Combined focused ATS tests | 102 passed |
| Complete AI Engine suite | 795 passed |
| Direct runtime assessments | 22/22 passed |
| Authenticated Laravel assessments | 22/22 passed |
| Active database isolation | Passed |
| Temporary authentication token cleanup | Passed |

The complete AI Engine suite includes the focused ATS tests.

## Runtime findings

Eleven PDF records were evaluated under both extraction
strategies. Three records were byte-for-byte duplicates
containing four extractable words each.

| Status | Smalot before | Smalot after | Poppler before | Poppler after |
|---|---:|---:|---:|---:|
| Satisfied | 50 | 50 | 60 | 60 |
| Needs attention | 26 | 14 | 16 | 4 |
| Not assessed | 12 | 24 | 12 | 24 |

Satisfied finding counts were preserved for each tested
record and extraction strategy.

The sparse records received eight not-assessed findings,
no unsupported recommendations, and the new limitation.

## Limitations

- The sparse-input threshold is intentionally narrow.
- It has not been empirically calibrated.
- OCR and scanned-document detection are not implemented.
- Extraction completeness is not established.
- Finding counts do not establish assessment accuracy.
- Runtime samples include duplicate documents.
- The persistent extraction default remains Smalot.
- GitHub CI and post-merge acceptance are pending.

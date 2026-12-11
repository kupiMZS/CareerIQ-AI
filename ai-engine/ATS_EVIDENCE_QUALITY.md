# ATS-A5 — Quantified Outcome Evidence Quality

## Objective

Improve the precision and coverage of quantified outcome
recognition without introducing numerical ATS scoring or
claiming independent verification of achievements.

## Previous implementation

The ATS-A4 achievement evaluator accepted an outcome verb
followed by a recognized measurement within 90 characters
of the same clause.

Proximity alone could incorrectly associate a measurement
with an unrelated responsibility or activity.

## Implementation

ATS-A5 introduces:

- Explicit outcome-to-measurement relationships.
- Direct quantified outcome recognition.
- Before-and-after measurement recognition.
- Expanded measurement units.
- Conventional thousands-separated numeric measurements.
- Stronger numeric boundary validation.
- Additional uncertainty and negation markers.
- Intervening activity and relationship boundaries.
- Explicit successful test count recognition.
- Explicit test coverage recognition.

The evaluator remains deterministic and lexical.

## Development findings

### Numeric separator defect

The initial relationship boundary expression treated commas
inside grouped numbers as clause boundaries.

This caused valid grouped numerical measurements to be
truncated. Currency expressions could also match incomplete
amounts.

The boundary expression and numeric guards were corrected.
Additional tests cover complete numeric values, malformed
grouping, and ordinary punctuation boundaries.

### Testing achievement false negatives

The initial runtime comparison identified three previously
satisfied achievement findings that became needs_attention.

Local review identified two unique evidence statements
across those three records.

The statements explicitly reported successful software
testing counts and associated coverage measurements.

The stricter matcher did not recognize passing-test counts
before encountering intervening relationship boundaries.

The implementation was corrected through explicit testing
outcome recognition rather than globally relaxing existing
relationship boundaries.

All three original achievement findings and their supporting
evidence were subsequently restored.

### General outcome compatibility

A test initially expected a quantified attendance outcome
to be rejected.

Review established that the finding assesses general
quantified outcomes, not software testing exclusively.

The test was corrected to distinguish the general matcher
from the testing-specific matchers.

Quantified attendance is not interpreted as software testing
evidence, technical proficiency, or job suitability.

## Compatibility

- Existing ats-v1 report contract preserved.
- Eight ordered finding codes preserved.
- Numerical score remains null.
- Existing section recognition remains unchanged.
- Existing sparse-input safeguards remain unchanged.
- Legacy analyzer source remains unchanged.
- Tracked Phase 2 evaluation files remain unchanged.
- Saved resume analyses are not modified by this feature.
- No database migrations required.
- Supporting evidence remains original extracted text.
- Supporting evidence remains bounded to three unique lines.
- Smalot remains the persistent extraction default.

## Local acceptance

Date: 2026-12-11.

| Verification | Result |
|---|---:|
| Evidence quality regression tests | 140 passed |
| Combined ATS regression tests | 335 passed |
| Complete AI Engine regression tests | 1028 passed |
| Synthetic runtime evidence controls | 20/20 passed |
| Final differential comparisons | 22/22 passed |
| Authenticated Laravel assessments | 22/22 passed |
| Exact direct/authenticated report matches | 22/22 passed |
| Local/deployed report equivalence | 22/22 passed |
| Original achievements restored | 3/3 |
| Non-achievement findings unchanged | 154/154 |
| Sparse-input reports unchanged | 6/6 |
| Achievement status changes | 0 |
| Supporting evidence changes | 0 |
| Explanation-only report changes | 5 |
| Temporary authentication tokens remaining | 0 |

Focused regression tests are included within the complete
AI Engine suite and must not be counted twice.

## Runtime comparison

Eleven stored PDF records were evaluated using both
extraction strategies.

The original ATS-A4 achievement evaluator was reconstructed
from the Git baseline and used with the unchanged report
builder for the final differential comparison.

| Finding status | Smalot before | Smalot after | Poppler before | Poppler after |
|---|---:|---:|---:|---:|
| Satisfied | 50 | 50 | 60 | 60 |
| Needs attention | 14 | 14 | 4 | 4 |
| Not assessed | 24 | 24 | 24 | 24 |

Seventeen report objects remained exactly unchanged.

Five report objects changed only through the intended
achievement explanation update.

All existing finding statuses and supporting evidence
remained unchanged.

The authenticated integration used the Laravel HTTP kernel
with temporary per-owner authentication tokens and the
deployed isolated AI Engine.

The temporary tokens were removed after verification.

## Limitations

- Lexical recognition is not semantic verification.
- Unsupported grammatical constructions may be missed.
- Some ambiguous measurement associations may remain.
- Clause-wide uncertainty and negation rules may reject
  otherwise valid statements.
- Measurement consistency and real-world impact are not
  independently verified.
- Conventional three-digit numeric grouping is supported;
  other regional grouping conventions remain unsupported.
- Supporting lines may contain surrounding unrelated text.
- Job relevance and achievement significance are not assessed.
- Runtime samples include duplicate evidence and documents.
- Development-driven synthetic tests are not independent
  accuracy benchmarks.
- Unchanged runtime results demonstrate compatibility on
  the tested sample, not general accuracy improvement.
- Independent labeled evaluation remains pending.
- GitHub CI and post-merge acceptance remain pending.

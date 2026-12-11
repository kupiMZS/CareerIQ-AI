# Advanced ATS Section Recognition

## Objective

Improve recognition of explicitly labeled resume sections
and ensure consistent section boundaries across ATS evaluators.

## Implementation

A shared ATS-specific recognizer is used by:

- Structural assessment.
- Section content assessment.
- Quantified outcome evidence assessment.

Supported heading variations include:

- Additional explicit section aliases.
- Case-insensitive matching.
- Unicode NFKC normalization.
- Repeated whitespace normalization.
- Numbered headings.
- Markdown-style heading prefixes.
- Decorative heading edges.
- Trailing colon normalization.

The recognizer uses exact normalized alias matching rather than
fuzzy matching or keyword-based classification of prose.

Heading length is limited to 80 characters.

## Legacy compatibility

The legacy analyzer alias mapping remains unchanged.

The ATS recognizer preserves existing alias precedence except
for two explicit ATS-only overrides:

- Awards and Honors.
- Awards and Honours.

These labels are treated as separate awards boundaries rather
than quantified achievement sections.

This conservative policy does not imply that awards cannot
represent genuine achievements.

Original extracted headings remain available as supporting
evidence. Normalized heading strings are used for recognition.

## Section boundary behavior

Recognized unrelated headings terminate the currently active
assessment section.

Duplicate recognized headings can supply additional section
content.

Quantified outcome evidence remains restricted to recognized
Experience, Projects, and Achievements sections.

Existing outcome verb, measurement, uncertainty, and negation
matching rules remain unchanged.

## Contract compatibility

- Report version remains ats-v1.
- Eight ordered finding codes are preserved.
- Numerical score remains null.
- ATS-A3 sparse-input handling remains active.
- Legacy analyzer source remains unchanged.
- Tracked Phase 2 evaluation files remain unchanged.
- No database migrations are required.

## Local acceptance

Date: 2026-12-11.

| Verification | Result |
|---|---|
| New section recognition tests | 93 passed |
| Combined ATS regression tests | 195 passed |
| Complete AI Engine tests | 888 passed |
| Before/after runtime comparisons | 22/22 passed |
| Changed report objects | 0 |
| Changed finding objects | 0 |
| Finding status changes | 0 |
| Authenticated Laravel integration | 22/22 passed |
| Exact direct/authenticated report matches | 22/22 passed |
| Temporary authentication tokens remaining | 0 |
| Active database isolation | Passed |

The complete AI Engine suite includes the focused ATS tests.

The alias precedence conflict identified during development
was corrected through explicit ATS-only overrides. The
original failing boundary test remains in the regression suite.

## Runtime comparison

Eleven stored PDF records were evaluated under both extraction
strategies using identical extracted text before and after
the ATS-A4 implementation.

| Finding status | Smalot before | Smalot after | Poppler before | Poppler after |
|---|---:|---:|---:|---:|
| Satisfied | 50 | 50 | 60 | 60 |
| Needs attention | 14 | 14 | 4 | 4 |
| Not assessed | 24 | 24 | 24 | 24 |

All 22 compared reports remained unchanged.

Synthetic runtime controls independently demonstrated extended
heading recognition, awards boundary protection, and preservation
of the ATS-A3 sparse-input safeguard.

## Limitations

- Recognition is deterministic and rule-based.
- Inline heading-and-content parsing is not implemented.
- Unknown headings may not terminate active sections.
- Ambiguous headings are not semantically disambiguated.
- Original PDF layout and multi-column structure are not assessed.
- Runtime samples include duplicate PDF records.
- Unchanged runtime reports establish sample compatibility,
  not improved recognition accuracy on those documents.
- Independent labeled recognition benchmarks remain pending.
- Smalot remains the persistent extraction default.
- GitHub CI and post-merge acceptance remain pending.

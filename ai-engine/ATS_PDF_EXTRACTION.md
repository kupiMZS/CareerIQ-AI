# ATS PDF Extraction Strategies

## Objective

Improve the availability of readable PDF text for ATS assessment
without changing the existing legacy resume analysis pipeline.

## Configuration

The Laravel ATS service supports:

- `ATS_PDF_EXTRACTOR=smalot`: existing extraction behavior.
- `ATS_PDF_EXTRACTOR=poppler`: alternative Poppler extraction.

The default remains `smalot` during controlled rollout.

Unsupported strategy values are rejected explicitly.
There is no automatic fallback between strategies.

Poppler requires `/usr/bin/pdftotext`, supplied by `poppler-utils`.
The backend Dockerfile and Backend CI install this dependency.

Configuration changes require the usual Laravel configuration
cache refresh and application restart where applicable.

## Extraction safeguards

- Argument-array subprocess execution rather than shell interpolation.
- Existing readable-file validation.
- UTF-8 normalization.
- Fifteen-second default subprocess timeout.
- Two MiB combined stdout and stderr output limit.
- Explicit rejection of unsuccessful extraction processes.

These safeguards are not a complete PDF sandbox or proof of
protection against malicious documents.

## Comparative verification

Verification date: 2026-12-11.

Eleven stored PDF records were compared using Smalot and Poppler.

| Measurement | Observed result |
|---|---|
| Successful comparisons | 11/11 |
| Failed comparisons | 0 |
| Newly satisfied ATS findings | 10 |
| Previously satisfied findings lost | 0 |
| Authenticated Poppler integrations | 11/11 |
| Satisfied findings before | 50/88 |
| Satisfied findings after | 60/88 |
| Needs-attention findings before | 26/88 |
| Needs-attention findings after | 16/88 |
| Not-assessed findings | 12/88, unchanged |
| Focused automated tests | 16 passed |
| Focused assertions | 55 passed |

Across six real CVs:

- Smalot extracted 1,761 whitespace-delimited words.
- Poppler extracted 3,751 whitespace-delimited words.
- Recognizable contact email detection improved in all six CVs.

Three of the eleven records were byte-for-byte duplicates
containing four extractable words each.

## Compatibility

- ATS report version remains `ats-v1`.
- All eight finding codes retain their existing order.
- Numerical score remains null.
- Legacy resume analysis continues using the existing parser.
- No database schema changes are required.
- The persistent default remains Smalot.

## Limitations

- Poppler is not an independently established ground truth.
- Increased word count does not prove extraction completeness.
- Additional satisfied findings do not establish assessment accuracy.
- OCR and original-document layout assessment are not implemented.
- Insufficient-input handling requires separate development.
- Production security and performance are not established.
- Full regression and GitHub CI acceptance are separate release gates.

## Full backend regression verification

Local verification completed on 2026-12-11.

| Release gate | Observed result |
|---|---|
| Complete Laravel regression suite | 69 tests passed |
| Complete Laravel assertions | 236 passed |
| Laravel Pint formatting | 84 files passed |
| Composer strict validation | Passed |
| Composer platform requirements | Passed |
| SQLite in-memory isolation | Passed |
| Network-disabled regression container | Passed |
| Poppler runtime | 25.03.0 |
| PHP runtime | 8.3.37 |

The complete Laravel suite includes the previously reported
focused extraction and UTF-8 tests.

The persistent extraction default remains Smalot.

Authenticated Poppler integration used process-local
configuration in the isolated verification environment.

GitHub pull-request and post-merge CI verification remain
separate release gates.

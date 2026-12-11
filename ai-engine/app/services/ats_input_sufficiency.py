"""Conservative handling of extremely sparse extracted resume text."""

from app.schemas.ats import ATSFinding

MAX_SPARSE_WORDS = 5
MAX_SPARSE_LINES = 1

SPARSE_INPUT_LIMITATION = (
    "Very little readable resume text was available. "
    "Some criteria could not be assessed reliably. "
    "This does not establish whether the original document "
    "is incomplete or text extraction was limited."
)

SPARSE_INPUT_EXPLANATION = (
    "Insufficient readable resume text was available "
    "to assess this criterion reliably."
)


def is_extremely_sparse_input(resume_text: str) -> bool:
    """Identify a narrow sparse-text condition, not extraction accuracy."""

    text = resume_text.strip()

    if not text:
        return False

    words = text.split()

    lines = [
        line for line in text.splitlines()
        if line.strip()
    ]

    return (
        len(words) <= MAX_SPARSE_WORDS
        and len(lines) <= MAX_SPARSE_LINES
    )


def apply_sparse_input_policy(
    resume_text: str,
    findings: list[ATSFinding],
    limitations: list[str],
) -> tuple[list[ATSFinding], list[str]]:
    """Avoid unsupported negative assessments on extremely sparse input."""

    result = [
        finding.model_copy(deep=True)
        for finding in findings
    ]

    result_limitations = list(limitations)

    if not is_extremely_sparse_input(resume_text):
        return result, result_limitations

    for index, finding in enumerate(result):
        if (
            finding.status == "needs_attention"
            and not finding.supporting_text
        ):
            result[index] = finding.model_copy(
                update={
                    "status": "not_assessed",
                    "explanation": SPARSE_INPUT_EXPLANATION,
                    "recommendation": None,
                }
            )

    if SPARSE_INPUT_LIMITATION not in result_limitations:
        result_limitations.append(SPARSE_INPUT_LIMITATION)

    return result, result_limitations

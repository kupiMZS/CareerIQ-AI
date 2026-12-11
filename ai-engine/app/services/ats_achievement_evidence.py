"""Conservative textual evidence for quantified outcomes."""

import re

from app.schemas.ats import ATSFinding, ATSReport
from app.services.ats_section_recognition import recognize_section

_RELEVANT_SECTIONS = frozenset({"experience", "projects", "achievements"})

_OUTCOME_VERBS = re.compile(
    r"\b(?:reduced|decreased|improved|increased|"
    r"boosted|saved|cut|grew|raised|lowered|"
    r"accelerated|shortened|expanded|achieved|"
    r"eliminated|prevented)\b",
    re.IGNORECASE,
)

_NUMBER = (
    r"(?:\d{1,3}(?:,\d{3})+|\d+)"
    r"(?:\.\d+)?"
)

_CURRENCY = (
    rf"(?:[$€£]\s*{_NUMBER}"
    rf"|(?:USD|BDT|EUR|GBP)\s+{_NUMBER})"
    r"(?!\w|[,.]\d)"
)

_UNIT = (
    r"%(?!\w)|percent\b|percentage\s+points?\b"
    r"|milliseconds?\b|ms\b"
    r"|seconds?\b|minutes?\b|hours?\b|days?\b"
    r"|weeks?\b|months?\b|years?\b"
    r"|orders?\b|transactions?\b|tickets?\b"
    r"|customers?\b|users?\b|errors?\b|defects?\b"
    r"|requests?\b|incidents?\b|records?\b"
    r"|bytes?\b|KB\b|MB\b|GB\b|TB\b"
    r"|x\b|×"
)

_METRIC_PATTERN = (
    rf"(?:{_CURRENCY}|{_NUMBER}\s*(?:{_UNIT}))"
    r"(?!\w|[,.]\d)"
)

# A bounded, explicit outcome-to-measurement relationship.
_RELATIONAL_METRIC = re.compile(
    rf"\b(?:by|to)\s+"
    rf"(?:approximately\s+|about\s+|over\s+)?"
    rf"{_METRIC_PATTERN}",
    re.IGNORECASE,
)

_FROM_TO_METRIC = re.compile(
    rf"\bfrom\s+{_NUMBER}\s*(?:(?:{_UNIT})\s*)?"
    rf"\s+to\s+{_METRIC_PATTERN}",
    re.IGNORECASE,
)

# Direct quantified objects: "saved $3,000",
# "prevented 100 errors", etc.
_DIRECT_METRIC = re.compile(
    rf"^\s+(?:approximately\s+|about\s+|over\s+)?"
    rf"{_METRIC_PATTERN}",
    re.IGNORECASE,
)

# Do not associate an outcome with a measurement belonging
# to an intervening activity, tool, or responsibility.
_RELATION_BREAK = re.compile(
    r"(?<!\d),|,(?!\d)|[;:]"
    r"|\b(?:while|whereas|although|because|"
    r"using|via|with|during|after|before|"
    r"managed|managing|handled|handling|"
    r"worked|working|supported|supporting|"
    r"served|serving|processed|"
    r"maintained|maintaining|supervised|supervising)\b",
    re.IGNORECASE,
)

_EXTRA_UNCERTAINTY = re.compile(
    r"\b(?:could|might|may|should|potential|"
    r"potentially|hypothetical|estimated|"
    r"estimate|anticipated|proposed|"
    r"projecting|forecasting|if|assuming|"
    r"approximately achievable)\b",
    re.IGNORECASE,
)

_EXTRA_NEGATION = re.compile(
    r"\b(?:hardly|neither|nor|unsuccessfully)\b"
    r"|(?:wasn|weren|hasn|haven|hadn|couldn)"
    r"['’]t\b",
    re.IGNORECASE,
)

# Explicit software testing outcomes.
# A test count alone is not evidence of a successful result.
_TESTING_OUTCOME = re.compile(
    rf"\b(?:achieved|completed)\s+"
    rf"{_NUMBER}\s+"
    rf"(?:passing|successfully\s+passed)\s+"
    r"tests?(?:\s+cases?)?\b"
    r"|"
    rf"\bpassed\s+{_NUMBER}\s+"
    r"(?:(?:unit|integration|functional|regression|"
    r"backend|frontend|automated|end-to-end)\s+)?"
    r"tests?(?:\s+cases?)?\b"
    r"|"
    rf"(?<![\w,.]){_NUMBER}\s+"
    r"tests?(?:\s+cases?)?\s+"
    r"(?:successfully\s+)?passed\b",
    re.IGNORECASE,
)

# Coverage must be explicitly identified as a measurement.
_TEST_COVERAGE_OUTCOME = re.compile(
    rf"\b(?:achieved|attained|reached)\s+"
    rf"{_NUMBER}\s*%\s+"
    r"(?:(?:backend|frontend|overall|unit|integration)\s+)?"
    r"(?:test|code|statement|branch|line|function)\s+"
    r"coverage\b",
    re.IGNORECASE,
)

_DIRECT_OUTCOME_VERBS = frozenset({
    "saved",
    "prevented",
    "eliminated",
    "reduced",
    "cut",
    "decreased",
    "increased",
    "grew",
    "raised",
    "lowered",
    "expanded",
    "achieved",
})

_UNCERTAIN = re.compile(
    r"\b(?:goal|target|planned|plan|aimed|aim|"
    r"hoped|hope|expected|expect|projected|"
    r"forecast|forecasted|will|would|intended)\b",
    re.IGNORECASE,
)

_NEGATION = re.compile(
    r"\b(?:no|not|never|without|failed|unable)\b"
    r"|didn['’]t",
    re.IGNORECASE,
)

_CLAUSE_SEPARATOR = re.compile(r"[;!?]|\.(?=\s|$)")

_LIMITATIONS = [
    (
        "Only text under recognizable Experience, Projects, "
        "or Achievements headings was examined."
    ),
    (
        "Detected outcomes are lexical evidence candidates. "
        "Their accuracy and actual impact were not verified."
    ),
    ("Original document layout and job-specific alignment were not assessed."),
]


def _relevant_lines(text: str) -> tuple[bool, list[str]]:
    """Collect text within relevant recognized sections."""

    observed_section = False
    current_section: str | None = None
    lines: list[str] = []

    for raw_line in text.splitlines():
        line = raw_line.strip()

        if not line:
            continue

        recognized = recognize_section(line)

        if recognized is not None:
            current_section = recognized if recognized in _RELEVANT_SECTIONS else None

            if current_section:
                observed_section = True

            continue

        if current_section is not None:
            lines.append(line)

    return observed_section, lines


def _has_quantified_outcome(line: str) -> bool:
    """Require an explicit lexical outcome-measurement relationship."""

    for clause in _CLAUSE_SEPARATOR.split(line):
        if _UNCERTAIN.search(clause) or _EXTRA_UNCERTAINTY.search(clause):
            continue

        if _NEGATION.search(clause) or _EXTRA_NEGATION.search(clause):
            continue

        if _TESTING_OUTCOME.search(clause):
            return True

        if _TEST_COVERAGE_OUTCOME.search(clause):
            return True

        actions = list(_OUTCOME_VERBS.finditer(clause))

        for index, action in enumerate(actions):
            end = (
                actions[index + 1].start()
                if index + 1 < len(actions)
                else len(clause)
            )

            tail = clause[action.end():end][:90]

            boundary = _RELATION_BREAK.search(tail)

            if boundary:
                tail = tail[:boundary.start()]

            if (
                action.group().casefold() in _DIRECT_OUTCOME_VERBS
                and _DIRECT_METRIC.match(tail)
            ):
                return True

            if _FROM_TO_METRIC.search(tail):
                return True

            if _RELATIONAL_METRIC.search(tail):
                return True

    return False


def assess_quantified_outcome_evidence(
    resume_text: str,
) -> ATSReport:
    """Report explicit, unverified quantified outcome candidates.

    The function does not modify existing resume intelligence,
    calculate an ATS score, or verify real-world achievements.
    """

    text = resume_text.strip()

    if not text:
        return ATSReport(
            score=None,
            findings=[
                ATSFinding(
                    code="quantified_outcome_evidence",
                    status="not_assessed",
                    explanation="No resume text was provided.",
                )
            ],
            limitations=list(_LIMITATIONS),
        )

    observed, lines = _relevant_lines(text)

    candidates: list[str] = []

    for line in lines:
        if _has_quantified_outcome(line) and line not in candidates:
            candidates.append(line)

    if candidates:
        finding = ATSFinding(
            code="quantified_outcome_evidence",
            status="satisfied",
            explanation=(
                "At least one statement contains an explicit "
                "quantified outcome or measurable testing result. "
                "The claim was not independently verified."
            ),
            supporting_text=candidates[:3],
        )

    elif not observed or not lines:
        finding = ATSFinding(
            code="quantified_outcome_evidence",
            status="not_assessed",
            explanation=(
                "No evaluable statements were found beneath "
                "recognized Experience, Projects, or "
                "Achievements headings."
            ),
        )

    else:
        finding = ATSFinding(
            code="quantified_outcome_evidence",
            status="needs_attention",
            explanation=(
                "Relevant section text was present, but no "
                "explicit quantified outcome met the "
                "conservative matching rules. This does not "
                "prove that achievements are absent."
            ),
            recommendation=(
                "Where appropriate, describe genuine results "
                "using verifiable measurements. Do not invent "
                "numbers or achievements."
            ),
        )

    return ATSReport(
        score=None,
        findings=[finding],
        limitations=list(_LIMITATIONS),
    )

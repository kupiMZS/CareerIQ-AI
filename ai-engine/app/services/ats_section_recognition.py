"""Conservative ATS-specific section heading recognition."""

import re
import unicodedata

from app.analyzer import SECTION_ALIASES

MAX_HEADING_LENGTH = 80

_EXTRA_ALIASES = {
    "technical competencies": "skills",
    "core competencies": "skills",
    "professional skills": "skills",
    "technical proficiencies": "skills",
    "technical expertise": "skills",
    "areas of expertise": "skills",
    "skills and competencies": "skills",
    "educational background": "education",
    "educational qualifications": "education",
    "academic qualifications": "education",
    "academic history": "education",
    "academic credentials": "education",
    "employment history": "experience",
    "career history": "experience",
    "professional background": "experience",
    "work history": "experience",
    "professional employment": "experience",
    "selected projects": "projects",
    "personal projects": "projects",
    "academic projects": "projects",
    "professional achievements": "achievements",
    "key achievements": "achievements",
    "professional summary": "summary",
    "career objective": "summary",
    "professional development": "training",
    "certificates": "certifications",
    "professional certifications": "certifications",
    "additional information": "additional_information",
    "volunteer experience": "volunteering",
    "professional memberships": "memberships",
}

# Explicit ATS-only semantic overrides.
# The legacy analyzer mapping remains unchanged.
_ATS_ALIAS_OVERRIDES = {
    "awards and honors": "awards",
    "awards and honours": "awards",
}

# Preserve legacy precedence except for reviewed ATS overrides.
_ATS_ALIASES = {
    **_EXTRA_ALIASES,
    **SECTION_ALIASES,
    **_ATS_ALIAS_OVERRIDES,
}

_NUMBER_PREFIX = re.compile(
    r"^(?:\d{1,2}[.)]|\(\d{1,2}\))\s+"
)

_MARKDOWN_PREFIX = re.compile(r"^#{1,6}\s+")

_DECORATIVE_EDGE = re.compile(r"^[=*_~\-—–]+|[=*_~\-—–]+$")


def normalize_heading(raw_line: str) -> str:
    """Normalize bounded heading formatting without matching prose."""

    line = raw_line.strip()

    if not line or len(line) > MAX_HEADING_LENGTH:
        return ""

    if len(line.splitlines()) != 1:
        return ""

    line = unicodedata.normalize("NFKC", line)

    line = _MARKDOWN_PREFIX.sub("", line)
    line = _NUMBER_PREFIX.sub("", line)
    line = _DECORATIVE_EDGE.sub("", line).strip()

    line = line.removesuffix(":").strip()
    line = _DECORATIVE_EDGE.sub("", line).strip()

    return " ".join(line.casefold().split())


def recognize_section(raw_line: str) -> str | None:
    """Recognize an explicitly labeled resume section."""

    heading = normalize_heading(raw_line)

    if not heading:
        return None

    return _ATS_ALIASES.get(heading)

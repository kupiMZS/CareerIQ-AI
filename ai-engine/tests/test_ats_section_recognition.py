import pytest

from app.analyzer import SECTION_ALIASES, analyze_resume
from app.services.ats_achievement_evidence import (
    assess_quantified_outcome_evidence,
)
from app.services.ats_report_builder import build_ats_report
from app.services.ats_assessment import (
    assess_resume_section_content,
    assess_resume_structure,
)
from app.services.ats_section_recognition import (
    normalize_heading,
    recognize_section,
)


@pytest.mark.parametrize(
    "heading, expected",
    [
        ("Skills", "skills"),
        ("SKILLS:", "skills"),
        ("Technical Skills", "skills"),
        ("Technical   Competencies", "skills"),
        ("Core Competencies", "skills"),
        ("Professional Skills", "skills"),
        ("Technical Proficiencies", "skills"),
        ("Technical Expertise", "skills"),
        ("Skills and Competencies", "skills"),
        ("Educational Background", "education"),
        ("Academic Qualifications", "education"),
        ("Academic History", "education"),
        ("Academic Credentials", "education"),
        ("Employment History", "experience"),
        ("Career History", "experience"),
        ("Professional Background", "experience"),
        ("Work History", "experience"),
        ("Selected Projects", "projects"),
        ("Personal Projects", "projects"),
        ("Academic Projects", "projects"),
        ("Key Achievements", "achievements"),
        ("1. Skills", "skills"),
        ("2) Education", "education"),
        ("(3) Experience", "experience"),
        ("## Skills", "skills"),
        ("**Education**", "education"),
        ("--- Experience ---", "experience"),
        ("SKILLS：", "skills"),
        ("Technical\u00a0Skills", "skills"),
        ("ＳＫＩＬＬＳ", "skills"),
    ],
)
def test_explicit_heading_variations(heading, expected):
    assert recognize_section(heading) == expected


@pytest.mark.parametrize(
    "text",
    [
        "",
        "   ",
        "Skills include Python and Docker.",
        "Experienced software developer.",
        "Education is important.",
        "Experience with Python.",
        "I developed professional skills.",
        "Skills: Python, SQL, Docker",
        "Education: Computer Science",
        "Skills\nPython",
        "2019. Experience",
        "A" * 81,
    ],
)
def test_prose_is_not_misclassified_as_heading(text):
    assert recognize_section(text) is None


def test_legacy_aliases_remain_supported():
    explicit_ats_overrides = {
        "awards and honors": "awards",
        "awards and honours": "awards",
    }

    for heading, expected in SECTION_ALIASES.items():
        assert recognize_section(heading) == (
            explicit_ats_overrides.get(heading, expected)
        )


def test_original_heading_evidence_is_preserved():
    report = assess_resume_structure(
        "## Technical Competencies"
    )

    findings = {
        finding.code: finding
        for finding in report.findings
    }

    assert findings["section_skills"].status == "satisfied"
    assert findings["section_skills"].supporting_text == [
        "## Technical Competencies"
    ]


def test_new_aliases_work_in_structure_and_content():
    text = (
        "Technical Competencies\n"
        "Python and Docker\n"
        "Academic Qualifications\n"
        "BSc Computer Science\n"
        "Employment History\n"
        "Software Developer"
    )

    structure = assess_resume_structure(text)
    content = assess_resume_section_content(text)

    assert all(
        finding.status == "satisfied"
        for finding in structure.findings
        if finding.code.startswith("section_")
    )

    assert all(
        finding.status == "satisfied"
        for finding in content.findings
    )

    assert structure.score is None
    assert content.score is None


@pytest.mark.parametrize(
    "boundary",
    [
        "Selected Projects",
        "Professional Certifications",
        "Professional Development",
        "Volunteer Experience",
        "Additional Information",
        "Professional Memberships",
        "## Professional Summary",
    ],
)
def test_new_section_boundaries_prevent_content_leakage(boundary):
    report = assess_resume_section_content(
        f"Skills\n{boundary}\nPython"
    )

    findings = {
        finding.code: finding
        for finding in report.findings
    }

    assert (
        findings["section_skills_content"].status
        == "needs_attention"
    )


def test_duplicate_formatted_headings_can_supply_content():
    report = assess_resume_section_content(
        "Skills\nTBD\n## Technical Competencies\nPython"
    )

    findings = {
        finding.code: finding
        for finding in report.findings
    }

    finding = findings["section_skills_content"]

    assert finding.status == "satisfied"
    assert finding.supporting_text == ["Python"]


def test_normalization_is_deterministic():
    text = "## Technical   Competencies:"

    assert normalize_heading(text) == "technical competencies"
    assert normalize_heading(text) == normalize_heading(text)


def test_legacy_analysis_and_alias_mapping_are_not_mutated():
    text = (
        "Alex Example\n"
        "alex@example.test\n"
        "Technical Competencies\n"
        "Python\n"
        "Employment History\n"
        "Software Developer"
    )

    before = analyze_resume(text)
    aliases_before = dict(SECTION_ALIASES)

    assess_resume_structure(text)
    assess_resume_section_content(text)

    assert analyze_resume(text) == before
    assert SECTION_ALIASES == aliases_before


def _achievement(text):
    report = assess_quantified_outcome_evidence(text)

    assert report.score is None
    assert len(report.findings) == 1

    return report.findings[0]


@pytest.mark.parametrize(
    "heading",
    [
        "Employment History",
        "Career History",
        "Professional Background",
        "Work History",
        "Selected Projects",
        "Academic Projects",
        "Personal Projects",
        "Key Achievements",
        "Professional Achievements",
        "## Experience",
        "1. Experience",
        "**Experience**",
        "--- Projects ---",
        "EXPERIENCE：",
        "ＥＸＰＥＲＩＥＮＣＥ",
    ],
)
def test_achievement_extended_headings(heading):
    evidence = "Reduced processing time by 25%."

    finding = _achievement(f"{heading}\n{evidence}")

    assert finding.status == "satisfied"
    assert finding.supporting_text == [evidence]


@pytest.mark.parametrize(
    "boundary",
    [
        "Technical Competencies",
        "Academic Qualifications",
        "Professional Certifications",
        "Professional Development",
        "Volunteer Experience",
        "Additional Information",
        "Professional Memberships",
        "## Professional Summary",
    ],
)
def test_achievement_respects_new_section_boundaries(boundary):
    text = (
        "Experience\n"
        "Worked on internal systems.\n"
        f"{boundary}\n"
        "Reduced processing time by 25%."
    )

    finding = _achievement(text)

    assert finding.status == "needs_attention"
    assert finding.supporting_text == []


@pytest.mark.parametrize(
    "boundary",
    [
        "Awards and Honors",
        "Awards and Honours",
    ],
)
def test_award_headings_are_conservative_boundaries(boundary):
    assert recognize_section(boundary) not in {
        "experience",
        "projects",
        "achievements",
    }

    text = (
        "Experience\n"
        "Worked on internal systems.\n"
        f"{boundary}\n"
        "Improved performance by 30%."
    )

    finding = _achievement(text)

    assert finding.status == "needs_attention"
    assert finding.supporting_text == []


@pytest.mark.parametrize(
    "statement",
    [
        "Planned to reduce processing time by 25%.",
        "Expected to reduce errors by 20%.",
        "Did not reduce errors by 20%.",
        "Reduced processing time.",
        "Processed 200 transactions.",
    ],
)
def test_extended_headings_do_not_relax_evidence_rules(statement):
    finding = _achievement(
        f"## Employment History\n{statement}"
    )

    assert finding.status == "needs_attention"
    assert finding.supporting_text == []


def test_prose_does_not_open_achievement_section():
    finding = _achievement(
        "Employment history is available on request.\n"
        "Reduced processing time by 25%."
    )

    assert finding.status == "not_assessed"


def test_empty_extended_achievement_section():
    finding = _achievement(
        "Selected Projects\nTechnical Competencies\nPython"
    )

    assert finding.status == "not_assessed"


def test_achievement_can_resume_after_unrelated_section():
    finding = _achievement(
        "Employment History\n"
        "Worked on internal systems.\n"
        "Technical Competencies\n"
        "Improved performance by 30%.\n"
        "Selected Projects\n"
        "Reduced errors by 25%."
    )

    assert finding.status == "satisfied"
    assert finding.supporting_text == [
        "Reduced errors by 25%."
    ]


def test_three_evaluators_share_extended_heading_recognition():
    text = (
        "Alex Example\n"
        "alex@example.test\n"
        "## Technical Competencies\n"
        "Python and Docker\n"
        "2. Academic Qualifications\n"
        "BSc Computer Science\n"
        "**Employment History**\n"
        "Reduced processing time by 25%."
    )

    report = build_ats_report(text)

    assert report.report_version == "ats-v1"
    assert report.score is None

    assert [finding.code for finding in report.findings] == [
        "contact_email",
        "section_skills",
        "section_education",
        "section_experience",
        "section_skills_content",
        "section_education_content",
        "section_experience_content",
        "quantified_outcome_evidence",
    ]

    assert all(
        finding.status == "satisfied"
        for finding in report.findings
    )

    findings = {
        finding.code: finding
        for finding in report.findings
    }

    assert findings["section_experience"].supporting_text == [
        "**Employment History**"
    ]

    assert findings["quantified_outcome_evidence"].supporting_text == [
        "Reduced processing time by 25%."
    ]


def test_extended_achievement_recognition_is_deterministic():
    text = "Selected Projects\nReduced errors by 25%."

    assert (
        build_ats_report(text).model_dump()
        == build_ats_report(text).model_dump()
    )


def test_sparse_input_policy_remains_active():
    report = build_ats_report("Example resume text only")

    assert report.score is None
    assert len(report.findings) == 8

    assert all(
        finding.status == "not_assessed"
        for finding in report.findings
    )

    assert any(
        "Very little readable resume text" in limitation
        for limitation in report.limitations
    )


def test_award_override_is_ats_specific():
    assert SECTION_ALIASES["awards and honors"] == "achievements"

    assert recognize_section("Awards and Honors") == "awards"
    assert recognize_section("Awards and Honours") == "awards"

    assert SECTION_ALIASES["awards and honors"] == "achievements"


def test_award_override_supports_heading_formatting():
    assert recognize_section("## Awards and Honors") == "awards"

    assert recognize_section("**Awards and Honours**") == "awards"

    assert recognize_section("1. Awards and Honors:") == "awards"

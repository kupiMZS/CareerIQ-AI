import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.ats import ATSFinding
from app.services.ats_input_sufficiency import (
    SPARSE_INPUT_LIMITATION,
    apply_sparse_input_policy,
    is_extremely_sparse_input,
)
from app.services.ats_report_builder import build_ats_report


@pytest.mark.parametrize(
    "text",
    [
        "Example resume text only",
        "Placeholder",
        "One two three four five",
        "  Example resume text only  ",
        "Example   resume   text   only",
        "Example resume text only\n",
    ],
)
def test_extremely_sparse_input_is_detected(text):
    assert is_extremely_sparse_input(text)


@pytest.mark.parametrize(
    "text",
    [
        "",
        "   ",
        "One two three four five six",
        "Skills\nPython",
        "Skills\nEducation\nExperience",
        "Experience\nReduced errors by 20%.",
    ],
)
def test_other_inputs_do_not_trigger_sparse_policy(text):
    assert not is_extremely_sparse_input(text)


def test_sparse_resume_has_no_unsupported_negative_findings():
    report = build_ats_report("Example resume text only")

    assert report.report_version == "ats-v1"
    assert report.score is None
    assert len(report.findings) == 8

    assert all(
        finding.status == "not_assessed"
        for finding in report.findings
    )

    assert all(
        finding.recommendation is None
        for finding in report.findings
    )

    assert SPARSE_INPUT_LIMITATION in report.limitations


def test_sparse_input_preserves_detected_email():
    report = build_ats_report("alex@example.test")

    findings = {
        finding.code: finding
        for finding in report.findings
    }

    assert findings["contact_email"].status == "satisfied"

    assert findings["contact_email"].supporting_text == [
        "alex@example.test"
    ]

    assert all(
        finding.status == "not_assessed"
        for code, finding in findings.items()
        if code != "contact_email"
    )

    assert SPARSE_INPUT_LIMITATION in report.limitations


def test_sparse_input_preserves_detected_heading():
    report = build_ats_report("Skills")

    findings = {
        finding.code: finding
        for finding in report.findings
    }

    assert findings["section_skills"].status == "satisfied"
    assert SPARSE_INPUT_LIMITATION in report.limitations


def test_normal_resume_remains_unchanged():
    report = build_ats_report(
        "Alex Example\n"
        "alex@example.test\n"
        "Skills\n"
        "Python and SQL\n"
        "Education\n"
        "Computer Science\n"
        "Experience\n"
        "Reduced errors by 20%."
    )

    assert len(report.findings) == 8

    assert all(
        finding.status == "satisfied"
        for finding in report.findings
    )

    assert SPARSE_INPUT_LIMITATION not in report.limitations
    assert report.score is None


def test_existing_empty_section_behavior_is_preserved():
    report = build_ats_report(
        "Skills\nEducation\nExperience"
    )

    findings = {
        finding.code: finding
        for finding in report.findings
    }

    assert findings["section_skills_content"].status == "needs_attention"
    assert findings["section_education_content"].status == "needs_attention"
    assert findings["section_experience_content"].status == "needs_attention"

    assert SPARSE_INPUT_LIMITATION not in report.limitations


def test_policy_does_not_mutate_component_findings():
    original = ATSFinding(
        code="contact_email",
        status="needs_attention",
        explanation="Contact email was not detected.",
        recommendation="Include a contact email.",
    )

    findings = [original]
    limitations = ["Existing limitation."]

    before = original.model_dump()

    result, result_limitations = apply_sparse_input_policy(
        "Example resume text only",
        findings,
        limitations,
    )

    assert original.model_dump() == before
    assert limitations == ["Existing limitation."]
    assert result[0].status == "not_assessed"
    assert result[0].recommendation is None
    assert SPARSE_INPUT_LIMITATION in result_limitations


def test_policy_preserves_negative_finding_with_explicit_evidence():
    finding = ATSFinding(
        code="example",
        status="needs_attention",
        explanation="Explicit placeholder was detected.",
        supporting_text=["TBD"],
    )

    result, _ = apply_sparse_input_policy(
        "TBD",
        [finding],
        [],
    )

    assert result[0].model_dump() == finding.model_dump()


def test_policy_deduplicates_sparse_limitation():
    _, limitations = apply_sparse_input_policy(
        "Example resume text only",
        [],
        [SPARSE_INPUT_LIMITATION],
    )

    assert limitations.count(SPARSE_INPUT_LIMITATION) == 1


def test_sparse_assessment_is_deterministic():
    text = "Example resume text only"

    assert (
        build_ats_report(text).model_dump()
        == build_ats_report(text).model_dump()
    )


def test_sparse_input_endpoint_preserves_response_contract():
    with TestClient(app) as client:
        response = client.post(
            "/analyze/ats",
            json={"resume_text": "Example resume text only"},
        )

    assert response.status_code == 200

    report = response.json()

    assert set(report) == {
        "report_version",
        "score",
        "findings",
        "limitations",
    }

    assert report["report_version"] == "ats-v1"
    assert report["score"] is None
    assert len(report["findings"]) == 8

    assert all(
        finding["status"] == "not_assessed"
        for finding in report["findings"]
    )

    assert SPARSE_INPUT_LIMITATION in report["limitations"]


def test_empty_endpoint_input_validation_is_unchanged():
    with TestClient(app) as client:
        response = client.post(
            "/analyze/ats",
            json={"resume_text": ""},
        )

    assert response.status_code == 422

import pytest

from app.analyzer import analyze_resume
from app.services.ats_achievement_evidence import (
    assess_quantified_outcome_evidence,
)
from app.services.ats_report_builder import build_ats_report


def _finding(statement):
    report = assess_quantified_outcome_evidence(
        "Experience\n" + statement
    )

    assert report.score is None
    assert len(report.findings) == 1

    return report.findings[0]


@pytest.mark.parametrize(
    "statement",
    [
        "Reduced processing time by 35%.",
        "Improved response time by 4 hours.",
        "Reduced latency by 150 ms.",
        "Reduced latency from 500 ms to 200 ms.",
        "Reduced latency from 500 to 200 ms.",
        "Improved uptime from 95% to 99.9%.",
        "Improved accuracy to 98%.",
        "Increased throughput by 2x.",
        "Increased throughput by 2×.",
        "Saved $20,000 annually.",
        "Saved BDT 50,000.",
        "Saved approximately $3,000.",
        "Prevented 100 errors.",
        "Eliminated 25 defects.",
        "Reduced costs by 15% in 2025.",
        "Shortened delivery time by 2 weeks.",
        "Reduced storage usage by 10 GB.",
        "Increased completed requests by 500 requests.",
        "Increased active users by 1,000 users.",
        "Reduced error rate by approximately 20%.",
        "Improved accuracy by 5 percentage points.",
    ],
)
def test_explicit_quantified_outcomes(statement):
    finding = _finding(statement)

    assert finding.status == "satisfied"
    assert finding.supporting_text == [statement]


@pytest.mark.parametrize(
    "statement",
    [
        "Managed a $50,000 budget.",
        "Handled 100 customer requests.",
        "Worked from 2022 to 2025.",
        "Improved software using Python 3.12.",
        "Improved the application while managing 100 users.",
        "Improved the system and handled 100 users.",
        "Reduced errors; managed a $50,000 budget.",
        "Improved operations, supported 100 users.",
        "Reduced errors while managing a $5,000 budget.",
        "Improved the platform using a $10,000 budget.",
        "Improved the application with 100 users.",
        "Improved software during 2 years.",
        "Improved software and maintained 100 records.",
        "Improved software version 3.12.",
        "Reduced errors in 2025.",
        "Improved the application after serving 100 users.",
        "Improved software before managing 100 users.",
        "Improved operations because we handled 100 users.",
        "Improved reliability while costs increased.",
        "Reduced processing time.",
    ],
)
def test_unrelated_numbers_are_not_outcomes(statement):
    finding = _finding(statement)

    assert finding.status == "needs_attention"
    assert finding.supporting_text == []


@pytest.mark.parametrize(
    "statement",
    [
        "Could have reduced costs by 25%.",
        "Might have improved accuracy by 10%.",
        "May have reduced latency by 50%.",
        "Would have saved $5,000.",
        "Expected to reduce errors by 20%.",
        "Estimated savings could have reached $3,000.",
        "Potentially reduced costs by 15%.",
        "Hypothetical improvement reduced latency by 20%.",
        "If implemented, reduced costs by 25%.",
        "Planned to save $20,000.",
        "Did not reduce errors by 10%.",
        "Never reduced costs by 20%.",
        "Unsuccessfully reduced costs by 10%.",
        "Couldn't have reduced costs by 20%.",
        "Hadn't reduced errors by 20%.",
    ],
)
def test_uncertain_and_negated_outcomes(statement):
    finding = _finding(statement)

    assert finding.status == "needs_attention"
    assert finding.supporting_text == []


def test_independent_valid_clause_survives():
    statement = (
        "Managed a $5,000 budget; "
        "reduced processing time by 20%."
    )

    finding = _finding(statement)

    assert finding.status == "satisfied"
    assert finding.supporting_text == [statement]


def test_unrelated_responsibility_cannot_supply_metric():
    finding = _finding(
        "Reduced errors and managed "
        "a budget increased to $5,000."
    )

    # The explicit second outcome is still a lexical
    # candidate. Its business value is not verified.
    assert finding.status == "satisfied"


def test_outcomes_remain_deduplicated_and_bounded():
    report = assess_quantified_outcome_evidence(
        "Experience\n"
        "Reduced errors by 20%.\n"
        "Reduced errors by 20%.\n"
        "Saved $3,000.\n"
        "Reduced latency by 100 ms.\n"
        "Improved accuracy by 10%."
    )

    assert report.findings[0].supporting_text == [
        "Reduced errors by 20%.",
        "Saved $3,000.",
        "Reduced latency by 100 ms.",
    ]


def test_new_evidence_rules_respect_section_boundaries():
    report = assess_quantified_outcome_evidence(
        "Experience\n"
        "Worked on internal systems.\n"
        "## Technical Competencies\n"
        "Reduced latency from 500 ms to 200 ms."
    )

    assert report.findings[0].status == "needs_attention"
    assert report.findings[0].supporting_text == []


def test_extended_heading_support_remains_active():
    report = assess_quantified_outcome_evidence(
        "## Employment History\n"
        "Reduced latency by 150 ms."
    )

    assert report.findings[0].status == "satisfied"


def test_report_contract_remains_unscored():
    report = build_ats_report(
        "Alex Example\n"
        "alex@example.test\n"
        "Skills\nPython\n"
        "Education\nBSc Computer Science\n"
        "Experience\nReduced latency by 150 ms."
    )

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


def test_sparse_input_policy_remains_active():
    report = build_ats_report("Example resume text only")

    assert len(report.findings) == 8

    assert all(
        finding.status == "not_assessed"
        for finding in report.findings
    )


def test_legacy_analyzer_remains_unchanged():
    text = (
        "Experience\n"
        "Reduced latency from 500 ms to 200 ms."
    )

    before = analyze_resume(text)

    assess_quantified_outcome_evidence(text)

    assert analyze_resume(text) == before


def test_evidence_quality_is_deterministic():
    text = (
        "Experience\n"
        "Improved operations while managing 100 users.\n"
        "Reduced latency by 150 ms."
    )

    assert (
        build_ats_report(text).model_dump()
        == build_ats_report(text).model_dump()
    )



@pytest.mark.parametrize(
    "statement",
    [
        "Increased active users by 1,000 users.",
        "Prevented 1,250 errors.",
        "Eliminated 12,500 defects.",
        "Increased throughput by 1,000,000 requests.",
        "Saved $20,000 annually.",
        "Saved $1,250.50.",
        "Saved BDT 50,000.",
        "Reduced costs by $12,500.",
        "Reduced latency from 1,500 ms to 500 ms.",
        "Reduced latency from 2,000 to 1,000 ms.",
        "Increased active users by 1,000 users, while managing a team.",
        "Reduced costs by 25%, while managing a team.",
    ],
)
def test_grouped_numeric_measurements(statement):
    finding = _finding(statement)

    assert finding.status == "satisfied"
    assert finding.supporting_text == [statement]


@pytest.mark.parametrize(
    "statement",
    [
        "Increased active users by 1,00 users.",
        "Prevented 12,34 errors.",
        "Saved $20,00.",
        "Saved $1,00,000.",
        "Saved $500abc.",
        "Saved $1,000.25abc.",
        "Reduced costs by 20%abc.",
        "Improved operations, managed 1,000 users.",
        "Improved software, using a $20,000 budget.",
        "Reduced errors, handled 1,000 requests.",
    ],
)
def test_invalid_or_unrelated_numeric_measurements(statement):
    finding = _finding(statement)

    assert finding.status == "needs_attention"
    assert finding.supporting_text == []


@pytest.mark.parametrize(
    "tail, expected",
    [
        (" $20,000 annually.", " $20,000"),
        (" $1,250.50.", " $1,250.50"),
        (" BDT 50,000.", " BDT 50,000"),
        (" 1,000 users.", " 1,000 users"),
    ],
)
def test_direct_metric_matches_complete_value(tail, expected):
    from app.services.ats_achievement_evidence import (
        _DIRECT_METRIC,
        _RELATION_BREAK,
    )

    boundary = _RELATION_BREAK.search(tail)

    if boundary:
        tail = tail[:boundary.start()]

    match = _DIRECT_METRIC.match(tail)

    assert match is not None
    assert match.group() == expected


def test_numeric_commas_do_not_disable_clause_boundaries():
    from app.services.ats_achievement_evidence import (
        _RELATION_BREAK,
    )

    tail = " by 1,000 users, managed another project."

    boundary = _RELATION_BREAK.search(tail)

    assert boundary is not None

    assert tail[:boundary.start()] == " by 1,000 users"



@pytest.mark.parametrize(
    "statement",
    [
        "Achieved 150 passing tests.",
        "Achieved 1,250 passing tests.",
        "Achieved 80 passing test cases.",
        "Completed 150 passing tests.",
        "Achieved 60 successfully passed tests.",
        "Passed 80 test cases.",
        "Passed 200 tests.",
        "Passed 1,500 tests.",
        "150 tests passed.",
        "80 test cases successfully passed.",
        "Achieved 95% test coverage.",
        "Achieved 96.5% statement coverage.",
        "Reached 90% branch coverage.",
        "Attained 92% code coverage.",
        "Achieved 95% backend statement coverage.",
        "Achieved 90% frontend line coverage.",
        (
            "Achieved 150 passing tests "
            "(100 service tests, 50 interface tests) "
            "with 90% statement coverage."
        ),
        (
            "Achieved 150 passing tests "
            "(100 service tests via Framework A, "
            "50 interface tests via Framework B) "
            "at 90% / 95% statement"
        ),
    ],
)
def test_explicit_testing_achievements(statement):
    finding = _finding(statement)

    assert finding.status == "satisfied"
    assert finding.supporting_text == [statement]


@pytest.mark.parametrize(
    "statement",
    [
        "Managed 150 test cases.",
        "Executed 150 tests.",
        "Created 150 test cases.",
        "Achieved a milestone while running 150 tests.",
        "Achieved project completion using 150 tests.",
        "Achieved excellent results with 150 tests.",
        "Improved software while managing 150 tests.",
        "Achieved certification with a $5,000 budget.",
        "Achieved 95% of the planned test coverage.",
        "Passed a course containing 150 tests.",
        "150 tests failed.",
        "Achieved 1,00 passing tests.",
        "Passed 12,34 tests.",
        "Achieved 95%abc test coverage.",
        "Planned to achieve 95% test coverage.",
        "Could have achieved 150 passing tests.",
        "Did not achieve 150 passing tests.",
        "Never passed 150 tests.",
        "Expected 150 tests passed.",
        "Target: 150 tests passed.",
        "150 tests passed if the changes are implemented.",
        "Potentially achieved 95% statement coverage.",
        "Did not achieve 95% test coverage.",
    ],
)
def test_testing_activity_is_not_successful_outcome(statement):
    finding = _finding(statement)

    assert finding.status == "needs_attention"
    assert finding.supporting_text == []


def test_testing_outcomes_respect_section_boundaries():
    report = assess_quantified_outcome_evidence(
        "Experience\n"
        "Worked on internal systems.\n"
        "Skills\n"
        "Achieved 150 passing tests."
    )

    assert report.findings[0].status == "needs_attention"
    assert report.findings[0].supporting_text == []


def test_testing_outcomes_respect_awards_boundary():
    report = assess_quantified_outcome_evidence(
        "Experience\n"
        "Worked on internal systems.\n"
        "Awards and Honors\n"
        "Achieved 95% statement coverage."
    )

    assert report.findings[0].status == "needs_attention"


def test_testing_evidence_remains_bounded_and_unique():
    report = assess_quantified_outcome_evidence(
        "Projects\n"
        "Achieved 150 passing tests.\n"
        "Achieved 150 passing tests.\n"
        "Achieved 95% statement coverage.\n"
        "Passed 100 integration tests.\n"
        "Reduced latency by 100 ms."
    )

    evidence = report.findings[0].supporting_text

    assert len(evidence) == 3
    assert len(set(evidence)) == 3


def test_testing_outcomes_preserve_unscored_contract():
    report = build_ats_report(
        "Example Candidate\n"
        "candidate@example.test\n"
        "Skills\nPython\n"
        "Education\nBSc\n"
        "Projects\n"
        "Achieved 150 passing tests."
    )

    assert report.score is None
    assert report.report_version == "ats-v1"
    assert len(report.findings) == 8

    assert report.findings[-1].status == "satisfied"


def test_testing_outcomes_do_not_relax_hypothetical_rules():
    finding = _finding(
        "Could have achieved 150 passing tests; "
        "planned to improve coverage by 20%."
    )

    assert finding.status == "needs_attention"
    assert finding.supporting_text == []



def test_general_outcome_is_not_testing_evidence():
    from app.services.ats_achievement_evidence import (
        _TESTING_OUTCOME,
        _TEST_COVERAGE_OUTCOME,
    )

    statement = "Achieved 95% attendance."

    assert _TESTING_OUTCOME.search(statement) is None
    assert _TEST_COVERAGE_OUTCOME.search(statement) is None

    finding = _finding(statement)

    assert finding.status == "satisfied"
    assert finding.supporting_text == [statement]


def test_testing_matchers_require_explicit_testing_results():
    from app.services.ats_achievement_evidence import (
        _TESTING_OUTCOME,
        _TEST_COVERAGE_OUTCOME,
    )

    assert _TESTING_OUTCOME.search(
        "Achieved 150 passing tests."
    )

    assert _TEST_COVERAGE_OUTCOME.search(
        "Achieved 95% statement coverage."
    )

    for statement in (
        "Achieved 95% attendance.",
        "Achieved 95% customer satisfaction.",
        "Executed 150 tests.",
        "Managed 150 test cases.",
        "Achieved a milestone with 150 tests.",
    ):
        assert _TESTING_OUTCOME.search(statement) is None
        assert _TEST_COVERAGE_OUTCOME.search(statement) is None

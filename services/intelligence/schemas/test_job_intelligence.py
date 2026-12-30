
import pytest
from pydantic import ValidationError

from schemas.job_intelligence import (
    Evidence,
    ExperienceRequirement,
    ExtractedStatement,
    JobIntelligence,
    SalaryInformation,
    SalaryPeriod,
    Seniority,
    Skill,
    SkillCategory,
    WorkMode,
    EmploymentType,
)


# --------------------------------------------------
# JobIntelligence tests
# --------------------------------------------------

def test_job_intelligence_default_values():
    job = JobIntelligence()

    assert job.seniority == Seniority.UNKNOWN
    assert job.work_mode == WorkMode.UNKNOWN
    assert job.employment_type == EmploymentType.UNKNOWN
    assert job.required_skills == []
    assert job.preferred_skills == []
    assert job.inferred_skills == []
    assert job.responsibilities == []
    assert job.qualifications == []
    assert job.salary is None


def test_job_intelligence_lists_are_independent():
    job1 = JobIntelligence()
    job2 = JobIntelligence()

    job1.required_skills.append(
        Skill(
            name="Go",
            category=SkillCategory.PROGRAMMING_LANGUAGE,
            evidence=Evidence(quote="Experience with Go"),
        )
    )

    assert len(job1.required_skills) == 1
    assert len(job2.required_skills) == 0


def test_job_intelligence_rejects_extra_fields():
    with pytest.raises(ValidationError):
        JobIntelligence(unexpected_field="value")


# --------------------------------------------------
# ExperienceRequirement tests
# --------------------------------------------------

def test_experience_valid_range():
    experience = ExperienceRequirement(
        minimum_years=3,
        maximum_years=5,
    )

    assert experience.minimum_years == 3
    assert experience.maximum_years == 5


def test_experience_negative_minimum_years():
    with pytest.raises(ValidationError):
        ExperienceRequirement(minimum_years=-9)


def test_experience_negative_maximum_years():
    with pytest.raises(ValidationError):
        ExperienceRequirement(maximum_years=-2)


def test_experience_invalid_range():
    with pytest.raises(ValidationError):
        ExperienceRequirement(
            minimum_years=9,
            maximum_years=4,
        )


def test_experience_accepts_missing_bounds():
    experience = ExperienceRequirement()

    assert experience.minimum_years is None
    assert experience.maximum_years is None


def test_experience_accepts_equal_bounds():
    experience = ExperienceRequirement(
        minimum_years=3,
        maximum_years=3,
    )

    assert experience.minimum_years == experience.maximum_years


# --------------------------------------------------
# SalaryInformation tests
# --------------------------------------------------

def test_salary_valid_range():
    salary = SalaryInformation(
        minimum=2000000,
        maximum=3000000,
        currency="INR",
        period=SalaryPeriod.YEAR,
        evidence=Evidence(quote="Salary range: 20-30 LPA"),
    )

    assert salary.minimum == 2000000
    assert salary.maximum == 3000000
    assert salary.currency == "INR"
    assert salary.period == SalaryPeriod.YEAR


def test_salary_rejects_negative_minimum():
    with pytest.raises(ValidationError):
        SalaryInformation(
            minimum=-1000,
            currency="INR",
            period=SalaryPeriod.YEAR,
            evidence=Evidence(quote="Salary information"),
        )


def test_salary_rejects_negative_maximum():
    with pytest.raises(ValidationError):
        SalaryInformation(
            maximum=-1000,
            currency="INR",
            period=SalaryPeriod.YEAR,
            evidence=Evidence(quote="Salary information"),
        )


def test_salary_rejects_invalid_range():
    with pytest.raises(ValidationError):
        SalaryInformation(
            minimum=3000000,
            maximum=2000000,
            currency="INR",
            period=SalaryPeriod.YEAR,
            evidence=Evidence(quote="Salary range: 30-20 LPA"),
        )


def test_salary_requires_at_least_one_bound():
    with pytest.raises(ValidationError):
        SalaryInformation(
            currency="INR",
            period=SalaryPeriod.YEAR,
            evidence=Evidence(quote="Competitive salary"),
        )


def test_salary_accepts_only_minimum():
    salary = SalaryInformation(
        minimum=2000000,
        currency="INR",
        period=SalaryPeriod.YEAR,
        evidence=Evidence(quote="Minimum salary: 20 LPA"),
    )

    assert salary.minimum == 2000000
    assert salary.maximum is None


def test_salary_accepts_only_maximum():
    salary = SalaryInformation(
        maximum=3000000,
        currency="INR",
        period=SalaryPeriod.YEAR,
        evidence=Evidence(quote="Salary up to 30 LPA"),
    )

    assert salary.minimum is None
    assert salary.maximum == 3000000


# --------------------------------------------------
# Evidence tests
# --------------------------------------------------

def test_evidence_accepts_valid_quote():
    evidence = Evidence(quote="Experience with Golang")

    assert evidence.quote == "Experience with Golang"


def test_evidence_rejects_empty_quote():
    with pytest.raises(ValidationError):
        Evidence(quote="")


def test_evidence_strips_whitespace():
    evidence = Evidence(quote="  Experience with Go  ")

    assert evidence.quote == "Experience with Go"


# --------------------------------------------------
# Skill tests
# --------------------------------------------------

def test_skill_accepts_valid_input():
    skill = Skill(
        name="Golang",
        category=SkillCategory.PROGRAMMING_LANGUAGE,
        evidence=Evidence(quote="Strong experience with Golang"),
        confidence=0.95,
    )

    assert skill.name == "Golang"
    assert skill.category == SkillCategory.PROGRAMMING_LANGUAGE
    assert skill.confidence == 0.95


def test_skill_rejects_empty_name():
    with pytest.raises(ValidationError):
        Skill(
            name="",
            evidence=Evidence(quote="Experience with Go"),
        )


def test_skill_rejects_confidence_below_zero():
    with pytest.raises(ValidationError):
        Skill(
            name="Go",
            evidence=Evidence(quote="Experience with Go"),
            confidence=-0.1,
        )


def test_skill_rejects_confidence_above_one():
    with pytest.raises(ValidationError):
        Skill(
            name="Go",
            evidence=Evidence(quote="Experience with Go"),
            confidence=1.5,
        )


def test_skill_accepts_missing_confidence():
    skill = Skill(
        name="Go",
        evidence=Evidence(quote="Experience with Go"),
    )

    assert skill.confidence is None


# --------------------------------------------------
# ExtractedStatement tests
# --------------------------------------------------

def test_extracted_statement_valid():
    statement = ExtractedStatement(
        text="Build scalable backend services",
        evidence=Evidence(
            quote="Responsible for building scalable backend services"
        ),
    )

    assert statement.text == "Build scalable backend services"


def test_extracted_statement_rejects_empty_text():
    with pytest.raises(ValidationError):
        ExtractedStatement(
            text="",
            evidence=Evidence(quote="Some evidence"),
        )


# --------------------------------------------------
# Enum validation tests
# --------------------------------------------------

def test_job_intelligence_rejects_invalid_seniority():
    with pytest.raises(ValidationError):
        JobIntelligence(seniority="super_senior")


def test_job_intelligence_rejects_invalid_work_mode():
    with pytest.raises(ValidationError):
        JobIntelligence(work_mode="work_from_mars")


def test_job_intelligence_rejects_invalid_employment_type():
    with pytest.raises(ValidationError):
        JobIntelligence(employment_type="permanent_contract")


def test_salary_rejects_invalid_period():
    with pytest.raises(ValidationError):
        SalaryInformation(
            minimum=1000,
            currency="INR",
            period="fortnight",
            evidence=Evidence(quote="Salary information"),
        )

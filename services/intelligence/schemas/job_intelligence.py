
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SchemaBase(BaseModel):
    """Base configuration shared by intelligence schemas."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


class Seniority(str, Enum):
    ENTRY_LEVEL = "entry_level"
    JUNIOR = "junior"
    MID_LEVEL = "mid_level"
    SENIOR = "senior"
    STAFF = "staff"
    PRINCIPAL = "principal"
    ENGINEERING_MANAGER = "engineering_manager"
    UNKNOWN = "unknown"


class WorkMode(str, Enum):
    REMOTE = "remote"
    HYBRID = "hybrid"
    ONSITE = "onsite"
    UNKNOWN = "unknown"


class EmploymentType(str, Enum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERNSHIP = "internship"
    UNKNOWN = "unknown"


class SalaryPeriod(str, Enum):
    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    YEAR = "year"


class SkillCategory(str, Enum):
    PROGRAMMING_LANGUAGE = "programming_language"
    FRAMEWORK = "framework"
    DATABASE = "database"
    CLOUD = "cloud"
    INFRASTRUCTURE = "infrastructure"
    TOOL = "tool"
    CONCEPT = "concept"
    OTHER = "other"


class Evidence(SchemaBase):
    quote: str = Field(min_length=1)
    explanation: Optional[str] = None


class Skill(SchemaBase):
    name: str = Field(min_length=1)
    category: SkillCategory = SkillCategory.OTHER
    evidence: Evidence
    confidence: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Model-estimated confidence, not a calibrated probability.",
    )


class ExperienceRequirement(SchemaBase):
    minimum_years: Optional[float] = Field(default=None, ge=0)
    maximum_years: Optional[float] = Field(default=None, ge=0)
    evidence: Optional[Evidence] = None

    @model_validator(mode="after")
    def validate_range(self):
        if (
            self.minimum_years is not None
            and self.maximum_years is not None
            and self.minimum_years > self.maximum_years
        ):
            raise ValueError("Minimum experience cannot exceed maximum experience")

        return self


class SalaryInformation(SchemaBase):
    minimum: Optional[float] = Field(default=None, ge=0)
    maximum: Optional[float] = Field(default=None, ge=0)
    currency: str = Field(min_length=3, max_length=3)
    period: SalaryPeriod
    evidence: Evidence

    @model_validator(mode="after")
    def validate_range(self):
        if self.minimum is None and self.maximum is None:
            raise ValueError("At least one salary bound is required")

        if (
            self.minimum is not None
            and self.maximum is not None
            and self.minimum > self.maximum
        ):
            raise ValueError("Minimum salary cannot exceed maximum salary")

        return self


class ExtractedStatement(SchemaBase):
    text: str = Field(min_length=1)
    evidence: Evidence


class JobIntelligence(SchemaBase):
    role_family: Optional[str] = None

    seniority: Seniority = Seniority.UNKNOWN
    seniority_evidence: Optional[Evidence] = None

    experience: ExperienceRequirement = Field(
        default_factory=ExperienceRequirement
    )

    required_skills: list[Skill] = Field(default_factory=list)
    preferred_skills: list[Skill] = Field(default_factory=list)
    inferred_skills: list[Skill] = Field(default_factory=list)

    responsibilities: list[ExtractedStatement] = Field(default_factory=list)
    qualifications: list[ExtractedStatement] = Field(default_factory=list)

    location: Optional[str] = None
    work_mode: WorkMode = WorkMode.UNKNOWN
    employment_type: EmploymentType = EmploymentType.UNKNOWN

    salary: Optional[SalaryInformation] = None

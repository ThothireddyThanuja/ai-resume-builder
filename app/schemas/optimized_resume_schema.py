# from typing import List, Optional
# from pydantic import BaseModel, Field


# class OptimizedWorkExperience(BaseModel):
#     company: Optional[str] = None
#     job_title: Optional[str] = None
#     location: Optional[str] = None

#     start_date: Optional[str] = None
#     end_date: Optional[str] = None

#     bullet_points: List[str] = Field(default_factory=list)
#     technologies: List[str] = Field(default_factory=list)


# class OptimizedProject(BaseModel):
#     name: Optional[str] = None

#     bullet_points: List[str] = Field(
#         default_factory=list
#     )

#     technologies: List[str] = Field(
#         default_factory=list
#     )

#     url: Optional[str] = None


# class OptimizedEducation(BaseModel):
#     institution: Optional[str] = None
#     degree: Optional[str] = None
#     field_of_study: Optional[str] = None

#     start_date: Optional[str] = None
#     end_date: Optional[str] = None

#     grade: Optional[str] = None


# class OptimizedResumeSchema(BaseModel):

#     name: Optional[str] = None

#     email: Optional[str] = None
#     phone: Optional[str] = None
#     location: Optional[str] = None

#     linkedin: Optional[str] = None
#     github: Optional[str] = None
#     portfolio: Optional[str] = None

#     professional_summary: Optional[str] = None

#     skills: List[str] = Field(
#         default_factory=list
#     )

#     work_experience: List[
#         OptimizedWorkExperience
#     ] = Field(default_factory=list)

#     projects: List[
#         OptimizedProject
#     ] = Field(default_factory=list)

#     education: List[
#         OptimizedEducation
#     ] = Field(default_factory=list)

#     certifications: List[str] = Field(
#         default_factory=list
#     )

#     achievements: List[str] = Field(
#         default_factory=list
#     )

#     languages: List[str] = Field(
#         default_factory=list
#     )

#     additional_information: List[str] = Field(
#         default_factory=list
#     )

from typing import List, Literal, Optional
from pydantic import BaseModel, Field


# ============================================================
# CHANGE TRACKING
# ============================================================

class ResumeChange(BaseModel):
    """One specific edit the optimizer made vs. the original resume."""

    section: Literal[
        "contact_info",
        "professional_summary",
        "skills",
        "work_experience",
        "projects",
        "education",
        "certifications",
        "achievements",
        "languages",
        "additional_information",
        "other",
    ] = Field(..., description="Which resume section this change belongs to")

    field_or_item: str = Field(
        ...,
        description=(
            "What exactly was touched, e.g. 'Professional Summary', "
            "'Work Experience[0].bullet_points[2]', 'Skills'"
        ),
    )

    change_type: Literal["added", "removed", "rewritten", "reordered"] = Field(
        ..., description="The kind of edit made"
    )

    before: Optional[str] = Field(
        None,
        description="Original text/value, if applicable (omit if newly added)",
    )

    after: Optional[str] = Field(
        None,
        description="New text/value, if applicable (omit if removed)",
    )

    reason: str = Field(
        ...,
        description=(
            "Why this change was made — reference the target job "
            "description or ATS analysis where relevant, e.g. "
            "'Added FastAPI to match a required skill in the JD' or "
            "'Rewrote bullet to quantify impact per ATS feedback'"
        ),
    )


class OptimizationStats(BaseModel):
    keywords_added: List[str] = Field(default_factory=list)
    keywords_still_missing: List[str] = Field(default_factory=list)
    total_changes: int = 0


# ============================================================
# EXISTING RESUME STRUCTURE (unchanged)
# ============================================================

class OptimizedWorkExperience(BaseModel):
    company: Optional[str] = None
    job_title: Optional[str] = None
    location: Optional[str] = None

    start_date: Optional[str] = None
    end_date: Optional[str] = None

    bullet_points: List[str] = Field(default_factory=list)
    technologies: List[str] = Field(default_factory=list)


class OptimizedProject(BaseModel):
    name: Optional[str] = None

    bullet_points: List[str] = Field(
        default_factory=list
    )

    technologies: List[str] = Field(
        default_factory=list
    )

    url: Optional[str] = None


class OptimizedEducation(BaseModel):
    institution: Optional[str] = None
    degree: Optional[str] = None
    field_of_study: Optional[str] = None

    start_date: Optional[str] = None
    end_date: Optional[str] = None

    grade: Optional[str] = None


# ============================================================
# TOP-LEVEL SCHEMA
# ============================================================

class OptimizedResumeSchema(BaseModel):

    name: Optional[str] = None

    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None

    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None

    professional_summary: Optional[str] = None

    skills: List[str] = Field(
        default_factory=list
    )

    work_experience: List[
        OptimizedWorkExperience
    ] = Field(default_factory=list)

    projects: List[
        OptimizedProject
    ] = Field(default_factory=list)

    education: List[
        OptimizedEducation
    ] = Field(default_factory=list)

    certifications: List[str] = Field(
        default_factory=list
    )

    achievements: List[str] = Field(
        default_factory=list
    )

    languages: List[str] = Field(
        default_factory=list
    )

    additional_information: List[str] = Field(
        default_factory=list
    )

    # ------------------------------------------------------
    # NEW: change tracking, so the UI can show a real
    # optimization summary instead of guessing from a diff.
    # ------------------------------------------------------

    changes: List[ResumeChange] = Field(
        default_factory=list,
        description="Every edit made vs. the original resume, with reasons",
    )

    optimization_stats: Optional[OptimizationStats] = Field(
        default=None,
        description="Summary stats: keywords added/missing, total changes",
    )
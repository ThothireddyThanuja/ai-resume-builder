from typing import List
from pydantic import BaseModel, Field

class MissingSkills(BaseModel):
    skill: str
    importance: str
    reason: str

class KeywordMatch(BaseModel):
    keyword: str
    found_in_resume: bool
    evidence: str | None = None

class ATSAnalysisSchema(BaseModel):
    ats_score: float = Field(
        ge=0,
        le=100
    )

    matched_skills: List[str] = Field(
        default_factory=list
    )

    missing_skills: List[MissingSkills] = Field(
        default_factory=list
    )

    keyword_matches: List[KeywordMatch] = Field(
        default_factory=list
    )

    strengths: List[str] = Field(
        default_factory=list
    )

    weaknesses: List[str] = Field(
        default_factory=list
    )

    recommendations: List[str] = Field(
        default_factory=list
    )



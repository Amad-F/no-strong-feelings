"""Strict Pydantic schemas shared by agents and the API (frontend contract)."""

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field


# ---------- Inputs ----------
class Preferences(BaseModel):
    target_track: str = "Cloud Security Engineer"
    target_level: str = "Senior"
    company_tier: str = "Big Tech"
    country: str = "United Kingdom"
    city: str = "London"
    work_mode: str = "Open to anything"
    hours_per_week: str = "10–20 hrs/week"
    budget: str = "Up to $250"
    learning_style: str = "A bit of both"


# ---------- Agent 1 ----------
class CVProfile(BaseModel):
    current_title: str = Field(description="Best-guess current role title")
    inferred_level: Literal["Entry / Graduate", "Junior", "Mid-Level", "Senior", "Staff / Principal", "Lead / Architect"]
    domain: str = Field(description="Primary domain, e.g. 'Backend Engineering', 'AI & Data'")
    skills: list[str] = Field(description="Normalized hard skills, tools, languages, frameworks")
    highlights: list[str] = Field(default_factory=list, description="2-4 notable achievements/projects")


# ---------- Agent 2: market scouts ----------
class JobPosting(BaseModel):
    title: str
    company: str = ""
    location: str = ""
    url: str = ""
    source: str = ""
    requirements: list[str] = Field(default_factory=list)


class PostingRequirements(BaseModel):
    id: int = Field(description="The number shown in square brackets before the posting")
    requirements: list[str] = Field(
        description="Concrete skills, tools, architectures and certifications the posting asks for, using their common "
        "names (e.g. 'Kubernetes', not 'K8s'). No years of experience, degrees or soft-skill filler."
    )


class ScoutReport(BaseModel):
    postings: list[PostingRequirements]


# ---------- Agent 3 ----------
class MarketKeyword(BaseModel):
    keyword: str
    frequency_pct: int = Field(ge=0, le=100)
    category: Literal["Hard Skill", "Architecture", "Tooling", "Certification", "Soft Skill", "Paradigm"]
    on_cv: bool = False


class GapAnalysis(BaseModel):
    keywords: list[MarketKeyword] = Field(description="12-18 most frequent requirements across postings, years-of-experience stripped")
    missing_paradigms: list[str] = Field(default_factory=list, description="Foundational paradigm shifts needed (0-3)")
    is_cross_domain: bool = Field(description="True if target track is a different domain than current")


# ---------- Agent 4 / final ----------
class Milestone(BaseModel):
    type: Literal["Course", "Certification", "Hands-On Project", "Open Source", "Community / Event"]
    title: str
    provider: Optional[str] = None
    cost: Optional[str] = None
    url: Optional[str] = None
    deliverable: Optional[str] = None
    skills_gained: list[str] = Field(default_factory=list)


class CVInjectionGuide(BaseModel):
    unlock_at: str
    target_section: str
    keywords_to_add: list[str]
    actionable_advice: str


class Phase(BaseModel):
    phase_number: int
    timeframe: str
    theme: str
    milestones: list[Milestone]
    cv_injection_guide: CVInjectionGuide


class PhasesOut(BaseModel):
    phases: list[Phase]


class JobsAnalyzed(BaseModel):
    global_: int = Field(alias="global", serialization_alias="global")
    local: int
    model_config = {"populate_by_name": True}


class Summary(BaseModel):
    current_profile: str
    target_profile: str
    roadmap_duration: str
    rationale: str
    jobs_analyzed: JobsAnalyzed
    top_market_keywords: list[MarketKeyword]
    estimated_cost: str = "$0"
    skills_matched: int = 0
    data_sources: dict[str, str] = Field(default_factory=dict)


class Roadmap(BaseModel):
    summary: Summary
    phases: list[Phase]


class CalendarRequest(BaseModel):
    roadmap: Roadmap
    start: Optional[date] = None

from __future__ import annotations

from typing import Literal, TypedDict


SkillStatus = Literal["demonstrated", "developing", "needs_practice", "not_yet_assessed"]


class LearnerProfile(TypedDict, total=False):
    name: str
    goals: list[str]
    skills: dict[str, SkillStatus]
    evidence: list[dict[str, str]]


class Opportunity(TypedDict, total=False):
    title: str
    organization: str
    url: str
    source_text: str
    requirements: list[str]
    deadline: str | None


class CoachState(TypedDict, total=False):
    target_query: str
    learner: LearnerProfile
    opportunity: Opportunity
    requirements: list[str]
    skill_map: dict[str, dict[str, str]]
    assessment: dict[str, str]
    question: str
    learner_answer: str
    evaluation: dict[str, str]
    plan: list[dict[str, str]]
    report: str
    status: str


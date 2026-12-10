"""Replaceable integrations used by the graph.

The demo implementations make the skeleton runnable without API keys. In a
real deployment, these interfaces are where search, PostgreSQL, Ollama, and a
sandboxed code runner should be connected.
"""

from dataclasses import dataclass
from typing import Any

from .models import LearnerProfile, Opportunity


class OpportunityProvider:
    def find(self, query: str) -> Opportunity:
        raise NotImplementedError


class LearnerStore:
    def load_profile(self) -> LearnerProfile:
        raise NotImplementedError

    def save_progress(self, record: dict[str, Any]) -> None:
        raise NotImplementedError


class CoachModel:
    def map_requirements(self, requirements: list[str], learner: LearnerProfile) -> dict[str, dict[str, str]]:
        raise NotImplementedError

    def create_question(self, skill: str, requirement: str) -> str:
        raise NotImplementedError

    def evaluate(self, question: str, answer: str, skill: str) -> dict[str, str]:
        raise NotImplementedError

    def create_report(self, opportunity: Opportunity, skill_map: dict[str, dict[str, str]], plan: list[dict[str, str]]) -> str:
        raise NotImplementedError


@dataclass
class DemoOpportunityProvider(OpportunityProvider):
    def find(self, query: str) -> Opportunity:
        return {
            "title": query or "Software Engineer Internship",
            "organization": "Demo Organization",
            "url": "https://example.com/opportunity",
            "source_text": "Demo opportunity used to exercise the workflow.",
            "requirements": ["Python programming", "Data structures and algorithms", "REST API design"],
            "deadline": None,
        }


@dataclass
class InMemoryLearnerStore(LearnerStore):
    profile: LearnerProfile
    records: list[dict[str, Any]] | None = None

    def load_profile(self) -> LearnerProfile:
        return self.profile

    def save_progress(self, record: dict[str, Any]) -> None:
        if self.records is None:
            self.records = []
        self.records.append(record)


class DemoCoachModel(CoachModel):
    def map_requirements(self, requirements: list[str], learner: LearnerProfile) -> dict[str, dict[str, str]]:
        known = learner.get("skills", {})
        return {
            requirement: {
                "skill": requirement,
                "status": known.get(requirement, "not_yet_assessed"),
                "evidence": "No linked evidence yet.",
            }
            for requirement in requirements
        }

    def create_question(self, skill: str, requirement: str) -> str:
        return f"Explain how you would demonstrate {skill} for this requirement: {requirement}. Include your reasoning and a concrete example."

    def evaluate(self, question: str, answer: str, skill: str) -> dict[str, str]:
        if len(answer.strip()) < 20:
            return {"status": "needs_practice", "score": "1/4", "feedback": "Add a concrete example and explain your tradeoffs."}
        return {"status": "developing", "score": "2/4", "feedback": "Your response shows a useful starting point. Add testing, edge cases, and tradeoffs next."}

    def create_report(self, opportunity: Opportunity, skill_map: dict[str, dict[str, str]], plan: list[dict[str, str]]) -> str:
        gaps = [name for name, value in skill_map.items() if value["status"] != "demonstrated"]
        actions = "; ".join(item["action"] for item in plan) or "Complete an initial assessment."
        return (f"Readiness report for {opportunity.get('title', 'target')} at {opportunity.get('organization', 'the target organization')}. "
                f"Skills requiring evidence: {', '.join(gaps) or 'none identified'}. Next actions: {actions}")


from __future__ import annotations

from typing import Any

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from .models import CoachState
from .providers import CoachModel, LearnerStore, OpportunityProvider


def build_graph(
    opportunity_provider: OpportunityProvider,
    learner_store: LearnerStore,
    model: CoachModel,
    checkpointer: Any | None = None,
):
    """Build Agent 2's state machine.

    The interrupt is intentionally inside ``ask_assessment``. The caller can
    persist the returned thread ID and resume with ``Command(resume=answer)``.
    """
    def load_target(state: CoachState) -> dict[str, Any]:
        return {"learner": learner_store.load_profile(), "status": "target_loaded"}

    def find_opportunity(state: CoachState) -> dict[str, Any]:
        opportunity = opportunity_provider.find(state.get("target_query", ""))
        return {"opportunity": opportunity, "requirements": opportunity.get("requirements", []), "status": "opportunity_found"}

    def map_requirements(state: CoachState) -> dict[str, Any]:
        return {"skill_map": model.map_requirements(state["requirements"], state["learner"]), "status": "requirements_mapped"}

    def select_assessment(state: CoachState) -> dict[str, Any]:
        skill_map = state["skill_map"]
        selected = next((item for item in skill_map.items() if item[1]["status"] != "demonstrated"), None)
        if selected is None:
            return {"status": "ready_for_report"}
        requirement, details = selected
        return {"assessment": {"skill": details["skill"], "requirement": requirement}, "status": "assessment_selected"}

    def ask_assessment(state: CoachState) -> dict[str, Any]:
        assessment = state["assessment"]
        question = model.create_question(assessment["skill"], assessment["requirement"])
        answer = interrupt({"type": "assessment_question", "question": question, "skill": assessment["skill"]})
        return {"question": question, "learner_answer": str(answer), "status": "answer_received"}

    def evaluate_answer(state: CoachState) -> dict[str, Any]:
        assessment = state["assessment"]
        evaluation = model.evaluate(state["question"], state["learner_answer"], assessment["skill"])
        updated = dict(state["skill_map"])
        updated[assessment["requirement"]] = {**updated[assessment["requirement"]], "status": evaluation["status"], "evidence": state["learner_answer"]}
        return {"evaluation": evaluation, "skill_map": updated, "status": "answer_evaluated"}

    def update_plan(state: CoachState) -> dict[str, Any]:
        evaluation = state["evaluation"]
        skill = state["assessment"]["skill"]
        plan = list(state.get("plan", []))
        plan.append({"skill": skill, "action": f"Practice {skill} and address this feedback: {evaluation['feedback']}"})
        learner_store.save_progress({"skill": skill, "evaluation": evaluation, "answer": state["learner_answer"]})
        return {"plan": plan, "status": "plan_updated"}

    def create_report(state: CoachState) -> dict[str, Any]:
        return {"report": model.create_report(state["opportunity"], state["skill_map"], state.get("plan", [])), "status": "complete"}

    def route_after_selection(state: CoachState) -> str:
        return "report" if state.get("status") == "ready_for_report" else "ask"

    builder = StateGraph(CoachState)
    builder.add_node("load_target", load_target)
    builder.add_node("find_opportunity", find_opportunity)
    builder.add_node("map_requirements", map_requirements)
    builder.add_node("select_assessment", select_assessment)
    builder.add_node("ask_assessment", ask_assessment)
    builder.add_node("evaluate_answer", evaluate_answer)
    builder.add_node("update_plan", update_plan)
    builder.add_node("create_report", create_report)
    builder.add_edge(START, "load_target")
    builder.add_edge("load_target", "find_opportunity")
    builder.add_edge("find_opportunity", "map_requirements")
    builder.add_edge("map_requirements", "select_assessment")
    builder.add_conditional_edges("select_assessment", route_after_selection, {"ask": "ask_assessment", "report": "create_report"})
    builder.add_edge("ask_assessment", "evaluate_answer")
    builder.add_edge("evaluate_answer", "update_plan")
    builder.add_edge("update_plan", "create_report")
    builder.add_edge("create_report", END)
    return builder.compile(checkpointer=checkpointer or MemorySaver())


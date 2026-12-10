from __future__ import annotations

import argparse

from langgraph.types import Command

from .graph import build_graph
from .providers import DemoCoachModel, DemoOpportunityProvider, InMemoryLearnerStore


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Agent 2 career coach skeleton")
    parser.add_argument("target", nargs="?", default="Software Engineer Internship")
    parser.add_argument("--answer", help="Resume an existing demo thread with an answer")
    args = parser.parse_args()

    store = InMemoryLearnerStore({"name": "Learner", "goals": [args.target], "skills": {}, "evidence": []})
    graph = build_graph(DemoOpportunityProvider(), store, DemoCoachModel())
    config = {"configurable": {"thread_id": "agent2-demo"}}
    result = graph.invoke({"target_query": args.target}, config)
    if "__interrupt__" in result:
        question = result["__interrupt__"][0].value["question"]
        print(question)
        answer = args.answer or input("Your answer: ")
        result = graph.invoke(Command(resume=answer), config)
        print(result.get("report", result))
    else:
        print(result.get("report", result))


if __name__ == "__main__":
    main()


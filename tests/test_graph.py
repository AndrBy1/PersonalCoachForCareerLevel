from langgraph.types import Command

from agent2.graph import build_graph
from agent2.providers import DemoCoachModel, DemoOpportunityProvider, InMemoryLearnerStore


def test_graph_pauses_and_resumes():
    store = InMemoryLearnerStore({"name": "Test", "skills": {}, "evidence": []})
    graph = build_graph(DemoOpportunityProvider(), store, DemoCoachModel())
    config = {"configurable": {"thread_id": "test-thread"}}
    paused = graph.invoke({"target_query": "Backend internship"}, config)
    assert "__interrupt__" in paused
    complete = graph.invoke(Command(resume="I would build a small API, validate inputs, and test error cases."), config)
    assert complete["status"] == "complete"
    assert complete["report"]


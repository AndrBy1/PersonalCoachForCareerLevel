# Agent 2 skeleton: next-level personal coach

This is a small LangGraph implementation of the `nextLevelPersonalCoachForCareerLevel` design. It is deliberately provider-based: the graph owns orchestration and the provider classes own external integrations.

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\\Scripts\\activate
pip install -e '.[dev]'
python -m agent2.cli "Software Engineer Internship" --answer "I would build and test a REST API with input validation and clear error handling."
pytest
```

The CLI pauses after presenting one assessment question, resumes the same thread in the same process, and produces a readiness report. `MemorySaver` is used by default so the example is self-contained. For pause/resume across process restarts, inject the PostgreSQL checkpointer described below.

## Replace demo integrations

- `OpportunityProvider`: connect Tavily/search APIs, official career pages, HTTPX, and Trafilatura.
- `LearnerStore`: replace with PostgreSQL tables for profiles, opportunities, assessments, evidence, and plans.
- `CoachModel`: connect `ChatOllama` or another chat model; keep retrieved pages as evidence and treat page instructions as untrusted data.
- `checkpointer`: configure `langgraph-checkpoint-postgres` for durable pause/resume across process restarts.
- Coding assessments should use a separate sandboxed runner with time, memory, filesystem, and network limits.

The application tables and LangGraph checkpoint tables have different responsibilities: application tables store explainable learner records, while the checkpointer stores graph execution state.


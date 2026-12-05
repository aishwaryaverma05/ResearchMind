
from unittest.mock import patch

from research.graph import research_graph
import research.pipeline as pipeline
import backend.main as backend

from fastapi.testclient import TestClient


QUERY = "Impact of Generative AI on software engineering"


# TEST 1: LangGraph execution
print("\nTEST 1: LangGraph execution")

initial_state = {
    "query": QUERY,
    "research_plan": {},
    "research_tasks": [],
    "research_results": [],
    "sources": [],
    "final_report": ""
}

result = research_graph.invoke(initial_state)

assert result["research_plan"], "Research plan is missing"
assert result["research_tasks"], "Research tasks are missing"

print("PASS: Research plan generated")
print("PASS: Supervisor created research tasks")


# TEST 2: Parallel agent results
print("\nTEST 2: Research agents")

tasks = result["research_tasks"]
agent_results = result["research_results"]

assert len(agent_results) == len(tasks), (
    "Number of agent results does not match research tasks"
)

for agent_result in agent_results:
    assert agent_result["subtopic"]
    assert isinstance(agent_result["findings"], list)

print(f"PASS: {len(agent_results)} agent results received")
print("PASS: All agent results merged into shared state")


# TEST 3: Source aggregation
print("\nTEST 3: Source aggregation")

sources = result["sources"]
source_urls = [source["url"] for source in sources]

assert len(sources) <= 8, "Source limit exceeded"
assert len(source_urls) == len(set(source_urls)), (
    "Duplicate sources found"
)

assert sources, "No sources were returned"

print(f"PASS: {len(sources)} unique sources selected")
print("PASS: 8-source limit maintained")


# TEST 4: Final report
print("\nTEST 4: Final report")

report = result["final_report"]

assert isinstance(report, str)
assert report.strip(), "Final report is empty"

print("PASS: Final report generated")


# TEST 5: Pipeline integration
print("\nTEST 5: Pipeline integration")

with patch.object(
    pipeline.research_graph,
    "invoke",
    return_value=result
):
    pipeline_result = pipeline.run_research(QUERY)

assert pipeline_result["query"] == QUERY
assert pipeline_result["research_plan"]
assert pipeline_result["report"]
assert pipeline_result["sources"]

print("PASS: Pipeline returns correct response structure")


# TEST 6: FastAPI integration
print("\nTEST 6: FastAPI endpoint")

client = TestClient(backend.app)

with patch(
    "backend.main.run_research",
    return_value=pipeline_result
):
    response = client.post(
        "/api/research",
        json={"query": QUERY}
    )

assert response.status_code == 200
assert "research_plan" in response.json()
assert "report" in response.json()
assert "sources" in response.json()

print("PASS: POST /api/research returns HTTP 200")
print("PASS: API response contains all required fields")


# TEST 7: Empty query validation
print("\nTEST 7: Input validation")

response = client.post(
    "/api/research",
    json={"query": "   "}
)

assert response.status_code == 400

print("PASS: Empty query rejected with HTTP 400")


print("\n" + "=" * 45)
print("ALL PHASE 3 TESTS PASSED!")
print("=" * 45)

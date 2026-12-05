from research.state import ResearchState


def research_supervisor(state: ResearchState):

    research_plan = state["research_plan"]

    research_tasks = []

    for subtopic in research_plan["subtopics"]:

        task = {
            "subtopic": subtopic["title"],
            "research_questions": subtopic["research_questions"]
        }

        research_tasks.append(task)

    return {
        "research_tasks": research_tasks
    }
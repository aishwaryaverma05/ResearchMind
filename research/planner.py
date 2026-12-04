
import json
from groq import Groq

from config.config import get_groq_api_key
from research.planning_models import ResearchPlan


def validate_research_plan(plan: ResearchPlan) -> ResearchPlan:

    # Validate research objective
    if not plan.research_objective.strip():
        raise ValueError("Research objective cannot be empty")

    # Validate research scope
    if not plan.scope.strip():
        raise ValueError("Research scope cannot be empty")

    # Validate key considerations
    if not plan.key_considerations:
        raise ValueError("At least one key consideration is required")

    # Check duplicate subtopics
    titles = [
        subtopic.title.strip().lower()
        for subtopic in plan.subtopics
    ]

    if len(titles) != len(set(titles)):
        raise ValueError("Duplicate subtopics found")

    # Validate individual subtopics
    for subtopic in plan.subtopics:

        if not subtopic.title.strip():
            raise ValueError("Subtopic title cannot be empty")

        questions = [
            question.strip().lower()
            for question in subtopic.research_questions
        ]

        if any(not question for question in questions):
            raise ValueError("Research questions cannot be empty")

        if len(questions) != len(set(questions)):
            raise ValueError(
                f"Duplicate questions found in: {subtopic.title}"
            )

    return plan


def create_research_plan(query: str) -> ResearchPlan:

    if not query or not query.strip():
        raise ValueError("Research topic cannot be empty")

    query = query.strip()

    client = Groq(
        api_key=get_groq_api_key()
    )

    prompt = f"""
    You are an expert research planner.

    Create a structured research plan for this topic:

    {query}

    Instructions:

    1. Identify the main research objective.
    2. Break the topic into 3 to 6 meaningful subtopics.
    3. Generate at least 2 focused research questions
       for each subtopic.
    4. Define the scope of the research.
    5. Identify important considerations, risks or limitations.
    6. Do not introduce arbitrary time periods, geographic
       restrictions, or assumptions not specified by the user.
    7. Keep the research scope relevant to the given topic.

    Avoid overlapping subtopics.
    Make questions specific and researchable.

    Return valid JSON with exactly these fields:

    {{
        "topic": "Original research topic",
        "research_objective": "Main research objective",
        "subtopics": [
            {{
                "title": "Subtopic title",
                "research_questions": [
                    "Research question 1",
                    "Research question 2"
                ]
            }}
        ],
        "scope": "Research scope",
        "key_considerations": [
            "Consideration 1",
            "Consideration 2"
        ]
    }}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={
            "type": "json_object"
        },
        temperature=0.2
    )

    plan_json = response.choices[0].message.content

    if not plan_json:
        raise ValueError("The AI returned an empty research plan")

    plan_data = json.loads(plan_json)

    validated_plan = ResearchPlan.model_validate(plan_data)

    validated_plan = validate_research_plan(validated_plan)

    return validated_plan

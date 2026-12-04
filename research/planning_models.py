from pydantic import BaseModel, Field


class Subtopic(BaseModel):
    title: str = Field(
        description="A specific subtopic to research"
    )

    research_questions: list[str] = Field(
        min_length=2,
        description="Questions that need to be answered about this subtopic"
    )


class ResearchPlan(BaseModel):
    topic: str = Field(
        description="The original research topic"
    )

    research_objective: str = Field(
        description="The main objective of the research"
    )

    subtopics: list[Subtopic] = Field(
        min_length=3,
        max_length=6,
        description="The major aspects of the topic to investigate"
    )

    scope: str = Field(
        description="The boundaries and focus of the research"
    )

    key_considerations: list[str] = Field(
        description="Important factors, risks or limitations to consider"
    )
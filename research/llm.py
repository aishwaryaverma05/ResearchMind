from groq import Groq

from config.config import get_groq_api_key


def generate_research_report(query: str, research_context: str):

    client = Groq(
        api_key=get_groq_api_key()
    )

    prompt = f"""
    You are an AI research analyst.

    Research Topic: {query}

    Use the following web research information
    to prepare a structured research report.

    Research Context:
    {research_context}


    Instructions:
- Use only the information provided in the research context.
- Compare evidence across multiple sources wherever possible.
- Clearly distinguish well-supported findings from claims supported by only one source.
- If sources contradict each other, mention the contradiction.
- Do not invent facts, statistics, or URLs.
- Do not present unsupported numerical claims as facts.
- If evidence is insufficient, clearly mention it.
- Add source references like [Source 1] or [Source 2] for factual claims.

Structure your report using these sections:

1. Introduction
2. Key Findings
3. Important Insights
4. Conclusion
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3
    )

    return response.choices[0].message.content
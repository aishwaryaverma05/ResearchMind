
from typing import Literal
from pydantic import BaseModel, Field
from groq import Groq
from config.config import get_groq_api_key
import json

class SourceAssessment(BaseModel):
    source_id: str = Field(
        description="Unique source identifier, such as Source 1"
    )

    credibility_score: float = Field(
        ge=0,
        le=10,
        description="Credibility score from 0 to 10"
    )

    reason: str = Field(
        description="Reason for assigning this credibility score"
    )


class ClaimEvidence(BaseModel):
    claim: str = Field(
        description="A factual claim extracted from the research report"
    )

    source_ids: list[str] = Field(
        description="Web source IDs supporting or contradicting this claim"
    )

    document_evidence: list[str] = Field(
        default_factory=list,
        description="Relevant evidence extracted from uploaded PDF chunks"
    )

    status: Literal[
        "supported",
        "partially_supported",
        "unsupported",
        "contradicted"
    ] = Field(
        description="Verification status of the claim"
    )

    evidence_score: float = Field(
        ge=0,
        le=10,
        description="Quality of evidence supporting the claim"
    )

    explanation: str = Field(
        description="Explanation of how the web and document evidence support or contradict the claim"
    )


def evaluate_source_credibility(source: dict):

    client = Groq(
        api_key=get_groq_api_key()
    )

    prompt = f"""
    Evaluate the credibility of this research source.

    Source details:
    Title: {source.get("title", "")}
    URL: {source.get("url", "")}
    Content: {source.get("content", "")[:1500]}

    Evaluate:
    1. Domain and publisher reliability
    2. Author information, if available
    3. Publication date, if available
    4. Relevance and quality of content

    Do not assume missing information.
    Do not treat a professional-looking website as automatically reliable.

    Return JSON containing:
    - source_id
    - credibility_score (0 to 10)
    - reason
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    assessment_data = json.loads(
        response.choices[0].message.content
    )

    assessment_data["source_id"] = source.get("source_id", "")

    return SourceAssessment(**assessment_data)



def extract_claims(report: str):

    client = Groq(
        api_key=get_groq_api_key()
    )

    prompt = f"""
    Extract the important factual claims from this research report.

    Report:
    {report}

    Instructions:
    - Extract only factual and verifiable claims.
    - Ignore headings, opinions, and recommendations.
    - Keep each claim as one clear statement.
    - Do not add new information.
    - Avoid duplicate claims.
    - Extract at least 8 important factual claims when the report contains enough factual information.
    - Include claims from different report sections.
    - Do not extract the same claim in different wording.
    - Do not extract unsupported assumptions as established facts.

    Return JSON in this format:
    {{
        "claims": [
            "First factual claim",
            "Second factual claim"
        ]
    }}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    data = json.loads(
        response.choices[0].message.content
    )

    return data["claims"]




def verify_claims(
    claims: list[str],
    sources: list[dict],
    document_context: list[dict] = None
):
    client = Groq(
        api_key=get_groq_api_key()
    )

    document_context = document_context or []

    # Prepare web source context
    source_context = ""

    for source in sources:
        source_context += f"""
        Source ID: {source["source_id"]}
        Title: {source["title"]}
        URL: {source["url"]}
        Content: {source["content"][:1500]}
        """

    # Prepare uploaded PDF context
    document_information = ""

    for index, item in enumerate(document_context, start=1):
        document_information += f"""
        Document Chunk {index}:
        {item["text"][:1000]}
        """

    prompt = f"""
    Verify each factual claim using the provided web sources
    and uploaded document information.

    Claims:
    {json.dumps(claims, indent=2)}

    WEB SOURCES:
    {source_context if source_context else "No web sources available."}

    UPLOADED DOCUMENT:
    {document_information if document_information else "No document provided."}

    For every claim:

    1. Identify relevant web source IDs.
    2. Identify relevant evidence from uploaded document chunks.
    3. Check whether the evidence directly supports the claim.
    4. Identify contradictory evidence.
    5. Assign a verification status:
       - supported
       - partially_supported
       - unsupported
       - contradicted
    6. Give an evidence score from 0 to 10.
    7. Explain the decision briefly.

    Rules:

    - Use only the provided evidence.
    - Never invent web source IDs.
    - PDF evidence must be stored in document_evidence.
    - Do not assign web source IDs to PDF chunks.
    - If web evidence supports the claim, include its source ID.
    - If PDF evidence supports the claim, include the relevant
      document text in document_evidence.
    - If neither source supports the claim, mark it unsupported.
    - Absence of evidence does not mean a claim is false.
    - Use contradicted only when evidence directly contradicts
      the claim.
    - Use partially_supported when evidence supports only
      part of the claim.
    - Do not mark a claim supported based only on a matching title.

    Return JSON in this format:

    {{
        "verified_claims": [
            {{
                "claim": "Factual claim",
                "source_ids": ["Source 1"],
                "document_evidence": [
                    "Relevant text from uploaded document"
                ],
                "status": "supported",
                "evidence_score": 8,
                "explanation": "The provided evidence supports the claim."
            }}
        ]
    }}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    data = json.loads(
        response.choices[0].message.content
    )

    verified_claims = [
        ClaimEvidence(**item)
        for item in data["verified_claims"]
    ]

    for claim in verified_claims:
        if not claim.source_ids and not claim.document_evidence:
            claim.status = "unsupported"
            claim.evidence_score = 0

    return verified_claims

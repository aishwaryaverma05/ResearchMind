
import os
import tempfile
import logging

from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Form
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from psycopg.types.json import Jsonb
from backend.database import get_db_connection, init_db
from research.pipeline import run_research
from backend.database import get_db_connection


logging.basicConfig(level=logging.ERROR)

app = FastAPI(title="ResearchMind API")

@app.on_event("startup")
def startup_event():
    init_db()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


MAX_QUERY_LENGTH = 500
MIN_QUERY_LENGTH = 8
MAX_FILE_SIZE = 10 * 1024 * 1024


@app.get("/")
def home():
    return {"message": "ResearchMind API is running"}


@app.post("/api/research")
def generate_research(
    query: str = Form(...),
    document: UploadFile | None = File(default=None)
):

    query = query.strip()

    # Query validation
    if not query:
        raise HTTPException(
            status_code=400,
            detail="Research topic cannot be empty"
        )

    if len(query) < MIN_QUERY_LENGTH:
        raise HTTPException(
            status_code=400,
            detail=f"Research topic must contain at least {MIN_QUERY_LENGTH} characters"
        )

    if len(query) > MAX_QUERY_LENGTH:
        raise HTTPException(
            status_code=400,
            detail=f"Research topic cannot exceed {MAX_QUERY_LENGTH} characters"
        )

    if any(
        ord(char) < 32 and char not in "\n\t"
        for char in query
    ):
        raise HTTPException(
            status_code=400,
            detail="Research topic contains invalid characters"
        )

    document_path = None
    session_id = None

    try:
        # PDF validation
        if document:

            filename = document.filename or ""

            if not filename.lower().endswith(".pdf"):
                raise HTTPException(
                    status_code=400,
                    detail="Only PDF files are supported"
                )

            file_content = document.file.read(MAX_FILE_SIZE + 1)

            if len(file_content) > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=400,
                    detail="PDF file size must not exceed 10 MB"
                )

            if not file_content.startswith(b"%PDF-"):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid PDF file"
                )

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".pdf"
            ) as temp_file:
                temp_file.write(file_content)
                document_path = temp_file.name

        # Create pending research session
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO research_sessions (query, status)
                    VALUES (%s, %s)
                    RETURNING id
                    """,
                    (query, "pending")
                )

                session_id = cursor.fetchone()[0]

        # Run research pipeline
        result = run_research(
            query,
            document_path=document_path
        )

        # Save completed research in PostgreSQL
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE research_sessions
                    SET
                        status = %s,
                        research_plan = %s,
                        report = %s,
                        sources = %s,
                        source_assessments = %s,
                        verified_claims = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                    """,
                    (
                        "completed",
                        Jsonb(jsonable_encoder(result["research_plan"])),
                        result["report"],
                        Jsonb(jsonable_encoder(result["sources"])),
                        Jsonb(jsonable_encoder(result["source_assessments"])),
                        Jsonb(jsonable_encoder(result["verified_claims"])),
                        session_id
                    )
                )

        return {
            "session_id": str(session_id),
            "status": "completed",
            "research_plan": result["research_plan"],
            "report": result["report"],
            "sources": result["sources"],
            "source_assessments": result["source_assessments"],
            "verified_claims": result["verified_claims"]
        }

    except HTTPException:
        raise

    except Exception:
        logging.exception("Research generation failed")

        # Mark session as failed if it was already created
        if session_id:
            try:
                with get_db_connection() as conn:
                    with conn.cursor() as cursor:
                        cursor.execute(
                            """
                            UPDATE research_sessions
                            SET
                                status = %s,
                                updated_at = CURRENT_TIMESTAMP
                            WHERE id = %s
                            """,
                            ("failed", session_id)
                        )
            except Exception:
                logging.exception("Failed to update research session status")

        raise HTTPException(
            status_code=500,
            detail="Research generation failed. Please try again."
        )

    finally:
        if document_path and os.path.exists(document_path):
            os.remove(document_path)

        if document:
            document.file.close()

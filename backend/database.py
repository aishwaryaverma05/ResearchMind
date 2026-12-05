
import os
import psycopg

from config.config import get_database_config


def get_db_connection():
    database_url = os.getenv("DATABASE_URL")

    # Production: Neon PostgreSQL
    if database_url:
        return psycopg.connect(
            database_url,
            sslmode="require"
        )

    # Local development: Local PostgreSQL
    return psycopg.connect(**get_database_config())


def init_db():
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS research_sessions (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    query TEXT NOT NULL,
                    status VARCHAR(20) NOT NULL DEFAULT 'pending',
                    research_plan JSONB,
                    report TEXT,
                    sources JSONB,
                    source_assessments JSONB,
                    verified_claims JSONB,
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                )
            """)

        conn.commit()

#!/usr/bin/env python3
"""Sample Python MCP server for Neon PostgreSQL using MCPServer (mcp v2) and psycopg."""

from pathlib import Path
import os
import re

from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer
import psycopg
from psycopg.rows import dict_row

NEON_DIR = Path(__file__).resolve().parent
load_dotenv(NEON_DIR / ".env")

mcp = MCPServer("neon-postgres")

READ_ONLY_PREFIX = re.compile(r"^\s*(select|with)\b", re.IGNORECASE)
FORBIDDEN_KEYWORDS = re.compile(
    r"\b(insert|update|delete|drop|alter|create|truncate|grant|revoke|copy)\b",
    re.IGNORECASE,
)


def _get_database_url() -> str:
    url = os.getenv("DATABASE_URL", "").strip()
    if not url or "USER:PASSWORD@" in url:
        raise RuntimeError(
            "DATABASE_URL is not configured. Copy neon/.env.example to neon/.env "
            "and set your Neon Postgres connection string."
        )
    return url


@mcp.tool()
def list_tables() -> list[str]:
    """List all user tables in the public schema of the Neon database."""
    with psycopg.connect(_get_database_url()) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                ORDER BY table_name;
                """
            )
            return [row[0] for row in cur.fetchall()]


@mcp.tool()
def describe_table(table_name: str) -> list[dict]:
    """Return column names, types, nullability, and defaults for a public table."""
    with psycopg.connect(_get_database_url()) as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT column_name, data_type, is_nullable, column_default
                FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name = %s
                ORDER BY ordinal_position;
                """,
                (table_name,),
            )
            return [dict(row) for row in cur.fetchall()]


@mcp.tool()
def run_select_query(query: str, max_rows: int = 100) -> list[dict]:
    """Run a read-only SELECT/WITH query against Neon and return up to max_rows rows."""
    cleaned = query.strip().rstrip(";")
    if ";" in cleaned:
        raise ValueError("Only a single SQL statement is allowed.")
    if not READ_ONLY_PREFIX.match(cleaned) or FORBIDDEN_KEYWORDS.search(cleaned):
        raise ValueError("Only read-only SELECT/WITH queries are allowed.")

    limit = max(1, min(max_rows, 500))
    with psycopg.connect(_get_database_url(), options="-c default_transaction_read_only=on") as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(cleaned)
            return [dict(row) for row in cur.fetchmany(limit)]


@mcp.tool()
def add_study_note(topic: str, summary: str, status: str = "learning") -> dict:
    """Insert a study note into the study_notes table and return the created row."""
    with psycopg.connect(_get_database_url()) as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                INSERT INTO study_notes (topic, summary, status)
                VALUES (%s, %s, %s)
                RETURNING id, topic, summary, status, created_at::text;
                """,
                (topic, summary, status),
            )
            row = cur.fetchone()
            conn.commit()
            return dict(row)


if __name__ == "__main__":
    mcp.run()

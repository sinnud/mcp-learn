#!/usr/bin/env python3
"""Verify Neon PostgreSQL connectivity and optionally run schema_and_seed.sql."""

import argparse
from pathlib import Path
import os
import sys

from dotenv import load_dotenv
import psycopg

NEON_DIR = Path(__file__).resolve().parent
load_dotenv(NEON_DIR / ".env")


def main() -> int:
    parser = argparse.ArgumentParser(description="Test Neon PostgreSQL connection.")
    parser.add_argument(
        "--init",
        action="store_true",
        help="Execute schema_and_seed.sql before checking tables.",
    )
    args = parser.parse_args()

    database_url = os.getenv("DATABASE_URL")
    if not database_url or "USER:PASSWORD@" in database_url:
        print(
            "Error: Set a real DATABASE_URL in neon/.env (see neon/.env.example).",
            file=sys.stderr,
        )
        return 1

    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT version(), current_database();")
            version, db_name = cur.fetchone()
            print(f"Connected to database '{db_name}': {version}")

            if args.init:
                sql_path = NEON_DIR / "schema_and_seed.sql"
                cur.execute(sql_path.read_text(encoding="utf-8"))
                conn.commit()
                print(f"Executed {sql_path.name}")

            cur.execute(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                ORDER BY table_name;
                """
            )
            tables = [row[0] for row in cur.fetchall()]
            print("Public tables:", tables if tables else "(none yet — run with --init)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

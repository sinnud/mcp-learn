#!/usr/bin/env python3
"""Export the workbook's second sheet and optionally load it into Neon."""

import argparse
import csv
from datetime import date, datetime, time
from pathlib import Path
import os
import sys

from dotenv import load_dotenv
from openpyxl import load_workbook

NEON_DIR = Path(__file__).resolve().parent
REPO_DIR = NEON_DIR.parent
DEFAULT_WORKBOOK = REPO_DIR / "userdata" / "2025taxprep.xlsx"
DEFAULT_CSV = REPO_DIR / "userdata" / "2025taxprep_second_sheet.csv"
TABLE_NAME = "stg_data"


def validate_headers(row: tuple[object, ...] | None) -> list[str]:
    if row is None:
        raise ValueError("The second worksheet is empty.")

    headers = [str(value).strip() if value is not None else "" for value in row]
    while headers and not headers[-1]:
        headers.pop()
    if not headers:
        raise ValueError("The second worksheet has no column headers in row 1.")
    if any(not header for header in headers):
        raise ValueError("The header row contains an empty column name.")
    if len(set(headers)) != len(headers):
        raise ValueError("The header row contains duplicate column names.")
    return headers


def csv_value(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.isoformat(sep=" ")
    if isinstance(value, (date, time)):
        return value.isoformat()
    return str(value)


def export_second_sheet(workbook_path: Path, csv_path: Path) -> tuple[str, list[str], int]:
    if not workbook_path.is_file():
        raise FileNotFoundError(f"Workbook not found: {workbook_path}")

    workbook = load_workbook(workbook_path, read_only=True, data_only=True)
    try:
        if len(workbook.worksheets) < 2:
            raise ValueError("The workbook does not contain a second worksheet.")
        worksheet = workbook.worksheets[1]
        header_row = next(
            worksheet.iter_rows(min_row=1, max_row=1, values_only=True),
            None,
        )
        headers = validate_headers(header_row)
        csv_path.parent.mkdir(parents=True, exist_ok=True)

        row_count = 0
        with csv_path.open("w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output, lineterminator="\n")
            writer.writerow(headers)
            for row_number, row in enumerate(
                worksheet.iter_rows(min_row=2, values_only=True),
                start=2,
            ):
                if any(value is not None for value in row[len(headers):]):
                    raise ValueError(
                        f"Worksheet row {row_number} has data beyond the header columns."
                    )
                values = row[:len(headers)]
                if not any(value is not None and value != "" for value in values):
                    continue
                values += (None,) * (len(headers) - len(values))
                writer.writerow([csv_value(value) for value in values])
                row_count += 1
        return worksheet.title, headers, row_count
    finally:
        workbook.close()


def upload_csv(csv_path: Path, headers: list[str]) -> None:
    load_dotenv(NEON_DIR / ".env")
    database_url = os.getenv("DATABASE_URL_UNPOOLED") or os.getenv("DATABASE_URL")
    if not database_url or "USER:PASSWORD@" in database_url:
        raise RuntimeError(
            "Set a real DATABASE_URL or DATABASE_URL_UNPOOLED in neon/.env."
        )

    import psycopg
    from psycopg import sql

    column_definitions = sql.SQL(", ").join(
        sql.SQL("{} TEXT").format(sql.Identifier(header))
        for header in headers
    )
    copy_columns = sql.SQL(", ").join(sql.Identifier(header) for header in headers)
    create_table = sql.SQL("CREATE TABLE {} ({})").format(
        sql.Identifier("public", TABLE_NAME),
        column_definitions,
    )
    copy_statement = sql.SQL(
        "COPY {} ({}) FROM STDIN WITH (FORMAT CSV, HEADER TRUE)"
    ).format(
        sql.Identifier("public", TABLE_NAME),
        copy_columns,
    )

    with psycopg.connect(database_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT to_regclass(%s)", (f"public.{TABLE_NAME}",))
            if cursor.fetchone()[0] is not None:
                raise RuntimeError(
                    f"public.{TABLE_NAME} already exists; refusing to overwrite it."
                )
            cursor.execute(create_table)
            with cursor.copy(copy_statement) as copy:
                with csv_path.open("rb") as source:
                    while chunk := source.read(1024 * 1024):
                        copy.write(chunk)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export the second worksheet to CSV and optionally load it into Neon."
    )
    parser.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument(
        "--upload",
        action="store_true",
        help="Upload the CSV to Neon as public.stg_data (requires explicit confirmation).",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Confirm the Neon upload without an interactive prompt.",
    )
    args = parser.parse_args()

    if args.yes and not args.upload:
        parser.error("--yes can only be used together with --upload.")

    sheet_name, headers, row_count = export_second_sheet(args.workbook, args.csv)
    print(f"Exported sheet {sheet_name!r} ({row_count} data rows) to {args.csv}.")
    print(f"Columns: {headers}")

    if not args.upload:
        print("CSV-only mode; no database connection was made.")
        return 0

    if not args.yes:
        if not sys.stdin.isatty():
            raise RuntimeError("Use --yes to confirm the Neon upload in a non-interactive run.")
        answer = input(
            f"Upload {row_count} rows from this CSV to public.{TABLE_NAME} in Neon? [yes/no] "
        )
        if answer.strip().lower() != "yes":
            print("Upload cancelled.")
            return 0

    upload_csv(args.csv, headers)
    print(f"Loaded {row_count} rows into public.{TABLE_NAME}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

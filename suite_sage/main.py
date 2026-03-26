from __future__ import annotations

import argparse

from suite_sage.config import get_settings
from suite_sage.database import initialize_database, reset_database
from suite_sage.seed import seed_if_empty
from suite_sage.web.app import run_server


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run SuiteSage, an intelligent QA release-planning platform.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind the local web server to.")
    parser.add_argument("--port", type=int, default=8765, help="Port to bind the local web server to.")
    parser.add_argument(
        "--reset-db",
        action="store_true",
        help="Delete the existing SQLite database and recreate it.",
    )
    parser.add_argument(
        "--seed-only",
        action="store_true",
        help="Seed the database and exit without starting the web server.",
    )
    parser.add_argument(
        "--no-seed",
        action="store_true",
        help="Start without inserting the default sample data.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    settings = get_settings(host=args.host, port=args.port)

    if args.reset_db:
        reset_database(settings)
    else:
        initialize_database(settings)

    if not args.no_seed:
        seed_if_empty(settings)

    if args.seed_only:
        print(f"SuiteSage database ready at {settings.db_path}")
        return

    run_server(settings)


if __name__ == "__main__":
    main()

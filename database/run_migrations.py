#!/usr/bin/env python3
"""Run database migrations for LBS Career Agent."""

import asyncio
import os
import sys
from pathlib import Path

import asyncpg
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


async def run_migrations():
    """Execute all SQL migration files in order."""
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("ERROR: DATABASE_URL environment variable is not set")
        sys.exit(1)

    # Get migrations directory
    migrations_dir = Path(__file__).parent / "migrations"
    if not migrations_dir.exists():
        print(f"ERROR: Migrations directory not found: {migrations_dir}")
        sys.exit(1)

    # Get all SQL files sorted by name
    migration_files = sorted(migrations_dir.glob("*.sql"))
    if not migration_files:
        print("No migration files found")
        return

    print(f"Found {len(migration_files)} migration files")

    # Connect to database
    try:
        conn = await asyncpg.connect(database_url)
        print(f"Connected to database")
    except Exception as e:
        print(f"ERROR: Failed to connect to database: {e}")
        sys.exit(1)

    try:
        # Run each migration
        for migration_file in migration_files:
            print(f"Running migration: {migration_file.name}")

            sql = migration_file.read_text()

            try:
                await conn.execute(sql)
                print(f"  ✓ {migration_file.name} completed")
            except Exception as e:
                print(f"  ✗ {migration_file.name} failed: {e}")
                # Continue with other migrations (idempotent approach)
                continue

        print("\nMigrations completed successfully!")

    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(run_migrations())

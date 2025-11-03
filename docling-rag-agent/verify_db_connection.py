#!/usr/bin/env python3
"""
Verify Database Connection
===========================
This script verifies that the database connection is working correctly
and checks if the required tables exist.
"""

import asyncio
import os
import sys
import logging
from dotenv import load_dotenv
import asyncpg

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


async def verify_connection():
    """Verify database connection and schema."""

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        logger.error("❌ DATABASE_URL environment variable not set")
        logger.info("\nPlease set DATABASE_URL in your .env file")
        logger.info("Example: DATABASE_URL=postgresql://user:pass@host:port/database")
        return False

    # Mask password in logs
    masked_url = database_url
    if "@" in database_url:
        parts = database_url.split("@")
        if ":" in parts[0]:
            user_pass = parts[0].split("://")[1]
            if ":" in user_pass:
                user, _ = user_pass.split(":", 1)
                masked_url = database_url.replace(user_pass, f"{user}:***")

    logger.info(f"Testing connection to: {masked_url}")

    try:
        # Test basic connection
        logger.info("Attempting to connect to database...")
        conn = await asyncpg.connect(database_url)
        logger.info("✅ Successfully connected to database!")

        # Check PostgreSQL version
        version = await conn.fetchval("SELECT version()")
        logger.info(f"PostgreSQL version: {version.split(',')[0]}")

        # Check for vector extension
        logger.info("\nChecking for required extensions...")
        vector_ext = await conn.fetchval(
            "SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname = 'vector')"
        )
        if vector_ext:
            logger.info("✅ pgvector extension is installed")
        else:
            logger.warning("⚠️  pgvector extension is NOT installed")
            logger.info("   Run: CREATE EXTENSION vector;")

        # Check for uuid extension
        uuid_ext = await conn.fetchval(
            "SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname = 'uuid-ossp')"
        )
        if uuid_ext:
            logger.info("✅ uuid-ossp extension is installed")
        else:
            logger.warning("⚠️  uuid-ossp extension is NOT installed")
            logger.info('   Run: CREATE EXTENSION "uuid-ossp";')

        # Check for required tables
        logger.info("\nChecking for required tables...")

        documents_table = await conn.fetchval(
            "SELECT EXISTS(SELECT 1 FROM information_schema.tables WHERE table_name = 'documents')"
        )
        if documents_table:
            logger.info("✅ 'documents' table exists")
            # Count documents
            doc_count = await conn.fetchval("SELECT COUNT(*) FROM documents")
            logger.info(f"   Contains {doc_count} document(s)")
        else:
            logger.warning("⚠️  'documents' table does NOT exist")
            logger.info("   Run the schema.sql file to create tables")

        chunks_table = await conn.fetchval(
            "SELECT EXISTS(SELECT 1 FROM information_schema.tables WHERE table_name = 'chunks')"
        )
        if chunks_table:
            logger.info("✅ 'chunks' table exists")
            # Count chunks
            chunk_count = await conn.fetchval("SELECT COUNT(*) FROM chunks")
            logger.info(f"   Contains {chunk_count} chunk(s)")
        else:
            logger.warning("⚠️  'chunks' table does NOT exist")
            logger.info("   Run the schema.sql file to create tables")

        # Check for match_chunks function
        match_function = await conn.fetchval(
            """
            SELECT EXISTS(
                SELECT 1 FROM pg_proc p
                JOIN pg_namespace n ON p.pronamespace = n.oid
                WHERE n.nspname = 'public' AND p.proname = 'match_chunks'
            )
            """
        )
        if match_function:
            logger.info("✅ 'match_chunks' function exists")
        else:
            logger.warning("⚠️  'match_chunks' function does NOT exist")
            logger.info("   Run the schema.sql file to create the function")

        await conn.close()

        # Final summary
        logger.info("\n" + "=" * 60)
        if vector_ext and uuid_ext and documents_table and chunks_table and match_function:
            logger.info("✅ DATABASE READY - All checks passed!")
            logger.info("=" * 60)
            logger.info("\nYou can now run: uv run python ingest_acoustics_docs.py --verbose")
            return True
        else:
            logger.warning("⚠️  DATABASE NEEDS SETUP")
            logger.info("=" * 60)
            logger.info("\nPlease run the schema.sql file in Supabase SQL Editor:")
            logger.info("1. Go to Supabase Dashboard → SQL Editor")
            logger.info("2. Copy contents of sql/schema.sql")
            logger.info("3. Paste and execute")
            logger.info("4. Run this script again to verify")
            return False

    except asyncpg.exceptions.InvalidCatalogNameError:
        logger.error("❌ Database does not exist")
        logger.info("\nThe specified database was not found.")
        logger.info("Please check your DATABASE_URL in .env file")
        return False

    except asyncpg.exceptions.InvalidPasswordError:
        logger.error("❌ Invalid password")
        logger.info("\nThe password in your DATABASE_URL is incorrect.")
        logger.info("Please check your DATABASE_URL in .env file")
        return False

    except asyncpg.exceptions.PostgresConnectionError as e:
        logger.error(f"❌ Connection error: {e}")
        logger.info("\nCould not connect to the database.")
        logger.info("Please verify:")
        logger.info("1. The hostname is correct")
        logger.info("2. The port is correct (usually 5432 or 6543 for Supabase)")
        logger.info("3. Your network can reach the database")
        logger.info("4. The database is running")
        return False

    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        logger.error(f"Error type: {type(e).__name__}")
        import traceback

        logger.debug(traceback.format_exc())
        return False


async def main():
    """Main entry point."""
    logger.info("=" * 60)
    logger.info("DATABASE CONNECTION VERIFICATION")
    logger.info("=" * 60)
    logger.info("")

    success = await verify_connection()

    logger.info("")

    if success:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\n\nVerification interrupted by user")
        sys.exit(130)

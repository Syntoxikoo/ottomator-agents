#!/usr/bin/env python3
"""
Test Supabase Client Connection
================================
Test connection using Supabase REST API client
"""

import os
from dotenv import load_dotenv
from supabase import create_client

# Load environment variables
load_dotenv()


def test_supabase_connection():
    """Test Supabase API connection."""
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_ANON_KEY")

    if not url or not key:
        print("❌ SUPABASE_URL or SUPABASE_ANON_KEY not set in .env file")
        return False

    print(f"Testing connection to: {url}")
    print()

    try:
        # Create client
        client = create_client(url, key)
        print("✅ Supabase client created successfully")

        # Test query - count documents
        result = client.table("documents").select("*", count="exact").limit(1).execute()
        print(f"✅ Successfully queried documents table")
        print(f"   Total documents: {result.count}")

        # Test chunks table
        result = client.table("chunks").select("*", count="exact").limit(1).execute()
        print(f"✅ Successfully queried chunks table")
        print(f"   Total chunks: {result.count}")

        print()
        print("=" * 60)
        print("✅ ALL TESTS PASSED - Supabase API connection working!")
        print("=" * 60)
        print()
        print("You can now use Supabase REST API for ingestion.")
        print("The direct PostgreSQL connection can be bypassed.")

        return True

    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False


if __name__ == "__main__":
    success = test_supabase_connection()
    exit(0 if success else 1)

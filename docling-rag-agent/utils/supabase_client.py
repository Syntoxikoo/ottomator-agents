"""
Supabase Client Wrapper
========================
Alternative database connection using Supabase Python client
for better compatibility and reliability.
"""

import os
import json
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

# Try to import supabase client
try:
    from supabase import create_client, Client

    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    logger.warning("Supabase client not installed. Install with: pip install supabase")


class SupabaseDBClient:
    """Alternative database client using Supabase REST API."""

    def __init__(self):
        """Initialize Supabase client."""
        if not SUPABASE_AVAILABLE:
            raise ImportError("Supabase client not installed")

        self.url = os.getenv("SUPABASE_URL")
        self.key = os.getenv("SUPABASE_SERVICE_KEY") or os.getenv("SUPABASE_ANON_KEY")

        if not self.url or not self.key:
            raise ValueError(
                "SUPABASE_URL and SUPABASE_SERVICE_KEY (or SUPABASE_ANON_KEY) "
                "environment variables must be set"
            )

        self.client: Client = create_client(self.url, self.key)
        logger.info(f"Supabase client initialized for {self.url}")

    async def insert_document(
        self, title: str, source: str, content: str, metadata: Dict[str, Any]
    ) -> str:
        """
        Insert a document.

        Returns:
            Document ID
        """
        result = (
            self.client.table("documents")
            .insert({"title": title, "source": source, "content": content, "metadata": metadata})
            .execute()
        )

        if result.data:
            return result.data[0]["id"]
        raise Exception("Failed to insert document")

    async def insert_chunk(
        self,
        document_id: str,
        content: str,
        embedding: List[float],
        chunk_index: int,
        metadata: Dict[str, Any],
        token_count: int,
    ):
        """Insert a chunk."""
        self.client.table("chunks").insert(
            {
                "document_id": document_id,
                "content": content,
                "embedding": embedding,
                "chunk_index": chunk_index,
                "metadata": metadata,
                "token_count": token_count,
            }
        ).execute()

    async def delete_all_documents(self):
        """Delete all documents (cascades to chunks)."""
        self.client.table("documents").delete().neq(
            "id", "00000000-0000-0000-0000-000000000000"
        ).execute()

    async def delete_all_chunks(self):
        """Delete all chunks."""
        self.client.table("chunks").delete().neq(
            "id", "00000000-0000-0000-0000-000000000000"
        ).execute()

    async def search_chunks(
        self, query_embedding: List[float], match_count: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search for similar chunks using vector similarity.

        Note: This uses Supabase's RPC function for vector search.
        """
        result = self.client.rpc(
            "match_chunks", {"query_embedding": query_embedding, "match_count": match_count}
        ).execute()

        return result.data if result.data else []

    async def test_connection(self) -> bool:
        """Test the connection."""
        try:
            # Try to query the documents table
            result = self.client.table("documents").select("count").limit(1).execute()
            return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False

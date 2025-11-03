"""
Supabase Semantic Search Module
================================
Uses Supabase MCP Server for semantic search operations on scientific documents.
This module provides functions for querying the acoustics knowledge base.
"""

import asyncio
import logging
import os
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from openai import AsyncOpenAI

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class SupabaseSemanticSearch:
    """
    Semantic search interface using Supabase MCP Server.

    This class provides methods to search through scientific documents
    (books, papers, etc.) about acoustics and related sciences.
    """

    def __init__(self):
        """Initialize the semantic search with OpenAI embeddings."""
        self.openai_client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.embedding_model = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
        self.embedding_dimension = 1536

    async def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a text query using OpenAI.

        Args:
            text: The text to embed

        Returns:
            List of floats representing the embedding vector
        """
        try:
            response = await self.openai_client.embeddings.create(
                model=self.embedding_model, input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
            raise

    async def search_acoustics_knowledge(
        self, query: str, limit: int = 5, similarity_threshold: float = 0.5
    ) -> List[Dict[str, Any]]:
        """
        Search the acoustics knowledge base using semantic similarity.

        This method is designed to help the agent find expert knowledge from
        scientific documents including books, papers, and other technical materials
        about acoustics, signal processing, spatial audio, and related fields.

        Args:
            query: Natural language query about acoustics or related sciences
            limit: Maximum number of results to return (default: 5)
            similarity_threshold: Minimum similarity score (0-1) to include results (default: 0.5)

        Returns:
            List of dictionaries containing:
                - chunk_id: UUID of the chunk
                - document_id: UUID of the source document
                - content: The text content of the chunk
                - similarity: Similarity score (0-1)
                - metadata: Additional metadata
                - document_title: Title of the source document
                - document_source: Path to the source document

        Example:
            >>> searcher = SupabaseSemanticSearch()
            >>> results = await searcher.search_acoustics_knowledge(
            ...     "What is the Helmholtz resonator equation?"
            ... )
            >>> for result in results:
            ...     print(f"Source: {result['document_title']}")
            ...     print(f"Content: {result['content']}")
            ...     print(f"Similarity: {result['similarity']:.2f}")
        """
        try:
            # Generate embedding for the query
            logger.info(f"Generating embedding for query: {query}")
            query_embedding = await self.generate_embedding(query)

            # Format embedding as PostgreSQL vector string
            embedding_str = "[" + ",".join(map(str, query_embedding)) + "]"

            # Note: In a real implementation with Supabase MCP Server,
            # you would call the mcp_supabase_execute_sql function here.
            # For now, we'll use direct asyncpg connection for demonstration.

            from utils.db_utils import db_pool

            if not db_pool:
                raise RuntimeError("Database pool not initialized")

            async with db_pool.acquire() as conn:
                results = await conn.fetch(
                    """
                    SELECT * FROM match_chunks(
                        $1::vector,
                        $2::int,
                        $3::float
                    )
                    """,
                    embedding_str,
                    limit,
                    similarity_threshold,
                )

            # Format results
            formatted_results = []
            for row in results:
                formatted_results.append(
                    {
                        "chunk_id": str(row["chunk_id"]),
                        "document_id": str(row["document_id"]),
                        "content": row["content"],
                        "similarity": float(row["similarity"]),
                        "metadata": row["metadata"],
                        "document_title": row["document_title"],
                        "document_source": row["document_source"],
                    }
                )

            logger.info(f"Found {len(formatted_results)} results for query")
            return formatted_results

        except Exception as e:
            logger.error(f"Semantic search failed: {e}")
            raise

    async def search_by_topic(
        self, topic: str, subtopic: Optional[str] = None, limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search by specific topic area in acoustics.

        Args:
            topic: Main topic (e.g., "horn acoustics", "spatial audio")
            subtopic: Optional subtopic for more specific search
            limit: Maximum number of results

        Returns:
            List of search results
        """
        query = topic
        if subtopic:
            query = f"{topic}: {subtopic}"

        return await self.search_acoustics_knowledge(query, limit=limit)

    async def find_similar_content(
        self, reference_text: str, limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find content similar to a given reference text.

        Useful for finding related concepts or expanding on a topic.

        Args:
            reference_text: The reference text to find similar content for
            limit: Maximum number of results

        Returns:
            List of similar content chunks
        """
        return await self.search_acoustics_knowledge(reference_text, limit=limit)


# Standalone functions for easy integration with the RAG agent


async def search_acoustics_knowledge_base(
    query: str, limit: int = 5, similarity_threshold: float = 0.5
) -> str:
    """
    Standalone function for searching acoustics knowledge base.

    This function can be used directly by the RAG agent as a tool.

    Args:
        query: Natural language query
        limit: Maximum results
        similarity_threshold: Minimum similarity score

    Returns:
        Formatted string with search results
    """
    try:
        searcher = SupabaseSemanticSearch()
        results = await searcher.search_acoustics_knowledge(
            query, limit=limit, similarity_threshold=similarity_threshold
        )

        if not results:
            return f"No relevant information found for query: '{query}'"

        # Format results as a readable string
        output_parts = [f"Found {len(results)} relevant results for: '{query}'\n"]

        for i, result in enumerate(results, 1):
            output_parts.append(
                f"\n--- Result {i} (Similarity: {result['similarity']:.2f}) ---\n"
                f"Source: {result['document_title']} ({result['document_source']})\n"
                f"Content:\n{result['content']}\n"
            )

        return "".join(output_parts)

    except Exception as e:
        logger.error(f"Error in search_acoustics_knowledge_base: {e}")
        return f"Error searching knowledge base: {str(e)}"


async def main():
    """Test the semantic search functionality."""
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # Initialize database connection
    from utils.db_utils import initialize_database, close_database

    await initialize_database()

    try:
        searcher = SupabaseSemanticSearch()

        # Example queries
        test_queries = [
            "What is a Helmholtz resonator?",
            "Explain viscothermal losses in acoustics",
            "How does spatial audio work?",
            "What are lumped element models in acoustics?",
        ]

        for query in test_queries:
            print(f"\n{'='*80}")
            print(f"Query: {query}")
            print("=" * 80)

            results = await searcher.search_acoustics_knowledge(query, limit=3)

            if results:
                for i, result in enumerate(results, 1):
                    print(f"\nResult {i} (Similarity: {result['similarity']:.2f})")
                    print(f"Source: {result['document_title']}")
                    print(f"Content preview: {result['content'][:200]}...")
            else:
                print("No results found")

    finally:
        await close_database()


if __name__ == "__main__":
    asyncio.run(main())

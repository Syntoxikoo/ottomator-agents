#!/usr/bin/env python3
"""
Test Single File Ingestion with Formula & Code Enrichment
==========================================================
This script tests the ingestion of a single file to verify that formulas
and code blocks are properly extracted using Docling's enrichment features.

Usage:
    python test_single_file_ingest.py path/to/file.pdf
"""

import asyncio
import sys
import logging
from pathlib import Path

from ingestion.ingest import DocumentIngestionPipeline, IngestionConfig


async def test_single_file(file_path: str):
    """Test ingestion of a single file."""

    # Configure logging
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    logger = logging.getLogger(__name__)

    # Check if file exists
    if not Path(file_path).exists():
        logger.error(f"File not found: {file_path}")
        return False

    logger.info(f"Testing ingestion of: {file_path}")
    logger.info("Formula enrichment: ENABLED")
    logger.info("Code enrichment: ENABLED")

    # Create ingestion configuration
    config = IngestionConfig(
        chunk_size=1000, chunk_overlap=200, use_semantic_chunking=True, max_chunk_size=2000
    )

    # Create a temporary folder structure
    temp_docs_folder = Path(file_path).parent

    # Create pipeline
    pipeline = DocumentIngestionPipeline(
        config=config,
        documents_folder=str(temp_docs_folder),
        clean_before_ingest=False,  # Don't clean since we're testing
    )

    try:
        await pipeline.initialize()

        # Process the single file
        logger.info("Starting ingestion...")
        result = await pipeline._ingest_single_document(file_path)

        # Print results
        logger.info("\n" + "=" * 60)
        logger.info("INGESTION COMPLETE")
        logger.info("=" * 60)
        logger.info(f"Document: {result.title}")
        logger.info(f"Document ID: {result.document_id}")
        logger.info(f"Chunks created: {result.chunks_created}")
        logger.info(f"Processing time: {result.processing_time_ms:.0f}ms")

        if result.errors:
            logger.error("\nErrors encountered:")
            for error in result.errors:
                logger.error(f"  - {error}")
            return False
        else:
            logger.info("\n✅ Ingestion successful!")

            # Query to show sample chunks with formulas
            from utils.db_utils import db_pool

            async with db_pool.acquire() as conn:
                # Get chunks that might contain formulas (look for LaTeX markers)
                formula_chunks = await conn.fetch(
                    """
                    SELECT content, metadata 
                    FROM chunks 
                    WHERE document_id = $1::uuid
                    AND (content LIKE '%$%' OR content LIKE '%\\%' OR content LIKE '%formula%')
                    LIMIT 5
                    """,
                    result.document_id,
                )

                if formula_chunks:
                    logger.info("\n" + "=" * 60)
                    logger.info("SAMPLE CHUNKS WITH POTENTIAL FORMULAS")
                    logger.info("=" * 60)
                    for i, chunk in enumerate(formula_chunks, 1):
                        logger.info(f"\nChunk {i}:")
                        logger.info(f"Content preview: {chunk['content'][:300]}...")
                        logger.info(f"Metadata: {chunk['metadata']}")

                # Get total chunk count
                total_chunks = await conn.fetchval(
                    "SELECT COUNT(*) FROM chunks WHERE document_id = $1::uuid", result.document_id
                )
                logger.info(f"\nTotal chunks stored in database: {total_chunks}")

            return True

    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)
        return False
    finally:
        await pipeline.close()


def main():
    """Main entry point."""
    if len(sys.argv) != 2:
        print("Usage: python test_single_file_ingest.py <path-to-file>")
        print("\nExample:")
        print("  python test_single_file_ingest.py documents/Acoustique/Horn/example.pdf")
        return 1

    file_path = sys.argv[1]

    try:
        success = asyncio.run(test_single_file(file_path))
        return 0 if success else 1
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        return 130
    except Exception as e:
        print(f"\n\nFatal error: {e}")
        return 1


if __name__ == "__main__":
    exit(main())

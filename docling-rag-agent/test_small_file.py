#!/usr/bin/env python3
"""
Test ingestion with a small file to verify error handling works
"""

import asyncio
import logging
from pathlib import Path

from ingestion.ingest import DocumentIngestionPipeline, IngestionConfig


async def test_small_file():
    """Test with the smallest file"""
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler("test_small_ingestion.log"),
            logging.StreamHandler()
        ]
    )

    logger = logging.getLogger(__name__)

    # Define ingestion configuration
    config = IngestionConfig(
        chunk_size=1000,
        chunk_overlap=200,
        use_semantic_chunking=True,
        max_chunk_size=2000
    )

    # Create pipeline
    pipeline = DocumentIngestionPipeline(
        config=config,
        documents_folder="documents",
        clean_before_ingest=True  # Clean before test
    )

    # Test file - the smallest one (119K)
    test_file = "documents/Non-linear-electroacoustics/34871-LecturePlan-J2025_v1.pdf"
    
    logger.info(f"Testing ingestion with: {test_file}")
    logger.info(f"Configuration: chunk_size={config.chunk_size}, overlap={config.chunk_overlap}")

    try:
        # Manually test single file
        result = await pipeline._ingest_single_document(test_file)
        
        logger.info("\n" + "=" * 80)
        logger.info("TEST COMPLETE")
        logger.info("=" * 80)
        
        if result.errors:
            logger.error(f"❌ FAILED: {result.title}")
            for error in result.errors:
                logger.error(f"   Error: {error}")
        else:
            logger.info(f"✅ SUCCESS: {result.title}")
            logger.info(f"   Document ID: {result.document_id}")
            logger.info(f"   Chunks created: {result.chunks_created}")
            logger.info(f"   Processing time: {result.processing_time_ms/1000:.1f}s")
        
        logger.info("=" * 80)

    except Exception as e:
        logger.error(f"❌ TEST FAILED WITH EXCEPTION: {e}", exc_info=True)
        raise
    finally:
        await pipeline.close()


if __name__ == "__main__":
    asyncio.run(test_small_file())

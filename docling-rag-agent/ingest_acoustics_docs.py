#!/usr/bin/env python3
"""
Ingest Acoustics Documents into Supabase
=========================================
This script processes all documents in the documents/ folder and ingests them
into the Supabase database for semantic search.

Usage:
    python ingest_acoustics_docs.py [--clean] [--verbose]
"""

import asyncio
import argparse
import logging
from pathlib import Path

from ingestion.ingest import DocumentIngestionPipeline, IngestionConfig


async def ingest_acoustics_documents(clean: bool = True, verbose: bool = False):
    """
    Ingest all acoustics-related documents.

    Args:
        clean: Whether to clean existing data before ingestion
        verbose: Enable verbose logging
    """
    # Configure logging
    log_level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=log_level, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    logger = logging.getLogger(__name__)

    # Define ingestion configuration
    config = IngestionConfig(
        chunk_size=1000, chunk_overlap=200, use_semantic_chunking=True, max_chunk_size=2000
    )

    # Create pipeline
    pipeline = DocumentIngestionPipeline(
        config=config, documents_folder="documents", clean_before_ingest=clean
    )

    logger.info("Starting acoustics document ingestion...")
    logger.info(
        f"Configuration: chunk_size={config.chunk_size}, "
        f"overlap={config.chunk_overlap}, "
        f"semantic_chunking={config.use_semantic_chunking}"
    )

    if clean:
        logger.warning("Will clean existing data before ingestion")

    # Progress callback
    def progress(current: int, total: int):
        percentage = (current / total) * 100
        print(f"Progress: {current}/{total} documents ({percentage:.1f}%)")

    try:
        # Run ingestion
        results = await pipeline.ingest_documents(progress_callback=progress)

        # Print summary
        print("\n" + "=" * 80)
        print("INGESTION COMPLETE")
        print("=" * 80)

        total_chunks = sum(r.chunks_created for r in results)
        total_errors = sum(len(r.errors) for r in results)
        successful = sum(1 for r in results if not r.errors)

        print(f"\nDocuments processed: {len(results)}")
        print(f"Successful: {successful}")
        print(f"Failed: {len(results) - successful}")
        print(f"Total chunks created: {total_chunks}")
        print(f"Total errors: {total_errors}")

        if results:
            avg_chunks = total_chunks / len(results)
            print(f"Average chunks per document: {avg_chunks:.1f}")

        print("\nDocument breakdown:")
        print("-" * 80)

        for result in results:
            status = "✓" if not result.errors else "✗"
            print(f"  {status} {result.title}")
            print(f"     Chunks: {result.chunks_created}")
            print(f"     Processing time: {result.processing_time_ms:.0f}ms")

            if result.errors:
                for error in result.errors:
                    print(f"     Error: {error}")

        print("\n" + "=" * 80)

        # Check document categories
        acoustics_topics = {
            "horn": 0,
            "lumped": 0,
            "viscothermal": 0,
            "spatial": 0,
            "machine": 0,
            "numerical": 0,
            "electro": 0,
            "nonlinear": 0,
        }

        for result in results:
            title_lower = result.title.lower()
            if "horn" in title_lower:
                acoustics_topics["horn"] += 1
            if "lumped" in title_lower:
                acoustics_topics["lumped"] += 1
            if "viscothermal" in title_lower:
                acoustics_topics["viscothermal"] += 1
            if "spatial" in title_lower:
                acoustics_topics["spatial"] += 1
            if "machine" in title_lower or "ml" in title_lower:
                acoustics_topics["machine"] += 1
            if "numerical" in title_lower:
                acoustics_topics["numerical"] += 1
            if "electro" in title_lower:
                acoustics_topics["electro"] += 1
            if "nonlinear" in title_lower or "non-linear" in title_lower:
                acoustics_topics["nonlinear"] += 1

        print("\nTopic coverage:")
        for topic, count in acoustics_topics.items():
            if count > 0:
                print(f"  {topic.capitalize()}: {count} document(s)")

        print("\n" + "=" * 80)
        logger.info("Ingestion completed successfully")

    except Exception as e:
        logger.error(f"Ingestion failed: {e}", exc_info=True)
        raise
    finally:
        await pipeline.close()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Ingest acoustics documents into Supabase for semantic search"
    )
    parser.add_argument(
        "--no-clean", action="store_true", help="Don't clean existing data (append instead)"
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")

    args = parser.parse_args()

    # Check if documents folder exists
    docs_path = Path("documents")
    if not docs_path.exists():
        print(f"Error: Documents folder not found at {docs_path.absolute()}")
        print("\nExpected structure:")
        print("  documents/")
        print("    Acoustique/")
        print("      Horn/")
        print("      Lumped Element/")
        print("      Viscothermal/")
        print("    Electro-acoustics/")
        print("    machin_learning_for_signal_processing/")
        print("    Non-linear-electroacoustics/")
        print("    Numerical-acoustics/")
        print("    Spatial-audio/")
        return 1

    # Run ingestion
    try:
        asyncio.run(ingest_acoustics_documents(clean=not args.no_clean, verbose=args.verbose))
        return 0
    except KeyboardInterrupt:
        print("\n\nIngestion interrupted by user")
        return 130
    except Exception as e:
        print(f"\n\nFatal error: {e}")
        return 1


if __name__ == "__main__":
    exit(main())

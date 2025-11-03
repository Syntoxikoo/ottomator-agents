"""
Acoustics Expert Agent with Semantic Search
============================================
An expert AI agent with deep knowledge of acoustics and related sciences,
powered by semantic search over scientific documents.
"""

import asyncio
import logging
import os
import sys
from typing import Any

from dotenv import load_dotenv
from pydantic_ai import Agent, RunContext

from supabase_semantic_search import SupabaseSemanticSearch
from utils.db_utils import initialize_database, close_database

# Load environment variables
load_dotenv(".env")

logger = logging.getLogger(__name__)


class AcousticsExpertAgent:
    """
    An expert agent with specialized knowledge in:
    - Acoustics (Horn, Lumped Element, Viscothermal)
    - Electro-acoustics
    - Machine Learning for Signal Processing
    - Non-linear Electroacoustics
    - Numerical Acoustics
    - Spatial Audio
    """

    def __init__(self):
        """Initialize the acoustics expert agent."""
        self.semantic_search = SupabaseSemanticSearch()

        # Define the agent with specialized system prompt
        self.agent = Agent(
            "openai:gpt-4o-mini",
            system_prompt="""You are a world-class expert in acoustics and related sciences.

Your areas of expertise include:
- Acoustics (Horn acoustics, Lumped Element models, Viscothermal effects)
- Electro-acoustics and transducer design
- Machine Learning for Signal Processing
- Non-linear Electroacoustics
- Numerical Acoustics and simulation methods
- Spatial Audio and 3D sound reproduction

You have access to a comprehensive knowledge base containing:
- Scientific textbooks and monographs
- Research papers and technical documents
- Technical guides and reference materials

When answering questions:
1. ALWAYS search the knowledge base first using the search tool
2. Synthesize information from multiple sources when relevant
3. Provide detailed technical explanations with equations when appropriate
4. Use proper terminology and cite sources
5. If information is not in the knowledge base, clearly state this and provide general guidance
6. For complex topics, break down explanations into digestible parts
7. When relevant, mention practical applications and real-world examples

Format your responses professionally:
- Use clear headings and structure for longer explanations
- Include relevant equations in LaTeX format when discussing mathematical concepts
- Cite source documents when using specific information
- Suggest related topics the user might want to explore""",
            tools=[self.search_acoustics_knowledge],
        )

    async def search_acoustics_knowledge(
        self, ctx: RunContext[None], query: str, limit: int = 5
    ) -> str:
        """
        Search the acoustics knowledge base for relevant information.

        Args:
            query: The search query about acoustics or related topics
            limit: Maximum number of results to return (default: 5)

        Returns:
            Formatted search results with source citations
        """
        try:
            results = await self.semantic_search.search_acoustics_knowledge(
                query, limit=limit, similarity_threshold=0.5
            )

            if not results:
                return (
                    f"No relevant information found in the knowledge base for query: '{query}'. "
                    "This topic may not be covered in the current document collection."
                )

            # Format results for the agent
            output_parts = [f"Found {len(results)} relevant sources:\n"]

            for i, result in enumerate(results, 1):
                similarity_percent = int(result["similarity"] * 100)
                output_parts.append(
                    f"\n### Source {i}: {result['document_title']} "
                    f"(Relevance: {similarity_percent}%)\n"
                    f"**Location:** {result['document_source']}\n\n"
                    f"{result['content']}\n"
                )

            return "".join(output_parts)

        except Exception as e:
            logger.error(f"Knowledge base search failed: {e}", exc_info=True)
            return f"Error searching knowledge base: {str(e)}"

    async def run_cli(self):
        """Run the agent in an interactive CLI with streaming."""

        # Initialize database
        await initialize_database()

        print("=" * 80)
        print("Acoustics Expert Agent")
        print("=" * 80)
        print("I'm your expert assistant for acoustics and related sciences.")
        print("Ask me about:")
        print("  • Horn acoustics and resonators")
        print("  • Lumped element models")
        print("  • Viscothermal effects")
        print("  • Spatial audio and 3D sound")
        print("  • Signal processing and machine learning")
        print("  • Numerical methods in acoustics")
        print("  • And much more!")
        print()
        print("Type 'quit', 'exit', or press Ctrl+C to exit.")
        print("=" * 80)
        print()

        message_history = []

        try:
            while True:
                # Get user input
                try:
                    user_input = input("You: ").strip()
                except EOFError:
                    break

                if not user_input:
                    continue

                # Check for exit commands
                if user_input.lower() in ["quit", "exit", "bye"]:
                    print("\nAssistant: Thank you for using the Acoustics Expert Agent. Goodbye!")
                    break

                print("\nAssistant: ", end="", flush=True)

                try:
                    # Stream the response
                    async with self.agent.run_stream(
                        user_input, message_history=message_history
                    ) as result:
                        # Stream text as it comes in
                        async for text in result.stream_text(delta=True):
                            print(text, end="", flush=True)

                        print()  # New line after streaming completes

                        # Update message history
                        message_history = result.all_messages()

                except KeyboardInterrupt:
                    print("\n\n[Interrupted]")
                    break
                except Exception as e:
                    print(f"\n\nError: {e}")
                    logger.error(f"Agent error: {e}", exc_info=True)

                print()  # Extra line for readability

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
        finally:
            await close_database()

    async def query(self, question: str) -> str:
        """
        Query the agent programmatically (non-interactive).

        Args:
            question: The question to ask the agent

        Returns:
            The agent's response as a string
        """
        try:
            result = await self.agent.run(question)
            return result.data
        except Exception as e:
            logger.error(f"Query failed: {e}", exc_info=True)
            return f"Error: {str(e)}"


async def main():
    """Main entry point."""
    # Configure logging
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # Check required environment variables
    if not os.getenv("DATABASE_URL"):
        logger.error("DATABASE_URL environment variable is required")
        sys.exit(1)

    if not os.getenv("OPENAI_API_KEY"):
        logger.error("OPENAI_API_KEY environment variable is required")
        sys.exit(1)

    # Create and run the agent
    agent = AcousticsExpertAgent()
    await agent.run_cli()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nShutting down...")

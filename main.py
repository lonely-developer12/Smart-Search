"""
Learning Assistant Command-Line Interface
Main entry point for CLI usage with support for:
- Search queries via command-line arguments or interactive prompt
- AI-powered explanations using OpenAI/Claude
- Optional export to Markdown or HTML
- Query normalization and caching
"""

from core.builder.knowledge_builder import KnowledgeBuilder
from core.utils.query_normalizer import QueryNormalizer
from core.formulas.models import Formula
from core.utils.formatter import ConsoleFormatter
import argparse


def main():
    """
    Main entry point for the Learning Assistant CLI.
    Orchestrates the entire pipeline: argument parsing, query normalization,
    knowledge building, and result formatting/export.
    """
    # ===== ARGUMENT PARSING =====
    # Configure command-line interface with optional flags
    parser = argparse.ArgumentParser(
        description="Learning Assistant - Extract formulas and resources from Wikipedia"
    )
    parser.add_argument(
        "--ai",
        action="store_true",
        help="Enable AI-powered explanations (slower but more detailed)",
    )
    parser.add_argument(
        "--no-cache", action="store_true", help="Disable local JSON caching"
    )
    parser.add_argument(
        "--export", choices=["markdown", "html"], help="Export results to a file"
    )
    parser.add_argument(
        "query", nargs="?", help="Search query (optional, will prompt if not provided)"
    )

    args = parser.parse_args()

    print("=== Learning Assistant ===")

    # ===== QUERY INPUT =====
    # Get search query from command-line arguments or interactive prompt
    if args.query:
        query = args.query
    else:
        query = input("Enter search term: ").strip()

    # Validate that query is not empty
    if not query:
        print("❌ Empty input")
        return

    # ===== QUERY NORMALIZATION =====
    # Normalize the query to ensure consistent searching and caching
    # Handles unicode, spelling variations, and case normalization
    normalizer = QueryNormalizer()
    normalized_query = normalizer.normalize(query)

    # ===== KNOWLEDGE BUILDER INITIALIZATION =====
    # Initialize the KnowledgeBuilder which orchestrates all data collection
    builder = KnowledgeBuilder(use_cache=not args.no_cache)

    # ===== AI CONFIGURATION =====
    # Configure AI-enhanced explanations if requested by the user
    if args.ai:
        print("🤖 AI Explanations enabled")
        builder.formula_builder.use_ai_explanations = True

    print(f"\n🔍 Processing request: {normalized_query}\n")

    try:
        # ===== BUILD KNOWLEDGE GRAPH =====
        # The build method executes the full pipeline:
        # 1. Wikipedia search and content extraction
        # 2. Formula detection, analysis, and extraction
        # 3. Web search for related resources
        # 4. YouTube search for video tutorials
        summary = builder.build(normalized_query)
    except Exception as e:
        print(f"❌ Error: {e}")
        return

    # ===== OUTPUT FORMATTING =====
    # Initialize the formatter for structured console output with colors and formatting
    formatter = ConsoleFormatter()

    # Notify user if results were served from the local cache (faster response)
    if summary.get("from_cache"):
        print(formatter.color("\n💾 Data loaded from cache (faster!)", "cyan"))

    # Display the high-level summary of found resources in formatted output
    print(formatter.format_summary(summary))

    # ===== FORMULA PREVIEW =====
    # Provide a preview of the most relevant formulas found (max 3)
    formulas = summary.get("resources", {}).get("formulas", [])
    if formulas:
        print(formatter.format_formulas_preview(formulas, max_show=3))

    # ===== ADDITIONAL RESOURCES =====
    # Display counts and availability of additional resources (web articles, videos)
    counts = summary.get("resource_count", {})
    web_count = counts.get("web", 0)
    video_count = counts.get("videos", 0)

    if web_count > 0 or video_count > 0:
        print(
            f"\n{formatter.bold(formatter.color('🔗 Additional Resources:', 'yellow'))}"
        )
        if web_count > 0:
            print(f"  🌐 {web_count} Web articles available")
        if video_count > 0:
            print(f"  🎥 {video_count} Video tutorial(s) found")

    # ===== EXPORT HANDLING =====
    # Handle file export if user specified --export flag (markdown or html)
    if args.export:
        from core.export.markdown_exporter import MarkdownExporter

        exporter = MarkdownExporter()

        if args.export == "markdown":
            # Export to Markdown format (.md file)
            filepath = exporter.export(summary)
            print(f"\n📄 Exported to: {formatter.color(filepath, 'green')}")
        elif args.export == "html":
            # HTML export not yet implemented
            print(f"\n⚠️  HTML export not yet implemented")

    # Final completion message
    print(f"\n{formatter.color('✓ Done', 'green')}")


if __name__ == "__main__":
    main()

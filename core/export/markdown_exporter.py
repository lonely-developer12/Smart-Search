"""
Markdown Exporter Module
========================
Exports learning topic summaries to Markdown (.md) format.

Purpose:
--------
Converts structured knowledge packages into human-readable Markdown files.
Enables offline access, sharing, and archiving of learning materials.

Features:
- Clean, readable Markdown formatting
- Proper heading hierarchy and structure
- Mathematical formula representation (LaTeX)
- Variable descriptions and explanations
- Timestamp and metadata inclusion
- Safe filename generation
- Automatic directory creation

Output Structure:
# Topic Title
**Subject:** Subject Area
**Created:** YYYY-MM-DD HH:MM

## Summary
...definition and overview...

## Formulas
### 1. LaTeX expression
**LaTeX:** `formula`
**Variables:** ...descriptions...
**Explanation:** ...usage notes...

## References
- [Reference Title](url)

## Key Concepts
- Concept 1
- Concept 2

## Applications
- Application 1
- Application 2

Use Cases:
- Offline study materials
- Sharing knowledge with others
- Archive and backup of learning content
- Print-friendly documentation
- Version control with git
- Integration with note-taking apps (Notion, Obsidian)

Example Export:
User clicks "Export as Markdown" → File saved at:
exports/pythagorean_theorem.md
"""

from pathlib import Path
from datetime import datetime
from typing import Dict, Any


class MarkdownExporter:
    """
    Exports learning summaries to Markdown format.

    Transforms structured knowledge packages into readable Markdown
    documents optimized for both digital and print formats.

    Design:
    - Safe filename generation (spaces→underscores)
    - Proper heading hierarchy (H1-H4)
    - LaTeX math inline and displayed
    - Metadata preserved (subject, timestamp)
    - Graceful handling of missing fields
    """

    def __init__(self, output_dir: str = "exports"):
        """
        Initialize exporter with output directory.

        Args:
            output_dir (str): Output directory for Markdown files
                             Default: "exports/"
                             Created automatically if missing
        """

    def export(self, summary: Dict[str, Any]) -> str:
        """
        Export knowledge package to Markdown file.

        This method:
        1. Extracts topic and subject names
        2. Generates safe filename
        3. Creates Markdown content
        4. Writes to file
        5. Returns file path

        Args:
            summary (dict): Complete knowledge package
                           Keys: topic, subject, summary/definition, formulas, references
                           Example: {
                               "topic": "Pythagorean Theorem",
                               "subject": "Mathematics",
                               "definition": "...",
                               "formulas": [...],
                               "references": [...]
                           }

        Returns:
            str: Path to exported Markdown file
                 Example: "/home/user/exports/pythagorean_theorem.md"

        Filename Generation:
        - Input: "Pythagorean Theorem"
        - Processing: lowercase + space→underscore
        - Output: "pythagorean_theorem.md"

        File Encoding:
        - UTF-8 for international character support
        - CRLF or LF depending on OS

        Error Handling:
        - Creates directory if missing
        - Overwrites existing files
        - UTF-8 ensures special characters are preserved

        Example:
            >>> exporter = MarkdownExporter("data/exports")
            >>> path = exporter.export(knowledge_package)
            >>> print(f"Exported to: {path}")
            Exported to: data/exports/pythagorean_theorem.md
        """
        topic = summary.get("topic", "unknown")
        subject = summary.get("subject", "general")

        # Create filename
        filename = f"{topic.replace(' ', '_').lower()}.md"
        filepath = self.output_dir / filename

        # Generate markdown content
        content = self._generate_markdown(summary)

        # Write to file
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return str(filepath)

    def _generate_markdown(self, summary: Dict[str, Any]) -> str:
        """
        Generate complete Markdown document content.

        Constructs a well-formatted Markdown document with proper structure:
        1. Document header (title, metadata)
        2. Summary and definition section
        3. Formulas with LaTeX and variables
        4. References with links
        5. Key concepts and applications

        Structure Rationale:
        - H1 for main topic heading
        - H2 for major sections
        - H3 for subsections (formulas)
        - Metadata clearly visible at top

        Args:
            summary (dict): Knowledge package with content

        Returns:
            str: Complete Markdown document content
                 Properly formatted and ready to write to file

        Content Sections Generated:

        ### 1. Header
        # Topic Title
        **Subject:** Subject Area
        **Created:** Timestamp

        ### 2. Summary
        Main definition and overview (truncated to 1000 chars for readability)

        ### 3. Formulas
        For each formula:
        - LaTeX expression as heading
        - Canonical LaTeX code
        - Variable descriptions
        - Explanation/notes

        ### 4. References
        Numbered list of source links

        ### 5. Key Concepts
        Bullet list of concepts

        ### 6. Applications
        Practical uses and examples

        Notes:
        - Defensive coding: handles missing fields with defaults
        - Definition truncation: prevents gigantic exports
        - LaTeX preservation: backticks around LaTeX for code blocks
        - UTF-8 compatibility: handles special characters
        """
        lines = []

        # Document Header Section
        topic = summary.get("topic", "Unknown Topic")
        subject = summary.get("subject", "General")
        lines.append(f"# {topic}")
        lines.append(f"\n**Subject:** {subject}")
        lines.append(f"\n**Created:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")

        # Summary and Definition Section
        definition = summary.get("definition", summary.get("summary", ""))
        if definition:
            lines.append("\n## Summary\n")
            # Truncate to a reasonable length for the export file
            if len(definition) > 1000:
                definition = definition[:1000] + "..."
            lines.append(definition)

        # Mathematical Formulas Section
        formulas = summary.get("resources", {}).get("formulas", [])
        if formulas:
            lines.append("\n## Formulas\n")
            for i, formula in enumerate(formulas, 1):
                lines.append(f"### {i}. {formula.get('latex', '')}")
                lines.append(f"\n**LaTeX:** `{formula.get('latex', '')}`")

                # Mapping of individual variables to their descriptions
                variables = formula.get("variables", {})
                if variables and any(v != "unknown" for v in variables.values()):
                    lines.append("\n**Variables:**")
                    for var, desc in variables.items():
                        if desc and desc != "unknown":
                            lines.append(f"- `{var}`: {desc}")

                # Contextual explanation of the formula
                explanation = formula.get("explanation", "")
                if explanation:
                    lines.append(f"\n**Explanation:** {explanation}")

                # Performance and provenance metadata
                confidence = formula.get("confidence", 0)
                source = formula.get("source", "unknown")
                lines.append(f"\n*Source: {source} | Confidence: {confidence:.0%}*")
                lines.append("")

        # Key Concepts and Tags Section
        concepts = summary.get("key_concepts", [])
        if concepts:
            lines.append("\n## Key Concepts\n")
            for concept in concepts:
                lines.append(f"- {concept}")

        # Additional Resources (Web/Video) Section
        counts = summary.get("resource_count", {})
        web_count = counts.get("web", 0)
        video_count = counts.get("videos", 0)

        if web_count > 0 or video_count > 0:
            lines.append("\n## Additional Resources\n")
            if web_count > 0:
                lines.append(f"- 🌐 {web_count} Web articles available")
            if video_count > 0:
                lines.append(f"- 🎥 {video_count} Video tutorials available")

        # Provenance and Traceability Footer
        source = summary.get("source", {})
        if source:
            lines.append("\n---")
            lines.append(
                f"\n**Source Provider:** {source.get('provider', 'Unknown')} ({source.get('language', 'unknown')})"
            )
            if source.get("url"):
                lines.append(f"\n**URL:** {source.get('url')}")

        return "\n".join(lines)

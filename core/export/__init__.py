"""
Export Package
==============
Export learning packages to multiple formats.

Purpose:
Provides data serialization and export capabilities for educational materials.
Converts internal data structures into user-friendly formats (Markdown, JSON, PDF).

Modules:
- markdown_exporter: Export to readable Markdown format
  * Creates formatted documents with formulas
  * Supports custom styling and LaTeX rendering
  * Generates table of contents and navigation

Features:
1. Markdown Export
   - Clean, readable format
   - Proper formula rendering (LaTeX display math)
   - Hierarchical section structure
   - Resource links and references
   - Customizable templates

2. JSON Export (Future)
   - Structured data preservation
   - Schema validation
   - Programmatic access
   - Easy re-import

3. PDF Generation (Future)
   - Beautiful printed documents
   - Formula rendering with math fonts
   - Image inclusion
   - Bookmarks and navigation

Export Workflow:
Package Dict → Exporter → Formatted Output → File Write

Example Usage:
    >>> from core.export.markdown_exporter import MarkdownExporter
    >>> exporter = MarkdownExporter()
    >>> package = { ... topic data ... }
    >>> markdown_text = exporter.export(package)
    >>> with open("output.md", "w") as f:
    ...     f.write(markdown_text)

Integration Points:
- Used by: TopicPackageBuilder (final step)
- Uses: Package data structure
- Called from: Server endpoints (download)

Output Customization:
- Template selection
- Styling options
- Formula format (display vs inline)
- Section depth
- Resource inclusion

Performance:
- Markdown generation: <100ms
- File writing: <500ms
- Total for typical package: <1 second

Limitations:
- PDF generation requires external libraries
- Advanced LaTeX features may not render
- Some Unicode symbols may not transfer
"""

from core.export.markdown_exporter import MarkdownExporter

__all__ = ["MarkdownExporter"]

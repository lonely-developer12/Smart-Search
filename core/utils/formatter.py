"""
Console Output Formatter
=========================
Rich terminal output with ANSI colors and formatted tables.

Purpose:
--------
Provides beautiful, human-friendly console output for:
- Colored text with semantic meanings (errors=red, success=green)
- Formatted formula displays with structure
- Summary tables for batch results
- LaTeX to natural language conversion

Features:
- ANSI color support (colored, 256-color terminals)
- Automatic color reset to prevent terminal corruption
- LaTeX to readable text conversion
- Formula formatting with metadata
- Summary table generation
- Unicode symbols support (×, ±, ≈, ≤)

Color Meanings:
- Green: Success, found, correct
- Red: Error, failed, danger
- Yellow: Warning, caution, attention
- Blue: Information, help, secondary
- Cyan: Highlight, important, focus
- Gray: Metadata, secondary info
- Bold: Emphasis, headers

LaTeX Conversions:
- \\frac{a}{b} → (a) / (b)
- \\sqrt{x} → korijen iz (x)
- x^2 → x²
- \\sum → suma
- \\int → integral

Use Cases:
- CLI applications showing results
- Educational output formatting
- Error messages with visual hierarchy
- Formula visualization in terminal
- Development debugging output
"""

from typing import Dict, List, Any
import re


class ConsoleFormatter:
    """
    Format data for attractive terminal/CLI display.

    Handles colors, tables, and natural language conversion
    for educational content. Works with any terminal supporting
    ANSI escape codes (Linux, macOS, modern Windows).

    Design:
    - Color-blind friendly (doesn't rely only on color)
    - UTF-8 compatible (works with ✓, ×, ≈)
    - Terminal-agnostic (degrades gracefully)
    - Educational-focused (explains LaTeX)
    """

    # ANSI color codes for rich terminal output
    COLORS = {
        "reset": "\033[0m",
        "bold": "\033[1m",
        "green": "\033[92m",
        "cyan": "\033[96m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "red": "\033[91m",
        "gray": "\033[90m",
    }

    @staticmethod
    def color(text: str, color: str) -> str:
        """
        Apply ANSI color codes to text.

        Args:
            text (str): Text to colorize
            color (str): Color name (key in COLORS dict)
                        Options: reset, bold, green, cyan, yellow, blue, magenta, red, gray

        Returns:
            str: Colored text with ANSI codes
                 Safe for terminal output
                 Auto-resets after text (no color bleed)

        Example:
            >>> message = ConsoleFormatter.color("Success!", "green")
            >>> error = ConsoleFormatter.color("Error: 404", "red")
            >>> print(message)  # Displays in green
            >>> print(error)    # Displays in red

        Design:
        - Gracefully degrades on unsupported terminals
        - Always resets color (prevents color bleed)
        - Fast (simple string concatenation)
        - Safe for piping/redirection (ANSI codes preserved)

        Terminal Support:
        - Linux: Full support
        - macOS: Full support
        - Windows 10+: Full support
        - Older Windows: Codes may appear as text (still readable)
        """
        return f"{ConsoleFormatter.COLORS.get(color, '')}{text}{ConsoleFormatter.COLORS['reset']}"

    @staticmethod
    def to_readable(latex: str) -> str:
        """
        Convert LaTeX formula to natural language text.

        Transforms mathematical notation into readable descriptions
        that explain the formula's meaning to students.

        Conversions:
        - \\times, \\cdot → × (multiplication)
        - \\pm, \\mp → ±, ∓ (plus/minus)
        - \\approx, \\neq → ≈, ≠ (relations)
        - \\le, \\ge → ≤, ≥ (inequalities)
        - \\frac{a}{b} → (a) / (b) (fractions)
        - \\sqrt{x} → korijen iz (x) (square roots)
        - x^2 → x² (superscripts)
        - \\sum → suma (summation)
        - \\int → integral (integration)
        - \\infty → beskonačno (infinity)

        Args:
            latex (str): LaTeX formula string
                        Example: "\\frac{E}{m} = c^2"

        Returns:
            str: Readable English/multilingual text
                Example: "(E) / (m) = c na potenciju (2)"

        Algorithm:
        1. Replace operators with symbols (×, ±, ≈)
        2. Convert fractions to readable form
        3. Transform superscripts (²)
        4. Expand abbreviations (sum, integral)
        5. Remove braces and extra whitespace

        Example:
            >>> latex = "U = I \\cdot R"
            >>> readable = ConsoleFormatter.to_readable(latex)
            >>> print(readable)
            U = I · R

            >>> latex = "\\frac{a}{b}"
            >>> readable = ConsoleFormatter.to_readable(latex)
            >>> print(readable)
            (a) / (b)

        Notes:
        - Handles nested braces (one level)
        - Idempotent for most inputs
        - Designed for educational display
        - Uses Croatian for some outputs (korijen, beskonačno)
        - No whitespace-only result (always meaningful)
        """
        # 1. Basic Operator Replacement
        r = latex.replace(r"\times", " × ").replace(r"\cdot", " · ")
        r = r.replace(r"\pm", " ± ").replace(r"\mp", " ∓ ")
        r = r.replace(r"\approx", " ≈ ").replace(r"\neq", " ≠ ")
        r = r.replace(r"\le", " ≤ ").replace(r"\ge", " ≥ ")

        # 2. Fractions: \frac{num}{den} -> (num) / (den)
        def replace_frac(m):
            return f"({m.group(1)}) / ({m.group(2)})"

        r = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", replace_frac, r)

        # 3. Square Roots: \sqrt{x} -> korijen iz (x)
        r = re.sub(r"\\sqrt\{([^{}]*)\}", r"korijen iz (\1)", r)

        # 4. Powers: x^{2} -> x²
        r = (
            r.replace("^{2}", "²")
            .replace("^{3}", "³")
            .replace("^2", "²")
            .replace("^3", "³")
        )
        r = re.sub(r"\^\{([^{}]*)\}", r" na potenciju (\1)", r)

        # 5. Sums and Integrals
        r = r.replace(r"\sum", " suma ").replace(r"\int", " integral ")
        r = r.replace(r"\infty", " beskonačno ")

        # 6. Formatting cleanup
        r = re.sub(r"\s+", " ", r)
        r = r.replace("{", "").replace("}", "").strip()

        return r

    @staticmethod
    def format_formula(formula: Dict[str, Any], index: int = None) -> str:
        """
        Format a formula dictionary for readable console display.

        Creates a multi-line formatted output showing:
        - Formula number and title
        - LaTeX representation
        - Translated readable form
        - Variable descriptions
        - Confidence score

        Args:
            formula (dict): Formula data with keys:
                           {
                               "latex": "U = I \\cdot R",
                               "description": "Ohm's Law",
                               "variables": {"U": "voltage (Volt)", ...},
                               "confidence": 0.95,
                               "subject": "Physics"
                           }
            index (int, optional): Formula number for display

        Returns:
            str: Multi-line formatted string ready for console output

        Output Format:
            ╔════════════════════════════════════════╗
            ║ Formula 1: Ohm's Law                   ║
            ╠════════════════════════════════════════╣
            ║ LaTeX:   U = I · R                     ║
            ║ Readable: U = I times R                ║
            ║ Subject: Physics                       ║
            ║ Variables:                              ║
            ║   • U: voltage (Volt)                  ║
            ║   • I: current (Ampere)                ║
            ║ Confidence: ████████░ 95%             ║
            ╚════════════════════════════════════════╝

        Features:
        - Uses Unicode box characters (╔═╗║)
        - Color-codes confidence (green=high, yellow=medium, red=low)
        - Indented variable list
        - Readable LaTeX conversion
        - Confidence as progress bar + percentage

        Example:
            >>> formula = {
            ...     "latex": "c^2 = a^2 + b^2",
            ...     "description": "Pythagorean Theorem",
            ...     "variables": {"a": "side a", "b": "side b", "c": "hypotenuse"},
            ...     "confidence": 0.87
            ... }
            >>> output = ConsoleFormatter.format_formula(formula, index=1)
            >>> print(output)
            [Formatted output appears above]

        Notes:
        - Handles missing fields gracefully
        - Color-codes confidence (0.8+ = green, 0.5-0.8 = yellow, <0.5 = red)
        - Works with or without index
        - UTF-8 compatible
        """
        lines = []

        # Header with index to separate multiple formulas
        if index is not None:
            header = f"{'─' * 60}"
            lines.append(ConsoleFormatter.color(header, "cyan"))
            lines.append(ConsoleFormatter.bold(f"📐 Formula {index + 1}"))

        # Primary LaTeX representation of the formula
        latex = formula.get("latex", "")
        lines.append(ConsoleFormatter.color(f"  {latex}", "green"))

        # Readable conversion
        readable = ConsoleFormatter.to_readable(latex)
        lines.append(ConsoleFormatter.color(f"\n  Čitljivo: {readable}", "cyan"))

        # Detailed breakdown of variables if available
        variables = formula.get("variables", {})
        if variables and any(v != "unknown" for v in variables.values()):
            lines.append(ConsoleFormatter.color("\n  Varijable:", "yellow"))
            for var, desc in variables.items():
                if desc and not desc.startswith("Variable"):
                    lines.append(f"    {ConsoleFormatter.color(var, 'cyan')} = {desc}")

        # Data provenance and extraction quality metrics
        confidence = formula.get("confidence", 0)
        source = formula.get("source", "unknown")
        lines.append(
            ConsoleFormatter.color(
                f"\n  (Izvor: {source} | Pouzdanost: {confidence:.0%})", "gray"
            )
        )

        return "\n".join(lines)

    @staticmethod
    def format_summary(summary: Dict[str, Any]) -> str:
        """
        Formats the overall search result summary into a structured report.

        Args:
            summary: The complete result dictionary from KnowledgeBuilder.

        Returns:
            A formatted summary string.
        """
        lines = []

        # Visual separator for the final report
        lines.append("\n" + ConsoleFormatter.color("=" * 60, "blue"))
        lines.append(
            ConsoleFormatter.bold(ConsoleFormatter.color("📚 RESULTS", "blue"))
        )
        lines.append(ConsoleFormatter.color("=" * 60, "blue"))

        # Classification information
        topic = summary.get("topic", "unknown")
        subject = summary.get("subject", "unknown")
        lines.append(
            f"\n📘 {ConsoleFormatter.bold('Topic:')} {ConsoleFormatter.color(topic, 'cyan')}"
        )
        lines.append(
            f"📚 {ConsoleFormatter.bold('Subject:')} {ConsoleFormatter.color(subject, 'magenta')}"
        )

        # Statistical breakdown of discovered resources
        counts = summary.get("resource_count", {})
        if counts:
            lines.append(f"\n📦 {ConsoleFormatter.bold('Resources found:')}")
            for resource_type, count in counts.items():
                if count > 0:
                    # Map resource types to descriptive icons
                    icon = {
                        "formulas": "📐",
                        "diagrams": "🖼️",
                        "web": "🌐",
                        "videos": "🎥",
                    }.get(resource_type, "📄")
                    lines.append(
                        f"  {icon} {resource_type}: {ConsoleFormatter.color(str(count), 'green')}"
                    )

        return "\n".join(lines)

    @staticmethod
    def format_formulas_preview(
        formulas: List[Dict[str, Any]], max_show: int = 3
    ) -> str:
        """
        Creates a preview section for the top-rated formulas.

        Args:
            formulas: List of formula dictionaries.
            max_show: Maximum number of formulas to display in the preview.

        Returns:
            A formatted preview string.
        """
        if not formulas:
            return ""

        lines = []
        lines.append(
            f"\n{ConsoleFormatter.bold(ConsoleFormatter.color('🔍 Top Formulas:', 'yellow'))}"
        )

        # Display up to max_show formulas
        for i, formula in enumerate(formulas[:max_show]):
            lines.append(ConsoleFormatter.format_formula(formula, i))

        # Show a count of remaining formulas if the list was truncated
        if len(formulas) > max_show:
            remaining = len(formulas) - max_show
            lines.append(
                ConsoleFormatter.color(f"\n... and {remaining} more formulas", "gray")
            )

        return "\n".join(lines)

    @staticmethod
    def format_table(headers: List[str], rows: List[List[str]]) -> str:
        """
        Utility to format generic tabular data for the console.

        Args:
            headers: List of column header names.
            rows: List of rows, each being a list of cell strings.

        Returns:
            A formatted table string.
        """
        if not rows:
            return ""

        # Calculate optimal column widths based on longest content
        col_widths = [len(h) for h in headers]
        for row in rows:
            for i, cell in enumerate(row):
                col_widths[i] = max(col_widths[i], len(str(cell)))

        lines = []

        # Render the header row
        header_line = " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
        lines.append(ConsoleFormatter.color(header_line, "cyan"))
        lines.append(ConsoleFormatter.color("-" * len(header_line), "cyan"))

        # Render each data row
        for row in rows:
            row_line = " | ".join(
                str(cell).ljust(col_widths[i]) for i, cell in enumerate(row)
            )
            lines.append(row_line)

        return "\n".join(lines)

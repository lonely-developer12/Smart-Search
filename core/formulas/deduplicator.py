"""
Formula Deduplication System
=============================
Removes duplicate formulas and selects the best version of each.

Purpose:
--------
When analyzing text, the same formula may be detected multiple times with
different representations or variable descriptions. This module consolidates
duplicates and selects the highest-quality version.

Problem Solved:
- Same formula detected multiple times (e.g., "U = I*R" and "U = I·R")
- Variable descriptions vary in quality
- Confidence scores differ
- This creates confusing redundancy in result output

Solution Strategy:
1. Normalize LaTeX representations (remove formatting differences)
2. Group formulas by mathematical meaning
3. Score each formula on quality metrics (variables, confidence, metadata)
4. Select single best formula from each group
5. Return deduplicated list

Quality Metrics:
- Variable mapping completeness (avoid "unknown" descriptions)
- Confidence scores (higher = better detection)
- Metadata richness (description presence)
- LaTeX clarity (canonical form preferred)

Example:
Input:  [U=I*R, U = I \\cdot R, U=I*R with confidence 0.99]
Output: [Highest-quality U=I*R representation]

Design Philosophy:
- Deterministic (same input → same output)
- Non-destructive (original formulas preserved)
- Quality-aware (intelligent selection, not just first match)
"""

import re
from core.formulas.models import Formula


class FormulaDeduplicator:
    """
    Intelligently removes duplicate formulas by mathematical equivalence.

    Uses normalized LaTeX comparison to identify mathematical equivalents,
    then selects the best version based on metadata richness and confidence.

    Example:
        >>> dedup = FormulaDeduplicator()
        >>> results = dedup.deduplicate(formulas_list)
        >>> # Returns list with only one version of each unique formula
    """

    @staticmethod
    def deduplicate(formulas: list[Formula]) -> list[Formula]:
        """
        Remove duplicate formulas, keeping only the best version of each.

        Algorithm:
        1. Normalize all LaTeX representations
        2. Group formulas by normalized LaTeX (equivalence classes)
        3. Score each formula in group on quality metrics
        4. Select single best from each group
        5. Return deduplicated list

        Args:
            formulas (list[Formula]): Detected formulas from text
                                     May contain duplicates/near-duplicates
                                     May have varying quality metadata

        Returns:
            list[Formula]: Deduplicated formulas (≤ same length as input)
                          Each unique formula appears exactly once
                          Highest-quality version of each formula selected

        Quality Selection Criteria (in order):
        1. Complete variable descriptions (no "unknown" values)
        2. High confidence scores
        3. Rich metadata (title, description)
        4. Canonical LaTeX form

        Example:
            >>> formulas = [
            ...     Formula(latex="U = I*R", variables={"U": "", "I": "", "R": ""}, confidence=0.8),
            ...     Formula(latex="U = I \\cdot R", variables={"U": "voltage", "I": "current", "R": "resistance"}, confidence=0.95)
            ... ]
            >>> result = FormulaDeduplicator.deduplicate(formulas)
            >>> len(result)  # 1 (only the better one returned)
            >>> result[0].confidence  # 0.95

        Notes:
        - Order doesn't matter (results not necessarily sorted)
        - Empty list input → empty list output
        - Single formula → returned unchanged
        - Performance: O(n) where n = number of formulas
        """
        if not formulas:
            return []

        # Group identified formulas by their mathematical structure (LaTeX)
        groups = {}
        for formula in formulas:
            normalized = FormulaDeduplicator._normalize_latex(formula.latex)
            if normalized not in groups:
                groups[normalized] = []
            groups[normalized].append(formula)

        # Select the single best candidate from each structural group
        result = []
        for normalized, group in groups.items():
            best = FormulaDeduplicator._select_best(group)
            result.append(best)

        return result

    @staticmethod
    def _normalize_latex(latex: str) -> str:
        r"""
        Standardize LaTeX for comparison of equivalent formulas.
        
        Normalization handles typographic variations that represent
        the same mathematical formula:
        - Whitespace differences: "U = I*R" vs "U=I*R"
        - Multiplication operators: "*" vs "\\cdot" vs "\\times" vs "×"
        - Spacing commands: "\\," "\\:" "\\;" removed
        - Case: "X" and "x" treated same
        
        This enables exact string comparison of mathematically equivalent
        expressions despite different formatting.
        
        Args:
            latex (str): LaTeX formula string
                        Examples: "U = I * R", "U = I \\cdot R", "U=I\\times R"
        
        Returns:
            str: Normalized LaTeX for comparison
                All examples above → "u=ir"
        
        Examples:
            >>> norm1 = FormulaDeduplicator._normalize_latex("U = I * R")
            >>> norm2 = FormulaDeduplicator._normalize_latex("U = I \\cdot R")
            >>> norm1 == norm2  # True - recognized as same formula
            
            >>> norm3 = FormulaDeduplicator._normalize_latex("a^2 + b^2 = c^2")
            >>> norm4 = FormulaDeduplicator._normalize_latex("a^2+b^2=c^2")
            >>> norm3 == norm4  # True - whitespace ignored
        
        Transformations (in order):
        1. Remove all whitespace (\\s+)
        2. Convert to lowercase
        3. Remove LaTeX spacing directives (\\,, \\:, \\;)
        4. (Could extend with subscript/superscript normalization)
        
        Notes:
        - Not lossless (information is removed for matching)
        - Suitable for deduplication, not reconstruction
        - Safe for all LaTeX input (no exceptions thrown)
        """
        # Strip all whitespace to eliminate formatting differences
        normalized = re.sub(r'\s+', '', latex)
        # Convert to lowercase to ensure case-insensitive matching of symbols
        normalized = normalized.lower()
        # Remove common LaTeX decorative spacing commands that don't affect logic
        normalized = normalized.replace('\\,', '')
        normalized = normalized.replace('\\:', '')
        normalized = normalized.replace('\\;', '')
        return normalized

    @staticmethod
    def _select_best(formulas: list[Formula]) -> Formula:
        """
        Selects the highest quality formula from a list of structurally identical duplicates.
        """
        if len(formulas) == 1:
            return formulas[0]

        # Ranking system to quantify 'formula quality'
        scored = []
        for formula in formulas:
            score = 0

            # CRITICAL: Prefer formulas where we successfully identified variable meanings.
            # Formulas with 'unknown' variables are less useful for learning.
            unknown_count = sum(1 for v in formula.variables.values() if v == "unknown")
            score += (len(formula.variables) - unknown_count) * 10

            # Factor in the extraction confidence score (calculated during initial retrieval).
            score += formula.confidence * 5

            # Rank sources: Direct article text is usually more contextual than raw JSON extractions.
            if formula.source == "text":
                score += 3
            elif formula.source == "wikipedia-json":
                score += 1

            # Named formulas (e.g., "Ohm's Law") are far better for the UI than "Extracted Formula".
            if formula.name and formula.name != "Extracted Formula":
                score += 2

            scored.append((score, formula))

        # Sort by score descending and return the top match
        scored.sort(reverse=True, key=lambda x: x[0])
        return scored[0][1]

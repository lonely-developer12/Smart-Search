"""
Formula Pattern Detector
========================
Identifies known mathematical and physics formulas using regex pattern matching.

This detector provides HIGH CONFIDENCE results by matching against a curated
database of ~100 well-known formulas from academic literature.

Example:
    >>> detector = FormulaDetector()
    >>> text = "The Pythagorean theorem states: a^2 + b^2 = c^2"
    >>> found = detector.detect(text)
    >>> found[0]['latex']
    'a^2 + b^2 = c^2'
"""

import re
from core.formulas.patterns import FORMULA_PATTERNS


class FormulaDetector:
    """
    Pattern-based formula detection for known mathematical identities.

    Confidence: 95-99% for exact matches against predefined patterns
    Speed: Milliseconds even for long documents (regex-based)
    Coverage: 100+ formulas across Math, Physics, CS
    """

    def detect(self, text: str) -> list[dict]:
        """
        Scans text for matches against predefined formula patterns.

        Args:
            text (str): Raw text to search (article content, summary, etc.)

        Returns:
            list[dict]: List of matched formulas with metadata:
                [
                    {
                        "id": "pythagorean",
                        "subject": "Mathematics",
                        "latex": "a^2 + b^2 = c^2",
                        "variables": {"a": "side", "b": "side", "c": "hypotenuse"}
                    },
                    ...
                ]

        Note:
            Matching is case-insensitive and whitespace-flexible to handle
            variations in how formulas are written in plain text.
        """
        found = []

        # Short-circuit: empty input
        if not text:
            return found

        # Iterate through the curated pattern database
        for pattern in FORMULA_PATTERNS:
            # Each pattern has a 'regex' field tuned for the specific formula
            # The regex is designed to match common textual variations
            # Example: r"a\s*\^\s*2\s*\+\s*b\s*\^\s*2" matches "a^2+b^2" or "a ^ 2 + b ^ 2"
            if re.search(pattern["regex"], text, re.IGNORECASE):
                # Found a match! Return the metadata
                found.append(
                    {
                        "id": pattern["id"],  # Unique identifier
                        "subject": pattern["subject"],  # Math, Physics, CS?
                        "latex": pattern["latex"],  # Proper LaTeX format
                        "variables": pattern["variables"],  # Symbol definitions
                    }
                )

        return found

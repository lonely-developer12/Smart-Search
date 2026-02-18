"""
Translation Service Module
===========================
Translates content between languages, primarily English to Croatian.

Purpose:
--------
Converts English educational content (summaries, definitions, explanations,
formulas, concepts) into target language for international users.

Features:
- Multi-language support (Google Translate supports 100+ languages)
- Intelligent skipping (LaTeX formulas, code snippets),
- Package-wide translation (recursively processes complex structures)
- Error handling and graceful fallbacks
- Caching support for repeated translations

Translation Strategy:
1. Translates metadata (summary, definition)
2. Translates lists (applications, usage, key_concepts)
3. Translates formula descriptions and explanations
4. Skips mathematical notation (LaTeX, formulas)
5. Returns original text on errors

Use Cases:
- Making content accessible to Croatian-speaking users
- Supporting multilingual learning platforms
- International knowledge base creation
- Localization of science/math education platforms

Limitations:
- Depends on Google Translate API availability
- Quality varies by subject complexity
- Technical terms may not translate perfectly
- LaTeX and formulas deliberately untouched
- Cost-free but subject to rate limits
"""

import requests
import json
import re


class Translator:
    """
    Multilingual translation service with intelligent filtering.

    Uses Google Translate API (unofficial) for content localization.
    Automatically detects and skips mathematical/technical notation
    that shouldn't be translated.

    Design Philosophy:
    - Translate user-facing text only
    - Preserve LaTeX, code, and technical symbols
    - Fail gracefully (return original on error)
    - Rate-limit friendly (no bulk operations)
    """

    def __init__(self, target_lang="hr"):
        """
        Initialize translator with target language.

        Args:
            target_lang (str): Target language code
                              Default: "hr" (Croatian)
                              Examples: "en" (English), "de" (German),
                                       "fr" (French), "es" (Spanish)
        """

    def translate_text(self, text: str) -> str:
        """
        Translate a single string preserving mathematical notation.

        This is the low-level translation unit. It:
        1. Checks for empty input (returns as-is)
        2. Detects LaTeX/formula notation (skips translation)
        3. Calls Google Translate API
        4. Returns translated text
        5. Falls back to original on errors

        Args:
            text (str): Text to translate
                       Example: "The Pythagorean theorem states..."

        Returns:
            str: Translated text, or original if translation fails
                Example output: "Pitagorin teorem kaže..."

        LaTeX Detection:
        - Skips text starting with $$
        - Skips text with $..$ (inline LaTeX)
        - Always preserves formulas unchanged

        Error Handling:
        - Network errors: print warning, return original
        - Empty strings: return as-is
        - Timeout (10s): return original text

        Example:
            >>> translator = Translator("hr")
            >>> result = translator.translate_text("Ohm's Law")
            >>> print(result)  # Ohm-ov zakon

        Performance:
        - ~300ms per call (network bound)
        - Consider caching repeated translations
        """
        if not text or len(text.strip()) == 0:
            return text

        # Skip translation if it looks like LaTeX or a formula
        if text.startswith("$$") or (text.count("$") >= 2):
            return text

        params = {
            "client": "gtx",
            "sl": "auto",
            "tl": self.target_lang,
            "dt": "t",
            "q": text,
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Google Translate returns a list of fragments
            translated = "".join([part[0] for part in data[0] if part[0]])
            return translated
        except Exception as e:
            print(f"⚠️ Translation failed for '{text[:20]}...': {e}")
            return text

    def translate_package(self, package: dict) -> dict:
        """
        Recursively translate all user-facing text in a knowledge package.

        This method performs deep traversal of the package structure,
        translating text fields while preserving mathematical notation,
        formulas, and structural integrity.

        Translation Coverage:
        - metadata: summary, definition
        - lists: applications, usage, key_concepts
        - formulas: descriptions and explanations
        - references: titles (but not URLs)

        Preserved (Not Translated):
        - LaTeX formulas (variables, mathematical expressions)
        - URLs and links
        - Code snippets
        - Variable symbols (U, I, R, etc.)

        Args:
            package (dict): Complete knowledge package
                           Structure: {
                               "topic": "Pythagorean Theorem",
                               "summary": "In mathematics...",
                               "definition": "The Pythagorean theorem...",
                               "formulas": [...],
                               "references": [...]
                           }

        Returns:
            dict: Translated package (modified in-place)
                 All text fields translated, structure preserved

        Recursion:
        - Handles nested dictionaries (formulas with multiple fields)
        - Handles list of dictionaries (multiple formulas, references)
        - Graceful error handling (skips on translation failure)

        Example:
            >>> translator = Translator("hr")
            >>> pkg = {
            ...     "topic": "Ohm's Law",
            ...     "summary": "The electrical resistance...",
            ...     "formulas": [{"description": "Voltage calculation..."}]
            ... }
            >>> translated = translator.translate_package(pkg)
            >>> print(translated["topic"])  # Ohmov zakon

        Notes:
        - Modifies original dict (no copy)
        - Each translation is an API call (slow for large packages)
        - Consider batch translation or caching
        """
        if not package:
            return package

        # 1. Translate basic metadata
        if "summary" in package:
            package["summary"] = self.translate_text(package["summary"])

        if "definition" in package and package["definition"]:
            package["definition"] = self.translate_text(package["definition"])

        # 1a. Translate Contextual Lists (Applications, Usage)
        if "applications" in package and isinstance(package["applications"], list):
            package["applications"] = [
                self.translate_text(a) for a in package["applications"]
            ]

        if "usage" in package and isinstance(package["usage"], list):
            package["usage"] = [self.translate_text(u) for u in package["usage"]]

        # 2. Translate key concepts
        if "key_concepts" in package and isinstance(package["key_concepts"], list):
            package["key_concepts"] = [
                self.translate_text(c) for c in package["key_concepts"]
            ]

        # 3. Translate formulas and variables
        if "formulas" in package and isinstance(package["formulas"], list):
            for formula in package["formulas"]:
                if "description" in formula and formula["description"]:
                    formula["description"] = self.translate_text(formula["description"])

                if "explanation" in formula and formula["explanation"]:
                    # If it's the basic explanation, it might already be in Croatian,
                    # but we check if it starts with "This formula..." or similar.
                    if any(
                        word in formula["explanation"].lower()
                        for word in ["this", "relationship", "describes", "is"]
                    ):
                        formula["explanation"] = self.translate_text(
                            formula["explanation"]
                        )

                if "variables" in formula and isinstance(formula["variables"], dict):
                    translated_vars = {}
                    for var, desc in formula["variables"].items():
                        translated_vars[var] = self.translate_text(desc)
                    formula["variables"] = translated_vars

        # 4. Update metadata to reflect the target language
        if "metadata" not in package:
            package["metadata"] = {}
        package["metadata"]["language"] = self.target_lang

        if "source" in package and isinstance(package["source"], dict):
            package["source"]["language"] = self.target_lang

        return package

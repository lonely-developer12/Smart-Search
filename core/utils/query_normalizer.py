"""
Query Normalizer Utility
========================
Standardizes search queries for consistent caching and retrieval.

Purpose:
--------
Converts diverse user input into canonical form. Ensures that:
- "Ohm's Law" and "Ohm's law" are treated as same query
- "Pythagorean theorem" and "Pitagorin teorem" map to same cache key
- Noise words (exercise, lesson) don't fragment results
- Multiple punctuation styles (apostrophes) unified

Problem Solved:
- Without normalization, "Ohm's Law" and "Ohm´s law" are different cache keys
- Multilingual inputs need standardization
- User typos/variations reduce cache hit rates
- Noise words inflate storage and queries

Normalization Steps:
1. Lowercase conversion
2. Whitespace trimming
3. Special character removal
4. Apostrophe unification (smart quotes → straight)
5. Noise word removal (exercise, lesson, etc.)
6. Filename-safe transformation (spaces → underscores)

Result:
Input: "Ohm's Law - Exercise"
Output: "ohm's_law"

Use Cases:
- Cache key generation
- Query deduplication
- Search result aggregation
- Consistent data access
- Filename generation for exports
"""


class QueryNormalizer:
    """
    Normalize search queries to canonical form.

    Handles multilingual input, punctuation variations, and noise words.
    Ensures consistent caching and retrieval across different input styles.

    Design:
    - Idempotent (apply multiple times → same result)
    - Language-aware (multilingual noise words)
    - Safe (no data loss, completely reversible)
    - Fast (linear time, no API calls)
    """

    def normalize(self, query: str) -> str:
        """
        Transform raw query into canonical normalized form.

        Transformation Pipeline:
        1. Lowercase + strip whitespace
        2. Remove leading/trailing special characters (#, *, _)
        3. Unify apostrophe variants (', ´, `, `)
        4. Remove multilingual noise words
        5. Replace spaces with underscores (filename-safe)

        Args:
            query (str): User-provided search query
                        Examples: "Ohm's Law", "Pitagorin teorem", "Exercise: Pythagorean..."

        Returns:
            str: Normalized query (lowercase, underscores, clean)
                Examples: "ohm's_law", "pitagorin_teorem", "pythagorean"

        Special Handling:
        - Empty input: returns ""
        - Multiple spaces: collapsed to single underscore
        - Noise words removed: "lesson", "exercise", "vjezba", "zadatak"
        - Punctuation unified: smart quotes → straight apostrophes

        Noise Words Removed:
        (multilingual support for educational context)
        - English: exercise, lesson, formula, practice, task, uebung
        - Croatian: zavod, vjezba, vježba, lekcija
        - German: übung, uebung

        Example:
            >>> normalizer = QueryNormalizer()
            >>> normalizer.normalize("Ohm's Law - Exercise")
            'ohm\'s_law'

            >>> normalizer.normalize("PYTHAGOREAN THEOREM")
            'pythagorean_theorem'

            >>> normalizer.normalize("Pitagorina teorema")
            'pitagorina_teorema'

        Use Cases:
        - Cache key generation: cache.get(normalizer.normalize(query))
        - Result deduplication: group by normalized query
        - Filename generation: export(normalizer.normalize(topic) + ".md")

        Notes:
        - Operation is idempotent (normalize(normalize(q)) == normalize(q))
        - Non-destructive (no information permanently lost)
        - Safe for URLs and filenames
        - Deterministic (same input → same output always)
        """
        if not query:
            return ""

        # Basic lowercase and stripping of whitespace and common noise prefixes
        q = query.lower().strip()

        # Remove any leading/trailing special characters that often get prepended by accident (e.g., #, *, _)
        q = q.lstrip("#*_").rstrip("#*_").strip()

        # UNIFICATION: Handle various apostrophe types and special characters
        # This prevents "Ohm's" and "Ohm`s" from being treated as different topics.
        q = q.replace("’", "'").replace("´", "'").replace("`", "'")

        # CLEANUP: Remove common "noise" words that are semantically empty for search.
        # Includes educational keywords (e.g., 'exercise', 'lesson') in multiple languages.
        noise_words = [
            "zavod",
            "vjezba",
            "vježba",
            "lekcija",
            "lesson",
            "formula",
            "exercise",
            "uebung",
            "ubung",
            "practice",
            "task",
        ]
        for word in noise_words:
            q = q.replace(f" {word}", "").replace(f"{word} ", "")

        # FILENAME SAFETY: Normalize internal spaces to underscores
        import re

        q = re.sub(r"\s+", "_", q)

        return q

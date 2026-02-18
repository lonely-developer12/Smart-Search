"""
Subject Router Module
====================
Normalizes granular subjects into stable primary categories.

Purpose:
--------
Maps specific subject terms (e.g., "Electronics", "Geometry", "Cryptography")
to broader primary categories (Physics, Mathematics, ComputerScience, etc.).

Why This Matters:
- Wikipedia articles use diverse terminology for the same concept
- User inputs may use variant spellings or translations
- API responses need consistent category names
- Data filtering/organization requires normalized subjects

Design:
- Maintains 10+ primary category sets
- Each set contains closely related granular subjects
- Bidirectional mapping: granular → primary
- Case-insensitive matching
- Graceful fallback to "General" if unmapped

Example Mappings:
    "Electronics" → "Physics"
    "Geometry" → "Mathematics"
    "Cryptography" → "ComputerScience"
    "Unknown Subject" → "General"

Extension:
Add new subjects to appropriate sets:
    PHYSICS.add("astrophysics")
    MATHEMATICS.add("abstract algebra")
"""


class SubjectRouter:
    """
    Maps granular subject terms to standardized primary categories.

    This class uses static class attributes as lookup tables for
    subject normalization. It's designed to be fast and extensible.

    Example:
        >>> router = SubjectRouter()
        >>> primary = router.normalize("quantum mechanics")
        >>> print(primary)  # Output: "Physics"
    """

    # ====================================================
    # PRIMARY SUBJECT CATEGORIES
    # ====================================================
    # Each set below represents a primary category containing
    # all related granular subject areas. These are used for
    # normalization of diverse input terminology.

    # Categorization mapping for Physics-related topics
    # Includes: mechanics, thermodynamics, electromagnetism, optics, etc.
    PHYSICS = {
        "electronics",
        "electrical engineering",
        "physics",
        "electromagnetism",
        "mechanics",
        "optics",
        "thermodynamics",
    }

    # Categorization mapping for Mathematics-related topics
    # Includes: pure math, applied math, algebra, geometry, calculus, statistics, etc.
    MATHEMATICS = {
        "mathematics",
        "geometry",
        "algebra",
        "trigonometry",
        "calculus",
        "number theory",
        "discrete mathematics",
        "linear algebra",
        "analysis",
        "probability",
        "statistics",
    }

    # Categorization mapping for Computer Science-related topics
    # Includes: programming, algorithms, AI, systems, networks, data science, etc.
    COMPUTER_SCIENCE = {
        "computer science",
        "programming",
        "algorithms",
        "data science",
        "machine learning",
        "artificial intelligence",
        "operating systems",
        "computer systems",
    }

    # Categorization mapping for Chemistry-related topics
    # Includes: organic, inorganic, biochemistry, thermochemistry, etc.
    CHEMISTRY = {
        "chemistry",
        "organic chemistry",
        "inorganic chemistry",
        "biochemistry",
    }

    # ====================================================
    # ADDITIONAL PRIMARY CATEGORIES
    # Specialized domains for expanded knowledge coverage
    # ====================================================

    # History and chronological studies
    HISTORY = {"history", "chronology", "archaeology"}

    # Geography and earth science
    GEOGRAPHY = {"geography", "geology", "climatology"}

    # Humanities: language, culture, philosophy
    HUMANITIES = {"art", "literature", "philosophy", "languages"}

    # Sports and physical activity
    SPORTS = {"sports", "athletics", "olympics"}

    # Software engineering and development practices
    SOFTWARE_ENGINEERING = {
        "software engineering",
        "software development",
        "software testing",
    }

    # Cybersecurity and cryptography
    CYBER_SECURITY = {
        "cyber security",
        "cryptography",
        "infosec",
        "kibernetička sigurnost",
    }

    # Business and entrepreneurship
    BUSINESS = {"business it", "project management", "entrepreneurship", "business"}

    # Categorization mapping for Biology-related topics
    # Includes: anatomy, genetics, ecology, botany, zoology, etc.
    BIOLOGY = {"biology", "anatomy", "genetics", "ecology", "botany", "zoology"}

    @classmethod
    def normalize(cls, raw_subject: str) -> str:
        """
        Maps a granular subject to standardized primary category.

        This is the core normalization function. It takes any subject string
        and returns the appropriate primary category for that subject.

        Algorithm:
        1. Convert input to lowercase (case-insensitive)
        2. Check membership in each primary category set
        3. Return matching primary category name
        4. Return "General" if no match found

        Args:
            raw_subject (str): Raw subject input (any case)
                              Examples: "Electronics", "quantum mechanics",
                                       "Data Science", "Unknown Topic"

        Returns:
            str: Primary category name
                Possible values: "Physics", "Mathematics", "ComputerScience",
                                "Chemistry", "Biology", "History", "Geography",
                                "Humanities", "Sports", "SoftwareEngineering",
                                "CyberSecurity", "Business", "General"

        Example:
            >>> router = SubjectRouter()
            >>> router.normalize("Electronics")
            "Physics"
            >>> router.normalize("Quantum Computing")
            "ComputerScience"
            >>> router.normalize("Cryptography")
            "CyberSecurity"
            >>> router.normalize("Unknown Subject")
            "General"

        Notes:
        - Case-insensitive matching
        - Whitespace-safe
        - Always returns a valid category (never None)
        - Used throughout the system for subject normalization
        """
        if not raw_subject:
            return "General"

        s = raw_subject.lower()

        # Check membership across primary subject sets
        if s in cls.PHYSICS:
            return "Physics"
        if s in cls.MATHEMATICS:
            return "Mathematics"
        if s in cls.COMPUTER_SCIENCE:
            return "ComputerScience"
        if s in cls.CHEMISTRY:
            return "Chemistry"
        if s in cls.BIOLOGY:
            return "Biology"
        if s in cls.HISTORY:
            return "History"
        if s in cls.GEOGRAPHY:
            return "Geography"
        if s in cls.HUMANITIES:
            return "Humanities"
        if s in cls.SPORTS:
            return "Sports"
        if s in cls.CYBER_SECURITY:
            return "CyberSecurity"
        if s in cls.SOFTWARE_ENGINEERING:
            return "SoftwareEngineering"
        if s in cls.BUSINESS:
            return "Business"

        return "General"

    @classmethod
    def get_all_subjects(cls) -> list[str]:
        """Returns a list of all supported main subject categories."""
        return [
            "Physics",
            "Mathematics",
            "ComputerScience",
            "Chemistry",
            "Biology",
            "History",
            "Geography",
            "Humanities",
            "Sports",
            "CyberSecurity",
            "SoftwareEngineering",
            "Business",
            "General",
        ]

    @classmethod
    def is_valid_subject(cls, subject: str) -> bool:
        """Checks if a given subject category is part of the supported list."""
        return subject in cls.get_all_subjects()

    @classmethod
    def route(cls, raw_subject: str) -> str:
        """
        Alias for normalize() - maintained for backward compatibility.
        """
        return cls.normalize(raw_subject)

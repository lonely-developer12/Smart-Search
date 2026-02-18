"""
Formula Data Models
===================
Data structures for representing formulas and learning resources.

Purpose:
Provides standardized data classes for formulas and resources
throughout the application. Ensures consistent data representation
and metadata tracking across all modules.

Data Classes:
1. Formula: Mathematical formula with variables and metadata
2. Resource: General learning resource (definition, article, video)

Field Semantics:
- id: Unique identifier (UUID)
- confidence: Quality score (0.0-1.0)
- subject: Primary category (Physics, Mathematics, etc.)
- metadata: Flexible dict for additional info
"""

from dataclasses import dataclass, field
from typing import Optional, Dict
from uuid import uuid4


@dataclass
class Formula:
    """
    Represents a mathematical formula with comprehensive metadata.

    Attributes:
        latex: LaTeX representation (e.g., c^2 = a^2 + b^2)
        description: Human-readable name (e.g., Pythagorean Theorem)
        variables: Variable mappings (symbol → description)
        source: Where formula came from (wikipedia, web, user)
        confidence: Quality metric 0.0-1.0 (0.95 = high certainty)
        id: Unique identifier (auto-generated UUID)

    Example:
        >>> formula = Formula(
        ...     latex="c^2 = a^2 + b^2",
        ...     description="Pythagorean Theorem",
        ...     subject="Mathematics",
        ...     confidence=0.98
        ... )
    """

    latex: str
    description: str
    variables: Dict[str, str] = field(default_factory=dict)
    source: str = "unknown"
    name: Optional[str] = None
    subject: Optional[str] = None
    confidence: float = 0.8
    id: str = field(default_factory=lambda: str(uuid4()))


@dataclass
class Resource:
    # Klassifikation
    subject: str  # Physics | Mathematics | …
    raw_subject: str  # Electronics | Geometry | …
    topic: str  # Ohmov zakon | Pitagorina teorema

    # Typisierung
    type: str  # definition | formula | diagram | web | video
    source: str  # wikipedia | web | youtube

    # Inhalt
    title: str
    content: Optional[str] = None
    url: Optional[str] = None

    # Zusatzinfos (flexibel!)
    metadata: Dict = field(default_factory=dict)

    confidence: float = 0.8

    # ID wird automatisch generiert
    id: str = field(default_factory=lambda: str(uuid4()))

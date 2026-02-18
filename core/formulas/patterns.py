"""
Formula Pattern Database
==========================
Centralized registry of known mathematical and physical formulas with patterns.

Purpose:
--------
This module serves as the "truth database" for formula recognition. It contains
all known formulas that can be detected, along with their patterns, LaTeX
representations, and variable descriptions.

Design:
- Data-driven pattern matching
- Extensible: Add new formulas by updating FORMULA_PATTERNS list
- Multiple patterns per formula handle typography variations
- Pattern priority: More specific patterns should appear later

Structure of Each Formula Entry:
{
    "id": unique_identifier (string)
    "subject": Electronics|Physics|Mathematics
    "regex": regex pattern for detection
    "latex": canonical LaTeX representation
    "variables": {symbol: description}
}

Adding New Formulas:
1. Define regex patterns that match different typography
2. Provide canonical LaTeX representation
3. Document all variables with units
4. Classify by subject for filtering

Example addition:
{
    "id": "wave_equation",
    "subject": "Physics",
    "regex": r"f\s*=\s*v\s*/\s*\\lambda",
    "latex": "f = \\frac{v}{\\lambda}",
    "variables": {
        "f": "frequency (Hz)",
        "v": "velocity (m/s)",
        "λ": "wavelength (m)"
    }
}
"""

# A curated list of common formulas and their linguistic patterns.
# This serves as a 'truth' database to verify and standardize messy extraction results.

FORMULA_PATTERNS = [
    {
        "id": "ohms_law",
        "subject": "Electronics",
        "regex": r"(U|V)\s*=\s*I\s*[·*]\s*R",
        "latex": "U = I \\cdot R",
        "variables": {
            "U": "Voltage (Volts)",
            "I": "Current (Amps)",
            "R": "Resistance (Ohms)",
        },
    },
    {
        "id": "ohms_law_variant",
        "subject": "Electronics",
        "regex": r"I\s*=\s*(U|V)\s*/\s*R",
        "latex": "I = \\frac{U}{R}",
        "variables": {
            "U": "Voltage (Volts)",
            "I": "Current (Amps)",
            "R": "Resistance (Ohms)",
        },
    },
]

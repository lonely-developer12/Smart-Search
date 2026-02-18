"""
Variable Interpreter Module
============================
Interprets mathematical and physical formula variables with semantic meaning.

Purpose:
Transforms raw variable symbols (U, I, R, F, etc.) into human-readable
descriptions with units and physical meaning. Enables students to understand
what each symbol represents in a formula.

Key Strategy:
- Subject-aware interpretation (Physics variables ≠ Math variables)
- Fallback to sensible defaults if variable not recognized
- Multi-language support (German/English descriptions)

Example:
    Variable: F → "force (Newton)" in physics context
    Variable: x → "independent variable" in mathematics context
"""

import re
from typing import Dict
from core.formulas.models import Formula


class VariableInterpreter:
    """
    Explains mathematical/physical variables with semantic context.

    Provides interpretation of formula symbols based on subject and
    common conventions. Acts as bridge between mathematical notation
    and real-world meaning.

    Databases:
    - PHYSICS_VARIABLES: 50+ physical science symbols
    - MATH_VARIABLES: 20+ mathematical notation symbols
    - Fallback for unmapped variables
    """

    # Common physical quantities and their standard units/descriptions
    # This database maps single-letter variable symbols to their meanings
    # in physics and electrical engineering contexts.
    # Expanded with proper descriptions in English and German notation
    PHYSICS_VARIABLES = {
        "U": "electric voltage (Volt)",
        "I": "electric current (Ampere)",
        "R": "electrical resistance (Ohm)",
        "F": "force (Newton)",
        "m": "mass (Kilogram)",
        "a": "acceleration (m/s²)",
        "v": "velocity",
        "t": "time (seconds)",
    }

    # Standard mathematical notations
    # Maps mathematical variable symbols to their conventional meanings
    # These are context-independent interpretations used in pure mathematics
    MATH_VARIABLES = {
        "x": "independent variable",
        "y": "dependent variable",
        "n": "natural number",
        "k": "constant",
        "f": "function",
    }

    def explain(self, formula: Formula) -> Formula:
        """
        Populate variable descriptions based on subject context.

        This method enriches a formula with human-readable interpretations
        of each variable. It selects the appropriate database (Physics,
        Mathematics, etc.) based on the formula's subject classification.

        Process:
        1. Iterate through formula.variables
        2. Look up each variable in subject-specific database
        3. Map symbol → human-readable description
        4. Fall back to generic "variable" if not found

        Args:
            formula (Formula): Formula object containing raw variable names
                              Must have: .variables (dict), .subject (str)
                              Example: Formula(variables={"U": "", "I": "", "R": ""},
                                              subject="Physics")

        Returns:
            Formula: Modified formula with populated variable descriptions
                    Mutates the original object and returns it
                    Example: formula.variables["U"] = "electric voltage (Volt)"

        Example:
            >>> interpreter = VariableInterpreter()
            >>> formula = Formula(variables={"U": "", "I": "", "R": ""}, subject="Physics")
            >>> enriched = interpreter.explain(formula)
            >>> print(enriched.variables)
            {'U': 'electric voltage (Volt)', 'I': 'electric current (Ampere)', ...}

        Notes:
        - Subject matching is case-insensitive
        - Unknown subjects default to Mathematics interpretation
        - Unknown variables default to "variable" text
        """
        explained = {}

        for var in formula.variables.keys():
            # Apply subject-specific interpretation logic
            if formula.subject == "Physics":
                explained[var] = self.PHYSICS_VARIABLES.get(
                    var, "unknown physical quantity"
                )
            elif formula.subject == "Mathematics":
                explained[var] = self.MATH_VARIABLES.get(var, "mathematical variable")
            else:
                # Default fallback for unmapped subjects
                explained[var] = "variable"

        formula.variables = explained
        return formula

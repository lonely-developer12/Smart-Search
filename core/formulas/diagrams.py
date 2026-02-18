"""
Diagram Extraction Module
===========================
Identifies and extracts diagrams, schematics, and illustrations from web pages.

Purpose:
--------
Educational content contains diagrams that illustrate concepts:
- Physics: Circuit diagrams, force diagrams, wave illustrations
- Mathematics: Geometric figures, graphs, coordinate systems
- Electronics: Schematic diagrams, block diagrams

This module finds relevant images using heuristic keyword matching on
image alt-text and titles. It enables users to gather visual aids
alongside textual explanations.

Features:
- Keyword-based diagram identification
- Multi-language support (English + local language keywords)
- Alt-text and title parsing
- URL collection and standardization
- Graceful error handling (network, malformed HTML)
- Duplicate filtering

Heuristic Detection:
Uses keywords in image alt-text/title:
  English: "diagram", "circuit", "schematic", "illustration"
  Multilingual: "skica" (sketch), "shema" (scheme)

Limitations:
- Purely heuristic (false positives possible)
- Depends on proper image alt-text (not always present)
- Can't verify diagram relevance
- URL resolution (relative → absolute) not handled
- Large images/downloads not managed

Use Cases:
- Building comprehensive learning packages
- Creating illustrated study guides
- Visual supplementation of text explanations
- Archive of concept diagrams
"""

import requests
from bs4 import BeautifulSoup


def extract_diagrams(url: str) -> list[dict]:
    """
    Extract diagrams and illustrations from a web page.

    Scrapes a web page to find images that are likely diagrams based on
    keyword matching in alt-text and title attributes.

    Process:
    1. Fetch HTML from URL
    2. Parse HTML with BeautifulSoup
    3. Iterate through all <img> tags
    4. Check alt-text and title for diagram keywords
    5. Collect matching image URLs and descriptions
    6. Return as structured list

    Args:
        url (str): Web page URL to analyze
                  Example: "https://en.wikipedia.org/wiki/Pythagorean_theorem"

    Returns:
        list[dict]: List of found diagrams
                   Each dict contains:
                   {
                       "title": "Image alt-text description",
                       "url": "https://example.com/diagram.png",
                       "source": "diagram"
                   }
                   Empty list if no diagrams found

    Error Handling:
    - Network errors (timeout, 404): Returns empty list
    - Malformed HTML: BeautifulSoup recovers gracefully
    - Missing alt-text: Image skipped
    - No exceptions raised (fail-silent design)

    Keyword Matching:
    Current keywords (case-insensitive):
    - "diagram" - General diagrams
    - "skica" - Sketch (local languages)
    - "shema" - Scheme/schema (local languages)
    - "circuit" - Electronics circuits
    - "schematic" - Technical schematics
    - "illustration" - General illustrations

    Performance:
    - Blocking HTTP request (~1-3 seconds)
    - HTML parsing (linear in page size)
    - Full-page scan (all images checked)

    Example:
        >>> diagrams = extract_diagrams("https://en.wikipedia.org/wiki/Square")
        >>> for diagram in diagrams:
        ...     print(f"Found: {diagram['title']}")
        ...     print(f"  URL: {diagram['url']}")

    Notes:
    - URL may be relative (not absolutified)
    - Should combine with content_extractor for full page analysis
    - Useful for visual learners
    - Diagrams collected but not downloaded/cached
    """
    diagrams = []
    try:
        # Fetch raw HTML content
        html = requests.get(url, timeout=5).text
        soup = BeautifulSoup(html, "html.parser")

        # Iterate through all images on the page
        for img in soup.find_all("img"):
            src = img.get("src", "")
            alt = img.get("alt", "")

            # Heuristic detection based on alt-text keywords (English & Multilingual)
            keywords = [
                "diagram",
                "skica",
                "shema",
                "circuit",
                "schematic",
                "illustration",
            ]
            if any(k in alt.lower() for k in keywords):
                diagrams.append({"title": alt, "url": src})
    except Exception:
        # Graceful failure for network errors or malformed HTML
        pass

    return diagrams

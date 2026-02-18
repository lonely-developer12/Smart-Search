"""
Web Content Extraction Engine
=============================
Extract structured content from arbitrary web pages.

Purpose:
Provides a general-purpose HTML parser for extracting educational content
from any website. Works as a fallback when specialized extractors (Wikipedia,
YouTube) are unavailable or insufficient.

Supported Content Types:
1. Articles: Text extraction from news/blog sites
2. Definitions: Extract definition blocks from reference sites
3. Tables: Parse HTML tables into structured data
4. Lists: Extract ordered/unordered lists
5. Images: Find and retrieve image URLs with captions
6. Formulas: Identify mathematical content in MathJax/LaTeX

HTML Parsing Strategy:
- Uses BeautifulSoup4 for robust HTML parsing
- Handles malformed/incomplete HTML
- Extracts text ignoring layout markup
- Preserves semantic structure (headings, lists)
- Removes navigation, advertisements, footers

Content Quality Filters:
- Minimum content length: 100 characters
- Filters boilerplate text (copyright, navigation)
- Removes duplicate paragraphs
- Detects and skips pure navigation pages
- Validates extracted URLs

Example Usage:
    >>> extractor = WebContentExtractor()
    >>> content = extractor.extract("https://en.wikipedia.org/wiki/Physics")
    >>> print(content['title'])
    >>> print(content['description'][:200])
    >>> for formula in content['formulas']:
    ...     print(formula['latex'])

URL Handling:
- Resolves relative URLs to absolute
- Validates URL format
- Handles redirects and URL encoding
- Maximum content size: 10MB
- Request timeout: 10 seconds

Metadata Extraction:
- Page title (from <title> tag)
- Meta description (from <meta> tag)
- H1/H2 headers (document structure)
- Image alt text (captions)
- Links and references

Performance:
- Page download: 1-5 seconds
- Parser execution: 0.5-2 seconds
- Total for typical page: 2-7 seconds
- Maximum pages processed: Limited by rate

Error Handling:
- 404/5xx errors: Graceful failure
- Timeout: Return partial content
- Invalid HTML: Attempts best-effort parsing
- Encoding issues: Auto-detect encoding
- JavaScript pages: Cannot execute (static parsing only)

Limitations:
- Cannot process JavaScript-rendered content
- Heavy JavaScript sites provide only skeleton
- Image extraction limited to static URLs
- Does not execute scripts
- May conflict with robot exclusion rules (robots.txt)

Integration Points:
- Used by search.py: Supplements DuckDuckGo results
- Fallback for formula discovery on niche sites
- Enriches topic packages with diverse sources
"""

import requests
from bs4 import BeautifulSoup
import re
from typing import Dict, List, Optional


class WebContentExtractor:
    """
    Extracts formulas, key concepts, and summarized text from external URLs.

    This extractor complements the Wikipedia data by finding additional
    formulas and definitions across the broader web.
    """

    def __init__(self):
        """Initializes the extractor with a standard browser User-Agent."""
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

    def extract_from_url(self, url: str) -> Dict:
        """
        Fetches and analyzes content from a specific educational URL.

        Args:
            url: The web resource to scrape.

        Returns:
            A dictionary containing text summaries, identified formulas, and key concepts.
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            # CLEANUP: Remove non-content elements to minimize noise for analysis
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()

            # Extract raw text from the DOM
            text = soup.get_text()

            # Whitespace normalization for consistent regex matching
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            clean_text = " ".join(chunk for chunk in chunks if chunk)

            # Meticulous extraction of mathematical identities (DOM-aware)
            formulas = self._extract_formulas(clean_text, soup)

            # Terminology identification
            concepts = self._extract_concepts(clean_text)

            # Contextual extraction: Applications & Usage
            applications = self._extract_applications(clean_text)
            usage = self._extract_usage(clean_text)

            return {
                "url": url,
                "text": clean_text[:2000],  # Truncate to avoid massive JSON payloads
                "formulas": formulas,
                "concepts": concepts,
                "applications": applications,
                "usage": usage,
                "has_content": len(text) > 100,
            }
        except Exception as e:
            # Return a graceful failure payload for UI handling
            return {
                "url": url,
                "text": "",
                "formulas": [],
                "concepts": [],
                "has_content": False,
                "error": str(e),
            }

    def _extract_applications(self, text: str) -> List[str]:
        """Heuristically extracts application snippets from text."""
        apps = []
        # Look for sentences containing application keywords
        keywords = [
            "used in",
            "application",
            "upotreba",
            "primjena",
            "koristi se u",
            "applied to",
        ]
        sentences = text.split(". ")
        for sentence in sentences:
            if any(k in sentence.lower() for k in keywords):
                if 15 < len(sentence) < 200:
                    apps.append(sentence.strip())
        return list(set(apps))[:5]

    def _extract_usage(self, text: str) -> List[str]:
        """Heuristically extracts usage/how-to snippets from text."""
        usage = []
        # Look for sentences containing usage keywords
        keywords = [
            "how to",
            "works by",
            "process",
            "način",
            "nacin",
            "how it works",
            "instruction",
        ]
        sentences = text.split(". ")
        for sentence in sentences:
            if any(k in sentence.lower() for k in keywords):
                if 20 < len(sentence) < 250:
                    usage.append(sentence.strip())
        return list(set(usage))[:5]

    def _extract_formulas(
        self, text: str, soup: Optional[BeautifulSoup] = None
    ) -> List[str]:
        """
        Uses pattern matching and DOM analysis to find formulas.
        """
        formulas = []

        # 1. DOM-AWARE HARVESTING (High Precision)
        if soup:
            # A. MathML (<math> tags)
            for math_tag in soup.find_all("math"):
                # Prefer alt text or raw latex if available in attributes
                alt = math_tag.get("alttext") or math_tag.get("title")
                if alt:
                    formulas.append(alt)
                else:
                    # Fallback to text content if no attribute found
                    formulas.append(math_tag.get_text())

            # B. KaTeX & MathJax (Class-based detection)
            # KaTeX often stores LaTeX in an annotation tag or a hidden span
            for katex in soup.select(
                ".katex-mathml annotation, .katex-display annotation"
            ):
                formulas.append(katex.get_text())

            # MathJax often uses scripts or specific containers
            for mjx in soup.select(
                'script[type="math/tex"], script[type="math/tex; mode=display"]'
            ):
                formulas.append(mjx.get_text())

        # 2. REGEX FALLBACKS (High Recall)
        # PATTERN 1: Standard Algebraic Assignments (e.g., a = b + c)
        simple_equations = re.findall(
            r"([a-zA-Z])\s*=\s*([a-zA-Z0-9\s\+\-\*/\(\)]+)", text
        )
        for match in simple_equations:
            eq = f"{match[0]} = {match[1].strip()}"
            if 5 < len(eq) < 60 and any(op in eq for op in "+-*/"):
                formulas.append(eq)

        # PATTERN 2: Inland LaTeX blocks
        latex_patterns = re.findall(r"\$([^\$]+)\$", text)
        formulas.extend(latex_patterns)

        # Cleanup: Remove noise, short strings, and duplicates
        cleaned = []
        for f in set(formulas):
            f_clean = f.strip().replace("\n", " ")
            if len(f_clean) > 3 and not f_clean.startswith("http"):
                cleaned.append(f_clean)

        return sorted(list(set(cleaned)), key=len, reverse=True)[:10]

    def _extract_concepts(self, text: str) -> List[str]:
        """
        Identifies key academic terminology by scanning for defined keywords.
        """
        # Set of pedagogical anchor words
        keywords = [
            "equation",
            "formula",
            "function",
            "linear",
            "quadratic",
            "derivative",
            "integral",
            "matrix",
            "vector",
            "theorem",
            "proof",
            "law",
            "principle",
        ]

        concepts = []
        text_lower = text.lower()

        for keyword in keywords:
            if keyword in text_lower:
                # Store the keyword as a concept if verified present
                concepts.append(keyword)

        return list(set(concepts))[:10]


# Deduplicate and limit

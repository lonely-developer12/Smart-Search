"""
Web Search Client Module
========================
DuckDuckGo-based web search without API keys.

Purpose:
--------
Provides web search functionality using DuckDuckGo's free HTML search engine.
No API key required, operates by scraping and parsing HTML responses.

Features:
- No authentication required
- Multiple result diversity
- Direct URL extraction
- Snippet/preview text
- Error handling and timeouts
- User-agent spoofing for reliability

Limitations:
- Depends on DuckDuckGo HTML structure (updates may break parsing)
- Slower than API-based search
- Result quality varies by query
- May not find very recent content

Use Cases:
- Supplementary search for formula/concept references
- Finding tutorial articles and educational materials
- Building comprehensive knowledge packages
- Free alternative when API quotas exhausted
"""

import requests
from urllib.parse import quote
from bs4 import BeautifulSoup


class WebSearchClient:
    """
    Web search client using DuckDuckGo HTML interface.

    Parses HTML search results to extract titles, URLs, and snippets.
    Automatically deduplicates and filters results.

    Design:
    - Stateless (no connection pooling needed)
    - Timeout protection (10 seconds)
    - Graceful error handling
    - Duplicate filtering via set tracking
    """

    def search(self, query: str, max_results: int = 5) -> list[dict]:
        """
        Execute web search via DuckDuckGo and return results.

        This method:
        1. Encodes query for URL safety
        2. Fetches HTML from DuckDuckGo search page
        3. Parses result divs with BeautifulSoup
        4. Extracts title, URL, and snippet from each result
        5. Deduplicates by URL
        6. Returns limited set of top results

        Args:
            query (str): Search query
                        Examples: "Pythagorean theorem", "Ohm's Law applications"
            max_results (int): Maximum number of results to return
                              Default: 5 (reasonable balance of quality/speed)

        Returns:
            list[dict]: Search results with structure:
                {
                    "title": "Result Title",
                    "url": "https://example.com/article",
                    "snippet": "Brief preview of the article content...",
                    "source": "web"
                }

        Error Handling:
        - Network errors: Returns empty list
        - Parse errors: Skips problematic results
        - Invalid URLs: Filters out non-HTTP results

        Example:
            >>> client = WebSearchClient()
            >>> results = client.search("Pythagorean theorem", max_results=3)
            >>> for result in results:
            ...     print(f"{result['title']}")
            ...     print(f"  {result['url']}")
        """
        encoded = quote(query)
        url = f"https://duckduckgo.com/html/?q={encoded}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
        except Exception as e:
            print(f"⚠️ Web search failed: {e}")
            return []

        results = []
        seen = set()

        try:
            soup = BeautifulSoup(response.text, "html.parser")
            # Look for standard result containers in the DuckDuckGo HTML layout
            result_divs = soup.find_all("div", class_="result")

            for div in result_divs[:max_results]:
                try:
                    # Extract the primary hyperlink and check for uniqueness
                    link_tag = div.find("a", class_="result__a")
                    if not link_tag:
                        continue

                    url = link_tag.get("href", "")
                    if url in seen or not url.startswith("http"):
                        continue
                    seen.add(url)

                    # Determine the title and excerpt to provide context for the user
                    title = link_tag.get_text(strip=True) or "Web Resource"
                    snippet_tag = div.find("a", class_="result__snippet")
                    snippet = snippet_tag.get_text(strip=True) if snippet_tag else ""

                    results.append(
                        {
                            "title": title,
                            "url": url,
                            "snippet": snippet,
                            "source": "web",
                        }
                    )
                except Exception:
                    # Gracefully skip malformed results
                    continue
        except Exception as e:
            print(f"⚠️ HTML parsing failed: {e}")
            return []

        return results

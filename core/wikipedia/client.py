import wikipediaapi


class WikipediaClient:
    """
    A robust Wikipedia client designed for educational data retrieval.

    Features:
    - Exact term matching (disabled autosuggest for higher precision).
    - Multi-language fallback: If a topic isn't found in the preferred language,
      it automatically scans other supported languages.
    - Systematic language linking: Can pivot between languages (e.g., from a German
      article to its English equivalent) to gathering richer data.
    """

    def __init__(self, preferred_language: str = "en"):
        """
        Initializes the client with a default language preference.

        Args:
            preferred_language: The primary language code (e.g., 'en', 'de') to search in.
        """
        self.preferred_language = preferred_language
        # Use a descriptive User-Agent as required by Wikimedia API policies
        self.user_agent = "LearningAssistant/1.0 (educational project)"

        # Set of languages to check if the primary language search fails
        self.supported_languages = [
            "en", "de", "bs", "sr", "hr", "fr", "es", "it"
        ]

    # =====================================================
    # MAIN RETRIEVAL LOGIC
    # =====================================================
    def get_page(self, query: str) -> dict | None:
        """
        Retrieves a Wikipedia page's content, trying the preferred language first
        and falling back to others if necessary.

        Args:
            query: The search term or article title.

        Returns:
            A dictionary containing page details (title, summary, text, url) or None.
        """
        # 1. Attempt retrieval in the user's primary preferred language
        page = self._fetch_page(query, self.preferred_language)
        if page:
            return page

        print(f"⚠️  Article '{query}' not found in {self.preferred_language}. Attempting fallback languages...")

        # 2. Iterate through other supported languages to find a match
        for lang in self.supported_languages:
            if lang == self.preferred_language:
                continue

            page = self._fetch_page(query, lang)
            if page:
                print(f"✓ Article found in '{lang}' language version!")
                return page

        return None

    # =====================================================
    # LANGUAGE LINKING (Pivoting between versions)
    # =====================================================
    def get_page_with_language_links(self, query: str, target_language: str = "en") -> dict | None:
        """
        Finds a topic and attempts to switch to the target language version
        using Wikipedia's inter-language links.

        This is useful for gathering technical definitions which are often
        more detailed in English.

        Args:
            query: The search term.
            target_language: The desired language code to pivot to.
        """
        source_page = self.get_page(query)
        if not source_page:
            return None

        # If we already have the target language, return as is
        if source_page["language"] == target_language:
            return source_page

        try:
            # Re-initialize the API for the source language to access its language links
            wiki = wikipediaapi.Wikipedia(
                user_agent=self.user_agent,
                language=source_page["language"]
            )

            page = wiki.page(source_page["title"])

            # Check if an inter-language link exists for our target
            if target_language in page.langlinks:
                target_title = page.langlinks[target_language].title
                print(f"🔄 Pivoting language: {source_page['language']} → {target_language} ({target_title})")
                return self._fetch_page(target_title, target_language)

        except Exception as e:
            print(f"⚠️  Language pivot failed: {e}")

        # Return the original page if the pivot failed or wasn't available
        return source_page

    # =====================================================
    # INTERNAL API FETCHING
    # =====================================================
    def _fetch_page(self, query: str, language: str) -> dict | None:
        """
        Low-level wrapper for the wikipedia-api library.

        Args:
            query: String to search for.
            language: Wikipedia language edition.
        """
        try:
            wiki = wikipediaapi.Wikipedia(
                user_agent=self.user_agent,
                language=language
            )

            page = wiki.page(query)

            if not page.exists():
                return None

            # Extract specific fields to keep the application data model consistent
            return {
                "title": page.title,
                "summary": page.summary,
                "content": page.text,
                "url": page.fullurl,
                "language": language,
                "categories": list(page.categories.keys())
            }

        except Exception as e:
            # Handle specific key errors or malformed API responses gracefully
            error_msg = str(e)
            if "pages" in error_msg:
                print(f"⚠️  Wikipedia API returned malformed data for '{query}' ({language})")
            else:
                print(f"✗ Network error during retrieval ({language}): {error_msg}")
            return None

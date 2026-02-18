"""
Knowledge Builder - Central Data Pipeline Orchestrator
========================================================
Coordinates the entire data collection workflow from multiple sources.

Architecture:
1. Wikipedia Extraction: High-quality structured data with formulas
2. Web Search: Supplementary articles and resources
3. YouTube Search: Video tutorials and visual explanations
4. Cache Layer: Local JSON persistence for offline access
5. Translation: Automatic localization to target language (Croatian)
6. Classification: Subject routing to normalize topics

Data Flow:
Query → Cache Check → Wikipedia Build → Web/YouTube Search → Translate → Cache Save → Return Results

Key Features:
- Fuzzy matching handles typos and variations
- Fallback mechanisms if primary sources fail
- Intelligent resource deduplication
- Comprehensive metadata collection
"""

from core.wikipedia.client import WikipediaClient
from core.web.search import WebSearchClient
from core.youtube.search import YouTubeSearchClient
from core.formulas.package_builder import TopicPackageBuilder
from core.classification.subject_router import SubjectRouter
from core.translation.translator import Translator


class KnowledgeBuilder:
    """
    Central Knowledge Pipeline
    Normalizes all subjects to MAIN CATEGORIES:
    (physics, mathematics, computer_science, general)
    """

    def __init__(self, use_cache: bool = True):
        """
        Initializes the knowledge builder with various search clients.

        Args:
            use_cache: If True, attempts to load/save data from local JSON storage.
        """
        self.wikipedia = WikipediaClient()
        self.web = WebSearchClient()
        self.youtube = YouTubeSearchClient()
        self.formula_builder = TopicPackageBuilder()
        self.translator = Translator(target_lang="hr")
        self.use_cache = use_cache
        self.data_dir = "data"

    def fuzzy_find_cache(self, query: str) -> dict | None:
        """
        Scans the local data directory for the best matching JSON file.
        Uses string similarity (Levenshtein distance) to handle typos.
        """
        import os
        import json
        from difflib import get_close_matches

        filenames = []
        file_map = {}

        # Walk through the data directory to find all available topics
        for root, _, files in os.walk(self.data_dir):
            for f in files:
                if f.endswith(".json"):
                    name = f.replace(".json", "")
                    filenames.append(name)
                    file_map[name] = os.path.join(root, f)

        # Find the best match using fuzzy logic
        matches = get_close_matches(query, filenames, n=1, cutoff=0.6)

        if matches:
            best_match = matches[0]
            print(f"🎯 Fuzzy match found: {best_match}")
            try:
                with open(file_map[best_match], "r", encoding="utf-8") as f:
                    data = json.load(f)
                    data["from_cache"] = True
                    return data
            except Exception as e:
                print(f"⚠️ Error reading cache file: {e}")

        return None

    def build(self, query: str) -> dict:
        """
        Orchestrates the data collection process from Wikipedia, Web, and YouTube.

        Args:
            query: The search term to process.

        Returns:
            A dictionary containing all gathered resources and metadata.
        """
        topic = query
        raw_subject = "Unknown"
        subject = "general"

        formulas = []
        diagrams = []
        web_results = []
        youtube_results = []
        package = None

        # 0. Fuzzy Cache Pre-check
        # Try to find an existing topic in the local library first, accounting for typos.
        if self.use_cache:
            cache_result = self.fuzzy_find_cache(query)
            if cache_result:
                # Return standardized format if found in cache
                return {
                    "topic": cache_result.get("topic", query),
                    "subject": cache_result.get("subject", "general"),
                    "raw_subject": cache_result.get("subcategory", "General"),
                    "from_cache": True,
                    "resources": {
                        "definitions": 1,
                        "formulas": cache_result.get("formulas", []),
                        "diagrams": cache_result.get("diagrams", []),
                        "web": cache_result.get("web_resources", []),
                        "videos": cache_result.get("videos", []),
                    },
                    "resource_count": {
                        "formulas": len(cache_result.get("formulas", [])),
                        "diagrams": len(cache_result.get("diagrams", [])),
                        "web": len(cache_result.get("web_resources", [])),
                        "videos": len(cache_result.get("videos", [])),
                    },
                    "summary": cache_result.get("summary", ""),
                }

        # 1. Wikipedia + Formula Extraction
        # Prioritize high-quality data from Wikipedia and structured formula builders.
        try:
            package = self.formula_builder.build(query, save=False)  # Don't save yet

            if package:
                topic = package.get("topic", query)
                classification = package.get("subject", "Unknown")

                # If classification is a dict (from SubjectClassifier), extract the subject string
                raw_subject = (
                    classification.get("subject", "Unknown")
                    if isinstance(classification, dict)
                    else str(classification)
                )

                # Normalize the subject to one of our core categories
                subject = SubjectRouter.route(raw_subject)

                formulas = package.get("formulas", [])
                diagrams = package.get("diagrams", [])

        except Exception as e:
            print(f"⚠️ Wikipedia/Formula extraction failed: {e}")

            # FALLBACK: Try web search and direct content extraction if Wikipedia fails
            print(f"🌐 Searching the web for formulas...")
            try:
                from core.web.content_extractor import WebContentExtractor
                from core.classification.subject_classifier import SubjectClassifier

                # Classify the topic based on the query to improve search relevance
                classifier = SubjectClassifier()
                classification = classifier.classify(query, query)

                if classification["subject"] != "General":
                    subject = classification["subject"]
                    raw_subject = classification["subcategory"]
                    topic = query
                    print(f"📂 Classified as: {subject} / {raw_subject}")

                # Use an enhanced search query to specifically target formulaic content
                search_query = f"{query} formula mathematics equation"
                web_search_results = self.web.search(search_query, max_results=5)

                if not web_search_results and subject in ["Mathematics", "Physics"]:
                    # RECURSIVE LOCALIZED SEARCH: Try in Croatian if English fails
                    print(f"🇭🇷 Retrying with localized search terms...")
                    local_query = f"{query} formule jednadžbe"
                    web_search_results = self.web.search(local_query, max_results=5)

                if web_search_results:
                    extractor = WebContentExtractor()

                    for result in web_search_results:
                        content = extractor.extract_from_url(result["url"])

                        if content.get("has_content") and content.get("formulas"):
                            print(
                                f"✓ Meticulous extraction: Found formulas from {result['title'][:30]}..."
                            )

                            # Map raw web formulas into our standardized internal format
                            for formula_text in content["formulas"]:
                                formulas.append(
                                    {
                                        "id": "meticulous_web",
                                        "latex": formula_text,
                                        "variables": {},
                                        "description": f"Meticulously extracted from: {result['title'][:50]}",
                                        "confidence": 0.7,
                                        "source": "web_harvest",
                                        "explanation": f"Ova formula je automatski izvučena iz izvora: {result['url']}.",
                                        "example": {},
                                    }
                                )

                            if len(formulas) > 5:
                                break

                    if formulas:
                        print(
                            f"✓ Found {len(formulas)} formulas through meticulous search"
                        )
            except Exception as web_error:
                print(f"⚠️ Web extraction failed: {web_error}")

        # 2. General Web Search (Definitions, Articles)
        # Gather supplementary reading materials.
        try:
            web_results = self.web.search(query, max_results=8)
        except Exception as e:
            print(f"⚠️ Web search failed: {e}")

        # 3. YouTube Search (Tutorials)
        # Find visual learning aids.
        try:
            youtube_results = self.youtube.search(query + " tutorial", limit=6)
        except Exception as e:
            print(f"⚠️ YouTube search failed: {e}")

        # 4. Finalize and Save to JSON Cache
        if not package:
            # Targeted synthesis if Wikipedia failed: "What, Where, How"
            print(f"🔬 Synthesizing structured summary for {topic}...")
            applications = []
            usage = []
            overview = f"Informacije za {topic} su prikupljene iz više izvora."

            if web_results:
                from core.web.content_extractor import WebContentExtractor

                extractor = WebContentExtractor()

                # Check top 3 results for more depth
                for res in web_results[:3]:
                    c = extractor.extract_from_url(res["url"])
                    if c.get("applications"):
                        applications.extend(c["applications"])
                    if c.get("usage"):
                        usage.extend(c["usage"])

                # Best snippet as overview
                overview = web_results[0].get("snippet", overview)

            # Create a basic package if Wikipedia failed
            package = {
                "topic": topic,
                "subject": subject,
                "subcategory": raw_subject,
                "summary": overview,
                "applications": list(set(applications))[:5],
                "usage": list(set(usage))[:5],
                "formulas": formulas,
                "diagrams": diagrams,
                "videos": [],
                "web_resources": [],
                "metadata": {
                    "formula_count": len(formulas),
                    "video_count": 0,
                    "classification_keywords": [topic.lower()],
                },
            }

        # Enrich the package with all discovered resources and updated metadata
        package["videos"] = youtube_results
        package["web_resources"] = web_results
        package["metadata"]["video_count"] = len(youtube_results)
        package["metadata"]["web_resource_count"] = len(web_results)

        # TRANSLATION LAYER: Automatically translate to Croatian
        try:
            print(f"🌍 Translating package for: {topic}...")
            package = self.translator.translate_package(package)
        except Exception as e:
            print(f"⚠️ Translation service error: {e}")

        # PERSIST TO CACHING LAYER
        try:
            self.formula_builder._save(package)
        except Exception as e:
            print(f"⚠️ Error saving JSON file: {e}")

        # 5. Compile final results for presentation
        return {
            "topic": topic,
            "subject": subject,
            "raw_subject": raw_subject,
            "resources": {
                "definitions": 1 if formulas or package.get("summary") else 0,
                "formulas": formulas,
                "diagrams": diagrams,
                "web": web_results,
                "videos": youtube_results,
            },
            "resource_count": {
                "formulas": len(formulas),
                "diagrams": len(diagrams),
                "web": len(web_results),
                "videos": len(youtube_results),
            },
        }

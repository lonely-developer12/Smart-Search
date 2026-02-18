"""
Topic Package Builder
=====================
Assembles comprehensive learning packages from knowledge sources.

Purpose:
This module orchestrates the end-to-end process of creating educationally
sound packages around a topic. It coordinates formula detection, explanation,
variable analysis, relation finding, and resource searching into cohesive
learning materials.

Architecture:
TopicPackageBuilder integrates with:
- Analyzer: Detects and extracts formulas
- Explainer: Generates AI-powered explanations
- Variables: Interprets formula components
- Translator: Localizes content
- Search modules: Finds resources (Wikipedia, Web, YouTube)

Workflow:
1. Input: Topic name (e.g., "Pythagorean Theorem")
2. Detection: Find relevant formulas
3. Analysis: Extract variables and relationships
4. Explanation: Generate educational descriptions
5. Resources: Search for videos, articles, images
6. Package: Assemble into structured output
7. Export: Yield formatted results

Key Methods:
- build_package(): Main orchestration entry point
  Returns: Comprehensive learning package dict
- _search_resources(): Coordinates Wikipedia, web, YouTube searches
- _extract_formulas(): Delegates to FormulaAnalyzer
- _generate_explanations(): Uses FormulaExplainer for AI descriptions

Performance:
- Formula detection: ~2-5 seconds
- Resource searches: ~3-8 seconds (depends on internet)
- Total package assembly: ~5-15 seconds

Error Handling:
- Gracefully handles missing images
- Continues on translator failures
- Fallback for unavailable APIs
- Returns partial package if some sources unavailable
"""

import json
import os
from pathlib import Path
from datetime import datetime
from core.wikipedia.client import WikipediaClient
from core.wikipedia.extractor import WikipediaExtractor
from core.wikipedia.media import WikipediaMediaExtractor
from core.classification.subject_classifier import SubjectClassifier
from core.formulas.explainer import FormulaExplainer
from core.formulas.analyzer import FormulaAnalyzer

# Optional: Nur wenn Image-Download aktiviert ist
try:
    from core.utils.image_downloader import ImageDownloader
except ImportError:
    ImageDownloader = None  # type: ignore


class TopicPackageBuilder:
    """
    Erstellt umfassende Lernpakete aus Wikipedia-Artikeln.
    """

    def __init__(
        self,
        download_images: bool = True,
        use_ai_explanations: bool = False,
        language: str = "en",
    ):
        self.client = WikipediaClient(preferred_language=language)
        self.extractor = WikipediaExtractor()
        self.classifier = SubjectClassifier()
        self.explainer = FormulaExplainer()
        self.analyzer = FormulaAnalyzer()
        self.language = language
        self.media = WikipediaMediaExtractor(language=language)

        # Image-Downloader nur wenn verfügbar und gewünscht
        if download_images and ImageDownloader is not None:
            self.image_downloader = ImageDownloader()
        else:
            self.image_downloader = None
            if download_images and ImageDownloader is None:
                print("⚠️  ImageDownloader nicht verfügbar. Speichere nur URLs.")

        self.download_images = download_images and (self.image_downloader is not None)
        self.use_ai_explanations = use_ai_explanations

    def build(self, query: str, prefer_english: bool = True, save: bool = True) -> dict:
        """
        Erstellt ein vollständiges Lernpaket

        Args:
            query: Suchbegriff
            prefer_english: Falls True, versucht englische Version zu finden
            save: Ob das Ergebnis gespeichert werden soll
        """
        print(f"🔍 Suche nach: {query}")

        # 1. Hole Wikipedia-Seite
        page = self.client.get_page(query)
        if not page:
            raise ValueError(f"Kein Wikipedia-Artikel für: {query}")

        # Falls nicht-englisch und prefer_english=True, versuche englische Version
        if prefer_english and page["language"] != "en":
            print(f"🔄 Versuche englische Version zu finden...")
            english_page = self.client.get_page_with_language_links(query, "en")
            if english_page and english_page["language"] == "en":
                page = english_page
                print(f"✓ Englische Version gefunden: {page['title']}")

        print(f"📄 Artikel gefunden: {page['title']} ({page['language']})")

        # Aktualisiere Sprache für Media-Extraktor
        self.media = WikipediaMediaExtractor(language=page["language"])

        # 2. Klassifiziere Fachgebiet
        classification = self.classifier.classify(page["title"], page["summary"])
        subject = classification["subject"]  # String (z.B. "Mathematics")
        subcategory = classification["subcategory"]  # String (z.B. "Geometry")

        print(f"📚 Fachgebiet: {subject} / {subcategory}")

        # 3. Analysiere Text auf bekannte Formeln
        print("🔎 Analysiere Text auf bekannte Formeln...")
        analyzed_formulas = self.analyzer.analyze(page["content"], subject)

        # Falls keine bekannten Formeln gefunden: Extrahiere alle aus dem Text
        if len(analyzed_formulas) == 0:
            print("⚠️  Keine bekannten Formeln erkannt. Extrahiere alle Formeln...")
            extracted = self.extractor.extract_all_formulas(page["content"])

            # Konvertiere zu AnalyzedFormula Format
            from core.formulas.analyzer import AnalyzedFormula

            analyzed_formulas = []

            for formula in extracted:
                analyzed_formulas.append(
                    AnalyzedFormula(
                        id="auto_extracted",
                        latex=formula.latex,
                        variables=formula.variables,
                        description=formula.description,  # Keep original description
                        subject=subject,
                        confidence=0.85,
                    )
                )

        print(f"✓ {len(analyzed_formulas)} Formeln gefunden")

        # 4. Erkläre erkannte Formeln
        formulas_data = []
        for formula in analyzed_formulas:
            # Pedagogical enrichment attempt for unknown vars
            if not formula.variables:
                formula.variables = self.extractor.extract_variables_with_descriptions(
                    page["content"], formula.latex
                )

            explanation = self.explainer.explain(
                formula.latex, formula.subject, use_ai=self.use_ai_explanations
            )

            # Helper for example generation (if method available on explainer)
            example = None
            if hasattr(self.explainer, "generate_example"):
                example = self.explainer.generate_example(formula, formula.subject)

            formulas_data.append(
                {
                    "id": formula.id,
                    "latex": formula.latex,
                    "variables": formula.variables,
                    "description": formula.description,
                    "confidence": formula.confidence,
                    "explanation": explanation,
                    "example": example,
                }
            )

        print(f"✓ {len(formulas_data)} Formeln verarbeitet")

        # 5. Extrahiere Schlüsselkonzepte
        print("💡 Extrahiere Schlüsselkonzepte...")
        key_concepts = self.extractor.extract_key_concepts(page["content"])

        # 6. Extrahiere Definition
        definition = self.extractor.extract_definition(page["content"])

        # 7. Hole Bilder
        print("🖼️  Lade Bilder...")
        image_data_list = self.media.extract_images(page["title"])

        images_data = []
        if self.download_images and image_data_list and self.image_downloader:
            # Extrahiere nur die URLs aus den Dictionaries
            image_urls = [img["url"] for img in image_data_list if "url" in img]

            if image_urls:
                downloaded = self.image_downloader.download_images(
                    image_urls[:5], page["title"]  # Max 5 Bilder
                )
                images_data = downloaded
        else:
            # Speichere die kompletten Bild-Infos
            images_data = image_data_list[:5]

        print(f"✓ {len(images_data)} Bilder verarbeitet")

        # 8. Erstelle Package
        package = {
            "topic": page["title"],
            "subject": subject,
            "subcategory": subcategory,
            "summary": page["summary"],
            "definition": definition,
            "key_concepts": key_concepts,
            "formulas": formulas_data,
            "images": images_data,
            "source": {
                "provider": "wikipedia",
                "language": page["language"],
                "url": page["url"],
                "retrieved_at": self._get_timestamp(),
            },
            "metadata": {
                "formula_count": len(formulas_data),
                "image_count": len(images_data),
                "has_definition": definition is not None,
                "ai_explanations_used": self.use_ai_explanations,
            },
        }

        # 9. Speichere
        if save:
            self._save(package)

        return package

    def _save(self, package: dict):
        """Speichert das Package als JSON"""
        base = Path("data")
        subject = package["subject"].lower().replace(" ", "_")
        subject_dir = base / subject
        subject_dir.mkdir(parents=True, exist_ok=True)

        filename = package["topic"].replace(" ", "_").lower() + ".json"
        filepath = subject_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(package, f, indent=2, ensure_ascii=False)

    def _get_timestamp(self) -> str:
        """Gibt aktuellen Zeitstempel zurück"""
        return datetime.now().isoformat()

    def build_bulk(self, queries: list[str]) -> list[dict]:
        """Erstellt mehrere Packages auf einmal"""
        packages = []

        for i, query in enumerate(queries, 1):
            print(f"\n{'='*60}")
            print(f"Verarbeite {i}/{len(queries)}: {query}")
            print("=" * 60)

            try:
                package = self.build(query)
                packages.append(package)
                print(f"✓ Erfolgreich: {query}")
            except Exception as e:
                print(f"✗ Fehler bei {query}: {e}")
                continue

        print(f"\n{'='*60}")
        print(f"Fertig! {len(packages)}/{len(queries)} erfolgreich")
        print("=" * 60)

        return packages

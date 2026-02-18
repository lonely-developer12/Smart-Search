"""
Translation Package
===================
Internationalization and content translation engine.

Purpose:
Provides multilingual support for the Learning Assistant. Enables translation
of educational materials into multiple languages, supporting diverse learners
globally.

Modules:
- translator: Interface with Google Translate API
  * Supports 100+ languages
  * Batch translation for efficiency
  * Caching of translations
  * Error handling and fallbacks

Features:
1. Language Detection
   - Automatic source language detection
   - Multi-language document detection
   - Confidence scoring
   - Override capability

2. Translation Services
   - Single-string translation
   - Batch translation with progress tracking
   - Preserve formatting (LaTeX formulas, HTML tags)
   - Respectful caching to reduce API calls

3. Language Support
   Supported language codes:
   - en: English (default)
   - de: German (Deutsch)
   - fr: French (Français)
   - es: Spanish (Español)
   - it: Italian (Italiano)
   - pt: Portuguese (Português)
   - ru: Russian (Русский)
   - zh: Chinese (中文)
   - ja: Japanese (日本語)
   - ar: Arabic (العربية)
   - + 90 more languages

4. Caching Strategy
   - Local disk cache: translations/{lang}/{source_hash}.json
   - TTL: 30 days
   - Hit rate tracking
   - Manual cache clearing

Translation Workflow:
Input Text → Language Detection → Translation → Caching → Output

Example Usage:
    >>> from core.translation.translator import FormulaTranslator
    >>> translator = FormulaTranslator()
    >>> text = "The Pythagorean theorem states that c² = a² + b²"
    >>> german = translator.translate(text, target_lang="de")
    >>> print(german)
    "Der Satz des Pythagoras besagt, dass c² = a² + b² ist"

Quality Considerations:
- Preserves mathematical formulas unchanged
- Maintains links and references
- Respects domain-specific terminology
- Quality varies by language pair
- Professional translation recommended for official materials

Performance:
- Single string: 100-500ms (first time), <10ms (cached)
- Batch of 100 strings: 2-5 seconds
- Cache hits: Near-instantaneous
- Typical accuracy: 85-95% (varies by language)

API Integration:
- Service: Google Translate API
- Authentication: API key in environment
- Rate limit: 500,000 requests/month
- Cost: ~$5 per 1 million characters

Error Handling:
- API unavailable: Use cached translations
- Unknown language: Fall back to English
- Character encoding issues: UTF-8 handling
- Network timeouts: Retry logic
- Invalid API key: Graceful degradation

Caching Strategy:
- Cache location: core/translations/cache/
- File format: JSON with metadata
- Expiration: 30 days or manual clear()
- Statistics: Hit rate, size tracking
- Pruning: Oldest entries first when full

Integration Points:
- Used by: TopicPackageBuilder
- Called from: Server endpoints (lang parameter)
- Caches: Translations in data/translations/
- Logs: Via core/utils/logger.py

Limitations:
- No offline translation without cache
- Accuracy depends on language pair
- Formulas require special handling
- Context may be lost in translation
- No custom glossary support (yet)

Future Enhancements:
- Offline OCR-powered translation (Tesseract)
- Custom domain glossaries
- Translation memory (TM) integration
- BackTranslation for quality checking
- Voice synthesis in multiple languages
- Local ML models for privacy

Configuration:
- Default language: English (en)
- Cache directory: data/translations/
- Cache TTL: 30 days
- API timeout: 10 seconds
- Batch size: 100 strings per request

Language Pair Examples:
- English → German: Excellent support
- English → Spanish: Excellent support
- English → Chinese: Good support (simplified/traditional)
- English → Arabic: Good support (RTL handling)
- English → Japanese: Good support (kanji/hiragana)
- Technical terms: Variable quality across all

Supported Systems:
- Linux: Full support
- Windows: Full support
- macOS: Full support
- Docker: Supported with API key mount
- Offline mode: Limited to cache only
"""

# Smart-Search - Complete Code Documentation

## Overview

This document provides comprehensive documentation of the entire Smart-Search codebase. The application is an intelligent knowledge discovery and learning platform that combines multiple data sources (Wikipedia, Web search, YouTube) to create rich, interactive learning materials.

---

## Project Structure

```
learning-assistant/
├── server.py                 # FastAPI web server (567 lines)
├── main.py                   # CLI interface (98 lines)
├── formula_viewer.py         # Interactive JSON explorer (200 lines)
├── translate_archive.py      # Archive translation utility (50 lines)
├── static/                   # Frontend assets
│   ├── app.js               # Main frontend application (828 lines)
│   ├── storage.js           # LocalStorage management (279 lines)
│   ├── index.html           # HTML UI template
│   └── style.css            # Styling (980 lines)
├── data/                     # Educational content
│   ├── computer_science/
│   ├── mathematics/
│   └── physics/
├── core/                     # Core application modules
│   ├── builder/              # Knowledge package assembly
│   ├── classification/       # Subject detection and normalization
│   ├── formulas/             # Formula detection and explanation
│   ├── wikipedia/            # Wikipedia content extraction
│   ├── web/                  # Web search functionality
│   ├── youtube/              # YouTube video search
│   ├── export/               # Export formats (Markdown)
│   ├── translation/          # Multi-language translation
│   └── utils/                # Utilities (logging, caching, etc.)
└── README.md
```

---

## High-Level Architecture

### Request Flow

```
User Query
    ↓
[FastAPI Server] → [Knowledge Builder]
                    ├→ [Subject Classifier] → Determine topic area
                    ├→ [Wikipedia Client] → Extract definitions
                    ├→ [Web Search] → Find supplementary articles
                    ├→ [YouTube Search] → Find tutorials
                    ├→ [Formula Detector] → Identify equations
                    └→ [Translator] → Localize content
                    ↓
            [Cache Manager] (Redis/File-based)
                    ↓
            [Package Builder] → Assemble learning materials
                    ↓
            [API Response] → JSON with formulas, references, concepts
                    ↓
            [Frontend] → Render with MathJax, dark mode, favorites
```

### Data Flow

**Input**: Search query (text string, multilingual)

**Processing Pipeline**:

1. Subject Classification: Identify domain (Physics, Mathematics, etc.)
2. Knowledge Building: Gather content from multiple sources
3. Formula Analysis: Detect and explain mathematical formulas
4. Deduplication: Remove redundant information
5. Translation: Localize to target language (Croatian)
6. Packaging: Organize into learning materials

**Output**: Structured JSON containing:

- Topic definition and summary
- Mathematical formulas with explanations
- Variable descriptions with units
- Key concepts and applications
- External references and citations
- YouTube video recommendations
- Related articles

---

## Core Modules - Complete Reference

### 1. Builder Module (`core/builder/knowledge_builder.py`)

**Purpose**: Central orchestration of content gathering from all sources.

**Key Responsibilities**:

- Coordinates Wikipedia extraction, web search, YouTube search
- Applies subject classification and filtering
- Manages caching to avoid redundant API calls
- Assembles final learning packages
- Implements fuzzy matching for typo tolerance

**Main Methods**:

```python
build(query: str) → dict
    # Complete pipeline: query → final learning package

fuzzy_find_cache(query: str) → dict | None
    # Levenshtein distance matching for typo tolerance
    # "Pythagorean" matches "Pitagorin" (typo)
```

**Caching Strategy**:

- L1: Exact match cache (fast path)
- L2: Fuzzy match with Levenshtein distance (typo tolerance)
- TTL: 24 hours (configurable)

---

### 2. Classification Modules

#### `core/classification/subject_classifier.py`

**Purpose**: Identify what subject/domain a query belongs to.

**Features**:

- 11 supported languages
- 60+ subcategories mapped to 7 primary categories
- Multilingual keyword matching
- Confidence scoring

**Primary Categories**:

- Mathematics
- Physics
- Computer Science
- Electronics
- Biology
- Chemistry
  (+ History, Geography, Humanities, etc.)

**Key Method**:

```python
classify(query: str) → dict
    # Returns: {
    #     "primary": "Physics",
    #     "secondary": "Electronics",
    #     "confidence": 0.92,
    #     "keywords_found": ["Ohm", "resistance", "voltage"]
    # }
```

#### `core/classification/subject_router.py`

**Purpose**: Normalize granular subjects to primary categories.

**Mapping Examples**:

- "Electronics" → "Physics"
- "Cryptography" → "Computer Science"
- "Geometry" → "Mathematics"

**Design**: Maintains 10+ static category sets for O(1) lookup.

---

### 3. Formula Analysis Modules (`core/formulas/`)

#### `analyzer.py` - Formula Detection

**Purpose**: Identify mathematical formulas in text using regex patterns.

**Database**: 30+ known formulas including:

- Physics: F = ma, E = mc², V = IR
- Mathematics: Pythagorean theorem, Quadratic formula, Circle area
- Electronics: Power, Resistance, Voltage relationships

**Confidence Scoring**:

- Pattern specificity (more specific = higher confidence)
- Variable completeness (all variables identified)
- Metadata richness (description, units present)

**Output**: AnalyzedFormula objects with:

- LaTeX representation
- Variable mappings (symbol → description)
- Confidence score (0.0-1.0)
- Subject classification

#### `explainer.py` - Formula Explanation

**Purpose**: Generate pedagogical explanations for formulas.

**Two Modes**:

1. **Basic** (always available):
   - Template-based explanations
   - Subject-aware descriptions
   - No API calls needed

2. **AI** (optional, requires API key):
   - Claude-powered detailed explanations
   - Structured pedagogical approach
   - Step-by-step walkthroughs

**Example Output**:

```
Formula: F = m × a
Explanation: "Newton's Second Law describes how force
relates to mass and acceleration. Force equals mass
times acceleration. Used in mechanics problems,
engineering, and physics education."
```

#### `variables.py` - Variable Interpretation

**Purpose**: Map variable symbols to human-readable descriptions.

**Databases**:

- Physics variables: U (voltage), I (current), F (force), m (mass)
- Math variables: x (independent variable), y (dependent variable)
- Automatic fallback for unmapped variables

**Output**: Enhanced formula with descriptions:

```python
formula.variables = {
    "U": "electric voltage (Volt)",
    "I": "electric current (Ampere)",
    "R": "electrical resistance (Ohm)"
}
```

#### `patterns.py` - Formula Pattern Database

**Purpose**: Central registry of 100+ formula patterns.

**Structure**:

```python
{
    "id": "ohms_law",
    "subject": "Electronics",
    "regex": [pattern1, pattern2, ...],
    "latex": "U = I \\cdot R",
    "variables": {symbol: description}
}
```

**Extensibility**: Easy to add new formulas to database.

#### `deduplicator.py` - Duplicate Removal

**Purpose**: Remove redundant formulas from results.

**Algorithm**:

1. Normalize LaTeX (remove formatting differences)
2. Group by mathematical equivalence
3. Score each formula on quality metrics
4. Select best from each group

**Quality Metrics**:

- Variable mapping completeness
- Confidence score
- Metadata presence

#### `diagrams.py` - Diagram Extraction

**Purpose**: Find diagrams and illustrations from web pages.

**Method**: Keyword matching in image alt-text:

- English: "diagram", "circuit", "schematic"
- Multilingual: "skica", "shema"

**Output**: List of diagram URLs and descriptions.

---

### 4. Data Source Modules

#### `core/wikipedia/client.py` - Wikipedia API Client

**Features**:

- Multi-language support (8 languages)
- Automatic language fallback
- Language pivoting (find English version of German article)
- Educational user-agent compliance

**Fallback Chain**:

1. Try preferred language
2. Try other supported languages
3. Return None if not found

**Output**: Dictionary with title, summary, full content, URL, language.

#### `core/wikipedia/extractor.py`

**Purpose**: Parse Wikipedia Markdown content for relevant sections.

**Extracts**:

- Definition paragraphs
- Sections (Overview, Applications, History)
- Mathematical context
- Related concepts

#### `core/web/search.py` - DuckDuckGo Web Search

**Features**:

- No API key required
- HTML parsing and scraping
- Snippet extraction
- Deduplication

**Limitations**: Depends on DuckDuckGo HTML structure (may break on updates).

#### `core/youtube/search.py` - YouTube Video Search

**Features**:

- Dual-mode extraction (JSON parser + regex fallback)
- Metadata: title, channel, duration, view count
- Direct watch URLs

**Output**: Video results with complete metadata for learning.

---

### 5. Export & Translation Modules

#### `core/export/markdown_exporter.py`

**Purpose**: Export learning packages to Markdown format.

**Output Format**:

```markdown
# Topic Title

**Subject:** Mathematics
**Created:** 2024-01-15 14:23

## Summary

[Definition and overview]

## Formulas

### 1. Pythagorean Theorem

**LaTeX:** `c^2 = a^2 + b^2`
**Variables:**

- c: Hypotenuse
- a: Side a
- b: Side b
  **Explanation:** [Theory and applications]

## References

- [Reference Title](url)

## Key Concepts

- Concept 1
- Concept 2
```

**Use Cases**: Offline learning, sharing, archiving, print-friendly docs.

#### `core/translation/translator.py`

**Purpose**: Translate content to target language (Croatian).

**Strategy**:

- Uses Google Translate API (unofficial)
- Preserves LaTeX formulas (skips translation)
- Recursive package traversal
- Graceful error handling (falls back to original)

**Translates**:

- Summaries and definitions
- Lists (applications, concepts)
- Formula descriptions and explanations
- Variable descriptions

**Does NOT translate**:

- LaTeX formulas
- Variable symbols
- URLs and links

---

### 6. Utility Modules (`core/utils/`)

#### `cache_manager.py` - Multi-Level Caching

**Features**:

- Redis support (optional, with fallback)
- Local JSON file cache (always available)
- TTL (Time-To-Live) expiration
- Pattern-based invalidation

**Usage**:

```python
cache = CacheManager()
value = cache.get("formula_ohms_law")  # Get from cache
cache.set("formula_ohms_law", data, ttl_hours=24)  # Store
cache.invalidate("formula_*")  # Clear pattern
```

**Design**: Fail-silent - if Redis unavailable, uses files automatically.

#### `logger.py` - Structured Logging

**Levels**:

- DEBUG: Detailed technical info
- INFO: General informational messages
- WARNING: Potentially problematic conditions
- ERROR: Recoverable error conditions
- CRITICAL: Requires immediate action

**Output Destinations**:

- Console: INFO and above (user-visible)
- File: All levels with detailed formatting
- Error file: ERROR and above (dedicated tracking)

**Daily Rotation**: Log files created with YYYY-MM-DD in name.

#### `error_handler.py` - Exception Hierarchy

**Custom Exceptions**:

```python
LearningAssistantException (base)
├─ SearchException
├─ WikipediaException
├─ ExportException
├─ CacheException
└─ ValidationException
```

**Features**:

- Machine-readable error codes
- Contextual details (query, reason, format)
- JSON-serializable for API responses
- Preserved context for debugging

#### `query_normalizer.py` - Query Standardization

**Transformations**:

1. Lowercase and whitespace trim
2. Special character removal
3. Apostrophe unification (smart quotes → straight)
4. Noise word removal (exercise, lesson, etc.)
5. Space-to-underscore conversion

**Example**:

```python
"Ohm's Law - Exercise" → "ohm's_law"
"PYTHAGOREAN THEOREM" → "pythagorean_theorem"
```

**Purpose**: Consistent caching and deduplication.

#### `formatter.py` - Console Output Formatting

**Features**:

- ANSI color codes (green success, red error, etc.)
- LaTeX to readable text conversion
- Formula formatting for display
- Progress bars and tables

**LaTeX Conversions**:

- `\frac{a}{b}` → `(a) / (b)`
- `\sqrt{x}` → `korijen iz (x)`
- `x^2` → `x²`
- `\sum` → `suma`

---

## Frontend Architecture

### `static/app.js` - Main Application (828 lines)

**10 Implemented Features**:

1. **Search & Discovery**
   - Real-time API search with autocomplete
   - Subject classification and filtering
   - History tracking

2. **Dark Mode**
   - CSS variables for theming
   - LocalStorage persistence
   - Smooth transitions

3. **Favorites System**
   - Star/unstar topics
   - Persistent storage
   - Quick access

4. **Advanced Filtering**
   - By subject (Physics, Mathematics, etc.)
   - By confidence level
   - By content type (formulas, articles)

5. **Formula Display**
   - MathJax rendering (LaTeX → readable math)
   - Variable descriptions with units
   - Confidence visualization

6. **Export Functionality**
   - Markdown export
   - JSON download
   - Share links

7. **Rate Limiting**
   - Client-side request throttling
   - 1 request per 500ms
   - Visual feedback on limits

8. **Offline Mode**
   - LocalStorage caching
   - Works without internet
   - Sync on reconnect

9. **Responsive Design**
   - Mobile-friendly layout
   - Touch-friendly buttons
   - Multi-device support

10. **Learning Tools**
    - Formula explanations
    - Key concepts display
    - Referenced materials
    - YouTube video integration

### `static/storage.js` - Data Persistence (279 lines)

**HistoryManager**:

- Tracks search history
- Maintains favorites
- Manages user preferences
- Persists to LocalStorage

**Cache Management**:

- Stores search results
- LazyJS format
- 24-hour expiration

### `static/style.css` - Styling (980 lines)

**Design System**:

- CSS variables for theming (colors, spacing, fonts)
- Dark mode support
- Responsive grid layout
- Accessibility considerations (ARIA labels, focus states)

**Component Styles**:

- Search bar with autocomplete
- Formula cards with MathJax
- Reference lists
- Navigation and filters
- Modal dialogs

---

## API Endpoints

### `/api/search?q=<query>`

Search for educational content.

**Parameters**:

- `q` (required): Search query
- `subject` (optional): Filter by subject

**Response**:

```json
{
    "topic": "Pythagorean Theorem",
    "subject": "Mathematics",
    "summary": "In mathematics...",
    "definition": "The Pythagorean theorem states...",
    "formulas": [
        {
            "id": "pythagorean_theorem",
            "latex": "c^2 = a^2 + b^2",
            "variables": {...},
            "explanation": "...",
            "confidence": 0.98
        }
    ],
    "key_concepts": ["Right triangle", "Hypotenuse", ...],
    "applications": ["Construction", "Navigation", ...],
    "resources": {
        "wikipedia": {...},
        "web_results": [...],
        "youtube_videos": [...]
    },
    "references": [...]
}
```

### `/api/topics`

Get list of available topics.

**Response**:

```json
[
    {"name": "pythagorean_theorem", "subject": "mathematics"},
    {"name": "ohms_law", "subject": "physics"},
    ...
]
```

### `/api/export?q=<query>&format=<format>`

Export learning material.

**Parameters**:

- `q` (required): Query
- `format` (required): md (Markdown), json

**Response**: File download.

---

## Configuration & Environment

### Environment Variables

```bash
# Caching
REDIS_HOST=localhost          # Optional, defaults to file cache
REDIS_PORT=6379              # Redis port

# Translation
ANTHROPIC_API_KEY=sk-...     # Optional, for AI explanations

# Logging
LOG_LEVEL=INFO                # DEBUG, INFO, WARNING, ERROR
LOG_DIR=logs/                 # Log file directory
```

### Server Configuration

```python
# server.py
CACHE_TTL_HOURS = 24
MAX_RESULTS = 5
RATE_LIMIT = "100/hour"
CACHE_DIR = "cache/"
ENABLE_CORS = True
```

---

## Development Guide

### Adding a New Formula

1. Add pattern to `core/formulas/patterns.py`:

```python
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
```

2. Add to `FormulaAnalyzer._load_known_formulas()`

3. Test detection:

```python
analyzer = FormulaAnalyzer()
results = analyzer.analyze("f = v / λ")
```

### Adding a New Subject Category

1. Add to `SubjectRouter`:

```python
LINGUISTICS = {
    "linguistics",
    "syntax",
    "semantics",
    "phonetics"
}
```

2. Add normalization case:

```python
if s in cls.LINGUISTICS:
    return "Linguistics"
```

### Extending Export Formats

1. Create exporter class in `core/export/`:

```python
class PDFExporter:
    def export(self, package: dict) -> str:
        # Convert to PDF
        pass
```

2. Register in `server.py` API endpoint

---

## Performance Considerations

### Caching Strategy

- **L1 (Memory)**: Recent searches in RAM
- **L2 (Redis)**: Distributed cache (optional)
- **L3 (File)**: Persistent local cache
- **TTL**: 24 hours by default

### Database Queries

- Wikipedia: ~1-2 seconds
- Web search: ~1-3 seconds
- YouTube: ~1-2 seconds
- Formula detection: ~100ms

### Optimization Tips

1. Use caching (check before expensive operations)
2. Batch translations (group multiple texts)
3. Lazy-load resources (formulas, videos)
4. Use indexed searches (not full text scan)

---

## Testing Guide

### Unit Tests

```python
# Formula detection
analyzer = FormulaAnalyzer()
results = analyzer.analyze("E = mc²")
assert results[0].id == "mass_energy_equivalence"
assert results[0].confidence > 0.8

# Query normalization
normalizer = QueryNormalizer()
assert normalizer.normalize("Ohm's Law") == "ohm's_law"
assert normalizer.normalize("PYTHAGOREAN") == "pythagorean"

# Subject classification
classifier = SubjectClassifier()
result = classifier.classify("Pythagorean theorem")
assert result["primary"] == "Mathematics"
```

### Integration Tests

```python
# Full pipeline test
builder = KnowledgeBuilder()
package = builder.build("Ohm's Law")
assert package["topic"] == "Ohm's Law"
assert len(package["formulas"]) > 0
assert "youtube_videos" in package["resources"]
```

---

## Troubleshooting

### Common Issues

**Q: "Wikipedia not found" errors**

- Check internet connection
- Try alternative language (English instead of Croatian)
- Check `SubjectRouter` mapping is correct

**Q: Formulas not detected**

- Add missing pattern to `patterns.py`
- Check regex pattern matches your case
- Increase confidence threshold if needed

**Q: Caching not working**

- Check `REDIS_HOST` if using Redis
- Verify `cache/` directory exists for file cache
- Check file permissions on cache directory

**Q: Translation failing**

- Verify `ANTHROPIC_API_KEY` is set (if using AI mode)
- Check internet connection
- Some text may be too technical to translate well

**Q: Export failing**

- Check `exports/` directory exists
- Verify write permissions
- Check disk space available

---

## Contributing

### Code Style

- PEP 8 compliant
- Type hints for all functions
- Docstrings with examples
- Comments for complex algorithms

### Adding Features

1. Create feature branch
2. Implement with tests
3. Update documentation
4. Submit pull request

### Documentation

- Update relevant .md files
- Add docstrings to new functions
- Include usage examples
- Document edge cases

---

## License & Attribution

Learning Assistant uses:

- **FastAPI**: Web framework
- **Wikipedia-API**: Content extraction
- **Beautiful Soup**: HTML parsing
- **MathJax**: LaTeX rendering (frontend)
- **Claude API**: AI explanations (optional)

---

## Glossary

- **LaTeX**: Mathematical notation system (e.g., `c^2 = a^2 + b^2`)
- **MathJax**: JavaScript library for rendering LaTeX in browsers
- **Markdown**: Plain-text document format (.md files)
- **TTL**: Time-To-Live (cache expiration duration)
- **Regex**: Regular expression pattern matching
- **ANSI**: Terminal color code standard
- **Levenshtein Distance**: Text similarity metric (typo tolerance)

---

## Support & Contact

For issues, questions, or contributions:

- Check this documentation first
- Review code comments in relevant module
- Check CORE_MODULES_DOCUMENTATION.md for detailed module info
- Review error logs in `logs/` directory

---

**Last Updated**: January 2025
**Version**: 1.0 (Complete)
**Documentation Status**: ✅ Comprehensive

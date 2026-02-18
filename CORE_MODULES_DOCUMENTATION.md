# Smart-Search - Core Modules Documentation

## Complete Code Architecture & Detailed Component Explanations

---

## 📋 Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Core Modules Breakdown](#core-modules-breakdown)
3. [Data Flow Pipeline](#data-flow-pipeline)
4. [Module Dependencies](#module-dependencies)
5. [Key Algorithms & Logic](#key-algorithms--logic)

---

## 🏗️ Architecture Overview

### Layered Architecture

```
┌─────────────────────────────────────────┐
│     FastAPI Server (server.py)          │
│  HTTP API Layer - Rate Limiting         │
├─────────────────────────────────────────┤
│   Application Layer (main.py)           │
│  CLI Interface & Format Coordination    │
├─────────────────────────────────────────┤
│   Knowledge Builder (core/builder/)     │
│  Pipeline Orchestration - Coordinates   │
│  all data sources into unified format   │
├─────────────────────────────────────────┤
│  ┌──────────┬──────────┬──────────────┐ │
│  │Wikipedia │   Web    │   YouTube    │ │
│  │ Extraction Formulas   Tutorials    │ │
│  └──────────┴──────────┴──────────────┘ │
├─────────────────────────────────────────┤
│  Classification & Routing               │
│  Subject → Category Normalization       │
├─────────────────────────────────────────┤
│  Core Processing Modules                │
│  Formulas | Export | Translation        │
├─────────────────────────────────────────┤
│  Cache & Persistence Layer              │
│  JSON Storage | Redis (Optional)        │
└─────────────────────────────────────────┘
```

---

## 📦 Core Modules Breakdown

### 🔨 **1. BUILDER MODULE** (`core/builder/knowledge_builder.py`)

#### Purpose

Central orchestration point for the entire data collection pipeline.

#### Key Responsibilities

- **Query Processing**: Normalizes and validates search queries
- **Source Coordination**: Manages Wikipedia, Web, YouTube searches
- **Fallback Logic**: If Wikipedia fails, attempts web extraction
- **Caching Strategy**: Checks local JSON cache before remote queries
- **Translation**: Converts results to target language (Croatian)
- **Compilation**: Assembles final result from all sources

#### Data Flow

```
User Query
    ↓
[Cache Check] ← Fast path for known topics
    ↓ (miss)
[Wikipedia Extract]
    ↓
[Formula Detection & Analysis]
    ↓
[Web Search] (supplementary resources)
    ↓
[YouTube Search] (tutorial videos)
    ↓
[Subject Classification]
    ↓
[Translate to Croatian]
    ↓
[Save to JSON Cache]
    ↓
[Return structured result]
```

#### Key Methods

- `build(query: str) → dict`: Main orchestration method
- `fuzzy_find_cache(query: str) → dict`: Handles typos using Levenshtein distance

---

### 🏷️ **2. CLASSIFICATION MODULE** (`core/classification/`)

#### 2.1 Subject Classifier (`subject_classifier.py`)

**Purpose**: Determines academic subject and subcategory from text content

**Features**:

- 11 major subjects with 60+ subcategories
- Multilingual keyword database (EN, DE, BS/SR/HR)
- Weighted scoring (title keywords = 2x multiplier)
- Confidence scoring

**Example Classifications**:

```python
# Input: "Pitagorina teorema" + "In geometry: a² + b² = c²"
classifier.classify(title, summary)
→ {
    "subject": "Mathematics",
    "subcategory": "Geometry",
    "confidence": 0.95
  }

# Input: "Electrical current and Ohm's law"
→ {
    "subject": "Physics",
    "subcategory": "Electricity",
    "confidence": 0.92
  }
```

**Supported Subjects**:

- Mathematics (11 subcategories: Geometry, Algebra, Calculus, etc.)
- Physics (5 subcategories: Electricity, Mechanics, Thermodynamics, etc.)
- Computer Science (6 subcategories: AI, Algorithms, Hardware, etc.)
- Chemistry, Biology, History, Geography, Humanities, Sports, Business, CyberSecurity

#### 2.2 Subject Router (`subject_router.py`)

**Purpose**: Normalizes granular subjects to primary categories

**Function**:

- Maps "Electronics" → "Physics"
- Maps "Geometry" → "Mathematics"
- Maps "Algorithms" → "ComputerScience"

**Benefit**: Provides stable URLs and grouping in the API

---

### 📚 **3. WIKIPEDIA MODULE** (`core/wikipedia/`)

#### 3.1 Wikipedia Client (`client.py`)

**Responsibility**: Reliable Wikipedia API interaction with fallbacks

**Features**:

- Primary language preference (default: English)
- Automatic fallback to 8 supported languages
- Language pivoting (e.g., German article → English equivalent)
- Robust error handling

**Methods**:

```python
# Get page in preferred language, with fallback
page = client.get_page("Pitagorina teorema")
# Returns: {
#   "title": "Pythagorean theorem",
#   "summary": "...",
#   "content": "...",
#   "url": "...",
#   "language": "en"
# }

# Pivot to target language
english_page = client.get_page_with_language_links("theorem", "en")
```

#### 3.2 Wikipedia Extractor (`extractor.py`)

**Purpose**: Parses Wikipedia markdown to extract structured data

**Extracts**:

- **Definitions**: First paragraph or "Definition" section
- **Formulas**: LaTeX expressions in sections
- **Key Concepts**: Important terms and concepts
- **Variables**: Symbol definitions with meanings

**Algorithm**:

1. Normalize markdown (remove links, formatting)
2. Section detection by heading level
3. Regex-based formula location
4. Context-aware variable extraction

#### 3.3 Media Extractor (`media.py`)

**Purpose**: Downloads images, diagrams, and related media

**Methods**:

- Fetch image URLs from Wikipedia
- Download and cache locally
- Fallback to URL-only mode if download disabled

---

### 🔍 **4. FORMULA DETECTION MODULE** (`core/formulas/`)

#### 4.1 Formula Patterns (`patterns.py`)

**Purpose**: Database of ~100 known mathematical and physics formulas

**Structure**:

```python
FORMULA_PATTERNS = [
    {
        "id": "pythagorean",
        "regex": r"a\s*\^\s*2\s*\+\s*b\s*\^\s*2",
        "latex": r"a^2 + b^2 = c^2",
        "subject": "Mathematics",
        "variables": {"a": "side", "b": "side", "c": "hypotenuse"},
    },
    {
        "id": "ohm_law",
        "regex": r"V\s*=\s*I\s*\*?\s*R",
        "latex": r"V = I \cdot R",
        "subject": "Physics",
        "variables": {"V": "voltage", "I": "current", "R": "resistance"},
    },
    # ... 100+ more formulas
]
```

**Benefits**:

- High confidence (100% match = known formula)
- Predefined variables and explanations
- Sourced from academic literature

#### 4.2 Formula Detector (`detector.py`)

**Purpose**: Pattern-matches known formulas in text

**Process**:

1. Iterate through formula patterns
2. Use regex to find matches in content
3. Return matching formula metadata

```python
detector = FormulaDetector()
formulas = detector.detect(article_content)
# Returns: [matched formulas with latex and variables]
```

#### 4.3 Formula Analyzer (`analyzer.py`)

**Purpose**: Comprehensive formula detection and analysis

**Features**:

- Pattern-based detection (known formulas)
- Confidence scoring
- Variable extraction and explanation
- Subject-specific analysis

#### 4.4 Formula Explainer (`explainer.py`)

**Purpose**: Generates human-readable explanations for formulas

**Features**:

- Pedagogical explanations (what it is, when to use)
- Variable meanings in context
- Real-world applications
- Optional AI enhancement via OpenAI

```python
explainer = FormulaExplainer()
explanation = explainer.explain(
    "a^2 + b^2 = c^2",
    subject="Mathematics"
)
# Returns: "The Pythagorean theorem states that in a right triangle,
# the sum of squares of the two sides equals the square of the hypotenuse..."
```

#### 4.5 Package Builder (`package_builder.py`)

**Purpose**: Assembles complete learning packages from Wikipedia

**Process**:

1. Fetch Wikipedia article
2. Classify subject/subcategory
3. Extract all formulas
4. Explain each formula
5. Extract diagrams and media
6. Generate key concepts
7. Create downloadable package

**Output Format**:

```json
{
  "topic": "Pythagorean Theorem",
  "subject": "Mathematics",
  "subcategory": "Geometry",
  "summary": "...",
  "formulas": [
    {
      "id": "pythagorean_v1",
      "latex": "a^2 + b^2 = c^2",
      "variables": { "a": "side A", "b": "side B", "c": "hypotenuse" },
      "explanation": "...",
      "confidence": 0.99
    }
  ],
  "diagrams": [{ "url": "...", "title": "Right Triangle" }],
  "key_concepts": ["right triangle", "hypotenuse", "theorem"],
  "metadata": {
    "formula_count": 3,
    "language": "en",
    "source": "wikipedia"
  }
}
```

---

### 🌐 **5. WEB MODULE** (`core/web/`)

#### 5.1 Web Search (`search.py`)

**Purpose**: Web search via DuckDuckGo (no API key required)

**Features**:

- Parses HTML response (BeautifulSoup)
- Extracts title, URL, snippet
- Deduplication
- Error handling

```python
searcher = WebSearchClient()
results = searcher.search("pythagorean theorem formula", max_results=5)
# Returns: [
#   {
#     "title": "Pythagorean Theorem - Wikipedia",
#     "url": "https://...",
#     "snippet": "In mathematics, a theorem...",
#     "source": "web"
#   },
#   ...
# ]
```

#### 5.2 Content Extractor (`content_extractor.py`)

**Purpose**: Extracts text and structured content from web pages

**Capabilities**:

- Fetches webpage content
- Removes boilerplate (headers, footers, ads)
- Extracts paragraphs, lists, tables
- Optional formula detection in web content

---

### 🎥 **6. YOUTUBE MODULE** (`core/youtube/`)

#### Purpose

Finds video tutorials related to topics

**Features**:

- Searches YouTube without API (HTML parsing)
- Extracts video metadata (title, duration, views, channel)
- Fallback to regex extraction if JSON parsing fails

```python
youtube = YouTubeSearchClient()
videos = youtube.search("pythagorean theorem", limit=5)
# Returns: [
#   {
#     "title": "Pythagorean Theorem Proof",
#     "url": "https://youtube.com/watch?v=...",
#     "channel": "Khan Academy",
#     "duration": "12:34",
#     "views": "1.2M views"
#   },
#   ...
# ]
```

---

### 📤 **7. EXPORT MODULE** (`core/export/`)

#### Purpose

Converts results to multiple formats for download

**Supported Formats**:

- **Markdown**: (.md) - GitHub-compatible
- **LaTeX**: (.tex) - Academic papers
- **PDF**: View in browser or convert with external tools

**Features**:

- Preserves formula formatting
- Includes metadata and references
- Pretty-printed output

```python
exporter = MarkdownExporter()
filepath = exporter.export(results_dict)
# Generates: exports/pythagorean_theorem.md
```

---

### 🌍 **8. TRANSLATION MODULE** (`core/translation/`)

#### Purpose

Automatically translates extracted content to target language

**Features**:

- Uses Google Translate API (or similar)
- Preserves formula LaTeX (doesn't translate math)
- Multilingual support (Croatian, German, etc.)

```python
translator = Translator(target_lang="hr")
translated = translator.translate_package(package_dict)
# Returns: Package with all text translated to Croatian
# Formulas remain in LaTeX
```

---

### 🛠️ **9. UTILS MODULE** (`core/utils/`)

#### 9.1 Logger (`logger.py`)

- Centralized logging system
- DEBUG, INFO, WARNING, ERROR levels
- File and console output

#### 9.2 Error Handler (`error_handler.py`)

- Custom exception hierarchy
- SearchException, WikipediaException, CacheException
- Structured error responses

#### 9.3 Cache Manager (`cache_manager.py`)

- Multi-level caching: Redis + File-based
- TTL support (time-to-live)
- Cache invalidation strategies

#### 9.4 Query Normalizer (`query_normalizer.py`)

- Removes diacritics
- Handles Unicode variations
- Standardizes spacing

#### 9.5 Image Downloader (`image_downloader.py`)

- Fetches images from URLs
- Local storage with file renaming
- Bandwidth-aware (can disable)

#### 9.6 Formatter (`formatter.py`)

- Console output formatting
- Color-coded messages (ANSI)
- Pretty-printing for CLI

---

## 🔄 Data Flow Pipeline

### Complete Request-to-Response Flow

```
┌─────────────────────────────┐
│  1. USER QUERY              │
│  query = "pythagorean"      │
└──────────────┬──────────────┘
               ↓
┌─────────────────────────────┐
│  2. NORMALIZATION           │
│  normalize("pythagorean")   │
│  → "pythagorean"            │
└──────────────┬──────────────┘
               ↓
┌─────────────────────────────┐
│  3. CACHE CHECK             │
│  Cache hit? → RETURN        │
│  Cache miss? → Continue     │
└──────────────┬──────────────┘
               ↓
┌─────────────────────────────┐
│  4. WIKIPEDIA EXTRACTION    │
│  • Fetch page               │
│  • Extract text             │
│  • Detect formulas          │
└──────────────┬──────────────┘
               ↓
┌─────────────────────────────┐
│  5. CLASSIFICATION          │
│  Detect: Mathematics        │
│  Subcategory: Geometry      │
└──────────────┬──────────────┘
               ↓
┌─────────────────────────────┐
│  6. FORMULA ANALYSIS        │
│  • Pattern matching         │
│  • Variable extraction      │
│  • Explanation generation   │
└──────────────┬──────────────┘
               ↓
┌─────────────────────────────┐
│  7. SUPPLEMENTARY SOURCES   │
│  • Web search               │
│  • YouTube tutorials        │
│  • Image extraction         │
└──────────────┬──────────────┘
               ↓
┌─────────────────────────────┐
│  8. TRANSLATION             │
│  Translate to Croatian      │
└──────────────┬──────────────┘
               ↓
┌─────────────────────────────┐
│  9. CACHE SAVE              │
│  Save JSON locally          │
└──────────────┬──────────────┘
               ↓
┌─────────────────────────────┐
│  10. RETURN TO USER         │
│  {                          │
│    topic: "...",            │
│    subject: "...",          │
│    formulas: [...],         │
│    web_resources: [...]     │
│  }                          │
└─────────────────────────────┘
```

---

## 📊 Module Dependencies

### Dependency Graph

```
server.py
  ↓
knowledge_builder.py
  ├→ wikipedia/*.py
  │   └→ formulas/analyzer.py
  │       └→ formulas/patterns.py
  ├→ web/*.py
  │   └→ web/content_extractor.py
  ├→ youtube/*.py
  ├→ classification/*.py
  ├→ formulas/package_builder.py
  │   └→ formulas/*.py
  ├→ translation/translator.py
  └→ utils/*.py
      ├→ cache_manager.py
      ├→ logger.py
      └→ error_handler.py

export/*.py
  └→ utils/formatter.py
```

---

## 🧠 Key Algorithms & Logic

### 1. Fuzzy Cache Matching (SmartCache)

```python
# Problem: User types "pitagorina" but file is "pitagorina_teorema"
# Solution: Use Levenshtein distance for fuzzy matching

from difflib import get_close_matches
matches = get_close_matches(
    "pitagorina",  # User query
    filenames,     # Available topics
    n=1,           # Top 1 result
    cutoff=0.6     # 60% similarity minimum
)
# Result: ["pitagorina_teorema"]
```

### 2. Subject Classification (Weighted Keywords)

```python
# Count keywords in title (2x weight) vs summary (1x weight)
title_matches = count_keywords(title, MATH_KEYWORDS)
summary_matches = count_keywords(summary, MATH_KEYWORDS)

score = (title_matches * 2) + summary_matches
# If score > threshold → Mathematics
```

### 3. Formula Pattern Detection (Regex-based)

```python
# Known formula patterns database
if re.search(r"a\s*\^\s*2\s*\+\s*b\s*\^\s*2\s*=\s*c\s*\^\s*2", text):
    # High confidence: a² + b² = c² found
    return pythagorean_formula
```

### 4. Intelligent Fallbacks

```python
try:
    package = formula_builder.build(query)  # Try Wikipedia
except:
    try:
        web_results = web_search(query)     # Fallback to web
        package = create_package_from_web(web_results)
    except:
        return error_response()
```

---

## 🔐 Error Handling Strategy

```python
try:
    # Try primary method
    page = wikipedia.get_page(query)
except WikipediaException:
    # Fallback 1: Try different language
    page = wikipedia.get_page_in_language(query, "de")
except WikipediaException:
    # Fallback 2: Web search
    results = web_search(query)
except Exception as e:
    # Last resort: Return cached version or error
    logger.error(f"All methods failed: {e}")
    raise
```

---

## 📈 Performance Considerations

### Caching Strategy

1. **Level 1**: Memory cache (fastest, limited size)
2. **Level 2**: Redis cache (fast, persistent)
3. **Level 3**: File system JSON (persistent, slower)

### Optimization Techniques

- Async/parallel searches when possible
- Cache hit before remote requests
- Lazy loading of heavy resources (images)
- Compression for large responses

### Rate Limiting (Server-side)

- FastAPI: 30 requests/hour per IP
- Prevents abuse and Wikipedia overload

---

## 🎯 Summary Table

| Module         | Purpose              | Key Classes               | Input       | Output               |
| -------------- | -------------------- | ------------------------- | ----------- | -------------------- |
| builder        | Orchestrate pipeline | KnowledgeBuilder          | Query       | Result dict          |
| classification | Detect subject       | SubjectClassifier         | Text        | Subject + Confidence |
| wikipedia      | Get article          | WikipediaClient           | Topic       | Page dict            |
| formulas       | Extract formulas     | FormulaDetector, Analyzer | Text        | Formula list         |
| web            | Web search           | WebSearchClient           | Query       | Web results          |
| youtube        | Video search         | YouTubeSearchClient       | Query       | Video list           |
| export         | Export formats       | MarkdownExporter          | Result dict | File path            |
| translation    | Translate text       | Translator                | Package     | Translated package   |
| utils          | Logging, cache       | Logger, Cache Manager     | Various     | Logged/cached        |

---

## 🚀 Getting Started

### Minimal Example

```python
from core.builder.knowledge_builder import KnowledgeBuilder

# Initialize
builder = KnowledgeBuilder(use_cache=True)

# Build a learning package
results = builder.build("Pythagorean theorem")

# Access results
print(f"Topic: {results['topic']}")
print(f"Subject: {results['subject']}")
print(f"Formulas found: {len(results['resources']['formulas'])}")
```

---

**Last Updated**: February 6, 2026
**Version**: 1.1.0
**Language**: English (Code) + Croatian (Output)

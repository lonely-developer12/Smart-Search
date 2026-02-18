"""
Learning Assistant API Server
Main FastAPI application for backend serving search, export, and cache management
Features: Rate limiting, error handling, caching, search history, and content export
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator  # Pydantic V2 validation
from core.builder.knowledge_builder import KnowledgeBuilder
from core.utils.logger import app_logger
from core.utils.error_handler import (
    LearningAssistantException,
    SearchException,
    ValidationException,
    ErrorResponse,
)
from core.utils.cache_manager import cache_manager
from typing import Optional, List
from datetime import datetime
import os
import json
import re
from collections import defaultdict
from functools import wraps
import time

# Initialize FastAPI application
app = FastAPI(title="Learning Assistant API", version="1.1.0")

# ===== MIDDLEWARE CONFIGURATION =====
# Add CORS (Cross-Origin Resource Sharing) to allow requests from any origin
# This enables the frontend to communicate with the backend from different domains
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*"
    ],  # Allow requests from any origin (in production, restrict this)
    allow_credentials=True,  # Allow cookies and credentials
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allow all headers
)

# ===== RATE LIMITING CONFIGURATION =====
# Dictionary to track requests from each IP address for rate limiting
# Format: {ip_address: {count: int, reset_time: float}}
rate_limit_store = defaultdict(lambda: {"count": 0, "reset_time": time.time() + 3600})


# ===== PYDANTIC VALIDATION MODELS =====
# These models define the structure of incoming API requests with validation


class SearchQuery(BaseModel):
    """Data model for search request validation"""

    query: str = Field(..., min_length=1, max_length=500)

    @field_validator("query")
    @classmethod
    def validate_query(cls, v):
        """Validate search query: non-empty, strip whitespace, minimum 2 characters"""
        if not v.strip():
            raise ValueError("Query cannot be empty or whitespace only")
        if len(v) < 2:
            raise ValueError("Query must be at least 2 characters long")
        return v.strip()


class ExportRequest(BaseModel):
    """Data model for export request validation"""

    query: str = Field(..., min_length=1, max_length=500)
    format: str = Field(
        ..., pattern="^(markdown|latex|pdf)$"
    )  # Only allow specific formats


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    """Handle favicon requests (excluded from OpenAPI schema)
    Browser automatically requests favicon.ico - respond with 204 No Content
    to prevent 404 errors in browser console"""
    return Response(status_code=204)


# ===== CORE INITIALIZATION =====
# Initialize the knowledge builder which orchestrates all data collection pipelines
builder = KnowledgeBuilder(use_cache=True)

# ===== SEARCH HISTORY PERSISTENCE =====
# File path for storing search history (server-side backup)
HISTORY_FILE = "data/.search_history.json"


def load_search_history() -> List[dict]:
    """
    Load search history from persistent JSON file.
    Returns: List of search history entries with timestamps
    """
    try:
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        app_logger.error(f"Failed to load search history: {str(e)}", exception=e)
    return []


def save_search_history(history: List[dict]):
    """
    Persist search history to JSON file for server-side backup.
    Args: history - List of search history entries
    """
    try:
        os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except Exception as e:
        app_logger.error(f"Failed to save search history: {str(e)}", exception=e)


def rate_limit(max_requests: int = 30, window_seconds: int = 3600):
    """
    Rate limiting decorator to prevent abuse.
    Tracks requests per IP address and enforces maximum request limits.

    Args:
        max_requests: Maximum allowed requests within the window
        window_seconds: Time window in seconds (default 1 hour = 3600s)

    Raises:
        HTTPException with 429 status code if rate limit exceeded
    """

    def decorator(func):
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            # Extract client IP address for rate limiting
            client_ip = request.client.host if request.client else "unknown"
            current_time = time.time()

            # Clean up old entries: reset counters if time window has expired
            if current_time > rate_limit_store[client_ip].get("reset_time", 0):
                rate_limit_store[client_ip] = {
                    "count": 0,
                    "reset_time": current_time + window_seconds,
                }

            # Check if client has exceeded rate limit
            if rate_limit_store[client_ip]["count"] >= max_requests:
                app_logger.warning(f"Rate limit exceeded for IP: {client_ip}")
                raise HTTPException(
                    status_code=429,
                    detail=f"Rate limit exceeded. Maximum {max_requests} requests per hour.",
                )

            # Increment request counter for this IP
            rate_limit_store[client_ip]["count"] += 1
            return await func(request, *args, **kwargs)

        return wrapper

    return decorator


@app.post("/api/search")
@rate_limit(max_requests=30)
async def search(request: Request, search_query: SearchQuery):
    """
    Primary search endpoint: processes user queries and returns comprehensive results
    Including Wikipedia content, formulas, images, web resources, and videos

    Args:
        request: FastAPI Request object (used for client IP in rate limiting)
        search_query: Validated SearchQuery containing the user's search term

    Returns:
        Dictionary with topic data including formulas, diagrams, videos, resources

    Raises:
        HTTPException for validation, search, and server errors
    """
    try:
        app_logger.info(f"Search initiated for query: '{search_query.query}'")

        # Build results
        results = builder.build(search_query.query)

        # Save to history
        history = load_search_history()
        history.append(
            {
                "query": search_query.query,
                "timestamp": datetime.now().isoformat(),
                "success": True,
            }
        )
        # Keep only last 100 searches
        history = history[-100:]
        save_search_history(history)

        app_logger.info(f"Search completed successfully for: '{search_query.query}'")
        return results

    except ValidationException as e:
        app_logger.warning(f"Validation error in search: {e.message}")
        raise HTTPException(status_code=400, detail=e.to_dict())
    except SearchException as e:
        app_logger.error(f"Search error: {e.message}", exception=e)
        raise HTTPException(status_code=400, detail=e.to_dict())
    except LearningAssistantException as e:
        app_logger.error(f"Application error: {e.message}", exception=e)
        raise HTTPException(status_code=500, detail=e.to_dict())
    except Exception as e:
        app_logger.error(f"Unexpected error during search: {str(e)}", exception=e)
        raise HTTPException(
            status_code=500,
            detail={
                "error": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred during the search",
            },
        )


@app.get("/api/search-history")
async def get_search_history(limit: int = 20):
    """
    Retrieve search history for client-side UI
    Note: Client applications should use localStorage for better performance

    Args:
        limit: Maximum number of history items to return (default 20)

    Returns:
        List of search history entries sorted by recency
    """
    try:
        history = load_search_history()
        return sorted(history[-limit:], key=lambda x: x["timestamp"], reverse=True)
    except Exception as e:
        app_logger.error(f"Failed to retrieve search history: {str(e)}", exception=e)
        return []


@app.get("/api/suggestions")
@rate_limit(max_requests=60)
async def get_search_suggestions(request: Request, q: str = ""):
    """
    Autocomplete endpoint: returns topic suggestions matching user input.
    Used for real-time search suggestions as user types.

    Args:
        request: FastAPI Request object
        q: Query string (minimum 2 characters for suggestions)

    Returns:
        JSON object with list of matching suggestions (max 10)
    """
    try:
        if not q or len(q) < 2:
            return {"suggestions": []}

        q_lower = q.lower()
        suggestions = []
        seen = set()

        # Get all topics and filter by query
        topics = []
        data_dir = "data"
        if os.path.exists(data_dir):
            for root, _, files in os.walk(data_dir):
                for f in files:
                    if f.endswith(".json"):
                        path = os.path.join(root, f)
                        try:
                            with open(path, "r", encoding="utf-8") as file:
                                data = json.load(file)
                                topic = data.get("topic", f.replace(".json", ""))
                                if q_lower in topic.lower() and topic not in seen:
                                    suggestions.append(topic)
                                    seen.add(topic)
                        except:
                            continue

        return {"suggestions": sorted(suggestions)[:10]}
    except Exception as e:
        app_logger.error(f"Error generating suggestions: {str(e)}", exception=e)
        return {"suggestions": []}


@app.get("/api/topics")
async def get_all_topics():
    """
    List all available topics in the local data directory.
    Scans the data/ folder and returns all topics with their metadata.

    Returns:
        Sorted list of topic objects with id, topic name, and subject
    """
    topics = []
    data_dir = "data"

    try:
        if not os.path.exists(data_dir):
            app_logger.warning("Data directory not found")
            return []

        for root, _, files in os.walk(data_dir):
            for f in files:
                if f.endswith(".json"):
                    path = os.path.join(root, f)
                    try:
                        with open(path, "r", encoding="utf-8") as file:
                            data = json.load(file)
                            # Get subject from folder name (e.g., 'mathematics', 'physics', 'computer_science')
                            folder_name = os.path.basename(root)
                            topics.append(
                                {
                                    "id": f.replace(".json", ""),
                                    "topic": data.get("topic", f.replace(".json", "")),
                                    "subject": folder_name,  # Use folder name as identifier
                                }
                            )
                    except json.JSONDecodeError as e:
                        app_logger.warning(f"Invalid JSON in {path}: {str(e)}")
                    except Exception as e:
                        app_logger.error(f"Error reading {path}: {str(e)}", exception=e)

        app_logger.info(f"Loaded {len(topics)} topics")
        return sorted(topics, key=lambda x: x["topic"])

    except Exception as e:
        app_logger.error(f"Error loading topics: {str(e)}", exception=e)
        return []


@app.get("/api/topics/{subject}/{topic_id}")
async def get_topic_data(subject: str, topic_id: str):
    """
    Fetch full JSON data for a specific topic by subject and topic ID.
    Validates inputs and returns the complete topic package.

    Args:
        subject: Topic subject/category (e.g., Mathematics, Physics)
        topic_id: Topic identifier (file name without .json)

    Returns:
        Complete topic JSON object with formulas, diagrams, metadata

    Raises:
        HTTPException 400: Invalid subject or topic_id format
        HTTPException 404: Topic not found
        HTTPException 500: JSON parsing or file read error
    """
    try:
        # Validate input
        if not re.match(r"^[a-zA-Z0-9_]+$", subject):
            raise ValidationException("Invalid subject format", field="subject")
        # Allow underscores, dots, hyphens, and parentheses in topic_id
        if not re.match(r"^[a-zA-Z0-9_.\-()]+$", topic_id):
            raise ValidationException("Invalid topic_id format", field="topic_id")

        path = os.path.join(
            "data", subject.lower().replace(" ", "_"), f"{topic_id}.json"
        )

        if not os.path.exists(path):
            app_logger.warning(f"Topic not found: {subject}/{topic_id}")
            raise HTTPException(status_code=404, detail="Topic not found")

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            app_logger.debug(f"Topic loaded: {subject}/{topic_id}")
            return data

    except ValidationException as e:
        raise HTTPException(status_code=400, detail=e.to_dict())
    except json.JSONDecodeError as e:
        app_logger.error(f"Invalid JSON in topic file: {str(e)}", exception=e)
        raise HTTPException(status_code=500, detail="Invalid topic data")
    except Exception as e:
        app_logger.error(
            f"Error loading topic {subject}/{topic_id}: {str(e)}", exception=e
        )
        raise HTTPException(status_code=500, detail="Error loading topic")


@app.post("/api/export")
@rate_limit(max_requests=10)
async def export_data(request: Request, export_req: ExportRequest):
    """
    Export search results in multiple formats (Markdown, LaTeX, PDF).
    Allows users to download their research results in document format.

    Args:
        request: FastAPI Request object
        export_req: ExportRequest with query and desired export format

    Returns:
        Dictionary with filename, format, and formatted content

    Raises:
        HTTPException 500: Export processing or formatting error
    """
    try:
        app_logger.info(
            f"Export requested - Query: '{export_req.query}', Format: {export_req.format}"
        )

        # Get results
        results = await search(request, SearchQuery(query=export_req.query))

        # Format based on type
        if export_req.format == "markdown":
            content = _format_markdown(results)
            filename = f"{export_req.query.replace(' ', '_')}_export.md"
        elif export_req.format == "latex":
            content = _format_latex(results)
            filename = f"{export_req.query.replace(' ', '_')}_export.tex"
        elif export_req.format == "pdf":
            # For now, return markdown-like format
            # In production, use reportlab or similar
            content = _format_markdown(results)
            filename = f"{export_req.query.replace(' ', '_')}_export.txt"
        else:
            raise ValidationException("Invalid export format", field="format")

        app_logger.info(f"Export completed: {filename}")
        return {"filename": filename, "format": export_req.format, "content": content}

    except Exception as e:
        app_logger.error(f"Export error: {str(e)}", exception=e)
        raise HTTPException(status_code=500, detail="Export failed")


def _format_markdown(data: dict) -> str:
    """
    Convert search results to Markdown format (.md file).
    Includes topic title, summary, and formulas in Markdown syntax.

    Args:
        data: Topic dictionary from search results

    Returns:
        Formatted Markdown string ready for export
    """
    lines = [f"# {data.get('topic', 'Unknown Topic')}"]

    if data.get("summary"):
        lines.append("\n## Summary")
        lines.append(data["summary"])

    if data.get("formulas"):
        lines.append("\n## Formulas")
        for formula in data["formulas"][:10]:
            latex = formula.get("latex", "")
            lines.append(f"\n```latex\n{latex}\n```")

    return "\n".join(lines)


def _format_latex(data: dict) -> str:
    """
    Convert search results to LaTeX format (.tex file).
    Creates a complete LaTeX document with proper preamble and formatting.

    Args:
        data: Topic dictionary from search results

    Returns:
        Complete LaTeX document as string ready for compilation
    """
    lines = [
        "\\documentclass{article}",
        "\\usepackage{amsmath}",
        "\\usepackage{amssymb}",
        "\\begin{document}",
        f"\n\\section{{{data.get('topic', 'Unknown Topic')}}}",
    ]

    if data.get("summary"):
        lines.append(f"\n{data['summary']}")

    if data.get("formulas"):
        lines.append("\n\\subsection{Formulas}")
        for formula in data["formulas"][:10]:
            latex = formula.get("latex", "")
            lines.append(f"\n\\[\n{latex}\n\\]")

    lines.append("\n\\end{document}")
    return "\n".join(lines)


# @app.get("/api/cache/stats")
# async def get_cache_stats():
#     """
#     Retrieve current cache statistics and status.
#     Useful for monitoring cache performance and storage usage.

#     Returns:
#         Dictionary with cache statistics (hits, misses, size, etc.)
#     """
#     try:
#         stats = cache_manager.get_cache_stats()
#         app_logger.debug("Cache stats retrieved")
#         return stats
#     except Exception as e:
#         app_logger.error(f"Error retrieving cache stats: {str(e)}", exception=e)
#         return {"error": "Failed to retrieve cache stats"}


@app.post("/api/cache/clear")
async def clear_cache():
    """
    Clear all cached data from both Redis and file cache.
    Useful for testing or when content has been updated.

    Returns:
        Success status and confirmation message
    """
    try:
        success = cache_manager.invalidate()
        if success:
            app_logger.info("Cache cleared")
            return {"success": True, "message": "Cache cleared successfully"}
        else:
            return {"success": False, "message": "Failed to clear cache"}
    except Exception as e:
        app_logger.error(f"Error clearing cache: {str(e)}", exception=e)
        raise HTTPException(status_code=500, detail="Failed to clear cache")


@app.get("/api/health")
async def health_check():
    """
    Health check endpoint for monitoring server status.
    Used by monitoring tools and load balancers.

    Returns:
        JSON with status, timestamp, and API version
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.1.0",
    }


# ===== STATIC FILE SERVING =====
# Mount the static folder for serving HTML, CSS, JavaScript, and other assets
app.mount("/", StaticFiles(directory="static", html=True), name="static")

# ===== APPLICATION STARTUP =====
if __name__ == "__main__":
    import uvicorn

    # Create necessary directories if they don't exist
    os.makedirs("static", exist_ok=True)
    os.makedirs("logs", exist_ok=True)

    # Log server startup
    app_logger.info("Starting Learning Assistant API Server")

    # Start the Uvicorn ASGI server on localhost:8000
    uvicorn.run(app, host="0.0.0.0", port=8000)

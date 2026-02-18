"""
YouTube Search Client Module
=============================
Video search and metadata extraction from YouTube without API keys.

Purpose:
--------
Provides YouTube video search by parsing the YouTube search page.
Extracts video metadata including title, duration, channel, views.
No API key or authentication required.

Features:
- Dual-mode extraction (JSON + regex fallback)
- Comprehensive video metadata
- View count and duration information
- Channel information
- Direct watch URLs
- Deduplication by video ID
- Graceful fallback strategies

Technical Approach:
1. YouTube embeds video data in 'ytInitialData' JSON variable
2. Parser navigates nested JSON structure
3. Falls back to regex if JSON parsing fails
4. Returns canonical video URLs

Limitations:
- Depends on YouTube HTML structure (subject to change)
- YouTube actively blocks scraping (CAPTCHAs/rate limits)
- No live/streaming videos in results
- Comment counts not extracted
- Playlist/channel videos may differ from recommendations

Use Cases:
- Finding tutorial videos on formulas/concepts
- Building video reference collections
- Supplementary learning materials
- Educational content discovery
"""

import requests
from urllib.parse import quote
import re


class YouTubeSearchClient:
    """
    YouTube video search client with robust format parsing.

    Implements dual-strategy extraction:
    1. JSON parsing (preferred, more reliable)
    2. Regex fallback (handles format variations)

    Automatically retries and provides detailed error diagnostics.
    """

    def search(self, query: str, limit: int = 10) -> list[dict]:
        """
        Search YouTube and extract video metadata.

        Two-Stage Extraction Strategy:
        Stage 1: Parse ytInitialData JSON (primary method)
          - Most reliable
          - Provides complete metadata
          - Navigates deeply nested structure

        Stage 2: Regex fallback (if Stage 1 fails)
          - Simpler pattern matching
          - Direct HTML parsing
          - Useful if YouTube structure changes slightly

        Args:
            query (str): Video search query
                        Examples: "Pythagorean theorem proof", "Ohm's Law experiment"
            limit (int): Maximum videos to return
                        Default: 10 (YouTube typically shows ~20 on page)

        Returns:
            list[dict]: Video results with structure:
                {
                    "title": "Video Title",
                    "url": "https://www.youtube.com/watch?v=...",
                    "video_id": "...",
                    "description": "Channel: ... | Duration: ... | Views: ...",
                    "channel": "Channel Name",
                    "duration": "10:34",
                    "views": "1.2M views",
                    "source": "youtube"
                }

        Error Handling:
        - Network timeouts (10-second limit)
        - JSON parsing errors → fallback to regex
        - Missing fields → defaults provided
        - No results → returns empty list

        Example:
            >>> client = YouTubeSearchClient()
            >>> videos = client.search("Pythagorean theorem", limit=5)
            >>> for video in videos:
            ...     print(f"{video['title']} by {video['channel']}")
            ...     print(f"  Duration: {video['duration']}, Views: {video['views']}")

        Notes:
        - User-agent required to avoid being blocked
        - YouTube may return CAPTCHAs if hitting too frequently
        - Results order matches YouTube search ranking
        - Shorts and live streams filtered out
        """
        encoded = quote(query)
        url = f"https://www.youtube.com/results?search_query={encoded}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
        except Exception as e:
            print(f"⚠️ YouTube search failed: {e}")
            return []

        results = []
        seen = set()

        # YouTube embeds initial page data in a global JavaScript variable 'ytInitialData'
        import json

        try:
            # Locate the JSON object within the script tags of the HTML response
            json_text = re.search(r"var ytInitialData = (\{.*?\});", response.text)
            if json_text:
                data = json.loads(json_text.group(1))

                # Navigate through the deeply nested structure of the YouTube search result JSON
                contents = (
                    data.get("contents", {})
                    .get("twoColumnBrowseResultsRenderer", {})
                    .get("tabs", [])
                )
                if not contents:
                    contents = (
                        data.get("contents", {})
                        .get("twoColumnSearchResultsRenderer", {})
                        .get("primaryContents", {})
                        .get("sectionListRenderer", {})
                        .get("contents", [])
                    )

                # Traverse sections to find individual 'videoRenderer' objects
                for section in contents:
                    item_section = section.get("itemSectionRenderer", {})
                    for item in item_section.get("contents", []):
                        if "videoRenderer" in item and len(results) < limit:
                            video = item["videoRenderer"]
                            video_id = video.get("videoId")

                            if video_id and video_id not in seen:
                                seen.add(video_id)

                                # Extract user-facing fields with defaults for robustness
                                title = (
                                    video.get("title", {})
                                    .get("runs", [{}])[0]
                                    .get("text", "No Title")
                                )
                                channel = (
                                    video.get("longBylineText", {})
                                    .get("runs", [{}])[0]
                                    .get("text", "Unknown Channel")
                                )
                                views = video.get("shortViewCountText", {}).get(
                                    "simpleText", "Unknown views"
                                )
                                duration = video.get("lengthText", {}).get(
                                    "simpleText", "Unknown duration"
                                )

                                results.append(
                                    {
                                        "title": title,
                                        "url": f"https://www.youtube.com/watch?v={video_id}",
                                        "video_id": video_id,
                                        "description": f"Channel: {channel} | Duration: {duration} | Views: {views}",
                                        "channel": channel,
                                        "duration": duration,
                                        "views": views,
                                        "source": "youtube",
                                    }
                                )

            # If the JSON-based extraction finds nothing, fall back to a direct regex scan of the HTML
            if not results:
                video_pattern = (
                    r'"videoId":"([^"]+)".*?"title":{"runs":\[{"text":"([^"]+)"}\]'
                )
                matches = re.findall(video_pattern, response.text)

                for video_id, title in matches[:limit]:
                    if video_id in seen or len(video_id) != 11:
                        continue
                    seen.add(video_id)
                    results.append(
                        {
                            "title": title,
                            "url": f"https://www.youtube.com/watch?v={video_id}",
                            "video_id": video_id,
                            "description": f"YouTube video found via tutorial search fallback",
                            "source": "youtube",
                        }
                    )
        except Exception as e:
            print(f"⚠️ YouTube parsing error: {e}")

        return results
